# Recipe: a rigged cartoon character with idle, walk, run, jump and wave

A side-view cartoon kid on bones. Every part is drawn with construct markup (`drawing/construct`:
tapered `capsule`s, smooth `curve`s, one outline, cel `shade`) and imported **into its bone**
(`egg_import_svg` with `parent` = the bone), so it moves with that bone; skin is only for parts
that bend (below). The motion: an idle that is alive (breath and an irregular blink on a layer of
its own), walk and run cycles keyed at their poses, a jump with anticipation and gravity, and a
wave that keeps the hand off the face. One machine: a `speed` number picks idle, walk or run;
`jump` and `wave` triggers work from any state and hand back to the gait `speed` asks for.

What makes it read as a cartoon and not a stick figure:

- **Head about a third of the height** (2.5-3 heads tall for a kid), a round skull with the jaw
  and chin forward, the **nose a bump in the profile** (not a dot on the face), the ear at the
  middle of the head, one eye with a catchlight, a brow, a mouth.
- **Hair as one mass** with a shaped fringe edge, over the top and back of the skull.
- **Bodies are masses, limbs taper**: a shirt shaped like a torso, thigh wider than shin,
  rounded hands with a thumb, shoes with a sole; one outline colour and width everywhere.
- **Far side a step darker** and behind; the near arm drawn last.

