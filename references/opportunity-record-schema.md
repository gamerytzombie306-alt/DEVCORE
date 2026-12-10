# Opportunity Record Schema

```yaml
name: string
organiser:
  name: string
  legal_entity: string | unknown
  url: string
status: confirmed | unverified | closed
cycle: string            # e.g. 2027
opens: ISO8601 | unknown
closes: ISO8601 | unknown   # must include timezone
eligibility: string      # quoted from rules
fee: number
deliverables: [string]
judging:
  criteria: [{name: string, weight: number}]
prizes: string           # exact wording, no paraphrase
rights: string           # IP/showcase licence summary
evidence:
  url: string
  http_status: number
  accessed: ISO date
  quote: string          # the deadline/prize text as published
risk:
  level: none | low | medium | high
  notes: string
history:
  previous_editions: number | unknown
  winners_published: bool
```

## Validation rules
- `status: confirmed` requires a 200 response and a current-cycle date.
- `closes` without timezone -> invalid.
- `prizes` must be a quote; "TBD" -> status unverified.
- Any `risk.level: high` -> excluded from recommendations.

## Archive entry
```yaml
status: closed
closed_reason: expired | cancelled | disqualified | unknown
```
