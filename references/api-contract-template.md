# API Contract: <provider>

## Basics
| Field | Value |
| --- | --- |
| Base URL | |
| API version (pinned) | |
| Auth | |
| Content type | |
| Pagination | |
| Rate limit | |
| Idempotency | |
| Docs URL + accessed | |

## Endpoints used
| Method | Path | Purpose | Timeout | Retry | Idempotent |
| --- | --- | --- | --- | --- | --- |

## Error model
| Status | Meaning | Retry? | Handling |
| --- | --- | --- | --- |
| 400 | validation | no | quarantine payload |
| 401/403 | auth | no | alert owner |
| 404 | gone | no | mark skipped |
| 409 | conflict | maybe | re-read then retry |
| 429 | rate limited | yes | honour Retry-After |
| 5xx | provider | yes | backoff + jitter |

## Webhooks
| Field | Value |
| --- | --- |
| Signature header | |
| Algorithm | |
| Raw body required | yes |
| Replay window | |
| Delivery guarantee | at-least-once |
| Dedupe key | event id |

## Data handling
- Sent: 
- Never sent: 
- Retention: 

## Contract tests
- [ ] Recorded fixture for each endpoint.
- [ ] Schema validation on responses.
- [ ] Failure-mode tests: 401, 403, 404, 429, 500, timeout, malformed body.
- [ ] Forged webhook rejected.
