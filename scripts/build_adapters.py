#!/usr/bin/env python3
"""Compile single-source AgentOps OS core rules into multi-client adapters."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/zhongweiv/agent-ops-os"
VERSION = "2.0.1"

BUNDLED_SKILL_SCRIPTS = {
    "agentops-init": ["bootstrap_project.py"],
    "agentops-bus": ["ticket_bus.py"],
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?", text, re.S)
    if not m:
        return {}, text
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, text[m.end() :]


def rewrite_core_links(text: str, skills_prefix: str) -> str:
    text = re.sub(
        r"\[playbook/SKILL\.md\]\(\./playbook/SKILL\.md\)",
        f"[project-ops-playbook]({skills_prefix}/project-ops-playbook/SKILL.md)",
        text,
    )
    text = text.replace("(./playbook/SKILL.md)", f"({skills_prefix}/project-ops-playbook/SKILL.md)")
    text = re.sub(
        r"\(\./playbook/references/([^)]+)\)",
        rf"({skills_prefix}/project-ops-playbook/references/\1)",
        text,
    )
    text = re.sub(
        r"\[[^\]\n]+?\.md\]\(\./modules/([^)/]+)\.md\)",
        rf"[\1]({skills_prefix}/\1/SKILL.md)",
        text,
    )
    text = re.sub(
        r"\(\./modules/([^)/]+)\.md\)",
        rf"({skills_prefix}/\1/SKILL.md)",
        text,
    )
    return text


def rewrite_playbook_skill_links(text: str, core_rel_from_skill: str) -> str:
    return text.replace("(../core-os.md)", f"({core_rel_from_skill})")


def rewrite_playbook_ref_links(text: str, core_rel_from_ref: str) -> str:
    text = text.replace("(../../core-os.md)", f"({core_rel_from_ref})")
    text = re.sub(
        r"\[[^\]\n]+?\.md\]\(\.\./\.\./modules/([^)/]+)\.md\)",
        r"[\1](../../\1/SKILL.md)",
        text,
    )
    text = re.sub(
        r"\(\.\./\.\./modules/([^)/]+)\.md\)",
        r"(../../\1/SKILL.md)",
        text,
    )
    return text


def rewrite_module_links(text: str) -> str:
    text = re.sub(
        r"\(\.\./playbook/references/([^)]+)\)",
        r"(../project-ops-playbook/references/\1)",
        text,
    )
    text = text.replace("(../playbook/SKILL.md)", "(../project-ops-playbook/SKILL.md)")
    text = re.sub(
        r"\[[^\]\n]+?\.md\]\(\./([^)/]+)\.md\)",
        r"[\1](../\1/SKILL.md)",
        text,
    )
    return re.sub(r"\(\./([^)/]+)\.md\)", r"(../\1/SKILL.md)", text)


def copy_skills(
    core_dir: Path,
    target_skills_dir: Path,
    core_rel_from_skill: str,
    core_rel_from_ref: str,
) -> list[str]:
    names: list[str] = []
    pb_src = core_dir / "playbook"
    pb_dst = target_skills_dir / "project-ops-playbook"
    write_text(pb_dst / "SKILL.md", rewrite_playbook_skill_links(read_text(pb_src / "SKILL.md"), core_rel_from_skill))
    for ref in sorted((pb_src / "references").glob("*.md")):
        write_text(pb_dst / "references" / ref.name, rewrite_playbook_ref_links(read_text(ref), core_rel_from_ref))
    names.append("project-ops-playbook")

    for mod in sorted((core_dir / "modules").glob("*.md")):
        slug = mod.stem
        write_text(target_skills_dir / slug / "SKILL.md", rewrite_module_links(read_text(mod)))
        for script_name in BUNDLED_SKILL_SCRIPTS.get(slug, []):
            src_script = ROOT / "scripts" / script_name
            if src_script.exists():
                dst_script = target_skills_dir / slug / "scripts" / script_name
                dst_script.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_script, dst_script)
        names.append(slug)
    return names


def build_antigravity(core_dir: Path, out_dir: Path, lang: str, logo_src: Path) -> None:
    if out_dir.exists():
        for child in list(out_dir.iterdir()):
            if child.name == "assets":
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    out_dir.mkdir(parents=True, exist_ok=True)
    if logo_src.exists():
        dst_logo = out_dir / "assets" / "logo.svg"
        if dst_logo.resolve() != logo_src.resolve():
            dst_logo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(logo_src, dst_logo)

    core_os = rewrite_core_links(read_text(core_dir / "core-os.md"), "../skills")
    write_text(out_dir / "rules" / "AGENTS.md", core_os)
    copy_skills(core_dir, out_dir / "skills", "../../rules/AGENTS.md", "../../../rules/AGENTS.md")

    is_zh = lang == "zh"
    manifest = {
        "name": "agent-ops-os" if not is_zh else "agent-ops-os-zh",
        "displayName": "AgentOps OS" if not is_zh else "AgentOps OS (简体中文)",
        "version": VERSION,
        "description": (
            "Self-evolving multi-track AI Agent Ops OS: 12-gate dual review, anti-regression engineering, "
            "zero-downtime releases, visual QA, SEO/GEO growth, and cross-project evolution."
            if not is_zh
            else "可自进化的多线 AI Agent 协作操作系统：12 关双盲互审、反回归工程、零停机发布、视觉验收、增长与跨项目进化。"
        ),
        "logo": "assets/logo.svg",
        "suggestedPrompts": (
            [
                "Initialize this project with AgentOps OS (make this chat Coordinator and spawn Dev)",
                "Audit and refactor this legacy project's chats and roles without deleting history",
                "From Coordinator, spawn a new specialist track or run a 7-dimension pre-change audit",
            ]
            if not is_zh
            else [
                "按 AgentOps OS 初始化当前新项目（确立总控并创建开发线）",
                "体检并重构当前老项目的对话与职责（先预览对照表，零删除）",
                "由总控按需新开一条专职分线，或对当前方案做改前七维审查",
            ]
        ),
        "author": {"name": "zhongweiv", "url": "https://github.com/zhongweiv"},
        "homepage": REPO_URL,
        "repository": REPO_URL,
    }
    write_text(out_dir / "plugin.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    readme_body = (
        f"# {manifest['displayName']}\n\n"
        f"Native Antigravity plugin generated from `core/{lang}/`.\n"
        f"See the main repository README at {REPO_URL} for installation and customization details.\n"
    )
    write_text(out_dir / "README.md", readme_body)


def build_doc_and_skills(core_dir: Path, out_dir: Path, main_doc: str) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    core_os = rewrite_core_links(read_text(core_dir / "core-os.md"), "./skills")
    write_text(out_dir / main_doc, core_os)
    copy_skills(core_dir, out_dir / "skills", f"../../{main_doc}", f"../../../{main_doc}")


def build_cursor(core_dir: Path, out_dir: Path) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    core_os = rewrite_core_links(read_text(core_dir / "core-os.md"), "./.agents/skills")
    write_text(out_dir / "AGENTS.md", core_os)
    copy_skills(core_dir, out_dir / ".agents" / "skills", "../../../AGENTS.md", "../../../../AGENTS.md")

    rules_dir = out_dir / ".cursor" / "rules"
    core_mdc = (
        "---\n"
        "description: AgentOps OS always-on multi-track collaboration and engineering axioms.\n"
        "alwaysApply: true\n"
        "---\n\n"
        + rewrite_core_links(read_text(core_dir / "core-os.md"), "../../.agents/skills")
    )
    write_text(rules_dir / "agentops-00-core-os.mdc", core_mdc)
    for mod in sorted((core_dir / "modules").glob("*.md")):
        meta, body = parse_frontmatter(read_text(mod))
        desc = meta.get("description", f"AgentOps OS module: {mod.stem}")
        body_rw = re.sub(
            r"\(\.\./playbook/references/([^)]+)\)",
            r"(../../.agents/skills/project-ops-playbook/references/\1)",
            body.lstrip(),
        )
        body_rw = body_rw.replace(
            "(../playbook/SKILL.md)",
            "(../../.agents/skills/project-ops-playbook/SKILL.md)",
        )
        body_rw = re.sub(r"\(\./([^)/]+)\.md\)", r"(../../.agents/skills/\1/SKILL.md)", body_rw)
        mdc = f"---\ndescription: {desc}\nalwaysApply: false\n---\n\n{body_rw}"
        write_text(rules_dir / f"agentops-{mod.stem}.mdc", mdc)


def build_universal(core_dir: Path, out_dir: Path) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    core_os_root = rewrite_core_links(read_text(core_dir / "core-os.md"), "./.agents/skills")
    core_os_sub = rewrite_core_links(read_text(core_dir / "core-os.md"), "../.agents/skills")
    write_text(out_dir / "AGENTS.md", core_os_root)
    copy_skills(core_dir, out_dir / ".agents" / "skills", "../../../AGENTS.md", "../../../../AGENTS.md")
    write_text(out_dir / ".windsurfrules", core_os_root)
    write_text(out_dir / ".github" / "copilot-instructions.md", core_os_sub)
    write_text(out_dir / ".clinerules" / "agent-ops-os.md", core_os_sub)


def build_all(out_root: Path, lang: str = "en", include_zh_plugin: bool = True) -> None:
    logo_src = ROOT / "adapters" / "antigravity" / "assets" / "logo.svg"
    core_dir = ROOT / "core" / lang
    if not core_dir.is_dir():
        raise SystemExit(f"Missing core directory: {core_dir}")

    build_antigravity(core_dir, out_root / "antigravity", lang, logo_src)
    if include_zh_plugin and lang == "en":
        build_antigravity(ROOT / "core" / "zh", out_root / "antigravity-zh", "zh", logo_src)
    build_doc_and_skills(core_dir, out_root / "claude-code", "CLAUDE.md")
    build_doc_and_skills(core_dir, out_root / "codex", "AGENTS.md")
    build_cursor(core_dir, out_root / "cursor")
    build_doc_and_skills(core_dir, out_root / "gemini-cli", "GEMINI.md")
    build_universal(core_dir, out_root / "universal")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile AgentOps OS adapters from core/.")
    parser.add_argument("--lang", choices=["en", "zh"], default="en", help="Language for generated adapters.")
    parser.add_argument("--out", default=str(ROOT / "adapters"), help="Output directory.")
    parser.add_argument("--single-lang", action="store_true", help="Skip generating extra antigravity-zh bundle.")
    args = parser.parse_args()

    out_root = Path(args.out).resolve()
    build_all(out_root, lang=args.lang, include_zh_plugin=not args.single_lang)
    print(f"Built adapters (lang={args.lang}) into {out_root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
