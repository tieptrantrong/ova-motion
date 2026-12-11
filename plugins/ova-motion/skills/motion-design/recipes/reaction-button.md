# Recipe: a like button that bursts

A heart and a count, as on social apps. One state machine, three layers: pointer (hover grows
the chip, press squashes it), like (a click toggles `liked`: the heart fills and pops, a ring
expands and fades, eight sparks fly out; un-liking settles quickly) and alive (a heartbeat now
and then). A node script moves the count (`count_text`, bound to the label) by one.

```egg-luau
local cx, cy = 168, 150   -- the heart's centre; the chip sits at 118, 122
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill="#e6dccf", name="Page"}
local chip = egg.add_shape{kind="group", x=118, y=122, width=150, height=56, name="Reaction"}
local plate = egg.add_shape{kind="rect", x=0, y=0, width=150, height=56, fill="#ffffff", name="Plate", parent=chip}
egg.set{id=plate, property="radius", value=28}
egg.set_stroke{id=plate, color="#fda4af", width=1.5}
egg.set_effects{id=plate, effects={{kind="shadow", dy=2, blur=6, color="#9f123926"}}}

-- Behind the heart: the ring and the sparks, hidden at rest; each spark waits 14 px out on its ray.
local hx, hy = cx - 118, cy - 122
local ring = egg.add_shape{kind="ellipse", x=hx - 22, y=hy - 22, width=44, height=44, fill="#ffffff00", name="Ring", parent=chip}
egg.set_stroke{id=ring, color="#fb7185", width=3}
egg.set{id=ring, property="opacity", value=0}
local sparks = {}
for i = 1, 8 do
  local a = math.rad(i * 45 - 22.5)
  sparks[i] = egg.add_shape{kind="ellipse", x=hx - 3 + math.cos(a) * 14, y=hy - 3 + math.sin(a) * 14, width=6, height=6,
    fill=(i % 2 == 0) and "#f59e0b" or "#f43f5e", name="Spark" .. i, parent=chip}
  egg.set{id=sparks[i], property="opacity", value=0}
end

-- The heart: the outer group beats (alive layer), the inner one pops (like layer).
local beat = egg.add_shape{kind="group", x=hx - 16, y=hy - 15, width=32, height=30, name="HeartBeat", parent=chip}
local heart = art.place{x=0, y=0, width=32, height=30, name="Heart", parent=beat,
  "<svg viewBox='0 0 48 44'><path id='HeartShape' d='M24 42 C10 32 2 24 2 14 C2 7 7 2 13 2 C18 2 22 5 24 9 C26 5 30 2 35 2 C41 2 46 7 46 14 C46 24 38 32 24 42 Z' fill='#ffe4e6' stroke='#9f1239' stroke-width='3.5' stroke-linejoin='round'/></svg>"}
local shape = heart.parts.HeartShape

local label = egg.add_shape{kind="text", x=78, y=16, width=56, height=24, text="128", fill="#881337", name="Count", parent=chip}
egg.set_text{id=label, size=20, weight=700}
egg.add_property{name="count_text", kind="string", default="128"}
egg.bind{property="count_text", id=label, target="text"}
-- +1 when `liked` turns on, -1 when it turns off.
egg.add_script{name="Counter", layer=chip, source=[[
return function()
  return {
    init = function(self) self.was = context:getBool("liked") or false end,
    advance = function(self, seconds)
      local now = context:getBool("liked") or false
      if now ~= self.was then
        local n = tonumber(context:getString("count_text") or "") or 0
        context:setString("count_text", tostring(n + (if now then 1 else -1)))
        self.was = now
      end
      return true
    end,
  }
end
]]}

local function key(anim, target, prop, keys, ease)
  for _, k in ipairs(keys) do
    egg.add_key{animation=anim, id=target, property=prop, time=k[1], value=k[2], ease=k[3] or ease}
  end
end
local function both(anim, target, keys, ease)
  key(anim, target, "scale_x", keys, ease); key(anim, target, "scale_y", keys, ease)
end

-- Pointer layer: rest, hover (grow), press (squash); the release springs back to hover.
for _, p in ipairs({{"rest", 0.15, 1, 1, "ease_out"}, {"hover", 0.25, 1.05, 1.05, "spring"}, {"press", 0.08, 1.04, 0.9, "ease_in"}}) do
  egg.add_animation{name=p[1], seconds=p[2], loop="oneshot"}
  key(p[1], chip, "scale_x", {{p[2], p[3]}}, p[5])
  key(p[1], chip, "scale_y", {{p[2], p[4]}}, p[5])
end
egg.add_state_machine{name="like", states={"rest", "hover", "press"}}
for _, n in ipairs({"hovered", "pressed", "liked"}) do egg.add_input{machine="like", name=n, kind="bool"} end
for _, t in ipairs({{"rest", "hover", "hovered", true}, {"hover", "rest", "hovered", false},
    {"hover", "press", "pressed", true}, {"press", "hover", "pressed", false}, {"press", "rest", "hovered", false}}) do
  egg.add_transition{machine="like", from=t[1], to=t[2], input=t[3], value=t[4], seconds=0.06}
end

-- Like layer: each state keys what the other changes.
egg.add_animation{name="unliked", seconds=0.25, loop="oneshot"}
key("unliked", shape, "fill", {{0, "#ffe4e6"}}, "hold")
key("unliked", shape, "stroke", {{0, "#9f1239"}}, "hold")
both("unliked", heart, {{0, 0.85}, {0.25, 1}}, "ease_out")
key("unliked", ring, "opacity", {{0, 0}}, "hold")
egg.add_animation{name="liked", seconds=0.7, loop="oneshot"}
key("liked", shape, "fill", {{0, "#ffe4e6"}, {0.08, "#f43f5e"}}, "ease_out")
key("liked", shape, "stroke", {{0, "#9f1239"}, {0.08, "#be123c"}}, "ease_out")
both("liked", heart, {{0, 0.6}, {0.18, 1.3}, {0.32, 0.92}, {0.45, 1}}, "ease_out")
both("liked", ring, {{0, 0.4}, {0.45, 1.7}}, "ease_out")
key("liked", ring, "opacity", {{0, 0.9}, {0.45, 0}}, "ease_out")
for i, s in ipairs(sparks) do
  local a, t0 = math.rad(i * 45 - 22.5), 0.04 + ((i * 3) % 8) * 0.01  -- a ragged start reads as a burst
  key("liked", s, "x", {{t0, hx - 3 + math.cos(a) * 14}, {t0 + 0.5, hx - 3 + math.cos(a) * 40}}, "ease_out")
  key("liked", s, "y", {{t0, hy - 3 + math.sin(a) * 14}, {t0 + 0.5, hy - 3 + math.sin(a) * 40}}, "ease_out")
  key("liked", s, "opacity", {{0, 0, "hold"}, {t0, 1}, {t0 + 0.5, 0}}, "ease_in")
  key("unliked", s, "opacity", {{0, 0}}, "hold")
end
egg.add_event{name="liked", animation="liked", time=0}
egg.add_layer{machine="like", name="toggle"}  -- answers the layer's name
egg.add_state{machine="like", layer="toggle", name="unliked", animation="unliked"}
egg.add_state{machine="like", layer="toggle", name="liked", animation="liked"}
egg.add_transition{machine="like", layer="toggle", from="unliked", to="liked", input="liked", value=true}
egg.add_transition{machine="like", layer="toggle", from="liked", to="unliked", input="liked", value=false}

-- Alive layer: a soft double beat every 3 s.
egg.add_animation{name="beat", seconds=3, loop="loop"}
both("beat", beat, {{0, 1}, {2.4, 1}, {2.52, 1.08}, {2.64, 1}, {2.76, 1.05}, {3, 1}}, "ease_out")
egg.add_layer{machine="like", name="alive"}
egg.add_state{machine="like", layer="alive", name="beat", animation="beat"}

-- Listen on the group: the heart and the label would swallow the pointer.
for ev, v in pairs({enter=true, exit=false}) do egg.add_listener{machine="like", id=chip, event=ev, input="hovered", value=v} end
for ev, v in pairs({down=true, up=false}) do egg.add_listener{machine="like", id=chip, event=ev, input="pressed", value=v} end
egg.add_listener{machine="like", id=chip, event="click", input="liked", value="toggle"}
```

## Notes

- The app sets `count_text` (the total, as text: a text binding shows a string) and `liked`,
  and hears the event `liked` each time the heart fills. The script moves the count only when
  `liked` changes, so setting both at load does not jump.
- The layers never key the same property: pointer scales `Reaction`, like scales `Heart` and
  paints `HeartShape`, alive scales `HeartBeat`. The burst plays once per like, never looped.

- Variations: a repost (two arrows that spin 180 degrees, `linear` only for the spin, and turn
  green), a bookmark (drops 4 px and fills; ring, no sparks), `1.2K` formatting in the script.
