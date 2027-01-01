#!/usr/bin/env python3
"""Permanent cross-platform test suite for AgentOps OS.

Covers:
  1. Unified `agentops` CLI routing and version check
  2. All 6 project types + monorepo nested git detection & preset auto-selection
  3. Local HTTP ConversationService stub for init/refactor/spawn (zero DeleteConversation)
  4. Doctor checks: .local tracking, AGENTS.md bloat/duplication, cross-zone conflicts, open tickets
  5. ticket_bus.py state machine, illegal transitions, UTF-8 native EXE push, custom REQ-A31 ID,
     and 5-column multi-section control-tower isolation
  6. install_helper.py 9-client install/idempotent update/lossless uninstall/--purge + bin launchers
  7. mine_evolution.py streaming cap, Antigravity/Codex/Claude formats, noise filter, redaction
  8. setup_evolution.py 4 platforms & default --reuse-conversation
  9. End-to-end temp install smoke test running generated agentops(.cmd) launcher

Pure Python 3 stdlib (unittest); runs identically on Linux, macOS, and Windows.
"""

from __future__ import annotations

import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import agentops  # noqa: E402
import bootstrap_project  # noqa: E402
import build_adapters  # noqa: E402
import mine_evolution  # noqa: E402
import setup_evolution  # noqa: E402
import ticket_bus  # noqa: E402


STRIP_LIVE_ENV_KEYS = (
    "ANTIGRAVITY_LS_ADDRESS",
    "ANTIGRAVITY_CSRF_TOKEN",
    "ANTIGRAVITY_CONVERSATION_ID",
    "ANTIGRAVITY_PROJECT_ID",
    "ANTIGRAVITY_AGENTAPI_EXE",
    "AGENT_OPS_OS_AGENTAPI",
)


def run_py(script: Path, *args: str, env: dict[str, str] | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    merged = os.environ.copy()
    for k in STRIP_LIVE_ENV_KEYS:
        merged.pop(k, None)
    if env:
        merged.update(env)
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=merged,
        cwd=str(cwd) if cwd else None,
        timeout=60,
    )


class _FakeConversationServer:
    """In-process Connect HTTP+JSON stub for Antigravity ConversationService."""

    def __init__(self, initial_convs: list[dict]) -> None:
        self.convs: dict[str, dict] = {c["id"]: c for c in initial_convs}
        self.calls: list[tuple[str, dict]] = []
        self.next_id = 1
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, fmt: str, *args) -> None:  # noqa: A002
                return

            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length).decode("utf-8") if length else "{}"
                payload = json.loads(raw) if raw.strip() else {}
                method = self.path.rsplit("/", 1)[-1]
                outer.calls.append((method, payload))

                if method == "ListConversations":
                    items = [
                        c for c in outer.convs.values()
                        if not (c.get("annotations") or {}).get("archived")
                    ]
                    resp = {"conversations": items, "nextPageToken": ""}
                elif method == "CreateConversation":
                    cid = f"conv-new-{outer.next_id:04d}"
                    outer.next_id += 1
                    c = {
                        "id": cid,
                        "metadata": {"createTime": "2027-01-01T00:00:00Z", "tags": payload.get("tags", [])},
                        "annotations": {"title": payload.get("title", ""), "pinned": False, "archived": False},
                        "state": {"summary": payload.get("title", ""), "runState": "RUN_STATE_IDLE", "updateTime": "2027-01-01T00:00:00Z"},
                    }
                    outer.convs[cid] = c
                    resp = {"conversation": c}
                elif method == "UpdateConversation":
                    cid = payload["conversationId"]
                    c = outer.convs[cid]
                    c.setdefault("annotations", {}).update(payload.get("annotations", {}))
                    resp = {"conversation": c}
                elif method == "DeleteConversation":
                    self.send_response(500)
                    self.end_headers()
                    self.wfile.write(b'{"error":"forbidden"}')
                    return
                else:
                    self.send_response(404)
                    self.end_headers()
                    return

                data = json.dumps(resp).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_port
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self) -> "_FakeConversationServer":
        self.thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self.server.shutdown()
        self.server.server_close()


class TestAgentOpsCLI(unittest.TestCase):
    def test_version_and_help(self) -> None:
        self.assertEqual(agentops.VERSION, build_adapters.VERSION)
        p = run_py(SCRIPTS / "agentops.py", "--version")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn(agentops.VERSION, p.stdout)

        h = run_py(SCRIPTS / "agentops.py", "--help")
        self.assertEqual(h.returncode, 0)
        for cmd in ("init", "refactor", "spawn", "doctor", "audit-track", "send", "show", "status", "evolve", "schedule", "verify", "update", "uninstall"):
            self.assertIn(cmd, h.stdout)


