---
name: dev-delivery-status-report
description: Always apply when finishing code edits, config changes, build fixes, or deployments to report exact verified Git commit, push, and live deployment status.
---

# Mandatory 3-State Delivery Status Report

After finishing any code edit, config change, build fix, or deployment, include a clear, command-verified 3-item status block (never omit or stay vague; explicitly state "Not committed / Not pushed / Not deployed" with reason if incomplete):

1. **Git commit status**: Committed or not; branch name, latest Commit SHA, and clean/dirty state (`git status --short`).
2. **Remote push status**: Pushed or not; ahead/behind alignment against tracking branch (e.g., `main` vs `origin/main` `0 / 0`).
3. **Deployment status**: Deployed or not; verified running image tag/ID (or version) on each target node, health state, retained rollback backup, and live public check results (including DDL / reverse-proxy reload status).

Skip this block for pure Q&A, read-only inspections, or plan-only discussions with zero changes.
