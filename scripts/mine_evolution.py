#!/usr/bin/env python3
"""Cross-project incremental evolution miner for Antigravity, Claude Code, and Codex logs.

Strictly read-only on source logs and writes redacted candidate reports outside any Git repo.
"""

from __future__ import annotations

import argparse
import collections
import datetime
import json
import re
import sys
from pathlib import Path

STATE_DIR = Path.home() / ".agent-ops-os"
STATE_FILE = STATE_DIR / "miner-state.json"
REPORTS_DIR = STATE_DIR / "reports"

CORRECTION_PATTERNS = [
    ("rule_mandate", re.compile(r"(定成规范|全局规范|全局规则|以后都|以后不要|永久生效|always do|make this a rule|never do this again|from now on)", re.I)),
    ("missed_check", re.compile(r"(没有先审查|没先查|忘了|漏了|又漏|已经做了|别盲目|you didn't check|forgot to|missed|already done)", re.I)),
    ("receipt_loop", re.compile(r"(回执|闭环|交接|转发|搞混|混乱|receipt|handover|handoff|confusing)", re.I)),
    ("procrastination", re.compile(r"(不要.*以后|别.*选做|不要.*可做|立即执行|不要拖|don't defer|stop saying optional)", re.I)),
    ("ux_visual", re.compile(r"(抖动|溢出|错位|留白|宽屏|手机|太累|没倒计时|layout shift|overflow|misaligned|mobile)", re.I)),
    ("quality_risk", re.compile(r"(报错|泄漏|泄露|回滚|停机|重复|封号|拒审|403|502|leak|downtime|duplicate|blocked|rejected)", re.I)),
]

REDACT_RULES = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "<EMAIL>"),
    (re.compile(r"https?://[^\s)\]>'\"]+"), "<URL>"),
    (re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+"), "<HOME>"),
    (re.compile(r"(?:/Users/|/home/)[^/\s]+"), "<HOME>"),
    (re.compile(r"(?:sk-[A-Za-z0-9]{12,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|rk_live_\S+|pk_live_\S+)"), "<SECRET>"),
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"), "<IP>"),
]


def redact(text: str) -> str:
    out = text.replace("\r", " ").replace("\n", " ").strip()
    for pat, repl in REDACT_RULES:
        out = pat.sub(repl, out)
    out = re.sub(r"\s+", " ", out)
    return out[:180]


def discover_sources() -> list[tuple[str, Path]]:
    home = Path.home()
    sources: list[tuple[str, Path]] = []
    ag_brain = home / ".gemini" / "antigravity" / "brain"
    if ag_brain.exists():
        for p in ag_brain.glob("*/.system_generated/logs/transcript.jsonl"):
            sources.append(("antigravity", p))
    claude_dir = home / ".claude" / "projects"
    if claude_dir.exists():
        for p in claude_dir.rglob("*.jsonl"):
            sources.append(("claude-code", p))
    codex_dir = home / ".codex" / "sessions"
    if codex_dir.exists():
        for p in codex_dir.rglob("*.jsonl"):
            sources.append(("codex", p))
    return sorted(sources, key=lambda x: str(x[1]))


def extract_user_text(source_type: str, obj: dict) -> str:
    if not isinstance(obj, dict):
        return ""
    if source_type == "antigravity":
        role = str(obj.get("role", obj.get("type", ""))).lower()
        if "user" in role:
            val = obj.get("content") or obj.get("text") or obj.get("message") or ""
            if isinstance(val, str):
                return val
            if isinstance(val, list):
                return " ".join(str(x.get("text", "")) for x in val if isinstance(x, dict))
    elif source_type in {"claude-code", "codex"}:
        if str(obj.get("type", "")).lower() == "user" or str(obj.get("role", "")).lower() == "user":
            msg = obj.get("message", obj.get("content", ""))
            if isinstance(msg, str):
                return msg
            if isinstance(msg, dict):
                c = msg.get("content", "")
                if isinstance(c, str):
                    return c
                if isinstance(c, list):
                    return " ".join(str(x.get("text", "")) for x in c if isinstance(x, dict))
    return ""


def load_state() -> dict[str, int]:
    if not STATE_FILE.exists():
        return {}
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        return data.get("offsets", {}) if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_state(offsets: dict[str, int]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "offsets": offsets,
    }
    STATE_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Incrementally mine local agent logs for evolution candidates.")
    parser.add_argument("--dry-run", action="store_true", help="Scan without updating cursor or writing report.")
    parser.add_argument("--since-days", type=int, default=7, help="Only inspect files modified in the last N days on first run.")
    args = parser.parse_args()

    offsets = load_state()
    new_offsets = dict(offsets)
    cutoff = datetime.datetime.now().timestamp() - args.since_days * 86400
    sources = discover_sources()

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
        scanned_files += 1
        conv_id = path.parent.parent.parent.name if stype == "antigravity" else path.stem
        try:
            with path.open("rb") as f:
                f.seek(prev_off)
                chunk = f.read()
                new_offsets[key] = f.tell()
        except OSError:
            continue
        for raw_line in chunk.decode("utf-8", errors="ignore").splitlines():
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            scanned_lines += 1
            try:
                obj = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            user_text = extract_user_text(stype, obj)
            if not user_text or len(user_text) < 4:
                continue
            # Skip large automated context summaries
            if "<CONTEXT_SUMMARY>" in user_text:
                continue
            for cat, pat in CORRECTION_PATTERNS:
                if pat.search(user_text):
                    cat_convs[cat].add(f"{stype}:{conv_id[:12]}")
                    if len(cat_samples[cat]) < 3:
                        cat_samples[cat].append(redact(user_text))

    today = datetime.date.today().isoformat()
    lines = [
        f"# AgentOps OS Weekly Evolution Candidates ({today})",
        "",
        f"- Source files discovered: `{len(sources)}`",
        f"- Incremental files scanned (last {args.since_days}d or updated): `{scanned_files}`",
        f"- New log lines scanned: `{scanned_lines}`",
        "",
        "> All samples below are locally redacted. Review before promoting generic rules into `core/{en,zh}/`.",
        "",
        "| Signal Category | Distinct Conversations | Priority | Suggested Layer |",
        "| --- | --- | --- | --- |",
    ]
    layer_hint = {
        "rule_mandate": "Layer A / C",
        "missed_check": "Layer A / Playbook 02",
        "receipt_loop": "Layer A / Playbook 01",
        "procrastination": "Layer A",
        "ux_visual": "Playbook 04",
        "quality_risk": "Playbook 03 / 05",
    }
    if not cat_convs:
        lines.append("| (none) | 0 | LOW | No new candidates |")
    else:
        for cat, convs in sorted(cat_convs.items(), key=lambda kv: -len(kv[1])):
            prio = "HIGH" if len(convs) >= 2 else "CANDIDATE"
            lines.append(f"| `{cat}` | {len(convs)} | **{prio}** | {layer_hint.get(cat, 'Layer B')} |")
        lines.append("")
        lines.append("## Redacted Signal Samples")
        for cat, samples in sorted(cat_samples.items()):
            lines.append(f"### `{cat}`")
            for s in samples:
                lines.append(f"- {s}")

    report_text = "\n".join(lines) + "\n"
    if args.dry_run:
        print(report_text)
        print("[dry-run] State cursor and report files were NOT modified.")
        return 0

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / f"evolution-{today}.md"
    report_path.write_text(report_text, encoding="utf-8")
    save_state(new_offsets)
    print(f"Wrote redacted report to {report_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
