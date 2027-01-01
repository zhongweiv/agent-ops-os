#!/usr/bin/env python3
"""9-client official format & install contract compliance tests for AgentOps OS.

Covers every install target (Antigravity, Claude Code, OpenAI Codex CLI, Cursor,
Gemini CLI, and Universal [Windsurf, GitHub Copilot, Cline, OpenCode]) across:
  - Both global and project scopes
  - Both EN and ZH compiled languages
  - Idempotent reinstall / update (single managed block pair)
  - Negative detection in verify_install.py (broken links, bad frontmatter, duplicate markers)
  - Lossless uninstall preserving pre-existing user rules, custom skills, and custom Cursor .mdc
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import build_adapters  # noqa: E402
import verify_install  # noqa: E402

ALL_TARGETS = ("antigravity", "claude", "codex", "cursor", "gemini", "universal")


def run_py(script: Path, *args: str, env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    import os

    env = os.environ.copy()
    for k in (
        "ANTIGRAVITY_LS_ADDRESS",
        "ANTIGRAVITY_CSRF_TOKEN",
        "ANTIGRAVITY_CONVERSATION_ID",
        "ANTIGRAVITY_PROJECT_ID",
        "ANTIGRAVITY_AGENTAPI_EXE",
        "AGENT_OPS_OS_AGENTAPI",
    ):
        env.pop(k, None)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=60,
    )


class TestClientContracts(unittest.TestCase):
    def test_all_nine_clients_both_scopes_both_languages_and_idempotent_update(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            compiled: dict[str, Path] = {}
            for lang in ("en", "zh"):
                ad = base / f"adapters-{lang}"
                build_adapters.build_all(ad, lang=lang, include_zh_plugin=(lang == "en"))
                compiled[lang] = ad

            for lang in ("en", "zh"):
                for scope in ("global", "project"):
                    for tool in ALL_TARGETS:
                        with self.subTest(lang=lang, scope=scope, tool=tool):
                            home = base / f"h-{lang}-{scope}-{tool}"
                            proj = base / f"p-{lang}-{scope}-{tool}"
                            ao_home = home / ".agent-ops-os"
                            home.mkdir(parents=True, exist_ok=True)
                            proj.mkdir(parents=True, exist_ok=True)

                            # Seed coexisting user files that must survive install, update, and uninstall.
                            (home / ".claude").mkdir(parents=True, exist_ok=True)
                            (home / ".claude" / "CLAUDE.md").write_text("# User Global Claude\n", encoding="utf-8")
                            (home / ".claude" / "skills" / "my-custom-skill").mkdir(parents=True, exist_ok=True)
                            (home / ".claude" / "skills" / "my-custom-skill" / "SKILL.md").write_text("# Custom\n", encoding="utf-8")
                            (home / ".codex").mkdir(parents=True, exist_ok=True)
                            (home / ".codex" / "AGENTS.md").write_text("# User Global Codex\n", encoding="utf-8")
                            (home / ".gemini").mkdir(parents=True, exist_ok=True)
                            (home / ".gemini" / "GEMINI.md").write_text("# User Global Gemini\n", encoding="utf-8")
                            (proj / "AGENTS.md").write_text("# User Project AGENTS\n", encoding="utf-8")
                            (proj / "CLAUDE.md").write_text("# User Project CLAUDE\n", encoding="utf-8")
                            (proj / "GEMINI.md").write_text("# User Project GEMINI\n", encoding="utf-8")
                            (proj / ".cursor" / "rules").mkdir(parents=True, exist_ok=True)
                            (proj / ".cursor" / "rules" / "team-style.mdc").write_text("---\ndescription: team\nalwaysApply: true\n---\n# Keep\n", encoding="utf-8")
                            (proj / ".agents" / "skills" / "my-proj-skill").mkdir(parents=True, exist_ok=True)
                            (proj / ".agents" / "skills" / "my-proj-skill" / "SKILL.md").write_text("# Keep\n", encoding="utf-8")

                            env = {"AGENT_OPS_OS_HOME": str(ao_home)}
                            for attempt in (1, 2):
                                p_in = run_py(
                                    SCRIPTS / "install_helper.py",
                                    "--action", "install",
                                    "--tool", tool,
                                    "--scope", scope,
                                    "--adapters-dir", str(compiled[lang]),
                                    "--repo-dir", str(ROOT),
                                    "--home-dir", str(home),
                                    "--project-dir", str(proj),
                                    env_extra=env,
                                )
                                self.assertEqual(p_in.returncode, 0, f"attempt={attempt}: {p_in.stderr}\n{p_in.stdout}")

                                p_ver = run_py(
                                    SCRIPTS / "verify_install.py",
                                    "--tool", tool,
                                    "--scope", scope,
                                    "--home-dir", str(home),
                                    "--project", str(proj),
                                    env_extra=env,
                                )
                                self.assertEqual(p_ver.returncode, 0, f"attempt={attempt}: {p_ver.stdout}\n{p_ver.stderr}")

                            p_un = run_py(
                                SCRIPTS / "install_helper.py",
                                "--action", "uninstall",
                                "--tool", tool,
                                "--scope", scope,
                                "--adapters-dir", str(compiled[lang]),
                                "--repo-dir", str(ROOT),
                                "--home-dir", str(home),
                                "--project-dir", str(proj),
                                env_extra=env,
                            )
                            self.assertEqual(p_un.returncode, 0, p_un.stderr)

                            # Every pre-existing user file must survive untouched without leftover markers.
                            self.assertIn("# User Global Claude", (home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"))
                            self.assertNotIn("agent-ops-os:start", (home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"))
                            self.assertTrue((home / ".claude" / "skills" / "my-custom-skill" / "SKILL.md").is_file())
                            self.assertIn("# User Global Codex", (home / ".codex" / "AGENTS.md").read_text(encoding="utf-8"))
                            self.assertNotIn("agent-ops-os:start", (home / ".codex" / "AGENTS.md").read_text(encoding="utf-8"))
                            self.assertIn("# User Global Gemini", (home / ".gemini" / "GEMINI.md").read_text(encoding="utf-8"))
                            self.assertNotIn("agent-ops-os:start", (home / ".gemini" / "GEMINI.md").read_text(encoding="utf-8"))
                            self.assertIn("# User Project AGENTS", (proj / "AGENTS.md").read_text(encoding="utf-8"))
                            self.assertNotIn("agent-ops-os:start", (proj / "AGENTS.md").read_text(encoding="utf-8"))
                            self.assertIn("# User Project CLAUDE", (proj / "CLAUDE.md").read_text(encoding="utf-8"))
                            self.assertNotIn("agent-ops-os:start", (proj / "CLAUDE.md").read_text(encoding="utf-8"))
                            self.assertIn("# User Project GEMINI", (proj / "GEMINI.md").read_text(encoding="utf-8"))
                            self.assertNotIn("agent-ops-os:start", (proj / "GEMINI.md").read_text(encoding="utf-8"))
                            self.assertTrue((proj / ".cursor" / "rules" / "team-style.mdc").is_file())
                            self.assertTrue((proj / ".agents" / "skills" / "my-proj-skill" / "SKILL.md").is_file())

    def test_verify_install_negative_checks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            adapters = base / "adapters"
            home = base / "home"
            proj = base / "proj"
            home.mkdir()
            proj.mkdir()
            build_adapters.build_all(adapters, lang="en", include_zh_plugin=True)
            env = {"AGENT_OPS_OS_HOME": str(home / ".agent-ops-os")}

            p_in = run_py(
                SCRIPTS / "install_helper.py",
                "--action", "install",
                "--tool", "all",
                "--scope", "project",
                "--adapters-dir", str(adapters),
                "--repo-dir", str(ROOT),
                "--home-dir", str(home),
                "--project-dir", str(proj),
                env_extra=env,
            )
            self.assertEqual(p_in.returncode, 0, p_in.stderr)
            self.assertEqual(verify_install.main(["--tool", "all", "--scope", "project", "--home-dir", str(home), "--project", str(proj)]), 0)

            # (a) Strip alwaysApply from Cursor core rule -> must fail
            core_mdc = proj / ".cursor" / "rules" / "agentops-00-core-os.mdc"
            orig_mdc = core_mdc.read_text(encoding="utf-8")
            core_mdc.write_text(orig_mdc.replace("alwaysApply: true\n", ""), encoding="utf-8")
            self.assertNotEqual(verify_install.main(["--tool", "cursor", "--scope", "project", "--home-dir", str(home), "--project", str(proj)]), 0)
            core_mdc.write_text(orig_mdc, encoding="utf-8")

            # (b) Inject broken relative link into project AGENTS.md -> must fail
            agents_md = proj / "AGENTS.md"
            orig_agents = agents_md.read_text(encoding="utf-8")
            agents_md.write_text(orig_agents.replace("<!-- agent-ops-os:end -->", "[broken](./does/not/exist.md)\n<!-- agent-ops-os:end -->"), encoding="utf-8")
            self.assertNotEqual(verify_install.main(["--tool", "codex", "--scope", "project", "--home-dir", str(home), "--project", str(proj)]), 0)

            # (c) Duplicate managed start marker -> must fail
            agents_md.write_text(orig_agents + "\n<!-- agent-ops-os:start -->\n", encoding="utf-8")
            self.assertNotEqual(verify_install.main(["--tool", "universal", "--scope", "project", "--home-dir", str(home), "--project", str(proj)]), 0)
            agents_md.write_text(orig_agents, encoding="utf-8")

            # Clean restore passes again
            self.assertEqual(verify_install.main(["--tool", "all", "--scope", "project", "--home-dir", str(home), "--project", str(proj)]), 0)

    def test_compiled_skill_link_labels_and_balanced_fences(self) -> None:
        for rel in ("core/en/modules/agentops-init.md", "core/zh/modules/agentops-init.md"):
            txt = (ROOT / rel).read_text(encoding="utf-8")
            self.assertEqual(txt.count("```") % 2, 0, f"Unbalanced code fence in {rel}")

        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            for lang in ("en", "zh"):
                ad = base / f"adapters-{lang}"
                build_adapters.build_all(ad, lang=lang, include_zh_plugin=(lang == "en"))
                for doc in (
                    ad / "codex" / "AGENTS.md",
                    ad / "gemini-cli" / "GEMINI.md",
                    ad / "claude-code" / "CLAUDE.md",
                ):
                    raw = doc.read_text(encoding="utf-8")
                    self.assertIn("[agentops-init](", raw, f"{lang}:{doc.name}")
                    self.assertIn("[agentops-bus](", raw, f"{lang}:{doc.name}")
                    self.assertIn("[role-mastery](", raw, f"{lang}:{doc.name}")
                    self.assertIn("[project-ops-playbook](", raw, f"{lang}:{doc.name}")
                    self.assertNotIn("[agentops-init.md]", raw, f"{lang}:{doc.name}")
                    self.assertNotIn("[agentops-bus.md]", raw, f"{lang}:{doc.name}")
                    self.assertNotIn("[role-mastery.md]", raw, f"{lang}:{doc.name}")
                    self.assertNotIn("[playbook/SKILL.md]", raw, f"{lang}:{doc.name}")


if __name__ == "__main__":
    unittest.main()
