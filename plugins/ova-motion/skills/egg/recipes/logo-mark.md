# Recipe: a geometric logo with a name

A mark built from two circles cut into a crescent (`egg_boolean` `subtract`) beside a star,
then the name as a text shape. It works in one colour and stays readable small.

```egg-call
{ "tool": "egg_apply", "args": { "steps": [
  { "tool": "egg_add_shape", "args": { "kind": "ellipse", "x": 40, "y": 100, "width": 80, "height": 80, "fill": "#4338ca" } },
  { "tool": "egg_add_shape", "args": { "kind": "ellipse", "x": 64, "y": 88, "width": 72, "height": 72, "fill": "#4338ca" } },
  { "tool": "egg_boolean", "args": { "ids": ["$1", "$2"], "op": "subtract" } },
  { "tool": "egg_set", "args": { "id": "$3", "property": "name", "value": "Crescent" } },
  { "tool": "egg_add_shape", "args": { "kind": "star", "x": 104, "y": 112, "width": 28, "height": 28, "fill": "#facc15", "name": "Star" } },
  { "tool": "egg_set", "args": { "id": "$5", "property": "inner", "value": 0.45 } },
  { "tool": "egg_group", "args": { "ids": ["$3", "$5"], "name": "Mark" } },
  { "tool": "egg_add_shape", "args": { "kind": "text", "x": 150, "y": 118, "width": 200, "height": 44, "text": "Lunaria", "fill": "#1e1b4b", "name": "Wordmark" } },
  { "tool": "egg_set_text", "args": { "id": "$8", "size": 40, "weight": 700, "letter_spacing": 1 } }
] } }
```

Variations: try the mark alone at 32 px (`egg_render` `node` with a small `width`); the name in
the mark's colour; the star as the accent only.
