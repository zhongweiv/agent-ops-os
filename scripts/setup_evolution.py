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


PRESET_WAVE_ROLES = {
    "minimal": ["dev", "coordinator"],
    "engineering": ["debug", "infra", "dev", "coordinator"],
    "full-ops": ["debug", "infra", "mail", "ads", "ops", "seo", "dist", "dev", "coordinator"],
}

ROLE_WAVE_META = {
    "debug": (1, [], "09:00", "09:00"),
    "infra": (1, [], None, "09:05"),
    "mail": (1, [], "09:30,14:30,20:30", "09:20"),
    "ads": (1, [], "10:00,16:00,22:00", "09:30"),
    "ops": (2, ["debug", "mail", "ads"], "10:30", "09:50"),
    "seo": (3, ["ads", "ops", "debug"], "11:00", "10:20"),
    "dist": (3, ["mail", "debug"], "11:30", "10:35"),
    "dev": (3, ["debug", "ops"], None, "10:50"),
    "coordinator": (4, ["debug", "infra", "mail", "ads", "ops", "seo", "dist", "dev"], None, "12:00"),
}


def _hhmm_to_min(hhmm: str) -> int:
    h, m = hhmm.split(":", 1)
    return int(h) * 60 + int(m)


def _job_prompt(role: str, tier: str, lang: str, tz: str) -> str:
    if lang == "zh":
        if tier == "daily_radar":
            return (
                f"【Wave {ROLE_WAVE_META[role][0]} 每日轻感知｜{role}】"
                f"先查本线 `.local/roles/{role}-os.md` 与上游 `.local/signals/` 水位。"
                f"若无在投预算/无新增异常信号则静默记录并快速退出（严禁空转刷屏）；"
                f"若有真信号，更新 `.local/signals/{role}.json` 并在需要跨线时走 `agentops send`。"
            )
        if tier == "midweek_audit":
            return (
                f"【Wave 4 周四中盘纠偏｜coordinator】"
                f"执行 `agentops relay` 收拢滞留工单，运行 `agentops audit-track --project . --role all` "
                f"检查各线止损线、删除弃用/空转定时（不留停用堆砌）并纠偏跑偏指标；发现异常直推纠偏单。"
            )
        return (
            f"【Wave {ROLE_WAVE_META[role][0]} 周一深度复盘与边界扩张｜{role}（{tz}）】"
            f"先读取全部上游 `.local/signals/` 与 `.local/roles/{role}-os.md`；"
            f"按 7 步专家闭环执行：复盘上周真实北极星数据、联网调研外部一线新打法/热点、"
            f"做 6 维断层尸检并淘汰连续两轮零产出动作、刷新 14 天 60/20/20 滚动计划与 ICE 扩张池、"
            f"输出最新 `.local/signals/{role}.json` 供下游波次消费。"
        )
    if tier == "daily_radar":
        return (
            f"[Wave {ROLE_WAVE_META[role][0]} Daily Light Radar | {role}] "
            f"Read `.local/roles/{role}-os.md` and upstream `.local/signals/`. "
            f"Exit silently when active spend is 0 or no new signal exists; otherwise update `.local/signals/{role}.json` "
            f"and route actionable items via `agentops send`."
        )
    if tier == "midweek_audit":
        return (
            "[Wave 4 Thursday Mid-Week Course-Correction | coordinator] "
            "Run `agentops relay`, execute `agentops audit-track --project . --role all`, "
            "check stop-loss lines, delete deprecated or idle schedules cleanly instead of leaving disabled clutter, and issue COURSE_CORRECTION tickets on drift."
        )
    return (
        f"[Wave {ROLE_WAVE_META[role][0]} Monday Deep Review & Expansion | {role} ({tz})] "
        f"Read upstream `.local/signals/` and `.local/roles/{role}-os.md`. "
        f"Run the 7-stage expert loop: evaluate North Star outcomes, research current external best practices, "
        f"autopsy failures across 6 dimensions, kill stalled zero-ROI habits, refresh your 14-day 60/20/20 rolling plan "
        f"and ICE backlog, and publish `.local/signals/{role}.json` for downstream waves."
    )


