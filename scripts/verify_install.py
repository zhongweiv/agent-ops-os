#!/usr/bin/env python3
"""Verify installed AgentOps OS client files, schemas, budgets, links, and scripts.

Pure Python 3 standard library. Works identically on Linux, macOS, and Windows.
Checks only AgentOps OS managed blocks, allowlisted skills, and prefixed rules so
coexisting user customizations never cause false positives.
"""

from __future__ import annotations

import argparse
import json
import py_compile
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START_MARK = "<!-- agent-ops-os:start -->"
END_MARK = "<!-- agent-ops-os:end -->"
CORE_BUDGET_BYTES = 12_000
PLUGIN_ALLOWED_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}
ALL_TOOLS = ["antigravity", "claude", "codex", "cursor", "gemini", "universal"]
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")


def expected_skill_names() -> list[str]:
    names = {"project-ops-playbook"}
    modules_dir = ROOT / "core" / "en" / "modules"
    if modules_dir.is_dir():
        for fp in modules_dir.glob("*.md"):
            names.add(fp.stem)
    return sorted(names)


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?", text, re.S)
    if not m:
        return None, text
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, text[m.end() :]


def check_links_in_text(text: str, base_file: Path, label: str, errs: list[str]) -> None:
    stripped = INLINE_CODE_RE.sub("", FENCE_RE.sub("", text))
    for target in MD_LINK_RE.findall(stripped):
        t = target.strip()
        if not t or t.startswith(("http://", "https://", "mailto:", "conversation://", "customization://", "#")):
            continue
        if t.startswith("file:///"):
            errs.append(f"{label}: hardcoded file:/// link ({t})")
            continue
        resolved = (base_file.parent / t).resolve()
        if not resolved.exists():
            errs.append(f"{label}: broken relative link -> {t}")


def extract_managed_block(path: Path, label: str, errs: list[str]) -> str | None:
    if not path.is_file():
        errs.append(f"{label}: missing file {path}")
        return None
    raw = path.read_text(encoding="utf-8", errors="ignore")
    starts = raw.count(START_MARK)
    ends = raw.count(END_MARK)
    if starts != 1 or ends != 1:
        errs.append(f"{label}: expected exactly 1 managed block pair in {path}, found start={starts}, end={ends}")
        return None
    s_idx = raw.index(START_MARK)
    e_idx = raw.index(END_MARK)
    if e_idx < s_idx:
        errs.append(f"{label}: managed end marker appears before start marker in {path}")
        return None
    body = raw[s_idx + len(START_MARK) : e_idx].strip()
    body_bytes = len(body.encode("utf-8"))
    if body_bytes >= CORE_BUDGET_BYTES:
        errs.append(f"{label}: managed block body is {body_bytes}B (must be < {CORE_BUDGET_BYTES}B)")
    return body


def check_budget_file(path: Path, label: str, errs: list[str], forbid_frontmatter: bool = False) -> str | None:
    if not path.is_file():
        errs.append(f"{label}: missing file {path}")
        return None
    raw = path.read_text(encoding="utf-8", errors="ignore")
    size = len(raw.encode("utf-8"))
    if size >= CORE_BUDGET_BYTES:
        errs.append(f"{label}: {path} is {size}B (must be < {CORE_BUDGET_BYTES}B)")
    if forbid_frontmatter and raw.startswith("---"):
        errs.append(f"{label}: {path} must not contain YAML frontmatter")
    return raw


def check_skills_dir(skills_dir: Path, label: str, expected: list[str], errs: list[str]) -> int:
    if not skills_dir.is_dir():
        errs.append(f"{label}: missing skills directory {skills_dir}")
        return 0
    checked = 0
    with tempfile.TemporaryDirectory() as td:
        for name in expected:
            sdir = skills_dir / name
            smd = sdir / "SKILL.md"
            if not smd.is_file():
                errs.append(f"{label}: missing skill {name}/SKILL.md under {skills_dir}")
                continue
            raw = smd.read_text(encoding="utf-8", errors="ignore")
            meta, _ = parse_frontmatter(raw)
            if not meta:
                errs.append(f"{label}: {name}/SKILL.md missing YAML frontmatter")
            else:
                if meta.get("name") != name:
                    errs.append(f"{label}: {name}/SKILL.md frontmatter name='{meta.get('name')}' != '{name}'")
                if not meta.get("description"):
                    errs.append(f"{label}: {name}/SKILL.md missing non-empty description")
            check_links_in_text(raw, smd, f"{label}:{name}/SKILL.md", errs)
            checked += 1

            refs_dir = sdir / "references"
            if refs_dir.is_dir():
                for rmd in sorted(refs_dir.glob("*.md")):
                    rraw = rmd.read_text(encoding="utf-8", errors="ignore")
                    check_links_in_text(rraw, rmd, f"{label}:{name}/references/{rmd.name}", errs)

            scripts_dir = sdir / "scripts"
            if scripts_dir.is_dir():
                for pyf in sorted(scripts_dir.glob("*.py")):
                    cfile = Path(td) / (str(abs(hash(str(pyf)))) + ".pyc")
                    try:
                        py_compile.compile(str(pyf), cfile=str(cfile), doraise=True)
                    except py_compile.PyCompileError as exc:
                        errs.append(f"{label}: syntax error in bundled script {pyf}: {exc.msg}")
    return checked


