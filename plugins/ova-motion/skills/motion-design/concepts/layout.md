# Layout

## Auto layout

`egg_set_layout` turns a frame (or the whole artboard: `"id": "artboard"`) into an auto layout
that places its children: `row`, `column`, `grid`, `stack` (on top of each other), or `none`.

- `gap`: `[between items, between rows]` (one number for both);
- `padding`: `[left, top, right, bottom]` (one number for all sides);
- `pct_gap` / `pct_padding`: those numbers are percent of the container instead of points;
- `align`: `[x, y]` from 0 (start) to 1 (end), `[0.5, 0.5]` centres;
- `distribute`: how items spread along the row / column: `packed` (default), `between`,
  `around`, `evenly`; `reverse`; `wrap`; `clip`; `scroll`;
- `animate`: seconds the children glide to their new places and sizes when the layout changes
  (a screen resized, an item hidden);
- `width`, `height` of the container: `hug` (fit the children), `fill` (take the parent's
  space), a number in px, or `"50%"`.

Children of a layout frame follow it; their own `x`, `y` no longer matter.
`egg_set_layout_item` sets how a child sits: `width`/`height` as `hug`, `fill`
(`{"fill": 2}` takes twice the share), px or percent; `margin`; `hidden: true` collapses it
(it takes no room); `absolute: true` takes it out of the flow (pin it with `egg_pin`).

A text in a layout whose `auto` is `height` wraps at the width it gets and its box grows to hold
the lines (as in CSS); with `auto` `width` it stays on one line. It is never stretched.

## Constraints

`egg_pin` says where a shape stays when what holds it changes size: `horizontal` `left`,
`right`, `center`, `stretch` (left and right) or `scale`; `vertical` `top`, `bottom`, `center`,
`stretch` or `scale`. What it is measured against depends on where the shape is:

- a layer on the artboard: the screen, when it is bigger or smaller than the design (the
  artboard's fit must be `layout` or `expand`); `safe: true` keeps clear of notches;
- a child of a frame without layout: the frame, when the frame is resized;
- an absolute child of an auto layout: the layout's sides (`left`/`right`/`stretch`,
  `top`/`bottom`/`stretch`).

A child that flows in a layout has no constraints: the layout places it. A header bar pinned
`stretch` keeps full width.

## Screens and breakpoints

`egg_set_screens` says how the artboard meets screens of other sizes: `fit` `layout` for
responsive UI (the artboard takes the screen's size and layouts reflow), `expand` for games,
`contain` to scale it with bars around. `egg_set_layout` on the artboard sets `layout` for you
when no fit is set. `breakpoints: "default"` adds Phone landscape and Tablet.

`egg_breakpoint_value` changes one layer on one breakpoint only: a row that becomes a column on
phones is `"prop": "layout.direction", "value": 1` there (0 row, 1 column); `layout.collapsed`
`1` hides a layer on that screen; `layout.gap_x`, `layout.pad_left`... change spacing; `"id":
"artboard"` changes the artboard's own layout (more padding on a tablet).

The default breakpoints: the base design is the phone held upright; **Phone landscape** is a
short side under 600 and wider than tall; **Tablet** is a short side of 600 or more, which
includes desktops.

## Designing for every screen

- **Phone first**: design at 390 x 844 and let breakpoints hold only what changes on bigger or
  sideways screens. Layouts place everything; nothing is placed by `x`, `y`.
- **Fill and hug**: what should share the width is `fill` (also on the frame's own layout, or a
  new frame keeps its fixed width); what fits its content is `hug`. A frame that only places its
  children is see-through (`egg_add_shape` `fill: "none"`; a new frame is white).
- **Backgrounds**: a full-screen layer that was on the artboard before its layout is pinned to
  every side and grows with the screen.
- **Text and targets**: text wraps, it never shrinks; body text 14 points or more, labels 12 or
  more on every screen; anything pressed at least 44 x 44.
- **Wide screens**: lines much longer than about 70 characters are hard to read; use more
  columns or more padding on a Tablet instead of stretching text.
- **Check**: `egg_render` `screen` (`"phone"`, `"phone landscape"`, `"tablet"`, `"desktop"` or
  `[w, h]`) shows one screen and names its breakpoint; `"all"` shows all four side by
  side. `egg render file.eggproj --screen 820x1180` does it from a terminal. A worked example is
  `recipes/responsive-layout`.
