# Economy Model

## Flow
```
net_flow(segment, day) = sum(sources) - sum(sinks)
```
Healthy: net_flow near zero for veterans, positive for new players (they need to
accumulate to progress).

## Curves
```
cost(n)       = base * growth^(n-1)
income(n)     = income_base * (1 + k*(n-1))
time_to_next  = cost(n) / income(n)          -- minutes per level
```
Target `time_to_next`: 1-4 min (early), 10-20 min (mid), 45-90 min (late).
If it grows without bound, add an income multiplier system (prestige, upgrades).

## Price in play-time
```
price_runs = price / earn_per_run
```
| Class | Runs |
| --- | --- |
| Impulse | 0.5-2 |
| Meaningful upgrade | 3-10 |
| Major unlock | 20-60 |
| Prestige | 150+ |

## Premium currency
```
net_per_pack = robux_price * dev_share
gems_per_robux = target_gems_per_minute * minutes_saved_per_robux
effective_value = gems_granted / (robux_price * dev_share)
```
Bundle bonus should be sub-linear: +0%, +10%, +25% for 1x/3x/10x packs.

## Stress scenarios
| Scenario | Hours/day | Path | Question |
| --- | --- | --- | --- |
| Grinder | 4 | optimal | breaks in a week? |
| Casual | 0.33 | suboptimal | progress feels possible? |
| Whale | buys all | optimal | trivialises others? |
| Free rider | 1 | no spend | reaches endgame? |
| Exploiter | — | dupe | blast radius? |

## Monitoring
- median currency by account age (should plateau, not explode)
- % who can afford the next step
- price_runs drift after content updates
- refund rate by SKU
- inflation alarm: veteran median +20% week-over-week without a content sink
