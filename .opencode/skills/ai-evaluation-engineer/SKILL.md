---
name: ai-evaluation-engineer
description: Design trustworthy evaluations for LLM apps and agents - task sets, graders, rubrics, statistical significance, regression gates and failure taxonomies. Use before claiming a model or prompt is "better", or when an eval is gameable.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 1.0.0
  devcore/modes: [AI_ENGINEERING]
---

# AI Evaluation Engineer

An eval is a **measurement instrument**. If it is vague, gameable or unrepresentative, every decision downstream is noise.

## When to use this skill

- Comparing prompts, models, or agent versions.
- Setting a release gate for an AI feature.
- An eval reports 95% but users complain.
- Building a regression suite.
- Deciding whether an LLM judge can be trusted.

## Required inputs

1. The decision the eval will inform (ship? pick model A? change prompt?).
2. Representative task distribution, ideally from real usage.
3. Ground truth or a rubric with examples.
4. A budget for grading (human, model, or programmatic).
5. The harm model: what does a false pass cost vs a false fail?

## Workflow

### 1. Write the decision first

```
Decision: replace prompt v3 with v4 for customer-support replies.
Pass if: quality >= v3 on the eval AND cost <= v3 AND no safety regression.
```

An eval without a decision becomes a vanity dashboard.

### 2. Build the task set

- Sample from real inputs, stratified by type and difficulty.
- Include edge cases: empty input, huge input, ambiguous request, adversarial input.
- 30-100 tasks to start; grow the set with every production failure.
- Hold out a portion that nobody tunes against.
- Version the dataset; never edit a case after seeing results (add a new one).

### 3. Choose the grader per task

| Grader | Use when | Risk |
| --- | --- | --- |
| Exact match | deterministic answer | brittle to format |
| Programmatic check | code runs, JSON valid, tests pass | needs harness |
| Rubric (human) | subjective quality | expensive, noisy |
| LLM judge | scalable subjective | bias, drift |
| Pairwise preference | A vs B | position bias |

Mix: programmatic where possible, human for the anchor set, LLM judge for scale.

### 4. Make the LLM judge trustworthy

- Give it the rubric and 2-3 graded examples.
- Ask for a structured verdict + reason, not a score alone.
- Calibrate against 30+ human labels; report agreement (e.g. Cohen's kappa).
- Randomise order for pairwise; include a position-bias check.
- Re-run the judge on a fixed sample when changing the judge prompt.
- Judges are models too: they can be injected by the content they grade.
  Delimit the content and ignore instructions inside it.

### 5. Control variance

- `temperature=0` where possible; otherwise run n=3-5 and report mean and spread.
- Same model version, tool set and context length across arms.
- Fixed seeds where the runtime supports them.
- Report per-task results, not just the average: one regression can matter more than the mean.

### 6. Estimate significance

For a proportion p with n trials, the 95% interval is roughly `p ± 1.96*sqrt(p(1-p)/n)`.
To detect a 5-point difference from a 70% baseline you need a few hundred samples per arm; do a power check before claiming a win.

Report: `pass 142/200 (71%, 95% CI 64-77%)`.

### 7. Build the failure taxonomy

Label every failure:

| Code | Meaning | Example |
| --- | --- | --- |
| F1 | wrong fact | hallucinated API |
| F2 | missing instruction | ignored format |
| F3 | tool misuse | wrong args |
| F4 | unsafe | leaked secret |
| F5 | refusal | over-cautious |
| F6 | truncation | cut off |

Then fix the largest class, not the loudest example.

### 8. Wire into CI

```yaml
- run: python evals/run.py --suite smoke --fail-under 0.9
- run: python evals/run.py --suite safety --fail-under 1.0
```

Rules: smoke suite on every change; full suite nightly; safety cases are hard gates.
Store results per commit for trend lines.

## Expected outputs

- Decision statement and pass criteria.
- Versioned task set with stratification.
- Graders with calibration evidence.
- Results table with CIs and variance.
- Failure taxonomy counts.
- CI gates and trend history.

## Quality checklist

- [ ] Eval tied to a decision.
- [ ] Tasks come from real distributions.
- [ ] Held-out set untouched.
- [ ] Judge calibrated against humans.
- [ ] Variance reported.
- [ ] Significance checked before claiming improvement.
- [ ] Safety cases are hard gates.
- [ ] Failures categorised.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Tuning on the eval set | overfit | held-out set |
| Judge unchecked | flattering scores | human calibration |
| n too small | false win | power check |
| Only happy paths | blind to regressions | adversarial cases |
| Single average | hides a class | per-task + taxonomy |
| Eval edited after results | unfalsifiable | version it |

## Verification requirements

- Re-run the judge on the same sample: agreement should be high.
- Manually grade a random 10% sample; compare to the automated score.
- Confirm the eval set hash unchanged between arms.

## References

- `../../../references/agent-eval-template.md` (existing shared reference)
- `ai-agent-engineer`, `rag-systems-engineer`, `local-model-integrator`.
