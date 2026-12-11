# Drawing: styles

Each style is a short set of measurable rules. Pick one per drawing (or the one the artboard
already uses) and keep every part to it.

## Line icon

The Lucide rules, scaled: on a 24 x 24 grid, 1 px margin, **2 px stroke** (at 48 px use 4),
round caps and joins, strokes centred, no fill, corner radius 2 (1 for parts under 8 px),
simple geometry, balanced optical weight. A set of icons shares all of these. Draw each icon
in its own 24 x 24 group (or scale: size x, stroke x/12).

- **Keylines** make different shapes look the same size: a round object fills a circle of
  20 px, a square one a square of 18, a tall one 16 x 20, a wide one 20 x 16 (all centred).
- At least 2 px between separate strokes; arcs and quadratic curves over free beziers; where two
  lines meet at a right angle inside a shape, round the corner (radius 2).
- **Weight check**: render the set small (`egg_render` `width` about 4 x the icon count x 24)
  beside a plain circle and square drawn with the same stroke; an icon that looks darker or
  lighter than its neighbours has too many or too few strokes.
- Name icons object first, then the modifier: `BellOff`, `ArrowLeft`.

## Filled icon (glyph)

The same grid and margin; solid shapes, one colour; holes cut with even-odd or `egg_boolean`
`subtract`; corner radius 2; minimum gap between parts 2 px.

## Duotone

A filled or line icon plus one lighter tone (the same hue at about 30% strength) for a
secondary surface behind it.

## Flat illustration (default)

Solid fills, no outlines (or one thin dark outline everywhere), 5–8 colours from one palette,
simple geometric construction, cel shadows and highlights allowed (one light direction), no
textures. Rounded shapes read friendly, sharp ones energetic.

## Glossy UI

Rounded rectangles (radius 8–16), subtle top-to-bottom gradients of one ramp, a soft drop
shadow (`dy` 4–8, `blur` 12–24, 15–25% black), 1 px lighter top highlight, consistent spacing
on a 4 or 8 px grid.

## Isometric

Lines at 30 degrees from horizontal (lines with slope 1:2 in pixels: 2 across, 1 down); three visible
faces of a block shaded light (top), medium (left), dark (right) of one hue; no perspective.

- Build every part as a **slab**: its top face, then the two sides extruded straight down by
  its depth (thin parts 2–6 px, solid ones the full height). The extrude direction and the light
  never change inside one picture, so every side falls the same way.
- The subject fills 50–60% of the frame; one outline weight (4–5 px at 400 px) around the
  whole silhouette, a lighter one inside; 2 accent colours at most, plus white.
- To animate, group each slab with its pivot at the hinge (a lid at its back edge) and let one
  part lag a beat behind the rest.

## Character / mascot

Big head (1/2 to 1/3 of the height), simple body, big eyes with a highlight dot, a few facial
features, thick shapes. Build from circles and rounded rectangles (`drawing/construction`); each
moving part a group (`drawing/animation-ready`).

## Geometric logo

Few shapes on a grid, combined with `egg_boolean`; strong silhouette that works in one colour
and small; the name as a text shape beside or below, with clear space around both.

- One or two core shapes, one focal point, 40–50% of the mark's box empty.
- Sketch at least 6 different marks (one group each, side by side) before choosing; take the
  best one, or a part of one into another.
- The finished logo comes as a set: lockups (mark beside the name, mark above the name, the
  mark alone) and colour versions (full colour, all dark, all light on dark), each in its own
  group. Clear space around each is the height of the mark's main shape.
- It must still read at 16, 32 and 48 px: `egg_render` with `node` and that `width`.
  `recipes/logo-mark` walks through it.

## Emblem / badge

A disc or shield behind one hero object, a 4–8 px ring of the background colour (a keyline)
separating the hero from the disc, the name centred below or on a ribbon, an outer rim.
5–7 colours, no gradients; the accent at most twice. Outlines by level: the silhouette
heaviest, inner parts about 2/3 of it, where parts merge into one mass the outline goes around
the mass only. It must read without its words.

## Emoji / sticker

A round face or object filling 90% of a square, a thick dark outline (about 1/16 of the size)
or a white sticker rim (1/12) around the whole silhouette, 2–3 tones per colour (base, shade,
highlight) from one light at the top left, big simple features. Expressions change the eyes,
brows and mouth only; the head stays the same so a set matches.

## Layered scene

Sky, far, middle and near layers as separate groups, each paler and less detailed the further
it is; the subject on the near layer. Layers can then slide at different speeds (parallax).
