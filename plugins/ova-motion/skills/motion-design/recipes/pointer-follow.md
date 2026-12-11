# Recipe: a character that looks at the pointer

A round creature whose face turns toward the pointer and whose pupils follow it further, so it
seems to look at you. The Rive way: a move listener keeps an invisible dot under the pointer
(`follow`), and a **joystick** (`egg_add_joystick`) reads where the dot is in its box and scrubs two one-second
animations, `look_x` (left at 0 s, right at 1 s) and `look_y` (up at 0 s, down at 1 s). Their
middle (0.5 s) is the resting pose. A blink loop keeps it alive while the pointer rests.

```egg-luau
local INK, PAPER, BODY, SHADE, WHITE = "#2b2340", "#f6efe4", "#7cc4a4", "#5aa385", "#ffffff"
local stage = egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill=PAPER, name="Stage"}
egg.add_shape{kind="ellipse", x=140, y=248, width=120, height=14, fill="#2b234022", name="Shadow"}
local body = egg.add_shape{kind="ellipse", x=120, y=80, width=160, height=170, fill=BODY, name="Body"}
egg.set_stroke{id=body, color=INK, width=5}
local belly = egg.add_shape{kind="ellipse", x=150, y=170, width=100, height=70, fill=SHADE, name="Belly"}
-- The face: eyes and mouth in one group, so it slides as one; pupils inside the eyes slide more.
local parts, pupils = {}, {}
for i, ex in ipairs({158, 212}) do
  local white = egg.add_shape{kind="ellipse", x=ex, y=118, width=30, height=34, fill=WHITE, name="EyeWhite" .. i}
  egg.set_stroke{id=white, color=INK, width=4}
  local pupil = egg.add_shape{kind="ellipse", x=ex + 8, y=128, width=14, height=16, fill=INK, name="Pupil" .. i}
  local glint = egg.add_shape{kind="ellipse", x=ex + 15, y=130, width=5, height=5, fill=WHITE, name="Glint" .. i}
  local eye = egg.group{ids={white, pupil, glint}, name="Eye" .. i}
  pupils[i] = {id=pupil, x=8, y=10} -- grouped, it sits at (8, 10) inside its eye: key in that space
  parts[#parts + 1] = eye
end
local mouth = egg.add_path{points={{x=188, y=170, ox=6, oy=8}, {x=212, y=170, ix=-6, iy=8}}, closed=false, stroke=INK, stroke_width=4, name="Mouth"}
parts[#parts + 1] = mouth
local face = egg.group{ids=parts, name="Face"}
local fx, fy = 158, 118 -- the group's top-left, in the artboard

-- The joystick's two axes: 1 s one-shots keyed at the edges, linear, rest in the middle.
egg.add_animation{name="look_x", seconds=1, loop="oneshot"}
egg.add_animation{name="look_y", seconds=1, loop="oneshot"}
for _, k in ipairs({{"look_x", "x", fx, 14}, {"look_y", "y", fy, 10}}) do
  egg.add_key{animation=k[1], id=face, property=k[2], time=0, value=k[3] - k[4], ease="linear"}
  egg.add_key{animation=k[1], id=face, property=k[2], time=1, value=k[3] + k[4], ease="linear"}
  for _, p in ipairs(pupils) do
    egg.add_key{animation=k[1], id=p.id, property=k[2], time=0, value=p[k[2]] - k[4] * 0.35, ease="linear"}
    egg.add_key{animation=k[1], id=p.id, property=k[2], time=1, value=p[k[2]] + k[4] * 0.35, ease="linear"}
  end
end

-- Alive while resting: a slow breath and a blink every 4 s.
egg.add_animation{name="idle", seconds=4, loop="loop"}
for _, t in ipairs({{0, 1}, {2, 1.03}, {4, 1}}) do
  egg.add_key{animation="idle", id=body, property="scale_y", time=t[1], value=t[2], ease="ease_in_out"}
end
for i = 1, 2 do
  local eye = parts[i]
  for _, t in ipairs({{0, 1}, {3.5, 1}, {3.6, 0.1}, {3.72, 1}}) do
    egg.add_key{animation="idle", id=eye, property="scale_y", time=t[1], value=t[2], ease="ease_in_out"}
  end
end
egg.add_state_machine{name="Look", states={"idle"}}

-- An invisible dot the stage keeps under the pointer; the joystick reads it.
local dot = egg.add_shape{kind="ellipse", x=198, y=148, width=4, height=4, fill="#00000000", name="Pointer"}
egg.add_listener{machine="Look", id=stage, event="move", follow=dot}
egg.add_joystick{name="Gaze", x=200, y=150, width=400, height=300, x_animation="look_x", y_animation="look_y", source=dot}
```

Check it by moving the pointer: `egg play` with `--move 20,20 --advance 0.1` and
`--move 380,280 --advance 0.1`, or in the editor's play mode.

Notes:

- **Depth comes from different distances**: the face moves 14 px, the pupils 5 more inside their eyes,
  the body not at all. Highlights may move a little the other way.
- The joystick box sets the reach: as big as the stage, the eyes reach their edge only at the
  stage's edge; a smaller box makes it look sooner.
- The joystick follows at once. For a lazy head that lags behind the eyes, give the head its own
  joystick that reads a second dot, and move that dot toward the pointer in a node script
  (`games/scripting`), easing a fraction of the way each frame.
- Keep the look animations linear and their keys only at 0 and 1: the joystick is the easing.
