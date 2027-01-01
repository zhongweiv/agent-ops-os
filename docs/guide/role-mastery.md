# Proactive Role Mastery, MECE Ownership & 4-Wave DAG

Starting in **v2.0.0**, AgentOps OS shifts every specialist track from a passive ticket executor into a **proactive, outcome-owned Tier-1 operator** — without hardcoding any single project's tactics.

## 1. Two-Layer Anti-Copy-Paste Architecture

| Layer | Where It Lives | What It Holds |
| --- | --- | --- |
| **Layer 1: Universal Expert Brain** | `core/{en,zh}/modules/role-mastery.md` + `08-role-mastery-and-growth-flywheel.md` | The portable 7-stage cognitive loop, evidence-first gate, 6-dimension failure autopsy, and domain mastery rubrics across all 9 roles |
| **Layer 2: Project Operating Card** | `.local/roles/<role>-os.md` (gitignored, regenerated per project) | Project genetics, explicit **"Does NOT Apply Here" Kill-List**, MECE owned domains/assets, North Star metric, 14-day 60/20/20 rolling plan, and ICE expansion backlog |

Move the same specialist from a developer API gateway to a mobile app or an indie game: the **thinking engine transfers 100%**, while the **tactics adapt 100%**.

## 2. MECE Single-Owner Law (Zero Co-Management)

- Every domain, external account, repository, channel, and North Star metric has **strictly 1 canonical owner track** declared in `.local/roles/<role>-os.md` (`owned_domains`, `owned_assets`).
- If a track receives an out-of-scope task (or an accidental duplicate chat is opened), it hands the context immediately to the canonical owner via `agentops send` and marks duplicates for reversible archiving.
- `agentops doctor` automatically flags any domain or asset claimed by `>= 2` roles.

## 3. 4-Wave DAG Operating Cadence (Upstream First)

Stop downstream tracks from waking up idle before upstream signals exist:

| Wave | Roles | Input | Output |
| --- | --- | --- | --- |
| **Wave 1: Raw Signals** | `debug`, `infra`, `mail`, `ads` | Live logs, cloud/vendor bills, inbox, ad spend | `.local/signals/<role>.json` |
| **Wave 2: Customer Truth** | `ops` | Wave 1 + funnel, tickets, community | Cohort drop-offs & VoC priorities |
| **Wave 3: Growth & Build** | `seo`, `dist`, `dev` | Waves 1 + 2 signals & approved `REQ-*` | Ranked assets, ecosystem PRs, releases |
| **Wave 4: Executive Review** | `coordinator` | All upstream waves + `agentops relay` | `<= 15 KB` cockpit, track audits & 1-page decision brief |

Generate the balanced (Scheme A, default) or daily (Scheme B) cadence with:

```sh
agentops schedule --mode project-waves --project . --preset auto --cadence balanced --client antigravity --lang en --tz UTC
```

## 4. Coordinator Single-Track Deep Audits

Prevent any track from drifting into vanity busywork (post counts, submission counts, or idle zero-spend patrols):

```sh
agentops audit-track --project . --role all
agentops audit-track --project . --role seo --emit-ticket
```

- **Delete deprecated schedules cleanly (no disabled clutter)**: Deprecated, superseded, or long-term zero-spend schedules must be deleted cleanly (optionally archived under `.local/archive/`) rather than left disabled cluttering the dashboard.

## 5. Executive Cockpit Budget (`<= 15 KB`)

`agentops doctor` enforces `.local/control-tower.md <= 15 KB` so every track reads live strategy in seconds instead of drowning in historical logs. Archive completed history under `.local/archive/`.
