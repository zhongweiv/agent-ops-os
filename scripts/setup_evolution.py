#!/usr/bin/env python3
"""Cross-platform personal weekly evolution scheduler generator for AgentOps OS.

Generates a local-only schedule that mines your own session logs and drafts updates for
~/.agent-ops-os/local-rules/personal-rules.md and evolution-local.md.
Never pushes to or modifies any upstream Git repository.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MINER_SCRIPT = (ROOT / "scripts" / "mine_evolution.py").resolve()

DAY_TO_CRON = {
    "sun": "0",
    "mon": "1",
    "tue": "2",
    "wed": "3",
    "thu": "4",
    "fri": "5",
    "sat": "6",
}
DAY_TO_SCHTASKS = {
    "sun": "SUN",
    "mon": "MON",
    "tue": "TUE",
    "wed": "WED",
    "thu": "THU",
    "fri": "FRI",
    "sat": "SAT",
}


def get_home_dir() -> Path:
    override = os.environ.get("AGENT_OPS_OS_HOME", "").strip()
    return Path(override).expanduser() if override else (Path.home() / ".agent-ops-os")


def build_prompt(lang: str, home_dir: Path, miner_path: Path) -> str:
    hp = home_dir.as_posix()
    mp = miner_path.as_posix()
    if lang == "zh":
        return (
            f"运行你本机私有的 AgentOps OS 每周自主进化流程（绝不修改或推送任何上游 Git 仓库）："
            f"1) 执行 `python {mp}` 增量扫描本机 Antigravity / Claude Code / Codex 会话日志，"
            f"生成已自动脱敏的候选周报至 `{hp}/reports/`；"
            f"2) 复核报告中标记为 HIGH 的个人习惯与高频纠偏信号，去重后将确实可复用的个人规则草稿追加到 "
            f"`{hp}/local-rules/personal-rules.md` 与 `{hp}/local-rules/evolution-local.md`；"
            f"3) 严格保护隐私，禁止写入邮箱、真实本地敏感路径、域名、密钥或 IP；"
            f"4) 若本周无值得新增的习惯规则，仅汇报「本周无新增」并结束。"
        )
    return (
        f"Run your private local AgentOps OS weekly self-evolution cycle (NEVER modify or push any upstream Git repo): "
        f"1) Execute `python {mp}` to incrementally scan local Antigravity, Claude Code, and Codex session logs and "
        f"write a redacted candidate report under `{hp}/reports/`; "
        f"2) Review HIGH signals for recurring personal habits or repeated corrections, deduplicate against existing rules, "
        f"and draft concise additions inside `{hp}/local-rules/personal-rules.md` and `{hp}/local-rules/evolution-local.md`; "
        f"3) Keep everything private and redacted (never include emails, tokens, secrets, or literal IPs); "
        f"4) If nothing new merits promotion this week, output a brief 'No changes this week' summary and stop."
    )


def build_antigravity(
    lang: str,
    tz: str,
    day: str,
    hour: int,
    home_dir: Path,
    out_dir: Path | None,
    reuse_conversation: bool = True,
) -> tuple[Path, str, str]:
    cron_dow = "*" if day == "daily" else DAY_TO_CRON[day]
    cron = f"CRON_TZ={tz} 0 {hour} * * {cron_dow}"
    cadence_en = "Every day" if day == "daily" else f"Every {day.upper()}"
    cadence_zh = "每天" if day == "daily" else f"每周 {day.upper()}"
    base_dir = out_dir if out_dir else (Path.home() / ".gemini" / "config" / "sidecars")
    target = base_dir / "personal-agent-ops-evolution" / "sidecar.json"
    miner_posix = MINER_SCRIPT.as_posix()
    hp = home_dir.as_posix()
    args_list = [cron]
    if reuse_conversation:
        args_list.append("--reuse-conversation")
    args_list.extend(
        [
            "agentapi",
            "new-conversation",
            "--model=pro",
            "--",
            build_prompt(lang, home_dir, MINER_SCRIPT),
        ]
    )
    payload = {
        "builtin": "schedule",
        "args": args_list,
        "restart_policy": "always",
        "display_name": "Personal AgentOps OS Evolution" if lang == "en" else "个人 AgentOps OS 自主进化",
        "description": (
            f"{cadence_en} at {hour:02d}:00 ({tz}), mines your local logs and drafts personal rule updates under {hp}/local-rules/."
            if lang == "en"
            else f"{cadence_zh} {hour:02d}:00 ({tz}) 增量扫描本机日志，并将脱敏个人习惯草稿沉淀至 {hp}/local-rules/。"
        ),
        "agent_permissions": {
            "access_grants": [
                f"command(python {miner_posix})",
                f"read_file({hp}/reports)",
                f"read_file({hp}/local-rules)",
                f"write_file({hp}/local-rules)",
            ]
        },
    }
    note = (
        "NOTE: Antigravity creates scheduled automations DISABLED by default.\n"
        "Open the Automations dashboard and enable 'Personal AgentOps OS Evolution' manually.\n"
        "This installer never edits config.json."
        if lang == "en"
        else "提示：Antigravity 新建定时自动化默认处于禁用状态。\n"
        "请在 Automations 面板手动启用「个人 AgentOps OS 每周进化」。本脚本不会修改 config.json。"
    )
    return target, json.dumps(payload, ensure_ascii=False, indent=2) + "\n", note


def build_windows_task(day: str, hour: int, home_dir: Path, out_dir: Path | None) -> tuple[Path, str, str]:
    base_dir = out_dir if out_dir else (home_dir / "schedules")
    target = base_dir / "run-personal-evolution.ps1"
    ps_body = (
        "$ErrorActionPreference = 'Stop'\n"
        f"$env:AGENT_OPS_OS_HOME = '{home_dir}'\n"
        f"python '{MINER_SCRIPT}'\n"
    )
    start_time = f"{hour:02d}:00"
    sched_part = "/SC DAILY" if day == "daily" else f"/SC WEEKLY /D {DAY_TO_SCHTASKS[day]}"
    cmd = (
        f'schtasks /Create /F {sched_part} '
        f'/TN "AgentOpsOS-PersonalEvolution" '
        f'/TR "pwsh -NoProfile -ExecutionPolicy Bypass -File \\"{target}\\"" '
        f"/ST {start_time}"
    )
    return target, ps_body, f"Register with Task Scheduler:\n  {cmd}"


def build_macos_launchd(day: str, hour: int, home_dir: Path, out_dir: Path | None) -> tuple[Path, str, str]:
    base_dir = out_dir if out_dir else (Path.home() / "Library" / "LaunchAgents")
    target = base_dir / "io.agentopsos.personal-evolution.plist"
    weekday_xml = "" if day == "daily" else f"    <key>Weekday</key>\n    <integer>{int(DAY_TO_CRON[day])}</integer>\n"
    log_dir = home_dir / "reports"
    plist = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>io.agentopsos.personal-evolution</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/env</string>
    <string>python3</string>
    <string>{MINER_SCRIPT}</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>AGENT_OPS_OS_HOME</key>
    <string>{home_dir}</string>
  </dict>
  <key>StartCalendarInterval</key>
  <dict>
{weekday_xml}    <key>Hour</key>
    <integer>{hour}</integer>
    <key>Minute</key>
    <integer>0</integer>
  </dict>
  <key>StandardOutPath</key>
  <string>{log_dir / "launchd.out.log"}</string>
  <key>StandardErrorPath</key>
  <string>{log_dir / "launchd.err.log"}</string>
</dict>
</plist>
"""
    uid = os.getuid() if hasattr(os, "getuid") else 501
    note = f"Enable with launchctl:\n  launchctl bootstrap gui/{uid} \"{target}\""
    return target, plist, note


