# Drawing: illustrated characters and scenes

How to make a mascot, a character for a rig, or an illustrated scene look finished: pick one
style, build it from lit pieces instead of guessed curves, and judge it on the QA board, not by
a glance. Use it with `drawing/process` (the steps), `drawing/construct` (anchors, capsules,
mirrors) and `drawing/direction` (the look before the build).

## Pick one style

| Style | When | Build it with | Numbers that make it |
|---|---|---|---|
| Clay plush (2.5D, lineless) | mascots, app characters, "3D-ish" | `art.sphere` per body mass, `art.eye`, `art.shadow`; no outlines | 4-stop gradient from one light; a warm bounce colour on the shadow side; eyes 5 layers; a contact shadow at 20% |
| Rim-lit rig | characters that will be animated, dark stages | `art.capsule` limbs in named groups with pivots at the joints, `art.rim` on each mass | one cool rim on one side, one warm on the other; back limbs 15–20% darker than front ones |
| World scene | hero banners, game backgrounds | 4–5 depth groups (Far, Mid, Near, Front, Light), wide gradients, a few simple actors | far layers low contrast and cooler; contrast and detail grow toward the front; light rays at 10–20% opacity |
| Outlined cartoon | editorial, explainers, product scenes | SVG with one warm dark ink colour in 2–3 stroke weights | outer outline thickest, inner details thinnest; flat fills plus one cel shade |
| Cel sticker | stickers, emoji, badges | the character, then a white border around the whole silhouette | border 6–10% of the size; one-light cel shading; at most 8 colours |
| Brush doodle | playful, hand-made | filled brush shapes (no strokes), fill offset from the ink a little | ink widths vary along a line; hatching at one angle for shade |
| Draw-on line | whiteboard, "draw itself" reveals | strokes only, grouped in the order they appear; trim keys per group | stagger 0.1–0.2 s; the whole reveal 1.5–3 s |

Default to clay plush for a mascot and rim-lit rig for an animated character, unless the request
or the artboard (`egg_inspect` section `style`) says otherwise. Never mix two styles in one
drawing.

## Build it from pieces

In `egg_run_script`, the `art` library writes the pieces as SVG and `art.place` imports them as
one group (`reference/scripting`). One light for everything: pass the same `light` to every
piece. Name every piece; `r.parts` gives their ids.

```egg-luau
local blue = "#3b82f6"
local r = art.place{x=80, y=20, width=240, height=260, name="Blob",
  art.shadow{id="Shadow", cx=120, cy=246, rx=72},
  art.capsule{id="ArmL", x1=46, y1=150, r1=13, x2=20, y2=196, r2=11, color=art.shade(blue, 0.2), stroke=false, pivot="46,150"},
  art.capsule{id="ArmR", x1=194, y1=150, r1=13, x2=220, y2=196, r2=11, color=art.shade(blue, 0.2), stroke=false, pivot="194,150"},
  art.sphere{id="Body", cx=120, cy=134, r=92, color=blue, stroke=false},
  art.rim{id="Rim", cx=120, cy=134, r=92, color="#dbeafe", opacity=0.7},
  art.eye{id="EyeL", cx=92, cy=116, r=18, look={0.2, 0.1}, stroke=false},
  art.eye{id="EyeR", cx=148, cy=116, r=18, look={0.2, 0.1}, stroke=false},
}
egg.add_animation{name="idle", seconds=2.4, loop="loop"}
for _, k in ipairs({{0, 1}, {1.2, 0.97}, {2.4, 1}}) do
  egg.add_key{animation="idle", id=r.parts.Body, property="scale_y", time=k[1], value=k[2], ease="ease"}
end
```

The pieces:

- `art.sphere{id, cx, cy, r, color, light}`: a lit ball (highlight, colour, shade, core shadow).
- `art.rim{id, cx, cy, r, color, opacity, thickness, light}`: a crescent of light on the side
  away from the key light, inside the ball.
- `art.eye{id, cx, cy, r, iris, look}`: white, iris, pupil and two glints; `look` aims it.
- `art.capsule{id, x1, y1, r1, x2, y2, r2, color, pivot}`: a limb with no seam at the joint.
- `art.shadow{id, cx, cy, rx, ry, opacity}`: the contact shadow that grounds a character.
- `art.pixels{id, x, y, size, palette, rows}`: a pixel sprite from rows of characters
  (`drawing/pixel-art`).
- `art.group{id, pivot, ...}` nests pieces; `art.mix`, `art.shade`, `art.tint` make a ramp from one
  colour. Anything else: write the SVG yourself (`drawing/svg-markup`) and add it as a string.

Build back to front: stage, far limbs (darker), body, face, near limbs and props, light effects.

## Judge it on the QA board

After each pass, `egg_render { qa: true }`: one picture of four panels and a scorecard.

- **A composition**: thirds, the subject's box (cyan) and centre of mass (magenta). The subject
  should span 45–94% of the artboard, keep 3% free at every edge, and sit near the middle.
- **B values**: the drawing in grey. If parts merge in grey, they merge in colour too: separate
  them with a value step, not a hue.
- **C silhouette**: the subject as ink. A good one reads with no detail: pose, head, the prop.
- **D zoom**: the weakest text, else the face. Eyes, joints and edges must be clean up close.

The scorecard measures what the panels show: how much of the outline is lost against the
background (on light and dark UI when the background is see-through), the value range, every
text's contrast (4.5:1, 3:1 for large text), size, margin, balance and the geometry lint.
Backdrops (big shapes named background, sky, ground, stage...) and UI (badge, pill, label, button,
hud...) are left out of the subject, so name them that way. Ship on PASS, or on a WARN you can
explain (a flat style has few values; a sticker for dark UI loses its edge on light UI).
`egg_lint_drawing` reports the same findings as text.

## What makes it look cheap

- Flat circles with a gradient "for depth" from a different light on each part.
- Eyes as two black dots, or highlights that face different ways.
- Black outlines on a lineless style, or a lineless part in an outlined drawing.
- Limbs as rotated rectangles with a visible joint; use capsules.
- A character floating: no contact shadow, or a shadow that does not touch.
- The same value for body, limbs and background (C and B panels show it at once).
- A glow, a gradient background and a centred character on a dark void (`drawing/defaults-to-avoid`).
