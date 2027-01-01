# CLI Reference (`agentops`)

`agentops` is a single zero-dependency Python 3 entry point installed to `~/.agent-ops-os/bin/agentops` (macOS/Linux) and `%USERPROFILE%\.agent-ops-os\bin\agentops.cmd` (Windows).

## Project Lifecycle

| Command | Description | Key Flags |
| --- | --- | --- |
| `agentops init` | Initialize a new project (`Coordinator` first, `Dev` second) | `--project .`, `--lang en\|zh`, `--preset auto\|minimal\|engineering\|full-ops`, `--with-design`, `--offline`, `--force-live`, `--apply` |
| `agentops refactor` | Audit legacy repos & chats safely (preview by default, zero deletes) | `--project .`, `--lang en\|zh`, `--archive-unmatched`, `--plan-json <file>`, `--offline`, `--force-live`, `--apply` |
| `agentops spawn` | Coordinator-only: deduplicate and add one track | `--role <role>`, `--feature-name <slug>`, `--model pro\|flash`, `--offline`, `--force-live`, `--apply` |
| `agentops doctor` | 1-second health, budget, conflict, cockpit (`<=15 KB`), MECE, DAG & ticket audit | `--project .`, `--type auto\|web\|mobile\|desktop\|game\|backend\|cli`, `--offline`, `--force-live` |
| `agentops audit-track` | Coordinator 6-dimension single-track audit & drift circuit-breaker | `--project .`, `--role <role\|all>`, `--stale-days 14`, `--emit-ticket` |

## Zero-Copy Ticket Bus

| Command | Description | Key Flags |
| --- | --- | --- |
| `agentops send` | Create ticket JSON, sync control tower, auto-push via `agentapi` | `--id REQ-A31\|slug` (optional), `--from`, `--to`, `--title`, `--mode plan-only\|commit-push\|deploy\|read-only`, `--body` / `--body-file`, `--no-push` |
| `agentops transition` | Advance state (`AUDITED` / `APPROVED` / `VERIFIED` / `BLOCKED`) | `--id`, `--state`, `--actor`, `--note`, `--no-push` |
| `agentops reply` | Emit `DONE` or `BLOCKED` return receipt to sender (supports ad-hoc receipts) | `--id`, `--from`, `--to` (for ad-hoc), `--status DONE\|BLOCKED`, `--sha`, `--tests`, `--summary` / `--summary-file`, `--no-push` |
| `agentops show` | Print ticket details (works even when IDE `read_file` ignores `.local/`) | `--id`, `--json` |
| `agentops close` | Close ticket after independent verification | `--id`, `--note` |
| `agentops relay` | Re-push `pending_relay` tickets from a main-workspace track (refreshes roster IDs) | `--id` (optional), `--dry-run`, `--no-refresh-ids` |
| `agentops status` | Deterministic open/stale ticket listing (all `*.json`) | `--open-only`, `--stale-hours 24` |

## Self-Evolution & Maintenance

| Command | Description | Key Flags |
| --- | --- | --- |
| `agentops evolve` | Stream local logs and emit redacted weekly candidates | `--init-profile`, `--profile <path>`, `--dry-run`, `--only-extra`, `--since-days 7`, `--max-mb-per-file 32` |
| `agentops schedule` | Generate local-only evolution schedule or 4-wave project DAG cadence | `--mode evolution\|project-waves`, `--project .`, `--preset auto\|minimal\|engineering\|full-ops`, `--cadence balanced\|daily`, `--client antigravity\|windows-task\|macos-launchd\|linux-cron`, `--lang en\|zh`, `--tz UTC`, `--day sun\|daily`, `--hour 22`, `--apply`, `--fresh-conversation` |
| `agentops verify` | Verify installed client layouts, links, frontmatter, and budgets | `--tool <client\|all>`, `--scope global\|project`, `--home-dir <dir>`, `--project .`, `--json` |
| `agentops update` | Pull upstream OS and refresh client adapters losslessly | `--tool <client\|all>`, `--lang en\|zh`, `--scope global\|project`, `--skip-pull` |
| `agentops uninstall` | Strip only managed blocks and allowlisted skills | `--tool <client\|all>`, `--scope global\|project`, `--purge` |
| `agentops --version` | Print installed CLI version | - |
