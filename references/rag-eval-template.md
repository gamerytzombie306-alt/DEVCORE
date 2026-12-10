# RAG Evaluation Template

## Eval item
```json
{
  "id": "q-001",
  "q": "How do I configure session locking?",
  "relevant": ["doc-12#sec-3", "doc-44#faq-2"],
  "answer_must_include": ["UpdateAsync", "session id"],
  "answer_must_not": ["SetAsync only"],
  "notes": "from support ticket 1234"
}
```

## Metrics per run
| Metric | Definition | Target |
| --- | --- | --- |
| Recall@k | relevant chunk in top k | ≥ 0.85 |
| MRR | mean reciprocal rank of first relevant | ≥ 0.6 |
| Context precision | relevant / retrieved | ≥ 0.5 |
| Faithfulness | answer supported by context (0-1) | ≥ 0.9 |
| Answer relevance | answers the question (0-1) | ≥ 0.85 |
| Citation accuracy | cited passage supports claim | ≥ 0.9 |
| p95 latency | end to end | budget |
| Cost/query | tokens × price | budget |

## Results table
| Run | Config (chunk, k, rerank, model) | Recall@5 | Faithfulness | Citation | p95 | Cost |
| --- | --- | --- | --- | --- | --- | --- |

## Failure analysis
| Case | Stage (retrieve / assemble / generate) | Diagnosis | Fix |
| --- | --- | --- | --- |

## Rules
- Eval set from real questions, held out from tuning.
- Version the set; never edit after seeing results.
- Human-review 10% of answers.
- ACL test: user A cannot retrieve user B's documents.
