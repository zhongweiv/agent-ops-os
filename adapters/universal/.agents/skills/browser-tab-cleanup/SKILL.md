---
name: browser-tab-cleanup
description: Always apply when opening browser tabs for inspection, verification, publishing, or directory work; close completed temporary tabs without closing pre-existing user tabs.
---

# Universal Browser Tab Cleanup Rule

- **Snapshot first, close when done**: For every browser task (inspections, dev QA, dashboards, repo setup, publishing, submissions, or smoke checks), list pre-existing tabs before acting and **immediately close every tab opened or finished by this task** once done.
- **Never close user business tabs**: Leave all pre-existing user tabs untouched.
- **Single exception**: Keep at most the **1** tab where the user must take over next (review & click Publish, login, 2FA, CAPTCHA, proxy switch, or payment).
