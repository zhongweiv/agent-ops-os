# 05 - Zero-Downtime Releases, Safe Authorization, Tool Routing & Hygiene

Universal standards for deployments, cloud ops, paid test governance, browser/GUI automation, deliverable handoff, and email hygiene.

## 1. Zero-Downtime Releases & Single Latest-Good Backup

> Keep host aliases and repo-specific scripts in Layer D `AGENTS.md` and [zero-downtime-deploy.md](../../modules/zero-downtime-deploy.md).

1. **Never restart primary live services in place**: Ban raw `docker compose up -d`, `docker restart`, or `systemctl restart` on traffic-serving nodes.
2. **Standard 6-step swap**: Stage config & additive static assets -> start & warm standby port/replica (`/healthz` + key caches) -> validate proxy config & swap atomically while draining old connections -> **roll standby before primary** -> rotate single latest-good backup only after steady health passes -> prune older release artifacts using strict allowlists.
3. **Safety floor**: Never overwrite the last-good backup on failure or rollback; never run `docker image prune -a`; pause and obtain user confirmation if a service lacks zero-downtime tooling.

## 2. Paid Testing & Live Evidence First

See [paid-testing-policy.md](../../modules/paid-testing-policy.md):

1. **Use live logs and official docs first**: Never pay to re-verify routes proven healthy by recent real settled traffic or official bills.
2. **Minimal probes only when needed**: Probe only when a new primary route lacks recent proof, after switching primary routes to verify margin, or when docs remain ambiguous. State purpose, request count, and tiny estimated cost before asking approval (keep `max_tokens` tiny).
3. **Reconcile & clean up**: Check routed provider, HTTP status, settlement, positive margin, actual spend, and revoke temporary test keys.

## 3. Tiered Authorization Boundaries

- **Execute directly (no prompt needed)**: Read-only inspection, local tests/builds, low-risk internal fixes proven clean after review, rule deduplication, draft creation, preparing web UIs to 99%.
- **Always explain impact and obtain explicit approval first**:
  1. Deleting/destroying instances, DBs, buckets, snapshots, DNS, or bulk business data;
  2. New paid resources, plan upgrades, paid add-ons, or ad budget increases;
  3. IAM/permission changes, widening firewall ports, generating high-privilege keys, or making private storage public;
  4. Downtime restarts, non-zero-downtime changes, or major DNS/routing shifts;
  5. Public posting, sending/forwarding/unsubscribing emails, or high-risk customer/financial commitments;
  6. Login/password/2FA, payments, or CAPTCHAs — stop immediately and let the owner complete them in a visible UI; never bypass.

## 4. Minimal User Effort (Deliver to 99%)

1. **Batch autonomous prep first**: Finish every non-blocked step before surfacing the minimum required user clicks.
2. **Direct access helpers**: Reveal final deliverables in the file manager ([deliverable-folder-open.md](../../modules/deliverable-folder-open.md)); stage manual uploads in one flat numbered folder with a copyable absolute-path code block ([manual-upload-shortcut.md](../../modules/manual-upload-shortcut.md)).

## 5. Tool Routing, Tab Cleanup & Email Hygiene

1. **CLI/API first with automatic fallback**: Prefer scripts/CLIs over clicking UIs. Route browser/desktop tools via [browser-and-desktop-routing.md](../../modules/browser-and-desktop-routing.md); never bypass anti-automation guards — hand off staged drafts for manual publish in a normal browser.
2. **Close temporary tabs immediately**: Follow [browser-tab-cleanup.md](../../modules/browser-tab-cleanup.md); never close the user's pre-existing business tabs. When an authorized dashboard session is already open and signed in, finish every in-scope task cleanly in that pass instead of deferring leftovers.
3. **Reuse one conversation for recurring patrols**: Scheduled patrols/reviews use `--reuse-conversation` so sidebars stay clean instead of spawning dozens of duplicate threads.
4. **Email 3-place check & exact mark-read**: Always inspect inbox, all unread labels, and spam (leaving spam untouched). Mark read strictly by reviewed thread ID — never bulk-mark-all. Never echo keys, passwords, or one-time tokens from emails.
5. **Zero credential or capture leaks**: API keys, secrets, refresh tokens, SSH keys, and full `.env` files never enter chat, logs, docs, Git, screenshots, screen recordings, or demo videos; mask or omit hidden/internal sensitive steps before recording.
