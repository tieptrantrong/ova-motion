# Pitfalls

Things that look right and do not work.

- **One key per property and nothing happens.** A property with a single key holds that value
  for the whole animation. Key the start and the end.
- **Returning to a state does not restore the look.** A state only sets what its animation keys.
  Give the resting state (`idle`) keys for every property the other states change.
- **A transition without a condition** fires at once, every step: the machine leaves that state
  immediately. Give each transition a condition (or an `exit_time` to wait for the animation).
- **Hover in without hover out.** Every bool you set on `enter` needs the opposite on `exit`, and
  a transition back.
- **Listening on the wrong shape.** The topmost shape under the pointer takes `down` and `click`.
  A label, an icon or a transparent overlay on top of a button swallows them: listen on a group
  that holds both, or on the top shape.
- **Moving a child of an auto layout frame.** Its `x`, `y` are ignored; change the layout, its
  order (`egg_arrange`) or make it `absolute` with `egg_set_layout_item`.
- **Gradients in pixels.** Gradient points are fractions 0..1 of the shape's box, not pixels.
- **Rotating around a corner.** Rotation is already around the centre; do not move the shape to
  compensate.
- **Easing a looping spin.** Use `linear` keys for anything that turns or scrolls continuously.
- **Two layers animating the same property.** The later layer wins; split properties between
  layers.
- **Setting speed twice.** A state's `speed` multiplies the animation's own: 2 on both is 4x.
- **Expecting a straight average between later blend entries.** Each side mixes in turn from the
  first entry's pose: with entries 0, 10, 20 keying x = 0, 100, 400, the value 15 gives 225, not
  250. Need exact in-betweens? Use two entries per blend, or animations that key different
  properties.
- **Two blend entries at one value moving the same property.** Both play fully there, the later
  one winning; give each its own properties.
- **Binding item fields outside the repeater.** `@field` only works on shapes inside the group
  given to `egg_repeat`.
- **Formulas with `value`.** The variable in a binding formula is `x`.
- **Ids from one artboard in another.** Ids change between projects; look them up with
  `egg_inspect` each time.
- **Handing over an SVG as if it were the runtime.** `egg_export_video` with an `.svg` out writes
  one SVG that plays, clicks and hovers included, and lists what it drops: drags, sound, typing,
  a view model an app sets. Read that list; when it matters, hand over the runtime file
  (`egg_bake`) or `egg html5` instead.