```egg-luau
local INK = "#2b1d16"
-- Near and far colours: the far side is a step darker.
local NEAR = {skin="#f2c09a", skinS="#dc9e78", shirt="#2f8f83", shirtS="#23736a", shorts="#3d4f7c", shortsS="#2f3e63"}
local FAR = {skin="#d9a07c", skinS="#c0835f", shirt="#24766c", shirtS="#1b5c55", shorts="#2f3d61", shortsS="#25304d"}
local HAIR, HAIRS, SHOE, SHOES, SOLE = "#4a2c1d", "#371f14", "#e2553b", "#bf4128", "#f4efe6"
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill="#e3eef0", name="Wall"}
egg.add_shape{kind="rect", x=0, y=292, width=400, height=8, fill="#d9c9a8", name="Floor"}

-- Bones at the joints. Pelvis (the hip) carries everything; legs and arms point down (90),
-- the spine up (-90); Head turns back to 0 so the head is drawn the right way up.
local HX, HY = 200, 188
local pelvis = egg.add_bone{name="Pelvis", x=HX, y=HY, length=12, rotation=0}
egg.set{id=pelvis, property="physics", value="stand Floor"}
local B = {Pelvis=pelvis}
local function bone(name, parent, x, y, len, rot) B[name] = egg.add_bone{name=name, parent=B[parent], x=x, y=y, length=len, rotation=rot} return B[name] end

-- Each part is drawn with construct markup (drawing/construct) in its bone's own space and
-- imported into that bone, so it moves with it. A leg or arm bone's x runs down the limb and
-- its -y points forward. light is given in the bone's space: the world's top-left light
-- (-6, -6) is (-6, 6) in a bone that points down and (6, -6) in one that points up.
local function art(parent, name, light, body)
  return egg.import_svg{parent=B[parent], x=-150, y=-150, name=name,
    svg="<svg width='300' height='300' viewBox='-150 -150 300 300' light='" .. light .. "'>" .. body .. "</svg>"}
end
local function line(fill, shade) return "fill='" .. fill .. "' shade='" .. shade .. "' stroke='" .. INK .. "' stroke-width='3'" end
local DOWN, UP = "-6,6", "6,-6"

local function leg(side, c)
  bone("Thigh" .. side, "Pelvis", side == "Near" and 3 or -3, 0, 46, 90)
  bone("Shin" .. side, "Thigh" .. side, 46, 0, 44, 0)
  art("Thigh" .. side, "Thigh" .. side .. "Art", DOWN,
    "<capsule id='Thigh" .. side .. "Skin' x1='0' y1='0' r1='13' x2='46' y2='0' r2='10' " .. line(c.skin, c.skinS) .. "/>" ..
    "<rect inside='Thigh" .. side .. "Skin' id='Shorts" .. side .. "' x='-20' y='-20' width='44' height='40' fill='" .. c.shorts .. "'/>")
  art("Shin" .. side, "Shin" .. side .. "Art", DOWN,
    "<capsule id='Shin" .. side .. "Skin' x1='0' y1='0' r1='10' x2='44' y2='0' r2='8' " .. line(c.skin, c.skinS) .. "/>" ..
    "<capsule id='Shoe" .. side .. "' x1='49' y1='6' r1='8' x2='51' y2='-15' r2='9' " .. line(SHOE, SHOES) .. "/>" ..
    "<rect inside='Shoe" .. side .. "' id='Sole" .. side .. "' x='55' y='-30' width='10' height='50' fill='" .. SOLE .. "'/>")
end
local function arm(side, c)
  bone("Arm" .. side, "Spine", 52, 0, 30, side == "Near" and 176 or 186)
  bone("Fore" .. side, "Arm" .. side, 30, 0, 28, 0)
  art("Arm" .. side, "Arm" .. side .. "Art", DOWN,
    "<capsule id='Arm" .. side .. "Skin' x1='0' y1='0' r1='8' x2='30' y2='0' r2='7' " .. line(c.skin, c.skinS) .. "/>" ..
    "<capsule inside='Arm" .. side .. "Skin' id='Sleeve" .. side .. "' x1='-6' y1='0' r1='12' x2='12' y2='0' r2='11' fill='" .. c.shirt .. "'/>")
  art("Fore" .. side, "Fore" .. side .. "Art", DOWN,
    "<capsule id='Fore" .. side .. "Skin' x1='0' y1='0' r1='7' x2='26' y2='0' r2='6' " .. line(c.skin, c.skinS) .. "/>" ..
    "<capsule id='Thumb" .. side .. "' x1='27' y1='-4' r1='3.5' x2='29' y2='-11' r2='3' " .. line(c.skin, c.skinS) .. "/>" ..
    "<circle id='Hand" .. side .. "' cx='32' cy='0' r='8.5' " .. line(c.skin, c.skinS) .. "/>")
end

-- Back to front: far leg, near leg, the shorts over both hips, then the spine (far arm, shirt,
-- head, near arm). A bone's children draw in the order they were made.
leg("Far", FAR)
leg("Near", NEAR)
art("Pelvis", "Hips", "-6,-6", "<curve id='HipsCloth' closed='true' points='-19,-10 19,-10 21,8 2,15 -18,9' " .. line(NEAR.shorts, NEAR.shortsS) .. "/>")
bone("Spine", "Pelvis", 0, -4, 58, -90)
arm("Far", FAR)
-- The shirt in the spine's space: x is up the back, y is forward.
local shirt = art("Spine", "Shirt", UP, "<curve id='ShirtCloth' closed='true' points='-2,-19 -2,19 20,23 40,19 54,11 60,2 56,-12 30,-18' " .. line(NEAR.shirt, NEAR.shirtS) .. "/>" ..
  "<arc id='Collar' cx='58' cy='0' r='7' start='200' end='340' stroke='" .. INK .. "' stroke-width='3' stroke-linecap='round'/>")
bone("Head", "Spine", 60, 0, 30, 90)
-- The head, drawn upright around the neck (0, 0): a round skull, the jaw and chin forward, the
-- nose a bump in the profile, one eye with a catchlight, brow, smile, hair with a fringe, ear.
local headArt = art("Head", "HeadArt", "-6,-6",
  "<capsule id='Neck' x1='0' y1='-6' r1='7' x2='1' y2='6' r2='7' " .. line(NEAR.skin, NEAR.skinS) .. "/>" ..
  "<curve id='Skull' closed='true' points='0,-92 30,-86 46,-68 50,-50 57,-43 58,-35 51,-30 51,-20 43,-9 26,-2 6,-2 -16,-8 -34,-24 -40,-48 -34,-74 -18,-88' " .. line(NEAR.skin, NEAR.skinS) .. "/>" ..
  "<curve id='Hair' closed='true' points='-38,-36 -42,-64 -28,-90 2,-100 34,-92 54,-74 52,-62 42,-66 34,-60 24,-68 10,-60 -6,-64 -14,-50 -24,-36' " .. line(HAIR, HAIRS) .. "/>" ..
  "<ellipse id='Ear' cx='-6' cy='-42' rx='9' ry='12' " .. line(NEAR.skin, NEAR.skinS) .. "/>" ..
  "<arc id='EarFold' cx='-5' cy='-42' r='5' start='120' end='300' stroke='" .. NEAR.skinS .. "' stroke-width='2.5' stroke-linecap='round'/>" ..
  "<g id='Eye'><ellipse cx='32' cy='-48' rx='5.5' ry='8' fill='" .. INK .. "'/><circle cx='34' cy='-51' r='2.2' fill='#ffffff'/></g>" ..
  "<arc id='Brow' cx='31' cy='-56' r='10' start='235' end='305' stroke='" .. HAIR .. "' stroke-width='3.5' stroke-linecap='round'/>" ..
  "<arc id='Smile' cx='38' cy='-26' r='8' start='30' end='120' stroke='" .. INK .. "' stroke-width='3' stroke-linecap='round'/>" ..
  "<ellipse id='MouthOpen' cx='40' cy='-24' rx='5' ry='6' fill='#7a2630' stroke='" .. INK .. "' stroke-width='2.5' opacity='0'/>" ..
  "<ellipse id='Lid' cx='32' cy='-48' rx='7' ry='9.5' fill='" .. NEAR.skin .. "' opacity='0'/>")
arm("Near", NEAR)
local lid, face, torso = headArt.parts.Lid, headArt.parts.Skull, shirt.parts.ShirtCloth

-- A drawing swap: the smile and an open mouth, one shown at a time. "hold" switches them in one
-- frame; every action keys both, so none leaves the other mouth showing.
local function mouth(anim, t, open)
  egg.add_key{animation=anim, id=headArt.parts.Smile, property="opacity", time=t, value=open and 0 or 1, ease="hold"}
  egg.add_key{animation=anim, id=headArt.parts.MouthOpen, property="opacity", time=t, value=open and 1 or 0, ease="hold"}
end

-- Pose keys: a few poses per cycle with easing between, never a key every frame.
-- fall: the body's y eases like gravity, ease_in where it drops, ease_out where it rises.
local function pose(anim, t, p, fall)
  for bone, v in pairs(p) do
    if bone == "y" then
      egg.add_key{animation=anim, id=pelvis, property="y", time=t, value=HY + v, ease=fall or "ease_in_out"}
    else
      egg.add_key{animation=anim, id=B[bone], property="rotation", time=t, value=v, ease="ease_in_out"}
    end
  end
end
local REST = {y=0, Spine=-90, Head=90, ThighNear=86, ShinNear=2, ThighFar=95, ShinFar=0, ArmNear=176, ForeNear=0, ArmFar=186, ForeFar=0}
local function with(over) local p = {} for k, v in pairs(REST) do p[k] = v end for k, v in pairs(over) do p[k] = v end return p end

-- Idle: breathe, a slow weight shift; the blink lives on its own layer below.
egg.add_animation{name="idle", seconds=3, loop="loop"}
pose("idle", 0, REST)
pose("idle", 1.5, with({y=1, Spine=-88, Head=87, ArmNear=177, ArmFar=183, ForeNear=-4}))
pose("idle", 3, REST)

-- Walk, 1 s: contact (0), passing (0.25), other contact (0.5), passing (0.75). Body lowest on
-- contact, highest on passing; arms swing against the legs; the far side is half a cycle later.
local function cycle(name, secs, a)
  egg.add_animation{name=name, seconds=secs, loop="loop"}
  local legs = {{a.fwd, a.knee0}, {90, a.knee1}, {a.back, a.knee2}, {90 - a.lift, a.swing}}
  for i = 0, 4 do
    local n, f = legs[i % 4 + 1], legs[(i + 2) % 4 + 1]
    local up = (i % 2 == 1)
    pose(name, secs * i / 4, {y=up and a.high or a.low, Spine=a.lean, Head=-a.lean,
      ThighNear=n[1], ShinNear=n[2], ThighFar=f[1], ShinFar=f[2],
      ArmNear=(i % 4 == 0) and 180 + a.arm or (i % 4 == 2) and 180 - a.arm or 180, ForeNear=-a.elbow,
      ArmFar=(i % 4 == 2) and 180 + a.arm or (i % 4 == 0) and 180 - a.arm or 180, ForeFar=-a.elbow},
      up and "ease_in" or "ease_out")
  end
end
cycle("walk", 1.0, {fwd=66, back=112, lift=8, knee0=4, knee1=12, knee2=14, swing=48, low=3, high=-2, lean=-87, arm=22, elbow=14})
cycle("run", 0.6, {fwd=50, back=124, lift=35, knee0=18, knee1=40, knee2=20, swing=95, low=2, high=-10, lean=-76, arm=42, elbow=80})

-- Jump: crouch to load, launch, tuck at the top, land low, settle.
egg.add_animation{name="jump", seconds=1.1, loop="oneshot"}
-- Knees bend enough in the crouch that the feet stay on the floor.
pose("jump", 0, REST, "ease_in")
pose("jump", 0.22, with({y=10, Spine=-80, ThighNear=52, ShinNear=70, ThighFar=56, ShinFar=66, ArmNear=215, ArmFar=210}), "ease_out")
pose("jump", 0.5, with({y=-38, Spine=-92, ThighNear=62, ShinNear=60, ThighFar=66, ShinFar=64, ArmNear=120, ArmFar=130, ForeNear=-30}), "ease_in")
pose("jump", 0.78, with({y=10, Spine=-82, ThighNear=52, ShinNear=70, ThighFar=56, ShinFar=66, ArmNear=160}), "ease_out")
pose("jump", 1.1, REST)
mouth("jump", 0, false) mouth("jump", 0.22, true) mouth("jump", 0.78, false)

-- Wave: the arm comes forward at chest height and the hand waves below the chin. A big cartoon
-- head fills the space above the shoulder, so an arm raised there would cross the face.
egg.add_animation{name="wave", seconds=1.6, loop="oneshot"}
pose("wave", 0, REST)
pose("wave", 0.25, with({ArmNear=110, ForeNear=-25, Head=86}))
for i, t in ipairs({0.45, 0.65, 0.85, 1.05}) do pose("wave", t, {ForeNear=(i % 2 == 1) and -60 or -25}) end
pose("wave", 1.25, with({ArmNear=110, ForeNear=-25, Head=86}))
pose("wave", 1.6, REST)
mouth("wave", 0, false) mouth("wave", 0.25, true) mouth("wave", 1.25, false)

-- Blink: a lid over the eye, twice at uneven times in a 5.3 s loop.
egg.add_animation{name="blink", seconds=5.3, loop="loop"}
for _, k in ipairs({{0, 0}, {2.1, 0}, {2.16, 1}, {2.26, 0}, {4.4, 0}, {4.46, 1}, {4.54, 0}, {4.62, 1}, {4.72, 0}, {5.3, 0}}) do
  egg.add_key{animation="blink", id=lid, property="opacity", time=k[1], value=k[2], ease="hold"}
end

local M = "Kid"
egg.add_state_machine{name=M, states={"idle", "walk", "run", "jump", "wave"}}
egg.add_input{machine=M, name="speed", kind="number"}
egg.add_input{machine=M, name="jump", kind="trigger"}
egg.add_input{machine=M, name="wave", kind="trigger"}
local GAIT = {"idle", "walk", "run"}
for from = 1, 3 do for to = 1, 3 do
  if from ~= to then egg.add_transition{machine=M, from=GAIT[from], to=GAIT[to], input="speed", value=to - 1, seconds=0.25} end
end end
-- Actions start from "any" state (tried first, so a trigger is never lost mid-blend) and return,
-- once played (exit_time 1), to the gait speed asks for.
for _, act in ipairs({"jump", "wave"}) do
  egg.add_transition{machine=M, from="any", to=act, input=act, seconds=0.1}
  for g = 1, 3 do
    local back = egg.add_transition{machine=M, from=act, to=GAIT[g], input="speed", value=g - 1, seconds=0.2}
    egg.edit_transition{machine=M, transition=back, exit_time=1}
  end
end
-- Here a click on the face waves and a click on the shirt jumps; in a game the app fires them.
egg.add_listener{machine=M, id=face, event="click", input="wave"}
egg.add_listener{machine=M, id=torso, event="click", input="jump"}
egg.add_layer{machine=M, name="Face"}
egg.add_state{machine=M, layer="Face", name="blink", animation="blink"}
```

