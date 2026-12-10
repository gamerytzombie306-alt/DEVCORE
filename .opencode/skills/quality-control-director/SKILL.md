---
name: quality-control-director
description: Define and enforce quality standards across a codebase or content pipeline — definition of done, review rubrics, defect taxonomies, release gates and quality metrics. Use when quality is inconsistent, reviews are subjective, or technical debt is accumulating faster than features.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: quality
  devcore/version: 1.0.0
---

# Quality Control Director

Quality is not "careful people". It is **a definition of done, a rubric, and
evidence**. Without those, reviews become taste arguments.

## When to use this skill

- Quality varies by author or by week.
- Reviews are inconsistent or rubber-stamped.
- Defects keep escaping to production.
- Onboarding new contributors.
- Setting standards for a repo, a game or an asset pipeline.

## Required inputs

1. Current definition of done (if any) and defect history.
2. Team size, roles, and review capacity.
3. Tooling available: tests, linters, CI, scanners.
4. Product risk profile (what failure costs).
5. Existing conventions to preserve.

## Workflow

### 1. Define done, per artefact type

| Artefact | Definition of done |
| --- | --- |
| Code change | builds, tests pass, lint clean, reviewed, no new warnings |
| Skill | valid frontmatter, triggers, workflow, checklist, verification |
| 3D asset | budget met, collision, LODs, engine-verified |
| Level | traversable, landmarked, perf-budgeted, playtested |
| Release | release-verifier gate at zero FAIL |
| Doc | accurate, linked, has an owner and a date |

Done must be checkable by someone who did not write the artefact.

### 2. Build review rubrics

Score 1–5 per axis with anchors:

```
Correctness  1: wrong or unproven   3: works for the stated cases   5: proven + edge cases
Clarity      1: unreadable          3: understandable                 5: obvious
Risk         1: unhandled failure   3: handled main failure           5: failure modes enumerated
Maintenance  1: tribal knowledge    3: documented                     5: self-explaining + tested
```

A review is **blocking** if any axis is 1, or Correctness is 2. Otherwise it is a
comment. This removes "I would have done it differently" as a blocker.

### 3. Classify defects

| Severity | Definition | SLA |
| --- | --- | --- |
| S1 | data loss, security, crash on launch | fix before release |
| S2 | core loop broken, wrong money | fix before release |
| S3 | degraded but usable | fix in current cycle |
| S4 | cosmetic | backlog |

Track **escapes**: defects found after release, by severity, with the missing
check. Every S1/S2 escape adds a check, not just a fix.

### 4. Automate what can be automated

Order of enforcement:

1. **Formatter** — never review formatting.
2. **Linter** — style, suspicious patterns.
3. **Type check** — where available.
4. **Tests** — unit, integration, contract.
5. **Security/dependency scans**.
6. **Structure validation** (e.g. `../../../scripts/validate_skills.py`).
7. **Human review** — design, risk, clarity only.

If a human is checking formatting, the pipeline is wrong.

### 5. Make reviews cheap

- PRs ≤ 400 changed lines where possible.
- Description template: what, why, how tested, risk, rollback.
- Reviewer checklist tied to the rubric.
- Author self-review before requesting.
- Review SLA: 1 business day; blocked PRs get a named reviewer.

### 6. Quality metrics (few, honest)

| Metric | Use | Abuse |
| --- | --- | --- |
| Escape rate by severity | find weak checks | blaming individuals |
| Review turnaround | remove bottlenecks | speed over depth |
| Test coverage (changed lines) | guide, not gate | 100% as a target |
| Flaky test count | trust in CI | ignoring them |
| Reopen rate | fix quality | — |

Do not use lines of code, commit count or story points as quality signals.

### 7. Run periodic audits

Monthly: sample 10 recent changes, score against the rubric, look for patterns.
Quarterly: dependency and security review, dead code sweep, doc freshness.

### 8. Close the loop

Every audit produces at most 3 process changes. More than that and nothing sticks.
Assign an owner and a review date to each.

## Expected outputs

- Definition of done per artefact type.
- Review rubric with anchors and blocking rules.
- Defect severity taxonomy with SLAs.
- CI enforcement map (what is automated vs. human).
- Quality metrics dashboard spec.
- Audit cadence and last audit result.

## Quality checklist

- [ ] Definition of done is checkable by a third party.
- [ ] Rubric has anchors, not adjectives.
- [ ] Blocking rules are explicit.
- [ ] Formatting and style are automated.
- [ ] Escapes produce new checks.
- [ ] Metrics are few and not used for blame.
- [ ] Audits have owners and dates.
- [ ] At most 3 process changes per audit.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Vague done | endless review loops | checkable criteria |
| Taste-based blocking | friction | rubric anchors |
| Manual style review | slow, inconsistent | formatter + linter |
| Coverage as a target | meaningless tests | changed-line coverage |
| Metrics for ranking | gaming | process metrics only |
| Too many process changes | none adopted | max 3 |

## Verification requirements

- Have a new contributor apply the rubric to a sample change; compare with a
  maintainer's score.
- Confirm CI blocks a deliberately broken change.
- Confirm the last audit's actions were completed or explicitly dropped.

## References

- `../../../references/review-rubric.md`
- `../../../references/definition-of-done.md`
- `release-verifier` · `testing-and-debugging-engineer` · `skill-factory`.
