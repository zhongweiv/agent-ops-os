# Daily Prompts & Field-Tested Habits

## Copy-Paste Prompts

| Situation | Prompt |
| --- | --- |
| Start a new repo | `Initialize this project with AgentOps OS: pin this chat as Coordinator, detect project type, and spawn Dev.` |
| Refactor a legacy repo | `Audit this legacy repo with agentops refactor and show me the dry-run table first. Do not overwrite AGENTS.md or delete any chat.` |
| Dispatch a risky change | `Send a plan-only ticket via agentops send to Dev for <goal>. Audit live code and callers before editing.` |
| Audit unclosed work | `Run agentops status --open-only and agentops doctor, then report anything open or conflicting.` |
| Replace dead legacy code | `This rewrite is approved: delete the dead legacy files (Git keeps history) and sweep every caller in one pass.` |
| Save a personal preference | `Record this habit in ~/.agent-ops-os/local-rules/personal-rules.md (or .agentops/rules/project-rules.md if team-wide) and run agentops doctor.` |

## 5 High-Leverage Habits

1. **Start with 2 chats, not 9.** Pin only `[Coordinator]` and `[Dev]`. Spawn `[Debug]`, `[Ops]`, `[SEO]`, or `[Feature-Short]` only when recurring noise or KPI ownership justifies a separate track.
2. **Match review weight to risk.** Clean low-risk tweaks go straight to `[Dev]` after auditing live code; billing, auth, DDL, and API contracts start in `plan-only` dual review; multi-day features use a `git worktree`.
3. **Keep `AGENTS.md` thin and route models wisely.** Keep domain details inside `.agentops/rules/` and on-demand skills so always-on context stays crisp (`< 12 KB`). Use `pro` for architecture, coding, and reviews, and `flash` for routine patrols.
4. **Verify beyond green builds.** Builds and HTTP `200` never prove UX or contract correctness. Require screenshots/device checks for UI and a 1:1 consumer fan-out list when shared backend APIs change.
5. **Keep weekly evolution tidy.** Test patterns with `agentops evolve --dry-run` before editing `profile.json`, and keep `--reuse-conversation` enabled so scheduled runs reuse one thread instead of cluttering your sidebar.
