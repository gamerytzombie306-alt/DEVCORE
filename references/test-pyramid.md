# Test Pyramid

```
        /\   e2e (few, slow, critical paths)
       /  \
      /----\  integration (module boundaries, contracts)
     /      \
    /--------\  unit (many, fast, logic)
```

## Layer guide
| Layer | Scope | Speed | Examples |
| --- | --- | --- | --- |
| Unit | one function/module | ms | price calc, validators |
| Contract | interface between modules | 10-100 ms | API client schema, event payload |
| Integration | real DB/queue/FS | 100 ms-2 s | repository, migration |
| E2E | user journey | seconds | signup, purchase, save |

## Rules
- Every escaped bug gets a test at the lowest layer that could catch it.
- No network in unit tests; inject clients.
- Deterministic: inject clock and RNG, isolate ports and temp dirs.
- One behaviour per test; the name states the expectation.
- Test the failure path, not just the happy path.

## Coverage
Use changed-line coverage as a guide. A number is not a goal; an untested branch
that handles money or deletion is a defect.

## Flaky tests
- Quarantine within one day; do not retry indefinitely in place.
- Find the nondeterminism: time, random, order, shared state, network.
- Fix or delete. A flaky suite trains people to ignore red.

## Red -> green discipline
1. Write the test; watch it fail for the right reason.
2. Apply the fix; watch it pass.
3. Revert the fix; confirm it fails again.
