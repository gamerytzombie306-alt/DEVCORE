---
name: sigma-advanced-debugging
description: Systematic root-cause analysis for failing tests, flaky behaviour, production bugs and regressions - reproduce, isolate, fix, prove with regression test.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Advanced Debugging

Use when something is broken and you need to find the actual cause, not just a workaround. This skill enforces the systematic debugging workflow from the testing-and-debugging-engineer and systematic-debugging skills.

## When to use this skill

- A test fails and you don't know why
- A bug reproduces intermittently (flaky)
- A regression appeared after a change
- Production error with unclear root cause
- "It works on my machine" situations

Do not use it for trivial typos or syntax errors the compiler catches.

## Prerequisites

- SIGMA runtime
- Access to the codebase and test suite
- Ability to run commands (tests, logs, inspect state)

## Workflow

### 1. Reproduce (Mandatory First Step)

```bash
# Run the exact failing command
# Capture: exit code, stdout, stderr, environment
# If intermittent: run in a loop until it fails
for i in {1..50}; do python -m pytest test_x.py -x; done
```

**Evidence required:** Command + output that shows the failure. A bug that cannot be reproduced cannot be fixed.

### 2. Isolate (Binary Search the Cause)

- **Time:** When did it start? `git bisect` or check CI history.
- **Code:** Which file/function? Comment out halves until failure stops.
- **Data:** What input triggers it? Minimise the test case.
- **Environment:** Does it need specific OS, version, config?

**Output:** A minimal reproduction case (ideally a new test).

### 3. Root-Cause Analysis

Use the **systematic-debugging** checklist:

- [ ] Check the error message *literally* (don't assume)
- [ ] Read the stack trace from bottom up
- [ ] Verify assumptions: "I think X is Y" → `print(X)` / `assert X == Y`
- [ ] Check recent changes in the suspected area
- [ ] Look for: race conditions, off-by-one, null/None, type mismatch, resource leak, cache stale, config drift

### 4. Fix (Minimal, Targeted)

- Change **one thing** at a time.
- The fix must address the root cause, not the symptom.
- If you don't understand why it works, it's not a fix.

### 5. Prove with Regression Test

```python
# Add a test that FAILS before the fix and PASSES after
def test_regression_issue_123():
    # Exact minimal case from isolation step
    assert previously_failing_case() == expected
```

**Run it:** `pytest test_regression_issue_123.py -v`

### 6. Verify No Regressions

```bash
# Full test suite
pytest -x --tb=short
# Or the project's test command
```

### 7. Record in Memory

```bash
sigma memory put --layer failure --key "bug:<id>" \
  --content "Root cause: <one sentence>. Fix: <one sentence>. Test: <test name>." \
  --tags "bug,regression,<component>"
```

## Rules

- **No fix without a failing test first.** If you can't write the test, you don't understand the bug.
- **No "should work" claims.** Only "test passes" counts.
- **Bisect, don't guess.** Use `git bisect`, binary search on code, minimal repro.
- **One change per commit.** Easier to revert, easier to review.
- **Flaky tests are bugs.** Fix the test or the code; never just re-run.

## Failure modes

| Symptom | Cause | Action |
|---------|-------|--------|
| "Fixed it" but no test | Guessing | Revert, write failing test first |
| Fix breaks something else | Too broad | Revert, isolate smaller change |
| Still fails after "fix" | Wrong root cause | Go back to isolation step |
| Intermittent failure | Race/environment | Add logging, run in loop, check timing |

## Verification

- A failing test exists that reproduces the issue
- The fix makes that test pass
- Full test suite passes
- The bug is recorded in memory (failure layer) with root cause and fix

## Integration with SIGMA Runtime

The `debugger` role in the orchestrator uses this methodology. When a task fails, the repair round creates a debugger task with the failure details.

```bash
# Debug a specific failure
sigma plan "Fix the flaky test in test_providers.py::test_rate_limit" --executor model
sigma run --resume <root_id>
```