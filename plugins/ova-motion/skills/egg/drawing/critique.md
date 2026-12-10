# Drawing: checking your work

Look after blocking in, after detailing, and before answering. Fix, then look again; two or
three rounds are usually enough.

## How to look

- `egg_render`: the whole artboard. `grid: true` overlays numbered artboard coordinates, so you
  can read where things are; `node: <id>` zooms on one part; `region: [x, y, w, h]` on an area;
  `checker: true` shows what is transparent; `compare: true` (built-in agent) shows before on
  the left and now on the right.
- `egg_render { qa: true }`: four panels (composition, values in grey, silhouette, a zoom on
  the weakest text or the face) and a PASS/WARN/FAIL scorecard of edge, values, text contrast,
  size, margin and balance (`drawing/illustrate`). Use it for characters and scenes.
- `egg_lint_drawing`: measures instead of looking. Use it every time, and rely on it when you
  cannot see images. Fix every error; read every warning. It also reports what the QA board
  measures (text contrast, a subject lost in its background, size, margin); `look: false` leaves
  that out.
- `egg_inspect` `node: <id>`: positions and sizes of one part's pieces.

## The checklist

1. **Recognisable**: at a glance, and small, is it the thing asked for?
2. **Physically possible**: parts that should touch do (arms on the body, roof on the walls);
   every object rests, stands, floats, sits in or hangs from something, as its `physics`
   relation says (lint: "rests on", "floats in", "is in"); one wind, one light, one scale
   (`drawing/physical`).
3. **Visible**: nothing is hidden under a later opaque shape or the same colour as what is
   under it (lint: "hidden under", "almost the same colour").
4. **Proportions and pose**: head to body, door to house, eyes to face, as the style wants;
   figures have a line of action, weight over a foot, tapered limbs (`drawing/figure`).
5. **Contrast**: parts separate from each other and from the background; in grey they still
   read (value differs, not only hue).
6. **Order**: back to front is right (eyes over the face, far arm behind the body).
7. **Inside the artboard** and its margin (lint: "off the artboard", "sticks out").
8. **Consistent**: one or two stroke widths, one corner style, a small palette.
9. **Aligned and spaced**: centres and edges line up where they should; even gaps in rows.
10. **On brief**: style, colours, size and place, every detail asked for, and the direction
    (`drawing/direction`); no look from `drawing/defaults-to-avoid` the brief did not ask for.
11. **Ready to animate**: each moving part is one named group, pivots at its joint
    (`drawing/animation-ready`).

When something is badly off (wrong subject, unrecognisable), redraw that part instead of
nudging it.
