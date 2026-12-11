# Recipe: selection controls (star rating, slider, tab bar)

One machine `Controls`. A click on a star sets the number input `rating`; a layer per star fills
it and pops the chosen one. A node script drags the slider (the view model number `volume`, bound
to knob and fill) and springs the tab indicator (`tab_x`) toward the input `tab`, so it overshoots.
Every control has idle, hover and press looks from the shared inputs `hover` and `press`, each
control with its own code (stars 1..5, tabs 11..14, knob 21).

```egg-luau
local C = {paper="#f8fafc", ink="#0f172a", empty="#cbd5e1", track="#e2e8f0", main="#2563eb", star="#f59e0b"}
for name, v in pairs({volume=60, tab_x=44}) do egg.add_property{name=name, kind="number", default=v} end
egg.add_property{name="volume_text", kind="string", default="60"}
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill=C.paper, name="Background"}
local M = "Controls"
egg.add_animation{name="rest", seconds=1, loop="oneshot"}
egg.add_state_machine{name=M, states={"rest"}}
for _, n in ipairs({"rating", "tab", "hover", "press"}) do egg.add_input{machine=M, name=n, kind="number"} end

-- A clear plate to press (text and star points leave gaps), and a layer of three looks on `id`.
local function touch(id, code, name, grow, w, h)
  egg.add_shape{kind="rect", x=0, y=0, width=w, height=h, fill="#ffffff00", name=name .. "Hit", parent=id}
  local L = name .. "Touch"
  egg.add_layer{machine=M, name=L}
  for _, p in ipairs({{"Idle", 1, 1, "spring"}, {"Hover", grow, grow, "ease_out"}, {"Press", 1.1, 0.85, "ease_out"}}) do
    local a = name .. p[1]
    egg.add_animation{name=a, seconds=0.2, loop="oneshot"}
    egg.add_key{animation=a, id=id, property="scale_x", time=0.2, value=p[2], ease=p[4]}
    egg.add_key{animation=a, id=id, property="scale_y", time=0.2, value=p[3], ease=p[4]}
    egg.add_state{machine=M, layer=L, name=a, animation=a}
  end
  egg.edit_state{machine=M, layer=L, state=name .. "Idle", start=true}
  for _, t in ipairs({{"Idle", "Hover", "hover", "eq"}, {"Hover", "Idle", "hover", "ne"}, {"Hover", "Press", "press", "eq"},
      {"Press", "Hover", "press", "ne"}, {"Press", "Idle", "hover", "ne"}}) do
    egg.add_transition{machine=M, layer=L, from=name .. t[1], to=name .. t[2], input=t[3], cmp=t[4], value=code, seconds=0.1}
  end
  for _, l in ipairs({{"enter", "hover", code}, {"exit", "hover", 0}, {"down", "press", code}, {"up", "press", 0}}) do
    egg.add_listener{machine=M, id=id, event=l[1], input=l[2], value=l[3]}
  end
end

-- Stars: a layer each with Off, On and Pop (the chosen one: bigger, then springs back).
for i = 1, 5 do
  local g = egg.add_shape{kind="group", x=68 + (i - 1) * 56, y=34, width=40, height=40, name="Star" .. i}
  touch(g, i, "Star" .. i, 1.15, 40, 40)
  local s = egg.add_shape{kind="star", x=0, y=0, width=40, height=40, fill=C.empty, name="StarShape" .. i, parent=g}
  egg.add_listener{machine=M, id=g, event="click", input="rating", value=i}
  local L = "Star" .. i .. "Fill"
  egg.add_layer{machine=M, name=L}
  local looks = {Off={C.empty, 1}, On={C.star, 1}, Pop={C.star, 1.35}}   -- Pop starts big
  for look, v in pairs(looks) do
    local a = "Star" .. i .. look
    egg.add_animation{name=a, seconds=0.3, loop="oneshot"}
    egg.add_key{animation=a, id=s, property="fill", time=0.15, value=v[1], ease="ease_out"}
    for _, axis in ipairs({"scale_x", "scale_y"}) do
      egg.add_key{animation=a, id=s, property=axis, time=0, value=v[2]}
      egg.add_key{animation=a, id=s, property=axis, time=0.3, value=1, ease="spring"}
    end
    egg.add_state{machine=M, layer=L, name=a, animation=a}
  end
  egg.edit_state{machine=M, layer=L, state="Star" .. i .. "Off", start=true}
  local when = {Off={"lt", i}, On={"gt", i}, Pop={"eq", i}}
  for from in pairs(looks) do
    for to, c in pairs(when) do
      if from ~= to then
        egg.add_transition{machine=M, layer=L, from="Star" .. i .. from, to="Star" .. i .. to, input="rating", cmp=c[1], value=c[2], seconds=0.1}
      end
    end
  end
end

-- Slider: a track, a fill and a knob bound to `volume` (0..100); the script drags it.
egg.add_shape{kind="rect", x=60, y=146, width=240, height=8, fill=C.empty, name="SliderTrack"}
local fill = egg.add_shape{kind="rect", x=60, y=146, width=240, height=8, fill=C.main, name="SliderFill"}
egg.set{id=fill, property="pivot", value="left"}
egg.bind{property="volume", id=fill, target="scale_x", formula="clamp(x, 0, 100) / 100"}
local knob = egg.add_shape{kind="group", x=190, y=136, width=28, height=28, name="SliderKnob"}
touch(knob, 21, "Knob", 1.2, 28, 28)
local k = egg.add_shape{kind="ellipse", x=0, y=0, width=28, height=28, fill="#ffffff", name="KnobFace", parent=knob}
egg.set{id=k, property="stroke", value=C.main}
egg.set_effects{id=k, effects={{kind="shadow", dy=2, blur=4, color="#0f172a40"}}}
egg.bind{property="volume", id=knob, target="x", formula="46 + clamp(x, 0, 100) * 2.4"}
local value = egg.add_shape{kind="text", x=314, y=138, width=40, height=24, text="60", fill=C.ink, name="SliderValue"}
egg.set_text{id=value, size=16, weight=700}
egg.bind{property="volume_text", id=value, target="text"}

-- Tab bar: a pill, a white indicator bound to `tab_x`, four labels.
local bar = egg.add_shape{kind="rect", x=40, y=214, width=320, height=48, fill=C.track, name="TabBar"}
egg.set{id=bar, property="radius", value=24}
local ind = egg.add_shape{kind="rect", x=44, y=218, width=72, height=40, fill="#ffffff", name="TabIndicator"}
egg.set{id=ind, property="radius", value=20}
egg.set_effects{id=ind, effects={{kind="shadow", dy=2, blur=6, color="#0f172a33"}}}
egg.bind{property="tab_x", id=ind, target="x"}
for i, name in ipairs({"Home", "Shop", "Saved", "Me"}) do
  local g = egg.add_shape{kind="group", x=40 + (i - 1) * 80, y=214, width=80, height=48, name="Tab" .. name}
  touch(g, 10 + i, "Tab" .. name, 1.08, 80, 48)
  -- The label fills its tab and centres both ways, so it sits in the middle of the bar.
  local t = egg.add_shape{kind="text", x=0, y=0, width=80, height=48, text=name, fill=C.ink, name="TabLabel" .. name, parent=g}
  egg.set_text{id=t, size=15, weight=600, align="center", valign="middle", auto="fixed"}
  egg.set{id=t, property="w", value=80}
  egg.set{id=t, property="h", value=48}
  egg.add_listener{machine=M, id=g, event="click", input="tab", value=i}
end

egg.add_script{name="Drag", draws=1, source=[==[
return function()
  return {
    init = function(self) self.x, self.v, self.drag = 44, 0, false end,
    set = function(self, px) context:setNumber("volume", math.clamp((px - 60) / 240 * 100, 0, 100)) end,  -- track: x 60..300
    pointerDown = function(self, e)
      local p = e.position
      if p.x > 48 and p.x < 312 and p.y > 130 and p.y < 170 then self.drag = true; self:set(p.x) end
    end,
    pointerMove = function(self, e) if self.drag then self:set(e.position.x) end end,
    pointerUp = function(self) self.drag = false end,
    advance = function(self, dt)
      -- A spring toward the chosen tab: stiff, a little under-damped, so it overshoots once.
      local target = 44 + (math.max(1, context:getNumber("tab") or 1) - 1) * 80
      self.v += ((target - self.x) * 320 - self.v * 22) * dt
      self.x += self.v * dt
      context:setNumber("tab_x", self.x)
      context:setString("volume_text", tostring(math.floor((context:getNumber("volume") or 0) + 0.5)))
      return true
    end,
  }
end
]==]}
```

## Notes

- One `hover` and one `press` input serve every control: moving from star 2 to 3, `exit` sets 0,
  then `enter` sets 3. Stars fill in their own layers: 2 → 4 fills 3 and 4 and pops 4.
- A node script hears every pointer event on the artboard; it drags only when the press starts
  on the slider. The app may set `volume` and `tab` too.
- **Variations**: a stepped slider (round in `set`); a segmented control (two or three tabs);
  half stars (`rating` in steps of 0.5, a half shape per star).
