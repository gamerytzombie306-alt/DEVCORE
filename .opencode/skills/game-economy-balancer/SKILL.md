---
name: game-economy-balancer
description: Design and balance virtual economies for Roblox and mobile games — sources, sinks, currency curves, pricing, inflation control, progression pacing and fair monetisation. Use when the economy inflates, players hit a wall, prices feel unfair, or a new currency/reward must be added without breaking the loop.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: game-development
  devcore/version: 1.0.0
---

# Game Economy Balancer

An economy is a set of **sources** (currency in), **sinks** (currency out) and
**valves** (caps, cooldowns, taxes). Balance is a flow problem, not a price table.

## When to use this skill

- Designing currencies, rewards, shops or progression for a new game.
- Inflation: veterans have millions and prices are meaningless.
- Deflation: players cannot afford the next step and churn.
- Deciding Robux prices for passes/products or an in-game gem pack.
- Adding a battle pass, event currency or trading.
- Auditing a monetisation design for fairness/regulatory risk.

## Required inputs

1. Currency list and what each one buys.
2. Source table: action → amount → frequency → cap.
3. Sink table: item → cost → one-off or recurring.
4. Progression table: level, unlock, cost, time.
5. Price points in Robux and the platform's revenue share.
6. Player segment data if live (new / mid / veteran medians).
7. Regional pricing constraints and age rating.

## Rules of the craft

- **One currency, one purpose.** If a currency buys power *and* cosmetics *and*
  convenience, pricing cannot be reasoned about.
- **Every source has a sink at least as large.** Otherwise inflation is certain.
- **Premium currency is never required for the core loop.** It accelerates or
  decorates.
- **Prices are set by earn-rate, not by feel.** "500 gems" means nothing without
  "≈ 40 minutes of play".
- **No pay-to-win in competitive modes.** Sell expression, time, and convenience.
- **Randomised paid rewards** carry legal/ethical risk (loot boxes). If used,
  disclose odds, allow direct purchase, and check the age rating and local rules.

## Workflow

### 1. Model the flow

```
net_flow(t) = Σ sources(t) − Σ sinks(t)
```

Per player per day, per segment. If `net_flow > 0` for veterans, they accumulate
and prices inflate. Design a **sink proportional to wealth** (repairs, upgrades,
cosmetic rotation, trade tax, base upkeep), not a flat fee that only hurts new
players.

### 2. Set the earn rate baseline

Pick a reference activity ("one 3-minute run") and assign a value. Then express
every price in *runs*:

```
price_runs = price / earn_per_run
```

Targets (adjust by genre):

| Purchase class | Runs | Purpose |
| --- | --- | --- |
| Impulse | 0.5–2 | keeps the loop snappy |
| Meaningful upgrade | 3–10 | one session |
| Major unlock | 20–60 | multi-session goal |
| Prestige | 150+ | long-term aspiration |

If a major unlock exceeds ~60 runs early, add intermediate upgrades.

### 3. Design the curve

```
cost(n)    = base * growth^(n-1)
income(n)  = base_income * (1 + k*n)        -- linear-ish, not flat
time(n)    = cost(n) / income(n)            -- should stay within band
```

- `growth` 1.10–1.20 keeps mid-game moving; above 1.3 creates walls.
- If `time(n)` grows without bound, add multiplicative income sources
  (prestige, pets, boosts) — one at a time.
- Prestige: reset progress for a permanent multiplier; the first prestige should
  be reachable in 60–120 minutes of play.

### 4. Place the sinks

| Sink type | Behaves | Use for |
| --- | --- | --- |
| One-off unlocks | finite | progression |
| Recurring upkeep | scales with power | veteran wealth drain |
| Consumables | repeatable | engagement |
| Cosmetics | optional | status, no power |
| Fees/taxes | proportional | trading economies |
| Time-savers | convenience | monetisation |

For a trading economy, a small **sales tax** (5–10%) is the cleanest anti-inflation
tool and is easier to explain than secret nerfs.

### 5. Price premium currency

Work backwards from the platform:

```
net_revenue = price_robux * dev_share          -- use the current published rate
gems_per_robux = target_gems_per_minute * minutes_per_robux_spend
```

Check the resulting **effective $/hour of saved play**. If a purchase skips more
than ~2 hours of play for the price of a coffee, it is probably too strong and
will flatten progression.

Bundle logic: bigger packs get a *smaller* bonus than linear (e.g. +0%, +10%,
+25%) so the smallest pack is not a trap.

### 6. Stress test the economy

Run these scenarios on paper or in a spreadsheet:

1. **Grinder**: 4h/day, optimal path. Does the economy break in a week?
2. **Casual**: 20 min/day, suboptimal. Does progress feel possible?
3. **Whale**: buys everything. Does the game become trivial for them and
   unplayable for others?
4. **Free rider**: never pays. Can they reach endgame at all? (Should be yes,
   slower.)
5. **Exploit**: duplicates currency. What is the blast radius? See
   `multiplayer-security-auditor`.

### 7. Monitor live

Track:
- Median currency by account age (should not grow unbounded).
- % of players who can afford the next progression step.
- Price-to-earn ratio drift after content updates.
- Purchase funnel by SKU and refund rate.

Set an **inflation alarm**: median veteran wealth rising > 20% week-over-week
without a matching content sink.

## Expected outputs

- A source/sink table with per-day net flow per segment.
- A `price_runs` table for every purchasable item.
- Curve parameters (`base`, `growth`, income model) with a time-per-level chart.
- Premium pricing with platform share and effective value per hour.
- Five stress-test results and the mitigations chosen.
- Live monitoring metrics with alarm thresholds.

## Quality checklist

- [ ] Every currency has exactly one purpose.
- [ ] Sources have comparable sinks; net flow checked per segment.
- [ ] Prices are expressed in play-time, not just numbers.
- [ ] No competitive advantage sold for real money.
- [ ] Free players can reach endgame.
- [ ] Randomised purchases disclose odds and have a direct-purchase path.
- [ ] Premium packs scale sub-linearly in bonus.
- [ ] Exploit blast radius documented.

## Common failure modes

| Failure | Cause | Fix |
| --- | --- | --- |
| Hyperinflation | no wealth-scaled sink | upkeep/tax, not flat fees |
| Early wall | exponential cost, flat income | add income multipliers or sub-goals |
| Whale trivialises game | power sold directly | sell cosmetics/time, cap power |
| Confusing shop | too many currencies | merge currencies |
| Refund spike | misleading bundles | show exact contents and value |
| Dead economy | sinks too harsh | measure median wealth, relax |

## Verification requirements

- Recompute `time(n)` from live data after each balance patch.
- Simulate 30 days of the grinder and casual paths; no overflow or dead end.
- Confirm all prices display correctly in the store UI, including regional currency.
- Confirm Robux prices match the platform's allowed price points.

## References

- `../../../references/economy-model.md` — spreadsheet formulas and a worked example.
- `../../../references/monetisation-ethics.md` — fairness and disclosure rules.
- `game-retention-engineer` · `multiplayer-security-auditor` · `pricing` (imported).
