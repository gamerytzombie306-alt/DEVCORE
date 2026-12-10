---
name: mobile-performance-engineer
description: Profile and fix performance on low-end Android and iOS devices for games and apps — frame budget, draw calls, memory, load time, thermal throttling and battery. Use when FPS drops on phones, the app is janky, load times are long, or a build must hit a device budget before release.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: game-development
  devcore/version: 1.0.0
---

# Mobile Performance Engineer

Mobile performance is a **budget**, not an optimisation pass. Decide the budget,
measure on the worst device you support, then spend.

## When to use this skill

- FPS below target on a mid/low Android device.
- Stutter (frame-time spikes) rather than low average FPS.
- Long cold start or level load.
- Memory growth, OOM kills, or GC hitches.
- Device overheating / battery drain complaints.
- Pre-release performance gate.

## Required inputs

1. Target devices and their specs: SoC, RAM, GPU, screen, OS version.
2. Target: FPS floor, resolution, memory ceiling, cold-start budget.
3. Profiler capture on the *worst supported device* — not a flagship.
4. Scene/level stats: triangles, draw calls, materials, textures, lights.
5. Build type (release, stripped, no debug symbols) and whether it is a dev build.

## Budgets (starting points, tune to genre)

| Metric | Low-end (2 GB, 2021) | Mid (4 GB) | High |
| --- | --- | --- | --- |
| Frame time | 33 ms (30 FPS) | 16.6 ms (60) | 11 ms (90) |
| Draw calls | < 150 | < 300 | < 600 |
| Triangles/frame | < 150k | < 400k | < 1M |
| Texture memory | < 150 MB | < 300 MB | < 600 MB |
| Peak RAM | < 500 MB | < 900 MB | < 1.5 GB |
| Cold start | < 6 s | < 4 s | < 3 s |
| GC spike | < 2 ms | < 1 ms | < 1 ms |

Roblox-specific: target 30 FPS on a 2 GB Android device with
`StreamingEnabled`, part count < ~10k visible, UI < 50 drawing layers.

## Workflow

### 1. Establish the measurement

- Release build, device at 30–60% battery, not charging, room temperature.
- Measure 3 runs of 2 minutes; report median and p95 frame time.
- Record device temperature before/after; throttling invalidates runs.
- Capture: average FPS, 1% low, p99 frame time, peak memory, startup time.

Never optimise from a desktop emulator. It lies about GPU, memory bandwidth and
thermal behaviour.

### 2. Classify the bottleneck

| Signal | Likely bottleneck |
| --- | --- |
| GPU busy, CPU idle | fill rate, overdraw, shaders |
| CPU main thread busy | scripting, physics, UI layout |
| CPU render thread busy | draw calls, batching, culling |
| Regular 50–200 ms spikes | GC, asset streaming, instantiation |
| Growing memory | leaks, unbounded caches, retained references |
| Slow first frames only | shader compilation, texture upload |
| Slow after 5 min | thermal throttling |

### 3. Fix in this order

1. **Remove work** — cull, LOD, disable off-screen, stop per-frame allocations.
2. **Batch work** — merge materials, atlas textures, instance instead of clone.
3. **Move work** — precompute, cache, stream, async load.
4. **Cheapen work** — lower precision, simpler shaders, fewer lights.
5. **Scale** — resolution scale, quality tiers, dynamic resolution.

Do not start at step 5; it hides the problem instead of fixing it.

### 4. Frame-time hygiene (per engine)

**Roblox**
- No `Instance.new` in `RenderStepped`; pool parts.
- Avoid `:GetChildren()` in hot loops; cache and use `ChildAdded`.
- Use `RunService.Heartbeat` for logic, `RenderStepped` only for camera.
- Reduce `Lighting` effects: `Future` shadows are expensive on mobile.
- `StreamingEnabled` with a small radius; set `ModelStreamingMode` for big maps.
- UI: avoid `AutomaticSize` deep trees, use `UIGridLayout` over per-frame math.

**Unity**
- SRP Batcher / GPU instancing; avoid per-material property blocks.
- `ObjectPool` for projectiles; no `Instantiate` in `Update`.
- Bake lighting; limit real-time shadows and additional lights.
- Texture compression per platform (ASTC); mipmaps on.

**Web/mobile web**
- Composite-only animation (transform/opacity), no layout thrash.
- `will-change` sparingly; measure with DevTools performance panel.
- Lazy-load below-the-fold; compress and size images correctly.

### 5. Memory and GC

- Find allocations in hot paths; reuse tables/vectors.
- Cap caches with LRU and explicit eviction.
- Unload unused assets after scene transitions; verify with a memory snapshot
  before/after.
- Watch for retained listeners, closures and global tables in Lua/JS.

### 6. Load time

Break cold start into: process start → engine init → first scene → interactive.
Attack the largest segment. Common wins: fewer startup scripts, deferred
non-critical assets, compressed textures, no synchronous network calls on boot.

### 7. Adaptive quality

Implement tiers, not a single setting:

```
if avg_frame_time > 28ms for 3s then step_down_quality()
if avg_frame_time < 14ms for 10s then step_up_quality()
```

Steps: resolution scale → shadow distance → particle count → post FX → draw
distance. Never change gameplay logic with quality.

### 8. Verify

- Re-measure the same 3 runs on the same device.
- Confirm no visual regression at the lowest tier (screenshots).
- Check battery drain: %/hour of play at target FPS.
- Run a 20-minute soak test for thermal throttling and leaks.

## Expected outputs

- A budget table for each supported device class.
- Measured baseline: FPS, p95 frame time, memory, startup.
- A ranked bottleneck list with evidence from the profiler.
- Fixes applied, each with before/after numbers.
- Adaptive quality tiers and their thresholds.
- A soak-test report.

## Quality checklist

- [ ] Measured on the lowest supported device, release build.
- [ ] p95 frame time, not just average FPS.
- [ ] No per-frame allocations in hot paths.
- [ ] Draw calls and texture memory under budget.
- [ ] Cold start under budget, measured from process start.
- [ ] 20-minute soak shows no leak and no thermal collapse.
- [ ] Quality tiers never alter gameplay outcomes.
- [ ] Battery drain measured.

## Common failure modes

| Failure | Why | Fix |
| --- | --- | --- |
| Optimising on flagship | hides real cost | test worst device |
| Average FPS only | hides stutter | track p95/p99 frame time |
| Lowering resolution first | hides CPU cost | profile first |
| Dev build measurements | 2–5× slower | release build |
| Unbounded pooling | memory grows | cap pools, evict |
| Per-frame UI rebuild | layout thrash | dirty-flag updates |

## Verification requirements

- Profiler evidence attached for each claimed bottleneck.
- Before/after captures from the same build type and device.
- No regression in visual fidelity at the highest tier.
- Re-run after every content addition; budgets drift.

## References

- `../../../references/mobile-performance-budget.md` — budget worksheet and device matrix.
- Imported: `performance-optimization` (web/general), `blender-game-optimization`.
- `roblox-master-engineer` · `release-verifier`.
