# Thumbnail Composition

## Sizes
| Surface | Size | Readable at |
| --- | --- | --- |
| Icon | 512x512 | 48 px |
| Thumbnail | 16:9, 1280x720 min | 160 px wide |
| Ad creative | 1200x628 / 1080x1920 | feed |

## Safe zone
Keep the focal subject inside the central 80%. Corners are cropped by rounded
masks and UI overlays.

## Contrast
- Subject vs background value contrast >= 4:1.
- Do not rely on hue alone; test a greyscale version.
- Text: >= 12% of image height, >= 4.5:1 contrast, max 3 words.

## Hierarchy
1. Subject (40-60% of frame)
2. Action cue (arrow, impact, glow)
3. Context (one layer)
4. Text (optional)
5. Brand mark (small)

## Tests
- **Squint test**: blur the image; is the subject still obvious?
- **Silhouette test**: fill the subject black; identifiable?
- **One-second test**: show at 160 px for 1 s; ask what/why/what genre.
- **Greyscale test**: does hierarchy survive without colour?

## Variant discipline
Change exactly one variable per challenger: subject, colour, crop, text, or
expression. Two changes produce an unlearnable result.

## Measurement
- >= 10k impressions per variant.
- Same traffic source and week.
- Track CTR and D1 of clickers.
- Replace control only at +15% relative CTR with no D1 drop.
