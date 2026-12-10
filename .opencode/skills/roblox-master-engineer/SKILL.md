---
name: roblox-master-engineer
description: Build, refactor and ship production Roblox experiences (Luau, server-authoritative multiplayer, DataStore persistence, mobile-first UI). Use for Roblox game architecture, RemoteEvent/RemoteFunction design, replication bugs, save-data loss, exploit hardening, place file structure and Studio/CLI workflows.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: game-development
  devcore/version: 1.0.0
---

# Roblox Master Engineer

Production engineering discipline for Roblox experiences. Covers Luau structure,
server authority, replication, persistence, Studio→Rojo workflows and shipping.

## When to use this skill

- Designing or reviewing a Roblox game's server/client architecture.
- A client can do something it should not (duplication, teleport, damage, currency).
- Data is lost, rolled back or corrupted after a rejoin.
- A place needs to move from "Studio project" to "versioned, reproducible repo".
- Performance on low-end Android is poor (see also `mobile-performance-engineer`).

Do not use for generic web/backend work, or for games outside Roblox.

## Required inputs

1. The place/project tree (`default.project.json`, `src/` layout, or a `.rbxl` export).
2. Target platforms and minimum device class (e.g. Android 2 GB RAM, PC).
3. Current data schema and player-facing economy rules, if any.
4. Reproduction steps for the bug being fixed.
5. Whether Rojo + Git is already in use.

## Non-negotiables

- **The server owns truth.** Client input is a *request*, never an assertion.
- **Every RemoteEvent/RemoteFunction validates**: caller identity, argument types,
  ranges, cooldowns, and current server-side state.
- **Never trust `Player.Character` replicas**; resolve characters server-side.
- **No `wait()`/`spawn()`/`delay()`** in new code; use `task.wait`, `task.spawn`,
  `task.delay`, and `RunService` events.
- **No secrets in the place file.** API keys live in server-side environment
  config (e.g. `HttpService` proxies), never in `ReplicatedStorage`.
- **DataStore writes are versioned and defensive.** Assume every write can fail.

## Workflow

### 1. Map the trust boundary

List every path where client input reaches server state: remotes, `Humanoid`
properties, `ClickDetector`s, tool activations, `ProximityPrompt`s, client-set
attributes, `Player:SetAttribute`, and `MarketplaceService` callbacks.

Produce a table:

| Path | Data | Server check | Failure mode |
| --- | --- | --- | --- |
| `Combat/Fire` | origin, direction | rate limit, ammo, LOS raycast | infinite fire |
| `Shop/Buy` | itemId | catalog allowlist, price from server | negative price |

If a row has no server check, it is a finding.

### 2. Lay out the project

```
src/
  server/        -- ServerScriptService
    services/    -- DataService, EconomyService, CombatService
    init.server.lua
  client/        -- StarterPlayerScripts
    controllers/
    init.client.lua
  shared/        -- ReplicatedStorage
    modules/     -- pure logic only, no authority
    remotes.lua  -- single RemoteEvent factory with typed payloads
  assets/        -- models, sounds, UI (Rojo-mapped)
```

Rules:
- One module per responsibility; modules return tables, never run side effects on require.
- Shared modules must be **pure** (no `DataStore`, no `HttpService`, no player mutation).
- Register remotes once, in a table, with declared payload schemas.

### 3. Design remotes

For each remote:

```lua
-- shared/remotes.lua
local Remotes = {}
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local function make(name, kind)
    local folder = ReplicatedStorage:FindFirstChild("Remotes")
        or Instance.new("Folder")
    folder.Name = "Remotes"
    folder.Parent = ReplicatedStorage
    local remote = Instance.new(kind or "RemoteEvent")
    remote.Name = name
    remote.Parent = folder
    Remotes[name] = remote
    return remote
end

return {
    Fire = make("Fire"),
    BuyItem = make("BuyItem"),
    RequestSave = make("RequestSave"),
}
```

Server handler pattern:

```lua
local RATE = 0.15
local lastFire = {}

Remotes.Fire.OnServerEvent:Connect(function(player, origin, direction)
    -- 1. shape
    if typeof(origin) ~= "Vector3" or typeof(direction) ~= "Vector3" then return end
    -- 2. rate
    local now = os.clock()
    if now - (lastFire[player] or 0) < RATE then return end
    lastFire[player] = now
    -- 3. state
    local character = player.Character
    local humanoid = character and character:FindFirstChildOfClass("Humanoid")
    if not humanoid or humanoid.Health <= 0 then return end
    -- 4. sanity: origin near the character's head, direction unit length
    if (origin - character.Head.Position).Magnitude > 6 then return end
    if math.abs(direction.Unit.Magnitude - 1) > 1e-3 then return end
    -- 5. authoritative outcome
    ...
end)
```

Never pass `Instance` references the client chose (e.g. a random part) straight
into damage logic — resolve by server-side lookup or validate ancestry.

### 4. Persistence

Use a single `DataService` with:

- A versioned schema: `{ version = 3, data = { ... } }`.
- `UpdateAsync` for every write (compare-and-set), not blind `SetAsync`.
- Session locking: a `sessionId` + `updatedAt`; refuse to load a profile locked by
  a live session, and claim it with a heartbeat.
