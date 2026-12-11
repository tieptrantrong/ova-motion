# Shapes

## The tree

The artboard holds a tree. **Groups** collect shapes; **frames** are groups with a size that can
clip their content and lay out their children (see `concepts/layout`). Children are drawn after
(above) their earlier siblings: the last child is on top. `egg_arrange` moves a shape to the
front, back, up, down, an index, or into another parent (`"parent": "root"` for the top level).

`egg_group` puts shapes into a new group (or frame) and `egg_ungroup` dissolves one, keeping
the children where they are. `egg_duplicate` copies a shape with its children, `count` times,
each copy shifted by `dx`, `dy` (for rows of dots, grids, repeated stripes).

`egg_add_shape` kinds: `rect`, `ellipse`, `triangle`, `polygon`, `star`, `frame`, `group`, `text`.
`parent` puts it inside a group or frame; its `x`, `y` are then local to that parent.

`egg_set` changes one property: `x`, `y`, `w`, `h`, `rot`, `sx`, `sy`, `opacity`, `radius`
(rectangle corners), `sides` and `inner` (polygon and star; `inner` is the star's inner radius
0..1), `arc_start`, `arc_sweep` (ellipse arcs, degrees), `fill`, `stroke`, `name`, `text`.

## Paths

`egg_add_path` takes points `[x, y]` (corners) or `{x, y, ix, iy, ox, oy}` where `ix, iy` and
`ox, oy` are the in and out handles **relative to the point**, as in any pen tool. `closed: true`
joins the last point to the first. `egg_path_op` turns a basic shape into an editable path
(`flatten`), a stroke into a filled outline (`outline_stroke`), reverses or simplifies a path.
`egg_boolean` combines shapes: `union`, `subtract` (first minus the rest), `intersect`, `exclude`.

## Paint

- `egg_set_fill`: `solid` with `color`; `linear` from `from` to `to`, `radial` around `center`
  with `radius`, `sweep` around `center`. Gradient points are **fractions 0..1 of the shape's
  box** (`[0, 0]` top-left, `[1, 1]` bottom-right) and stops are `[[offset, "#hex"], ...]` with
  at least two. `none` removes the fill.
- `egg_set_stroke`: colour, width, cap, join, align (center, inside, outside), dash lengths, and
  **trim** (`trim_start`, `trim_end`, `trim_offset`, 0..1 of the outline) to draw part of a path;
  animate `trim.end` for a line that draws itself.
- A **solo** group shows one child at a time (swappable parts: mouths, hair, icons): `egg_set` `solo` true, then `active` a child; an animation switches by keying each child's `layout.collapsed` (1 hidden, 0 shown, ease `hold`).
- `egg_set_effects`: drop shadows, inner shadows, blur and `feather` (the fill itself goes soft: glows, soft light, frosted glass); the list replaces the old one.
- `egg_set_look`: blend mode; `mask: true` makes a shape mask the siblings above it; `clip: true`
  on a group or frame hides what spills out; `hidden`, `locked`.

## Text

Add with `egg_add_shape` kind `text` and `text`. `egg_set_text` changes content, font, size,
weight (100..900), italic, underline, strike, align, `line_height` (a multiplier),
`letter_spacing` (px) and `auto`: `width` grows to fit, `height` wraps at the box width, `fixed`
keeps the box. Fill colour is `egg_set` `fill`. A box that grows to fit has no room to align
in: for centred text give `auto` `height` (or `fixed`) with the align, then `egg_set` `w`. A label
centred in a button or tab: make the text the button's full size, `auto` `fixed`, `align`
`center`, `valign` `middle`; never place it by a guessed `y`. Text
is drawn in Inter unless a font is added with `egg_add_font` (Google Fonts).

## Import

`egg_import_svg` turns SVG markup into shapes (paths, groups, gradients, clip paths, simple
filters). Use it for logos and icons instead of tracing them point by point.