def build_wave_schedule(
    project_dir: Path,
    preset: str,
    cadence: str,
    tz: str,
    lang: str,
    client: str,
    roles_override: str = "",
) -> tuple[Path, dict, list[tuple[Path, str]]]:
    if roles_override.strip():
        roles = [r.strip().lower() for r in roles_override.split(",") if r.strip().lower() in ROLE_WAVE_META]
    else:
        resolved_preset = preset
        if resolved_preset == "auto":
            sys.path.insert(0, str(ROOT / "scripts"))
            import bootstrap_project as bp  # noqa: E402
            resolved_preset = bp.default_preset_for_type(bp.detect_app_type(project_dir))
        roles = list(PRESET_WAVE_ROLES[resolved_preset])

    enabled_set = set(roles)
    jobs: list[dict] = []

    for role in sorted(roles, key=lambda r: (ROLE_WAVE_META[r][0], ROLE_WAVE_META[r][3])):
        wave, deps, daily_times, weekly_time = ROLE_WAVE_META[role]
        active_deps = [d for d in deps if d in enabled_set]
        if cadence == "daily":
            times = daily_times or weekly_time
        else:
            times = daily_times
        if times:
            hours_list = times.split(",")
            first_min = _hhmm_to_min(hours_list[0])
            hrs = sorted({str(int(t.split(":")[0])) for t in hours_list})
            mins_set = sorted({int(t.split(":")[1]) for t in hours_list})
            minute_field = str(mins_set[0]) if len(mins_set) == 1 else ",".join(str(m) for m in mins_set)
            cron_expr = f"CRON_TZ={tz} {minute_field} {','.join(hrs)} * * *"
            jobs.append({
                "id": f"{project_dir.name.lower()}-w{wave}-{role}-daily",
                "owner_role": role,
                "wave": wave,
                "upstream_deps": active_deps,
                "tier": "daily_radar",
                "times": times,
                "minute_of_day": first_min,
                "cron": cron_expr,
                "enabled": True,
                "prompt": _job_prompt(role, "daily_radar", lang, tz),
            })

        w_min = _hhmm_to_min(weekly_time)
        wh, wm = weekly_time.split(":", 1)
        jobs.append({
            "id": f"{project_dir.name.lower()}-w{wave}-{role}-mon-deep",
            "owner_role": role,
            "wave": wave,
            "upstream_deps": active_deps,
            "tier": "weekly_deep",
            "times": weekly_time,
            "minute_of_day": w_min,
            "cron": f"CRON_TZ={tz} {int(wm)} {int(wh)} * * 1",
            "enabled": True,
            "prompt": _job_prompt(role, "weekly_deep", lang, tz),
        })

    if "coordinator" in enabled_set:
        jobs.append({
            "id": f"{project_dir.name.lower()}-w4-coordinator-thu-audit",
            "owner_role": "coordinator",
            "wave": 4,
            "upstream_deps": [],
            "tier": "midweek_audit",
            "times": "11:00",
            "minute_of_day": _hhmm_to_min("11:00"),
            "cron": f"CRON_TZ={tz} 0 11 * * 4",
            "enabled": True,
            "prompt": _job_prompt("coordinator", "midweek_audit", lang, tz),
        })

    sched_dir = project_dir / ".local" / "schedules"
    plan_path = sched_dir / "wave-plan.json"
    plan = {
        "schema_version": 2,
        "project": project_dir.name,
        "preset": preset,
        "cadence": cadence,
        "timezone": tz,
        "client": client,
        "roles": roles,
        "jobs": jobs,
    }
    artifacts: list[tuple[Path, str]] = []
    if client == "antigravity":
        for job in jobs:
            spec = {
                "builtin": "schedule",
                "args": [
                    job["cron"],
                    "--reuse-conversation",
                    "agentapi",
                    "new-conversation",
                    "--model=pro" if job["owner_role"] == "coordinator" else "--model=flash",
                    "--",
                    job["prompt"],
                ],
                "restart_policy": "always",
                "display_name": f"{project_dir.name} W{job['wave']} {job['owner_role']} ({job['tier']})",
                "description": f"Owner: {job['owner_role']} | Wave {job['wave']} | {job['times']} ({tz})",
            }
            artifacts.append((sched_dir / f"{job['id']}.json", json.dumps(spec, ensure_ascii=False, indent=2) + "\n"))
    elif client == "linux-cron":
        cron_lines = [f"# AgentOps OS 4-Wave DAG ({project_dir.name}, cadence={cadence}, tz={tz})"]
        for job in jobs:
            cron_lines.append(f"# {job['id']} (owner={job['owner_role']}, wave={job['wave']}) -> {job['cron']}")
        artifacts.append((sched_dir / "project-waves.cron", "\n".join(cron_lines) + "\n"))
    elif client == "windows-task":
        ps_lines = [f"# AgentOps OS 4-Wave DAG ({project_dir.name}, cadence={cadence}, tz={tz})"]
        for job in jobs:
            ps_lines.append(f"Write-Host '[{job['id']}] Wave {job['wave']} Owner={job['owner_role']} {job['cron']}'")
        artifacts.append((sched_dir / "project-waves.ps1", "\n".join(ps_lines) + "\n"))
    else:
        plist_note = json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
        artifacts.append((sched_dir / "project-waves-launchd.json", plist_note))
    return plan_path, plan, artifacts


