#!/usr/bin/env python3
"""Lossless, idempotent multi-client installer and uninstaller for AgentOps OS.

Uses managed marker blocks (`<!-- agent-ops-os:start -->` ... `<!-- agent-ops-os:end -->`)
so every client loads rules out of the box without overwriting user rules, and uninstalling
strips only AgentOps OS blocks and allowlisted skill folders.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START_MARK = "<!-- agent-ops-os:start -->"
END_MARK = "<!-- agent-ops-os:end -->"
BLOCK_RE = re.compile(r"\n*" + re.escape(START_MARK) + r".*?" + re.escape(END_MARK) + r"\n*", re.S)


def default_skill_names(adapters_dir: Path | None) -> list[str]:
    names: set[str] = {"project-ops-playbook"}
    modules_dir = ROOT / "core" / "en" / "modules"
    if modules_dir.is_dir():
        for fp in modules_dir.glob("*.md"):
            names.add(fp.stem)
    if adapters_dir and (adapters_dir / "claude-code" / "skills").is_dir():
        for d in (adapters_dir / "claude-code" / "skills").iterdir():
            if d.is_dir():
                names.add(d.name)
    return sorted(names)


def copy_tree(src: Path, dst: Path) -> None:
    if not src.exists():
        raise SystemExit(f"Missing adapter source directory: {src}")
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        target = dst / item.name
        if item.is_dir():
            copy_tree(item, target)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)


def remove_skills(skills_dir: Path, allowlist: list[str]) -> int:
    removed = 0
    if not skills_dir.is_dir():
        return 0
    for name in allowlist:
        target = skills_dir / name
        if target.is_dir():
            shutil.rmtree(target)
            removed += 1
    # Clean empty skills dir only if completely empty
    try:
        if skills_dir.is_dir() and not any(skills_dir.iterdir()):
            skills_dir.rmdir()
    except OSError:
        pass
    return removed


def remove_file(path: Path) -> bool:
    if path.is_file():
        path.unlink()
        return True
    return False


def remove_dir(path: Path) -> bool:
    if path.is_dir():
        shutil.rmtree(path)
        return True
    return False


def upsert_managed_block(target_file: Path, body: str) -> str:
    block = f"{START_MARK}\n{body.strip()}\n{END_MARK}"
    target_file.parent.mkdir(parents=True, exist_ok=True)
    if not target_file.exists():
        target_file.write_text(block + "\n", encoding="utf-8", newline="\n")
        return "created"
    raw = target_file.read_text(encoding="utf-8", errors="ignore")
    exact_re = re.compile(re.escape(START_MARK) + r".*?" + re.escape(END_MARK), re.S)
    if exact_re.search(raw):
        updated = exact_re.sub(lambda _m: block, raw)
        target_file.write_text(updated, encoding="utf-8", newline="\n")
        return "updated"
    sep = "\n\n" if raw.strip() else ""
    target_file.write_text(raw.rstrip() + sep + block + "\n", encoding="utf-8", newline="\n")
    return "appended"


def remove_managed_block(target_file: Path) -> str:
    if not target_file.exists():
        return "absent"
    raw = target_file.read_text(encoding="utf-8", errors="ignore")
    if START_MARK not in raw or END_MARK not in raw:
        return "untouched"
    cleaned = BLOCK_RE.sub("\n\n", raw).strip()
    if not cleaned:
        target_file.unlink()
        return "deleted-empty"
    target_file.write_text(cleaned + "\n", encoding="utf-8", newline="\n")
    return "stripped"


def rewrite_project_core_links(core_text: str, skill_subdir: str) -> str:
    return core_text.replace("(./skills/", f"(./{skill_subdir}/")


def rewrite_project_skill_tree(skills_dir: Path, main_doc: str) -> None:
    if not skills_dir.is_dir():
        return
    old_skill = f"(../../{main_doc})"
    new_skill = f"(../../../{main_doc})"
    old_ref = f"(../../../{main_doc})"
    new_ref = f"(../../../../{main_doc})"
    for skill_md in skills_dir.glob("*/SKILL.md"):
        raw = skill_md.read_text(encoding="utf-8")
        if old_skill in raw:
            skill_md.write_text(raw.replace(old_skill, new_skill), encoding="utf-8", newline="\n")
    for ref_md in skills_dir.glob("*/references/*.md"):
        raw = ref_md.read_text(encoding="utf-8")
        if old_ref in raw:
            ref_md.write_text(raw.replace(old_ref, new_ref), encoding="utf-8", newline="\n")


def install_universal_into(src_dir: Path, project_dir: Path) -> None:
    skills_src = src_dir / ".agents" / "skills"
    if not skills_src.is_dir():
        skills_src = src_dir / "skills"
    copy_tree(skills_src, project_dir / ".agents" / "skills")
    s1 = upsert_managed_block(project_dir / "AGENTS.md", (src_dir / "AGENTS.md").read_text(encoding="utf-8"))
    s2 = upsert_managed_block(project_dir / ".windsurfrules", (src_dir / ".windsurfrules").read_text(encoding="utf-8"))
    s3 = upsert_managed_block(project_dir / ".github" / "copilot-instructions.md", (src_dir / ".github" / "copilot-instructions.md").read_text(encoding="utf-8"))
    cline_dst = project_dir / ".clinerules" / "agent-ops-os.md"
    cline_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_dir / ".clinerules" / "agent-ops-os.md", cline_dst)
    print(f"Installed Universal bundle (AGENTS.md {s1}, .windsurfrules {s2}, copilot-instructions.md {s3}, .clinerules/agent-ops-os.md)")


def install_one(tool: str, scope: str, adapters_dir: Path, home_dir: Path, project_dir: Path) -> None:
    if scope == "global":
        if tool == "antigravity":
            dest = home_dir / ".gemini" / "config" / "plugins" / "agent-ops-os"
            copy_tree(adapters_dir / "antigravity", dest)
            print(f"Installed Antigravity plugin: {dest}")
            return
        if tool == "claude":
            claude_dir = home_dir / ".claude"
            copy_tree(adapters_dir / "claude-code" / "skills", claude_dir / "skills")
            shutil.copy2(adapters_dir / "claude-code" / "CLAUDE.md", claude_dir / "CLAUDE.agent-ops-os.md")
            state = upsert_managed_block(claude_dir / "CLAUDE.md", "@~/.claude/CLAUDE.agent-ops-os.md")
            print(f"Installed Claude Code skills + CLAUDE.agent-ops-os.md (CLAUDE.md {state})")
            return
        if tool == "codex":
            codex_dir = home_dir / ".codex"
            copy_tree(adapters_dir / "codex" / "skills", codex_dir / "skills")
            state = upsert_managed_block(codex_dir / "AGENTS.md", (adapters_dir / "codex" / "AGENTS.md").read_text(encoding="utf-8"))
            print(f"Installed Codex skills + AGENTS.md managed block ({state})")
            return
        if tool == "gemini":
            gem_dir = home_dir / ".gemini"
            copy_tree(adapters_dir / "gemini-cli" / "skills", gem_dir / "skills")
            state = upsert_managed_block(gem_dir / "GEMINI.md", (adapters_dir / "gemini-cli" / "GEMINI.md").read_text(encoding="utf-8"))
            print(f"Installed Gemini CLI skills + GEMINI.md managed block ({state})")
            return
        if tool == "cursor":
            skills_src = adapters_dir / "cursor" / ".agents" / "skills"
            if not skills_src.is_dir():
                skills_src = adapters_dir / "cursor" / "skills"
            copy_tree(adapters_dir / "cursor" / ".cursor" / "rules", project_dir / ".cursor" / "rules")
            copy_tree(skills_src, project_dir / ".agents" / "skills")
            print(f"Installed Cursor rules (.cursor/rules/agentops-*.mdc) + .agents/skills/ in {project_dir}")
            return
        if tool == "universal":
            install_universal_into(adapters_dir / "universal", project_dir)
            return
        raise SystemExit(f"Unsupported tool: {tool}")

    if tool == "antigravity":
        dest = project_dir / ".agents" / "plugins" / "agent-ops-os"
        copy_tree(adapters_dir / "antigravity", dest)
        print(f"Installed Antigravity project plugin: {dest}")
    elif tool == "claude":
        copy_tree(adapters_dir / "claude-code" / "skills", project_dir / ".claude" / "skills")
        rewrite_project_skill_tree(project_dir / ".claude" / "skills", "CLAUDE.md")
        body = rewrite_project_core_links((adapters_dir / "claude-code" / "CLAUDE.md").read_text(encoding="utf-8"), ".claude/skills")
        state = upsert_managed_block(project_dir / "CLAUDE.md", body)
        print(f"Installed Claude Code project skills + CLAUDE.md ({state})")
    elif tool == "codex":
        copy_tree(adapters_dir / "codex" / "skills", project_dir / ".agents" / "skills")
        rewrite_project_skill_tree(project_dir / ".agents" / "skills", "AGENTS.md")
        body = rewrite_project_core_links((adapters_dir / "codex" / "AGENTS.md").read_text(encoding="utf-8"), ".agents/skills")
        state = upsert_managed_block(project_dir / "AGENTS.md", body)
        print(f"Installed Codex project skills + AGENTS.md ({state})")
    elif tool == "gemini":
        copy_tree(adapters_dir / "gemini-cli" / "skills", project_dir / ".agents" / "skills")
        rewrite_project_skill_tree(project_dir / ".agents" / "skills", "GEMINI.md")
        body = rewrite_project_core_links((adapters_dir / "gemini-cli" / "GEMINI.md").read_text(encoding="utf-8"), ".agents/skills")
        state = upsert_managed_block(project_dir / "GEMINI.md", body)
        print(f"Installed Gemini CLI project skills + GEMINI.md ({state})")
    elif tool == "cursor":
        skills_src = adapters_dir / "cursor" / ".agents" / "skills"
        if not skills_src.is_dir():
            skills_src = adapters_dir / "cursor" / "skills"
        copy_tree(adapters_dir / "cursor" / ".cursor" / "rules", project_dir / ".cursor" / "rules")
        copy_tree(skills_src, project_dir / ".agents" / "skills")
        print("Installed Cursor project rules (.cursor/rules/agentops-*.mdc) + .agents/skills/")
    elif tool == "universal":
        install_universal_into(adapters_dir / "universal", project_dir)
    else:
        raise SystemExit(f"Unsupported tool: {tool}")


def uninstall_one(tool: str, scope: str, home_dir: Path, project_dir: Path, allowlist: list[str]) -> None:
    if scope == "global":
        if tool == "antigravity":
            ok = remove_dir(home_dir / ".gemini" / "config" / "plugins" / "agent-ops-os")
            print(f"Uninstall Antigravity global plugin: {'removed' if ok else 'absent'}")
            return
        if tool == "claude":
            n = remove_skills(home_dir / ".claude" / "skills", allowlist)
            f_ok = remove_file(home_dir / ".claude" / "CLAUDE.agent-ops-os.md")
            b = remove_managed_block(home_dir / ".claude" / "CLAUDE.md")
            print(f"Uninstall Claude Code global: skills_removed={n}, bundle_removed={f_ok}, CLAUDE.md={b}")
            return
        if tool == "codex":
            n = remove_skills(home_dir / ".codex" / "skills", allowlist)
            b = remove_managed_block(home_dir / ".codex" / "AGENTS.md")
            print(f"Uninstall Codex global: skills_removed={n}, AGENTS.md={b}")
            return
        if tool == "gemini":
            n = remove_skills(home_dir / ".gemini" / "skills", allowlist)
            b = remove_managed_block(home_dir / ".gemini" / "GEMINI.md")
            print(f"Uninstall Gemini CLI global: skills_removed={n}, GEMINI.md={b}")
            return
        if tool == "cursor":
            removed_mdc = 0
            rdir = project_dir / ".cursor" / "rules"
            if rdir.is_dir():
                for fp in rdir.glob("agentops-*.mdc"):
                    fp.unlink()
                    removed_mdc += 1
            n = remove_skills(project_dir / ".agents" / "skills", allowlist)
            print(f"Uninstall Cursor: agentops_mdc_removed={removed_mdc}, skills_removed={n}")
            return
        if tool == "universal":
            uninstall_universal_from(project_dir, allowlist)
            return
        raise SystemExit(f"Unsupported tool: {tool}")

    if tool == "antigravity":
        ok = remove_dir(project_dir / ".agents" / "plugins" / "agent-ops-os")
        print(f"Uninstall Antigravity project plugin: {'removed' if ok else 'absent'}")
    elif tool == "claude":
        n = remove_skills(project_dir / ".claude" / "skills", allowlist)
        b = remove_managed_block(project_dir / "CLAUDE.md")
        print(f"Uninstall Claude Code project: skills_removed={n}, CLAUDE.md={b}")
    elif tool == "codex":
        n = remove_skills(project_dir / ".agents" / "skills", allowlist)
        b = remove_managed_block(project_dir / "AGENTS.md")
        print(f"Uninstall Codex project: skills_removed={n}, AGENTS.md={b}")
    elif tool == "gemini":
        n = remove_skills(project_dir / ".agents" / "skills", allowlist)
        b = remove_managed_block(project_dir / "GEMINI.md")
        print(f"Uninstall Gemini CLI project: skills_removed={n}, GEMINI.md={b}")
    elif tool == "cursor":
        removed_mdc = 0
        rdir = project_dir / ".cursor" / "rules"
        if rdir.is_dir():
            for fp in rdir.glob("agentops-*.mdc"):
                fp.unlink()
                removed_mdc += 1
        n = remove_skills(project_dir / ".agents" / "skills", allowlist)
        print(f"Uninstall Cursor project: agentops_mdc_removed={removed_mdc}, skills_removed={n}")
    elif tool == "universal":
        uninstall_universal_from(project_dir, allowlist)
    else:
        raise SystemExit(f"Unsupported tool: {tool}")


def uninstall_universal_from(project_dir: Path, allowlist: list[str]) -> None:
    s1 = remove_managed_block(project_dir / "AGENTS.md")
    s2 = remove_managed_block(project_dir / ".windsurfrules")
    s3 = remove_managed_block(project_dir / ".github" / "copilot-instructions.md")
    cl = remove_file(project_dir / ".clinerules" / "agent-ops-os.md")
    n = remove_skills(project_dir / ".agents" / "skills", allowlist)
    print(f"Uninstall Universal: AGENTS.md={s1}, .windsurfrules={s2}, copilot={s3}, clinerules_removed={cl}, skills_removed={n}")


def install_cli_launcher(ao_home: Path, repo_dir: Path) -> Path:
    """Create cross-platform `agentops` and `agentops.cmd` launchers under ~/.agent-ops-os/bin/."""
    bin_dir = ao_home / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    cli_py = (repo_dir / "scripts" / "agentops.py").resolve()

    sh_launcher = bin_dir / "agentops"
    sh_body = (
        "#!/usr/bin/env sh\n"
        "if command -v python3 >/dev/null 2>&1; then\n"
        f'  exec python3 "{cli_py.as_posix()}" "$@"\n'
        "fi\n"
        f'exec python "{cli_py.as_posix()}" "$@"\n'
    )
    sh_launcher.write_text(sh_body, encoding="utf-8", newline="\n")
    try:
        sh_launcher.chmod(0o755)
    except OSError:
        pass

    cmd_launcher = bin_dir / "agentops.cmd"
    cmd_body = (
        "@echo off\r\n"
        "where python >nul 2>nul\r\n"
        "if %errorlevel%==0 goto :run_python\r\n"
        "where py >nul 2>nul\r\n"
        "if %errorlevel%==0 goto :run_py\r\n"
        "echo Python 3 is required to run agentops. 1>&2\r\n"
        "exit /b 1\r\n"
        ":run_python\r\n"
        f'python "{cli_py}" %*\r\n'
        "exit /b %errorlevel%\r\n"
        ":run_py\r\n"
        f'py -3 "{cli_py}" %*\r\n'
        "exit /b %errorlevel%\r\n"
    )
    cmd_launcher.write_bytes(cmd_body.encode("utf-8"))
    return bin_dir


def remove_cli_launcher(ao_home: Path) -> bool:
    return remove_dir(ao_home / "bin")


def purge_home_data(home_dir: Path, ao_home: Path) -> None:
    for rel in ("local-rules", "reports", "schedules", "bin"):
        if remove_dir(ao_home / rel):
            print(f"Purged {ao_home / rel}")
    for fn in ("profile.json", "miner-state.json"):
        if remove_file(ao_home / fn):
            print(f"Purged {ao_home / fn}")
    sidecar = home_dir / ".gemini" / "config" / "sidecars" / "personal-agent-ops-evolution"
    if remove_dir(sidecar):
        print(f"Purged {sidecar} (Antigravity config.json untouched)")
    print("If you registered an OS scheduler, remove it with:")
    print('  Windows: schtasks /Delete /TN "AgentOpsOS-PersonalEvolution" /F')
    print('  macOS:   launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/io.agentopsos.personal-evolution.plist')
    print("  Linux:   crontab -l | grep -v 'mine_evolution.py' | crontab -")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install or losslessly uninstall AgentOps OS across 9 clients.")
    parser.add_argument("--action", choices=["install", "uninstall"], default="install")
    parser.add_argument("--tool", required=True, choices=["antigravity", "claude", "codex", "cursor", "gemini", "universal", "all"])
    parser.add_argument("--scope", required=True, choices=["global", "project"])
    parser.add_argument("--adapters-dir", default="")
    parser.add_argument("--repo-dir", default=str(ROOT), help="Path to AgentOps OS repo containing scripts/agentops.py.")
    parser.add_argument("--home-dir", default=str(Path.home()))
    parser.add_argument("--project-dir", default=".")
    parser.add_argument("--skill-names", default="", help="Comma-separated allowlist override for uninstall.")
    parser.add_argument("--purge-home", action="store_true", help="On uninstall, also remove ~/.agent-ops-os personal data and local schedule files.")
    args = parser.parse_args()

    home_dir = Path(args.home_dir).expanduser().resolve()
    project_dir = Path(args.project_dir).resolve()
    repo_dir = Path(args.repo_dir).expanduser().resolve()
    ao_home_env = os.environ.get("AGENT_OPS_OS_HOME", "").strip()
    ao_home = Path(ao_home_env).expanduser().resolve() if ao_home_env else (home_dir / ".agent-ops-os")
    adapters_dir = Path(args.adapters_dir).resolve() if args.adapters_dir else None
    targets = ["antigravity", "claude", "codex", "cursor", "gemini", "universal"] if args.tool == "all" else [args.tool]

    if args.action == "install":
        if not adapters_dir:
            raise SystemExit("--adapters-dir is required for install")
        for t in targets:
            install_one(t, args.scope, adapters_dir, home_dir, project_dir)
        if args.scope == "global":
            bin_dir = install_cli_launcher(ao_home, repo_dir)
            print(f"Installed agentops CLI launcher: {bin_dir}")
        return 0

    allowlist = [s.strip() for s in args.skill_names.split(",") if s.strip()] if args.skill_names else default_skill_names(adapters_dir)
    for t in targets:
        uninstall_one(t, args.scope, home_dir, project_dir, allowlist)
    if args.tool == "all" and args.scope == "global":
        if remove_cli_launcher(ao_home):
            print(f"Removed agentops CLI launcher: {ao_home / 'bin'}")
    if args.purge_home:
        purge_home_data(home_dir, ao_home)
    else:
        print("Preserved ~/.agent-ops-os/local-rules/ (personal-rules.md, evolution-local.md, profile.json). Pass --purge to remove them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
