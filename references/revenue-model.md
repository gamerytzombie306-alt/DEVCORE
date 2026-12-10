# Revenue Model

## Core
```
revenue = audience * conversion * price * (1 - platform_fee) * (1 - tax)
```

## Games
| Surface | Driver | Formula |
| --- | --- | --- |
| Consumables | DAU, payer %, frequency | DAU * payer% * purchases/month * price |
| Passes | DAU, attach % | DAU * attach% * price / lifetime_months |
| Ads | impressions, eCPM | impressions/1000 * eCPM |
| One-off | new users | new_users * conversion * price |

## Unit economics
```
ARPU_month = revenue_month / MAU
LTV        = ARPPU * payer% * lifetime_months
CAC        = ad_spend / installs
payback_d  = CAC / (ARPPU * payer% / 30)
```
Rule of thumb: paid acquisition needs `LTV >= 3 * CAC`.

## Break-even
```
break_even_users = fixed_costs / (ARPU_month - variable_cost_per_user)
months_to_break_even = cumulative_net / monthly_burn
```

## Scenarios
| | Pessimistic | Base | Optimistic |
| --- | --- | --- | --- |
| Installs/month | | | |
| D30 | | | |
| Payer % | | | |
| ARPPU | | | |
| Net/month | | | |

Every cell: sourced (with date) or labelled `assumption`.

## Presentation rules
- Never a single-point forecast.
- No guaranteed income language.
- Show the break-even month in each scenario.
- State what would change the decision.
