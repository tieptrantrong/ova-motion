# Drawing: styles

Each style is a short set of measurable rules. Pick one per drawing (or the one the artboard
already uses) and keep every part to it.

## Line icon

The Lucide rules, scaled: on a 24 x 24 grid, 1 px margin, **2 px stroke** (at 48 px use 4),
round caps and joins, strokes centred, no fill, corner radius 2 (1 for parts under 8 px),
simple geometry, balanced optical weight. A set of icons shares all of these. Draw each icon
in its own 24 x 24 group (or scale: size x, stroke x/12).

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

## Character / mascot

Big head (1/2 to 1/3 of the height), simple body, big eyes with a highlight dot, a few facial
features, thick shapes. Build from circles and rounded rectangles (`drawing/construction`); each
moving part a group (`drawing/animation-ready`).

## Geometric logo

Few shapes on a grid, combined with `egg_boolean`; strong silhouette that works in one colour
and small; the name as a text shape beside or below, with clear space around both.

## Layered scene

Sky, far, middle and near layers as separate groups, each paler and less detailed the further
it is; the subject on the near layer. Layers can then slide at different speeds (parallax).
