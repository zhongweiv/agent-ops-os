# Project Custom Rules (`.agentops/rules/project-rules.md`)

> **Zone 3 (Team-Shared Project Rules)** - committed to Git so everyone on this repo shares one source of truth.
> Precedence: **`Zone 4 (.local/) > Zone 3 (.agentops/rules/ & AGENTS.md) > Zone 2 (~/.agent-ops-os/local-rules/) > Zone 1 (Global AgentOps OS)`**.
> Safety floor (no secret leaks, confirm destructive/paid/external actions, reversible chat archiving) **cannot be disabled** here.
> **Do not** copy-paste the global AgentOps OS core rules into this file - keep only rules unique to this project.

## 1. Tech Stack & Runtime Conventions

- Primary stack: `<stack>`
- Package manager & test command order: `<e.g., unit -> typecheck -> build>`
- Branch strategy: `<e.g., main-only with 3-way alignment, OR PR-only to main>`

## 2. Architecture & Naming Invariants

- Key boundaries / single source of truth modules: `<paths>`
- Domain-specific naming, API, or schema rules: `<rules>`

## 3. Release & Verification Bar

- Release path / zero-downtime script: `<path or command>`
- Acceptance checklist unique to this app type: `<web / mobile / desktop / game / backend / cli>`

## 4. Off-Limits / Project Red Lines

- Files, tables, or external services that must never be touched without approval: `<list>`
