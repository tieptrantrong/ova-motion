# Rigging: bones, skin, IK, constraints

## Bones

`egg_add_bone` adds a bone at `x`, `y` with a `length` and `rotation` (degrees). A child bone
(`parent` = the bone before it) starts where its parent is placed in the parent's space: for a
chain, put the child at `x` = the parent's length, `y` = 0. Animate a bone's `rotation` to pose.

## Skin

`egg_bind_skin` binds a shape to bones so it bends with them; weights come from each vertex's
distance to the bones. Rectangles and other basic shapes become pen paths first (more points bend
more smoothly; draw the limb as a path with several points along it if it must curve).

## IK

`egg_add_ik` makes a chain of bones (parent first) reach for a target shape; move or animate the
target and the chain follows. `mix` 0..1 blends with the bones' own rotations.

## Constraints

`egg_add_constraint` on any shape: `translation`, `rotation`, `scale`, `transform` (copy those
from the target), `distance` (stay `distance` px away: `closer` keeps it within, `further` keeps
it out, `exact`), `follow_path` (ride the target's outline at `percent` 0..100, `orient` to turn
with it). `strength` 0..1 mixes with the shape's own transform. Animate `percent` through the
follow-path for motion along a curve.
