# Recipe: an on/off switch

A pill-shaped track with a round knob. Clicking flips the bool input `on`; the `on` state slides
the knob right and turns the track green. The app can also set `on` itself.

```egg-call
{ "tool": "egg_apply", "args": { "steps": [
  { "tool": "egg_add_shape", "args": { "kind": "rect", "x": 100, "y": 100, "width": 64, "height": 36, "fill": "#cbd5e1", "name": "Track" } },
  { "tool": "egg_set", "args": { "id": "$1", "property": "radius", "value": 18 } },
  { "tool": "egg_add_shape", "args": { "kind": "ellipse", "x": 104, "y": 104, "width": 28, "height": 28, "fill": "#ffffff", "name": "Knob" } },
  { "tool": "egg_set_effects", "args": { "id": "$3", "effects": [{ "kind": "shadow", "dy": 2, "blur": 4, "color": "#00000040" }] } },
  { "tool": "egg_add_animation", "args": { "name": "off", "seconds": 0.25, "loop": "oneshot" } },
  { "tool": "egg_add_key", "args": { "animation": "off", "id": "$3", "property": "x", "time": 0.25, "value": 104, "ease": "ease_out" } },
  { "tool": "egg_add_key", "args": { "animation": "off", "id": "$1", "property": "fill", "time": 0.25, "value": "#cbd5e1" } },
  { "tool": "egg_add_animation", "args": { "name": "on", "seconds": 0.25, "loop": "oneshot" } },
  { "tool": "egg_add_key", "args": { "animation": "on", "id": "$3", "property": "x", "time": 0.25, "value": 132, "ease": "spring" } },
  { "tool": "egg_add_key", "args": { "animation": "on", "id": "$1", "property": "fill", "time": 0.25, "value": "#22c55e" } },
  { "tool": "egg_add_state_machine", "args": { "name": "switch", "states": ["off", "on"] } },
  { "tool": "egg_add_input", "args": { "machine": "switch", "name": "on", "kind": "bool" } },
  { "tool": "egg_add_transition", "args": { "machine": "switch", "from": "off", "to": "on", "input": "on", "value": true } },
  { "tool": "egg_add_transition", "args": { "machine": "switch", "from": "on", "to": "off", "input": "on", "value": false } },
  { "tool": "egg_add_listener", "args": { "machine": "switch", "id": "$1", "event": "click", "input": "on", "value": "toggle" } }
] } }
```

The knob is drawn above the track and is inside its area, so a click on the knob does not reach
the track's listener. Add the same listener on the knob, or group the two and listen on the group.
