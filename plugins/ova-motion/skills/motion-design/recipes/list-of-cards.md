# Recipe: cards from a list

A to-do list the app fills in: a view model list `tasks` with `title` and `done`, and one card
template repeated per item, 52 px apart. The card's label shows the item's title; a check mark
shows when `done` is 1.

```egg-call
{ "tool": "egg_apply", "args": { "steps": [
  { "tool": "egg_add_list", "args": { "name": "tasks", "fields": [{ "name": "title", "kind": "string" }, { "name": "done", "kind": "number" }], "capacity": 6, "length": 3 } },
  { "tool": "egg_add_shape", "args": { "kind": "group", "x": 40, "y": 40, "width": 280, "height": 44, "name": "Card" } },
  { "tool": "egg_add_shape", "args": { "kind": "rect", "x": 0, "y": 0, "width": 280, "height": 44, "fill": "#e0e7ff", "parent": "$2", "name": "Back" } },
  { "tool": "egg_set", "args": { "id": "$3", "property": "radius", "value": 10 } },
  { "tool": "egg_add_shape", "args": { "kind": "text", "x": 16, "y": 12, "width": 200, "height": 20, "text": "Task", "fill": "#0f172a", "parent": "$2", "name": "Title" } },
  { "tool": "egg_add_shape", "args": { "kind": "ellipse", "x": 248, "y": 14, "width": 16, "height": 16, "fill": "#22c55e", "parent": "$2", "name": "Done" } },
  { "tool": "egg_repeat", "args": { "id": "$2", "list": "tasks", "dy": 52 } },
  { "tool": "egg_bind", "args": { "property": "@title", "id": "$5", "target": "text" } },
  { "tool": "egg_bind", "args": { "property": "@done", "id": "$6", "target": "opacity" } }
] } }
```

The app then sets `tasks/0/title`, `tasks/1/done` and so on, and the list length. To lay cards
out automatically instead of by `dy`, put the template inside a frame with `egg_set_layout`
`column` and leave `dx`, `dy` at 0.
