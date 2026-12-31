#!/usr/bin/env python3
"""Zero-copy cross-track ticket state machine for AgentOps OS.

Persists tickets locally under <project>/.local/bus/REQ-XX.json (gitignored) and keeps
<project>/.local/control-tower.md synchronized.

State machine:
  OPEN -> AUDITED -> APPROVED -> DONE -> VERIFIED -> CLOSED
  (any non-closed state may transition to BLOCKED, and back to OPEN/AUDITED/APPROVED)

Transport tiers:
  1. Antigravity direct push via `agentapi send-message` (when available and recipient ID known)
  2. One-line cross-client relay (`Read .local/bus/REQ-XX.json ...`) for Claude Code / Codex / Cursor / etc.

Pure Python 3 standard library; safe to bundle standalone inside skill scripts/.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

VALID_STATES = {"OPEN", "AUDITED", "APPROVED", "DONE", "VERIFIED", "CLOSED", "BLOCKED"}
ALLOWED_TRANSITIONS = {
    "OPEN": {"AUDITED", "APPROVED", "DONE", "BLOCKED", "CLOSED"},
    "AUDITED": {"APPROVED", "DONE", "OPEN", "BLOCKED", "CLOSED"},
    "APPROVED": {"DONE", "AUDITED", "BLOCKED", "CLOSED"},
    "DONE": {"VERIFIED", "CLOSED", "OPEN", "BLOCKED"},
    "VERIFIED": {"CLOSED", "OPEN", "BLOCKED"},
    "BLOCKED": {"OPEN", "AUDITED", "APPROVED", "DONE", "CLOSED"},
    "CLOSED": {"OPEN"},
}

ROLE_TAGS = {
    "coordinator": ("【总控】", "[coordinator]"),
    "dev": ("【开发】", "[dev]"),
    "debug": ("【排障】", "[debug]"),
    "ops": ("【运营】", "[ops]"),
    "seo": ("【搜索】", "[seo]"),
    "dist": ("【渠道】", "[dist]"),
    "ads": ("【广告】", "[ads]"),
    "mail": ("【邮箱】", "[mail]"),
    "infra": ("【基建】", "[infra]"),
    "feature": ("【特性·", "[feature-"),
}

CONV_LINK_RE = re.compile(r"conversation://([A-Za-z0-9-]+)")
REQ_ID_RE = re.compile(r"^REQ-(\d+)$", re.I)


def now_iso() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def now_short() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def bus_dir(project_dir: Path) -> Path:
    return project_dir / ".local" / "bus"


def control_tower_path(project_dir: Path) -> Path:
    return project_dir / ".local" / "control-tower.md"


def parse_roster_ids(ct_path: Path) -> dict[str, str]:
    """Extract role -> conversation_id mappings from .local/control-tower.md section 1."""
    mapping: dict[str, str] = {}
    if not ct_path.exists():
        return mapping
    text = ct_path.read_text(encoding="utf-8", errors="ignore")
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        m = CONV_LINK_RE.search(line)
        if not m:
            continue
        cid = m.group(1)
        low = line.lower()
        for role, (zh_tag, en_tag) in ROLE_TAGS.items():
            if zh_tag in line or en_tag in low:
                mapping.setdefault(role, cid)
    return mapping


def normalize_role(value: str) -> str:
    low = value.strip().lower()
    if low in ROLE_TAGS:
        return low
    for role, (zh_tag, en_tag) in ROLE_TAGS.items():
        if zh_tag in value or en_tag in low:
            return role
    return low


def next_req_id(bdir: Path) -> str:
    max_n = 0
    if bdir.exists():
        for fp in bdir.glob("REQ-*.json"):
            m = REQ_ID_RE.match(fp.stem)
            if m:
                max_n = max(max_n, int(m.group(1)))
    return f"REQ-{max_n + 1:02d}"


def ticket_path(project_dir: Path, req_id: str) -> Path:
    clean = req_id.strip().upper()
    return bus_dir(project_dir) / f"{clean}.json"


def load_ticket(project_dir: Path, req_id: str) -> dict:
    fp = ticket_path(project_dir, req_id)
    if not fp.exists():
        raise SystemExit(f"Ticket not found: {fp}")
    return json.loads(fp.read_text(encoding="utf-8"))


def save_ticket(project_dir: Path, ticket: dict) -> Path:
    fp = ticket_path(project_dir, ticket["id"])
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps(ticket, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return fp


def sync_control_tower_row(project_dir: Path, ticket: dict) -> None:
    ct = control_tower_path(project_dir)
    if not ct.exists():
        return
    lines = ct.read_text(encoding="utf-8", errors="ignore").splitlines()
    req_id = ticket["id"]
    note = str(ticket.get("last_note") or ticket.get("title") or "").replace("|", "/").replace("\n", " ").strip()[:80]
    row = f"| `{req_id}` | {ticket['from']} | {ticket['to']} | {ticket['mode']} | `{ticket['state']}` | {note} |"

    updated = False
    for idx, ln in enumerate(lines):
        if f"`{req_id}`" in ln and ln.strip().startswith("|"):
            lines[idx] = row
            updated = True
            break

    if not updated:
        insert_idx = None
        in_ledger = False
        for idx, ln in enumerate(lines):
            if ln.startswith("## 5.") or "REQ-XX" in ln:
                in_ledger = True
                continue
            if in_ledger and ln.startswith("## "):
                insert_idx = idx
                break
        if insert_idx is None:
            while lines and not lines[-1].strip():
                lines.pop()
            lines.append(row)
        else:
            while insert_idx > 0 and not lines[insert_idx - 1].strip():
                insert_idx -= 1
            lines.insert(insert_idx, row)

    ct.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def sanitize_cli_arg(text: str) -> str:
    """Keep wake-up messages single-line and free of cmd.exe metacharacters for .bat shims."""
    cleaned = re.sub(r"[\r\n]+", " ", str(text))
    cleaned = re.sub(r'[|&<>^"%]+', " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def try_push_agentapi(recipient_id: str, title: str, message: str, no_push: bool) -> tuple[bool, str]:
    if no_push:
        return False, "push skipped (--no-push)"
    if not recipient_id:
        return False, "no recipient conversation ID"
    override = os.environ.get("AGENT_OPS_OS_AGENTAPI", "").strip()
    exe = override if override else shutil.which("agentapi")
    if not exe:
        return False, "agentapi CLI not found on PATH"
    safe_title = sanitize_cli_arg(title)[:120]
    safe_msg = sanitize_cli_arg(message)[:600]
    cmd = [exe, "send-message", f"--title={safe_title}", recipient_id, safe_msg]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        if proc.returncode == 0:
            return True, f"delivered to {recipient_id[:8]}"
        err = (proc.stderr or proc.stdout or "").strip()[:160]
        return False, f"agentapi exited {proc.returncode}: {err}"
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"agentapi error: {exc}"


def build_handoff_message(ticket: dict, project_dir: Path) -> str:
    rel_json = f".local/bus/{ticket['id']}.json"
    script_hint = Path(__file__).resolve().as_posix()
    return (
        f"[Cross-Track Handover {now_short()} from {ticket['from']} to {ticket['to']} {ticket['id']} mode={ticket['mode']}] "
        f"Title: {ticket['title']}. "
        f"Read full ticket in {rel_json}. "
        f"Audit live git, source, and config FIRST. "
        f"If risky or flawed run: python {script_hint} transition --project {project_dir.as_posix()} --id {ticket['id']} --state AUDITED --note findings. "
        f"On finish or block run: python {script_hint} reply --project {project_dir.as_posix()} --id {ticket['id']} --status DONE --summary evidence."
    )


def build_receipt_message(ticket: dict) -> str:
    receipt = ticket.get("receipt") or {}
    return (
        f"[Cross-Track Receipt {now_short()} from {ticket['to']} to {ticket['from']} {ticket['id']} status={ticket['state']}] "
        f"Title: {ticket['title']}. "
        f"SHA: {receipt.get('sha') or 'none'}. "
        f"Tests: {receipt.get('tests') or 'not-specified'}. "
        f"Summary: {receipt.get('summary') or ticket.get('last_note', '')}. "
        f"Full receipt: .local/bus/{ticket['id']}.json"
    )


def cmd_send(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    if not project_dir.is_dir():
        raise SystemExit(f"Project directory does not exist: {project_dir}")

    roster = parse_roster_ids(control_tower_path(project_dir))
    from_role = normalize_role(args.sender)
    to_role = normalize_role(args.to)
    from_cid = args.from_id or os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "").strip() or roster.get(from_role, "")
    to_cid = args.to_id or roster.get(to_role, "")
    if not to_cid and re.fullmatch(r"[0-9a-f]{8}-[0-9a-f-]{20,}", args.to.strip(), re.I):
        to_cid = args.to.strip()

    req_id = args.id.strip().upper() if args.id else next_req_id(bus_dir(project_dir))
    ts = now_iso()
    ticket = {
        "schema_version": 1,
        "id": req_id,
        "title": args.title.strip(),
        "from": args.sender.strip(),
        "to": args.to.strip(),
        "from_conv_id": from_cid,
        "to_conv_id": to_cid,
        "mode": args.mode,
        "state": "OPEN",
        "created_at": ts,
        "updated_at": ts,
        "body": args.body.strip(),
        "last_note": args.title.strip(),
        "receipt": None,
        "history": [{"at": ts, "state": "OPEN", "actor": args.sender.strip(), "note": f"Created ({args.mode})"}],
    }
    fp = save_ticket(project_dir, ticket)
    sync_control_tower_row(project_dir, ticket)

    msg = build_handoff_message(ticket, project_dir)
    pushed, push_note = try_push_agentapi(to_cid, f"[{req_id}] {ticket['title']}", msg, args.no_push)
    print(f"Created {req_id} -> {fp}")
    print(f"State: OPEN | Push: {push_note}")
    if not pushed:
        print(f"Cross-IDE 1-line relay: Read .local/bus/{req_id}.json, audit live state first, then run ticket_bus.py reply --id {req_id}")
    return 0


def cmd_transition(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    ticket = load_ticket(project_dir, args.id)
    target_state = args.state.strip().upper()
    cur_state = ticket["state"]
    if target_state not in VALID_STATES:
        raise SystemExit(f"Invalid state: {target_state}")
    if target_state not in ALLOWED_TRANSITIONS.get(cur_state, set()) and target_state != cur_state:
        raise SystemExit(f"Invalid transition: {cur_state} -> {target_state}")

    ts = now_iso()
    ticket["state"] = target_state
    ticket["updated_at"] = ts
    ticket["last_note"] = args.note.strip()
    ticket.setdefault("history", []).append({"at": ts, "state": target_state, "actor": args.actor or "", "note": args.note.strip()})
    save_ticket(project_dir, ticket)
    sync_control_tower_row(project_dir, ticket)

    print(f"{ticket['id']}: {cur_state} -> {target_state}")
    if target_state in {"AUDITED", "BLOCKED"}:
        note_msg = (
            f"[Cross-Track Update {now_short()} {ticket['id']} state={target_state}] "
            f"Title: {ticket['title']}. Note: {args.note.strip()}. Ticket file: .local/bus/{ticket['id']}.json"
        )
        pushed, push_note = try_push_agentapi(ticket.get("from_conv_id", ""), f"[{ticket['id']}] {target_state}", note_msg, args.no_push)
        print(f"Push to sender: {push_note}")
        if not pushed:
            print(f"Cross-IDE 1-line relay: Check .local/bus/{ticket['id']}.json ({target_state})")
    elif target_state == "APPROVED":
        note_msg = (
            f"[Cross-Track Approval {now_short()} {ticket['id']} state=APPROVED] "
            f"Title: {ticket['title']}. Note: {args.note.strip()}. Proceed per .local/bus/{ticket['id']}.json"
        )
        pushed, push_note = try_push_agentapi(ticket.get("to_conv_id", ""), f"[{ticket['id']}] APPROVED", note_msg, args.no_push)
        print(f"Push to assignee: {push_note}")
    return 0


def cmd_reply(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    ticket = load_ticket(project_dir, args.id)
    target_state = args.status.strip().upper()
    ts = now_iso()
    ticket["state"] = target_state
    ticket["updated_at"] = ts
    ticket["last_note"] = args.summary.strip()
    ticket["receipt"] = {
        "at": ts,
        "status": target_state,
        "sha": args.sha.strip(),
        "tests": args.tests.strip(),
        "summary": args.summary.strip(),
    }
    ticket.setdefault("history", []).append({"at": ts, "state": target_state, "actor": ticket["to"], "note": args.summary.strip()})
    save_ticket(project_dir, ticket)
    sync_control_tower_row(project_dir, ticket)

    msg = build_receipt_message(ticket)
    pushed, push_note = try_push_agentapi(ticket.get("from_conv_id", ""), f"[{ticket['id']}] Receipt: {target_state}", msg, args.no_push)
    print(f"Receipt saved for {ticket['id']} ({target_state}) | Push: {push_note}")
    if not pushed:
        print(f"Cross-IDE 1-line relay: Review receipt in .local/bus/{ticket['id']}.json")
    return 0


def cmd_close(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    ticket = load_ticket(project_dir, args.id)
    ts = now_iso()
    prev = ticket["state"]
    ticket["state"] = "CLOSED"
    ticket["updated_at"] = ts
    ticket["last_note"] = args.note.strip() or "Verified and closed"
    ticket.setdefault("history", []).append({"at": ts, "state": "CLOSED", "actor": ticket["from"], "note": ticket["last_note"]})
    save_ticket(project_dir, ticket)
    sync_control_tower_row(project_dir, ticket)
    print(f"{ticket['id']}: {prev} -> CLOSED")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    bdir = bus_dir(project_dir)
    if not bdir.exists():
        print("No tickets found (.local/bus/ does not exist).")
        return 0

    files = sorted(bdir.glob("REQ-*.json"))
    now_dt = datetime.datetime.now().astimezone()
    rows: list[tuple[str, str, str, str, str, str, bool]] = []
    for fp in files:
        try:
            t = json.loads(fp.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        state = str(t.get("state", "OPEN"))
        if args.open_only and state == "CLOSED":
            continue
        upd = str(t.get("updated_at", ""))
        stale = False
        if state != "CLOSED" and upd:
            try:
                upd_dt = datetime.datetime.fromisoformat(upd)
                age_h = (now_dt - upd_dt).total_seconds() / 3600.0
                stale = age_h >= args.stale_hours
            except ValueError:
                pass
        rows.append((t.get("id", fp.stem), state, t.get("from", ""), t.get("to", ""), upd[:16], t.get("title", ""), stale))

    if not rows:
        print("All tickets closed (0 open).")
        return 0

    print("| ID | State | From | To | Updated | Stale | Title |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    open_count = 0
    stale_count = 0
    for rid, state, fr, to, upd, title, stale in rows:
        if state != "CLOSED":
            open_count += 1
        if stale:
            stale_count += 1
        print(f"| `{rid}` | `{state}` | {fr} | {to} | {upd} | {'YES' if stale else 'no'} | {title} |")
    print(f"\nSummary: total={len(rows)}, open={open_count}, stale(>={args.stale_hours}h)={stale_count}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-copy cross-track ticket state machine for AgentOps OS.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_send = sub.add_parser("send", help="Create REQ-XX ticket, update control tower, and auto-push via agentapi if available.")
    p_send.add_argument("--project", default=".", help="Project root directory.")
    p_send.add_argument("--id", default="", help="Optional explicit ticket ID (e.g. REQ-12).")
    p_send.add_argument("--from", dest="sender", required=True, help="Sender role or label.")
    p_send.add_argument("--to", required=True, help="Recipient role, label, or conversation ID.")
    p_send.add_argument("--from-id", default="", help="Optional explicit sender conversation ID.")
    p_send.add_argument("--to-id", default="", help="Optional explicit recipient conversation ID.")
    p_send.add_argument("--title", required=True, help="Concise ticket title.")
    p_send.add_argument("--mode", choices=["plan-only", "commit-push", "deploy", "read-only"], default="plan-only")
    p_send.add_argument("--body", required=True, help="Ticket details and acceptance criteria.")
    p_send.add_argument("--no-push", action="store_true", help="Write local state only; skip agentapi send-message.")

    p_tr = sub.add_parser("transition", help="Advance ticket state (AUDITED / APPROVED / VERIFIED / BLOCKED).")
    p_tr.add_argument("--project", default=".", help="Project root directory.")
    p_tr.add_argument("--id", required=True, help="Ticket ID.")
    p_tr.add_argument("--state", required=True, choices=["OPEN", "AUDITED", "APPROVED", "DONE", "VERIFIED", "BLOCKED", "CLOSED"])
    p_tr.add_argument("--actor", default="", help="Actor updating the ticket.")
    p_tr.add_argument("--note", required=True, help="Reason or findings.")
    p_tr.add_argument("--no-push", action="store_true", help="Skip agentapi notification.")

    p_rep = sub.add_parser("reply", help="Submit DONE/BLOCKED return receipt and notify requester.")
    p_rep.add_argument("--project", default=".", help="Project root directory.")
    p_rep.add_argument("--id", required=True, help="Ticket ID.")
    p_rep.add_argument("--status", choices=["DONE", "BLOCKED"], required=True)
    p_rep.add_argument("--sha", default="", help="Commit SHA if applicable.")
    p_rep.add_argument("--tests", default="", help="Verification tests run.")
    p_rep.add_argument("--summary", required=True, help="Evidence-backed receipt summary.")
    p_rep.add_argument("--no-push", action="store_true", help="Skip agentapi notification.")

    p_cl = sub.add_parser("close", help="Mark ticket CLOSED after independent verification.")
    p_cl.add_argument("--project", default=".", help="Project root directory.")
    p_cl.add_argument("--id", required=True, help="Ticket ID.")
    p_cl.add_argument("--note", default="Verified and closed", help="Closure note.")

    p_st = sub.add_parser("status", help="Show deterministic ticket closure status.")
    p_st.add_argument("--project", default=".", help="Project root directory.")
    p_st.add_argument("--open-only", action="store_true", help="Hide CLOSED tickets.")
    p_st.add_argument("--stale-hours", type=int, default=24, help="Flag open tickets older than N hours as stale.")

    args = parser.parse_args()
    if args.command == "send":
        return cmd_send(args)
    if args.command == "transition":
        return cmd_transition(args)
    if args.command == "reply":
        return cmd_reply(args)
    if args.command == "close":
        return cmd_close(args)
    return cmd_status(args)


if __name__ == "__main__":
    sys.exit(main())
