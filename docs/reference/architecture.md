# Architecture, 10 CI Gates & Cross-Platform Tests

AgentOps OS compiles one bilingual source tree (`core/en/` and `core/zh/`) into 9 client targets with strict automated privacy, budget, link, and behavior guarantees.

## Source-to-Adapter Compilation

- `core/en/` and `core/zh/`: 1:1 mirrored `core-os.md`, 7-chapter `playbook/` + `evolution-log.md` (`EVO-001` - `EVO-039`), and 15 single-topic `modules/`.
- `scripts/build_adapters.py`: rewrites relative links per target layout (including `.agents/skills/` for Cursor and Universal), bundles `bootstrap_project.py` and `ticket_bus.py` inside `skills/*/scripts/`, and enforces `< 12,000 B` on every compiled always-on core file.
- `scripts/agentops.py`: unified CLI installed into `~/.agent-ops-os/bin/` by `scripts/install_helper.py` (with `verify` routed to `scripts/verify_install.py`).

## 10 Automated Validation Gates (`scripts/validate.py --check-adapters --run-tests`)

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

## 3-OS Behavior, Contract & Real-Installer Test Suite

CI runs on `ubuntu-latest`, `macos-latest`, and `windows-latest`:

- `tests/test_agent_ops_os.py`: CLI routing (`--version`, `verify`), 6 project types + monorepo nested Git detection, HTTP `ConversationService` stub (zero `DeleteConversation`), `doctor` conflict detection, `ticket_bus.py` state machine + UTF-8 native push + 5-column ledger sync, 9-client install/uninstall/`--purge`, streaming evolution miner, and 4-platform scheduler generation (weekly default + optional `--day daily`).
- `tests/test_client_contracts.py`: verifies all 9 clients across `global` and `project` scopes in both `en` and `zh`, idempotent reinstall, negative checks (`verify_install.py` catching missing `alwaysApply`, broken links, duplicate markers), and lossless uninstall preserving custom user rules, skills, and Cursor `.mdc` files.
- **Real shell / PowerShell installer E2E**: runs `sh install.sh` (Ubuntu & macOS) and `pwsh ./install.ps1` (Windows) against isolated temp directories with a local Git mirror, executes generated `agentops` / `agentops.cmd` (`verify`, `init`, `send`, `reply`, `close`, `status`, `doctor`, `evolve --dry-run`), runs `update`, and verifies lossless `uninstall` and `--purge`.

See [Testing & Verification Matrix](./testing.md) for the honest 3-tier breakdown across Antigravity and the other 8 clients.
