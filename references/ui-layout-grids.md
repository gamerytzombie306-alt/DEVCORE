# UI Layout Grids

## Safe areas
| Platform | Inset |
| --- | --- |
| Android gesture bar | bottom 24-48 px |
| Notch/cutout | top 24-44 px |
| Roblox topbar | top-left ~120x36 px |
| iOS home indicator | bottom 34 px |

## Touch zones (portrait and landscape)
```
+---------------------------------+
| status                          |
|                                 |
|              VIEW               |
|                                 |
| move (left)        actions (right arc) |
+---------------------------------+
```
- Primary action: bottom-right, 60-120 px from the corner.
- Movement: bottom-left; never overlap the action arc.
- Minimum target 44x44 px; 48 recommended; 8 px spacing.

## Type scale
| Role | Min size (1080p) | Weight |
| --- | --- | --- |
| Body | 28 px | 400-500 |
| Label | 24 px | 500 |
| Heading | 40 px | 600-700 |
| Value/number | 36 px | 700, tabular |

Scale by `UIScale` so 640x360 remains legible.

## Spacing
4 / 8 / 12 / 16 / 24 / 32 px. Use one scale, no arbitrary values.
Padding inside panels: 16 px minimum on mobile.

## Contrast
- Text on image: add a 60-80% dark plate or 2 px outline.
- Icon-only buttons need a label or tooltip on first use.
- Never encode state by colour alone; add icon or shape.

## Menu depth
Frequent actions <= 2 taps. Back/close in the same position on every screen.
