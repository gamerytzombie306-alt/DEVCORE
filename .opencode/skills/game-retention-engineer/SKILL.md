---
name: game-retention-engineer
description: Diagnose and improve D1/D7/D30 retention in Roblox and mobile games using cohort thinking, progression pacing, session structure and comeback mechanics. Use when players quit after one session, when updates do not move retention, or when designing onboarding, daily loops and progression curves.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: game-development
  devcore/version: 1.0.0
---

# Game Retention Engineer

Retention is not a feature. It is the sum of *how fast the player gets a win*,
*how the next goal is always visible*, and *why coming back tomorrow is better
than not*.

## When to use this skill

- D1 below ~25% or D7 below ~10% on a Roblox experience (treat as diagnosis
  thresholds, not laws; compare within your genre).
- Onboarding completion is low or the tutorial is skippable-with-no-cost.
- Players reach a progression wall at 10–30 minutes and stop.
- An update shipped and retention did not move.
- Designing a daily/weekly loop, battle pass or comeback mechanic.

## Required inputs

1. Funnel data by step: join → tutorial start → tutorial end → first win →
   first upgrade → first session end.
2. Cohort table: D1/D7/D30 by install date and by acquisition source.
3. Median and p90 session length, sessions per day.
4. Progression table: level, cost, reward, time-to-next-unlock.
5. Content drop cadence and the date of the last three updates.
6. Any qualitative notes (reviews, Discord, playtest recordings).

If numbers are missing, the first deliverable is instrumentation, not redesign.

## Core model

```
Retention = (first-session win) × (visible next goal) × (reason to return)
            ÷ (friction + dead time + unfair loss)
```

Work on the largest term you can measure. Do not "add a daily reward" to a game
where the first 60 seconds are confusing.

### Benchmark bands (mobile/Roblox, use for orientation only)

| Metric | Weak | OK | Strong |
| --- | --- | --- | --- |
| D1 | < 20% | 25–35% | 40%+ |
| D7 | < 8% | 10–15% | 20%+ |
| D30 | < 3% | 4–7% | 10%+ |
| Sessions/day | < 1.5 | 2–3 | 4+ |
| Session length | < 4 min | 6–12 min | 12–25 min |

Always compare against your own genre cohort, not against these numbers alone.

## Workflow

### 1. Find the cliff

Plot the funnel. The cliff is the single step with the largest absolute drop.
Common cliffs:

- **Character creation / loading** — player leaves before gameplay.
- **Tutorial wall** — more than 60 s without a reward.
- **First loss** — died before understanding why.
- **First paywall** — asked to pay before the first win.
- **Progression wall** — next upgrade costs more than one session's income.

State the cliff as a number: "62% of joiners never complete step 4."

### 2. Fix the first session (highest leverage)

Rules:
- First meaningful reward within **30 seconds** of control.
- First upgrade within **3 minutes**.
- One mechanic taught at a time; teach by doing, not by text.
- Skip tutorial returns immediately to gameplay, not to a menu.
- Autosave progress at every step; a mid-tutorial crash must not reset.

Measure: tutorial completion %, time-to-first-win, first-session length.

### 3. Build a visible goal ladder

For every progression step record `time_to_next` (target: 1–4 minutes early,
10–20 minutes mid). If `time_to_next` exceeds one session, add a sub-goal.

```
Level n cost  = base * growth^(n-1)      -- growth 1.12–1.25 for idle-ish loops
Level n reward = cost / payback_minutes  -- payback 3–8 min early, 15–30 late
```

Avoid exponential cost with linear income: it creates a wall players read as
"the game wants money".

### 4. Shape the session

A healthy session has a shape, not a grind:

1. **Hook** (0–30 s): immediate action, no menus.
2. **Build** (1–5 min): progress toward a chosen goal.
3. **Peak** (5–10 min): a big win, near-miss or social moment.
4. **Exit ramp** (last 30 s): show what unlocks next time; bank a reason to return.

Add an explicit **exit ramp**: "Come back in 4h for X" or "Your base is vulnerable
for 6h". A game that ends without a next-time promise loses the return.

### 5. Design the return loop

| Loop | Cadence | Cost to player | Why it works |
| --- | --- | --- | --- |
| Daily reward | 24h | 30 s | loss aversion (streak) |
| Energy/refill | 2–8h | 2 min | pacing + habit |
| Timed production | 4–12h | 1 min | ownership |
| Weekly event | 7d | 10 min | novelty |
| Season reset | 30–60d | — | re-engagement spike |

Pick at most two. More than two becomes a chore list and raises churn.

Never punish missing a day by deleting progress. Decay, don't delete.

### 6. Instrument and test

Minimum event schema:

```
session_start(ts, source, platform, device_class)
tutorial_step(step_id, ts)
first_win(ts)
upgrade(id, cost, level, ts)
purchase_attempt(sku, price, result, ts)
session_end(ts, duration, reason)
```

Test design: one change per cohort window (7 days), same acquisition mix, minimum
sample per variant (use a power check; for a 5-point D1 lift on a 5% base you need
thousands of installs). Report lift with confidence, not vibes.

### 7. Update cadence

Content velocity is itself retention. Plan:
- Weekly: small content or balance change visible to players.
- Monthly: one new system or event.
- Quarterly: progression extension and a "returning player" path.

Every update needs a **returning-player route**: what a lapsed player sees in the
first 30 seconds after a month away.

## Expected outputs

- A funnel table with the cliff identified in numbers.
- A first-session redesign with timings (30 s / 3 min / 10 min).
- A progression table with `time_to_next` per step and flagged walls.
- A return-loop design with at most two loops and their cadences.
- An event schema and a test plan with sample-size reasoning.
- A 4-week update calendar with returning-player routes.

## Quality checklist

- [ ] The cliff is quantified, not described.
- [ ] First reward ≤ 30 s, first upgrade ≤ 3 min.
- [ ] Every progression step has a measured `time_to_next`.
- [ ] No dead time longer than 15 s without player agency.
- [ ] Exit ramp exists at the end of each session.
- [ ] At most two return loops, no progress deletion for absence.
- [ ] Events are versioned; dashboards can be recomputed.
- [ ] Every change has a success metric and a rollback condition.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Rewarding the wrong action | players idle for the daily chest | tie rewards to the core loop |
| Over-tuning early game | D1 up, D7 flat | fix mid-game goal ladder |
| Content treadmill | retention spikes then collapses | extend systems, not just levels |
| Paywall before first win | high install → low D1 | move first purchase offer after first upgrade |
| No exit ramp | long first session, no return | add next-time promise |
| Analytics without IDs | cohorts unusable | stable player id + event version |

## Verification requirements

- Recompute the funnel from raw events for one cohort; matches the dashboard.
- A/B assignment is stable across sessions (same player, same variant).
- Retention curve is measured at 24h/7d/30d with timezone-consistent cuts.
- Post-change: compare 2 full cohort windows, not daily noise.

## References

- `../../../references/retention-diagnostics.md` — SQL/pseudocode for cohorts and funnels.
- `game-economy-balancer` — progression curves and sinks.
- `viral-game-researcher` — hook analysis for the first 30 seconds.
- `mobile-performance-engineer` — technical churn (crashes, load time).
