---
name: product-launch-engineer
description: Plan and execute a product or game launch — readiness gates, store assets, staged rollout, launch-day runbook, metrics, and post-launch iteration. Use before a store submission, a soft launch, a Roblox public release or a v1 announcement.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: business
  devcore/version: 1.0.0
---

# Product Launch Engineer

A launch is a **coordinated release with a measurement plan**, not a tweet. Most
launch failures are known risks that nobody owned.

## When to use this skill

- Preparing a v1 or major update release.
- Choosing between soft launch and full launch.
- Building store listing assets and copy.
- Writing a launch-day runbook.
- Planning the first 30 days of iteration.

## Required inputs

1. Product state and the release-verifier result.
2. Target audience and acquisition channels.
3. Store/platform requirements (assets, ratings, privacy).
4. Support capacity and on-call owner.
5. Success metrics and baselines.

## Workflow

### 1. Set launch type

| Type | Use when | Cost | Learning |
| --- | --- | --- | --- |
| Soft launch | unproven retention | low | high |
| Staged rollout | live service updates | med | medium |
| Full launch | retention validated | high | visibility |
| Silent release | tooling/infra products | lowest | low |

Do not full-launch a game whose D1 is unknown. Soft launch exists precisely to
avoid that.

### 2. Readiness gate

Reuse `release-verifier`; add launch-specific items:

- [ ] Store listing approved (or submission acknowledged).
- [ ] Icon/thumbnails/screenshots match the build.
- [ ] Age rating and privacy disclosures accurate.
- [ ] Support channel live with response expectation.
- [ ] Analytics events verified in production.
- [ ] Rollback tested and documented.
- [ ] Announcement copy and assets scheduled.
- [ ] Owner on call for 72 h.

### 3. Store listing

Write in this order: promise → proof → specifics.

```
Title:       ≤ 30 chars, searchable, no keyword stuffing
Subtitle:    one benefit, not a feature list
Screenshots: first one shows the core loop, not a logo
Description: hook (1 line) → what you do (3 bullets) → why now (1 line) → CTA
```

Localise only if you can support the language in-game.

### 4. Staged rollout

```
1% → 5% → 20% → 50% → 100%
```

Hold each stage for a decision window (2–24 h) with explicit metrics. Rollback if:
crash rate > 1.5× baseline, D1 drops > 20% relative, or payment errors > 1%.

### 5. Launch-day runbook

| Time | Action | Owner |
| --- | --- | --- |
| T−24h | freeze code, verify build, publish announcement draft | eng |
| T−2h | final smoke test on production config | QA |
| T−0 | publish, post announcement, watch dashboards | owner |
| T+1h | check crash/join/purchase funnels | eng |
| T+4h | first player feedback triage | support |
| T+24h | go/no-go for next rollout stage | owner |

Include exact commands/URLs to roll back. A runbook with "rollback if needed" is
not a runbook.

### 6. Announcement

- One clear ask (play / wishlist / join).
- A 6–15 s vertical clip showing the core loop.
- A link that works on mobile without login.
- Post where the audience already is; do not spray five platforms badly.
- Reply to early comments for the first 2 hours — early sentiment sets the tone.

### 7. Metrics for the first 30 days

| Window | Question | Metric |
| --- | --- | --- |
| Day 0 | does it run? | crash rate, join success |
| Day 1 | is the hook working? | D1, tutorial completion |
| Day 7 | is the loop working? | D7, sessions/day |
| Day 30 | is it a business? | D30, payer %, ARPDAU |
| Always | are we learning? | funnel step changes |

Set thresholds before launch, not after seeing the numbers.

### 8. Post-launch iteration

Week 1: fix crashes and blockers only. Week 2: address the top funnel drop. Week
3–4: one retention experiment. Resist adding features before the funnel is fixed.

## Expected outputs

- Launch type decision with rationale.
- Completed readiness gate.
- Store listing copy and asset checklist.
- Rollout stages with hold times and rollback triggers.
- Hour-by-hour launch runbook with owners.
- Announcement assets and copy.
- 30-day metric plan with pre-set thresholds.

## Quality checklist

- [ ] Readiness gate has zero FAIL.
- [ ] Rollback is a tested command, not a plan.
- [ ] Store assets match the shipped build.
- [ ] Every runbook row has an owner and a time.
- [ ] Metrics thresholds set before launch.
- [ ] Support channel staffed for 72 h.
- [ ] Announcement link tested on a phone.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Launching unvalidated retention | spike then death | soft launch first |
| No rollback | prolonged outage | test rollback |
| Mismatched assets | refunds, bad reviews | asset gate |
| Feature work during launch week | new bugs | freeze |
| No thresholds | endless debate | pre-set numbers |
| One-shot announcement | no momentum | 3-touch plan |

## Verification requirements

- Confirm the store listing is live and renders correctly on mobile.
- Confirm analytics received day-0 events.
- Rehearse the rollback once in staging.
- Confirm the support channel responds within the stated time.

## References

- `release-verifier` · `marketing-and-growth-strategist` ·
  `business-revenue-strategist` · `competition-strategist`.
- Imported: `create-prd`.
