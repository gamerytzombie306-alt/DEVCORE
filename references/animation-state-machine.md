# Animation State Machine

## Locomotion
```
idle <-> walk <-> run
  |        |        |
  +--------+--------+--> jump_start -> jump_air -> land -> idle
  +--> hurt -> recover -> idle
```

## Combat (layered)
```
attack_01 -> attack_02 -> attack_03
   |            |            |
   +--> cancel_window --> idle
```
Cancel windows open on an event, not a fixed frame count in code.

## Rules
- Every state has an exit condition (input, timer, or event).
- Every transition has a blend duration (0.05-0.2 s for locomotion).
- No deadlocks: add a timeout fallback to idle.
- Upper-body mask for combat if the engine supports it.
- Priorities: Action > Movement > Idle.
- Stop tracks on exit; do not stack loops.

## Events
| Clip | Event | Frame | Used by |
| --- | --- | --- | --- |
| attack_01 | hitbox_on | 6 | combat |
| attack_01 | hitbox_off | 12 | combat |
| attack_01 | cancel_open | 20 | input |
| jump_start | launch | 3 | movement |

## Foot slide
```
speed = stride_distance / cycle_time
```
Example: stride 1.4 m, cycle 0.5 s -> 2.8 m/s. Set run speed to match or scale
the clip speed: `clip_speed = move_speed / clip_speed_at_1x`.

## Verification
- Record every transition, review frame by frame.
- No T-pose flash.
- Events fire at the intended frame in-engine.
- 200 ms simulated latency test for replication.
