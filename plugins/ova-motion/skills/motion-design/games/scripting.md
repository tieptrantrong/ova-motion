# Games: the rules in a node script

A node script is Luau that runs inside the artboard: it keeps the game's state, steps it every
frame, draws what moves in great numbers (bullets, blocks, sparks) and writes what the scene
shows into the view model. Add it with `egg_add_script`; it runs for a second and returns its
errors and `print` output. A whole game: `recipes/pixel-game`.

## The shape of a script

```
return function()
  return {
    init = function(self) end,                      -- once, before the first frame
    advance = function(self, seconds) return true end,  -- every frame; true keeps it running
    draw = function(self, renderer) end,           -- after advance, in the layer's space
    pointerDown = function(self, event) end,        -- event.position, in the layer's space
    pointerMove = function(self, event) end,
    pointerUp = function(self, event) end,
  }
end
```

- `context:getNumber(name)`, `getBool`, `getString` read view model properties and the state
  machine's inputs (what listeners set from keys and presses); `setNumber`, `setBool`,
  `setString` write view model properties; `context:fire(name)` fires a trigger.
- Drawing: `Path.new()`, `p:moveTo(Vector.xy(x, y))`, `lineTo`, `cubicTo`, `close`;
  `renderer:drawPath(p, Paint.with({color = Color.rgb(r, g, b), style = "fill"}))`;
  `renderer:save()`, `translate`, `rotate`, `scale`, `restore`. `draws` on `egg_add_script`
  is how many paths a frame may draw: one path per colour per thing; raise it for particles.
- Keep drawn shapes for what the script cannot draw well (characters, text, the HUD): move them
  by binding a property the script writes (`egg_bind` `hero_y` to the hero's `y`).

## Patterns

- **Fixed step**: add `seconds` to an accumulator, step `1/60` at a time in a `while` loop,
  at most 5 steps a frame. The same input then plays the same at any frame rate.
- **Edge of a press**: keep last step's value; pressed = held now and not before.
- **Seeded random**: `seed = (seed * 1103515245 + 12345) % 2147483648`, then
  `seed / 2147483648`; reset the seed on restart for a replayable round.
- **Hits**: boxes overlap when `a.x < b.x + b.w and b.x < a.x + a.w` and the same for y;
  circles when the squared distance is under the squared sum of radii. Forgive a few pixels on
  the player's box.
- **Lists of things**: a table of small tables; walk it backwards to remove while looping.
- **Tile maps**: rows of characters (`"#..#"`), a tile is `rows[ty]:sub(tx, tx)`; a cell is
  `(math.floor(x / T) + 1, math.floor(y / T) + 1)`.
- **Round state**: `reset` puts everything back; `over` stops the step but still reads input
  to restart.
- **Pixel crisp**: round positions to whole pixels when drawing (`math.floor(x + 0.5)`).
- **Write once a step**: set the view model at the end of `advance`, not inside loops.

## Check

`egg_add_script` must say "no errors". Then `egg_render { played: true, time: 3 }` (the
machine and the scripts run for 3 s; plain `egg_render` shows the scene still), a filmstrip with
`machine` and `steps` to press keys, and `egg_play` to play it. A script cut off for running too long (a loop that never
ends) shows as an error: keep each step small.