def build_linux_cron(tz: str, day: str, hour: int, home_dir: Path, out_dir: Path | None) -> tuple[Path, str, str]:
    base_dir = out_dir if out_dir else (home_dir / "schedules")
    target = base_dir / "personal-evolution.cron"
    cron_dow = "*" if day == "daily" else DAY_TO_CRON[day]
    cron_line = (
        f"CRON_TZ={tz}\n"
        f"0 {hour} * * {cron_dow} AGENT_OPS_OS_HOME=\"{home_dir}\" python3 \"{MINER_SCRIPT}\" >> \"{home_dir}/reports/cron.log\" 2>&1\n"
    )
    note = f"Install into your user crontab:\n  (crontab -l 2>/dev/null | grep -v 'mine_evolution.py'; cat \"{target}\") | crontab -"
    return target, cron_line, note


def apply_schedule(client: str, target: Path, day: str, hour: int) -> int:
    if client == "antigravity":
        print("[info] Antigravity automations must be enabled manually inside the Automations dashboard.")
        return 0
    if client == "windows-task":
        sched_args = ["/SC", "DAILY"] if day == "daily" else ["/SC", "WEEKLY", "/D", DAY_TO_SCHTASKS[day]]
        cmd = [
            "schtasks",
            "/Create",
            "/F",
            *sched_args,
            "/TN",
            "AgentOpsOS-PersonalEvolution",
            "/TR",
            f'pwsh -NoProfile -ExecutionPolicy Bypass -File "{target}"',
            "/ST",
            f"{hour:02d}:00",
        ]
        return subprocess.call(cmd)
    if client == "macos-launchd":
        uid = str(os.getuid()) if hasattr(os, "getuid") else ""
        if not uid:
            print("[error] macOS launchd registration is only supported on macOS.", file=sys.stderr)
            return 1
        return subprocess.call(["launchctl", "bootstrap", f"gui/{uid}", str(target)])
    if client == "linux-cron":
        existing = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        kept = [ln for ln in (existing.stdout or "").splitlines() if "mine_evolution.py" not in ln]
        new_text = "\n".join(kept + [target.read_text(encoding="utf-8").strip()]) + "\n"
        proc = subprocess.run(["crontab", "-"], input=new_text, text=True)
        return proc.returncode
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Set up private weekly personal evolution on your own machine.")
    parser.add_argument(
        "--client",
        required=True,
        choices=["antigravity", "windows-task", "macos-launchd", "linux-cron"],
        help="Scheduler target platform.",
    )
    parser.add_argument("--lang", choices=["en", "zh"], default="en", help="Prompt language.")
    parser.add_argument("--tz", default="UTC", help="IANA timezone (e.g. Asia/Shanghai, America/New_York).")
    parser.add_argument("--day", choices=["daily", *DAY_TO_CRON.keys()], default="sun", help="Schedule cadence: weekly day (default: sun) or daily.")
    parser.add_argument("--hour", type=int, default=22, help="Hour of day (0-23).")
    parser.add_argument("--out-dir", default="", help="Optional override directory for generated schedule file.")
    parser.add_argument("--dry-run", action="store_true", help="Print target path and generated file without writing.")
    parser.add_argument("--apply", action="store_true", help="Register the generated OS schedule immediately (non-Antigravity).")
    parser.add_argument("--fresh-conversation", action="store_true", help="Antigravity only: start a new chat per weekly run instead of reusing one.")
    args = parser.parse_args()

    if not 0 <= args.hour <= 23:
        raise SystemExit("--hour must be between 0 and 23")

    home_dir = get_home_dir()
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else None

    if args.client == "antigravity":
        target, content, note = build_antigravity(
            args.lang, args.tz, args.day, args.hour, home_dir, out_dir, reuse_conversation=not args.fresh_conversation
        )
    elif args.client == "windows-task":
        target, content, note = build_windows_task(args.day, args.hour, home_dir, out_dir)
    elif args.client == "macos-launchd":
        target, content, note = build_macos_launchd(args.day, args.hour, home_dir, out_dir)
    else:
        target, content, note = build_linux_cron(args.tz, args.day, args.hour, home_dir, out_dir)

    if args.dry_run:
        print(f"[dry-run] Target: {target}")
        print(content.rstrip())
        print("\n" + note)
        return 0

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="\n")
    print(f"Wrote schedule file: {target}")
    print(note)

    if args.apply:
        return apply_schedule(args.client, target, args.day, args.hour)
    return 0


if __name__ == "__main__":
    sys.exit(main())
