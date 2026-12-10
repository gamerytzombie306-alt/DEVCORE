---
name: software-architect
description: Design and review software architecture — module boundaries, data flow, state ownership, failure modes, ADRs and migration paths. Use when starting a system, splitting a monolith, choosing a stack, or untangling a codebase that changes too slowly.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: engineering
  devcore/version: 1.0.0
---

# Software Architect

Architecture is the set of decisions that are **expensive to reverse**. Everything
else is implementation detail; do not spend architecture time on it.

## When to use this skill

- Starting a new service, app or game backend.
- A change requires touching 10 files across 4 layers.
- Two teams keep breaking each other's code.
- Choosing between libraries, protocols or storage models.
- Documenting why the system looks the way it does.

## Required inputs

1. The problem statement and the top 3 user journeys.
2. Constraints: team size, deadline, platform, budget, compliance.
3. Current architecture diagram (if any) and known pain points.
4. Expected load: requests/s, data size, growth, peak concurrency.
5. Non-functional requirements: latency, availability, durability, privacy.

## Workflow

### 1. State the drivers

Write 3–5 architecture drivers as testable statements:

```
D1. A player must never lose saved progress on a crash. (durability)
D2. p95 API latency < 150 ms at 10k concurrent. (performance)
D3. A solo dev can deploy a fix in < 10 minutes. (operability)
D4. No PII leaves the EU. (compliance)
```

Every decision is justified against a driver or dropped.

### 2. Draw the boundary map

```
[client] --HTTPS--> [api] --SQL--> [db]
                      |
                      +--queue--> [worker] --S3--> [storage]
```

For each box: responsibility, owned state, public contract, scaling unit, failure
behaviour. If two boxes own the same state, merge or split them.

### 3. Choose state ownership

The most common architecture bug is **shared mutable state**. For each entity:

| Entity | Single writer | Readers | Consistency |
| --- | --- | --- | --- |
| player profile | profile service | all services via API | strong |
| leaderboard | cache/worker | read replicas | eventual (≤5 s) |
| inventory | inventory service | API | strong |

Rule: one service writes an entity; others request changes through it.

### 4. Pick the simplest viable shape

| Shape | Use when | Avoid when |
| --- | --- | --- |
| Modular monolith | < 5 devs, one deploy | independent scaling needed |
| Service per bounded context | clear domains, > 5 devs | team cannot operate it |
| Event-driven | async workflows, spikes | simple CRUD |
| Serverless | spiky, low ops | long-running, stateful |

Do not distribute a system you cannot operate. A monolith with clean modules
migrates later; microservices with unclear domains never do.

### 5. Design for failure

For every dependency: timeout, retry with backoff + jitter, circuit breaker,
fallback, and an idempotency key for writes. Write the failure table:

| Dependency | Timeout | Retry | Fallback | User sees |
| --- | --- | --- | --- | --- |
| DB | 2 s | 3× backoff | read cache | stale data banner |
| payment API | 10 s | idempotent 2× | queue for retry | "processing" |
| analytics | 1 s | drop | none | nothing |

### 6. Write ADRs

One file per irreversible decision, in `docs/adr/NNNN-title.md`:

```
# 4. Use Postgres for player profiles
Status: accepted (2026-12-10)
Context: need transactional writes, 10k concurrent, <5 ms p95
Decision: Postgres 17 with row-level session locking
Consequences: ops burden of a DB; cannot scale writes horizontally without sharding
Alternatives: DynamoDB (rejected: cross-item transactions), Redis (rejected: durability)
```

ADRs record *why*, so future engineers do not re-litigate from memory.

### 7. Design the migration

Never a big-bang rewrite. Use:

1. **Strangler**: route a slice of traffic to the new path.
2. **Dual write** with a reconciliation job, then switch reads.
3. **Expand/contract** for schema: add new, backfill, switch, remove old.
4. Each step independently deployable and reversible.

### 8. Review the result

Ask:
- Can a new engineer trace a request end to end in 10 minutes?
- Is there a single owner for each piece of state?
- What happens if each box dies? What does the user see?
- Which decision will hurt most in 12 months?
- What are we deliberately not building?

## Expected outputs

- Drivers list (3–5, testable).
- Boundary diagram with responsibilities and owned state.
- State ownership table.
- Failure table per dependency.
- ADRs for irreversible choices.
- Migration plan with reversible steps.
- Explicit non-goals.

## Quality checklist

- [ ] Every box has one responsibility and owns its state.
- [ ] No shared mutable database across services.
- [ ] Every external call has a timeout and a fallback.
- [ ] Writes are idempotent.
- [ ] The simplest viable shape was chosen and justified.
- [ ] Irreversible decisions have ADRs.
- [ ] Migration is incremental and reversible.
- [ ] Non-goals are written down.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Resume-driven design | tech nobody can operate | choose by drivers |
| Shared DB | hidden coupling | service owns data |
| No timeouts | cascading stalls | budgets per call |
| Big-bang rewrite | never ships | strangler pattern |
| Premature microservices | coordination cost | modular monolith |
| Architecture without ADRs | decisions relitigated | write ADRs |

## Verification requirements

- Walk one request through the diagram with a teammate; they must reach the same
  conclusion.
- Load-test the stated concurrency target, or mark it unverified.
- Confirm rollback for each migration step.
- Re-read ADRs after 3 months; update status if superseded.

## References

- `../../../references/adr-template.md`
- `../../../references/architecture-review-questions.md`
- `api-integration-engineer` · `testing-and-debugging-engineer` ·
  `security-auditor` · imported `performance-optimization`.
