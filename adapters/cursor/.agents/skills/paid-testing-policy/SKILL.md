---
name: paid-testing-policy
description: Apply before running any paid model inference, image/video/audio API generation test, or billable verification call; prioritizes existing live logs and requires approval for minimal probes.
---

# Paid Testing & Live-Evidence-First Policy

## 1. Reliability First, Minimal Cost, Explicit Approval
- Before triggering any billable verification call, state the purpose, target model/route, request count, and tiny estimated cost, and obtain owner approval (use minimal `max_tokens` and short prompts for text probes).
- Never trigger paid model calls, media generation, or real monetary actions without authorization.

## 2. Reuse Live Evidence & Official Docs First
- Check the last 7 days of real settled request logs and upstream official billing statements first.
- Never pay to duplicate checks on routes already proven healthy by recent real settled traffic.
- Run minimal live probes only when:
  1. A primary route lacks recent settled success evidence;
  2. A primary route just switched and margin/routing must be confirmed;
  3. Protocol parameters or vendor docs are ambiguous and cannot be proven statically.

## 3. Test Account & Audit Trail
- Run approved probes with the designated test account (`<dedicated-test-account>`).
- Record actual routed channel, HTTP status, settlement state, positive margin, exact spend, and remaining balance in the delivery report.
