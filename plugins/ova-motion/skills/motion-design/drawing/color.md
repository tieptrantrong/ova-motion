# Drawing: colour

## Build a palette

1. **One dominant hue** for the largest area (the background or the main body).
2. **A ramp** of it: 3–5 steps from dark to light. Shift the hue as it gets darker (toward blue
   or purple) and lighter (toward yellow or orange): it looks richer than adding black or white.
3. **One or two accents**, used on small areas that should catch the eye (warm on a cool
   picture, or the other way round).
4. **A dark and a light neutral** for outlines, text and highlights (rarely pure black or white).

Five to eight colours carry most drawings; more looks unplanned. `egg_lint_drawing` notes when
there are many.

## Value first

People read shapes by lightness, not hue. Check: would two touching parts still separate in
grey? If not, make one clearly lighter or darker. Text needs a contrast ratio of 4.5:1 with what
is behind it (the lint warns when it is very low).

## Shading in flat styles

- **Cel shadow**: one darker shape of the same hue (shifted cooler) on the side away from the
  light; no gradient. A smaller lighter shape (shifted warmer) on the lit side as a highlight.
- One light direction for the whole picture (top-left is usual).
- Gradients: subtle (two steps of the same ramp), for skies, glossy UI and depth; not on every
  part.

## Matching what is there

`egg_inspect` `section: "style"` lists the colours in use by area. Reuse them; derive new ones
from that ramp instead of inventing unrelated colours.

## Ready-made palettes

| Name | Colours |
|---|---|
| Warm friendly | `#f59e0b` `#fbbf24` `#fde68a` `#7c2d12` `#fff7ed` + accent `#0ea5e9` |
| Calm UI | `#2563eb` `#3b82f6` `#93c5fd` `#0f172a` `#f8fafc` + accent `#f43f5e` |
| Nature | `#15803d` `#22c55e` `#86efac` `#713f12` `#fefce8` + accent `#f97316` |
| Night | `#1e1b4b` `#4338ca` `#818cf8` `#0b1020` `#e0e7ff` + accent `#facc15` |
| Candy | `#db2777` `#f472b6` `#fbcfe8` `#4a044e` `#fff1f2` + accent `#14b8a6` |

## Palette by role

Give each colour a role and use the roles, not loose hex values: `ink` (outlines, text),
`paper` (background), `main` (the subject), `shade` and `light` (its cel steps), `accent`
(one or two, for what must be seen first). Keep the roles in one place (a comment at the top
of the script, or `drawing/house-style`'s kit) and fill every part from them; then a new
palette (a brand, a dark mode, a season) is one change. Budget: the roles above and no more,
two accents at most. `egg_inspect` `section: "style"` lists the colours in use: anything that
is not a role is a stray to remove.
