# Recipe: a flat character ready to animate

A round little character in the default flat style: warm palette, cel shadow on the body, big
eyes with highlights. Every part that moves is a named group; the arms are groups placed at the
shoulders so they can swing (`pivot` set to `origin` after the import). `"$1"` is the group the
import made, so the arms go inside it and move with the rest.

```egg-call
{ "tool": "egg_apply", "args": { "steps": [
  { "tool": "egg_import_svg", "args": { "x": 100, "y": 40, "name": "Buddy", "svg": "<svg xmlns='http://www.w3.org/2000/svg' width='200' height='220' viewBox='0 0 200 220'><g id='LegL'><rect x='70' y='180' width='22' height='34' rx='10' fill='#9a3412'/></g><g id='LegR'><rect x='108' y='180' width='22' height='34' rx='10' fill='#9a3412'/></g><g id='Body'><ellipse cx='100' cy='150' rx='52' ry='45' fill='#f59e0b'/><path d='M100 105a52 45 0 0 1 0 90c22-10 34-26 34-45s-12-35-34-45z' fill='#d97706'/></g><g id='Head'><circle cx='100' cy='80' r='55' fill='#fbbf24'/><path d='M100 25a55 55 0 0 1 0 110c26-12 40-32 40-55s-14-43-40-55z' fill='#f59e0b'/><g id='EyeL'><ellipse cx='80' cy='78' rx='9' ry='12' fill='#1c1917'/><circle cx='77' cy='73' r='3' fill='#ffffff'/></g><g id='EyeR'><ellipse cx='120' cy='78' rx='9' ry='12' fill='#1c1917'/><circle cx='117' cy='73' r='3' fill='#ffffff'/></g><path id='Mouth' d='M88 102q12 10 24 0' fill='none' stroke='#7c2d12' stroke-width='4' stroke-linecap='round'/><ellipse id='CheekL' cx='68' cy='96' rx='8' ry='5' fill='#fb7185' opacity='0.5'/><ellipse id='CheekR' cx='132' cy='96' rx='8' ry='5' fill='#fb7185' opacity='0.5'/></g></svg>" } },
  { "tool": "egg_add_shape", "args": { "kind": "group", "x": 52, "y": 128, "width": 1, "height": 1, "name": "ArmL", "parent": "$1" } },
  { "tool": "egg_add_shape", "args": { "kind": "rect", "x": -36, "y": -8, "width": 40, "height": 16, "fill": "#f59e0b", "parent": "$2" } },
  { "tool": "egg_set", "args": { "id": "$3", "property": "radius", "value": 8 } },
  { "tool": "egg_set", "args": { "id": "$2", "property": "pivot", "value": "origin" } },
  { "tool": "egg_add_shape", "args": { "kind": "group", "x": 148, "y": 128, "width": 1, "height": 1, "name": "ArmR", "parent": "$1" } },
  { "tool": "egg_add_shape", "args": { "kind": "rect", "x": -4, "y": -8, "width": 40, "height": 16, "fill": "#f59e0b", "parent": "$6" } },
  { "tool": "egg_set", "args": { "id": "$7", "property": "radius", "value": 8 } },
  { "tool": "egg_set", "args": { "id": "$6", "property": "pivot", "value": "origin" } }
] } }
```

Parts of the import are reachable by name too: `"$1.Head"` is the head's group id.

Next steps that build on the names: a blink (`EyeL` and `EyeR` `scale_y` 1 → 0.1 → 1 over
0.2 s), a wave (`ArmR` `rotation` 0 → -40 → 0, ease out), a bounce (`Buddy` `y` and a slight
`scale_y` squash on landing).
