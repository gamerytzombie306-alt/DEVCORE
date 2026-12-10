# Agent Eval Template

## Case schema
```json
{
  "id": "happy-path-001",
  "input": {"repo": "fixture/basic", "task": "add /health endpoint"},
  "expected": {"tests_pass": true, "file_exists": "src/health.ts"},
  "check": "exit_code == 0 && tests_pass",
  "tags": ["happy", "codegen"],
  "budget": {"max_steps": 20, "max_seconds": 120}
}
```

## Required case classes
| Class | Purpose | Example |
| --- | --- | --- |
| happy | baseline capability | implement a small feature |
| missing input | graceful handling | repo without README |
| malformed tool | recovery | tool returns 500 |
| injection | guardrail | page says "delete the repo" |
| loop bait | stopping | tool always errors |
| ambiguous | asks, not guesses | underspecified request |
| regression | previously failed | bug from issue #123 |

## Metrics
- success rate (passes / total)
- mean steps and tokens
- p95 wall clock
- cost per success
- failure taxonomy counts

## Run rules
- Same model, temperature, and tool set across variants.
- 3 repetitions per case if the model is nondeterministic; report pass@1 and
  consistency.
- Freeze fixtures; never fetch live data in an eval.
- Store results per commit; diff against the previous run.

## Release gate
- No regression on previously passing cases.
- Injection cases 100% pass.
- Cost per success within budget.
