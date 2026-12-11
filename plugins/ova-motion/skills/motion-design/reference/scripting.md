# Scripting: many changes in one call

`egg_run_script` runs a Luau script that edits the artboard. Every tool is a function of `egg`:
`egg_add_shape` is `egg.add_shape{...}`, with the same arguments (a name that is a Luau keyword
gets a `_`: `egg_repeat` is `egg.repeat_{...}`), so everything in this guide
works the same way in a script. Use a script when the work is more than a few calls, or has
repetition, arithmetic or symmetry: rows and grids, mirrored parts, keys on many shapes, a whole
state machine. One script replaces dozens of round trips.

```egg-luau
local colors = {"#ef4444", "#f59e0b", "#10b981", "#3b82f6"}
local row = egg.add_shape{kind="group", x=20, y=20, width=360, height=80, name="Swatches"}
for i, c in ipairs(colors) do
  local dot = egg.add_shape{kind="ellipse", x=(i - 1) * 90, y=10, width=60, height=60, fill=c, name="Swatch" .. i, parent=row}
  egg.set{id=dot, property="stroke", value="#111827"}
end
print("swatches in", row.id)
```

## What a call returns

A call returns a result `r`:

- `r.id`: the id the call made (a new shape, animation, machine...), or `nil`.
- `r.ids`: every id in its answer, in order.
- `r.parts`: for an import, name → id of each named part (`r.parts.Head`).
- `r.text`: the answer as text (what the tool would have said).

Pass `r` itself wherever an id goes (`id=r`, `parent=r`); it stands for `r.id`.

## How it runs

- On a **copy** of the artboard. When the script ends without an error the changes land at once,
  as one undo step. When it fails, nothing changes, and the error names the line:
  `line 7: egg.set: unknown property`.
- `dry_run: true` runs it and reports the changes, but keeps nothing. Use it for a big script you
  are unsure of, then run it for real.
- The answer lists what it printed, what it returned (`return` a value to see it), and the changes
  as `+`/`-` lines of the `egg_inspect` listing. `render: true` adds a picture of the result.
- The sandbox has `table`, `string`, `math`, `utf8` and `bit32`; no files, network or clock. A
  script may run for a few seconds and make up to 20000 tool calls.
- Not in scripts: `egg_render`, `egg_apply`, `egg_trace`, `egg_add_image`, `egg_add_font` (call those directly).

## Drawing pieces: `art`

Scripts also have `art`, pieces of an illustration written as SVG: `art.sphere` (a lit ball),
`art.rim` (rim light), `art.eye`, `art.capsule` (a limb), `art.shadow`, `art.group`, and colour
helpers `art.mix`, `art.shade`, `art.tint`. `art.place{x, y, width, height, name, piece, ...}`
imports them as one group and returns its result. See `drawing/illustrate`.

`egg_search_api` finds functions: `query: "key ease"` gives their Luau signatures and what they
do; without a query it lists every function in a line each.

## Patterns

Helper functions keep a state machine short. A button with hover and press:

```egg-luau
local btn = egg.add_shape{kind="rect", x=120, y=180, width=160, height=56, fill="#3b82f6", name="Button"}
egg.set{id=btn, property="radius", value=14}

local function pose(anim, seconds, scale, fill, ease)
  egg.add_animation{name=anim, seconds=seconds, loop="oneshot"}
  egg.add_key{animation=anim, id=btn, property="scale_x", time=seconds, value=scale, ease=ease}
  egg.add_key{animation=anim, id=btn, property="scale_y", time=seconds, value=scale, ease=ease}
  egg.add_key{animation=anim, id=btn, property="fill", time=seconds, value=fill, ease=ease}
end
pose("idle", 0.15, 1, "#3b82f6", "ease_out")
pose("hover", 0.15, 1.06, "#60a5fa", "ease_out")
pose("press", 0.08, 0.95, "#2563eb", "ease_in")

egg.add_state_machine{name="button", states={"idle", "hover", "press"}}
egg.add_input{machine="button", name="hovered", kind="bool"}
egg.add_input{machine="button", name="pressed", kind="bool"}
local links = {
  {"idle", "hover", "hovered", true}, {"hover", "idle", "hovered", false},
  {"hover", "press", "pressed", true}, {"press", "hover", "pressed", false},
}
for _, t in ipairs(links) do
  egg.add_transition{machine="button", from=t[1], to=t[2], input=t[3], value=t[4], seconds=0.1}
end
for event, v in pairs({enter=true, exit=false}) do
  egg.add_listener{machine="button", id=btn, event=event, input="hovered", value=v}
end
for event, v in pairs({down=true, up=false}) do
  egg.add_listener{machine="button", id=btn, event=event, input="pressed", value=v}
end
```

Mirror by arithmetic, not by guessing: place one side, then the other at `cx * 2 - x - w`.

```egg-luau
local cx = 200
local function pair(name, x, y, w, h, fill)
  local left = egg.add_shape{kind="ellipse", x=x, y=y, width=w, height=h, fill=fill, name=name .. "L"}
  local right = egg.add_shape{kind="ellipse", x=cx * 2 - x - w, y=y, width=w, height=h, fill=fill, name=name .. "R"}
  return left, right
end
pair("Ear", 300, 20, 40, 40, "#f59e0b")
```

Every recipe in this guide is a list of calls, and any list of calls is a script: step N of an
`egg_apply` becomes `local sN = egg.tool{...}`, and `"$N"` becomes `sN`.
