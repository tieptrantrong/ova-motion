# Drawing: ready to animate

egg is an animation tool: a drawing is only done when the parts that should move can move.

## Groups

- One **named group per moving part**: `Head`, `Body`, `ArmL`, `ArmR`, `LegL`, `LegR`, `Tail`,
  `EyeL`, `EyeR`, `Mouth`, `Wheel`, `Cloud1`... Its pieces go inside.
- Parts that move together nest: `Head` holds `Eyes` and `Mouth`, so turning the head carries
  the face.
- Names in TitleCase, unique, describing the part (not "Group 12").

## Pivots

Rotation and scale turn around a shape's centre by default. For a part that swings from a
joint (arm from the shoulder, door from its hinge, a needle from its end):

1. make the part a group whose top-left (its origin) sits at the joint;
2. place the pieces inside it relative to that origin;
3. `egg_set` the group's `pivot` to `"origin"`.

Then keying the group's `rotation` swings it from the joint.

The pivot can also go on a side or corner of the box (`"left"`, `"bottom"`, `"top-right"`, ...)
or on any point of the shape's own space (`[x, y]`): a door made of one rectangle swings from
`"left"`, a pendulum from `"top"`. Setting the pivot never moves the shape (its x, y and position
keys are adjusted), so it can be set before or after animating. A group's pivot stays where it is
when children are added; a shape's pivot keeps its place in the box when it is resized.

## Faces

- Eyes as separate shapes or groups (`EyeL`, `EyeR`), so a blink is a `scale_y` key to 0.1 and
  back; a lid is a shape of the face colour above the eye that moves down.
- Mouth shapes for talking: separate groups (`MouthClosed`, `MouthOpen`) shown and hidden with
  `opacity` keys, or one path changed by keys.

## Swapping drawings

A change of shape that a rotation cannot make (an open hand that closes, a mouth that opens, a
side view that turns to the front) is two drawings in the same group, one shown at a time:

- draw both poses, the second with `opacity` 0, as siblings with clear names (`HandOpen`,
  `HandPoint`; `Smile`, `MouthOpen`);
- key both `opacity` tracks with `ease: "hold"` at the moment of the swap (1 → 0 on one, 0 → 1
  on the other), so they switch in one frame instead of fading through each other;
- turn or tilt the part as well by rotating the group around its joint (`Pivots`), and hold a
  pose by keying the same value twice (at 1.5 s and 1.9 s), not with one key;
- key the swap back in every animation that can interrupt it, so no state is left showing the
  wrong drawing.

`recipes/rigged-character` opens the mouth this way in its wave and jump.

## Strokes and fills

- Keep lines that should draw themselves as strokes (not outlined): animate `trim.end`.
- Keep colours that should change as solid fills on one shape (one key per colour).

## Layering instead of clipping

Hide what is behind by order, not by clip paths: the far arm is a group drawn before the body.
A part that must be cut (a character behind a window) can use a mask, but parts that move are
easier as layers.

## Bones

For limbs that bend (tails, tentacles, arms), draw the limb as one path with several points
along it, then `egg_add_bone` a chain and `egg_bind_skin` (see `concepts/rigging`). Basic
shapes are turned into paths when skinned; more points along the length bend more smoothly.

## Check

`egg_inspect` `section: "shapes"` lists groups and parents: every moving part should be one
named group. `egg_lint_drawing` notes unnamed groups and loose shapes.
