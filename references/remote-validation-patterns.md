# Remote Validation Patterns (Luau)

Every remote must answer: who is calling, is the shape valid, is it in range,
is it allowed right now, and is it rate-limited.

## Rate limiter (token bucket)

```lua
local Buckets = {}
local function allow(player, key, rate, burst)
    local now = os.clock()
    local b = Buckets[player] or {}
    Buckets[player] = b
    local state = b[key] or { tokens = burst, at = now }
    state.tokens = math.min(burst, state.tokens + (now - state.at) * rate)
    state.at = now
    if state.tokens < 1 then return false end
    state.tokens -= 1
    b[key] = state
    return true
end

game.Players.PlayerRemoving:Connect(function(p) Buckets[p] = nil end)
```

## Shape validators

```lua
local function isFinite(n)
    return typeof(n) == "number" and n == n and n ~= math.huge and n ~= -math.huge
end

local function isVector3(v)
    return typeof(v) == "Vector3"
        and isFinite(v.X) and isFinite(v.Y) and isFinite(v.Z)
end

local function isId(s, maxLen)
    return typeof(s) == "string" and #s > 0 and #s <= (maxLen or 64)
        and s:match("^[%w_%-]+$") ~= nil
end
```

## Guarded handler

```lua
local function guarded(name, rate, burst, handler)
    return function(player, ...)
        if not allow(player, name, rate, burst) then return end
        local ok, err = pcall(handler, player, ...)
        if not ok then warn(("remote %s failed: %s"):format(name, err)) end
    end
end
```

## Rules
- Resolve `Player.Character` and `Humanoid` inside the handler, every time.
- Reject `origin` farther than ~6 studs from the character's head.
- Compare directions with `direction.Magnitude > 1e-3` before `:Unit()`.
- Never accept `Instance` references from the client; look up server-side.
- Store prices/ownership server-side; accept only ids.
- Gate handlers on `Profile.loaded[player]` for data-dependent actions.
- Log rejected calls with player id and remote name (rate-limited log).
