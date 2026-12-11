# Recipe: a profile card

A UI card in the glossy UI style: rounded white card with a soft shadow, a round avatar, a name,
a line of text and a pill button, laid out with 24 px padding on an 8 px grid.

```egg-call
{ "tool": "egg_apply", "args": { "steps": [
  { "tool": "egg_add_shape", "args": { "kind": "group", "x": 60, "y": 50, "width": 280, "height": 200, "name": "ProfileCard" } },
  { "tool": "egg_add_shape", "args": { "kind": "rect", "x": 0, "y": 0, "width": 280, "height": 200, "fill": "#ffffff", "name": "Card", "parent": "$1" } },
  { "tool": "egg_set", "args": { "id": "$2", "property": "radius", "value": 16 } },
  { "tool": "egg_set_effects", "args": { "id": "$2", "effects": [{ "kind": "shadow", "dy": 6, "blur": 20, "color": "#0f172a33" }] } },
  { "tool": "egg_add_shape", "args": { "kind": "ellipse", "x": 24, "y": 24, "width": 56, "height": 56, "fill": "#a5b4fc", "name": "Avatar", "parent": "$1" } },
  { "tool": "egg_add_shape", "args": { "kind": "text", "x": 96, "y": 30, "width": 160, "height": 24, "text": "Mai Tran", "fill": "#0f172a", "name": "Name", "parent": "$1" } },
  { "tool": "egg_set_text", "args": { "id": "$6", "size": 20, "weight": 700 } },
  { "tool": "egg_add_shape", "args": { "kind": "text", "x": 96, "y": 58, "width": 160, "height": 18, "text": "Motion designer", "fill": "#64748b", "name": "Role", "parent": "$1" } },
  { "tool": "egg_set_text", "args": { "id": "$8", "size": 14 } },
  { "tool": "egg_add_shape", "args": { "kind": "rect", "x": 24, "y": 136, "width": 232, "height": 40, "fill": "#4f46e5", "name": "Button", "parent": "$1" } },
  { "tool": "egg_set", "args": { "id": "$10", "property": "radius", "value": 20 } },
  { "tool": "egg_add_shape", "args": { "kind": "text", "x": 110, "y": 147, "width": 60, "height": 18, "text": "Follow", "fill": "#ffffff", "name": "ButtonLabel", "parent": "$1" } },
  { "tool": "egg_set_text", "args": { "id": "$12", "size": 15, "weight": 600 } }
] } }
```

Make it interactive with `recipes/hover-button` on `Button`; bind `Name` and `Role` to view
model strings (`concepts/data`) so the app fills them in.
