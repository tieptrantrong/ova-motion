# Drawing: construct, do not guess

Drawings go wrong when every point is typed by hand: eyes a little off the line, a leg that
does not touch the body, a right ear that is not the left one turned over, shading that comes
from three directions. Precise drawings are **constructed**: a few anchors and radii, and every
shape derived from them by a relation (joins these two circles, the same on the other side,
lit from the top left). The SVG import understands these relations, so write them instead of
coordinates.

## 1. Anchors first

Before any shape, write the anchors down (as an SVG comment or in your plan), in one unit `U`
(for characters: the head's height):

```
axis x=300   head c=(300,262) rx=138 ry=112   eye line y=266, eyes at axis +- 56
neck (300,372)   body: top (300,392) r78, bottom (300,492) r108   ground y=580
ear base (220,190) r50 -> tip (178,96) r12   tail base (370,556)
```

- Everything else is the anchors plus simple fractions of `U`.
- Parts that touch share an anchor: the leg's top circle sits inside the body, the ear's base
  circle inside the head. Overlap by at least the outline width so no gap shows.
- Features sit on lines: both eyes on the eye line, the nose and mouth on the axis.
- Something that starts on an ellipse's edge (a whisker, an antenna) starts at
  `x = cx - rx * sqrt(1 - ((y - cy) / ry)^2)` plus a few px inside, never at a guessed x.

## 2. Construction markup

`egg_import_svg` turns these into ordinary shapes:

| Markup | Makes |
|---|---|
| `<capsule x1 y1 r1 x2 y2 r2/>` | two circles joined by their outer tangents: limbs, ears, tails, horns, petals, tapered strokes. `r2` defaults to `r1`. |
| `<curve points="x,y x,y ..." closed="true"/>` | a smooth curve through every point (hair, clouds, leaves, a back's line). Open curves have no fill unless given one. `tension` (default 1) loosens or tightens it. |
| `<arc cx cy r start end/>` (or `rx ry`) | part of a circle or ellipse, angles in degrees, 0 at 3 o'clock, 90 at 6 o'clock: smiles (`0` to `180`), brows, eyelids. No fill unless given one. |
| `mirror="x"` (or `"x:300"`, `"y:200"`) | a mirrored copy right after the element, across the middle of the drawing or the given line. `EyeL` becomes `EyeR`, `EarLInner` becomes `EarRInner`; `mirror-id` names the copy. Draw one side only. |
| `shade="#hex"` on a filled shape | cel shading: the shape in the shade colour, its lit copy shifted toward the light, both clipped to the shape, the outline on top. The part becomes a group named by its id. |
| `light="dx,dy"` or `light="top-left"` | where the light comes from (on the `<svg>` for the whole drawing, or on a group or shape). Mirrored copies keep the same light. |
| `inside="Id"` | moves the element into the shaded part `Id`: clipped to it and under its outline (a belly patch, stripes, an inner ear, a pupil's shine). |
| `cut="Id"` | the shape is not drawn: it is cut out of the shape `Id` in the same group, a real hole the background shows through (leaf slits, a bite, a keyhole, a crescent). Works with `mirror`. |
| `pivot="x,y"` | on an element with an id: that part turns and scales around this point. |
| `physics="float Sea 0.3"` | on an element with an id: what holds it up (`on`, `stand`, `float`, `in`, `hang`, `touch`, `fly`), checked by the lints (`drawing/physical`). Mirrored copies relate to the other side's part. |

## 3. Rules that keep it exact

- **One side, then `mirror`.** Draw left parts with ids ending in `L` and mirror them; never
  type the right side.
- **One light** on the root `<svg>` (`light="-12,-12"` for a 600 px character, about 2% of its
  size), one outline colour and width for every part, one shade colour per base colour
  (the base, darker and a little more saturated).
- **Joints are anchors.** A limb is a capsule from the joint to the end; its pivot is the
  joint. Heads turn at the neck, ears at their base, tails at their root, the whole character
  at the middle of its feet.
- **Order is depth.** Far parts first (tail, far limbs, ears before the head), then the body,
  then near limbs, then the face.
- **Group by what moves together.** Ears and the face go inside `Head`; paws inside their leg.
- **Holes are cuts, never paint.** A slit or hole drawn in the background colour shows as a
  stripe the moment it crosses an edge or the background changes; `cut` it instead.
- Plain shapes still work: use `circle`, `ellipse`, `rect rx`, `path` beside the markup.

## 4. Proportions

Start from these, in head heights `U`:

| Kind | Proportions |
|---|---|
| Sitting mascot (cat, dog, bear) | head 1.25 U wide; body a capsule from r 0.7 U under the chin to r 1 U at the bottom, 1.6 U tall; front legs capsules 0.25 U wide; eyes 0.5 U apart, on the head's middle line or just below. |
| Round mascot (chick, blob, slime) | one circle body; eyes 0.4 body radius apart, a little above the middle; tiny limbs as short capsules. |
| Chibi person | 2.5 to 3 heads tall; head 1 U, body a pear 0.8 U, legs 0.7 U as tapered capsules; eyes large, on the lower half of the head; hands small mittens with a thumb. Turn it 3/4 and give it a pose: `drawing/figure`. |
| Animal from the side | body a capsule (chest bigger than hips), legs capsules from the body's lower edge, neck a capsule from chest to head; mirror nothing (the far legs are copies set back and darker). |

## 5. Check

`egg_render` the whole drawing, then zoom on joints (`node` or `region`): no gaps, no outlines
cut in half, eyes level. Run `egg_lint_drawing`. If something is off, change an **anchor**
and let the relations follow, rather than nudging one shape.

A full character with its anchors and an idle animation: `recipes/mascot`.

Example (it runs in the tests): a chick built only from relations.

```egg-call
{"tool": "egg_import_svg", "args": {"x": 100, "y": 50, "name": "Chick", "svg": "<svg width='200' height='200' viewBox='0 0 200 200' light='-8,-8'><g id='Chick' pivot='100,186'><capsule id='LegL' x1='88' y1='160' r1='4.5' x2='86' y2='188' r2='4' fill='#f08a24' mirror='x' pivot='88,160'/><circle id='Body' cx='100' cy='112' r='62' fill='#ffd34d' shade='#f2b02e' stroke='#4a3221' stroke-width='4' pivot='100,174'/><ellipse inside='Body' id='Belly' cx='100' cy='138' rx='36' ry='28' fill='#fff1b8'/><capsule id='WingL' x1='48' y1='126' r1='15' x2='34' y2='146' r2='8' fill='#ffd34d' shade='#f2b02e' stroke='#4a3221' stroke-width='4' mirror='x' pivot='48,126'/><curve id='Tuft' points='92,52 96,36 104,46 110,34 108,54' fill='none' stroke='#4a3221' stroke-width='4' stroke-linecap='round'/><g id='EyeL' mirror='x' pivot='80,100'><ellipse cx='80' cy='100' rx='7' ry='9' fill='#2b1d16'/><circle cx='77.5' cy='96.5' r='2.6' fill='#ffffff'/></g><path id='Beak' d='M90 112 L110 112 L100 124Z' fill='#f08a24' stroke='#4a3221' stroke-width='3' stroke-linejoin='round'/><arc id='CheekL' cx='72' cy='117' rx='9' ry='5' start='0' end='360' fill='#ff9a8a' fill-opacity='0.5' mirror='x'/></g></svg>"}}
```