- A retry loop with backoff for `502/504` and `DataStoreService:GetDataStore`
  throttling; treat `DataStoreKeyInfo` failures as retryable.
- In-memory cache as source of truth during a session; flush on `PlayerRemoving`,
  `BindToClose`, and every N seconds for long sessions.
- Migration functions that upgrade old versions forward and never drop unknown keys.
- A `ProfileStore`-style grace period: on load failure, retry, then fail closed
  (do not grant a fresh profile) to avoid inventory wipes.

```lua
local function saveAsync(key, profile)
    for attempt = 1, 5 do
        local ok, err = pcall(function()
            DataStore:UpdateAsync(key, function(old)
                if old and old.sessionId ~= profile.sessionId then
                    error("session mismatch")
                end
                return profile
            end)
        end)
        if ok then return true end
        if attempt == 5 then
            warn(("save failed for %s: %s"):format(key, tostring(err)))
            return false
        end
        task.wait(2 ^ attempt)
    end
end
```

### 5. Client architecture

- Controllers subscribe to replicated state; they never compute currency totals
  or damage locally and then "tell" the server.
- Prediction is allowed for feel (movement, VFX, UI feedback) but the server
  result reconciles it. Keep prediction in one module per mechanic.
- Use `CollectionService` tags for behaviour, not for authority.
- Clean up connections on character respawn (`CharacterAdded` → disconnect old).

### 6. Mobile-first defaults

- UI: `UIScale` + `UIAspectRatioConstraint`, anchor-based layouts, no fixed pixel
  offsets on phones; test at 640×360 and 2340×1080.
- Touch controls: thumb-zone placement, 44 px minimum hit targets, no hover-only
  affordances, no reliance on right-click.
- Reduce `StreamingEnabled` radius on low-memory devices; keep `Workspace` part
  counts sane; prefer `MeshPart` with LOD over dense unions.
- Target 30 FPS floor on a 2 GB Android device; measure with the in-Studio
  MicroProfiler and device stats.

### 7. Version control and build

- Rojo project file with explicit `$path` mappings; no "sync everything" hacks.
- `.gitignore`: `*.rbxl`, `*.rbxlx` (unless intentionally versioned), `*.rbxm`,
  `sourcemap.json`, `packages/`.
- CI: `rojo build` must succeed, `selene` lint must pass, `stylua --check` must pass.
- Version the place: tag releases, keep a `CHANGELOG.md` of gameplay changes.

### 8. Release gate

Run the checklist in `../../../references/roblox-release-gate.md` before publishing.
At minimum: exploit probe, save/rejoin test, mobile FPS sample, analytics smoke
test, and a rollback plan (previous place version kept).

## Expected outputs

- A trust-boundary table with every remote and its server checks.
- A `src/` tree with server/client/shared separation and a pure shared layer.
- A `DataService` with schema version, session lock, retry and migration.
- A written mobile performance budget with measured numbers.
- A release-gate report listing pass/fail per item.

## Quality checklist

- [ ] Every remote validates type, range, rate and state.
- [ ] No client-writable currency, health, ammo or ownership.
- [ ] `UpdateAsync` used for all persistent writes; retries logged.
- [ ] Session lock prevents double-load across servers.
- [ ] Old data versions migrate without data loss.
- [ ] `BindToClose` flushes and yields correctly.
- [ ] No `wait`, `spawn`, `delay` in new code.
- [ ] UI usable at 640×360 and on a notch phone.
- [ ] 30 FPS floor measured on low-end Android.
- [ ] `rojo build`, `selene`, `stylua --check` pass in CI.

## Common failure modes

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Currency duplication | client sends amount | send itemId only; price server-side |
| Inventory wipe | fresh profile on load failure | fail closed + retry + session lock |
| "Ghost" damage after death | stale character reference | re-resolve Humanoid each event |
| Remote spam lag | no cooldown, no queue | per-player rate limit + budget |
| Data rollback | blind `SetAsync` | `UpdateAsync` CAS + version field |
| Phone UI overflow | pixel offsets | scale + aspect constraints |

## Verification requirements

1. **Exploit probe**: re-run every remote from a LocalScript with hostile inputs
   (wrong types, `nil`, huge numbers, other players' names). Nothing must change
   server state outside the rules.
2. **Save test**: play, earn currency, leave, rejoin on a different server; value
   must persist exactly once.
3. **Crash test**: `BindToClose` under 30 s shutdown; confirm flush.
4. **Device test**: measure FPS and memory on the lowest supported Android class.

## References

- `../../../references/roblox-release-gate.md` — pre-publish checklist.
- `../../../references/remote-validation-patterns.md` — copy-paste validators.
- Shared: `../../../references/mobile-performance-budget.md`
- Roblox docs: <https://create.roblox.com/docs> (DataStore, RemoteEvents,
  StreamingEnabled, MicroProfiler).
- Rojo: <https://rojo.space> · Selene: <https://github.com/Kampfkarren/selene>
  · StyLua: <https://github.com/JohnnyMorganz/StyLua>
