---
name: competition-opportunity-researcher
description: Discover and verify real opportunities — competitions, grants, jams, bounties, freelance gigs and publishing calls — with evidence, deadlines, eligibility and scam screening. Use when asked to "find opportunities", or before committing time to any listing found online.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: business
  devcore/version: 1.0.0
---

# Competition and Opportunity Researcher

The internet is full of expired, fake, or misremembered opportunities. This skill
produces a list where **every entry can be defended with a URL and a date**.

## When to use this skill

- "Find competitions/grants/bounties I can enter."
- Validating an opportunity someone shared.
- Building a quarterly opportunity calendar.
- Screening a listing for scam signals before applying.
- Comparing opportunities by expected value.

## Required inputs

1. Skills, portfolio, location, age/student status, languages.
2. Time available and any budget for fees/travel.
3. Platform focus (Roblox, mobile, PC, web, 3D, writing).
4. Deal-breakers (IP ownership, exclusivity, unpaid work).

## Verification protocol (mandatory)

For every opportunity:

1. **Primary source only** — the organiser's own domain. Not a listicle, not a
   tweet, not an aggregator's summary.
2. **Fetch and quote** the deadline, eligibility, prize and rights clauses.
3. **Record** the URL, the HTTP status, and the access date.
4. **Check recency**: is the page for the current cycle? Archived pages often
   remain live and look current.
5. **Cross-check** the organiser exists: legal entity, previous editions,
   winners announced, contact address.
6. If any of 1–4 fails → status `UNVERIFIED`, excluded from recommendations.

Never infer a deadline from "last year's date + 1 year". Never state a prize that
is not quoted. Never claim an opportunity is open without a live page.

## Scam and risk screening

| Signal | Risk |
| --- | --- |
| Entry fee for a "guaranteed" prize | high |
| Asks for full IP assignment to enter | high |
| No named organiser or legal entity | high |
| Payment only via crypto/gift cards | high |
| "Selected winners pay a processing fee" | high |
| Prize "valued at" with no cash alternative | medium |
| Unpaid "test project" over 4 hours | medium |
| Urgency + DM-only communication | medium |
| Previous winners unverifiable | medium |

Any high signal → do not apply; document why.

## Workflow

### 1. Search systematically

Query patterns:

```
"<platform>" game competition 2027 official rules
"<genre>" game jam <month> <year>
site:itch.io jam <topic>
"<engine>" student showcase <year> submissions
grant "<country>" indie game funding deadline
bounty "<skill>" <platform>
```

Also check: platform developer blogs/events, engine vendor programmes, national
film/game funding bodies, university programmes, publisher submission pages.

### 2. Build the record

```yaml
name: Example Jam 2027
organiser: Example Org (legal entity)
url: https://example.org/jam
status: confirmed        # confirmed | unverified | closed
cycle: 2027
opens: 2027-01-10T00:00Z
closes: 2027-02-10T23:59Z
eligibility: 18+, worldwide, teams ≤ 4
fee: 0
deliverables: playable build, 3 screenshots, 500-word description
judging: creativity 40 / fun 30 / polish 20 / theme 10
prizes: "1st: $5,000 USD; 2nd: $2,000; 3rd: hardware bundle (valued at $800)"
rights: "Entrants retain IP; organiser may showcase submissions"
evidence: https://example.org/rules (200, accessed 2026-12-10)
risk: none identified
```

### 3. Score expected value

```
EV = P(win) × prize_value + portfolio_value + learning − time_cost − fee − risk
```

`P(win)` is a judgement, stated as low/med/high with a reason (e.g. "top 5% of 400
entries" is not evidence). Portfolio value often dominates for early-career work.

### 4. Rank and present

Group by: **closing soon (≤14 days)**, **open**, **upcoming**, **closed (archive)**.
For each: one line on why it fits, one line on the main risk.

Never pad the list. Five verified opportunities beat forty maybes.

### 5. Maintain it

Re-verify every entry monthly; move expired to archive with the reason. Keep a
`source-status.csv` with URL, status code, checked date, and cycle.

## Expected outputs

- A verified opportunity table with evidence URLs and access dates.
- A shortlist with fit and expected-value reasoning.
- A risk screen per opportunity.
- A calendar with deadlines in UTC and lead-time reminders.
- An archive of expired/closed items with reasons.

## Quality checklist

- [ ] Every row has a primary-source URL and access date.
- [ ] Deadlines include timezone and cycle.
- [ ] Eligibility matches the user's actual constraints.
- [ ] Prizes quoted exactly, including conditions.
- [ ] Rights clause summarised.
- [ ] Scam screen applied; high-risk excluded.
- [ ] No inferred or "probably" deadlines.
- [ ] Expired items moved to archive.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Trusting an aggregator | wrong deadline | primary source |
| Stale page | missed cycle | check cycle + dates |
| Assuming eligibility | wasted work | read the rules |
| Inflating prizes | broken trust | quote exactly |
| Ignoring IP clause | lost ownership | read rights section |
| Listing everything | decision paralysis | verify and cut |

## Verification requirements

- Re-fetch each recommended URL immediately before presenting.
- Confirm the page's cycle year matches the current cycle.
- Confirm at least one prior edition with published results (or flag as new).
- Save the exact quoted text in the record.

## References

- `competition-strategist` — execution and submission packaging.
- `../../../references/opportunity-record-schema.md`
- `sources/source-status.csv` — verification log format.
