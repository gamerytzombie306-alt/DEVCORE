---
name: marketing-and-growth-strategist
description: Plan ethical growth for games and small products — positioning, channel selection, content loops, creator outreach, store optimisation and measurement. Use when acquiring players, improving conversion, or planning a launch campaign without paid budget.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: business
  devcore/version: 1.0.0
---

# Marketing and Growth Strategist

Growth is a **loop**, not a campaign. Find the loop your product can sustain, then
make it cheap to repeat.

## When to use this skill

- Launching or relaunching with no marketing team.
- Deciding which channel deserves the next 20 hours.
- Conversion is low despite traffic.
- Building a creator/UGC or community loop.
- Auditing marketing claims for honesty.

## Required inputs

1. Product, audience, and the one thing it does better.
2. Current funnel: impressions → visits → installs → D1 → pay.
3. Budget (often zero) and time available.
4. Existing assets: clips, screenshots, community size.
5. Constraints: platform rules, age rating, regional limits.

## Workflow

### 1. Positioning in one sentence

```
For <audience> who <situation>, <product> is the <category> that <differentiator>,
unlike <alternative> which <limitation>.
```

If you cannot name a specific alternative, the positioning is not finished.

### 2. Pick the loop

| Loop | Mechanism | Fit |
| --- | --- | --- |
| Content | short clips → visits → clips | visual, streamable games |
| Creator | creators play → audience → creators | social/multiplayer |
| Community | Discord/updates → retention → word of mouth | live games |
| SEO/store | search intent → listing → conversion | tools, apps |
| Referral | invite → reward → invite | co-op/social |
| UGC | players make content → discovery | sandbox/creative |

Choose **one primary loop**, one supporting channel. Spreading across five
channels with no loop produces noise.

### 3. Channel selection matrix

| Channel | Cost | Time to signal | Best for |
| --- | --- | --- | --- |
| Short-form video | time | days | spectacle, humour |
| Creators/streamers | outreach | 1–3 weeks | social games |
| Store search | ASO | weeks | utility, genre terms |
| Reddit/forums | time | days | niche audiences |
| Discord community | time | weeks | retention |
| Paid ads | money | hours | validated funnel only |

Do not run paid ads until D1 and payback are known — you will pay to learn what a
soft launch teaches for free.

### 4. Build the content engine

- 3 formats, repeated: hook (0–2 s), loop demo (2–10 s), payoff (10–15 s).
- Vertical, captioned, no logos in the first frame.
- One idea per clip; the mechanic is the star.
- Batch-produce 10 before posting; post 3–5×/week for 3 weeks before judging.
- Reuse the best-performing clip as an ad creative later.

### 5. Creator outreach

```
Subject: <game> — 30s clip, no obligation
Body: 1 line who you are, 1 line why their audience, 1 link, 1 ask (try it),
      no contract attached.
```

Rules: personalise, no mass copy-paste, offer a key/code only if it exists, never
ask for free labour disguised as "exposure". Track reply rate, not send count.

### 6. Conversion

The listing is the landing page:

- First screenshot = the promise, not the logo.
- Title contains the searchable genre word.
- Description answers "what do I do in 60 seconds?"
- Reviews: ask after a win, never after a purchase.
- Reduce friction: guest play, no login wall before the first win.

Measure: visit → install, install → tutorial complete. Fix the biggest drop first.

### 7. Measurement

| Stage | Metric | Tool |
| --- | --- | --- |
| Reach | impressions, views | platform analytics |
| Click | CTR | store/UTM |
| Install | conversion | store |
| Activation | tutorial complete | product analytics |
| Retention | D1/D7 | cohorts |
| Revenue | payer %, ARPPU | store |

Use UTMs or platform deep links for every channel. If you cannot attribute it, you
cannot decide with it.

### 8. Honesty rules

- No fake scarcity, fake reviews, or misleading thumbnails.
- Disclose paid partnerships where required.
- Do not target children with monetisation pressure.
- Claims about earnings or results must be ranges with sources.

## Expected outputs

- Positioning sentence with a named alternative.
- One primary loop + one supporting channel, with rationale.
- Channel plan with hours per week and expected signal time.
- 10 content concepts and a posting calendar.
- Outreach list and template with reply-rate targets.
- Funnel with the biggest drop and a fix.
- Attribution plan.

## Quality checklist

- [ ] Positioning names a real alternative.
- [ ] One primary loop, not five.
- [ ] Every channel has a time budget and a kill date.
- [ ] Content shows the mechanic in the first 2 seconds.
- [ ] No paid spend before retention is known.
- [ ] Every link is attributed.
- [ ] Claims are honest and sourced.
- [ ] Conversion fix targets the measured biggest drop.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Channel sprawl | effort everywhere, signal nowhere | one loop |
| Logo-first clips | low watch time | mechanic first |
| Buying installs early | expensive lesson | soft launch |
| No attribution | cannot decide | UTMs/deep links |
| Mass outreach | spam reputation | personalised list |
| Clickbait listing | refunds, bad reviews | honest assets |

## Verification requirements

- Confirm analytics fires on store click and install.
- Review the first 10 posts for hook timing.
- Check listing on a real phone, logged out.
- Re-check platform ad/promotion policies before any paid spend.

## References

- `../../../references/growth-loop-worksheet.md`
- Imported: `pricing`, `seo-audit`.
- `product-launch-engineer` · `game-thumbnail-director` ·
  `business-revenue-strategist`.
