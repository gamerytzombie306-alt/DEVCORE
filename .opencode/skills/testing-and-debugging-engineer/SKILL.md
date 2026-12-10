---
name: testing-and-debugging-engineer
description: Find and fix defects systematically — reproduce, isolate, root-cause, fix, and prove with a regression test. Use for failing tests, flaky behaviour, production bugs, or when a fix "seems to work" without evidence.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: engineering
  devcore/version: 1.0.0
---

# Testing and Debugging Engineer

**No fix without a root cause. No claim without a failing-then-passing test.**

## When to use this skill

- A bug report, failing test, or intermittent failure.
- A fix was applied and the bug returned.
- Tests pass locally but fail in CI.
- Designing a test strategy for a new module.
- A performance or memory issue needs isolation.

## Required inputs

1. The failing behaviour, with exact steps and environment.
2. The expected behaviour and its source (spec, ticket, user report).
3. Logs, stack traces, inputs, and a reproducible seed if available.
4. The smallest runnable unit of the system.
5. Access to a test environment that mirrors production.

## The iron law

```
REPRODUCE → ISOLATE → EXPLAIN → FIX → PROVE
```

Skipping "explain" produces fixes that move the bug.

## Workflow

### 1. Reproduce deterministically

- Capture environment: OS, version, flags, data, time, locale, network.
- Reduce to the smallest input that still fails.
- If intermittent: log the seed, timestamps, and concurrency; run in a loop
  (100–1000×) until it fails on demand.
- Confirm the failure is the *same* failure each time (same stack, same wrong value).

If you cannot reproduce, you are debugging the report, not the bug.

### 2. Isolate

Bisect in four directions:

| Direction | Method |
| --- | --- |
| Code | `git bisect` between known-good and known-bad |
| Input | delta-debug: remove half the input, keep failing |
| Layer | replace each dependency with a stub until it passes |
| Time | disable async/concurrency; run serially |

Write the isolation result as a sentence: "Fails when X is called twice before Y
commits."

### 3. Build a causal explanation

State the mechanism, not the symptom:

- Bad: "the save is broken".
- Good: "`save()` fires on `PlayerRemoving` after the profile is released, so
  `UpdateAsync` writes a stale snapshot over the newer one."

Verify the explanation predicts something you can test: if true, disabling the
race should make the bug vanish; re-enabling should bring it back.

### 4. Fix the cause

- Fix at the layer that owns the invariant.
- Add an assertion/guard where the invariant is violated early.
- Do not add a retry to mask a race you have not explained.
- Keep the fix minimal; separate refactors into another commit.

### 5. Prove with a regression test

```
1. Write the test → it must FAIL for the expected reason.
2. Apply the fix → it must PASS.
3. Revert the fix → it must FAIL again.
```

If step 1 passes, the test does not cover the bug.

### 6. Test strategy by layer

| Layer | Test type | Speed | Confidence |
| --- | --- | --- | --- |
| Pure logic | unit | ms | high for logic |
| Module boundary | integration | 100 ms | contracts |
| Service | end-to-end | seconds | real behaviour |
| UI | smoke + critical paths | seconds | user-visible |

Pyramid, not ice-cream cone: many unit, some integration, few e2e. Every bug that
escaped gets a test at the lowest layer that could have caught it.

### 7. Flaky tests

- Quarantine immediately; do not retry-in-place forever.
- Find the source of nondeterminism: time, random, network, order, shared state.
- Inject a clock and a seeded RNG; isolate filesystem and ports.
- A flaky test is a bug in the test or the code under test — fix it or delete it.

### 8. Production debugging

- Correlate with request ids / player ids; do not reproduce on live users.
- Compare a failing trace to a passing one; diff the inputs and timings.
- Check the last deploy first (`git log --since`).
- Capture state before restart; logs must survive the process.
- Roll back first if user impact is ongoing, then diagnose.

## Expected outputs

- A reproduction command/seed.
- An isolation statement and the causal mechanism.
- A minimal fix with the invariant it restores.
- A regression test that fails without the fix.
- A note on why it escaped and which test layer now covers it.

## Quality checklist

- [ ] Failure reproduced on demand.
- [ ] Root cause stated as a mechanism.
- [ ] Fix is at the owning layer, not the symptom site.
- [ ] Regression test fails before, passes after.
- [ ] No unrelated changes bundled in the fix.
- [ ] Flaky tests quarantined or explained.
- [ ] Logs/assertions added where the invariant was violated.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Symptom patching | bug returns elsewhere | find mechanism |
| Shotgun changes | cannot tell what fixed it | one change at a time |
| Test written after fix | never saw it fail | red → green |
| Retry masks race | intermittent data loss | explain the race |
| Debugging in prod | harm to users | reproduce locally |
| Ignoring environment | "works on my machine" | pin versions |

## Verification requirements

- Show the failing run output, then the passing run output.
- Confirm the regression test fails on the parent commit.
- Re-run the full suite; no new failures.
- For concurrency bugs, run the test 100× in CI.

## References

- Imported: `systematic-debugging`, `verification-before-completion`.
- `../../../references/test-pyramid.md`
- `release-verifier` · `security-auditor` · `api-integration-engineer`.