## Notes

- **Bones first, at the joints**: pelvis, spine, head; thigh and shin, upper arm and forearm per
  side. A child bone sits at its parent's length (`x` = length, `y` = 0) and its `rotation` is
  relative to the parent. One root (`Pelvis`) carries all, so one `y` key bobs the whole body.
- **Parts live in their bone's space**: a leg or arm bone's x runs down the limb, so a segment is
  a capsule from (0, 0) to (length, 0) and a shoe points along -y (forward). Turn the head bone
  back to an absolute 0 to draw the head the right way up. Give `light` in the bone's space too.
- **Draw order is the bones' order**: a bone's children draw in the order they were made, so make
  the far leg's bones, the near leg's, the hips, then the spine with the far arm, the shirt, the
  head and the near arm.
- **Skin only what bends** (a tail, a long body, a sleeve): `egg_bind_skin` a plain `curve` with a
  stroke and points along its length to a chain of bones. Rigid parts are imported into a bone.
- **Cycles from poses**: 4 poses (contact, passing, contact, passing) with `ease_in_out` between,
  the far side half a cycle later, arms against legs. Walk 1-1.2 s, run 0.5-0.7 s with a forward
  lean and the knee lifted high (`motion/physics`). The body's `y` falls with `ease_in` and rises
  with `ease_out`. Keys every 0.1 s from a sine read as linear and the lint warns on every track.
