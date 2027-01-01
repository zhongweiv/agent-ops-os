#!/usr/bin/env python3
"""Cross-project incremental evolution miner for Antigravity, Claude Code, and Codex logs.

Streams files line-by-line with bounded per-file read caps so multi-GB logs never spike memory.
Strictly read-only on source logs and writes redacted candidate reports outside any Git repo.
"""

from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT / "templates"
MAX_BYTES_PER_FILE = 32 * 1024 * 1024  # 32 MB bounded incremental window per run

USER_LINE_HINT = re.compile(rb'(?:"USER_INPUT"|"role"\s*:\s*"user"|"type"\s*:\s*"user")', re.I)
USER_REQ_RE = re.compile(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", re.S)
NOISE_PREFIXES = ("你是 ", "请先只读", "【跨线", "[Cross-Track", "# AGENTS.md", "<user_instructions>")

BUILTIN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("rule_mandate", re.compile(r"(定成规范|全局规范|全局规则|以后都|以后不要|永久生效|always do|make this a rule|never do this again|from now on)", re.I)),
    ("missed_check", re.compile(r"(没有先审查|没先查|忘了|漏了|又漏|已经做了|别盲目|you didn't check|forgot to|missed|already done)", re.I)),
    ("receipt_loop", re.compile(r"(回执|闭环|交接|转发|搞混|混乱|来回传|receipt|handover|handoff|confusing)", re.I)),
    ("procrastination", re.compile(r"(不要.*以后|别.*选做|不要.*可做|立即执行|不要拖|don't defer|stop saying optional)", re.I)),
    ("ux_visual", re.compile(r"(抖动|溢出|错位|留白|宽屏|手机|太累|没倒计时|layout shift|overflow|misaligned|mobile)", re.I)),
    ("quality_risk", re.compile(r"(报错|泄漏|泄露|回滚|停机|重复|封号|拒审|403|502|leak|downtime|duplicate|blocked|rejected)", re.I)),
    ("personal_habit", re.compile(r"(我习惯|我喜欢|以后回复|简洁一点|别废话|不要太长|直接给|prefer|always use|stick to|my style|keep answers|too verbose|too terse)", re.I)),
    ("growth_win", re.compile(r"(有效|破零|首充|翻倍|转化高|跑通|放量|converted|first paid|high roi|winning channel|scale up|traction)", re.I)),
    ("strategy_cull", re.compile(r"(停发|停投|淘汰|砍掉|没效果|零转化|零产出|空转|不合适|kill|stop posting|pause campaign|zero conversion|idle patrol|deprecated)", re.I)),
    ("role_drift", re.compile(r"(被动|不主动|没承担|职责|重管|两个对话|管同一|倒挂|生搬硬套|passive|overlap|duplicate owner|inverted schedule|wrong track|copy[- ]paste tactic)", re.I)),
]

OFFENSIVE_CATEGORIES = {"growth_win", "strategy_cull", "role_drift"}

BUILTIN_LAYER_HINTS: dict[str, str] = {
    "rule_mandate": "Layer A / C or Personal Overlay",
    "missed_check": "Layer A / Playbook 02",
    "receipt_loop": "Layer A / Playbook 01 / agentops-bus",
    "procrastination": "Layer A",
    "ux_visual": "Playbook 04",
    "quality_risk": "Playbook 03 / 05",
    "personal_habit": "Personal Overlay (~/.agent-ops-os/local-rules/personal-rules.md)",
    "growth_win": "Offensive Loop / Playbook 08 & .local/roles/<role>-os.md",
    "strategy_cull": "Offensive Loop / Kill-List in .local/roles/<role>-os.md",
    "role_drift": "Governance / role-mastery & agentops audit-track",
}

BUILTIN_REDACT_RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "<EMAIL>"),
    (re.compile(r"https?://[^\s)\]>'\"]+"), "<URL>"),
    (re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+"), "<HOME>"),
    (re.compile(r"(?:/Users/|/home/)[^/\s]+"), "<HOME>"),
    (re.compile(r"(?:sk-[A-Za-z0-9]{12,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|rk_live_\S+|pk_live_\S+)"), "<SECRET>"),
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"), "<IP>"),
]


def get_home_dir() -> Path:
    override = os.environ.get("AGENT_OPS_OS_HOME", "").strip()
    return Path(override).expanduser() if override else (Path.home() / ".agent-ops-os")


