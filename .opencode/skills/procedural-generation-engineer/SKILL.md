---
name: procedural-generation-engineer
description: Generate game content procedurally - dungeons, terrain, names, loot, textures and variation - with seeded reproducibility, constraints and playability validation. Use for roguelike levels, infinite worlds, asset variation or test-data generation.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
  devcore/modes: [GAME_DEVELOPMENT, BLENDER_3D]
---

# Procedural Generation Engineer

Procedural generation is **constraint satisfaction with a seed**, not randomness. If a seed can produce an unplayable level, the generator is wrong.

## When to use this skill

- Roguelike dungeons, rooms, loot, enemies, quests.
- Infinite or large worlds (terrain, biomes, points of interest).
- Asset variation (colour, props, modular buildings).
- Test data (names, addresses, fixtures) that must be fake.
- Blender geometry nodes for procedural assets.

## Required inputs

1. What is generated (space, content, appearance, data).
2. Constraints: must-connect, must-have, difficulty curve, theme.
3. Seed policy (player-visible seed? shareable?).
4. Validation rules (playability, no soft-locks).
5. Determinism requirement (same seed → same output across platforms).

## Principles

- **Seed everything.** One root seed → per-system derived seeds. Never use
  unseeded `random()` in gameplay.
- **Generate, then validate, then repair.** Rejection sampling with a cap.
- **Constraints over post-hoc checks** where possible (e.g. carve a connected
  graph instead of generating rooms and hoping).
- **Difficulty is a curve, not a dice roll.** Scale with depth/progress.
- **Determinism**: same seed and version → same world. Beware hash randomisation
  and floating-point differences across platforms.

## Workflow

### 1. Write the generator contract

```yaml
input: {seed: int, depth: int, theme: string}
output: {rooms: [...], connections: [...], spawn: room_id, exit: room_id}
invariants:
  - every room reachable from spawn
  - exit reachable
  - at least 1 key before the locked door
  - no room overlaps
difficulty: monster_level = base + depth * k
```

### 2. Choose the algorithm

| Content | Algorithm |
| --- | --- |
| Dungeons | BSP, cellular automata, graph-first, WFC |
| Caves | cellular automata + flood fill |
| Terrain | Perlin/Simplex noise + erosion, heightmap |
| Biomes | noise + temperature/moisture |
| Loot | weighted tables with pity/luck budgets |
| Names | Markov, syllable grammar, templating |
| Buildings | shape grammar, modular kits |
| Textures | shader noise, geometry nodes |
| Test data | Faker-style, clearly fake |

### 3. Make it deterministic

```python
import random, hashlib
def rng_for(root_seed: int, system: str) -> random.Random:
    h = hashlib.sha256(f"{root_seed}:{system}".encode()).hexdigest()
    return random.Random(int(h[:16], 16))
```

Avoid `hash()` (randomised per process in Python), sets/dicts for ordering, and
thread-dependent ordering.

### 4. Validate and repair

```python
for attempt in range(MAX_ATTEMPTS):
    world = generate(seed)
    if validate(world): return world
    seed = derive(seed, attempt)
raise GenerationError("could not generate a playable world")
```

Validation must be cheap (BFS connectivity, overlap check, budget check).

### 5. Tune difficulty and pacing

- Curve: `difficulty(depth) = a + b*depth + c*sqrt(depth)`.
- Guarantee rest/upgrade rooms before spikes.
- Pity systems for loot: after N bad rolls, force a good one.
- Measure win-rate/distribution over 1000 seeds in simulation.

### 6. Add authorship

Pure randomness feels same-y. Mix in:
- Handcrafted "special" rooms placed by rules.
- Templates with randomised dressing.
- A curated palette rather than random hue.
- Narrative beats at fixed depths.

### 7. Test at scale

```bash
python gen.py --seeds 0..9999 --validate --stats
```
Report: failure rate, min/max rooms, connectivity, difficulty curve, generation time.
A 0.5% unplayable rate is still thousands of broken runs at scale.

### 8. Version and reproduce

Store the generator version with the seed. A saved game with an old generator may not reproduce; provide a "stable world" export if saves depend on it.

## Expected outputs

- Generator contract with invariants.
- Deterministic seeded implementation.
- Validator and repair loop.
- Statistical report over many seeds.
- Difficulty curve and authorship rules.
- Reproducibility policy.

## Quality checklist

- [ ] Single seed determines everything.
- [ ] No platform-dependent hashing.
- [ ] Invariants validated every run.
- [ ] Repair loop capped.
- [ ] Difficulty curve measured, not assumed.
- [ ] Special content authored, not accidental.
- [ ] 1000+ seeds tested.
- [ ] Version recorded with saved seeds.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Unseeded randomness | non-reproducible bugs | seed per system |
| Python `hash()` | different across runs | sha256-derived seeds |
| No validation | unplayable levels | BFS connectivity |
| Pure noise | bland content | authored templates |
| Infinite rejection loop | hangs | attempt cap + fallback |
| Changing generator after saves | broken saves | version + export |

## Verification requirements

- Generate 10,000 seeds and validate all.
- Re-run the same seed on another machine/version: identical output.
- Playtest 10 generated levels with a human.

## References

- Imported: `blender-geometry-nodes` (EL4CTEO/blender-skills, MIT).
- `world-building-director`, `game-economy-balancer`.
