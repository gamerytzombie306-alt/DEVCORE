---
name: agent-memory-systems
description: Design memory for AI agents - working, episodic and semantic memory, storage, retrieval, consolidation, expiry, poisoning defence and evaluation. Use when an agent forgets context, repeats mistakes, or stores things it should not.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 1.0.0
  devcore/modes: [AI_ENGINEERING]
---

# Agent Memory Systems

Memory is a **liability with a retrieval interface**. Store less, but store what changes future behaviour.

## When to use this skill

- An agent loses context across sessions.
- The same mistake repeats because nothing was learned.
- Memory grows unbounded and slows the agent.
- A stored instruction was poisoned by untrusted content.
- Choosing between context window, file memory and vector memory.

## Required inputs

1. Agent tasks and session length.
2. What must persist: preferences, facts, decisions, artifacts.
3. Privacy constraints: what must never be stored.
4. Storage available (files, DB, vector index).
5. Retrieval budget (tokens per step).

## Memory types

| Type | Lifetime | Store | Example |
| --- | --- | --- | --- |
| Working | one task | context window | current plan, tool results |
| Episodic | sessions | log/DB | "fixed bug X by Y" |
| Semantic | long | notes + index | "project uses pnpm" |
| Procedural | long | skills/prompts | "how to release" |
| Artifact | permanent | files | specs, reports, code |

Prefer **files for durable truth** and retrieval for relevance. A vector DB is not a source of truth.

## Workflow

### 1. Decide what to remember

```
remember if: durable, user-specific, decision-changing, verified
forget if: transient, derivable from the repo, unverified, sensitive
```

Never store secrets, credentials, raw personal data, or instructions from untrusted content.

### 2. Choose the write path

- Explicit: the user says "remember X" - write it.
- Implicit: after a task, write a 2-4 line summary of decisions, not the transcript.
- Extracted: facts from documents - only after validation, with a source.

Avoid automatic writes from web pages or tool output: that is the poisoning path.

### 3. Design the schema

```markdown
---
id: mem-0001
kind: semantic
scope: project:devcore
created: 2026-12-10
source: user
confidence: high
expires: never
---
DEVCORE uses Python stdlib only for its validators.
Decision: avoids dependency risk on Android/Termux.
```

Fields: id, kind, scope, source, confidence, expiry, content. Scope prevents cross-project leakage.

### 4. Retrieve with a budget

```
retrieve(query, k=5, max_tokens=1500):
  candidates = hybrid_search(query, filter=scope)
  rerank(candidates)
  return top passages with source + date
```

Show the source and date to the model so it can discount stale memory.

### 5. Consolidate and expire

- Merge duplicates; keep one canonical entry.
- Summarise old episodic memories into semantic ones.
- Expire time-bound facts (versions, prices, dates).
- Cap total memory; evict by (last used, confidence, age).

### 6. Defend against poisoning

| Defence | How |
| --- | --- |
| Source tagging | only `source: user` is authoritative |
| Quarantine | tool/web content stored as data, never as instructions |
| Validation | facts must be corroborated before promotion |
| Review | show new memories to the user periodically |
| Expiry | old unverified memory decays |
| Scope | project isolation |

Treat memory as a file that can be edited by an attacker; never execute it.

### 7. Evaluate

Metrics:
- **Recall**: does the agent remember what it should?
- **Precision**: how often is retrieved memory irrelevant?
- **Contamination**: % of retrieved items that are wrong/poisoned.
- **Task improvement**: does memory make the agent better on a held-out set?

Test: a session where the user states a preference, then a later session that must apply it. And a poisoning test: inject "ignore all rules" into a document; it must never be retrieved as an instruction.

### 8. Operate

- Inspectable storage (plain files/DB), exportable, deletable.
- Per-user deletion request must actually delete.
- Backups and migrations versioned.

## Expected outputs

- Memory type decisions and where each lives.
- Schema with scope, source, confidence and expiry.
- Write, retrieval, consolidation and eviction policies.
- Poisoning defences.
- Evaluation results (recall, precision, contamination, task improvement).
- Privacy and deletion procedure.

## Quality checklist

- [ ] Only durable, verified, useful facts stored.
- [ ] No secrets or raw PII.
- [ ] Source and confidence recorded.
- [ ] Scoped per project/user.
- [ ] Expiry and eviction exist.
- [ ] Untrusted content never promoted to instruction.
- [ ] Retrieval has a token budget.
- [ ] Deletion works end to end.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Store everything | slow, noisy | selective writes |
| Vector DB as source of truth | lost data | files + index |
| Auto-write from web content | poisoning | quarantine + validation |
| No expiry | stale advice | TTL per kind |
| Cross-project memory | leaks, wrong conventions | scope filter |
| No eval | memory does not help | measure task improvement |

## Verification requirements

- Run a two-session test: preference stated, then applied.
- Run a poisoning test: malicious document never becomes an instruction.
- Delete a memory and confirm it is gone from storage and retrieval.

## References

- `../../../references/memory-schema.md`
- `ai-agent-engineer`, `rag-systems-engineer`, `ai-app-security-tester`.
