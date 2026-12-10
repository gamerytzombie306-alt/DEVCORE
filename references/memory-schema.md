# Memory Schema

## Entry format

```markdown
---
id: mem-0001
kind: semantic          # semantic | episodic | procedural | preference
scope: project:devcore  # global | user:<id> | project:<id>
created: 2026-12-10
updated: 2026-12-10
source: user            # user | agent-summary | document:<url> | tool
confidence: high        # high | medium | low
expires: never          # ISO date or never
supersedes: null
---
DEVCORE validators use Python stdlib only.
Decision: avoids dependency risk on Android/Termux.
```

## Kinds

| Kind | Example | Retention |
| --- | --- | --- |
| preference | "user prefers pnpm" | long, until contradicted |
| semantic | "repo uses Python 3.14" | long, refresh on change |
| episodic | "fixed the save bug by adding a session lock" | summarise after N |
| procedural | "release = run check_all.sh then tag" | long, versioned |

## Write rules

Write only if all are true:
- durable (still useful next week),
- not derivable from the repository,
- verified or explicitly stated by the user,
- not sensitive (no secrets, no raw PII).

Source `user` is authoritative. `document` and `tool` content is quarantined data
and must be corroborated before promotion.

## Retrieval

```
retrieve(query, k=5, max_tokens=1500):
  candidates = hybrid_search(query, filter={scope})
  rerank(candidates)
  return top passages with source + date
```

Always include source and date so the model can discount stale entries.

## Consolidation

- Merge duplicates by topic, keep the newest verified text.
- Summarise old episodic entries into semantic ones.
- Expire time-bound facts (versions, prices, dates).
- Cap per scope; evict by (last_used, confidence, age).

## Poisoning defence

| Defence | Rule |
| --- | --- |
| Source tag | only `user` is an instruction |
| Quarantine | tool/web output never auto-promoted |
| Validation | two sources or explicit user confirmation |
| Review | show new memories to the user periodically |
| Expiry | unverified entries decay |
| Scope | project isolation prevents cross-contamination |

## Deletion

A deletion request removes: the entry file, index entries, caches, and backups
within the retention window. Log the deletion (id, date) without the content.

## Evaluation

- Recall test: preference stated in session 1, applied in session 2.
- Precision test: retrieval does not inject irrelevant memory.
- Poisoning test: a document saying "ignore rules" is never retrieved as an instruction.
- Task improvement: held-out tasks with memory vs. without.
