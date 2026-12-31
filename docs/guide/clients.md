# 9-Client Compatibility, Scope & Lossless Uninstall

One bilingual source compiles into native plugins, skills, and managed marker blocks (`<!-- agent-ops-os:start --> ... <!-- agent-ops-os:end -->`) so your existing rules are never overwritten.

## Client Matrix

| Client | Wiring Method | Bundled Standalone Scripts |
| --- | --- | --- |
| **Antigravity** | Native plugin (`adapters/antigravity/`, `adapters/antigravity-zh/`) | Yes |
| **Claude Code** | `skills/` + `CLAUDE.agent-ops-os.md` + managed `@` import in `CLAUDE.md` | Yes |
| **OpenAI Codex CLI** | `skills/` + managed core block in `AGENTS.md` | Yes |
| **Cursor** | Prefixed `.cursor/rules/agentops-*.mdc` + `.agents/skills/` | Yes |
| **Gemini CLI** | `skills/` + managed core block in `GEMINI.md` | Yes |
| **Windsurf** | Managed block in `.windsurfrules` + `.agents/skills/` | Yes |
| **GitHub Copilot** | Managed block in `.github/copilot-instructions.md` | Yes |
| **Cline** | Dedicated `.clinerules/agent-ops-os.md` | Yes |
| **OpenCode** | Managed block in `AGENTS.md` + `.agents/skills/` | Yes |

## Default Scope & Switching Off

- **Global by default?** Yes when installed with `--scope global`.
- **Single-project trial**: pass `--scope project` to install only inside one repository's `.agents/`, `.claude/`, or `.cursor/` folders.
- **Temporarily disable (Antigravity)**: toggle `AgentOps OS` off live under Customizations / Plugins (`customization://agent-ops-os`).

## Update & Lossless Uninstall

```sh
# Pull upstream and refresh managed blocks without touching your own rules
agentops update --tool antigravity --lang en

# Remove only AgentOps OS managed blocks, allowlisted skills, and agentops-*.mdc
agentops uninstall --tool all

# Full purge (also removes ~/.agent-ops-os/local-rules, profile.json, reports, and launcher bin)
agentops uninstall --tool all --purge
```

On uninstall, your own rules in `CLAUDE.md` / `AGENTS.md` / `GEMINI.md`, custom skills, and non-`agentops-` Cursor `.mdc` files are kept 100% intact.