def main() -> int:
    parser = argparse.ArgumentParser(description="Set up private weekly personal evolution or 4-wave project DAG schedules.")
    parser.add_argument(
        "--mode",
        choices=["evolution", "project-waves"],
        default="evolution",
        help="Generate personal evolution schedule (default) or 4-wave project DAG cadence.",
    )
    parser.add_argument(
        "--client",
        required=True,
        choices=["antigravity", "windows-task", "macos-launchd", "linux-cron"],
        help="Scheduler target platform.",
    )
    parser.add_argument("--project", default=".", help="Project root (used with --mode project-waves).")
    parser.add_argument("--preset", choices=["auto", "minimal", "engineering", "full-ops"], default="auto")
    parser.add_argument("--cadence", choices=["balanced", "daily"], default="balanced", help="balanced (Scheme A) or daily (Scheme B).")
    parser.add_argument("--roles", default="", help="Optional comma-separated role override for project-waves.")
    parser.add_argument("--lang", choices=["en", "zh"], default="en", help="Prompt language.")
    parser.add_argument("--tz", default="UTC", help="IANA timezone (e.g. Asia/Shanghai, America/New_York).")
    parser.add_argument("--day", choices=["daily", *DAY_TO_CRON.keys()], default="sun", help="Schedule cadence: weekly day (default: sun) or daily.")
    parser.add_argument("--hour", type=int, default=22, help="Hour of day (0-23).")
    parser.add_argument("--out-dir", default="", help="Optional override directory for generated schedule file.")
    parser.add_argument("--dry-run", action="store_true", help="Print target path and generated file without writing.")
    parser.add_argument("--apply", action="store_true", help="Register the generated OS schedule immediately (non-Antigravity).")
    parser.add_argument("--fresh-conversation", action="store_true", help="Antigravity only: start a new chat per weekly run instead of reusing one.")
    args = parser.parse_args()

    if args.mode == "project-waves":
        project_dir = Path(args.project).resolve()
        if not project_dir.is_dir():
            raise SystemExit(f"Project directory does not exist: {project_dir}")
        plan_path, plan, artifacts = build_wave_schedule(
            project_dir, args.preset, args.cadence, args.tz, args.lang, args.client, args.roles
        )
        if args.dry_run:
            print(f"[dry-run] Would write {plan_path} ({len(plan['jobs'])} jobs, cadence={args.cadence})")
            for j in plan["jobs"]:
                print(f"  W{j['wave']} {j['tier']:14s} {j['owner_role']:12s} {j['times']:16s} deps={j['upstream_deps']}")
            return 0
        plan_path.parent.mkdir(parents=True, exist_ok=True)
        plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        for fp, content in artifacts:
            fp.write_text(content, encoding="utf-8", newline="\n")
        print(f"Wrote 4-wave DAG plan: {plan_path} ({len(plan['jobs'])} jobs, {len(artifacts)} schedule artifact(s))")
        print("Live host automations were NOT modified automatically; review and activate desired jobs explicitly.")
        return 0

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
