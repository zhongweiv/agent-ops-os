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
import tempfile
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
REQ_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
NUMERIC_REQ_RE = re.compile(r"^REQ-(\d+)$", re.I)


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
            m = NUMERIC_REQ_RE.match(fp.stem)
            if m:
                max_n = max(max_n, int(m.group(1)))
    return f"REQ-{max_n + 1:02d}"


def validate_req_id(req_id: str) -> str:
    clean = req_id.strip()
    if not clean or ".." in clean or not REQ_ID_RE.match(clean):
        raise SystemExit(
            f"Invalid ticket ID '{req_id}': expected safe slug (letters, digits, '.', '_', '-', max 64 chars, no '..')."
        )
    if clean.upper().startswith("REQ-"):
        return clean.upper()
    return clean


def _read_text_arg(value: str, file_path: str, label: str) -> str:
    if file_path:
        p = Path(file_path)
        if not p.is_file():
            raise SystemExit(f"{label} file not found: {p}")
        text = p.read_text(encoding="utf-8").strip()
    elif value == "-":
        text = sys.stdin.read().strip()
    else:
        text = (value or "").strip()
    if not text:
        raise SystemExit(f"{label} cannot be empty (pass --{label} or --{label}-file).")
    return text


def ticket_path(project_dir: Path, req_id: str) -> Path:
    clean = validate_req_id(req_id)
    fp = bus_dir(project_dir) / f"{clean}.json"
    if not fp.exists():
        alt = bus_dir(project_dir) / f"{clean.upper()}.json"
        if alt.exists():
            return alt
    return fp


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


def _is_ledger_heading(line: str) -> bool:
    if not line.startswith("## "):
        return False
    low = line.lower()
    if "request ledger" in low or "ticket bus" in low or "req-xx" in low:
        return True
    if "跨线" in line and ("需求" in line or "工单" in line or "台账" in line):
        return True
    return False


