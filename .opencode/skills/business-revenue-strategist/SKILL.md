---
name: business-revenue-strategist
description: Build honest revenue plans for games, products and freelance work — pricing, unit economics, scenarios, break-even and cash-flow risk. Use when deciding what to charge, whether an idea can pay for itself, or how to present realistic earnings without hype.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: business
  devcore/version: 1.0.0
---

# Business Revenue Strategist

Revenue planning is arithmetic plus **stated assumptions**. Anything else is a
pitch. Every number here must be traceable to an input the user supplied or a
public source with a date.

## When to use this skill

- Deciding whether a game/product can fund its development.
- Setting price for a product, service or freelance engagement.
- Comparing monetisation models.
- Preparing a plan for a grant, publisher or partner.
- Sanity-checking someone else's revenue projection.

## Required inputs

1. Product, audience and platform.
2. Costs: time (hours × rate), tools, assets, marketing, platform fees.
3. Price hypothesis and conversion assumptions.
4. Traffic/install assumptions with a source or an explicit "guess".
5. Timeline and available runway.

If an input is missing, present it as a variable with a range, never a single
optimistic number.

## Rules

- **Never promise earnings.** Present scenarios with probabilities and
  sensitivity, clearly labelled assumption vs. measured.
- **Platform share is real.** Apply the current published cut (e.g. app stores,
  Roblox) and tax before calling anything "revenue".
- **Time has a cost.** A solo dev's hours are an expense even if unpaid.
- **One number cannot be both a forecast and a target.** Label which it is.

## Workflow

### 1. Define the unit

Pick the unit of revenue: per player, per month, per project, per contract. All
math is in that unit, then scaled.

### 2. Model the funnel

```
revenue = audience × conversion × price × (1 − platform_fee) × (1 − tax)
```

For games, split by monetisation surface:

| Surface | Driver | Typical lever |
| --- | --- | --- |
| IAP (consumables) | DAU × payer% × frequency | pricing, offers |
| Game passes | DAU × attach% | value clarity |
| Ads | impressions × eCPM | session length, placement |
| Premium/one-off | new users × conversion | perceived value |

### 3. Build three scenarios

| | Pessimistic | Base | Optimistic |
| --- | --- | --- | --- |
| Installs/month | low | mid | high |
| D30 retention | 2% | 5% | 9% |
| Payer % | 0.8% | 2% | 4% |
| ARPPU/month | $2 | $5 | $12 |
| **Net/month** | computed | computed | computed |

Every cell is an assumption with a rationale. Mark which ones you can measure this
week and which are pure guesses.

### 4. Compute unit economics

```
LTV   = ARPPU × payer% × lifetime_months
CAC   = ad_spend / installs
payback = CAC / (ARPPU × payer% / 30)     -- days
```

If `LTV < CAC × 3`, paid acquisition does not work at that scale. Organic growth
changes the math; say so explicitly.

### 5. Break-even and runway

```
break_even_users = fixed_costs / (ARPU_month − variable_cost_per_user)
months_to_break_even = cumulative_net / monthly_burn
```

Show the month where cumulative net crosses zero in each scenario. If the
optimistic case breaks even after the runway ends, the plan needs a smaller scope,
not a bigger projection.

### 6. Price with a method

| Method | Use when | Watch |
| --- | --- | --- |
| Cost-plus | services, bespoke work | undervalues expertise |
| Value-based | B2B, clear ROI | needs evidence of value |
| Market/competitor | consumer apps | race to the bottom |
| Van Westendorp | new consumer products | survey bias |

For freelance: `rate = (annual_target + costs + tax) / billable_hours`. Billable
hours are 50–65% of working hours, not 100%.

### 7. List risks

| Risk | Probability | Impact | Mitigation |
| --- | --- | --- | --- |
| Platform policy change | med | high | multi-platform |
| Store rejection | low | med | pre-review checklist |
| Content pipeline slower than planned | high | high | scope cut plan |
| CAC rises | med | high | organic channel |

### 8. Write the plan

One page: thesis, unit economics, three scenarios, break-even month, top three
risks, and the decision requested. Appendices hold the spreadsheet.

## Expected outputs

- A one-page revenue thesis.
- Funnel model with labelled assumptions.
- Three scenarios and break-even month.
- LTV/CAC/payback with method.
- Pricing recommendation with method and rationale.
- Risk table with mitigations.
- A "what would change this decision" list.

## Quality checklist

- [ ] Every number is either sourced (with date) or labelled an assumption.
- [ ] Platform fees and tax applied.
- [ ] Time cost included.
- [ ] Three scenarios, not one.
- [ ] Break-even computed, not asserted.
- [ ] No guaranteed-income language anywhere.
- [ ] Risks have mitigations and owners.
- [ ] Decision requested is explicit.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Single-point forecast | false confidence | scenarios + sensitivity |
| Ignoring platform cut | 30% fantasy | apply fees |
| Free labour | "profitable" project | cost the hours |
| Vanity metrics | installs without retention | cohort-based model |
| Copying a hit's revenue | survivorship bias | base on own funnel |
| Guaranteed claims | legal/ethical risk | ranges + disclosure |

## Verification requirements

- Recalculate every derived cell from inputs; no hard-coded totals.
- Cross-check platform fee and tax against current official documentation.
- Confirm the pessimistic case is survivable or the plan is flagged.
- Have someone outside the project try to break the assumptions.

## References

- `../../../references/revenue-model.md` — spreadsheet formulas.
- `../../../references/monetisation-ethics.md`
- Imported: `pricing`.
- `product-launch-engineer` · `marketing-and-growth-strategist` ·
  `game-economy-balancer`.
