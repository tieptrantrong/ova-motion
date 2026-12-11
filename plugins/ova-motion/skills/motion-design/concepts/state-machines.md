# State machines

A state machine decides what plays from **inputs**. The app sets inputs; **listeners** set them
from the pointer. Make one with `egg_add_state_machine` and the names of the animations to use as
its first states (the first one is where it starts).

## Inputs

`egg_add_input` kinds: `bool` (on/off: hover, toggled), `number` (progress, a level), `trigger`
(a one-off: tap, shake). A trigger is true for exactly one step, then cleared, used or not.

## States and transitions

- A state plays an animation (`egg_add_state` with `animation`, optional `speed`), or **blends**
  several by a number input (`blend_input` plus `blend: [[value, animation], ...]`), e.g. a gauge
  from 0 to 100.
- `egg_add_transition` goes `from` a state (or `"any"`) `to` another, when its condition holds:
  a bool input equals `value`, a number input compared with `cmp` (`eq`, `ne`, `lt`, `le`, `gt`,
  `ge`) to `value`, or a trigger fired. `seconds` is the cross-fade between the two animations.
- `egg_edit_transition`: cross-fade, ease, `exit_time` (0..1: wait until that much of the source
  animation has played; only for a source that plays one animation), disabled.
- `egg_edit_state` renames, changes the animation or speed, or sets the start state.

How they play:

- **Speed multiplies.** A state plays its animation at the animation's own speed times the
  state's `speed`; a negative speed plays it backwards.
- **Exit time on a loop** waits for that point in the *current* loop, and whatever the step ran
  past it carries into the next state, so a chain of states joined by exit times stays in step.
- **Blends mix in turn, from the first entry.** Between two values the two neighbours mix, each
  applied over what is there, starting from the first (lowest) entry's pose: two entries give an
  exact in-between, more entries do not (see `reference/pitfalls`). Several animations at the
  **same** value all play fully there, one after the other (an "energy 100" that both sways and
  bounces), so give them different properties.

Every way out of a state needs a transition back if it should return: hover in **and** hover out.
`egg_remove_from_machine` removes a state, transition, input, listener or layer (or, with kind
`machine`, the whole machine).

## Layers

Each **layer** runs its own states at the same time as the others: one layer for hover, another
for a pressed look, another for an idle loop. Later layers win where two animate the same
property, so give each layer its own properties. `egg_add_layer`, then pass `layer` to
`egg_add_state` and `egg_add_transition`. Inputs and listeners are shared by all layers.

## Listeners

`egg_add_listener`: when the pointer does `event` on a shape, set a bool or number input to
`value`, or fire a trigger. Events: `enter`, `exit`, `down`, `up`, `click`, `move`, `drag`, and
keys as `key-down:<key>` / `key-up:<key>`. `down` hits the topmost shape under the pointer; `up`
goes to whatever got the `down` (so a press released outside still ends); `click` needs `down`
and `up` on the same shape. Listen on the shape people see; a transparent shape on top takes the
pointer instead.

## How one step runs

Time advances; then transitions are tried: **"any" transitions first**, then the current state's,
in order; the first whose condition holds starts, and the destination becomes the current state
at once while the old one fades out. A running cross-fade blocks new transitions. Several instant
transitions can chain in one step.

## Check

Run `egg_validate`: it reports unreachable states, states that play nothing, unused inputs,
exit times that cannot apply, and transitions that can never fire. Fix warnings unless the
person asked for exactly that.