def init_profile(home_dir: Path) -> int:
    local_rules = home_dir / "local-rules"
    pairs = [
        (TEMPLATES_DIR / "evolution-profile.example.json", home_dir / "profile.json"),
        (TEMPLATES_DIR / "personal-rules.template.md", local_rules / "personal-rules.md"),
        (TEMPLATES_DIR / "evolution-local.template.md", local_rules / "evolution-local.md"),
    ]
    for src, dst in pairs:
        if dst.exists():
            print(f"kept    {dst}")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        print(f"created {dst}")
    (home_dir / "reports").mkdir(parents=True, exist_ok=True)
    return 0


def load_profile(profile_path: Path) -> dict:
    if not profile_path.exists():
        return {}
    try:
        raw = json.loads(profile_path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[warn] Failed to parse profile {profile_path}: {exc}; using defaults.", file=sys.stderr)
        return {}


def compile_patterns(profile: dict) -> tuple[list[tuple[str, re.Pattern[str]]], dict[str, str]]:
    patterns: list[tuple[str, re.Pattern[str]]] = []
    hints = dict(BUILTIN_LAYER_HINTS)
    if profile.get("include_builtin_patterns", True):
        patterns.extend(BUILTIN_PATTERNS)
    for entry in profile.get("custom_signal_patterns", []):
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("name", "")).strip()
        if not name:
            continue
        if entry.get("layer_hint"):
            hints[name] = str(entry["layer_hint"])
        raw_pats = entry.get("patterns", [])
        if isinstance(raw_pats, str):
            raw_pats = [raw_pats]
        for idx, pat_str in enumerate(raw_pats):
            if not isinstance(pat_str, str) or not pat_str.strip():
                continue
            try:
                patterns.append((name, re.compile(pat_str, re.I)))
            except re.error as exc:
                print(f"[warn] Skipping invalid regex '{name}[{idx}]': {exc}", file=sys.stderr)
    return patterns, hints


def compile_redactions(profile: dict) -> list[tuple[re.Pattern[str], str]]:
    rules = list(BUILTIN_REDACT_RULES)
    for entry in profile.get("custom_redactions", []):
        if not isinstance(entry, dict):
            continue
        pat_str = str(entry.get("pattern", "")).strip()
        repl = str(entry.get("replacement", "<REDACTED>"))
        if not pat_str:
            continue
        try:
            rules.append((re.compile(pat_str, re.I), repl))
        except re.error as exc:
            print(f"[warn] Skipping invalid custom redaction '{pat_str}': {exc}", file=sys.stderr)
    return rules


def redact(text: str, rules: list[tuple[re.Pattern[str], str]]) -> str:
    out = re.sub(r"\s+", " ", text).strip()
    for pat, repl in rules:
        out = pat.sub(repl, out)
    return out[:180]


def discover_sources(extra_paths: list[str], include_builtin_sources: bool = True) -> list[tuple[str, Path]]:
    home = Path.home()
    sources: list[tuple[str, Path]] = []
    seen: set[Path] = set()

    def add(stype: str, p: Path) -> None:
        try:
            rp = p.resolve()
        except OSError:
            return
        if rp not in seen and rp.is_file():
            seen.add(rp)
            sources.append((stype, rp))

    if include_builtin_sources:
        ag_brain = home / ".gemini" / "antigravity" / "brain"
        if ag_brain.exists():
            for p in ag_brain.glob("*/.system_generated/logs/transcript.jsonl"):
                add("antigravity", p)
        claude_dir = home / ".claude" / "projects"
        if claude_dir.exists():
            for p in claude_dir.rglob("*.jsonl"):
                add("claude-code", p)
        codex_dir = home / ".codex" / "sessions"
        if codex_dir.exists():
            for p in codex_dir.rglob("*.jsonl"):
                add("codex", p)

    for raw in extra_paths:
        if not isinstance(raw, str) or not raw.strip():
            continue
        target = Path(raw).expanduser()
        if not target.exists():
            continue
        if target.is_file():
            add("custom", target)
        elif target.is_dir():
            for p in target.rglob("*.jsonl"):
                add("custom", p)

    return sorted(sources, key=lambda x: str(x[1]))


def flatten_content(val) -> str:
    if isinstance(val, str):
        return val
    if isinstance(val, list):
        parts: list[str] = []
        for x in val:
            if isinstance(x, dict):
                t = x.get("text")
                if isinstance(t, str):
                    parts.append(t)
        return " ".join(parts)
    return ""