def verify_antigravity(scope: str, home_dir: Path, project_dir: Path, expected: list[str]) -> list[str]:
    errs: list[str] = []
    label = f"antigravity/{scope}"
    base = (
        home_dir / ".gemini" / "config" / "plugins" / "agent-ops-os"
        if scope == "global"
        else project_dir / ".agents" / "plugins" / "agent-ops-os"
    )
    pj = base / "plugin.json"
    if not pj.is_file():
        return [f"{label}: missing plugin.json at {pj}"]
    try:
        data = json.loads(pj.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"{label}: invalid JSON in {pj}: {exc}"]
    extra = set(data.keys()) - PLUGIN_ALLOWED_KEYS
    if extra:
        errs.append(f"{label}: unsupported plugin.json keys: {sorted(extra)}")
    for req in ("name", "description"):
        if not data.get(req):
            errs.append(f"{label}: plugin.json missing required key '{req}'")
    logo = data.get("logo")
    if logo and not (base / logo).is_file():
        errs.append(f"{label}: plugin.json logo not found: {base / logo}")

    rules_file = base / "rules" / "AGENTS.md"
    rules_txt = check_budget_file(rules_file, label, errs, forbid_frontmatter=True)
    if rules_txt is not None:
        check_links_in_text(rules_txt, rules_file, f"{label}:rules/AGENTS.md", errs)
    check_skills_dir(base / "skills", label, expected, errs)
    return errs


def verify_claude(scope: str, home_dir: Path, project_dir: Path, expected: list[str]) -> list[str]:
    errs: list[str] = []
    label = f"claude/{scope}"
    if scope == "global":
        cdir = home_dir / ".claude"
        block = extract_managed_block(cdir / "CLAUDE.md", label, errs)
        if block is not None and "@~/.claude/CLAUDE.agent-ops-os.md" not in block:
            errs.append(f"{label}: CLAUDE.md managed block missing '@~/.claude/CLAUDE.agent-ops-os.md'")
        bundle = cdir / "CLAUDE.agent-ops-os.md"
        btxt = check_budget_file(bundle, label, errs)
        if btxt is not None:
            check_links_in_text(btxt, bundle, f"{label}:CLAUDE.agent-ops-os.md", errs)
        check_skills_dir(cdir / "skills", label, expected, errs)
        return errs

    cfile = project_dir / "CLAUDE.md"
    block = extract_managed_block(cfile, label, errs)
    if block is not None:
        check_links_in_text(block, cfile, f"{label}:CLAUDE.md", errs)
    check_skills_dir(project_dir / ".claude" / "skills", label, expected, errs)
    return errs


def verify_doc_tool(tool: str, subdir: str, doc_name: str, scope: str, home_dir: Path, project_dir: Path, expected: list[str]) -> list[str]:
    errs: list[str] = []
    label = f"{tool}/{scope}"
    if scope == "global":
        base = home_dir / subdir
        doc_path = base / doc_name
        skills_dir = base / "skills"
    else:
        doc_path = project_dir / doc_name
        skills_dir = project_dir / ".agents" / "skills"
    block = extract_managed_block(doc_path, label, errs)
    if block is not None:
        check_links_in_text(block, doc_path, f"{label}:{doc_name}", errs)
    check_skills_dir(skills_dir, label, expected, errs)
    return errs


