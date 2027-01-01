# AgentOps OS

**Run your AI coding chats like a disciplined engineering team.**

<p>
  <img src="https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/assets/brand-mark.svg" alt="GetAPI.PRO" width="18" height="18" align="absmiddle" />
  &nbsp;Open-sourced by <a href="https://getapi.pro" target="_blank" rel="noopener"><strong>GetAPI.PRO</strong></a> &mdash; unified AI model API gateway built with this operating system.
</p>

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
- Explore [Multi-Track & Ticket Bus](./guide/multi-track.md) and [Proactive Role Mastery & DAG](./guide/role-mastery.md).
- Read [CLI Reference](./reference/cli.md) for every command and flag.
- Switch language anytime: [简体中文文档](./zh/index.md).

---

## Built by GetAPI.PRO

<div class="ao-card">
  <strong><img src="https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/assets/brand-mark.svg" alt="GetAPI.PRO" width="16" height="16" align="absmiddle" /> &nbsp;<a href="https://getapi.pro" target="_blank" rel="noopener">GetAPI.PRO</a></strong>
  <span>Unified AI model API gateway with native protocol passthrough, single unified balance across text, image, video &amp; audio models, and zero data retention. &middot; <a href="https://getapi.pro/models" target="_blank" rel="noopener">Models</a> &middot; <a href="https://getapi.pro/docs" target="_blank" rel="noopener">API Docs</a> &middot; <a href="https://github.com/getapi-pro" target="_blank" rel="noopener">GitHub</a></span>
</div>
