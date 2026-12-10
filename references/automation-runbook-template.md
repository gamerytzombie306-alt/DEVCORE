# Automation Runbook: <name>

- Owner:
- Schedule / trigger:
- Runtime:
- Secrets used (names only):
- Data written:

## What it does
1.
2.
3.

## Manual run
```bash
<exact command>
```

## Pause / disable
```bash
<exact command or toggle>
```

## Health
- Heartbeat: last successful run visible at `<location>`
- Alert if no success within `2x interval`
- Alert channel:

## Common failures
| Symptom | Cause | Fix |
| --- | --- | --- |
| 401 | token expired | rotate `<SECRET_NAME>` |
| 429 | rate limit | reduce concurrency, check backoff |
| partial run | upstream timeout | resume from checkpoint |

## Recovery
1. Check the last successful checkpoint.
2. Re-run in dry-run mode.
3. Re-run for real; confirm no duplicates.

## Change log
| Date | Change | By |
| --- | --- | --- |
