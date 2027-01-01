#!/usr/bin/env python3
"""Unified CLI entry point for AgentOps OS.

Provides a single `agentops` command that works from any project directory:
  agentops init | refactor | spawn | doctor | audit-track -> bootstrap_project.py
  agentops send | transition | reply | show | close | relay | status -> ticket_bus.py
  agentops evolve                             -> mine_evolution.py
  agentops schedule                           -> setup_evolution.py
  agentops verify                             -> verify_install.py
  agentops update                             -> git pull + rebuild + install_helper.py
  agentops uninstall                          -> install_helper.py --action uninstall
  agentops --version                          -> print version string

Pure Python 3 standard library.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VERSION = "2.0.0"
SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent

BOOTSTRAP_CMDS = {"init", "refactor", "spawn", "doctor", "audit-track"}
BUS_CMDS = {"send", "transition", "reply", "show", "close", "relay", "status"}


def run_script(script_name: str, argv: list[str]) -> int:
    script = SCRIPTS_DIR / script_name
    if not script.is_file():
        print(f"[error] Missing script: {script}", file=sys.stderr)
        return 1
    cmd = [sys.executable, str(script), *argv]
    return subprocess.call(cmd)


def cmd_update(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="agentops update", description="Pull latest AgentOps OS and refresh installed client adapters.")
    parser.add_argument("--tool", default="antigravity", choices=["antigravity", "claude", "codex", "cursor", "gemini", "universal", "all"])
    parser.add_argument("--lang", default="en", choices=["en", "zh"])
    parser.add_argument("--scope", default="global", choices=["global", "project"])
    parser.add_argument("--project", default=".")
    parser.add_argument("--skip-pull", action="store_true", help="Skip git pull (rebuild from local repo only).")
    args = parser.parse_args(argv)

    if not args.skip_pull and (REPO_ROOT / ".git").exists():
        rc = subprocess.call(["git", "-C", str(REPO_ROOT), "pull", "--ff-only"])
        if rc != 0:
            print("[error] git pull --ff-only failed.", file=sys.stderr)
            return rc

    home_dir = Path.home()
    with tempfile.TemporaryDirectory(prefix="agentops-update-") as td:
        out_adapters = Path(td) / "adapters"
        rc = subprocess.call([
            sys.executable,
            str(SCRIPTS_DIR / "build_adapters.py"),
            "--lang", args.lang,
            "--out", str(out_adapters),
            "--single-lang",
        ])
        if rc != 0:
            return rc
        return subprocess.call([
            sys.executable,
            str(SCRIPTS_DIR / "install_helper.py"),
            "--action", "install",
            "--tool", args.tool,
            "--scope", args.scope,
            "--adapters-dir", str(out_adapters),
            "--home-dir", str(home_dir),
            "--project-dir", str(Path(args.project).resolve()),
            "--repo-dir", str(REPO_ROOT),
        ])


def cmd_uninstall(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="agentops uninstall", description="Losslessly remove AgentOps OS managed blocks and skills.")
    parser.add_argument("--tool", default="all", choices=["antigravity", "claude", "codex", "cursor", "gemini", "universal", "all"])
    parser.add_argument("--scope", default="global", choices=["global", "project"])
    parser.add_argument("--project", default=".")
    parser.add_argument("--purge", action="store_true", help="Also remove ~/.agent-ops-os personal overlay, reports, and launcher bin.")
    args = parser.parse_args(argv)

    cmd = [
        sys.executable,
        str(SCRIPTS_DIR / "install_helper.py"),
        "--action", "uninstall",
        "--tool", args.tool,
        "--scope", args.scope,
        "--home-dir", str(Path.home()),
        "--project-dir", str(Path(args.project).resolve()),
        "--repo-dir", str(REPO_ROOT),
    ]
    if args.purge:
        cmd.append("--purge-home")
    return subprocess.call(cmd)


def print_help() -> None:
    print(
        f"""AgentOps OS CLI v{VERSION}

Usage:
  agentops <command> [options]

Project Lifecycle:
  init       Initialize a new project (Coordinator first, Dev second)
  refactor   Audit and refactor a legacy project safely (zero deletes)
  spawn      Coordinator-only: add a deduplicated specialist/feature track
  doctor     1-second health check (zones, gitignore, conflicts, MECE, DAG, tickets)
  audit-track Coordinator 6-dimension single-track deep audit & course correction

Zero-Copy Ticket Bus:
  send       Create REQ-XX ticket, sync control tower, auto-push via agentapi
  transition Advance state (AUDITED / APPROVED / VERIFIED / BLOCKED)
  reply      Submit DONE/BLOCKED receipt and notify sender
  show       Print ticket details (works when IDE read_file ignores .local/)
  close      Mark ticket CLOSED after independent verification
  relay      Re-push pending_relay tickets from a main-workspace track
  status     Show deterministic open/stale ticket status

Self-Evolution & Lifecycle:
  evolve     Stream local logs and emit redacted weekly candidates
  schedule   Generate local-only weekly (or daily) schedule (Antigravity/OS)
  verify     Verify installed client layouts, links, frontmatter, and budgets
  update     Pull latest upstream OS and refresh client adapters losslessly
  uninstall  Remove only managed blocks and allowlisted skills (--purge optional)

Options:
  -v, --version  Show version and exit
  -h, --help     Show this help and exit

Run `agentops <command> --help` for detailed flags."""
    )


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in {"-h", "--help", "help"}:
        print_help()
        return 0
    if args[0] in {"-v", "--version", "version"}:
        print(f"agentops {VERSION}")
        return 0

    cmd, rest = args[0], args[1:]
    if cmd in BOOTSTRAP_CMDS:
        return run_script("bootstrap_project.py", [cmd, *rest])
    if cmd in BUS_CMDS:
        return run_script("ticket_bus.py", [cmd, *rest])
    if cmd == "evolve":
        return run_script("mine_evolution.py", rest)
    if cmd == "schedule":
        return run_script("setup_evolution.py", rest)
    if cmd == "verify":
        return run_script("verify_install.py", rest)
    if cmd == "update":
        return cmd_update(rest)
    if cmd == "uninstall":
        return cmd_uninstall(rest)

    print(f"Unknown command: {cmd}\n", file=sys.stderr)
    print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
