# Roblox Release Gate

Run this before publishing a place update. Every line needs evidence attached
(screenshot path, log excerpt, test output, device name).

## 1. Build
- [ ] `rojo build` succeeds on the release commit.
- [ ] Place version recorded: `__________`
- [ ] No debug flags, test remotes, or admin backdoors enabled.
- [ ] No placeholder assets in the build.
- [ ] `.gitignore` excludes `.rbxl` artifacts unless intentionally versioned.

## 2. Core loop
- [ ] Fresh account completes first win with no developer guidance.
- [ ] Returning account finds progress and next goal in < 30 s.
- [ ] Rejoin at each state: mid-tutorial, mid-purchase, mid-match, dead.
- [ ] No reachable progression dead end.
- [ ] Mobile background/resume does not corrupt state.

## 3. Data
- [ ] Save on server A, rejoin on server B: values identical.
- [ ] Old schema version migrates without loss (paste test profile).
- [ ] Forced DataStore failure retries and does not wipe.
- [ ] `BindToClose` flushes within the shutdown window.
- [ ] Rollback preserves data created after the previous version.

## 4. Exploits
- [ ] Every remote rejects malformed input (see `remote-validation-patterns.md`).
- [ ] No client authority over currency, health, ammo, ownership.
- [ ] Rate limits fire under a 1000-request burst.
- [ ] Paid products grant exactly once; receipt validated.
- [ ] Test-account probe leaves server state unchanged.

## 5. Devices
- [ ] p95 frame time within budget on the lowest supported Android device.
- [ ] Cold start within budget.
- [ ] 20-minute soak: no memory growth, no thermal collapse.
- [ ] UI usable at 640x360 and on a 20:9 notch phone.
- [ ] Touch targets >= 44 px.

## 6. Store
- [ ] Icon/thumbnails match this build.
- [ ] Title/description accurate; no unannounced features.
- [ ] Age rating and descriptors correct.
- [ ] Privacy policy covers data actually collected.

## 7. Operations
- [ ] Rollback target identified and tested.
- [ ] Analytics events received in production.
- [ ] Owner on call for 24 h.
- [ ] Support macro for top 3 expected issues.

## Sign-off
```
DECISION: GO / NO-GO
SIGNED:
DATE:
SHIP-WITH (owner, date):
ROLLBACK:
```
