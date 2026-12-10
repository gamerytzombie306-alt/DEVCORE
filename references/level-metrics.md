# Level Metrics

## Player
| Metric | Value |
| --- | --- |
| Eye height | 1.6 m |
| Character height | 1.8 m |
| Width (collision) | 0.6 m |
| Walk speed | 4 m/s |
| Run speed | 7 m/s |
| Jump height | 1.2 m |
| Jump distance (run) | 4.5 m |

## Architecture
| Element | Min | Ideal |
| --- | --- | --- |
| Door width | 1.2 m | 1.6 m |
| Corridor width | 2.0 m | 3.0 m |
| Ceiling height | 2.4 m | 3.5 m |
| Cover height (crouch) | 1.0 m | 1.2 m |
| Cover height (stand) | 1.8 m | 2.0 m |
| Step height | 0.25 m | 0.3 m |
| Ramp slope | <= 30 deg | 20 deg |

## Sightlines
- Landmark visible from 2+ approach directions.
- Max clear sightline in combat: 40-60 m (weapon dependent).
- No sightline into unloaded/streaming regions.

## Density per 10x10 m
| Prop size | Count |
| --- | --- |
| Large | 2-4 |
| Medium | 6-10 |
| Small/decal | 10-20 |
| Hero unique | 0-1 |

## Pacing
```
calm (60-120 s) -> tension (30-60 s) -> peak (30-90 s) -> reward (15-30 s) -> calm
```
Checkpoint before each peak. No two peaks without a breath.

## Test
Walk the critical path at run speed; time it. Target session loop: 5-15 min.
