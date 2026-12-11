# Drawing: the process

Use this for any request to draw: an icon, an illustration, a character, a scene, a logo, a UI
piece. Models that draw in one blind pass get proportions, overlaps and colours wrong; looking
at the result and fixing it two or three times is what makes it good.

## 1. Brief

Turn the request into one line before drawing (see `drawing/brief`): subject, style, palette,
size and place, what will move. Run `egg_inspect` with `section: "style"` first: when the
artboard already has a look, match it. For anything new and larger than an icon, add the
direction (`drawing/direction`): world, named palette, shape, light, motion personality and the
one bold place, checked against the brief so it is not a generic picture.

## 2. Plan the composition

Decide the box the drawing goes in (leave a margin: 5–10% of the artboard), the focal part, the
big shapes and their proportions, and the order from back to front (`drawing/composition`).

## 3. Block in

Build it from big, simple shapes first: rectangles, ellipses, polygons, short paths. No details
yet. Make one group with a name for every part that will move (`drawing/animation-ready`).

- Many parts or curves: write SVG and `egg_import_svg` it (`drawing/svg-markup`). Give every
  `<g>` and important path an `id`; the import returns `name=id` for each, so you can change and
  animate them afterwards.
- Characters, animals, mascots, anything symmetric or shaded: **construct** it
  (`drawing/construct`): write the anchors first, then capsules, mirrors, one light and pivots
  derived from them. Never type the right side or a shading crescent by hand.
- A few shapes, or changes to what exists: `egg_add_shape`, `egg_add_path`, `egg_set_fill`,
  `egg_set_stroke`, batched with `egg_apply`.

## 4. Look and fix

Render and check against `drawing/critique`:

- `egg_render` (with `grid: true` to read positions; `node` to zoom on a part; `compare: true`
  to see before and after) when you can see images;
- `egg_render { qa: true }` for characters and scenes: the QA board and its scorecard;
- `egg_lint_drawing` always: it measures what a person would see (hidden parts, parts that
  blend in, parts off the artboard, specks, stacked copies, ungrouped parts, text contrast).

Fix what is wrong, then look again. Two or three rounds are usually enough; stop when the
checklist passes. In the first round also name any look from `drawing/defaults-to-avoid` the
brief did not ask for, and change it now, while the shapes are still big.

## 5. Detail

Add the details the style allows: curves, cel shadows and highlights, small features, texture
lines. Keep the style's rules (stroke width, corner radius, palette). Look again.

## 6. Finish

`egg_lint_drawing` once more, `egg_validate` if you added animation, then answer: what you drew,
in which style, what you assumed, and which parts are ready to animate.

## Coordinates

Artboard pixels, origin top-left, y down. SVG imported with `x`, `y` lands with its top-left
there; its `viewBox` maps onto its `width` x `height`. So write SVG at the size you want it on
the artboard (`width="200" height="200" viewBox="0 0 200 200"`) and coordinates read the same.
