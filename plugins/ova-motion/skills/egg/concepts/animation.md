# Animation

An **animation** has a length in seconds and a loop mode: `oneshot` (plays once and holds the
last frame), `loop`, or `pingpong` (forward then back). It holds **tracks**: one shape property
each, with **keys** (a value at a time, and the ease into the next key).

## Keys

`egg_add_key` with `animation`, shape `id`, `property`, `time`, `value`, `ease`:

- properties: `x`, `y`, `rotation` (degrees), `scale_x`, `scale_y`, `opacity` (0..1), `fill`,
  `stroke` (colours as `#hex`), `stroke_width`, `radius`, and `trim.start`, `trim.end`,
  `trim.offset` for strokes with a trim;
- ease: `linear`, `hold` (jump at the next key), `ease` (in and out, the default), `ease_in`,
  `ease_out`, `spring` (overshoots and settles).

Values are absolute (not offsets): to move a shape 50 px right, key its current `x` at the start
and `x + 50` later. A property with one key stays at that value for the whole animation. Key the
start **and** the end of a change; the first key also sets where it starts.

Keys at the same time on the same property replace each other. `egg_remove_keys` removes a
shape's keys (all, one property, or the key at a time).

## Changing an animation

`egg_edit_animation` renames it, sets its length, loop mode and fps. Keys past a shorter length
stay but never play. `egg_remove_animation` deletes it; states that played it play nothing.

## Events

`egg_add_event` makes an event the app hears (for sounds, haptics, analytics); with `animation`
and `time` it is keyed, so it is reported each time playback passes that point. A listener or
state machine can also report it.

## Which animation plays

Without a state machine an app plays animations by name. With one, states choose (see
`concepts/state-machines`). An `idle` animation with no keys is a normal way to say "at rest".
