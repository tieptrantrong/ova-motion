# Recipe: a two-bone arm reaching for a target

Two bones in a chain, a limb drawn as a path with points along it (so it can bend), skinned to
the bones, and an IK constraint that makes the chain reach for a dot. Animating the dot moves the
arm.

```egg-call
{ "tool": "egg_apply", "args": { "steps": [
  { "tool": "egg_add_bone", "args": { "name": "upper", "x": 100, "y": 150, "length": 80 } },
  { "tool": "egg_add_bone", "args": { "name": "lower", "x": 80, "y": 0, "length": 80, "parent": "$1" } },
  { "tool": "egg_add_path", "args": { "points": [[100, 142], [140, 142], [180, 142], [220, 142], [260, 142], [260, 158], [220, 158], [180, 158], [140, 158], [100, 158]], "closed": true, "fill": "#f59e0b", "name": "Arm" } },
  { "tool": "egg_bind_skin", "args": { "id": "$3", "bones": ["$1", "$2"] } },
  { "tool": "egg_add_shape", "args": { "kind": "ellipse", "x": 230, "y": 60, "width": 14, "height": 14, "fill": "#ef4444", "name": "Target" } },
  { "tool": "egg_add_ik", "args": { "bones": ["$1", "$2"], "target": "$5" } },
  { "tool": "egg_add_animation", "args": { "name": "reach", "seconds": 2, "loop": "pingpong" } },
  { "tool": "egg_add_key", "args": { "animation": "reach", "id": "$5", "property": "y", "time": 0, "value": 60 } },
  { "tool": "egg_add_key", "args": { "animation": "reach", "id": "$5", "property": "y", "time": 2, "value": 220 } }
] } }
```

The child bone's `x` equals the parent's length: a bone points along its own x axis and a child
is placed in its parent's space, so this puts it at the parent's tip.
