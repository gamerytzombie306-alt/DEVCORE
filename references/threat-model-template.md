# Threat Model

## System
- Name / version:
- Owner:
- Date:
- Data classification: public / internal / PII / secret

## Assets
| Asset | Where | Why it matters |
| --- | --- | --- |
| player profile | DB | progress, purchases |
| session token | cookie | account takeover |
| payment receipt | API | fraud |

## Entry points and trust boundaries
| Entry | Boundary | Auth | Notes |
| --- | --- | --- | --- |
| POST /login | internet -> app | none | rate limited |
| RemoteEvent Buy | client -> server | session | untrusted payload |
| webhook | provider -> app | HMAC | replay window |

## STRIDE per boundary
| Threat | Scenario | Likelihood | Impact | Mitigation | Status |
| --- | --- | --- | --- | --- | --- |
| Spoofing | forged session cookie | low | high | signed, httpOnly | done |
| Tampering | client-sent price | high | high | server catalog | done |
| Repudiation | no audit log | med | med | log grants | open |
| Disclosure | stack traces in prod | med | med | generic errors | open |
| DoS | remote spam | high | med | token bucket | done |
| Elevation | role from client | low | high | server role table | done |

## Accepted risks
| Risk | Reason accepted | Owner | Review date |
| --- | --- | --- | --- |

## Out of scope
-
