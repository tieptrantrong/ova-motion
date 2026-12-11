# Motion: physics in numbers

Motion reads as real when it obeys gravity, weight and momentum, even when it is exaggerated.
Do not guess the keys: work them out from a few physical numbers, then exaggerate on purpose.

## Gravity

- Pick the scale: if a person in the drawing is `H` px tall (about 1.7 m), gravity is about
  `g = 5.8 * H` px/s^2 (9.8 m/s^2). A cartoon may use 1.5–2 x that for snappier jumps.
- A fall from height `h` takes `t = sqrt(2h / g)`; a jump of height `h` goes up in the same
  time and comes down in the same time. Double the height → 1.4 x the time, not 2 x.
- **Going up slows down, coming down speeds up**: `ease_out` into the top of a jump, a short
  hang there, `ease_in` down. The landing is the fastest frame. A fall that eases out into the
  ground looks like it is lowered on a string (`egg_lint_motion` says so).
- A thrown or jumping thing moves in a **parabola**: x at constant speed (linear, the one place
  linear is right), y with the eases above. Keyed as one straight line it looks robotic.

## Contact and squash

- On landing: squash for 1–3 frames, `scale_y` 0.8–0.9 and `scale_x` 1 / `scale_y`
  (keep the volume), pivot at the bottom so the feet stay on the ground; then stretch a little
  as it recovers. Stretch along the path just before the impact.
- Things do not sink into what they stand on: give parts a `physics` relation
  (`drawing/physical`) and `egg_lint_motion` checks every frame.
- Feet that carry weight stay put while the body moves over them (no sliding); only the
  free foot moves.
- Each bounce is lower: about 50–70% of the last height for a rubber ball, 20–30% for a
  heavy one; the time of each bounce shrinks with the square root.

## Weight and momentum

- Heavy things start slowly and stop slowly (long ease, small squash, little overshoot);
  light things start and stop fast and bounce more.
- **Anticipation** before a move, opposite to it and smaller (crouch before a jump, wind up
  before a throw): 15–25% of the action's time. Big actions need more.
- **Wind-up, hit, recovery**: an action is windup (slow), the hit (2–4 frames, fastest), a hold
  of 2–4 frames on the hit for impact, then recovery (slowest).
- Nothing stops at once: the body arrives, then loose parts catch up.

## Follow-through and overlap (springs)

- Loose parts (hair, ears, tail, cloth, antenna, a flag) lag the body by 0.05–0.15 s and
  overshoot, then settle as a damped spring: each swing 40–60% of the last, 2–3 swings.
- The farther from the root, the later and larger: base, middle and tip of a tail start 0.05 s
  apart, the tip swinging most.
- Rotation of a hanging part follows the acceleration of what holds it: when the body speeds
  right, the hair swings left.

## Floating, flying, swimming

- A floating body bobs: up and down 2–4% of its height, period 2–4 s, and rolls 1–3 deg a
  quarter period later; the waterline stays on the hull (`float` relation).
- Flying things are carried by wings: the body rises on the down-stroke and sinks a little on
  the up-stroke; gliding loses height slowly.
- In water everything is slower and damped: long eases, little overshoot.

## Arcs

- Living things move in arcs: a head turning dips a little in the middle, an arm swings
  around the shoulder, a walk moves the hips up and down twice per cycle.
- Key rotation around the joint (pivots at the joints, `drawing/animation-ready`) rather
  than x and y, and the arcs come for free.

## Walk and run

- Walk cycle 1–1.2 s (two steps); the body is lowest on the contact pose and highest on the
  passing pose, 3–5% of the height; arms swing opposite to the legs.
- Run cycle 0.5–0.7 s; both feet off the ground for part of each step; the body leans forward.

Check with `egg_lint_motion` (gravity, volume, contact with the `physics` relations) and look
at a filmstrip (`egg_render { filmstrip: true }`) for arcs and spacing.