def _split_md_cells(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [c.strip() for c in stripped.split("|")]


def _format_ledger_row(ticket: dict, col_count: int, existing_cells: list[str] | None = None) -> str:
    req_id = ticket["id"]
    sender = ticket["from"]
    assignee = ticket["to"]
    mode = ticket["mode"]
    state = ticket["state"]
    title = str(ticket.get("title") or "").replace("|", "/").replace("\n", " ").strip()[:80]
    note = str(ticket.get("last_note") or title).replace("|", "/").replace("\n", " ").strip()[:80]

    if col_count == 5:
        # 5-column style: | ID | Requester | Description | Module/Route | Status |
        route_cell = existing_cells[3] if existing_cells and len(existing_cells) >= 4 and existing_cells[3] else f"`{mode}`"
        status_cell = f"`{state}`（{note}）" if note and note != title else f"`{state}`"
        cells = [f"`{req_id}`", sender, title, route_cell, status_cell]
    elif col_count == 6:
        # 6-column standard style: | ID | From | To | Mode | Status | Notes |
        cells = [f"`{req_id}`", sender, assignee, mode, f"`{state}`", note]
    else:
        base = [f"`{req_id}`", sender, assignee, mode, f"`{state}`", note]
        if col_count <= 0:
            col_count = 6
        if col_count <= len(base):
            cells = base[:col_count]
        else:
            cells = base + [""] * (col_count - len(base))
    return "| " + " | ".join(cells) + " |"


def sync_control_tower_row(project_dir: Path, ticket: dict) -> None:
    ct = control_tower_path(project_dir)
    if not ct.exists():
        return
    lines = ct.read_text(encoding="utf-8", errors="ignore").splitlines()
    req_id = ticket["id"]

    # Locate semantic ledger section bounds [sec_start, sec_end)
    sec_start = None
    sec_end = len(lines)
    for idx, ln in enumerate(lines):
        if _is_ledger_heading(ln):
            sec_start = idx
            continue
        if sec_start is not None and idx > sec_start and ln.startswith("## "):
            sec_end = idx
            break

    if sec_start is None:
        while lines and not lines[-1].strip():
            lines.pop()
        lines.extend(
            [
                "",
                "## Ticket Bus Ledger (`REQ-XX`)",
                "",
                "| ID | From | To | Mode | Status | Notes |",
                "| --- | --- | --- | --- | --- | --- |",
                _format_ledger_row(ticket, 6),
            ]
        )
        ct.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        return

    # Detect actual table header column count inside this section only
    col_count = 6
    table_last_idx = None
    existing_idx = None
    existing_cells: list[str] | None = None
    for idx in range(sec_start + 1, sec_end):
        ln = lines[idx]
        if not ln.strip().startswith("|"):
            continue
        cells = _split_md_cells(ln)
        if table_last_idx is None:
            col_count = len(cells)
        table_last_idx = idx
        if f"`{req_id}`" in ln or (cells and cells[0].strip("` ") == req_id):
            existing_idx = idx
            existing_cells = cells

    if existing_idx is not None:
        lines[existing_idx] = _format_ledger_row(ticket, col_count, existing_cells)
    else:
        new_row = _format_ledger_row(ticket, col_count)
        if table_last_idx is not None:
            lines.insert(table_last_idx + 1, new_row)
        else:
            insert_idx = sec_end
            while insert_idx > sec_start + 1 and not lines[insert_idx - 1].strip():
                insert_idx -= 1
            lines.insert(insert_idx, new_row)

    ct.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def sanitize_cli_arg(text: str) -> str:
    """Keep wake-up messages single-line and free of cmd.exe metacharacters for .bat/.cmd shims."""
    cleaned = re.sub(r"[\r\n]+", " ", str(text))
    cleaned = re.sub(r'[|&<>^"%]+', " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def normalize_single_line(text: str) -> str:
    """Collapse newlines cleanly without stripping UTF-8 or safe punctuation for native binaries."""
    return re.sub(r"[\r\n]+", " ", str(text)).strip()


def _is_under_temp_dir(path: Path) -> bool:
    try:
        target = os.path.normcase(str(path.resolve()))
        tmp_root = os.path.normcase(str(Path(tempfile.gettempdir()).resolve()))
        return os.path.commonpath([target, tmp_root]) == tmp_root
    except (OSError, ValueError):
        return False


def try_push_agentapi(
    recipient_id: str,
    title: str,
    message: str,
    no_push: bool,
    project_dir: Path | None = None,
) -> tuple[bool, str]:
    if no_push:
        return False, "push skipped (--no-push)"
    if not recipient_id:
        return False, "no recipient conversation ID"

    override = os.environ.get("AGENT_OPS_OS_AGENTAPI", "").strip()
    native_exe = os.environ.get("ANTIGRAVITY_AGENTAPI_EXE", "").strip()

    if not override and project_dir is not None and _is_under_temp_dir(project_dir):
        return False, "push skipped (temp directory guard)"

    if override:
        is_batch = override.lower().endswith((".bat", ".cmd"))
        safe_title = (sanitize_cli_arg(title) if is_batch else normalize_single_line(title))[:120]
        safe_msg = (sanitize_cli_arg(message) if is_batch else normalize_single_line(message))[:1000]
        cmd = [override, "send-message", f"--title={safe_title}", recipient_id, safe_msg]
        transport = "override"
    elif native_exe and Path(native_exe).is_file():
        safe_title = normalize_single_line(title)[:120]
        safe_msg = normalize_single_line(message)[:1000]
        cmd = [native_exe, "agentapi", "send-message", f"--title={safe_title}", recipient_id, safe_msg]
        transport = "native"
    else:
        exe = shutil.which("agentapi")
        if not exe:
            return False, "agentapi CLI not found on PATH"
        is_batch = exe.lower().endswith((".bat", ".cmd"))
        safe_title = (sanitize_cli_arg(title) if is_batch else normalize_single_line(title))[:120]
        safe_msg = (sanitize_cli_arg(message) if is_batch else normalize_single_line(message))[:1000]
        cmd = [exe, "send-message", f"--title={safe_title}", recipient_id, safe_msg]
        transport = "path-batch" if is_batch else "path"

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
        if proc.returncode == 0:
            return True, f"delivered ({transport}) to {recipient_id[:8]}"
        err = (proc.stderr or proc.stdout or "").strip()[:200]
        return False, f"agentapi ({transport}) exited {proc.returncode}: {err}"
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
    env_cid = "" if _is_under_temp_dir(project_dir) else os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
    from_cid = args.from_id or roster.get(from_role, "") or env_cid
    to_cid = args.to_id or roster.get(to_role, "")
    if not to_cid and re.fullmatch(r"[0-9a-f]{8}-[0-9a-f-]{20,}", args.to.strip(), re.I):
        to_cid = args.to.strip()

    req_id = validate_req_id(args.id) if args.id else next_req_id(bus_dir(project_dir))
    body_text = _read_text_arg(args.body, args.body_file, "body")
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
        "body": body_text,
        "last_note": args.title.strip(),
        "receipt": None,
        "history": [{"at": ts, "state": "OPEN", "actor": args.sender.strip(), "note": f"Created ({args.mode})"}],
    }
    fp = save_ticket(project_dir, ticket)
    sync_control_tower_row(project_dir, ticket)

    msg = build_handoff_message(ticket, project_dir)
    pushed, push_note = try_push_agentapi(to_cid, f"[{req_id}] {ticket['title']}", msg, args.no_push, project_dir=project_dir)
    ticket["push_status"] = "delivered" if pushed else ("skipped" if args.no_push else "pending_relay")
    ticket["push_note"] = push_note
    save_ticket(project_dir, ticket)
    print(f"Created {req_id} -> {fp}")
    print(f"State: OPEN | Push: {push_note}")
    if not pushed:
        if "permissiondenied" in push_note.lower():
            print(f"Cross-project isolation: run 'agentops relay --project {project_dir.as_posix()} --id {req_id}' from any main-workspace track (e.g. Coordinator/Mail) to deliver.")
        print(f"Cross-IDE 1-line relay: Run 'agentops show --id {req_id}', audit live state first, then run 'agentops reply --id {req_id} --status DONE --summary ...'")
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
        pushed, push_note = try_push_agentapi(ticket.get("from_conv_id", ""), f"[{ticket['id']}] {target_state}", note_msg, args.no_push, project_dir=project_dir)
        ticket["push_status"] = "delivered" if pushed else ("skipped" if args.no_push else "pending_relay")
        ticket["push_note"] = push_note
        save_ticket(project_dir, ticket)
        print(f"Push to sender: {push_note}")
        if not pushed:
            if "permissiondenied" in push_note.lower():
                print(f"Cross-project isolation: run 'agentops relay --project {project_dir.as_posix()} --id {ticket['id']}' from any main-workspace track to deliver.")
            print(f"Cross-IDE 1-line relay: Run 'agentops show --id {ticket['id']}' ({target_state})")
    elif target_state == "APPROVED":
        note_msg = (
            f"[Cross-Track Approval {now_short()} {ticket['id']} state=APPROVED] "
            f"Title: {ticket['title']}. Note: {args.note.strip()}. Proceed per .local/bus/{ticket['id']}.json"
        )
        pushed, push_note = try_push_agentapi(ticket.get("to_conv_id", ""), f"[{ticket['id']}] APPROVED", note_msg, args.no_push, project_dir=project_dir)
        ticket["push_status"] = "delivered" if pushed else ("skipped" if args.no_push else "pending_relay")
        ticket["push_note"] = push_note
        save_ticket(project_dir, ticket)
        print(f"Push to assignee: {push_note}")
    return 0


def cmd_reply(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    if not project_dir.is_dir():
        raise SystemExit(f"Project directory does not exist: {project_dir}")

    summary_text = _read_text_arg(args.summary, args.summary_file, "summary")
    clean_id = validate_req_id(args.id)
    fp = ticket_path(project_dir, clean_id)
    ts = now_iso()
    if fp.exists():
        ticket = json.loads(fp.read_text(encoding="utf-8"))
        if args.to_id and not ticket.get("from_conv_id"):
            ticket["from_conv_id"] = args.to_id.strip()
        if args.from_id and not ticket.get("to_conv_id"):
            ticket["to_conv_id"] = args.from_id.strip()
    else:
        if not (args.to.strip() or args.to_id.strip()):
            raise SystemExit(f"Ticket not found: {fp}. Pass --to <role> (and optional --from <role>) to send an ad-hoc receipt.")
        roster = parse_roster_ids(control_tower_path(project_dir))
        replier_label = args.sender.strip() or "dev"
        recipient_label = args.to.strip() or "coordinator"
        env_cid = "" if _is_under_temp_dir(project_dir) else os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
        replier_cid = args.from_id.strip() or roster.get(normalize_role(replier_label), "") or env_cid
        recipient_cid = args.to_id.strip() or roster.get(normalize_role(recipient_label), "")
        if not recipient_cid and re.fullmatch(r"[0-9a-f]{8}-[0-9a-f-]{20,}", recipient_label, re.I):
            recipient_cid = recipient_label
        # In ticket schema, `from` is the requester receiving the receipt and `to` is the replier.
        ticket = {
            "schema_version": 1,
            "id": clean_id,
            "title": (args.title.strip() or clean_id),
            "from": recipient_label,
            "to": replier_label,
            "from_conv_id": recipient_cid,
            "to_conv_id": replier_cid,
            "mode": args.mode,
            "state": "OPEN",
            "created_at": ts,
            "updated_at": ts,
            "body": "(ad-hoc receipt created directly via reply)",
            "last_note": summary_text,
            "receipt": None,
            "history": [{"at": ts, "state": "OPEN", "actor": replier_label, "note": "Ad-hoc receipt opened"}],
        }

    target_state = args.status.strip().upper()
    ticket["state"] = target_state
    ticket["updated_at"] = ts
    ticket["last_note"] = summary_text
    ticket["receipt"] = {
        "at": ts,
        "status": target_state,
        "sha": args.sha.strip(),
        "tests": args.tests.strip(),
        "summary": summary_text,
    }
    ticket.setdefault("history", []).append({"at": ts, "state": target_state, "actor": ticket["to"], "note": summary_text})
    save_ticket(project_dir, ticket)
    sync_control_tower_row(project_dir, ticket)

    msg = build_receipt_message(ticket)
    pushed, push_note = try_push_agentapi(ticket.get("from_conv_id", ""), f"[{ticket['id']}] Receipt: {target_state}", msg, args.no_push, project_dir=project_dir)
    ticket["push_status"] = "delivered" if pushed else ("skipped" if args.no_push else "pending_relay")
    ticket["push_note"] = push_note
    save_ticket(project_dir, ticket)
    print(f"Receipt saved for {ticket['id']} ({target_state}) | Push: {push_note}")
    if not pushed:
        if "permissiondenied" in push_note.lower():
            print(f"Cross-project isolation: run 'agentops relay --project {project_dir.as_posix()} --id {ticket['id']}' from any main-workspace track to deliver.")
        print(f"Cross-IDE 1-line relay: Run 'agentops show --id {ticket['id']}'")
    return 0


def cmd_relay(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    if not project_dir.is_dir():
        raise SystemExit(f"Project directory does not exist: {project_dir}")

    bdir = bus_dir(project_dir)
    if args.id:
        targets = [load_ticket(project_dir, args.id)]
    else:
        targets = []
        if bdir.exists():
            for fp in sorted(bdir.glob("*.json")):
                try:
                    t = json.loads(fp.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    continue
                if t.get("state") != "CLOSED" and t.get("push_status") == "pending_relay":
                    targets.append(t)

    if not targets:
        print("No pending_relay tickets to deliver.")
        return 0

    roster = {} if args.no_refresh_ids else parse_roster_ids(control_tower_path(project_dir))
    failed = 0
    for ticket in targets:
        rid = ticket["id"]
        state = str(ticket.get("state", "OPEN")).upper()
        if roster:
            fr_role = normalize_role(str(ticket.get("from", "")))
            to_role = normalize_role(str(ticket.get("to", "")))
            if fr_role in roster:
                ticket["from_conv_id"] = roster[fr_role]
            if to_role in roster:
                ticket["to_conv_id"] = roster[to_role]

        if state in {"OPEN", "APPROVED"}:
            recipient = str(ticket.get("to_conv_id", "")).strip()
            if state == "OPEN":
                msg = build_handoff_message(ticket, project_dir)
                title = f"[{rid}] {ticket.get('title', '')}"
            else:
                msg = (
                    f"[Cross-Track Approval {now_short()} {rid} state=APPROVED] "
                    f"Title: {ticket.get('title', '')}. Note: {ticket.get('last_note', '')}. Proceed per .local/bus/{rid}.json"
                )
                title = f"[{rid}] APPROVED"
        elif state in {"DONE", "BLOCKED"}:
            recipient = str(ticket.get("from_conv_id", "")).strip()
            msg = build_receipt_message(ticket)
            title = f"[{rid}] Receipt: {state}"
        elif state == "AUDITED":
            recipient = str(ticket.get("from_conv_id", "")).strip()
            msg = (
                f"[Cross-Track Update {now_short()} {rid} state=AUDITED] "
                f"Title: {ticket.get('title', '')}. Note: {ticket.get('last_note', '')}. Ticket file: .local/bus/{rid}.json"
            )
            title = f"[{rid}] AUDITED"
        else:
            print(f"Skip {rid} (state={state}: no relay action needed)")
            continue

        if args.dry_run:
            print(f"[dry-run] Would relay {rid} ({state}) -> {recipient} | title={title}")
            continue

        pushed, push_note = try_push_agentapi(recipient, title, msg, no_push=False, project_dir=project_dir)
        ts = now_iso()
        ticket["updated_at"] = ts
        ticket["push_status"] = "delivered" if pushed else "pending_relay"
        ticket["push_note"] = push_note
        ticket.setdefault("history", []).append({
            "at": ts,
            "state": state,
            "actor": "relay",
            "note": f"Relay {'delivered' if pushed else 'failed'}: {push_note}",
        })
        save_ticket(project_dir, ticket)
        print(f"Relay {rid} ({state}) -> {recipient[:8] if recipient else 'MISSING'}: {push_note}")
        if not pushed:
            failed += 1
    return 1 if failed else 0


def cmd_show(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    ticket = load_ticket(project_dir, args.id)
    if args.as_json:
        print(json.dumps(ticket, ensure_ascii=False, indent=2))
        return 0
    push_st = ticket.get("push_status") or "unknown"
    push_note = ticket.get("push_note") or ""
    push_desc = f"{push_st} ({push_note})" if push_note else push_st
    lines = [
        f"Ticket: {ticket.get('id', '')} | State: {ticket.get('state', '')} | Mode: {ticket.get('mode', '')}",
        f"Title: {ticket.get('title', '')}",
        f"Route: {ticket.get('from', '')} -> {ticket.get('to', '')}",
        f"Updated: {ticket.get('updated_at', '')} | Push: {push_desc}",
        "",
        "Body:",
        str(ticket.get("body", "")),
    ]
    receipt = ticket.get("receipt")
    if isinstance(receipt, dict):
        lines.extend([
            "",
            "Receipt:",
            f"  Status: {receipt.get('status', '')} | SHA: {receipt.get('sha') or 'none'} | Tests: {receipt.get('tests') or 'not-specified'}",
            f"  Summary: {receipt.get('summary', '')}",
        ])
    history = ticket.get("history") or []
    lines.append(f"\nHistory: {len(history)} event(s)")
    print("\n".join(lines))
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

    files = sorted(bdir.glob("*.json"))
    now_dt = datetime.datetime.now().astimezone()
    rows: list[tuple[str, str, str, str, str, str, str, bool]] = []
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
        push_st = str(t.get("push_status", ""))
        rows.append((t.get("id", fp.stem), state, push_st, t.get("from", ""), t.get("to", ""), upd[:16], t.get("title", ""), stale))

    if not rows:
        print("All tickets closed (0 open).")
        return 0

    print("| ID | State | From | To | Updated | Stale | Title |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    open_count = 0
    stale_count = 0
    pending_relay_count = 0
    for rid, state, push_st, fr, to, upd, title, stale in rows:
        if state != "CLOSED":
            open_count += 1
        if stale:
            stale_count += 1
        state_cell = f"`{state}`"
        if state != "CLOSED" and push_st == "pending_relay":
            pending_relay_count += 1
            state_cell = f"`{state}` (pending_relay)"
        print(f"| `{rid}` | {state_cell} | {fr} | {to} | {upd} | {'YES' if stale else 'no'} | {title} |")
    extra = f", pending_relay={pending_relay_count}" if pending_relay_count else ""
    print(f"\nSummary: total={len(rows)}, open={open_count}, stale(>={args.stale_hours}h)={stale_count}{extra}")
    return 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass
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
    p_send.add_argument("--body", default="", help="Ticket details and acceptance criteria (or '-' for stdin).")
    p_send.add_argument("--body-file", default="", help="Read UTF-8 ticket body from file path.")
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
    p_rep.add_argument("--id", required=True, help="Ticket ID (or safe slug for ad-hoc receipts).")
    p_rep.add_argument("--from", dest="sender", default="", help="Replier role (required only if creating an ad-hoc receipt).")
    p_rep.add_argument("--to", default="", help="Recipient role/label receiving this receipt (enables ad-hoc receipt without prior send).")
    p_rep.add_argument("--from-id", default="", help="Optional explicit replier conversation ID.")
    p_rep.add_argument("--to-id", default="", help="Optional explicit recipient conversation ID.")
    p_rep.add_argument("--title", default="", help="Optional title when creating an ad-hoc receipt.")
    p_rep.add_argument("--mode", choices=["plan-only", "commit-push", "deploy", "read-only"], default="commit-push")
    p_rep.add_argument("--status", choices=["DONE", "BLOCKED"], required=True)
    p_rep.add_argument("--sha", default="", help="Commit SHA if applicable.")
    p_rep.add_argument("--tests", default="", help="Verification tests run.")
    p_rep.add_argument("--summary", default="", help="Evidence-backed receipt summary (or '-' for stdin).")
    p_rep.add_argument("--summary-file", default="", help="Read UTF-8 receipt summary from file path.")
    p_rep.add_argument("--no-push", action="store_true", help="Skip agentapi notification.")

    p_sh = sub.add_parser("show", help="Print a ticket's full details (works even when IDE read_file ignores .local/).")
    p_sh.add_argument("--project", default=".", help="Project root directory.")
    p_sh.add_argument("--id", required=True, help="Ticket ID.")
    p_sh.add_argument("--json", dest="as_json", action="store_true", help="Print raw ticket JSON.")

    p_cl = sub.add_parser("close", help="Mark ticket CLOSED after independent verification.")
    p_cl.add_argument("--project", default=".", help="Project root directory.")
    p_cl.add_argument("--id", required=True, help="Ticket ID.")
    p_cl.add_argument("--note", default="Verified and closed", help="Closure note.")

    p_rl = sub.add_parser("relay", help="Re-push pending_relay tickets from a main-workspace track (refreshes roster IDs).")
    p_rl.add_argument("--project", default=".", help="Project root directory.")
    p_rl.add_argument("--id", default="", help="Optional specific ticket ID; omit to relay all pending_relay open tickets.")
    p_rl.add_argument("--dry-run", action="store_true", help="Preview target conversation IDs without sending.")
    p_rl.add_argument("--no-refresh-ids", action="store_true", help="Keep stored conversation IDs instead of refreshing from control-tower roster.")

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
    if args.command == "show":
        return cmd_show(args)
    if args.command == "close":
        return cmd_close(args)
    if args.command == "relay":
        return cmd_relay(args)
    return cmd_status(args)


if __name__ == "__main__":
    sys.exit(main())
