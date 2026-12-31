# Architecture, 10 CI Gates & Cross-Platform Tests

AgentOps OS compiles one bilingual source tree (`core/en/` and `core/zh/`) into 9 client targets with strict automated privacy, budget, link, and behavior guarantees.

## Source-to-Adapter Compilation

- `core/en/` and `core/zh/`: 1:1 mirrored `core-os.md`, 7-chapter `playbook/` + `evolution-log.md` (`EVO-001` - `EVO-034`), and 15 single-topic `modules/`.
- `scripts/build_adapters.py`: rewrites relative links per target layout, bundles `bootstrap_project.py` and `ticket_bus.py` inside `skills/*/scripts/`, and enforces `< 12,000 B` on every compiled always-on core file.
- `scripts/agentops.py`: unified CLI installed into `~/.agent-ops-os/bin/` by `scripts/install_helper.py`.

## 10 Automated Validation Gates (`scripts/validate.py --check-adapters`)

1. **Privacy & Zero-Leak**: blocks private tokens, unexpected emails, real home paths, secrets, and literal public IPs (public origin attribution allowlisted strictly on README/CHANGELOG).
2. **Relative Links & Images**: verifies every relative Markdown link and HTML `<img>` src exists on disk; forbids hardcoded `file:///` URLs.
3. **Bilingual Parity**: enforces exact 1:1 file parity between `core/en/` and `core/zh/`.
4. **Context Budgets**: compiled always-on core files must remain strictly `< 12,000 B` without YAML frontmatter where disallowed.
5. **Plugin Schema**: validates Antigravity `plugin.json` top-level allowlist, logos, and prompt caps.
6. **Symbol Hygiene**: forbids Unicode arrow glyphs and banned region-centric terms.
7. **Git Author Safety**: verifies local commits use a clean GitHub noreply identity.
8. **Assets & Docs Pair**: checks `1280x640` `hero-banner.png`, `architecture-overview.png`, and paired bilingual docs.
9. **Scripts & Conflicts**: runs `py_compile` across repo and bundled scripts and catches duplicate module names.
10. **Adapter Drift**: recompiles adapters in a temp directory and asserts byte-for-byte parity with `adapters/`.

## Dual-OS Behavior Test Suite (`tests/test_agent_ops_os.py`)

CI runs on both `ubuntu-latest` and `windows-latest`, verifying:

- Unified `agentops` CLI version and help routing.
- Project type detection across all 6 project types plus monorepo nested Git workspaces.
- Real in-process HTTP `ConversationService` stub for `init`, `refactor`, and `spawn` (asserting zero `DeleteConversation` calls).
- `doctor` detection of tracked `.local/`, bloated `AGENTS.md`, branch/deploy conflicts, safety-floor overrides, and open tickets.
- `ticket_bus.py` state transitions, UTF-8 native executable push, custom `REQ-A31` IDs, and semantic 5-column control-tower sync.
- Multi-client install, idempotent update, lossless uninstall, `--purge`, and isolated `agentops(.cmd)` launcher execution.
- Streaming evolution miner across Antigravity, Codex, and Claude Code schemas, noise filtering, and custom redactions.
- 4-platform scheduler generation defaulting to `--reuse-conversation`.
