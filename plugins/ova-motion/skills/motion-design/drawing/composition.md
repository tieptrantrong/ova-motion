# Drawing: composition

## Space

- Margin: keep the drawing 5–10% in from the artboard edges (icons: 1/24 of the size).
- Size: a single subject fills about 60% of the artboard's shorter side; a scene fills it all.
- Centre a single subject optically: its visual mass slightly above the true centre.

## Focus

- One focal part (a face, a product, a button) gets the most contrast and detail; everything
  else is quieter: less contrast, fewer details, smaller.
- Rule of thirds for scenes: horizon on a third line, the subject near a crossing.
- Lead the eye: shapes and lines that point toward the focal part.

## Balance and rhythm

- Big shapes first: 3–5 large masses carry the picture; small ones decorate.
- Vary sizes (big, medium, small) instead of many equal ones.
- Repeated items (stars, windows, buttons) share size and spacing; use `egg_duplicate` with an
  even `dx` / `dy`, or an auto layout frame.
- Leave empty space around the subject; crowding reads as clutter.

## Proportions that read well

| Subject | Rule of thumb |
|---|---|
| Cute character (chibi, mascot) | head 1/2 to 1/3 of the height; eyes on the head's middle line, 1 eye-width apart |
| Realistic figure | 7–8 heads tall; shoulders 2 heads wide |
| Face | eyes at half the head height; nose halfway eyes to chin; mouth a third below the nose |
| House | walls 2/3 and roof 1/3 of the total height; door about 2/3 of the wall height, narrower than tall |
| Tree | trunk 1/4 to 1/3 of the height; crown wider than the trunk by 3–5 times |
| Button | height 40–48 px, padding twice the label's x-height, corner radius 1/4 to 1/2 of the height |

## Depth

Far things are smaller, higher, paler and less detailed; near things overlap far ones. Draw
from back to front, one named group per depth layer (sky, far hills, near hills, ground).
