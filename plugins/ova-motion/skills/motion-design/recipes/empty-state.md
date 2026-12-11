# Recipe: an empty state with a lost little ghost

A "page not found" screen with personality: a ghost floats in the left third of a warm room,
breathes, blinks, and its eyes follow the pointer (a node script writes `look_x`, `look_y`,
-1..1, bound to the face; with no pointer it glances left and right by itself). The words and a
"Go home" button sit on the right; the button grows on hover, squashes on press, and its click
fires `home`, which reports the event `go_home`.

```egg-luau
local scene = egg.add_shape{kind="group", x=0, y=0, width=400, height=300, name="Scene"}
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill="#f3e9d7", name="Wall", parent=scene}
egg.add_shape{kind="rect", x=0, y=236, width=400, height=64, fill="#e2d1b3", name="Floor", parent=scene}
local shadow = egg.add_shape{kind="ellipse", x=70, y=238, width=80, height=12, fill="#c9b591", name="Shadow", parent=scene}

-- The ghost floats; its face looks around.
local ghost = art.place{x=60, y=88, width=100, height=120, name="Ghost", parent=scene,
  "<svg viewBox='0 0 100 120'>" ..
  "<path id='Body' d='M10 60 C10 25 28 5 50 5 C72 5 90 25 90 60 L90 108 Q82 100 74 108 Q66 116 58 108 Q50 100 42 108 Q34 116 26 108 Q18 100 10 108 Z' fill='#fffdf8' stroke='#2d2a4a' stroke-width='3.5' stroke-linejoin='round'/>" ..
  "<g id='Face'><g id='Eyes' pivot='50,50'>" ..
  "<ellipse cx='37' cy='50' rx='5.5' ry='8' fill='#2d2a4a'/><ellipse cx='63' cy='50' rx='5.5' ry='8' fill='#2d2a4a'/>" ..
  "<circle cx='35' cy='46' r='1.8' fill='#ffffff'/><circle cx='61' cy='46' r='1.8' fill='#ffffff'/></g>" ..
  "<path id='Brow' d='M56 34 Q64 30 71 35' stroke='#2d2a4a' stroke-width='3' stroke-linecap='round' fill='none'/>" ..
  "<ellipse id='Mouth' cx='50' cy='70' rx='4' ry='5' fill='#2d2a4a'/></g></svg>"}
egg.set{id=ghost, property="physics", value="fly"}

local title = egg.add_shape{kind="text", x=206, y=78, width=170, height=34, text="Nothing here", fill="#2d2a4a", name="Headline", parent=scene}
egg.set_text{id=title, size=28, weight=800}
local body = egg.add_shape{kind="text", x=206, y=118, width=168, height=40, text="This page drifted off. Let's get you back.", fill="#5b5670", name="Body", parent=scene}
egg.set_text{id=body, size=15, line_height=1.3, auto="height"}
egg.set{id=body, property="w", value=168}  -- wraps at this width
local btn = egg.add_shape{kind="group", x=206, y=174, width=124, height=44, name="HomeButton", parent=scene}
local plate = egg.add_shape{kind="rect", x=0, y=0, width=124, height=44, fill="#2d2a4a", name="Plate", parent=btn}
egg.set{id=plate, property="radius", value=12}
local label = egg.add_shape{kind="text", x=0, y=11, width=124, height=22, text="Go home", fill="#fff7e8", name="Label", parent=btn}
egg.set_text{id=label, size=16, weight=700, align="center", auto="fixed"}
egg.set{id=label, property="w", value=124}

-- Eyes follow the pointer; after 3 s without one they glance left, right, back.
for _, p in ipairs({"look_x", "look_y"}) do egg.add_property{name=p, kind="number", default=0} end
egg.bind{property="look_x", id=ghost.parts.Face, target="x", formula="x * 6"}
egg.bind{property="look_y", id=ghost.parts.Face, target="y", formula="x * 4"}
egg.add_script{name="Look", layer=scene, source=[[
local CX, CY = 110, 148   -- the ghost's eyes on the artboard
return function()
  return {
    init = function(self) self.x, self.y, self.tx, self.ty, self.idle, self.t = 0, 0, 0, 0, 3, 0 end,
    pointerMove = function(self, e)
      self.tx = math.clamp((e.position.x - CX) / 150, -1, 1)
      self.ty = math.clamp((e.position.y - CY) / 110, -1, 1)
      self.idle = 0
    end,
    advance = function(self, dt)
      self.idle += dt; self.t += dt
      if self.idle >= 3 then
        local p = self.t % 5
        self.tx = if p < 1.2 then -0.8 elseif p < 1.8 then 0 elseif p < 3 then 0.8 else 0
        self.ty = 0.2
      end
      local k = math.min(1, dt * 8)
      self.x += (self.tx - self.x) * k; self.y += (self.ty - self.y) * k
      context:setNumber("look_x", self.x); context:setNumber("look_y", self.y)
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

-- Alive: two slow bobs (the shadow shrinks as the ghost rises), a blink at uneven times.
egg.add_animation{name="float", seconds=5, loop="loop"}
key("float", ghost, "y", {{0, 88}, {1.25, 80}, {2.5, 88}, {3.75, 82}, {5, 88}}, "ease")
key("float", shadow, "scale_x", {{0, 1}, {1.25, 0.86}, {2.5, 1}, {3.75, 0.9}, {5, 1}}, "ease")
key("float", ghost.parts.Body, "scale_y", {{0, 1}, {1.25, 1.03}, {2.5, 1}, {3.75, 1.02}, {5, 1}}, "ease")
key("float", ghost.parts.Eyes, "scale_y", {{0, 1}, {1.4, 1}, {1.47, 0.1}, {1.56, 1}, {4.1, 1}, {4.17, 0.1}, {4.26, 1}, {4.31, 0.1}, {4.4, 1}}, "ease")
egg.set{id=ghost.parts.Body, property="pivot", value="bottom"}

-- Button: rest, hover (grow, lighter), press (squash, darker); the release springs back.
for _, p in ipairs({{"rest", 0.15, 1, 1, "#2d2a4a", "ease_out"}, {"hover", 0.25, 1.05, 1.05, "#454070", "spring"},
    {"press", 0.08, 1.03, 0.9, "#1f1c36", "ease_in"}}) do
  egg.add_animation{name=p[1], seconds=p[2], loop="oneshot"}
  key(p[1], btn, "scale_x", {{p[2], p[3]}}, p[6])
  key(p[1], btn, "scale_y", {{p[2], p[4]}}, p[6])
  key(p[1], plate, "fill", {{p[2], p[5]}}, "ease_out")
end
-- Home: the ghost's mouth opens, "oh!", and the app hears go_home.
egg.add_animation{name="stay", seconds=0.3, loop="oneshot"}
both("stay", ghost.parts.Mouth, {{0, 1}}, "hold")
egg.add_animation{name="leave", seconds=0.5, loop="oneshot"}
both("leave", ghost.parts.Mouth, {{0, 1}, {0.15, 1.6}, {0.5, 1}}, "spring")
egg.add_event{name="go_home", animation="leave", time=0}

egg.add_state_machine{name="screen", states={"float"}}
for _, n in ipairs({"hovered", "pressed"}) do egg.add_input{machine="screen", name=n, kind="bool"} end
egg.add_input{machine="screen", name="home", kind="trigger"}
egg.add_layer{machine="screen", name="button"}
for _, s in ipairs({"rest", "hover", "press"}) do egg.add_state{machine="screen", layer="button", name=s, animation=s} end
for _, t in ipairs({{"rest", "hover", "hovered", true}, {"hover", "rest", "hovered", false},
    {"hover", "press", "pressed", true}, {"press", "hover", "pressed", false}, {"press", "rest", "hovered", false}}) do
  egg.add_transition{machine="screen", layer="button", from=t[1], to=t[2], input=t[3], value=t[4], seconds=0.06}
end
egg.add_layer{machine="screen", name="nav"}
egg.add_state{machine="screen", layer="nav", name="stay", animation="stay"}
egg.add_state{machine="screen", layer="nav", name="leave", animation="leave"}
egg.add_transition{machine="screen", layer="nav", from="stay", to="leave", input="home"}
local back = egg.add_transition{machine="screen", layer="nav", from="leave", to="stay", seconds=0.1}
egg.edit_transition{machine="screen", transition=back, exit_time=1}

for ev, v in pairs({enter=true, exit=false}) do egg.add_listener{machine="screen", id=btn, event=ev, input="hovered", value=v} end
for ev, v in pairs({down=true, up=false}) do egg.add_listener{machine="screen", id=btn, event=ev, input="pressed", value=v} end
egg.add_listener{machine="screen", id=btn, event="click", input="home"}
```

## Notes

- Composition: the ghost, the focal point, on the left third line over a floor, so it reads as
  a room, not a void; the words left-aligned on the right, headline, body, one action.
- The face is bound, not keyed: the script owns `look_x`/`look_y`; the float layer keys only
  `Ghost`, `Shadow`, `Body` and `Eyes`. Blinks are uneven (one single, one double).
- Variations: "no results" as a magnifier with the same eyes in its lens, tilting on its handle
  instead of floating; an empty inbox with the ghost `physics="in Envelope"`, only eyes moving.
