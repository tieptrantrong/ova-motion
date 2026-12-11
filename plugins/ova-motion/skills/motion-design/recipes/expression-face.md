# Recipe: an expression face (swappable parts, blended layers)

A bear cub whose eyes, brows and mouth are named groups holding every version of the part, all
drawn on the same anchors. Each expression is an animation that shows one version per part and
moves the brows; triggers pick one, keys 1–5 too, and a click steps to the next. An Idle layer
breathes and blinks and a Touch layer answers hover and press, at the same time.

```egg-luau
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill="#e6efe0", name="Background"}
local r = egg.import_svg{x=0, y=0, name="Bear", svg=[[
<svg width='400' height='300' viewBox='0 0 400 300' light='-6,-6'>
<path id='Body' d='M84,300 C84,252 136,226 200,226 C264,226 316,252 316,300 Z' fill='#7fa36b' shade='#63864f' stroke='#3b2a20' stroke-width='4'/>
<g id='Head' pivot='200,226'>
<g id='EarL' mirror='x'><circle id='EarLFur' cx='126' cy='74' r='30' fill='#c98a55' shade='#a86c3d' stroke='#3b2a20' stroke-width='4'/><circle inside='EarLFur' id='EarLInner' cx='128' cy='78' r='15' fill='#f3d7b4'/></g>
<ellipse id='Skull' cx='200' cy='140' rx='98' ry='86' fill='#c98a55' shade='#a86c3d' stroke='#3b2a20' stroke-width='4'/>
<ellipse inside='Skull' id='Muzzle' cx='200' cy='186' rx='48' ry='36' fill='#f3d7b4'/>
<ellipse id='CheekL' cx='136' cy='170' rx='15' ry='8' fill='#f07f6a' mirror='x'/>
<g id='EyeL' mirror='x'><g id='EyeLOpen'><ellipse cx='160' cy='132' rx='9' ry='12' fill='#2b1d16'/><circle cx='156.5' cy='127' r='3.5' fill='#ffffff'/></g>
<arc id='EyeLArc' cx='160' cy='138' r='11' start='200' end='340' stroke='#2b1d16' stroke-width='5' stroke-linecap='round'/></g>
<g id='BrowL' mirror='x'><capsule id='BrowLInk' x1='145' y1='108' r1='5' x2='174' y2='104' r2='4' fill='#3b2a20'/></g>
<ellipse id='Nose' cx='200' cy='166' rx='14' ry='9' fill='#2b1d16'/>
<g id='Mouth'>
<arc id='Smile' cx='200' cy='180' r='15' start='35' end='145' stroke='#3b2a20' stroke-width='4' stroke-linecap='round'/>
<path id='Grin' d='M180,186 Q200,191 220,186 C218,214 182,214 180,186 Z' fill='#7a2e2e' stroke='#3b2a20' stroke-width='4'/>
<ellipse id='Oh' cx='200' cy='196' rx='9' ry='12' fill='#7a2e2e' stroke='#3b2a20' stroke-width='4'/>
<arc id='Frown' cx='200' cy='208' r='15' start='215' end='325' stroke='#3b2a20' stroke-width='4' stroke-linecap='round'/>
<path id='Smirk' d='M186,192 Q204,200 216,184' fill='none' stroke='#3b2a20' stroke-width='4' stroke-linecap='round'/>
</g></g></svg>]]}
local p = r.parts

-- One row per expression: mouth, open eyes (L, R), eye size, brows {lift, tilt} (L, R), blush.
local faces = {
  {"calm", "Smile", 1, 1, 1, {0, 0}, {0, 0}, 0},
  {"happy", "Grin", 0, 0, 1, {-6, 0}, {-6, 0}, 0.55},
  {"surprised", "Oh", 1, 1, 1.25, {-14, 0}, {-14, 0}, 0},
  {"sad", "Frown", 1, 1, 0.9, {-5, -18}, {-5, 18}, 0},
  {"wink", "Smirk", 0, 1, 1, {4, 6}, {-8, 0}, 0.35},
}
local function key(anim, id, prop, a, b, ease)
  egg.add_key{animation=anim, id=id, property=prop, time=0, value=a}
  egg.add_key{animation=anim, id=id, property=prop, time=0.3, value=b, ease=ease or "ease_out"}
end
local names = {}
for _, f in ipairs(faces) do
  local n = f[1]
  table.insert(names, n)
  egg.add_animation{name=n, seconds=0.3, loop="oneshot"}
  for i, s in ipairs({"L", "R"}) do
    local open, brow = f[2 + i], f[5 + i]
    key(n, p["Eye" .. s .. "Open"], "opacity", open, open, "hold")  -- swaps hold: never half of two
    key(n, p["Eye" .. s .. "Arc"], "opacity", 1 - open, 1 - open, "hold")
    key(n, p["Eye" .. s .. "Open"], "scale_x", 1, f[5], "spring")
    key(n, p["Eye" .. s .. "Open"], "scale_y", 1, f[5], "spring")
    key(n, p["Brow" .. s], "y", 0, brow[1], "spring")  -- the brow groups sit at 0, 0: y is an offset
    key(n, p["Brow" .. s], "rotation", 0, brow[2], "spring")
    key(n, p["Cheek" .. s], "opacity", f[8], f[8])
  end
  for _, m in ipairs({"Smile", "Grin", "Oh", "Frown", "Smirk"}) do
    local on = (m == f[2]) and 1 or 0
    key(n, p[m], "opacity", on, on, "hold")
  end
  key(n, p.Mouth, "scale_x", 0.7, 1, "spring")  -- the new mouth pops in past full size
  key(n, p.Mouth, "scale_y", 0.7, 1, "spring")
end

-- Idle: breathe and blink forever, on parts no expression keys.
egg.add_animation{name="idle", seconds=3.6, loop="loop"}
for _, k in ipairs({{0, 0}, {1.8, 3}, {3.6, 0}}) do
  egg.add_key{animation="idle", id=p.Head, property="y", time=k[1], value=k[2], ease="ease"}
  egg.add_key{animation="idle", id=p.Body, property="scale_y", time=k[1], value=1 + k[2] / 150, ease="ease"}
end
for _, eye in ipairs({p.EyeL, p.EyeR}) do
  for _, k in ipairs({{0, 1}, {3.3, 1}, {3.4, 0.1}, {3.5, 1}}) do
    egg.add_key{animation="idle", id=eye, property="scale_y", time=k[1], value=k[2]}
  end
end

-- Touch: lean in on hover, squash on press, spring back on release.
for _, t in ipairs({{"rest", 1, 1, 0, 1, 1}, {"lean", 1.04, 1.04, -3, 1.04, 1.04}, {"squash", 1.07, 0.92, 0, 1.07, 0.92},
    {"pop", 1.07, 0.92, -3, 1.04, 1.04}}) do
  egg.add_animation{name=t[1], seconds=0.3, loop="oneshot"}
  key(t[1], p.Head, "scale_x", t[2], t[5], "spring")
  key(t[1], p.Head, "scale_y", t[3], t[6], "spring")
  key(t[1], p.Head, "rotation", t[4], t[4])
end

local M = "Face"
egg.add_state_machine{name=M, states=names}
for i, n in ipairs(names) do
  egg.add_input{machine=M, name=n, kind="trigger"}
  egg.add_transition{machine=M, from="any", to=n, input=n, seconds=0.12}
  egg.add_listener{machine=M, id=p.Head, event="key-down:" .. i, input=n}
end
egg.add_input{machine=M, name="poke", kind="trigger"}
for i, n in ipairs(names) do
  egg.add_transition{machine=M, from=n, to=names[i % #names + 1], input="poke", seconds=0.12}
end
egg.add_listener{machine=M, id=p.Head, event="click", input="poke"}

egg.add_layer{machine=M, name="Idle"}
egg.add_state{machine=M, layer="Idle", name="idle", animation="idle"}
egg.add_layer{machine=M, name="Touch"}
for _, s in ipairs({"rest", "lean", "squash", "pop"}) do egg.add_state{machine=M, layer="Touch", name=s, animation=s} end
egg.add_input{machine=M, name="hovered", kind="bool"}
egg.add_input{machine=M, name="pressed", kind="bool"}
for _, t in ipairs({{"rest", "lean", "hovered", true}, {"lean", "rest", "hovered", false}, {"lean", "squash", "pressed", true},
    {"squash", "pop", "pressed", false}, {"pop", "rest", "hovered", false}, {"pop", "squash", "pressed", true}}) do
  egg.add_transition{machine=M, layer="Touch", from=t[1], to=t[2], input=t[3], value=t[4], seconds=0.1}
end
for ev, v in pairs({enter=true, exit=false, down=true, up=false}) do
  local input = (ev == "enter" or ev == "exit") and "hovered" or "pressed"
  egg.add_listener{machine=M, id=p.Head, event=ev, input=input, value=v}
end
```

## Notes

- **Layers own properties.** Expressions key the eye versions, brows, cheeks and mouth; Idle keys
  `Head` y, `Body` and the `EyeL`/`EyeR` groups (a blink closes whichever eye shows); Touch keys
  `Head` scale and rotation. Every expression keys every swapped part, so any follows any.
- **No random in the machine.** A machine cannot choose at random, and a node script writes view
  model properties, not inputs, so the click cycles. For a random pick, bind each version's
  opacity to a view model number `expression` (`x == 2`) and let a node script's `pointerDown`
  set it from a seeded random (`games/scripting`); the swap is then instant, the pop stays.

## Variations

- **Another expression:** a row in `faces` (angry: brows tilted down inward, `Frown`) and, if
  needed, a mouth version in the SVG.
- **Talking:** a layer keying `Mouth` scale y 1 → 0.4 → 1.3 → 1 while a bool `talking` is on.
