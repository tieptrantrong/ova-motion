# Recipe: a value widget (XP bar, gauge, level up)

One view model number, `progress` (0..100, set by the app), drives a gauge, an XP bar and a
label. A node script eases `shown` toward it and, at 100, levels up: the star pops, a ring flies
out, the bar bounces and drains. The "+20 XP" button has idle, hover and press states in the
machine `Widget`; the script reads its `pressed` input.

```egg-luau
local C = {paper="#312e81", panel="#1e1b4b", track="#3b3891", main="#818cf8", light="#e0e7ff", accent="#facc15", ink="#0b1020"}
for name, v in pairs({progress=60, shown=60, pop=0, bounce=0}) do egg.add_property{name=name, kind="number", default=v} end
egg.add_property{name="label", kind="string", default="60"}
egg.add_property{name="level", kind="string", default="LV 1"}
local function rect(name, x, y, w, h, fill, r, parent)
  local s = egg.add_shape{kind="rect", x=x, y=y, width=w, height=h, fill=fill, name=name, parent=parent}
  if r then egg.set{id=s, property="radius", value=r} end
  return s
end
local function text(name, s, x, y, w, size, color, parent)
  local t = egg.add_shape{kind="text", x=x, y=y, width=w, height=size + 8, text=s, fill=color, name=name, parent=parent}
  egg.set_text{id=t, size=size, weight=700, align="center", auto="height"}
  egg.set{id=t, property="w", value=w}
  return t
end
local function bind(prop, id, target, f) egg.bind{property=prop, id=id, target=target, formula=f} end

rect("Background", 0, 0, 400, 300, C.paper)
rect("Panel", 12, 12, 376, 276, C.panel, 20)

-- The gauge: a circle's stroke trimmed to 240 degrees, turned to open at the bottom.
local gauge = egg.add_shape{kind="group", x=40, y=60, width=140, height=180, name="Gauge"}
local function arc(name, color)
  local a = egg.add_shape{kind="ellipse", x=0, y=0, width=140, height=140, name=name, parent=gauge}
  egg.set_fill{id=a, type="none"}
  egg.set_stroke{id=a, color=color, width=14, cap="round", trim_start=0, trim_end=0.6667}
  egg.set{id=a, property="rot", value=150}
  return a
end
arc("GaugeTrack", C.track)
bind("shown", arc("GaugeFill", C.accent), "trim.end", "clamp(x, 0, 100) / 100 * 0.6667")
local needle = rect("Needle", 67, 16, 6, 54, C.light, 3, gauge)
egg.set{id=needle, property="pivot", value="bottom"}
bind("shown", needle, "rotation", "-120 + clamp(x, 0, 100) * 2.4")
egg.add_shape{kind="ellipse", x=60, y=60, width=20, height=20, fill=C.light, name="Hub", parent=gauge}
bind("label", text("GaugeValue", "60", 20, 106, 100, 32, C.light, gauge), "text")
text("GaugeUnit", "XP", 20, 148, 100, 14, C.main, gauge)

-- The bar: the ghost jumps to `progress`, the fill catches up; the group bounces.
local bar = egg.add_shape{kind="group", x=210, y=120, width=150, height=20, name="XpBar"}
rect("XpTrack", 0, 0, 150, 20, C.track, 10, bar)
for _, p in ipairs({{"XpGhost", "#c7d2fe80", "progress"}, {"XpFill", C.main, "shown"}}) do
  local r = rect(p[1], 0, 0, 150, 20, p[2], 10, bar)
  egg.set{id=r, property="pivot", value="left"}
  bind(p[3], r, "scale_x", "clamp(x, 0, 100) / 100")
end
bind("bounce", bar, "scale_y", "1 + x")
text("XpCaption", "to the next level", 210, 150, 150, 13, C.main)

-- The level: a star that pops and spins, a ring that flies out.
local ring = egg.add_shape{kind="ellipse", x=216, y=40, width=44, height=44, name="BurstRing"}
egg.set_fill{id=ring, type="none"}
egg.set_stroke{id=ring, color=C.accent, width=4}
bind("pop", ring, "opacity", "x")
local star = egg.add_shape{kind="star", x=220, y=44, width=36, height=36, fill=C.accent, name="LevelStar"}
bind("pop", star, "rotation", "(1 - x) * 144")
for _, axis in ipairs({"scale_x", "scale_y"}) do
  bind("pop", ring, axis, "2.2 - x * 1.2")
  bind("pop", star, axis, "1 + sin(x * pi) * 0.8")
end
bind("level", text("LevelBadge", "LV 1", 254, 46, 90, 24, C.light), "text")

-- The button: idle, hover (lighter, bigger), press (squashed); idle springs back.
local btn = egg.add_shape{kind="group", x=210, y=200, width=150, height=48, name="AddButton"}
local plate = rect("AddPlate", 0, 0, 150, 48, C.accent, 14, btn)
text("AddLabel", "+20 XP", 0, 12, 150, 18, C.ink, btn)
local function pose(name, seconds, sx, sy, color, ease)
  egg.add_animation{name=name, seconds=seconds, loop="oneshot"}
  egg.add_key{animation=name, id=btn, property="scale_x", time=seconds, value=sx, ease=ease}
  egg.add_key{animation=name, id=btn, property="scale_y", time=seconds, value=sy, ease=ease}
  egg.add_key{animation=name, id=plate, property="fill", time=seconds, value=color, ease=ease}
end
pose("idle", 0.25, 1, 1, C.accent, "spring"); pose("hover", 0.2, 1.05, 1.05, "#fde047", "ease_out")
pose("press", 0.1, 1.06, 0.9, "#eab308", "ease_out")
egg.add_state_machine{name="Widget", states={"idle", "hover", "press"}}
egg.add_input{machine="Widget", name="hovered", kind="bool"}
egg.add_input{machine="Widget", name="pressed", kind="bool"}
for _, t in ipairs({{"idle", "hover", "hovered", true}, {"hover", "idle", "hovered", false},
    {"hover", "press", "pressed", true}, {"press", "hover", "pressed", false}, {"press", "idle", "hovered", false}}) do
  egg.add_transition{machine="Widget", from=t[1], to=t[2], input=t[3], value=t[4], seconds=0.12}
end
for _, l in ipairs({{"enter", "hovered", true}, {"exit", "hovered", false}, {"down", "pressed", true}, {"up", "pressed", false}}) do
  egg.add_listener{machine="Widget", id=btn, event=l[1], input=l[2], value=l[3]}
end

egg.add_script{name="Value", draws=1, source=[==[
return function()
  return {
    init = function(self)
      self.shown, self.level, self.held, self.t = context:getNumber("progress") or 0, 1, false, -1
    end,
    advance = function(self, dt)
      local held, target = context:getBool("pressed") or false, context:getNumber("progress") or 0
      if held and not self.held and self.t < 0 then   -- a press adds 20
        target = math.min(100, target + 20)
        context:setNumber("progress", target)
      end
      self.held = held
      self.shown += (target - self.shown) * (1 - math.exp(-8 * dt))   -- ease out
      if self.t < 0 and self.shown > 99.5 then self.t, self.level = 0, self.level + 1 end
      local pop, bounce = 0, 0
      if self.t >= 0 then
        self.t += dt
        pop, bounce = math.max(0, 1 - self.t / 0.7), 0.35 * math.sin(self.t * 18) * math.exp(-self.t * 6)
        if self.t > 0.7 then context:setNumber("progress", 0); self.t = -1 end   -- drain
      end
      for k, v in pairs({shown=self.shown, pop=pop, bounce=bounce}) do context:setNumber(k, v) end
      context:setString("label", tostring(math.floor(self.shown + 0.5)))
      context:setString("level", "LV " .. self.level)
      return true
    end,
  }
end
]==]}
```

## Notes

- **Why a script**: a binding or a blend state follows its value at once; easing between two
  values the app sets needs something that keeps time. The script owns only the in-between
  (`shown`, `pop`, `bounce`). The app sets `progress` and reads `level`.
- The 8 in the ease sets the feel: 12 snaps, 4 drifts.
- **Variations**: a health bar (a colour property bound to `fill`, a shake instead of the
  burst); a ring (only `GaugeFill`, `trim_end` 1, the label in the middle).
