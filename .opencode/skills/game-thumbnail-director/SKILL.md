---
name: game-thumbnail-director
description: Design and evaluate Roblox/mobile game thumbnails and icons that earn the click without lying about the game. Use for icon/thumbnail concepts, A/B tests, CTR analysis, store-page visual hierarchy, and converting a gameplay hook into a single readable image.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: game-development
  devcore/version: 1.0.0
---

# Game Thumbnail Director

A thumbnail is a **promise** measured in one second. If the game does not deliver
the promise in the first minute, the click becomes churn.

## When to use this skill

- Launching or relaunching a game and needing icon/thumbnail sets.
- CTR is low relative to similar games in the charts.
- Deciding between concepts, characters, or "big number" styles.
- Planning a thumbnail A/B test with valid measurement.
- Auditing existing art for readability at small sizes.

## Required inputs

1. Game's core fantasy in one sentence, and its actual first-minute content.
2. Target audience age band and platform surfaces (Roblox charts, search, ads).
3. Current icon and thumbnails with CTR/impressions if available.
4. Brand assets: characters, logo, colour palette, font.
5. Constraints: no misleading content, no copyrighted third-party assets,
   platform rules on text and imagery.

## The one-second test

Show the thumbnail at 160×160 (mobile chart size) for one second to someone who
has not seen the game. Ask:

1. What is happening?
2. Why would you tap?
3. What kind of game is it?

If any answer is wrong, the image failed — regardless of how good it looks at
1920×1080.

## Workflow

### 1. Choose the promise

Pick exactly one per thumbnail:

| Promise | Visual formula | Works when |
| --- | --- | --- |
| Power fantasy | character + aura + scale contrast | progression/combat games |
| Theft/risk | hand on object + alarm/shadow | steal/heist games |
| Transformation | before/after split | upgrade/evolution games |
| Social proof | crowd + count | competitive/social games |
| Curiosity | obscured object + reaction face | mystery/horror |
| Mastery | impossible run + timer | skill games |

Do not combine three promises. One image, one verb.

### 2. Compose for the crop

- **Safe zone**: keep the focal subject inside the central 80%; platform UI and
  rounded corners eat the edges.
- **Silhouette test**: the subject must be identifiable as a black shape.
- **Contrast**: value contrast between subject and background > 4:1; do not rely
  on hue alone (colour-blind and small screens).
- **Faces**: one clear face, eyes visible, expression readable at 64 px.
- **Text**: at most 3 words, ≥ 12% of image height, high contrast, no thin fonts.
- **Motion**: diagonal energy lines or motion blur pointing at the subject.

### 3. Build the hierarchy

```
1. Subject (character/object)  — 40–60% of frame
2. Action cue (arrow, impact, glow)
3. Context (environment hint, 1 layer max)
4. Text (optional, 3 words max)
5. Brand mark (small, corner)
```

If a viewer's eye goes anywhere else first, re-crop.

### 4. Match the game

Every visual claim must be true within 60 seconds:

- If the thumbnail shows a dragon, the player must see a dragon early.
- If it shows "1M coins", the loop must plausibly produce big numbers.
- Do not show content locked behind payment as if it were immediate.

A truthful thumbnail with a strong hook outperforms a lie over a week, because
store rankings weight retention as well as clicks.

### 5. Produce a set, not one image

Deliver:
- Icon (512×512, readable at 48 px).
- 3 thumbnails (16:9) telling the loop: hook → action → reward.
- One seasonal variant.
- One A/B challenger that changes *one* variable only (subject, colour, text, crop).

### 6. Test properly

- Minimum ~10k impressions per variant before reading CTR.
- Compare within the same traffic source and week.
- Track CTR **and** D1 retention of the clickers; a high-CTR variant that kills
  retention is a loss.
- Kill rules: challenger must beat control by a meaningful margin (e.g. +15%
  relative CTR with no D1 drop) to replace it.

### 7. Audit for policy and safety

- No sexualised content, no real gore beyond the rating, no real-person likeness,
  no third-party IP, no misleading "free Robux" style claims.
- Text must be legible and not imply a mechanic that does not exist.
- Check platform ad and thumbnail guidelines before publishing.

## Expected outputs

- A one-line promise statement per thumbnail.
- Composition spec: subject, crop, contrast, text, brand mark.
- 3–5 rendered variants (or detailed art briefs if rendering is out of scope).
- The one-second test results with three answers per viewer.
- An A/B plan with sample size, duration, metrics and kill rules.
- A policy compliance note.

## Quality checklist

- [ ] Readable at 160×160 and 48×48 (icon).
- [ ] One promise, one verb.
- [ ] Subject inside the safe zone; silhouette identifiable.
- [ ] Text ≤ 3 words, ≥ 12% height, high contrast.
- [ ] Claim is delivered within 60 s of play.
- [ ] Variants differ by one variable only.
- [ ] Test has a sample-size plan and a kill rule.
- [ ] No policy or IP violations.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Too much detail | unreadable small | crop to one subject |
| Text-heavy | low CTR on mobile | 3 words max |
| Clickbait mismatch | high CTR, bad D1 | show real content |
| Same art for all variants | no learning | change one variable |
| Reading CTR too early | noise wins | 10k impressions minimum |
| Ignoring icon | weak chart presence | design icon first |

## Verification requirements

- Screenshot the thumbnail in the actual store/chart context at real size.
- Confirm text rendering on a low-DPI Android screen.
- Check all assets are original or licensed; record sources.
- Confirm the promised content exists in the build being advertised.

## References

- `../../../references/thumbnail-composition.md` — grids, crops, contrast rules.
- `viral-game-researcher` — hook and promise analysis.
- `game-retention-engineer` — post-click retention impact.
- `game-ui-ux-director` — visual identity consistency.