def extract_user_text(source_type: str, obj: dict) -> str:
    if not isinstance(obj, dict):
        return ""
    raw = ""
    if source_type == "antigravity":
        if obj.get("type") == "USER_INPUT" or "user" in str(obj.get("role", "")).lower():
            raw = flatten_content(obj.get("content") or obj.get("text") or obj.get("message") or "")
    elif source_type == "codex":
        pl = obj.get("payload") if isinstance(obj.get("payload"), dict) else obj
        if str(pl.get("role", "")).lower() == "user":
            raw = flatten_content(pl.get("content", ""))
    elif source_type == "claude-code":
        if str(obj.get("type", "")).lower() == "user" or str(obj.get("role", "")).lower() == "user":
            msg = obj.get("message", obj.get("content", ""))
            raw = flatten_content(msg.get("content", "") if isinstance(msg, dict) else msg)
    else:
        if obj.get("type") == "USER_INPUT":
            raw = flatten_content(obj.get("content", ""))
        else:
            pl = obj.get("payload") if isinstance(obj.get("payload"), dict) else obj
            if str(pl.get("role", "")).lower() == "user" or str(obj.get("type", "")).lower() == "user":
                msg = pl.get("message", pl.get("content", ""))
                raw = flatten_content(msg.get("content", "") if isinstance(msg, dict) else msg)

    if not raw:
        return ""
    m = USER_REQ_RE.search(raw)
    if m:
        raw = m.group(1)
    raw = raw.strip()
    if "<CONTEXT_SUMMARY>" in raw or any(raw.startswith(pfx) for pfx in NOISE_PREFIXES):
        return ""
    return raw


