# Recipe: an avatar builder (part slots on one frame)

A dress-up avatar: one head and four slots (hair, eyes, extra, backdrop), every variant of a slot
drawn on the same anchors so any part fits any face. A view model number per slot picks the
variant through bindings (`x % 3 == k` on each variant's opacity), so an app sets `hair = 2`.
Chips cycle the slots through a node script, squash on press and pop the part back past full
size; an idle layer breathes and blinks.

```egg-luau
local ink = "#2e2220"
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill="#f5f0e8", name="Background"}
local backs = ""
for k, c in ipairs({"#8cc8b3", "#f6c7b6", "#c4cdf5"}) do
  backs = backs .. string.format("<g id='Back%d'><circle cx='120' cy='140' r='112' fill='%s'/></g>", k - 1, c)
end
local curls = {}  -- bumps over the crown, then a fringe back across the forehead
for i = 0, 10 do
  local a, rr = math.rad(180 + i * 18), (i % 2 == 0) and 72 or 82
  table.insert(curls, string.format("%.0f,%.0f", 120 + rr * math.cos(a), 130 + rr * math.sin(a)))
end
-- Anchors (240 x 280, axis x=120): head c=(120,128) 62 x 70, eye line y=134, eyes at 120 -+ 24.
local svg = ([[<svg width='240' height='280' viewBox='0 0 240 280' light='-5,-5'>
<g id='BackSlot'>$B</g>
<path id='Shirt' d='M30,280 C30,234 70,212 120,212 C170,212 210,234 210,280 Z' fill='#e3a73b' shade='#c98b25' $S/>
<g id='Head' pivot='120,200'>
<capsule id='Neck' x1='120' y1='186' r1='18' x2='120' y2='212' r2='20' $K $S/>
<circle id='EarL' cx='60' cy='138' r='14' $K $S mirror='x'/>
<ellipse id='Face' cx='120' cy='128' rx='62' ry='70' $K shade='#dca17b' $S/>
<g id='FrecklesL' mirror='x'><circle cx='88' cy='154' r='2' fill='#c98463'/><circle cx='96' cy='158' r='2' fill='#c98463'/><circle cx='86' cy='162' r='2' fill='#c98463'/></g>
<capsule id='BrowL' x1='84' y1='112' r1='4.5' x2='106' y2='110' r2='3.5' $I mirror='x'/>
<path id='Nose' d='M115,152 Q120,157 125,152' fill='none' $S stroke-linecap='round'/>
<arc id='Mouth' cx='122' cy='162' r='12' start='30' end='150' $S stroke-linecap='round'/>
<g id='EyesSlot'><g id='Eyes'>
<g id='Eyes0'><g id='DotL' mirror='x'><ellipse cx='96' cy='134' rx='6' ry='8' $I/><circle cx='94' cy='130.5' r='2.2' fill='#ffffff'/></g></g>
<g id='Eyes1'><g id='HalfL' mirror='x'><ellipse cx='96' cy='136' rx='7' ry='6' $I/><path d='M86,136 A10,10 0 0,1 106,136 Z' $K $S/></g></g>
<g id='Eyes2'><arc id='JoyL' cx='96' cy='139' r='8' start='200' end='340' $S stroke-linecap='round' mirror='x'/></g></g></g>
<g id='HairSlot'><g id='Hair0'><curve id='Swoop' closed='true' points='58,140 56,100 76,68 114,56 158,62 184,90 184,134 172,108 148,96 110,104 84,96 68,116' $H/></g>
<g id='Hair1'><circle id='Bun' cx='120' cy='50' r='22' $H/><curve id='BunCap' closed='true' points='60,128 64,92 88,66 120,60 152,66 176,92 180,128 164,102 120,94 76,102' $H/></g>
<g id='Hair2'><curve id='Curls' closed='true' points='$C 168,112 144,98 120,106 96,98 72,112' $H/></g></g>
<g id='ExtraSlot'><g id='Extra1'><circle id='LensL' cx='96' cy='134' r='16' fill='#ffffff' fill-opacity='0.3' $S mirror='x'/><path d='M112,131 Q120,125 128,131' fill='none' $S/></g>
<g id='Extra2'><path id='Beanie' d='M56,110 C56,40 184,40 184,110 Z' fill='#d9534a' shade='#b83f37' $S/><rect x='52' y='98' width='136' height='22' rx='11' fill='#b83f37' $S/><circle cx='120' cy='40' r='13' fill='#f5f0e8' $S/></g></g>
</g></svg>]]):gsub("%$(%a)", {S="stroke='" .. ink .. "' stroke-width='4'", K="fill='#f1c4a0'", I="fill='" .. ink .. "'",
  H="fill='#4a2c22' shade='#341d16' stroke='" .. ink .. "' stroke-width='4'", C=table.concat(curls, " "), B=backs})
local p = egg.import_svg{x=10, y=20, name="Avatar", svg=svg}.parts

local M = "Avatar"
egg.add_animation{name="idle", seconds=3.2, loop="loop"}
egg.add_state_machine{name=M, states={"idle"}}
for _, k in ipairs({{0, 0}, {1.6, 2}, {3.2, 0}}) do
  egg.add_key{animation="idle", id=p.Head, property="y", time=k[1], value=k[2], ease="ease"}
  egg.add_key{animation="idle", id=p.Shirt, property="scale_y", time=k[1], value=1 + k[2] / 120, ease="ease"}
end
for _, k in ipairs({{0, 1}, {2.9, 1}, {3.0, 0.1}, {3.1, 1}}) do
  egg.add_key{animation="idle", id=p.Eyes, property="scale_y", time=k[1], value=k[2]}
end

-- Per slot: a number property, its variants bound to it, a chip, a feedback layer.
for i, s in ipairs({{"hair", "Hair"}, {"eyes", "Eyes"}, {"extra", "Extra"}, {"backdrop", "Back"}}) do
  local prop, part = s[1], s[2]
  egg.add_property{name=prop, kind="number", default=0}
  for k = 0, 2 do
    local v = p[part .. k]  -- Extra0 is "none": nothing to show
    if v then
      egg.bind{property=prop, id=v, target="opacity", formula="x % 3 == " .. k}
      if k > 0 then egg.set{id=v, property="opacity", value=0} end
    end
  end
  local chip = egg.add_shape{kind="group", x=262, y=38 + (i - 1) * 58, width=124, height=44, name=part .. "Chip"}
  local plate = egg.add_shape{kind="rect", x=0, y=0, width=124, height=44, fill=ink, name=part .. "Plate", parent=chip}
  egg.set{id=plate, property="radius", value=22}
  egg.set_text{id=egg.add_shape{kind="text", x=16, y=11, width=56, height=22, text=part, fill="#ffffff", name=part .. "Label", parent=chip}, size=16, weight=600}
  for k = 0, 2 do  -- three dots, the chosen one lit
    local dot = egg.add_shape{kind="ellipse", x=76 + k * 13, y=18, width=8, height=8, fill="#f5f0e8", name=part .. "Dot" .. k, parent=chip}
    egg.bind{property=prop, id=dot, target="opacity", formula="if(x % 3 == " .. k .. ", 1, 0.3)"}
  end
  -- Hover grows the chip; press squashes chip and part; release springs the part, new variant on.
  egg.add_layer{machine=M, name=part}
  for _, t in ipairs({{"rest", 1, 1, 1, 1}, {"hover", 1.05, 1.05, 1, 1}, {"press", 0.94, 0.94, 0.92, 0.92}, {"pop", 0.94, 1.05, 0.92, 1}}) do
    local a = part .. "_" .. t[1]
    egg.add_animation{name=a, seconds=0.3, loop="oneshot"}
    for _, pr in ipairs({"scale_x", "scale_y"}) do
      egg.add_key{animation=a, id=chip, property=pr, time=0, value=t[2]}
      egg.add_key{animation=a, id=chip, property=pr, time=0.2, value=t[3], ease="ease_out"}
      egg.add_key{animation=a, id=p[part .. "Slot"], property=pr, time=0, value=t[4]}
      egg.add_key{animation=a, id=p[part .. "Slot"], property=pr, time=0.3, value=t[5], ease="spring"}
    end
    egg.add_state{machine=M, layer=part, name=a, animation=a}
  end
  egg.add_input{machine=M, name=prop .. "_over", kind="bool"}
  egg.add_input{machine=M, name=prop .. "_down", kind="bool"}
  for _, t in ipairs({{"rest", "hover", "_over", true}, {"hover", "rest", "_over", false}, {"hover", "press", "_down", true},
      {"press", "pop", "_down", false}, {"pop", "rest", "_over", false}, {"pop", "press", "_down", true}}) do
    egg.add_transition{machine=M, layer=part, from=part .. "_" .. t[1], to=part .. "_" .. t[2], input=prop .. t[3], value=t[4], seconds=0.08}
  end
  for ev, v in pairs({enter=true, exit=false, down=true, up=false}) do
    egg.add_listener{machine=M, id=chip, event=ev, input=prop .. ((ev == "enter" or ev == "exit") and "_over" or "_down"), value=v}
  end
end

-- Listeners set machine inputs; only a script writes the view model: a press steps a slot.
egg.add_script{name="Cycle", source=[[
local slots = {"hair", "eyes", "extra", "backdrop"}
return function()
  return { pointerDown = function(self, e)
    local x, y = e.position.x, e.position.y
    for i, n in ipairs(slots) do
      local top = 38 + (i - 1) * 58
      if x >= 262 and x <= 386 and y >= top and y <= top + 44 then
        context:setNumber(n, ((context:getNumber(n) or 0) + 1) % 3)
      end
    end
  end }
end]]}
```

## Notes

- **One frame.** Every variant uses the anchors in the comment, so any hair fits any eyes. A
  fourth hair is `Hair3` on the same anchors and `% 4` in its bindings and the script.
- **Bindings own opacity, the machine owns scale.** Nothing keys a variant's opacity; the layers
  key the chips and the `...Slot` groups; idle keys `Head`, `Shirt` and `Eyes`, so the blink
  closes whichever eyes show.
- `extra`: 0 none (no `Extra0` to draw), 1 glasses, 2 beanie.

## Variations

- **Skin tone:** a `color` property bound to the `fill` of `Face`, `EarL`/`EarR` and `Neck`, set
  by the app (scripts write numbers, bools and strings, not colours).
