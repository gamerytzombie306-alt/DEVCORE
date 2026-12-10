---
name: sigma-deep-research
description: Investigate a topic across multiple sources, follow references, compare contradictions, extract evidence and produce a cited research report without inventing references.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Deep Research

Use when you need reliable answers to technical questions, competitor analysis, technology comparisons, or any investigation where fabricated references are unacceptable.

## When to use this skill

- "How does X compare to Y?" with evidence
- "What are the current best practices for Z?"
- "Find the licensing terms for this library"
- "Investigate why this approach failed"
- Any question where a hallucinated answer would be harmful

Do not use it for facts you already know or trivial lookups.

## Prerequisites

- SIGMA runtime (`python3 -m sigma`)
- Network access (outbound HTTP)
- At least one search provider configured (web search tool)
- Optional: browser tool for deep page inspection

## Workflow

1. **Define the question precisely.** Write it as a falsifiable research question.
   - Bad: "Tell me about vector databases"
   - Good: "Compare Pinecone, Weaviate and Qdrant on: licence, self-hosting, multi-tenancy, filter performance at 10M vectors, and pricing for 1M vectors/month"

2. **Search broadly first.** Use at least 3 independent sources per claim.
   - Official documentation
   - Maintained GitHub repositories
   - Peer-reviewed papers or reputable technical blogs
   - Vendor pages (labelled as such)

3. **Follow references.** If a source cites another, open the primary source.

4. **Compare contradictions.** When sources disagree, report both positions with citations.

5. **Extract evidence.** For each claim, record:
   - Source URL
   - Exact quote or location
   - Date accessed
   - Confidence (measured / vendor-claim / assumed)

6. **Produce the report.** Structure:
   ```
   # Research Report: <question>
   Date: <ISO8601>
   Sources: <count>
   
   ## Executive Summary
   <2-3 sentences>
   
   ## Findings
   ### <Sub-question 1>
   - Claim: ...
   - Evidence: [source](url) — "quote"
   - Confidence: measured|vendor|assumed
   
   ### <Sub-question 2>
   ...
   
   ## Contradictions
   - Source A says X [url]
   - Source B says Y [url]
   
   ## Gaps
   - What could not be verified
   - What needs primary testing
   
   ## Artifacts
   - Saved to memory (layer: knowledge)
   - Evidence IDs for verification
   ```

7. **Save to memory.** `sigma memory put --layer knowledge --key "research:<topic>" --content "<report>" --tags "research,<topic>"`

## Rules

- **Never invent a reference.** If you cannot find a source, say "not found".
- **Distinguish vendor claims from measurements.** "Vendor claims 10K QPS" ≠ "Benchmarked at 10K QPS".
- **Label outdated information.** Note the publication date; flag anything >18 months for fast-moving fields.
- **Preserve source URLs.** Do not rely on search snippets alone.
- **Separate facts from assumptions.** Every assumption must be explicit.

## Failure modes

| Symptom | Cause | Action |
|---------|-------|--------|
| Single source for a claim | Narrow search | Broaden query, try different terms |
| Contradictory vendor pages | Marketing vs docs | Prioritise docs, GitHub issues, benchmarks |
| "Not found" for everything | Wrong terminology | Try synonyms, acronyms, related terms |
| Report feels thin | Stopped too early | Require minimum 3 sources per major claim |

## Verification

- Every claim in the report has a source URL or is labelled "assumption"
- Contradictions are reported, not resolved arbitrarily
- The report is saved to memory with evidence IDs
- `sigma verify report` shows the capability as `automated-tested` or higher

## Integration with SIGMA Runtime

```bash
# Plan a research objective
sigma plan "Compare vector databases for 10M vector workload" --executor model

# Run with researcher agent (automatically assigned)
sigma run "Compare vector databases for 10M vector workload" --executor model

# The orchestrator assigns the 'researcher' role which uses this skill's methodology
```