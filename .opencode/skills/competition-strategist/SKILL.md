---
name: competition-strategist
description: Find, verify, rank and execute game-development competitions, game jams, grants and showcases — eligibility, deadlines, judging criteria, prizes and submission packaging. Use when deciding which competitions to enter, planning a jam submission, or building a competition calendar.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: game-development
  devcore/version: 1.0.0
---

# Competition Strategist

Competitions are **asymmetric bets**: a small build can win visibility that money
cannot buy — but only if eligibility and judging criteria are read before building.

## When to use this skill

- Looking for game jams, Roblox events, grants or showcases to enter.
- Choosing between several competitions with limited time.
- Planning scope for a jam (48h, 1 week, 1 month).
- Packaging a submission and writing the description.
- Building a 6–12 month competition calendar.

## Required inputs

1. Team size, available hours per week, skills, and existing assets.
2. Target platforms and genres.
3. Budget for entry fees and travel (many are free; some are not).
4. Age/location/student status constraints (eligibility often depends on these).
5. Competition list with official URLs.

## Verification rules (non-negotiable)

- **Never invent a competition, deadline, prize or eligibility rule.**
- Every field must come from the organiser's official page, fetched at research
  time, with the URL and access date recorded.
- If a page cannot be fetched, mark the competition `UNVERIFIED` and exclude it
  from recommendations.
- Prizes are stated exactly as published, including "up to", "valued at", and
  whether they are cash, credit, or services.
- Deadlines include timezone. "Ends Friday" without a timezone is not a deadline.

## Workflow

### 1. Build the candidate list

Sources to check (verify each): platform event pages (Roblox events, Unity/Unreal
programmes), itch.io jams, Game Jams calendar, indie showcases, publisher
competitions, government/regional grants, school and community jams.

For each candidate capture:

| Field | Example |
| --- | --- |
| Name | — |
| Organiser | — |
| Official URL | — |
| Status | confirmed / unverified / closed |
| Opens / closes (with TZ) | 2027-01-15 23:59 UTC |
| Eligibility | age, region, team size, student |
| Entry fee | 0 |
| Deliverables | playable build + 3 screenshots + description |
| Judging criteria | creativity 40%, fun 30%, polish 20%, theme 10% |
| Prizes | exact wording |
| Rights | IP ownership, showcase licence |
| Access date | 2026-12-10 |

### 2. Score fit

```
fit = (criteria_match × 0.4) + (time_feasible × 0.3) + (prize_value × 0.2)
      + (portfolio_value × 0.1) − risk_penalty
```

- `criteria_match`: can the team score in the top-weighted criteria?
- `time_feasible`: build hours available vs. required; jams need ~70% buffer.
- `risk_penalty`: unclear rules, history of late payouts, rights grabs.

Reject any competition where the rights clause claims ownership of your IP or
requires exclusivity you cannot accept.

### 3. Choose a strategy per competition

| Strategy | When | Build |
| --- | --- | --- |
| Theme-native | criteria reward fit to theme | small, polished, one mechanic |
| Technical flex | criteria reward innovation | one impressive system, thin content |
| Audience play | criteria include votes | shareable, streamable, 5-min loop |
| Portfolio | prize unlikely, exposure real | finishable, distinctive art |

Do not enter a "most fun" jam with a tech demo, and do not enter a "most
innovative" jam with a clone.

### 4. Scope the build

For a 48h jam: 1 mechanic, 1 level, 1 fail state, 1 win state, sound, 60-second
onboarding. Everything else is cut.

Write a scope contract before starting:

```
MUST:   core loop, win/lose, restart, title screen
SHOULD: sound, one extra level, settings
WON'T:  multiplayer, saves, monetisation, localisation
```

Freeze features at 70% of the time budget; the rest is bugs, build, submission.

### 5. Package the submission

- Build tested on a clean device/account; no dev-only dependencies.
- Title + one-line pitch + 3–6 screenshots + 30–60 s trailer/gif.
- Description structured: hook → controls → what is unique → credits.
- All third-party assets credited with licence.
- Submission form fields copied from the official page; double-check character
  limits and file size limits.
- Submit **24 hours early**; platforms have outages.

### 6. Calendar and follow-through

Maintain a rolling 12-month calendar with opens, closes, build windows, and
results dates. After each: write a 10-line retro (what scored, what did not,
reusable assets, next time's change).

## Expected outputs

- A verified competition table with sources and access dates.
- A ranked shortlist with fit scores and reasons.
- A scope contract per chosen competition.
- A submission checklist and packaged assets.
- A 12-month calendar and post-mortem template.

## Quality checklist

- [ ] Every competition has an official URL and access date.
- [ ] Deadlines include timezone.
- [ ] Eligibility checked against team reality.
- [ ] Judging criteria map to concrete build decisions.
- [ ] Rights clause read; IP ownership retained unless deliberately granted.
- [ ] Scope contract written before building.
- [ ] Submission tested from a clean environment.
- [ ] Third-party assets credited.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Building before reading rules | disqualified | verify first |
| Over-scoping | unfinished build | scope contract, freeze at 70% |
| Ignoring criteria weights | polished but low score | optimise weighted criteria |
| Missing timezone | late submission | store UTC deadline |
| Uncredited assets | disqualification | asset ledger |
| Trusting a blog's deadline | wrong date | official page only |

## Verification requirements

- Re-fetch the official page within 48h of submission.
- Confirm the build runs on the organiser's stated platform/version.
- Confirm the submission was received (screenshot/email), not just "submitted".
- Record results and any judge feedback for the next cycle.

## References

- `competition-opportunity-researcher` — discovery and verification workflow.
- `release-verifier` — build and submission QA.
- `../../../references/competition-evaluation.md` — scoring worksheet.