def verify_cursor(scope: str, _home_dir: Path, project_dir: Path, expected: list[str]) -> list[str]:
    errs: list[str] = []
    label = f"cursor/{scope}"
    rdir = project_dir / ".cursor" / "rules"
    if not rdir.is_dir():
        return [f"{label}: missing rules directory {rdir}"]
    core_mdc = rdir / "agentops-00-core-os.mdc"
    if not core_mdc.is_file():
        errs.append(f"{label}: missing {core_mdc}")
    else:
        raw = core_mdc.read_text(encoding="utf-8", errors="ignore")
        meta, body = parse_frontmatter(raw)
        if not meta:
            errs.append(f"{label}: agentops-00-core-os.mdc missing YAML frontmatter")
        else:
            if meta.get("alwaysApply", "").lower() != "true":
                errs.append(f"{label}: agentops-00-core-os.mdc must set alwaysApply: true")
            if not meta.get("description"):
                errs.append(f"{label}: agentops-00-core-os.mdc missing description")
        if len(body.encode("utf-8")) >= CORE_BUDGET_BYTES:
            errs.append(f"{label}: agentops-00-core-os.mdc body exceeds {CORE_BUDGET_BYTES}B")
        check_links_in_text(body, core_mdc, f"{label}:agentops-00-core-os.mdc", errs)

    mod_files = sorted(fp for fp in rdir.glob("agentops-*.mdc") if fp.name != "agentops-00-core-os.mdc")
    if not mod_files:
        errs.append(f"{label}: no agentops-*.mdc module rules found in {rdir}")
    for mp in mod_files:
        raw = mp.read_text(encoding="utf-8", errors="ignore")
        meta, body = parse_frontmatter(raw)
        if not meta:
            errs.append(f"{label}: {mp.name} missing YAML frontmatter")
        else:
            if meta.get("alwaysApply", "").lower() != "false":
                errs.append(f"{label}: {mp.name} must set alwaysApply: false")
            if not meta.get("description"):
                errs.append(f"{label}: {mp.name} missing description")
        check_links_in_text(body, mp, f"{label}:{mp.name}", errs)

    check_skills_dir(project_dir / ".agents" / "skills", label, expected, errs)
    return errs


def verify_universal(scope: str, _home_dir: Path, project_dir: Path, expected: list[str]) -> list[str]:
    errs: list[str] = []
    label = f"universal/{scope}"
    for doc_path, tag in [
        (project_dir / "AGENTS.md", "AGENTS.md"),
        (project_dir / ".windsurfrules", ".windsurfrules"),
        (project_dir / ".github" / "copilot-instructions.md", "copilot-instructions.md"),
    ]:
        block = extract_managed_block(doc_path, label, errs)
        if block is not None:
            check_links_in_text(block, doc_path, f"{label}:{tag}", errs)

    cline = project_dir / ".clinerules" / "agent-ops-os.md"
    ctxt = check_budget_file(cline, label, errs)
    if ctxt is not None:
        check_links_in_text(ctxt, cline, f"{label}:.clinerules/agent-ops-os.md", errs)
    check_skills_dir(project_dir / ".agents" / "skills", label, expected, errs)
    return errs


def verify_tool(tool: str, scope: str, home_dir: Path, project_dir: Path, expected: list[str]) -> list[str]:
    if tool == "antigravity":
        return verify_antigravity(scope, home_dir, project_dir, expected)
    if tool == "claude":
        return verify_claude(scope, home_dir, project_dir, expected)
    if tool == "codex":
        return verify_doc_tool("codex", ".codex", "AGENTS.md", scope, home_dir, project_dir, expected)
    if tool == "gemini":
        return verify_doc_tool("gemini", ".gemini", "GEMINI.md", scope, home_dir, project_dir, expected)
    if tool == "cursor":
        return verify_cursor(scope, home_dir, project_dir, expected)
    if tool == "universal":
        return verify_universal(scope, home_dir, project_dir, expected)
    return [f"Unsupported tool: {tool}"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify installed AgentOps OS client files, schemas, links, and budgets.")
    parser.add_argument("--tool", default="antigravity", choices=[*ALL_TOOLS, "all"])
    parser.add_argument("--scope", default="global", choices=["global", "project"])
    parser.add_argument("--home-dir", default=str(Path.home()))
    parser.add_argument("--project", default=".")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    home_dir = Path(args.home_dir).expanduser().resolve()
    project_dir = Path(args.project).resolve()
    targets = ALL_TOOLS if args.tool == "all" else [args.tool]
    expected = expected_skill_names()

    results: dict[str, list[str]] = {}
    all_errs: list[str] = []
    for t in targets:
        errs = verify_tool(t, args.scope, home_dir, project_dir, expected)
        results[t] = errs
        all_errs.extend(errs)

    if args.json:
        print(json.dumps({"scope": args.scope, "ok": not all_errs, "results": results}, ensure_ascii=False, indent=2))
        return 0 if not all_errs else 1

    print(f"AgentOps OS Install Verify | scope={args.scope} | home={home_dir} | project={project_dir}")
    for t, errs in results.items():
        status = "PASS" if not errs else f"FAIL ({len(errs)})"
        print(f"  [{status}] {t}")
        for e in errs[:20]:
            print(f"    - {e}")
        if len(errs) > 20:
            print(f"    ... and {len(errs) - 20} more")
    return 0 if not all_errs else 1


if __name__ == "__main__":
    sys.exit(main())
