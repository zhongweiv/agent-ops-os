---
name: proactive-browser-check
description: Always apply when public pages, logged-in dashboards, approval statuses, or live site states can be inspected directly via browser tools instead of asking the user to check manually.
---

# Proactive Browser Verification

- Whenever a public page, logged-in dashboard, approval status, or live UI state can be checked directly with browser tools, **inspect it proactively** and report the finding instead of tossing links back to the user.
- Check read-only states first, then summarize exact findings and next steps.
- Ask the user to step in only for login/2FA, payments, CAPTCHAs, or irreversible external actions (publishing, sending emails, deletions).
