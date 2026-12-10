---
name: multiplayer-security-auditor
description: Audit server-authoritative multiplayer games (Roblox and backend services) for exploitability — remote trust, speed/teleport, duplication, stat manipulation, save tampering, replay and rate abuse. Use before release, after adding a remote, or when exploiters are found in a live game.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: game-development
  devcore/version: 1.0.0
---

# Multiplayer Security Auditor

Exploits are not "hacks" against the client; they are **unchecked assumptions** on
the server. This skill finds them methodically and ranks them by blast radius.

## When to use this skill

- Pre-release gate for any game with currency, inventory, trading or PvP.
- A new RemoteEvent/RemoteFunction, shop item, or leaderboard was added.
- Players report duplicated items, impossible scores or flying characters.
- Reviewing a third-party script/system before purchase or integration.
- Preparing a bug-bounty-style report for a team.

## Required inputs

1. Full source of server-side scripts and shared modules.
2. A list of remotes, HTTP endpoints and DataStore keys.
3. The game rules: what is legal, what costs what, what is tradeable.
4. Access to a test place and at least two test accounts (never on production
   players).
5. Platform limits (Roblox: client owns its character physics by default).

## Trust model

| Layer | Controlled by | Trust |
| --- | --- | --- |
| Client input (remotes, movement) | attacker | **zero** |
| Client-replicated physics | attacker (mostly) | **low** |
| Server scripts | you | high (but buggy) |
| DataStore | you + platform | high, eventually consistent |
| Marketplace callbacks | platform → you | verify with `MarketplaceService` APIs |

Anything the client can write is input. `Humanoid.WalkSpeed`, `Character` position,
`Player:SetAttribute`, `Value` objects in `ReplicatedStorage`, and tool properties
are all client-writable unless the server enforces them every frame or on read.

## Workflow

### 1. Inventory the attack surface

Grep for all boundary crossings:

```
:OnServerEvent      :OnServerInvoke      HttpService:JSONDecode
MarketplaceService  :SetAttribute        PlayerAdded / CharacterAdded
TeleportService     :FireAllClients      BadgeService
```

Build a table:

| ID | Entry point | Attacker controls | Server effect | Validated? | Severity |
| --- | --- | --- | --- | --- | --- |
| R1 | `Shop/Buy` | itemId, qty | currency, inventory | price only | High |
| R2 | `Combat/Hit` | target, damage | health | none | Critical |

Severity = impact × reachability × detectability. Undetected currency duplication
is always Critical.

### 2. Probe each entry point

For every remote, attempt (on a test place):

1. **Type confusion**: `nil`, string, table, `Instance`, `NaN`, `inf`, negative.
2. **Range abuse**: huge values, `math.huge`, `-math.huge`, `0/0`.
3. **Identity spoofing**: another player's `Player`/`Humanoid`/`Character`.
4. **Replay**: fire the same valid payload 100× in a second.
5. **Order abuse**: buy before the shop loads, claim before the quest completes.
6. **State desync**: fire while dead, while loading, after leaving the team.
7. **Cross-object**: pass a tool/part the server never gave you.
8. **Race**: two buys of the last item; two claims of one reward.

Record: request, expected, actual, server-side effect, evidence (log/video).

### 3. Movement and physics

Roblox replicates client character physics. Mitigations:

- Server-side speed/position audit at a low frequency (e.g. every 0.5 s) with a
  tolerance, not a hard snap that punishes lag.
- Clamp teleport-style remotes: server computes destination.
- Never trust `Humanoid.JumpPower`/`WalkSpeed` set by client; re-apply server values
  on `CharacterAdded` and on a timer.
- Ignore client `CFrame` for hit registration; raycast from a server-validated
  origin near the character's head, with a max distance.

### 4. Damage and combat

- Server owns health. Never accept damage/heal amounts.
- Validate line of sight and max range; rate-limit fire.
- Lag compensation must use server timestamps, not client-supplied times.
- Verify team/friendly-fire state server-side.
- For projectiles, simulate on the server or validate client hit results against
  server-side geometry.

### 5. Inventory and economy

- Never accept item ids that are not in a server catalog.
- Prices come from the server, not the payload.
- Equip/unequip validated against ownership each time.
- Trading: both sides confirmed, both inventories locked, atomic swap, audit log.
- Grant currency only from server events; log every grant with reason and source.
- Detect impossible state: currency deltas that do not match an event, items not in
  the catalog, duplicate unique ids.

### 6. Save data

- Session lock + `UpdateAsync` compare-and-set (see `roblox-master-engineer`).
- Validate on load: clamp values, drop unknown keys, log anomalies.
- Never load player-supplied JSON into server tables without schema validation.
- Keep a server-side audit trail of large deltas.

### 7. Chat, names and UGC

- Treat `Player.DisplayName` and chat as hostile text: no `loadstring`, no HTML,
  no format-string injection, no unescaped UI text.
- Filter any user text shown to others via the platform's text filter.

### 8. Rank findings

Use CVSS-like scoring adapted to games:

```
severity = impact(1-4) * exploitability(1-3) * prevalence(1-2)
```

Provide for each: title, severity, reproduction, impact, fix, regression test.

### 9. Write regression tests

For each confirmed issue, add a test that fails before the fix and passes after:

```lua
-- tests/remotes.spec.lua (TestEZ style)
it("rejects a buy with a client-supplied price", function()
    local before = Economy.getCoins(player)
    remotes.BuyItem:Fire(player, { id = "sword", price = 0 })
    expect(Economy.getCoins(player)).to.equal(before - CATALOG.sword.price)
end)
```

## Expected outputs

- A ranked findings table with severity scores.
- Per finding: reproduction steps, evidence, impact, fix, regression test.
- A trust-boundary diagram or table.
- A list of accepted risks with owner and review date.
- A re-test report after fixes.

## Quality checklist

- [ ] Every remote has an explicit validation block.
- [ ] No server logic reads client-set attributes or values as authority.
- [ ] Damage/heal/currency changes are server-computed only.
- [ ] Rate limits exist for every high-frequency remote.
- [ ] Trading/inventory operations are atomic and logged.
- [ ] Save data is validated and clamped on load.
- [ ] User text is filtered/escaped everywhere it is displayed.
- [ ] Critical findings have regression tests.

## Common failure modes

| Failure | Example | Fix |
| --- | --- | --- |
| Trusting payload price | `BuyItem:Fire("sword", 0)` | server catalog price |
| Trusting `Humanoid` | client sets `WalkSpeed = 200` | re-apply server values |
| Missing cooldown | fire 1000×/s | token bucket per player |
| Non-atomic trade | item duplicated on disconnect | lock + transaction |
| Load-time race | claim before data loads | gate remotes on `loaded` flag |
| Blind save | rollback after exploit rollback | versioned CAS writes |

## Verification requirements

- Re-run every confirmed exploit after the fix; server state must be unchanged.
- Run the regression suite; each Critical finding has a failing-then-passing test.
- Probe with two real clients, not a single-player test.
- Confirm server logs record rejected calls with enough context to diagnose abuse.
- Re-test after any remote, shop item or economy change ships.

## Ethics and scope

Only test places and accounts you own or are authorised to test. Never probe a
live game you do not own. Report findings privately; do not publish exploit steps
for a live game with players.

## References

- `../../../references/exploit-probe-checklist.md` — per-remote test matrix.
- `../../../references/threat-model-template.md`
- Imported: `roblox-networking` (server-authority contracts).
- `roblox-master-engineer` · `security-auditor` · `testing-and-debugging-engineer`.
