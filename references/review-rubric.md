# Review Rubric

Score each axis 1-5. Anchors, not adjectives.

| Axis | 1 | 3 | 5 |
| --- | --- | --- | --- |
| Correctness | wrong or unproven | works for stated cases | proven + edge cases tested |
| Clarity | unreadable | understandable with effort | obvious on first read |
| Risk | failure modes ignored | main failure handled | failures enumerated + tested |
| Maintenance | tribal knowledge | documented | self-explaining + tests |

## Decision
- Blocking if any axis is 1, or Correctness is 2.
- Otherwise: comment, approve, or request changes at the author's discretion.

## What belongs in review
- Design fit, risk, clarity, test adequacy, security.
- What does NOT belong: formatting, import order, naming style (automate these).

## PR requirements
- <= 400 changed lines where feasible.
- Description: what, why, how tested, risk, rollback.
- Author self-review before requesting.
- Reviewer responds within 1 business day.

## Comment prefixes
- `blocking:` must be resolved.
- `suggestion:` optional.
- `question:` needs an answer, not necessarily a change.
- `nit:` non-blocking style note (prefer automating).

## Anti-patterns
- Rewriting the solution in comments instead of stating the concern.
- Approving without reading the tests.
- Blocking on personal preference.
