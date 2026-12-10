# Recipe: a loading spinner

A ring whose stroke is trimmed to a quarter, turning forever. No state machine: apps play the
`spin` animation by name. Rotation turns around the shape's centre.

```egg-call
{ "tool": "egg_apply", "args": { "steps": [
  { "tool": "egg_add_shape", "args": { "kind": "ellipse", "x": 130, "y": 130, "width": 60, "height": 60, "name": "Ring" } },
  { "tool": "egg_set_fill", "args": { "id": "$1", "type": "none" } },
  { "tool": "egg_set_stroke", "args": { "id": "$1", "color": "#6366f1", "width": 6, "cap": "round", "trim_start": 0, "trim_end": 0.25 } },
  { "tool": "egg_add_animation", "args": { "name": "spin", "seconds": 1, "loop": "loop" } },
  { "tool": "egg_add_key", "args": { "animation": "spin", "id": "$1", "property": "rotation", "time": 0, "value": 0, "ease": "linear" } },
  { "tool": "egg_add_key", "args": { "animation": "spin", "id": "$1", "property": "rotation", "time": 1, "value": 360, "ease": "linear" } }
] } }
```

Variations: key `trim.end` from 0.1 to 0.9 and back (`pingpong`) for an arc that grows and
shrinks; a faint full ring under it (same ellipse, stroke `#6366f133`, no trim) as the track.
Use `linear` for steady turning: any other ease slows down at every loop.
