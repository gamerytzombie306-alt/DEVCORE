# Release Gate Record

- Release candidate:
- Version / place id:
- Date:
- Owner:
- Rollback target:

## Gate results

| Gate | Item | Result | Evidence |
| --- | --- | --- | --- |
| Build | CI green | | |
| Build | version matches | | |
| Build | no debug flags | | |
| Core loop | fresh account first win | | |
| Core loop | returning player path | | |
| Data | save/rejoin across servers | | |
| Data | schema migration | | |
| Data | forced save failure | | |
| Security | remote probes | | |
| Security | no client authority | | |
| Security | rate limits | | |
| Perf | p95 frame time (device) | | |
| Perf | cold start | | |
| Perf | 20-min soak | | |
| UI | 640x360 legibility | | |
| Store | assets match build | | |
| Store | rating/privacy accurate | | |
| Ops | rollback tested | | |
| Ops | analytics received | | |
| Ops | on-call named | | |

Result values: PASS / FAIL / N/A / BLOCKED.

## Ship-with items

| Item | Owner | Date |
| --- | --- | --- |

## Decision

```
DECISION: GO | NO-GO
SIGNED:
DATE:
ROLLBACK:
```

## Post-release (24 h)

| Metric | Baseline | Observed | Status |
| --- | --- | --- | --- |
| crash rate | | | |
| join failures | | | |
| save errors | | | |
| purchase errors | | | |
| p95 frame time | | | |
