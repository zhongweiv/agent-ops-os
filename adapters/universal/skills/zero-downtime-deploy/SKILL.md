---
name: zero-downtime-deploy
description: Apply whenever deploying, upgrading, restarting, swapping, or rolling back production services, containers, reverse proxies, static assets, or backup artifacts.
---

# Zero-Downtime Deploy & Single Latest-Good Backup

Never cause downtime or `502` bursts with in-place restarts. Keep strictly **current running release + 1 latest-good rollback backup** per service on each host.

## 1. Hard Red Lines
- Never run `docker compose up -d`, `docker restart`, `docker stop`, or `systemctl restart` in place on live traffic-serving nodes.
- Never bypass existing zero-downtime scripts, blue-green/bridge compose files, or LB drain mechanisms.
- Never swap traffic before additive static assets are synced; never delete old hashed assets before draining old connections.
- Never accumulate endless old image tags or run `docker image prune -a`.

## 2. Standard 6-Step Swap Sequence
1. **Stage rollback & copy static assets additively**: Save current config to a temp staging file (never overwrite the last-good backup); copy new hashed static assets without deleting old ones.
2. **Start standby replica & warm**: Boot the new image on a standby port/replica, wait for `/healthz` `200`, and warm key read caches.
3. **Validate & swap atomically**: Run config validation (e.g., `nginx -t`), reload/swap atomically, and drain old connections.
4. **Roll standby before primary**: Confirm standby steady health before rolling the primary node; abort and roll back on any failure.
5. **Rotate single backup & prune after steady health**: Only after assertions pass, atomically rotate the single last-good backup and prune older same-repo tags, stale backup files, temp `.tar` archives, and expired static orphans via strict allowlists.
6. **Stop and ask if no zero-downtime path exists**: Clearly state downtime risk and confirm before proceeding.

## 3. Rollback Protection
- Never overwrite or delete the existing last-good backup during a failed release or rollback.
- Persist the rollback image tag (e.g., `.last-good-release`) so re-runs do not accidentally prune it.
- Keep host aliases and repo-specific script paths in Layer D `AGENTS.md`.
