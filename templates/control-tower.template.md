# Control Tower (`.local/control-tower.md` Starter Template)

> Store strictly inside `.local/` (gitignored). Never commit private IDs, margins, or internal logs.

## 1. Track Roster
| Role Name | Direct Link | Scope & Red Lines |
| --- | --- | --- |
| `[Coordinator]` | `[Open](conversation://<id>)` | Scheduling, approvals, independent review; no app edits |
| `[Dev]` | `[Open](conversation://<id>)` | Only track allowed to write main repo and deploy |

## 2. Live Production Baseline
- Latest pushed commit: `<sha>` (`main === origin/main`)
- Running version / nodes: `<node-1 / node-2>`
- Rollback backup: `<previous-good-tag>`
- Key runtime flags: `<flags>`

## 3. Shared Red Lines
- `<pricing / margin / naming / compliance rules>`

## 4. Track Progress Blocks (Each Track Edits Only Its Own Block)
### `[Coordinator]`
- `<latest status>`

### `[Dev]`
- `<latest status>`

## 5. Cross-Track Request Table
| ID | Requester | Summary & Acceptance Criteria | Files | Status |
| --- | --- | --- | --- | --- |
| `REQ-01` | `[Coordinator]` | `<example request>` | `<paths>` | `pending` |
