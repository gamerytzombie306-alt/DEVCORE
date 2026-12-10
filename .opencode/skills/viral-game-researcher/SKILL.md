---
name: viral-game-researcher
description: Research why a Roblox or mobile game is trending and turn the finding into a testable design hypothesis. Use for trend analysis, competitor teardowns, "what should we clone/adapt", hook and thumbnail analysis, and deciding whether a trend is worth entering before it dies.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: game-development
  devcore/version: 1.0.0
---

# Viral Game Researcher

Separate *observed facts* from *inferred causes* from *design bets*. The output is
never "make it like X"; it is a ranked list of hypotheses with cheap tests.

## When to use this skill

- A competitor/trend chart shows a game climbing and the team asks "should we do this?"
- Planning the next feature or a new experience and needing evidence.
- A game launched and did not retain; needing a diagnosis of the hook.
- Evaluating a genre for entry timing (early, saturated, dying).

## Required inputs

1. Target platform (Roblox, Android, iOS, Steam) and genre.
2. The specific games or trend list to analyse (5–15 titles min).
3. Access to public metrics: Roblox charts, play counts, likes/favourites ratio,
   update cadence, thumbnail sets, group size, concurrent peaks if visible.
4. Any first-party data (DAU, D1/D7, session length, ARPDAU) if diagnosing our game.
5. Time budget for research (default: 4 hours → 3 games deep, 10 shallow).

## Evidence rules

- Every claim is tagged **[OBSERVED]**, **[INFERRED]** or **[HYPOTHESIS]**.
- Numbers get a timestamp and a source. "Big" is not a number.
- Never fabricate play counts, revenue, or "the devs said". If a metric is hidden,
  write `unknown`.
- A trend is not a strategy. A clone of a hit usually inherits the hit's traffic,
  not its retention.

## Workflow

### 1. Build the comparison set

Pick 10–15 titles: 3 leaders, 5 fast risers, 3 decliners, 2 adjacent-genre.
Record for each:

| Field | Source | Example |
| --- | --- | --- |
| Name / creator | Roblox page | — |
| Launch date | page / group | 2026-08-14 |
| Visits / CCU | page, charts | 41.2M / 8.9k (observed 2026-12-09) |
| Likes / favourites | page | 92% / 380k |
| Update cadence | version history | 3×/week |
| Monetisation | game passes, dev products, robux packs | 4 passes, 2 products |
| Core loop | play 10 min | steal → escape → upgrade |
| Session shape | play 10 min | 3–6 min rounds, instant retry |
| Thumbnail style | page | face + arrow + red circle |

### 2. Play the game, do not read about it

Spend 10–15 minutes in each leader. Note the **first 30 seconds** in timestamped
beats: what is on screen, what the player is asked to do, what reward lands first.
Most virality is decided here.

Log friction: tutorial walls, loading screens, paywalls before the first win,
unclear objective, dead UI states.

### 3. Decompose the hook

For each title, fill:

- **Fantasy**: what the player gets to be/do (power, theft, survival, status).
- **First reward latency**: seconds from spawn to first meaningful gain.
- **Loss aversion**: what can be taken away, and how fast.
- **Social surface**: trading, teams, leaderboards, "look at my base".
- **Content velocity**: how often new content appears (drives re-engagement).
- **Thumbnail promise vs. reality**: does minute 1 deliver the thumbnail?

If the thumbnail promises something minute 1 does not deliver, that is a churn
driver, not a growth driver.

### 4. Model the loop

Write the loop as a cycle with timings:

```
spawn → choose target (5s) → attempt (60–180s) → outcome → upgrade (15s) → repeat
```

Check:
- Is there a **near-miss** outcome (almost succeeded)? Near-misses drive retry.
- Is retry **cheaper than thinking** (one tap, same server)?
- Does each cycle change the player's **capability or status**?
- Is there a **shared spectacle** other players can see (theft, explosion, rank-up)?

### 5. Estimate trend lifecycle

Use update cadence, chart slope and clone count:

| Signal | Early | Saturated | Declining |
| --- | --- | --- | --- |
| Clones of the leader | 0–2 | 5–15 | 15+, falling quality |
| Leader CCU slope (7d) | rising | flat | falling |
| Thumbnail homogeneity | varied | copycat style | meme decay |
| Content updates | weekly+ | biweekly | stalled |

Entering during saturation requires a *differentiated* wedge (theme, control
scheme, social mechanic), not a better-polished clone.

### 6. Turn findings into bets

For each candidate direction, write:

```
BET: <one sentence>
WHY: <2–3 observed facts>
RISK: <what would falsify it>
TEST: <cheapest build that measures it, ≤ 2 weeks>
METRIC: <D1 / D7 / session / conversion threshold>
KILL: <condition to stop>
```

Rank bets by (evidence strength × expected upside) ÷ build cost.

### 7. Write the teardown

Structure:
1. Executive summary (5 bullets, each tagged).
2. Comparison table.
3. Hook anatomy per leader (timestamped first-30-seconds).
4. Loop diagram + retry economics.
5. Lifecycle read with confidence level.
6. Ranked bets with tests.
7. Open questions and what data would answer them.

## Expected outputs

- A comparison table with timestamped observed metrics.
- Timestamped first-30-seconds notes for at least 3 leaders.
- A loop diagram and retry-economics paragraph per leader.
- 3–6 ranked bets, each with a metric and a kill condition.
- A "do not copy" list: mechanics that only work because of the leader's scale.

## Quality checklist

- [ ] Every number has a source and a date.
- [ ] Observed/inferred/hypothesis tags are used consistently.
- [ ] At least one bet is a *differentiated* wedge, not a clone.
- [ ] Each bet has a kill condition and a ≤2-week test.
- [ ] Competing explanations are listed, not hidden.
- [ ] No claim about revenue or private analytics that was not supplied.

## Common failure modes

| Failure | Why it hurts | Correction |
| --- | --- | --- |
| Copying the leader's theme | inherits saturated audience | copy the *loop*, change the fantasy |
| Reading charts only | misses first-30s friction | play 10 minutes |
| Treating likes as quality | likes measure session-1 joy | check D7 proxies: update cadence, CCU slope |
| "It went viral" as explanation | unfalsifiable | name the distribution surface (algorithm, creators, trends) |
| Scope creep from teardown | research becomes a roadmap | force bets with kill conditions |

## Verification requirements

- Re-check every metric at write time; note if it changed materially.
- Have a second person play one leader and compare notes; reconcile differences.
- Confirm any competition/opportunity claim against a primary source — see
  `competition-opportunity-researcher`.

## References

- `../../../references/hook-teardown-template.md`
- `competition-opportunity-researcher` — for prize/eligibility verification.
- `game-retention-engineer` — for turning hook hypotheses into retention work.
- `game-thumbnail-director` — for thumbnail promise/reality alignment.
