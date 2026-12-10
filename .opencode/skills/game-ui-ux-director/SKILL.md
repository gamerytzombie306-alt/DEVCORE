---
name: game-ui-ux-director
description: Design game UI/UX for touch and PC — HUD hierarchy, thumb-zone layouts, onboarding, menus, shop and settings flows, accessibility and readability at small sizes. Use for HUD design, mobile layout problems, confusing menus, or auditing a game's interface.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
---

# Game UI/UX Director

Game UI has one job: keep the player in the game. Every pixel that is not helping
is competing with the game.

## When to use this skill

- Designing a HUD, menu system, shop or settings screen.
- Mobile layout breaks on some aspect ratios.
- Players cannot find a feature that exists.
- Onboarding is text-heavy or skippable with no learning.
- Reviewing UI for accessibility and readability.

## Required inputs

1. Core loop and the 3–5 pieces of information needed during play.
2. Target devices and aspect ratios (include 20:9 and 4:3).
3. Input methods: touch, mouse/keyboard, gamepad.
4. Art direction: font, palette, icon style, motion language.
5. Platform UI safe areas (notches, gesture bars, Roblox topbar).

## Hierarchy rule

At any moment the HUD shows at most:

```
1 primary (health / objective / timer)
2–4 secondary (ammo, currency, minimap)
0–2 transient (toast, damage number)
```

Everything else lives in a menu. If the HUD needs a tutorial to read, it is too
busy.

## Workflow

### 1. Map the player's questions

During play the player asks: Where am I? What do I do? What is my status? What
changed? Design answers to those four, then stop.

### 2. Layout for thumbs

```
+----------------------------------+
| status (top, safe area)          |
|                                  |
|            GAME VIEW             |
|                                  |
|  movement (bottom-left)  actions |
|                          (bottom-right, arc) |
+----------------------------------+
```

- Primary actions within the right-thumb arc (bottom-right 40%).
- Movement in the left-thumb zone; never overlap.
- Keep 44×44 px minimum touch targets (48 recommended).
- Nothing critical within 24 px of screen edges or the gesture bar.
- Support left-handed mode by mirroring the control zones.

### 3. Typography and readability

- Minimum 14 px body, 20 px headings at 1× scale; test at 640×360.
- Contrast ≥ 4.5:1 for text; 3:1 for large text and icons.
- No thin weights on textured backgrounds; add a subtle outline or plate.
- Numbers use tabular figures so values do not jitter.
- Uppercase briefly, never for sentences.

### 4. Menus that do not hide the game

- Max 2 levels deep for any frequent action.
- The shop shows price, value, and what it unlocks in one screen.
- Close/back always in the same place; never require a scroll to exit.
- Preserve state: returning from a menu must not reset the camera or selection.
- Loading states show progress and a cancel path when possible.

### 5. Onboarding

- Teach by doing: prompt at the moment of need, dismiss on success.
- Max 1 concept per screen; max 8 words per prompt.
- Never block input with a modal the player must dismiss to move.
- Provide a "skip" that still teaches the minimum (or a safe practice area).
- Re-show a hint if the player fails the same action twice.

### 6. Feedback and motion

- Every input gets feedback within 100 ms (visual, audio, or haptic).
- Confirmations for purchases; undo for destructive actions.
- Motion 150–250 ms for UI transitions; easing out, not linear.
- Respect reduced-motion settings: disable shake and parallax.

### 7. Accessibility

- Colour is never the only signal (add shape/icon/text).
- Scalable text and UI scale setting.
- Remappable controls where the platform allows.
- Captions/subtitles for important audio cues.
- No rapid flashing; follow photosensitivity guidance.
- Screen-reader labels for menu items where the platform supports it.

### 8. Shop and monetisation UX

- Show real currency equivalent, not only gems.
- No dark patterns: no fake countdowns, no disguised close buttons, no
  pre-selected purchases.
- Confirm before charging; show what was bought after.
- Restore purchases path visible.

## Expected outputs

- HUD wireframe with hierarchy and safe areas.
- Thumb-zone layout for phone and a PC variant.
- Type scale and contrast table.
- Menu map (screens, depth, entry points).
- Onboarding script with trigger, copy and success condition.
- Accessibility checklist results.

## Quality checklist

- [ ] HUD has ≤ 1 primary element at a time.
- [ ] All touch targets ≥ 44 px and outside edge dead zones.
- [ ] Text legible at 640×360 and on a 20:9 phone.
- [ ] Contrast ≥ 4.5:1 for body text.
- [ ] Frequent actions reachable in ≤ 2 taps.
- [ ] Back/close always in the same position.
- [ ] Colour never the sole signal.
- [ ] Purchase flow confirms and is reversible where required.
- [ ] Reduced-motion and text-scale settings exist.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| HUD clutter | players ignore everything | 1 primary + 4 secondary max |
| Tiny touch targets | mis-taps | ≥ 44 px, spacing |
| Hidden close button | rage | consistent placement |
| Text on busy art | unreadable | plate/outline |
| Modal onboarding | players quit | contextual prompts |
| Fake urgency | refunds/trust loss | honest timers only |

## Verification requirements

- Screenshot every screen at 640×360, 1080×2400 and 1920×1080.
- Tap-test on a real phone with one hand.
- Run a 5-player first-session observation; note every hesitation.
- Check contrast programmatically, not by eye.

## References

- `../../../references/ui-layout-grids.md`
- `game-thumbnail-director` · `3d-character-art-director` ·
  `game-retention-engineer`.
- Imported: `design-md` is catalogued upstream; general web design skills are not
  imported.
