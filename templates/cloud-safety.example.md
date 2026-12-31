# Local-Only Cloud / SSH / Account Safety Template

> Keep your real cloud account IDs, SSH aliases, mailboxes, and billing guardrails **outside public repositories** (e.g., inside your personal `~/.gemini/config/rules/` or private team vault).

- Account / Region scope: `<account-alias>` / `<primary-region>`
- Read-only allowed by default: `list`, `describe`, `get`, `status`, read-only logs
- Always confirm before:
  - Deleting instances, databases, buckets, snapshots, DNS records, or backups
  - Creating paid resources, raising quotas/budgets, or upgrading tiers
  - Widening IAM policies, security groups, firewall rules, or public bucket access
  - Restarting live production services without zero-downtime swaps
- Never echo secrets, private keys, tokens, or full `.env` files in chat or logs.