def load_state(state_file: Path) -> dict[str, int]:
    if not state_file.exists():
        return {}
    try:
        data = json.loads(state_file.read_text(encoding="utf-8"))
        return data.get("offsets", {}) if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_state(state_file: Path, offsets: dict[str, int]) -> None:
    state_file.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "offsets": offsets,
    }
    state_file.write_text(json.dumps(payload, indent=2), encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Incrementally stream local agent logs for personal or universal evolution candidates."
    )
    parser.add_argument("--init-profile", action="store_true", help="Initialize ~/.agent-ops-os/profile.json and local overlays safely.")
    parser.add_argument("--profile", default="", help="Optional explicit path to profile.json.")
    parser.add_argument("--dry-run", action="store_true", help="Scan without updating cursor or writing report.")
    parser.add_argument("--since-days", type=int, default=None, help="Only inspect files modified in the last N days on first run.")
    parser.add_argument("--only-extra", action="store_true", help="Scan only extra_log_paths from profile.json.")
    parser.add_argument("--max-mb-per-file", type=int, default=32, help="Bounded incremental tail window per file (MB).")
    args = parser.parse_args()

    home_dir = get_home_dir()
    if args.init_profile:
        return init_profile(home_dir)

    state_file = home_dir / "miner-state.json"
    reports_dir = home_dir / "reports"
    profile_path = Path(args.profile).expanduser() if args.profile else (home_dir / "profile.json")
    profile = load_profile(profile_path)
    profile_loaded = profile_path.exists() and bool(profile)

    since_days = args.since_days if args.since_days is not None else int(profile.get("since_days", 7))
    min_convs = max(1, int(profile.get("min_distinct_conversations", 2)))
    max_bytes = max(1, args.max_mb_per_file) * 1024 * 1024
    patterns, layer_hints = compile_patterns(profile)
    redact_rules = compile_redactions(profile)
    extra_paths = profile.get("extra_log_paths", []) if isinstance(profile.get("extra_log_paths"), list) else []
    include_builtin_sources = (not args.only_extra) and bool(profile.get("include_builtin_sources", True))

    offsets = load_state(state_file)
    new_offsets = dict(offsets)
    cutoff = datetime.datetime.now().timestamp() - since_days * 86400
    sources = discover_sources(extra_paths, include_builtin_sources=include_builtin_sources)

    cat_convs: dict[str, set[str]] = collections.defaultdict(set)
    cat_samples: dict[str, list[str]] = collections.defaultdict(list)
    scanned_files = 0
    scanned_lines = 0

    for stype, path in sources:
        key = str(path)
        prev_off = int(offsets.get(key, 0))
        try:
            st = path.stat()
        except OSError:
            continue
        if prev_off == 0 and st.st_mtime < cutoff:
            continue
        if st.st_size <= prev_off:
            continue
        start_off = prev_off
        if st.st_size - start_off > max_bytes:
            # Skip to bounded tail window and advance past the partial line
            start_off = st.st_size - max_bytes
        scanned_files += 1
        conv_id = path.parent.parent.parent.name if stype == "antigravity" else path.stem
        try:
            with path.open("rb") as f:
                f.seek(start_off)
                if start_off > prev_off:
                    f.readline()  # discard partial first line
                for raw_line in f:
                    if not USER_LINE_HINT.search(raw_line):
                        continue
                    scanned_lines += 1
                    try:
                        obj = json.loads(raw_line.decode("utf-8", errors="ignore"))
                    except json.JSONDecodeError:
                        continue
                    user_text = extract_user_text(stype, obj)
                    if not user_text or len(user_text) < 4:
                        continue
                    matched_cats: set[str] = set()
                    for cat, pat in patterns:
                        if cat in matched_cats:
                            continue
                        if pat.search(user_text):
                            matched_cats.add(cat)
                            cat_convs[cat].add(f"{stype}:{conv_id[:12]}")
                            if len(cat_samples[cat]) < 3:
                                cat_samples[cat].append(redact(user_text, redact_rules))
                new_offsets[key] = f.tell()
        except OSError:
            continue

    today = datetime.date.today().isoformat()
    lines = [
        f"# AgentOps OS Weekly Evolution Candidates ({today})",
        "",
        f"- Profile loaded: `{profile_path}` ({'yes' if profile_loaded else 'defaults'})",
        f"- Source files discovered: `{len(sources)}`",
        f"- Incremental files scanned (last {since_days}d or updated): `{scanned_files}`",
        f"- Candidate user-input lines parsed (streamed): `{scanned_lines}`",
        f"- Promotion threshold: `>= {min_convs}` distinct conversations",
        "",
        "> All samples below are locally redacted. Review before adding personal habits to",
        "> `~/.agent-ops-os/local-rules/personal-rules.md` or `evolution-local.md`.",
        "",
        "| Signal Category | Distinct Conversations | Priority | Suggested Layer |",
        "| --- | --- | --- | --- |",
    ]
    high_cats: list[tuple[str, int]] = []
    if not cat_convs:
        lines.append("| (none) | 0 | LOW | No new candidates |")
    else:
        defensive_rows: list[str] = []
        offensive_rows: list[str] = []
        for cat, convs in sorted(cat_convs.items(), key=lambda kv: -len(kv[1])):
            count = len(convs)
            is_high = count >= min_convs
            if is_high:
                high_cats.append((cat, count))
            prio = "HIGH" if is_high else "CANDIDATE"
            row = f"| `{cat}` | {count} | **{prio}** | {layer_hints.get(cat, 'Personal Overlay')} |"
            lines.append(row)
            if cat in OFFENSIVE_CATEGORIES:
                offensive_rows.append(row)
            else:
                defensive_rows.append(row)
        lines.append("")
        lines.append("## Defensive Candidates (Safety & Reliability)")
        lines.append("")
        if defensive_rows:
            lines.append("| Signal Category | Distinct Conversations | Priority | Suggested Layer |")
            lines.append("| --- | --- | --- | --- |")
            lines.extend(defensive_rows)
        else:
            lines.append("- None in this window.")
        lines.append("")
        lines.append("## Offensive & Governance Candidates (Growth Wins, Culls & Role Drift)")
        lines.append("")
        if offensive_rows:
            lines.append("| Signal Category | Distinct Conversations | Priority | Suggested Layer |")
            lines.append("| --- | --- | --- | --- |")
            lines.extend(offensive_rows)
        else:
            lines.append("- None in this window.")
        lines.append("")
        lines.append("## Redacted Signal Samples")
        for cat, samples in sorted(cat_samples.items()):
            lines.append(f"### `{cat}`")
            for s in samples:
                lines.append(f"- {s}")

    if high_cats:
        lines.extend(
            [
                "",
                "## Suggested Personal Overlay Draft",
                "",
                "Copy reviewed items into `~/.agent-ops-os/local-rules/personal-rules.md` and `evolution-local.md`:",
                "",
                "```markdown",
                "| ID | Date | Signal Category | Distilled Habit | Added To |",
                "| --- | --- | --- | --- | --- |",
            ]
        )
        for idx, (cat, count) in enumerate(high_cats, start=1):
            lines.append(
                f"| `PERS-NEW-{idx:02d}` | `{today}` | `{cat}` ({count} convs) | <summarize concrete rule from samples above> | `§1/§2/§3` |"
            )
        lines.append("```")

    report_text = "\n".join(lines) + "\n"
    if args.dry_run:
        print(report_text)
        print("[dry-run] State cursor and report files were NOT modified.")
        return 0

    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"evolution-{today}.md"
    report_path.write_text(report_text, encoding="utf-8", newline="\n")
    save_state(state_file, new_offsets)
    print(f"Wrote redacted report to {report_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
