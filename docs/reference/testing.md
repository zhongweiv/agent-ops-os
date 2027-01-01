# Testing & Verification Matrix

We distinguish clearly between **live runtime execution**, **automated 3-OS installer and contract CI**, and **manual live-client smoke checks**. We never claim a client runtime is live-tested unless it actually ran inside that client.

## Verification Tiers

| Tier | What It Proves | Coverage |
| --- | --- | --- |
| **Tier 1: Live Runtime Verified** | Real IDE/CLI session ingests global rules, discovers skills, executes `init`/`doctor` and cross-session ticket round-trips on blank repos, and uninstalls losslessly (Antigravity additionally runs `ConversationService` + native `agentapi` push wake-up) | **Antigravity** (live production multi-track workflows), **OpenAI Codex CLI (`0.180.0`)** (Windows `--scope global` blank-repo E2E: auto-loaded `~/.codex/AGENTS.md` + `~/.codex/skills/`, offline `init` + `doctor`, 3-session 1-line relay `OPEN -> DONE -> CLOSED` with `0 open` verified on disk, lossless global uninstall preserving pre-existing rule & custom skill), **Gemini CLI (`0.74.1`)** (Windows `--scope global` blank-repo E2E: `17/17` skills discovered via `GEMINI_CLI_HOME`, offline `init` + `doctor` with zero `.md` suffix echoes, `send` `OPEN` with `from_conv_id=""` proving temp-dir guard blocked inherited parent env, ad-hoc `reply` `DONE`, `close` `CLOSED` with `0 open`, lossless global uninstall preserving pre-existing rule & custom skill) |
| **Tier 2: 3-OS CI Real-Installer & Contract Verified** | Real `sh install.sh` (Ubuntu, macOS) and `pwsh ./install.ps1` (Windows) clone, install, run generated `agentops` / `agentops.cmd` (`verify`, `init`, `send`, `reply`, `close`, `status`, `doctor`, `evolve --dry-run`), `update` idempotently, and `uninstall` losslessly (`--purge` verified). Plus `tests/test_client_contracts.py` checks all 9 clients across both `global` and `project` scopes in `en` and `zh` for exact paths, YAML frontmatter, single managed marker blocks, `< 12 KB` budgets, working relative links, and `py_compile` on bundled scripts | **All 9 clients** on `ubuntu-latest`, `macos-latest`, and `windows-latest` |
| **Tier 3: Live Client Smoke Protocol (User-Side)** | Confirms proprietary logged-in IDE/CLI runtimes actually ingest the installed rules and trigger on-demand skills in real conversations | **Claude Code**, **Cursor**, **Windsurf**, **GitHub Copilot**, **Cline**, **OpenCode** |

> Notes on live CLI auth & coverage:
> - GitHub Actions runners do not host proprietary logged-in desktop IDEs or billed CLI sessions for all 9 tools. Tier 2 verifies the exact official file contracts, real OS installers, and zero broken links on every push; Tier 3 gives you a 2-minute check inside the specific client you use.
> - **Codex CLI (`0.180.0`, Windows headless)**: Close stdin (`$null | codex exec ...`) so it does not hang waiting for stdin EOF, and pass `--approve-for-me` for workspace-write shell execution (under `--ignore-user-config`, `--sandbox workspace-write -c 'approval_policy="never"'` hit `rejected: blocked by policy`).
> - **Gemini CLI (`0.74.1`, Windows headless)**: Google retired individual browser OAuth (`Gemini Code Assist for individuals`); Tier 1 ran via `GEMINI_API_KEY` (enterprise `GOOGLE_CLOUD_PROJECT` also works). Close stdin (`$null | gemini ...`), set `GEMINI_CLI_HOME` for isolated global testing, pass `-m gemini-3.5-flash-lite` on Free Tier if `auto`/`gemini-3.1-pro` hits `429 (limit: 0)` (Free Tier enforces `250k TPM` / `15 RPM`; `agentops show --id REQ-XX` itself is covered by automated unit tests and CLI `--help`), and prefer `agentops show --id REQ-XX` whenever `.gitignore`-aware `read_file` skips `.local/`.
> - **Skill link labels & temp-dir isolation (`v1.3.7`)**: Compiled link labels now render as `[agentops-init]` / `[agentops-bus]` / `[project-ops-playbook]` (zero `.md` suffix echoes), and `ticket_bus.py` blocks inheriting `ANTIGRAVITY_CONVERSATION_ID` or calling live native push from system temp directories.

