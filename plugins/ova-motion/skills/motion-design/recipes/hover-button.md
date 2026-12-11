# Recipe: a button that reacts to hover and press

A rounded rectangle with a label. Hovering grows it a little and lightens it; pressing squashes
it. Three animations (`idle`, `hover`, `press`), one state machine with two bool inputs, four
listeners. `idle` keys the resting values, so coming back restores them.

```egg-call
{ "tool": "egg_apply", "args": { "steps": [
  { "tool": "egg_add_shape", "args": { "kind": "rect", "x": 100, "y": 80, "width": 160, "height": 56, "fill": "#3b82f6", "name": "Button" } },
  { "tool": "egg_set", "args": { "id": "$1", "property": "radius", "value": 14 } },
  { "tool": "egg_add_shape", "args": { "kind": "text", "x": 140, "y": 96, "width": 80, "height": 24, "text": "Start", "fill": "#ffffff", "name": "Label" } },
  { "tool": "egg_add_animation", "args": { "name": "idle", "seconds": 0.2, "loop": "oneshot" } },
  { "tool": "egg_add_key", "args": { "animation": "idle", "id": "$1", "property": "scale_x", "time": 0, "value": 1 } },
  { "tool": "egg_add_key", "args": { "animation": "idle", "id": "$1", "property": "scale_y", "time": 0, "value": 1 } },
  { "tool": "egg_add_key", "args": { "animation": "idle", "id": "$1", "property": "fill", "time": 0, "value": "#3b82f6" } },
  { "tool": "egg_add_animation", "args": { "name": "hover", "seconds": 0.2, "loop": "oneshot" } },
  { "tool": "egg_add_key", "args": { "animation": "hover", "id": "$1", "property": "scale_x", "time": 0.2, "value": 1.06, "ease": "ease_out" } },
  { "tool": "egg_add_key", "args": { "animation": "hover", "id": "$1", "property": "scale_y", "time": 0.2, "value": 1.06, "ease": "ease_out" } },
  { "tool": "egg_add_key", "args": { "animation": "hover", "id": "$1", "property": "fill", "time": 0.2, "value": "#60a5fa" } },
  { "tool": "egg_add_animation", "args": { "name": "press", "seconds": 0.1, "loop": "oneshot" } },
  { "tool": "egg_add_key", "args": { "animation": "press", "id": "$1", "property": "scale_x", "time": 0.1, "value": 0.96 } },
  { "tool": "egg_add_key", "args": { "animation": "press", "id": "$1", "property": "scale_y", "time": 0.1, "value": 0.94 } },
  { "tool": "egg_add_key", "args": { "animation": "press", "id": "$1", "property": "fill", "time": 0.1, "value": "#2563eb" } },
  { "tool": "egg_add_state_machine", "args": { "name": "button", "states": ["idle", "hover", "press"] } },
  { "tool": "egg_add_input", "args": { "machine": "button", "name": "hovered", "kind": "bool" } },
  { "tool": "egg_add_input", "args": { "machine": "button", "name": "pressed", "kind": "bool" } },
  { "tool": "egg_add_transition", "args": { "machine": "button", "from": "idle", "to": "hover", "input": "hovered", "value": true, "seconds": 0.1 } },
  { "tool": "egg_add_transition", "args": { "machine": "button", "from": "hover", "to": "idle", "input": "hovered", "value": false, "seconds": 0.1 } },
  { "tool": "egg_add_transition", "args": { "machine": "button", "from": "hover", "to": "press", "input": "pressed", "value": true } },
  { "tool": "egg_add_transition", "args": { "machine": "button", "from": "press", "to": "hover", "input": "pressed", "value": false, "seconds": 0.1 } },
  { "tool": "egg_add_listener", "args": { "machine": "button", "id": "$1", "event": "enter", "input": "hovered", "value": true } },
  { "tool": "egg_add_listener", "args": { "machine": "button", "id": "$1", "event": "exit", "input": "hovered", "value": false } },
  { "tool": "egg_add_listener", "args": { "machine": "button", "id": "$1", "event": "down", "input": "pressed", "value": true } },
  { "tool": "egg_add_listener", "args": { "machine": "button", "id": "$1", "event": "up", "input": "pressed", "value": false } }
] } }
```

Then `egg_validate`. Notes:

- The label sits above the button, so it would take the pointer over its area; listen on the
  button and keep the label small, or group both and listen on the group.
- To tell the app the button was pressed, add an event (`egg_add_event`) keyed in `press`.