- **Idle is alive, not frozen**: a slow breath and weight shift, and a blink at uneven times on
  a layer of its own (it animates only the lid, so it plays over every state).
- **Actions**: transitions from `"any"` for triggers, back to the gait with `exit_time` 1. A
  trigger only on transitions out of idle is lost while the machine is still blending.
- **Swap drawings for what rotation cannot do**: a mouth that opens, a hand that changes shape.
  Both drawings sit in the same bone, the second at `opacity` 0, and `"hold"` keys switch them
  (`drawing/animation-ready`). Key the swap in every action that can interrupt another.
- **Keep hands off the face**: with a big cartoon head, an arm raised above the shoulder crosses
  the face; wave in front of the chest, below the chin, and check the frames.
- **Check every state**: `egg_render` with `filmstrip: true` and `animation` for each cycle (the
  feet meet the floor on contact; the jump stays inside the artboard), then `machine` with
  `steps` such as `[{input:"speed", value:1}, {wait:1}, {input:"jump"}, {wait:1}]`.
- **Animals**: the same rig on four legs (back legs bend forward at the knee, back at the hock;
  `drawing/figure`), the head drawn upright on its bone, the tail a curve skinned to three bones.
- **Walking across the screen**: the cycle stays in place; move the character's root (or scroll
  the ground) by about the step length per half cycle.
