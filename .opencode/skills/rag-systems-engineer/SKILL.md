---
name: rag-systems-engineer
description: Build and evaluate retrieval-augmented generation systems - ingestion, chunking, embeddings, hybrid search, reranking, grounding, citations and failure analysis. Use when building a knowledge assistant, when RAG answers are wrong or hallucinated, or when retrieval quality must be measured.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 1.0.0
  devcore/modes: [AI_ENGINEERING]
---

# RAG Systems Engineer

Most "the model hallucinates" complaints are **retrieval failures**. Fix retrieval before prompting.

## When to use this skill

- Building a document Q&A or agent knowledge base.
- Answers cite the wrong document, or miss an obvious one.
- Chunking, embedding or reranking decisions need evidence.
- Measuring and improving answer quality over time.
- Permissioned retrieval (per-user documents) is required.

## Required inputs

1. Corpus: size, formats, languages, update cadence, access control.
2. Query distribution: 20-50 real questions (not invented ones).
3. Ground-truth: for each question, the document(s) that answer it.
4. Latency and cost budget.
5. Privacy constraints (what may leave the machine).

## Pipeline

```
ingest -> parse -> clean -> chunk -> embed -> index
query -> rewrite? -> retrieve (dense+sparse) -> rerank -> assemble -> generate -> cite
                                                                     |
                                                          evaluate <-
```

## Workflow

### 1. Build the evaluation set first

```json
[{"q": "...", "relevant": ["doc-12#sec-3"], "answer_must_include": ["..."]}]
```

Without it you cannot tell whether a change helped. 20-50 items is enough to start.

### 2. Ingest cleanly

- Parse structure (headings, tables, code), not just text.
- Keep metadata: source, section, url, date, ACL.
- Deduplicate near-identical documents.
- Preserve tables as tables or serialised rows - naive text extraction destroys them.

### 3. Chunk deliberately

| Strategy | Use when |
| --- | --- |
| Fixed 300-800 tokens, 10-20% overlap | homogeneous prose |
| Heading-aware / recursive | docs with structure |
| Semantic | long narrative with topic shifts |
| Per-record (row, function) | tables, code |

Measure: chunk size vs retrieval hit rate on the eval set. One size rarely fits all formats.

### 4. Retrieve with hybrid search

Dense (embedding) + sparse (BM25) captures semantic and exact-term matches.
Fuse with reciprocal rank fusion:

```
score = Σ 1 / (k + rank_i)   # k ≈ 60
```

Then rerank the top 20-50 with a cross-encoder or an LLM reranker, keep the top 5-8.

### 5. Assemble the context

- Number the passages `[1] ... [n]`.
- Put instructions before and after the context.
- Include the source and date per passage.
- Truncate by relevance, not by order.
- Never paste the whole corpus "just in case".

### 6. Generate with citations

Require the model to cite `[n]` and to say "not found in the provided sources" when unsupported.
Validate citations: every `[n]` must exist, and the claim must be supported by that passage (spot-check).

### 7. Evaluate at each stage

| Metric | Measures | How |
| --- | --- | --- |
| Recall@k | did retrieval find it? | relevant doc in top k |
| MRR / nDCG | ranking quality | rank of the first relevant |
| Context precision | how much noise? | relevant / retrieved |
| Faithfulness | answer supported by context? | LLM judge + human spot check |
| Answer relevance | answers the question? | human or judge |
| Citation accuracy | cites the right passage? | verify per claim |
| Latency / cost | usable? | p50/p95, tokens |

Track recall@k **before** tuning generation. If recall@5 is 60%, no prompt fixes it.

### 8. Debug failures by stage

| Symptom | Likely stage | Fix |
| --- | --- | --- |
| Right doc never retrieved | chunking/embedding | better chunks, hybrid, query rewrite |
| Retrieved but not used | context assembly | move it earlier, fewer passages |
| Used but misquoted | generation | stricter instructions, citation check |
| Wrong doc dominates | ranking | rerank, dedupe, metadata filters |
| Good for one user, bad for another | ACL leakage | filter by permission at query time |

### 9. Handle updates and permissions

- Incremental indexing by document id + hash; delete removed docs.
- ACL filters applied **inside** the retrieval query, never after generation.
- Version the index; a re-embed is a migration.
- Cache embeddings for unchanged chunks.

## Expected outputs

- Eval set with ground truth.
- Ingestion/chunking configuration with rationale.
- Hybrid retrieval + rerank pipeline.
- Per-stage metrics table (recall, precision, faithfulness, citation).
- Failure analysis by stage.
- Permission model and update procedure.

## Quality checklist

- [ ] Eval set built from real questions before tuning.
- [ ] Recall@k measured.
- [ ] Hybrid retrieval, not dense-only, unless evidence says otherwise.
- [ ] Reranker applied to a bounded candidate set.
- [ ] Citations validated.
- [ ] ACL enforced at retrieval.
- [ ] Incremental updates and deletions work.
- [ ] Latency and cost within budget.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Tuning the prompt first | no improvement | measure recall |
| Giant chunks | diluted context | 300-800 tokens, structure-aware |
| Dense-only retrieval | misses exact terms/IDs | add BM25 |
| No reranker | noisy top-k | cross-encoder |
| Filtering permissions after retrieval | data leak | filter in query |
| Eval set invented by the developer | optimistic | real user questions |

## Verification requirements

- Re-run the eval after every change; keep the previous score.
- Human-review 10% of answers for faithfulness.
- Pen-test ACL: user A cannot retrieve user B's documents.

## References

- `../../../references/rag-eval-template.md`
- `ai-evaluation-engineer`, `ai-agent-engineer`, `ai-app-security-tester`.
