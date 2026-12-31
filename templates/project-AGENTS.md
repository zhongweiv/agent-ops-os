# Project AGENTS.md (Layer D Starter Template)

Copy this file to `<your-repo>/AGENTS.md` and replace placeholders. Never commit secrets, personal emails, or internal credentials here.

## 1. Project Identity & Stack
- Project name: `<Project Name>`
- Repository: `<repo-url>`
- Production URLs: `<https://example.com>`
- Primary tech stack: `<backend / frontend / database / cache / CDN>`

## 2. Single Write Owner & Track Roster
Only **`[Dev]`** edits the main repo and deploys production.
- `[Coordinator]` - Scheduling, final approvals, control tower
- `[Dev]` - Code, tests, zero-downtime releases
- Add extra specialist tracks only when needed (see AgentOps OS playbook `01`).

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
