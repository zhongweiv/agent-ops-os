# Project AGENTS.md (Layer D Starter Template)

Copy this file to `<your-repo>/AGENTS.md` and replace placeholders. Never commit secrets, personal emails, or internal credentials here.

## 1. Project Identity & Stack
- Project name: `<Project Name>`
- Repository: `<repo-url>`
- Production URLs: `<https://example.com>`
- Primary tech stack: `<backend / frontend / database / cache / CDN>`

## 2. 4-Zone Rule Isolation & Single Write Owner
- Precedence: **`Zone 4 (.local/) > Zone 3 (.agentops/rules/ & AGENTS.md) > Zone 2 (~/.agent-ops-os/local-rules/) > Zone 1 (Global AgentOps OS)`** (safety floors cannot be weakened).
- Put team-shared custom rules inside `.agentops/rules/project-rules.md` (committed); keep this file as a thin index — never paste full global OS rules here.
- Only **`[Coordinator]`** creates/registers tracks; only **`[Dev]`** edits the main repo and deploys. Use `.local/control-tower.md` and `.local/bus/REQ-XX.json` (gitignored) for zero-copy tickets and receipts.
- Delete dead code cleanly after approved rewrites (Git keeps history); archive chats and back up data reversibly.

## 3. Architecture & Domain Invariants
- Single source of truth for pricing / quotas / auth / feature flags: `<path>`
- Prohibited hardcoding or field overloading: `<rules>`
- Schema migration policy: `<additive expand-first DDL before swap>`

## 4. Release & Verification Commands
- Unit / race / static tests: `<commands>`
- Frontend typecheck / build / E2E: `<commands>`
- Zero-downtime deploy command: `<script path>`
- Single rollback backup policy: `<current + 1 latest good release>`

## 5. Content, Compliance & Privacy Red Lines
- Banned wording / formatting constraints: `<list>`
- External posting & paid testing require explicit owner approval.