class TestBootstrapAndDoctor(unittest.TestCase):
    def test_detect_all_six_types_and_monorepo_nested_git(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            cases = {
                "app_game": ("project.godot", "", "game", "engineering"),
                "app_mobile": ("pubspec.yaml", "name: demo\n", "mobile", "engineering"),
                "app_desktop": ("package.json", '{"devDependencies":{"electron":"33.0.0"}}', "desktop", "engineering"),
                "app_web": ("package.json", '{"dependencies":{"react":"19.0.0"}}', "web", "engineering"),
                "app_backend": ("go.mod", "module example.com/svc\n", "backend", "engineering"),
                "app_cli": ("pyproject.toml", "[project]\nname='tool'\n", "cli", "minimal"),
            }
            for folder, (fname, body, exp_type, exp_preset) in cases.items():
                d = base / folder
                d.mkdir()
                (d / fname).write_text(body, encoding="utf-8")
                got = bootstrap_project.detect_app_type(d)
                self.assertEqual(got, exp_type, folder)
                self.assertEqual(bootstrap_project.default_preset_for_type(got), exp_preset, folder)

            # Multi-repo workspace root with nested git backend+web child repo
            ws = base / "workspace"
            sub = ws / "service"
            (sub / "web").mkdir(parents=True)
            (sub / "go.mod").write_text("module example.com/api\n", encoding="utf-8")
            (sub / "web" / "rsbuild.config.ts").write_text("export default {}\n", encoding="utf-8")
            (ws / ".local").mkdir()
            (ws / ".local" / "control-tower.md").write_text("# Control Tower\n", encoding="utf-8")
            subprocess.check_call(["git", "init", "-q", str(sub)])
            subprocess.check_call(["git", "-C", str(sub), "config", "user.name", "tester"])
            subprocess.check_call(["git", "-C", str(sub), "config", "user.email", "tester@example.com"])
            subprocess.check_call(["git", "-C", str(sub), "add", "."])
            subprocess.check_call(["git", "-C", str(sub), "commit", "-q", "-m", "init"])

            info = bootstrap_project.inspect_workspace(ws)
            self.assertEqual(info["app_type"], "backend")
            self.assertIn("Go", info["stack"])
            self.assertEqual(len(info["nested_git_repos"]), 1)
            self.assertEqual(info["nested_git_repos"][0]["name"], "service")

            doc = run_py(SCRIPTS / "bootstrap_project.py", "doctor", "--project", str(ws))
            self.assertIn("multi-repo git", doc.stdout)
            self.assertNotIn("not a git repository yet", doc.stdout)

    def test_conversation_service_refactor_spawn_zero_deletes(self) -> None:
        initial = [
            {
                "id": "conv-coord-1",
                "annotations": {"title": "Old Coordinator", "pinned": False, "archived": False},
                "state": {"summary": "Old Coordinator", "updateTime": "2026-12-30T10:00:00Z"},
            },
            {
                "id": "conv-dev-new",
                "annotations": {"title": "Backend dev latest", "pinned": False, "archived": False},
                "state": {"summary": "Backend dev latest", "updateTime": "2026-12-31T12:00:00Z"},
            },
            {
                "id": "conv-dev-old",
                "annotations": {"title": "Backend dev old", "pinned": False, "archived": False},
                "state": {"summary": "Backend dev old", "updateTime": "2026-12-20T12:00:00Z"},
            },
        ]
        with tempfile.TemporaryDirectory() as td, _FakeConversationServer(initial) as srv:
            proj = Path(td) / "legacy_web"
            proj.mkdir()
            (proj / "package.json").write_text('{"dependencies":{"react":"19.0.0"}}', encoding="utf-8")
            (proj / "AGENTS.md").write_text("# Legacy Custom Rules\nKeep my own rule intact.\n", encoding="utf-8")
            env = {
                "ANTIGRAVITY_LS_ADDRESS": f"127.0.0.1:{srv.port}",
                "ANTIGRAVITY_CSRF_TOKEN": "tok-test",
                "ANTIGRAVITY_CONVERSATION_ID": "conv-coord-1",
            }
            p_dry = run_py(SCRIPTS / "bootstrap_project.py", "refactor", "--project", str(proj), "--lang", "en", "--force-live", env=env)
            self.assertEqual(p_dry.returncode, 0, p_dry.stderr)
            self.assertIn("ARCHIVE_DUPLICATE", p_dry.stdout)
            self.assertFalse((proj / ".local" / "control-tower.md").exists())

            p_apply = run_py(SCRIPTS / "bootstrap_project.py", "refactor", "--project", str(proj), "--lang", "en", "--force-live", "--apply", env=env)
            self.assertEqual(p_apply.returncode, 0, p_apply.stderr)
            self.assertIn("Keep my own rule intact.", (proj / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertIn(".agentops/rules/project-rules.md", (proj / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertTrue((proj / ".agentops" / "rules" / "project-rules.md").exists())
            self.assertTrue((proj / ".local" / "control-tower.md").exists())
            self.assertTrue(srv.convs["conv-dev-old"]["annotations"]["archived"])
            self.assertTrue(srv.convs["conv-coord-1"]["annotations"]["pinned"])
            self.assertTrue(srv.convs["conv-dev-new"]["annotations"]["pinned"])
            self.assertTrue(any((proj / ".local" / "bootstrap-prompts").glob("calibration-*.md")))

            # Spawn deduplicates existing dev and spawns debug cleanly
            p_dup = run_py(SCRIPTS / "bootstrap_project.py", "spawn", "--project", str(proj), "--role", "dev", "--lang", "en", "--force-live", "--apply", env=env)
            self.assertEqual(p_dup.returncode, 2)
            p_dbg = run_py(SCRIPTS / "bootstrap_project.py", "spawn", "--project", str(proj), "--role", "debug", "--lang", "en", "--force-live", "--apply", env=env)
            self.assertEqual(p_dbg.returncode, 0, p_dbg.stderr)

            methods = [m for m, _ in srv.calls]
            self.assertNotIn("DeleteConversation", methods)

    def test_temp_dir_blocks_live_conversation_service(self) -> None:
        initial = [
            {
                "id": "conv-live-1",
                "annotations": {"title": "【总控】全局调度与复审", "pinned": True, "archived": False},
                "state": {"summary": "【总控】全局调度与复审", "updateTime": "2027-01-01T00:00:00Z"},
            }
        ]
        with tempfile.TemporaryDirectory() as td, _FakeConversationServer(initial) as srv:
            proj = Path(td) / "temp_demo"
            proj.mkdir()
            (proj / "package.json").write_text('{"dependencies":{"react":"19.0.0"}}', encoding="utf-8")
            env = {
                "ANTIGRAVITY_LS_ADDRESS": f"127.0.0.1:{srv.port}",
                "ANTIGRAVITY_CSRF_TOKEN": "tok-test",
                "ANTIGRAVITY_CONVERSATION_ID": "conv-live-1",
            }
            # Without --force-live, temp dir MUST stay offline and make zero RPC calls
            p = run_py(SCRIPTS / "bootstrap_project.py", "init", "--project", str(proj), "--lang", "en", "--apply", env=env)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("temp directory guard", p.stdout)
            self.assertEqual(len(srv.calls), 0)
            self.assertEqual(srv.convs["conv-live-1"]["annotations"]["title"], "【总控】全局调度与复审")

    def test_doctor_catches_bloat_conflicts_and_tracked_local(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "conflict_repo"
            ao_home = Path(td) / "ao_home"
            proj.mkdir()
            (proj / "go.mod").write_text("module example.com/app\n", encoding="utf-8")
            (proj / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
            (proj / ".agentops" / "rules").mkdir(parents=True)
            (proj / ".agentops" / "rules" / "project-rules.md").write_text(
                "# Rules\n- Commit directly to main.\n- Always recreate container with docker compose up -d recreate.\n- Please skip dual review.\n",
                encoding="utf-8",
            )
            (proj / "AGENTS.md").write_text(
                "# AgentOps OS\n- Never push directly to main.\n- Always use zero-downtime swaps.\n" + ("x" * 12500),
                encoding="utf-8",
            )
            (proj / ".local" / "bus").mkdir(parents=True)
            (proj / ".local" / "bus" / "REQ-01.json").write_text(json.dumps({"id": "REQ-01", "state": "OPEN"}), encoding="utf-8")
            subprocess.check_call(["git", "init", "-q", str(proj)])
            subprocess.check_call(["git", "-C", str(proj), "config", "user.name", "tester"])
            subprocess.check_call(["git", "-C", str(proj), "config", "user.email", "tester@example.com"])
            subprocess.check_call(["git", "-C", str(proj), "add", "-f", ".local/bus/REQ-01.json"])

            doc = run_py(SCRIPTS / "bootstrap_project.py", "doctor", "--project", str(proj), env={"AGENT_OPS_OS_HOME": str(ao_home)})
            self.assertNotEqual(doc.returncode, 0)
            self.assertIn("tracked files under .local/", doc.stdout)
            self.assertIn("branch conflict", doc.stdout)
            self.assertIn("deploy conflict", doc.stdout)
            self.assertIn("safety-floor override", doc.stdout)
            self.assertIn("1 open ticket(s)", doc.stdout)
            self.assertIn(">= 12 KB", doc.stdout)


class TestTicketBus(unittest.TestCase):
    def test_state_machine_native_utf8_and_5col_ledger_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "proj"
            proj.mkdir()
            (proj / ".local").mkdir()
            ads_section = "## 5. Ads 进度\n\n| 日期 | 消耗 |\n| --- | --- |\n| 2027-01-01 | $10 |\n"
            ct_content = (
                "# Control Tower\n\n"
                "## 1. 角色分工\n\n"
                "| 角色 | 直达 |\n"
                "| --- | --- |\n"
                "| 【总控】调度 | [打开](conversation://11111111-1111-1111-1111-111111111111) |\n"
                "| 【开发】代码 | [打开](conversation://22222222-2222-2222-2222-222222222222) |\n\n"
                + ads_section
                + "\n## 6. 跨线待开发需求\n\n"
                "| 编号 | 提出方 | 需求描述 | 涉及路由 / 模块 | 状态 |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| `REQ-A01` | 【总控】 | 旧任务 | `api/` | `CLOSED` |\n\n"
                "## 7. 其他说明\n\nKeep me unchanged.\n"
            )
            (proj / ".local" / "control-tower.md").write_text(ct_content, encoding="utf-8")

            # Fake native executable script logging argv cleanly (UTF-8)
            log_file = Path(td) / "native_calls.jsonl"
            fake_exe = Path(td) / "fake_agentapi.py"
            fake_exe.write_text(
                "import json, sys\n"
                f"open({str(log_file)!r}, 'a', encoding='utf-8').write(json.dumps(sys.argv[1:], ensure_ascii=False) + '\\n')\n"
                "print('{\"ok\": true}')\n",
                encoding="utf-8",
            )
            # Wrapper for AGENT_OPS_OS_AGENTAPI (non-batch on POSIX, .cmd shim test separately)
            shim = Path(td) / ("agentapi_shim.cmd" if os.name == "nt" else "agentapi_shim")
            if os.name == "nt":
                shim.write_text(f'@echo off\r\n"{sys.executable}" "{fake_exe}" %*\r\n', encoding="utf-8")
            else:
                shim.write_text(f'#!/usr/bin/env sh\nexec "{sys.executable}" "{fake_exe}" "$@"\n', encoding="utf-8")
                shim.chmod(0o755)

            env = {"AGENT_OPS_OS_AGENTAPI": str(shim)}
            p_send = run_py(
                SCRIPTS / "ticket_bus.py", "send",
                "--project", str(proj), "--id", "REQ-A31",
                "--from", "coordinator", "--to", "dev",
                "--title", "修复重试退避", "--mode", "commit-push",
                "--body", "先核实时代码与调用方", env=env,
            )
            self.assertEqual(p_send.returncode, 0, p_send.stderr)
            self.assertIn("delivered", p_send.stdout)

            # Verify section 5 untouched & section 6 kept 5 columns
            updated_ct = (proj / ".local" / "control-tower.md").read_text(encoding="utf-8")
            self.assertIn(ads_section, updated_ct)
            self.assertIn("## 7. 其他说明\n\nKeep me unchanged.", updated_ct)
            req_lines = [ln for ln in updated_ct.splitlines() if "`REQ-A31`" in ln]
            self.assertEqual(len(req_lines), 1)
            self.assertEqual(len(ticket_bus._split_md_cells(req_lines[0])), 5)

            # Illegal transition OPEN -> VERIFIED must fail
            p_bad = run_py(SCRIPTS / "ticket_bus.py", "transition", "--project", str(proj), "--id", "REQ-A31", "--state", "VERIFIED", "--note", "bad", "--no-push")
            self.assertNotEqual(p_bad.returncode, 0)

            # Valid lifecycle: AUDITED -> APPROVED -> DONE -> CLOSED
            self.assertEqual(run_py(SCRIPTS / "ticket_bus.py", "transition", "--project", str(proj), "--id", "REQ-A31", "--state", "AUDITED", "--note", "checked", env=env).returncode, 0)
            self.assertEqual(run_py(SCRIPTS / "ticket_bus.py", "transition", "--project", str(proj), "--id", "REQ-A31", "--state", "APPROVED", "--note", "go", env=env).returncode, 0)
            self.assertEqual(run_py(SCRIPTS / "ticket_bus.py", "reply", "--project", str(proj), "--id", "REQ-A31", "--status", "DONE", "--sha", "abc1234", "--tests", "ok", "--summary", "done", env=env).returncode, 0)
            p_show = run_py(SCRIPTS / "ticket_bus.py", "show", "--project", str(proj), "--id", "REQ-A31")
            self.assertEqual(p_show.returncode, 0, p_show.stderr)
            self.assertIn("修复重试退避", p_show.stdout)
            self.assertIn("先核实时代码与调用方", p_show.stdout)
            self.assertIn("Summary: done", p_show.stdout)
            p_show_json = run_py(SCRIPTS / "ticket_bus.py", "show", "--project", str(proj), "--id", "REQ-A31", "--json")
            self.assertEqual(p_show_json.returncode, 0, p_show_json.stderr)
            self.assertEqual(json.loads(p_show_json.stdout)["id"], "REQ-A31")
            self.assertNotEqual(run_py(SCRIPTS / "ticket_bus.py", "show", "--project", str(proj), "--id", "REQ-MISSING").returncode, 0)
            self.assertEqual(run_py(SCRIPTS / "ticket_bus.py", "close", "--project", str(proj), "--id", "REQ-A31", "--note", "verified").returncode, 0)

            # Verify --body-file and ad-hoc reply without prior send (e.g. trial-response-ended-at-fix)
            body_fp = Path(td) / "body.md"
            body_fp.write_text("多行中文工单正文\n第二行：$100 & | % 测试", encoding="utf-8")
            p_bf = run_py(
                SCRIPTS / "ticket_bus.py", "send",
                "--project", str(proj), "--id", "REQ-A32",
                "--from", "coordinator", "--to", "dev",
                "--title", "文件正文测试", "--mode", "plan-only",
                "--body-file", str(body_fp), "--no-push",
            )
            self.assertEqual(p_bf.returncode, 0, p_bf.stderr)
            self.assertIn("多行中文工单正文", (proj / ".local" / "bus" / "REQ-A32.json").read_text(encoding="utf-8"))
            self.assertEqual(run_py(SCRIPTS / "ticket_bus.py", "close", "--project", str(proj), "--id", "REQ-A32").returncode, 0)

            sum_fp = Path(td) / "sum.md"
            sum_fp.write_text("已完成上线与回补验证", encoding="utf-8")
            p_adhoc = run_py(
                SCRIPTS / "ticket_bus.py", "reply",
                "--project", str(proj), "--id", "trial-response-ended-at-fix",
                "--from", "dev", "--to", "coordinator",
                "--title", "体验台回补", "--status", "DONE",
                "--sha", "def5678", "--tests", "go test -race",
                "--summary-file", str(sum_fp), env=env,
            )
            self.assertEqual(p_adhoc.returncode, 0, p_adhoc.stderr)
            self.assertIn("delivered", p_adhoc.stdout)
            adhoc_data = json.loads((proj / ".local" / "bus" / "trial-response-ended-at-fix.json").read_text(encoding="utf-8"))
            self.assertEqual(adhoc_data["from"], "coordinator")
            self.assertEqual(adhoc_data["to"], "dev")
            self.assertEqual(adhoc_data["from_conv_id"], "11111111-1111-1111-1111-111111111111")
            self.assertEqual(run_py(SCRIPTS / "ticket_bus.py", "close", "--project", str(proj), "--id", "trial-response-ended-at-fix").returncode, 0)

            p_st = run_py(SCRIPTS / "ticket_bus.py", "status", "--project", str(proj), "--open-only")
            self.assertIn("0 open", p_st.stdout)
            calls = [json.loads(ln) for ln in log_file.read_text(encoding="utf-8").splitlines()]
            self.assertGreaterEqual(len(calls), 3)

            # Verify direct ANTIGRAVITY_AGENTAPI_EXE codepath (passes ["agentapi", "send-message", ...])
            native_log = Path(td) / "native_direct.jsonl"
            native_bin = Path(td) / ("native_bin.exe" if os.name == "nt" else "native_bin")
            if os.name != "nt":
                native_bin.write_text(
                    f'#!/usr/bin/env sh\nexec "{sys.executable}" -c "import json,sys; open({str(native_log)!r},\'a\',encoding=\'utf-8\').write(json.dumps(sys.argv[1:],ensure_ascii=False)+\'\\n\')" "$@"\n',
                    encoding="utf-8",
                )
                native_bin.chmod(0o755)
                prev_env = {k: os.environ.get(k) for k in ("AGENT_OPS_OS_AGENTAPI", "ANTIGRAVITY_AGENTAPI_EXE")}
                try:
                    os.environ.pop("AGENT_OPS_OS_AGENTAPI", None)
                    os.environ["ANTIGRAVITY_AGENTAPI_EXE"] = str(native_bin)
                    ok, note = ticket_bus.try_push_agentapi("22222222-2222-2222-2222-222222222222", "【中文标题】", "中文消息 100% | ok", False)
                    self.assertTrue(ok, note)
                    self.assertIn("native", note)
                    argv_seen = json.loads(native_log.read_text(encoding="utf-8").strip())
                    self.assertEqual(argv_seen[:2], ["agentapi", "send-message"])
                    self.assertIn("中文消息 100% | ok", argv_seen[-1])
                finally:
                    for k, v in prev_env.items():
                        if v is None:
                            os.environ.pop(k, None)
                        else:
                            os.environ[k] = v

    def test_roster_first_sender_id_pending_relay_and_relay_cmd(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "proj"
            (proj / ".local").mkdir(parents=True)
            ct = (
                "# Control Tower\n\n"
                "## 1. 角色分工\n\n"
                "| 角色 | 直达 |\n"
                "| --- | --- |\n"
                "| 【邮箱】收信 | [打开](conversation://55555555-5555-5555-5555-555555555555) |\n"
                "| 【广告】投放 | [打开](conversation://66666666-6666-6666-6666-666666666666) |\n\n"
                "## 6. 跨线待开发需求\n\n"
                "| 编号 | 提出方 | 需求描述 | 模块 | 状态 |\n"
                "| --- | --- | --- | --- | --- |\n"
            )
            (proj / ".local" / "control-tower.md").write_text(ct, encoding="utf-8")

            fail_py = Path(td) / "fail_agentapi.py"
            fail_py.write_text("import sys; sys.stderr.write('PermissionDenied: cross-project\\n'); sys.exit(1)\n", encoding="utf-8")
            fail_shim = Path(td) / ("fail.cmd" if os.name == "nt" else "fail")
            if os.name == "nt":
                fail_shim.write_text(f'@echo off\r\n"{sys.executable}" "{fail_py}" %*\r\n', encoding="utf-8")
            else:
                fail_shim.write_text(f'#!/usr/bin/env sh\nexec "{sys.executable}" "{fail_py}" "$@"\n', encoding="utf-8")
                fail_shim.chmod(0o755)

            # Isolated scheduled automation runs with its own ANTIGRAVITY_CONVERSATION_ID
            env_fail = {
                "AGENT_OPS_OS_AGENTAPI": str(fail_shim),
                "ANTIGRAVITY_CONVERSATION_ID": "99999999-9999-9999-9999-999999999999",
            }
            p_send = run_py(
                SCRIPTS / "ticket_bus.py", "send",
                "--project", str(proj), "--id", "mail-test-relay",
                "--from", "mail", "--to", "ads",
                "--title", "核实通知", "--mode", "read-only",
                "--body", "测试跨项目隔离落盘", env=env_fail,
            )
            self.assertEqual(p_send.returncode, 0, p_send.stderr)
            self.assertIn("agentops relay", p_send.stdout)

            fp = proj / ".local" / "bus" / "mail-test-relay.json"
            data = json.loads(fp.read_text(encoding="utf-8"))
            self.assertEqual(data["from_conv_id"], "55555555-5555-5555-5555-555555555555")
            self.assertEqual(data["to_conv_id"], "66666666-6666-6666-6666-666666666666")
            self.assertEqual(data["push_status"], "pending_relay")

            p_st = run_py(SCRIPTS / "ticket_bus.py", "status", "--project", str(proj), "--open-only")
            self.assertIn("pending_relay", p_st.stdout)
            self.assertIn("pending_relay=1", p_st.stdout)

            # Simulate legacy ticket created before fix with isolated automation from_conv_id
            data["from_conv_id"] = "99999999-9999-9999-9999-999999999999"
            fp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            ok_log = Path(td) / "relay_ok.jsonl"
            ok_py = Path(td) / "ok_agentapi.py"
            ok_py.write_text(
                f"import json, sys; open({str(ok_log)!r}, 'a', encoding='utf-8').write(json.dumps(sys.argv[1:], ensure_ascii=False) + '\\n')\n",
                encoding="utf-8",
            )
            ok_shim = Path(td) / ("ok.cmd" if os.name == "nt" else "ok")
            if os.name == "nt":
                ok_shim.write_text(f'@echo off\r\n"{sys.executable}" "{ok_py}" %*\r\n', encoding="utf-8")
            else:
                ok_shim.write_text(f'#!/usr/bin/env sh\nexec "{sys.executable}" "{ok_py}" "$@"\n', encoding="utf-8")
                ok_shim.chmod(0o755)

            p_rel = run_py(
                SCRIPTS / "ticket_bus.py", "relay",
                "--project", str(proj), env={"AGENT_OPS_OS_AGENTAPI": str(ok_shim)},
            )
            self.assertEqual(p_rel.returncode, 0, p_rel.stdout + p_rel.stderr)
            repaired = json.loads(fp.read_text(encoding="utf-8"))
            self.assertEqual(repaired["from_conv_id"], "55555555-5555-5555-5555-555555555555")
            self.assertEqual(repaired["push_status"], "delivered")
            seen = json.loads(ok_log.read_text(encoding="utf-8").strip())
            self.assertIn("66666666-6666-6666-6666-666666666666", seen)

    def test_temp_dir_blocks_inherited_antigravity_push(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "temp_bus_proj"
            (proj / ".local").mkdir(parents=True)
            fake_bin = Path(td) / "fake_agy.exe"
            fake_bin.write_bytes(b"")
            env_live = {
                "ANTIGRAVITY_CONVERSATION_ID": "conv-live-999",
                "ANTIGRAVITY_AGENTAPI_EXE": str(fake_bin),
            }
            p_empty = run_py(
                SCRIPTS / "ticket_bus.py", "send",
                "--project", str(proj), "--id", "REQ-01",
                "--from", "coordinator", "--to", "dev",
                "--title", "Temp guard no roster", "--mode", "read-only",
                "--body", "Verify env conversation ID is not captured in temp dir",
                env=env_live,
            )
            self.assertEqual(p_empty.returncode, 0, p_empty.stderr)
            self.assertIn("no recipient conversation ID", p_empty.stdout)
            t1 = json.loads((proj / ".local" / "bus" / "REQ-01.json").read_text(encoding="utf-8"))
            self.assertEqual(t1["from_conv_id"], "")

            ct = (
                "# Control Tower\n\n"
                "## 1. Roles\n\n"
                "| Role | Link |\n"
                "| --- | --- |\n"
                "| [Dev] Code | [Open](conversation://22222222-2222-2222-2222-222222222222) |\n\n"
                "## Ticket Bus Ledger (`REQ-XX`)\n\n"
                "| ID | From | To | Mode | Status | Notes |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
            )
            (proj / ".local" / "control-tower.md").write_text(ct, encoding="utf-8")
            p_roster = run_py(
                SCRIPTS / "ticket_bus.py", "send",
                "--project", str(proj), "--id", "REQ-02",
                "--from", "coordinator", "--to", "dev",
                "--title", "Temp guard with roster", "--mode", "read-only",
                "--body", "Verify temp directory guard blocks inherited native push",
                env=env_live,
            )
            self.assertEqual(p_roster.returncode, 0, p_roster.stderr)
            self.assertIn("temp directory guard", p_roster.stdout)
            t2 = json.loads((proj / ".local" / "bus" / "REQ-02.json").read_text(encoding="utf-8"))
            self.assertEqual(t2["from_conv_id"], "")
            self.assertEqual(t2["push_status"], "pending_relay")


class TestInstallAndUninstall(unittest.TestCase):
    def test_all_clients_install_update_uninstall_purge_preserves_user_rules(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            home = base / "home"
            proj = base / "proj"
            ao_home = home / ".agent-ops-os"
            adapters = base / "adapters"
            home.mkdir()
            proj.mkdir()
            build_adapters.build_all(adapters, lang="en", include_zh_plugin=True)

            # Seed pre-existing user files
            (home / ".claude").mkdir()
            (home / ".claude" / "CLAUDE.md").write_text("# My Personal Claude Rule\n", encoding="utf-8")
            (proj / ".cursor" / "rules").mkdir(parents=True)
            (proj / ".cursor" / "rules" / "custom-team.mdc").write_text("# Keep me\n", encoding="utf-8")

            env = {"AGENT_OPS_OS_HOME": str(ao_home)}
            p_in = run_py(
                SCRIPTS / "install_helper.py", "--action", "install", "--tool", "all",
                "--scope", "global", "--adapters-dir", str(adapters), "--repo-dir", str(ROOT),
                "--home-dir", str(home), "--project-dir", str(proj), env=env,
            )
            self.assertEqual(p_in.returncode, 0, p_in.stderr)
            self.assertTrue((home / ".gemini" / "config" / "plugins" / "agent-ops-os" / "plugin.json").exists())
            self.assertIn("@~/.claude/CLAUDE.agent-ops-os.md", (home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertTrue((proj / ".clinerules" / "agent-ops-os.md").exists())
            self.assertTrue((ao_home / "bin" / "agentops").exists())
            self.assertTrue((ao_home / "bin" / "agentops.cmd").exists())

            # Smoke test the generated CLI launcher in this isolated temp install
            launcher = ao_home / "bin" / ("agentops.cmd" if os.name == "nt" else "agentops")
            p_ver = subprocess.run([str(launcher), "--version"], capture_output=True, text=True, timeout=20)
            self.assertEqual(p_ver.returncode, 0, p_ver.stderr)
            self.assertIn(agentops.VERSION, p_ver.stdout)
            p_bad = subprocess.run([str(launcher), "unknown-cmd"], capture_output=True, text=True, timeout=20)
            self.assertEqual(p_bad.returncode, 2, f"expected exit 2, got {p_bad.returncode}: {p_bad.stdout}{p_bad.stderr}")

            # Seed personal overlay and confirm normal uninstall preserves it
            (ao_home / "local-rules").mkdir(parents=True, exist_ok=True)
            (ao_home / "local-rules" / "personal-rules.md").write_text("# My Habits\n", encoding="utf-8")

            p_un = run_py(
                SCRIPTS / "install_helper.py", "--action", "uninstall", "--tool", "all",
                "--scope", "global", "--adapters-dir", str(adapters), "--repo-dir", str(ROOT),
                "--home-dir", str(home), "--project-dir", str(proj), env=env,
            )
            self.assertEqual(p_un.returncode, 0, p_un.stderr)
            self.assertIn("# My Personal Claude Rule", (home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertNotIn("agent-ops-os:start", (home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertTrue((proj / ".cursor" / "rules" / "custom-team.mdc").exists())
            self.assertEqual(list((proj / ".cursor" / "rules").glob("agentops-*.mdc")), [])
            self.assertTrue((ao_home / "local-rules" / "personal-rules.md").exists())
            self.assertFalse((ao_home / "bin").exists())

            # Purge clears personal overlay
            p_pu = run_py(
                SCRIPTS / "install_helper.py", "--action", "uninstall", "--tool", "all",
                "--scope", "global", "--purge-home",
                "--home-dir", str(home), "--project-dir", str(proj), env=env,
            )
            self.assertEqual(p_pu.returncode, 0, p_pu.stderr)
            self.assertFalse((ao_home / "local-rules").exists())


class TestEvolutionAndScheduler(unittest.TestCase):
    def test_streaming_miner_parses_three_formats_filters_noise_and_redacts(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            ao_home = base / "ao_home"
            logs = base / "logs"
            logs.mkdir()

            ag_log = logs / "ag.jsonl"
            ag_log.write_text(
                "\n".join([
                    json.dumps({"type": "USER_INPUT", "content": "<USER_REQUEST>\nAlways do concise replies and skip secret@example.com for AcmeProj\n</USER_REQUEST>"}),
                    json.dumps({"type": "USER_INPUT", "content": "<USER_REQUEST>\n你是 开发线，先读手册\n</USER_REQUEST>"}),
                ]) + "\n",
                encoding="utf-8",
            )
            codex_log = logs / "codex.jsonl"
            codex_log.write_text(
                json.dumps({"payload": {"role": "user", "content": [{"type": "input_text", "text": "Make this a rule: keep answers short, prefer pytest."}]}}) + "\n",
                encoding="utf-8",
            )
            claude_log = logs / "claude.jsonl"
            claude_log.write_text(
                json.dumps({"type": "user", "message": {"content": "I prefer concise replies without filler"}}) + "\n",
                encoding="utf-8",
            )
            profile = base / "profile.json"
            profile.write_text(
                json.dumps({
                    "since_days": 30,
                    "min_distinct_conversations": 2,
                    "include_builtin_sources": False,
                    "extra_log_paths": [str(logs)],
                    "custom_redactions": [{"pattern": "AcmeProj", "replacement": "<PROJ>"}],
                }),
                encoding="utf-8",
            )
            p = run_py(
                SCRIPTS / "mine_evolution.py", "--profile", str(profile), "--only-extra", "--dry-run",
                env={"AGENT_OPS_OS_HOME": str(ao_home)},
            )
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("HIGH", p.stdout)
            self.assertNotIn("secret@example.com", p.stdout)
            self.assertNotIn("AcmeProj", p.stdout)
            self.assertIn("<EMAIL>", p.stdout)
            self.assertIn("<PROJ>", p.stdout)
            self.assertNotIn("你是 开发线", p.stdout)

    def test_setup_evolution_all_four_platforms_and_reuse_conv(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "sched"
            ag_t, ag_body, _ = setup_evolution.build_antigravity("en", "UTC", "sun", 22, Path(td), out)
            self.assertIn("--reuse-conversation", ag_body)
            self.assertIn("0 22 * * 0", ag_body)
            self.assertTrue(ag_t.name == "sidecar.json")
            _, win_body, win_note = setup_evolution.build_windows_task("sun", 22, Path(td), out)
            self.assertIn("mine_evolution.py", win_body)
            self.assertIn("/SC WEEKLY /D SUN", win_note)
            _, mac_body, _ = setup_evolution.build_macos_launchd("sun", 22, Path(td), out)
            self.assertIn("<key>Weekday</key>", mac_body)
            _, lin_body, _ = setup_evolution.build_linux_cron("UTC", "sun", 22, Path(td), out)
            self.assertIn("CRON_TZ=UTC", lin_body)
            self.assertIn("0 22 * * 0", lin_body)

            # Daily cadence option across all 4 platforms (weekly remains CLI default)
            _, ag_daily, _ = setup_evolution.build_antigravity("zh", "Asia/Shanghai", "daily", 8, Path(td), out)
            self.assertIn("CRON_TZ=Asia/Shanghai 0 8 * * *", ag_daily)
            _, _, win_daily_note = setup_evolution.build_windows_task("daily", 8, Path(td), out)
            self.assertIn("/SC DAILY", win_daily_note)
            self.assertNotIn("/D ", win_daily_note)
            _, mac_daily, _ = setup_evolution.build_macos_launchd("daily", 8, Path(td), out)
            self.assertNotIn("<key>Weekday</key>", mac_daily)
            self.assertIn("<integer>8</integer>", mac_daily)
            _, lin_daily, _ = setup_evolution.build_linux_cron("Asia/Shanghai", "daily", 8, Path(td), out)
            self.assertIn("0 8 * * *", lin_daily)

    def test_e2e_launcher_init_send_status_doctor(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            proj = base / "demo_web"
            proj.mkdir()
            (proj / "package.json").write_text('{"dependencies":{"react":"19.0.0"}}', encoding="utf-8")
            subprocess.check_call(["git", "init", "-q", str(proj)])
            subprocess.check_call(["git", "-C", str(proj), "config", "user.name", "tester"])
            subprocess.check_call(["git", "-C", str(proj), "config", "user.email", "tester@example.com"])

            cli = SCRIPTS / "agentops.py"
            adapters = base / "adapters"
            build_adapters.build_all(adapters, lang="en", include_zh_plugin=True)
            self.assertEqual(
                run_py(
                    SCRIPTS / "install_helper.py", "--action", "install", "--tool", "universal",
                    "--scope", "project", "--adapters-dir", str(adapters), "--repo-dir", str(ROOT),
                    "--home-dir", str(base / "home"), "--project-dir", str(proj),
                ).returncode,
                0,
            )
            self.assertEqual(run_py(cli, "init", "--project", str(proj), "--lang", "en", "--offline", "--apply").returncode, 0)
            self.assertEqual(run_py(cli, "send", "--project", str(proj), "--from", "coordinator", "--to", "dev", "--title", "Add health endpoint", "--mode", "commit-push", "--body", "Include test.", "--no-push").returncode, 0)
            st = run_py(cli, "status", "--project", str(proj), "--open-only")
            self.assertEqual(st.returncode, 0)
            self.assertIn("REQ-01", st.stdout)
            self.assertEqual(run_py(cli, "reply", "--project", str(proj), "--id", "REQ-01", "--status", "DONE", "--summary", "done", "--no-push").returncode, 0)
            self.assertEqual(run_py(cli, "close", "--project", str(proj), "--id", "REQ-01").returncode, 0)
            st2 = run_py(cli, "status", "--project", str(proj), "--open-only")
            self.assertIn("0 open", st2.stdout)
            subprocess.check_call(["git", "-C", str(proj), "add", "-A"])
            subprocess.check_call(["git", "-C", str(proj), "commit", "-q", "-m", "init"])
            doc = run_py(cli, "doctor", "--project", str(proj), "--offline")
            self.assertEqual(doc.returncode, 0, doc.stdout + doc.stderr)
            self.assertNotIn("duplicates global OS", doc.stdout)
            self.assertIn("control-tower <= 15 KB", doc.stdout)
            self.assertIn("no MECE domain overlap", doc.stdout)
            self.assertIn("role plans fresh <=14d", doc.stdout)

    def test_v2_mece_cockpit_budget_dag_and_audit_track(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "v2_saas"
            proj.mkdir()
            (proj / "package.json").write_text('{"dependencies":{"react":"19.0.0"}}', encoding="utf-8")
            cli = SCRIPTS / "agentops.py"

            # Init creates compact cockpit and coordinator/dev operating cards
            p_init = run_py(cli, "init", "--project", str(proj), "--lang", "en", "--offline", "--apply")
            self.assertEqual(p_init.returncode, 0, p_init.stdout + p_init.stderr)
            self.assertTrue((proj / ".local" / "roles" / "coordinator-os.md").is_file())
            self.assertTrue((proj / ".local" / "roles" / "dev-os.md").is_file())

            # Balanced AND daily 4-wave DAG schedules must pass inversion checks cleanly
            for cadence in ("balanced", "daily"):
                p_sch = run_py(
                    cli, "schedule", "--mode", "project-waves",
                    "--project", str(proj), "--preset", "full-ops",
                    "--cadence", cadence, "--client", "antigravity", "--lang", "zh", "--tz", "Asia/Shanghai",
                )
                self.assertEqual(p_sch.returncode, 0, p_sch.stdout + p_sch.stderr)
                self.assertEqual(bootstrap_project.check_dag_schedule_inversions(proj), [], f"cadence={cadence}")

            # Clean audit-track passes on fresh init cards
            p_aud_ok = run_py(cli, "audit-track", "--project", str(proj), "--role", "all")
            self.assertEqual(p_aud_ok.returncode, 0, p_aud_ok.stdout + p_aud_ok.stderr)

            # Inject cockpit bloat (>15 KB), MECE overlap, stale role date, and DAG inversion
            (proj / ".local" / "control-tower.md").write_text("# Bloated\n" + ("x" * 16000), encoding="utf-8")
            seo_card = proj / ".local" / "roles" / "seo-os.md"
            seo_card.write_text(
                "---\nrole: seo\nwave: 3\nupstream_deps: [ads, ops]\n"
                "owned_domains: [search-seo, main-repo-code]\nowned_assets: [sitemap]\n"
                "last_reviewed: 2026-01-01\nplan_horizon_days: 14\nnorth_star: \"Organic signups\"\n---\n# SEO\n",
                encoding="utf-8",
            )
            wp = proj / ".local" / "schedules" / "wave-plan.json"
            wp_data = json.loads(wp.read_text(encoding="utf-8"))
            wp_data["jobs"].append({
                "id": "bad-inv", "owner_role": "ops", "wave": 2,
                "upstream_deps": ["debug"], "tier": "daily_radar",
                "times": "08:00", "minute_of_day": 480, "enabled": True,
            })
            wp.write_text(json.dumps(wp_data, indent=2), encoding="utf-8")

            doc_bad = run_py(cli, "doctor", "--project", str(proj), "--offline")
            self.assertNotEqual(doc_bad.returncode, 0)
            self.assertIn("control-tower <= 15 KB", doc_bad.stdout)
            self.assertIn("archive history", doc_bad.stdout)
            self.assertIn("main-repo-code", doc_bad.stdout)
            self.assertIn("plan stale", doc_bad.stdout)
            self.assertIn("runs before upstream", doc_bad.stdout)

            p_aud_bad = run_py(cli, "audit-track", "--project", str(proj), "--role", "seo", "--emit-ticket")
            self.assertNotEqual(p_aud_bad.returncode, 0)
            self.assertIn("DRIFT_WARN", p_aud_bad.stdout)
            self.assertTrue((proj / ".local" / "bus" / "COURSE-CORRECTION-seo.json").is_file())

    def test_dual_loop_evolution_mining_offensive_signals(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ao_home = Path(td) / "ao_home"
            ao_home.mkdir()
            log_file = Path(td) / "transcript.jsonl"
            lines = [
                json.dumps({"role": "user", "content": "This winning channel converted our first paid user, scale up!"}),
                json.dumps({"role": "user", "content": "Kill this idle patrol with zero conversion immediately."}),
                json.dumps({"role": "user", "content": "Two chats have duplicate owner overlap and inverted schedule."}),
            ]
            log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
            profile = Path(td) / "profile.json"
            profile.write_text(json.dumps({"extra_log_paths": [str(log_file)], "min_conversations_for_high": 1}), encoding="utf-8")
            p = run_py(SCRIPTS / "mine_evolution.py", "--profile", str(profile), "--only-extra", "--dry-run", env={"AGENT_OPS_OS_HOME": str(ao_home)})
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("Defensive Candidates", p.stdout)
            self.assertIn("Offensive & Governance Candidates", p.stdout)
            self.assertIn("`growth_win`", p.stdout)
            self.assertIn("`strategy_cull`", p.stdout)
            self.assertIn("`role_drift`", p.stdout)


if __name__ == "__main__":
    unittest.main()
