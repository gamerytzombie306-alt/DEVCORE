# Mobile Performance Budget

## Device matrix
| Tier | Example class | RAM | Target FPS | Resolution cap |
| --- | --- | --- | --- | --- |
| Low | 2020-2022 budget Android | 2-3 GB | 30 | 720p |
| Mid | 2023 midrange | 4-6 GB | 60 | 1080p |
| High | flagship | 8 GB+ | 60-120 | native |

Test the **low** tier. A flagship measurement is marketing, not engineering.

## Per-frame budget at 30 FPS (33.3 ms)
| System | Budget |
| --- | --- |
| Gameplay scripts | 6 ms |
| Physics | 6 ms |
| Animation | 3 ms |
| UI | 3 ms |
| Rendering (CPU) | 8 ms |
| Headroom | 7 ms |

At 60 FPS, halve everything and keep >= 3 ms headroom.

## Content budgets
| Item | Low | Mid |
| --- | --- | --- |
| Visible triangles | 150k | 400k |
| Draw calls | 150 | 300 |
| Unique materials on screen | 40 | 80 |
| Texture memory | 150 MB | 300 MB |
| Transparent overdraw layers | 3 | 5 |
| Dynamic lights | 0-1 | 2-3 |
| Particles alive | 200 | 500 |

## Measurement protocol
1. Release build, unplugged, 40-60% battery, cool device.
2. 3 runs x 2 minutes; report median, p95, p99 frame time.
3. Record temperature before/after; discard throttled runs.
4. Capture memory peak and cold-start time separately.
5. Screenshot the profiler timeline for the worst frame.

## Acceptance
- p95 frame time <= 33 ms on low tier.
- No frame > 100 ms during normal play (excluding load).
- Memory stable over 20 minutes.
- Cold start <= 6 s to interactive.
