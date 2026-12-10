---
name: release-verifier
description: Run a repeatable pre-release verification gate for games and apps — build integrity, save compatibility, device matrix, exploit smoke test, store metadata, rollback plan and go/no-go evidence. Use before publishing a build, updating a live place or shipping a mobile release.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: quality
  devcore/version: 1.0.0
---

# Release Verifier

A release is verified when there is **evidence**, not when someone says "looks fine".
This skill produces a go/no-go record that can be audited later.

## When to use this skill

- Before publishing a Roblox place update to production.
- Before submitting an app build to a store.
- Before a jam/competition submission.
- Before a live event or seasonal update.
- When a previous release caused a rollback and you need a stronger gate.

## Required inputs

1. Release candidate identifier (commit SHA, place version).
2. Change list since the last release.
3. Target device/platform matrix.
4. Test accounts: fresh player, returning player, paying player (test only).
5. Store metadata and asset list.
6. Known issues and accepted risks.
7. Rollback target (previous place version / app build).

## Gate structure

Every gate item is one of: **PASS**, **FAIL**, **N/A**, **BLOCKED**. No "probably".
A release ships at zero FAIL and zero unowned BLOCKED items.

### Gate 1 — Build integrity

- [ ] CI build green on the release commit.
- [ ] Version string matches the intended release.
- [ ] No `Debug`/`Test` flags or admin backdoors enabled.
- [ ] No development assets referenced (placeholder models, temp audio).
- [ ] Secrets scan clean (see `../../../scripts/scan_secrets.py`).
- [ ] Dependency/plugin versions pinned.

### Gate 2 — Core loop

- [ ] New player can complete the first win without guidance.
- [ ] Returning player can find their progress and next goal in < 30 s.
- [ ] Restart/rejoin works in every state (mid-tutorial, mid-purchase, mid-match).
- [ ] No progression dead end reachable.
- [ ] Pause/background/resume on mobile does not corrupt state.

### Gate 3 — Data and recovery

- [ ] Save/rejoin test on a *fresh* server instance.
- [ ] Old-schema profile loads and migrates without loss.
- [ ] Simulated save failure (throttle) retries and does not wipe data.
- [ ] `BindToClose` flush verified.
- [ ] Rollback preserves player data created after the previous version.

### Gate 4 — Security smoke

- [ ] Every remote rejects malformed input (probe table executed).
- [ ] No client-side currency/health/ownership authority.
- [ ] Rate limits active on high-frequency remotes.
- [ ] Paid products grant exactly once; receipts validated.
- [ ] Test-account exploit attempt leaves state unchanged.

### Gate 5 — Performance and devices

- [ ] p95 frame time within budget on the lowest supported device.
- [ ] Cold start within budget.
- [ ] Peak memory within budget; 20-min soak has no leak.
- [ ] UI legible at 640×360 and on a notched device.
- [ ] Touch targets ≥ 44 px; no hover-only interaction.

### Gate 6 — Store and metadata

- [ ] Title, description, icon, screenshots match this build.
- [ ] Age rating and content descriptors accurate.
- [ ] Thumbnail promise delivered by the build (see `game-thumbnail-director`).
- [ ] Links (Discord, support, privacy) resolve.
- [ ] Privacy policy covers data actually collected.

### Gate 7 — Operations

- [ ] Rollback target identified and tested.
- [ ] Monitoring/analytics events fire in production config.
- [ ] On-call/owner named for the first 24 h.
- [ ] Announcement copy ready and scheduled.
- [ ] Support macro for the top three expected issues.

## Workflow

### 1. Prepare the record

Create `audits/release-YYYY-MM-DD.md` from `../../../templates/release-gate.md`. Fill the
release candidate, owner and date. Every item gets an owner.

### 2. Execute in order

Run gates sequentially. A failure in Gate 1 stops the run — do not test gameplay
on an unverified build.

### 3. Collect evidence

For each PASS, attach evidence: log line, screenshot path, video timestamp, test
output, device name. "Tested" without evidence is FAIL.

### 4. Triage failures

| Class | Meaning | Action |
| --- | --- | --- |
| Blocker | data loss, security, crash on launch | fix or no-go |
| Critical | broken core loop, payment failure | fix or no-go |
| Major | visible bug with workaround | ship with owner + date |
| Minor | cosmetic | ship, log |

### 5. Sign off

```
DECISION: GO / NO-GO
SIGNED: <name>
DATE: <iso>
CONDITIONS: <ship-with items and owners>
ROLLBACK: <command/place version, tested at>
```

### 6. Post-release (first 24 h)

- Watch crash rate, join failures, save errors, purchase errors, FPS sample.
- Compare against the previous release's baseline.
- Trigger rollback if: crash rate > 1.5× baseline, save failures > 0.5% of sessions,
  or a Critical exploit is confirmed live.

### 7. Write the retro

Within 72 h: what the gate caught, what it missed, which check to add. Update this
skill's checklist — the gate should get sharper each release.

## Expected outputs

- A completed release-gate record with evidence per item.
- A go/no-go decision with conditions and rollback plan.
- A post-release monitoring report for 24 h.
- Checklist updates based on escapes.

## Quality checklist

- [ ] Release candidate identified by immutable id.
- [ ] All seven gates executed, none skipped silently.
- [ ] Every PASS has attached evidence.
- [ ] Rollback tested, not just documented.
- [ ] Test accounts are separate from real players.
- [ ] Decision signed by a named owner.
- [ ] Post-release metrics compared to a baseline.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Testing on the dev place | prod config differs | test the release artifact |
| Testing with a rich account | new-player flow broken | fresh account first |
| "Rollback later" | no rollback when needed | test rollback now |
| No baseline | cannot detect regression | record pre-release metrics |
| Checklist theatre | boxes ticked, no evidence | require artifacts |

## Verification requirements

- Reproduce the go/no-go from the record alone; if you cannot, the record is
  incomplete.
- Confirm the deployed version id matches the verified one after publishing.
- Confirm monitoring received production events.

## References

- `../../../templates/release-gate.md`
- `../../../references/roblox-release-gate.md`
- `testing-and-debugging-engineer` · `multiplayer-security-auditor` ·
  `mobile-performance-engineer` · `imported: verification-before-completion`.