## Run Automated Verification Locally

```sh
# 10 repository validation gates + full unit and 9-client contract test suite
python scripts/validate.py --check-adapters --run-tests

# Verify your actual installed client files, links, frontmatter, and budgets
agentops verify --tool all --scope global --project .
agentops verify --tool antigravity --scope project --project .
```

Pass `--json` to `agentops verify` for machine-readable output in CI scripts.

## 2-Minute Live Client Smoke Protocol (Tier 3)

After installing into any client (`claude`, `cursor`, or `universal`), run these three checks in a scratch repo:

1. **Always-on core loaded**: Ask `"Without editing files, list the AgentOps OS core safety rules and 4-zone precedence currently in your instructions."` Pass if the model cites the 4 zones and safety floors accurately.
2. **Skill / module discovery**: Ask `"Which AgentOps OS skill handles initializing or refactoring a project, and which handles cross-track tickets?"` Pass if it identifies `agentops-init` and `agentops-bus` (or the matching `.cursor/rules/agentops-*.mdc` rules in Cursor).
3. **CLI round-trip & clean uninstall**: Run `agentops init --project . --offline --apply`, `agentops doctor --project . --offline`, and `agentops verify --tool <client> --scope <scope> --project .`. Then run `agentops uninstall --tool <client> --scope <scope> --project .` and confirm your pre-existing rules and custom skills remain intact.

## Per-Client Official Contract Checklist

| Client | Required Files (Global / Project) | Key Automated Checks (`verify_install.py`) |
| --- | --- | --- |
| **Antigravity** | `~/.gemini/config/plugins/agent-ops-os/` or `.agents/plugins/agent-ops-os/` | `plugin.json` allowlist & logo, `rules/AGENTS.md` `< 12 KB` without frontmatter, skills frontmatter, links, scripts |
| **Claude Code** | `~/.claude/CLAUDE.md` (`@` import) + `CLAUDE.agent-ops-os.md`, or `CLAUDE.md` + `.claude/skills/` | Single managed block pair, `@~/.claude/CLAUDE.agent-ops-os.md` target present, `< 12 KB`, links, skills |
| **OpenAI Codex CLI** | `~/.codex/AGENTS.md` + `skills/`, or `AGENTS.md` + `.agents/skills/` | Single managed block pair, `< 12 KB`, links, skills |
| **Gemini CLI** | `~/.gemini/GEMINI.md` + `skills/`, or `GEMINI.md` + `.agents/skills/` | Single managed block pair, `< 12 KB`, links, skills |
| **Cursor** | `.cursor/rules/agentops-*.mdc` + `.agents/skills/` | `agentops-00-core-os.mdc` has `alwaysApply: true` + `description`; module `.mdc` files have `alwaysApply: false` + `description`; links |
| **Windsurf / Copilot / Cline / OpenCode** | `.windsurfrules`, `.github/copilot-instructions.md`, `.clinerules/agent-ops-os.md`, `AGENTS.md` + `.agents/skills/` | Single managed block pairs, `< 12 KB`, links, skills |

## CI Workflow Coverage (`.github/workflows/ci.yml`)

Every push and pull request runs across **Ubuntu (`ubuntu-latest`)**, **macOS (`macos-latest`)**, and **Windows (`windows-latest`)**:

- `python scripts/validate.py --check-adapters --skip-git-author` (10 gates)
- `python -m unittest discover -s tests -v` (`test_agent_ops_os.py` + `test_client_contracts.py`, including negative mutation tests)
- Real `install.sh` (Ubuntu & macOS) and `install.ps1` (Windows) E2E lifecycle using a local Git mirror for `git clone --depth 1`, global + project installs, generated `agentops` / `agentops.cmd` execution, `update`, lossless `uninstall`, and `--purge`.
