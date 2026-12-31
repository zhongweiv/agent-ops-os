# AgentOps OS

**Run your AI coding chats like a disciplined engineering team.**

AgentOps OS compiles one clean bilingual source (`< 12 KB` always-on core) into **9 AI coding tools**, enforces **sole write ownership and dual-review gates**, isolates **global, personal, team, and local rules into 4 zones**, ships a **zero-copy ticket bus (`agentops send`)**, and includes a **local-only self-evolution engine**.

<div class="ao-hero-grid" markdown>

<a class="ao-card" href="guide/quickstart/">
  <strong>Quickstart (30s)</strong>
  <span>Install once, get the unified <code>agentops</code> CLI, and initialize or refactor any repo.</span>
</a>

<a class="ao-card" href="guide/multi-track/">
  <strong>Multi-Track &amp; Ticket Bus</strong>
  <span>Coordinator creates tracks. Tickets persist locally and wake Antigravity chats directly.</span>
</a>

<a class="ao-card" href="guide/rule-zones/">
  <strong>4-Zone Rule Isolation</strong>
  <span>Upstream OS, personal habits, team rules, and local runtime state never overwrite each other.</span>
</a>

<a class="ao-card" href="guide/self-evolution/">
  <strong>Self-Evolution Engine</strong>
  <span>Stream local logs offline, redact sensitive values, and draft weekly personal habits.</span>
</a>

</div>

## Architecture at a Glance

![AgentOps OS architecture overview](https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/assets/architecture-overview.png)

## Why Teams Adopt AgentOps OS

| Common failure mode | AgentOps OS invariant |
| --- | --- |
| Always-on rules silently bloat past IDE budgets | Compiled single-source core stays strictly under `12,000 B` across every client |
| Two chats edit the same repo or miss shipped fixes | Only `[Dev]` writes main; every task audits live `git`, source, and dashboards first |
| Copy-pasting long handover prompts drops context | `agentops send` writes `.local/bus/REQ-XX.json` and auto-pushes via `agentapi` |
| Global updates wipe project or personal habits | 4-zone physical separation plus lossless managed-block install and uninstall |

## Next Steps

- Start with [Quickstart](./guide/quickstart.md) to install the unified `agentops` command.
- Explore [Multi-Track & Ticket Bus](./guide/multi-track.md) to stop copy-pasting long prompts.
- Read [CLI Reference](./reference/cli.md) for every command and flag.
- Switch language anytime: [简体中文文档](./zh/index.md).
