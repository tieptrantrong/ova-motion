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

## The set: lockups, colour versions, small sizes

A logo is delivered as a set, all drawn from the same mark. Write the mark once as a function
and place it in every lockup and colour, so they cannot drift apart. Draw the set on an artboard
of its own (a new project, or a new artboard), not over the first logo:

```egg-luau
local INK, MAIN, ACCENT, PAPER = "#1e1b4b", "#4338ca", "#facc15", "#ffffff"
-- The mark at (x, y), s times its 100 px size.
local function mark(x, y, s, main, accent, name)
  local a = egg.add_shape{kind="ellipse", x=x, y=y + 12*s, width=80*s, height=80*s, fill=main}
  local b = egg.add_shape{kind="ellipse", x=x + 24*s, y=y, width=72*s, height=72*s, fill=main}
  local moon = egg.boolean{ids={a, b}, op="subtract"}
  local star = egg.add_shape{kind="star", x=x + 64*s, y=y + 24*s, width=28*s, height=28*s, fill=accent}
  egg.set{id=star, property="inner", value=0.45}
  return egg.group{ids={moon, star}, name=name}
end
local function word(x, y, size, color, name)
  local t = egg.add_shape{kind="text", x=x, y=y, width=10, height=10, text="Lunaria", fill=color, name=name}
  egg.set_text{id=t, size=size, weight=700, letter_spacing=1, auto="width"}
  return t
end
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill=PAPER, name="Paper"}
-- Horizontal lockup: mark beside the name, the name centred on the mark's height.
egg.group{ids={mark(24, 24, 0.6, MAIN, ACCENT, "MarkH"), word(84, 40, 26, INK, "NameH")}, name="LockupHorizontal"}
-- Stacked lockup: mark above the name.
egg.group{ids={mark(266, 16, 0.6, MAIN, ACCENT, "MarkV"), word(258, 80, 20, INK, "NameV")}, name="LockupStacked"}
-- One colour, dark on light.
egg.group{ids={mark(24, 150, 0.6, INK, INK, "MarkMono"), word(84, 166, 26, INK, "NameMono")}, name="LockupMono"}
-- Reversed: light on the dark brand colour.
local band = egg.add_shape{kind="rect", x=16, y=222, width=204, height=62, fill=INK, name="DarkCard"}
egg.set{id=band, property="radius", value=12}
egg.group{ids={mark(32, 230, 0.48, PAPER, ACCENT, "MarkRev"), word(82, 240, 22, PAPER, "NameRev")}, name="LockupReversed"}
-- The mark alone, for an app icon or favicon.
mark(300, 150, 0.5, MAIN, ACCENT, "MarkAlone")
```

Then check the small sizes: `egg_render` with `node` on `MarkAlone` at `width` 16, 32 and 48.
The crescent must still read as a crescent at 16 px; if the star turns to a dot, drop it from
the favicon version rather than shrinking the whole mark. Clear space around each lockup is the
height of the crescent; nothing else comes closer.

Variations: the name in the mark's colour; the star as the only accent; an outlined version
(`egg_set_stroke`, no fill) for engraving.
