# Recipe: a cast character (an Ovling)

Pip, the Ova cast's hatchling: a yellow ball still wearing half its eggshell, a sprout on its
head. Built to the Ova kit and the character contract (`drawing/house-style`), so any Ova game
can host it.

## Anchors (240 x 250, axis x=120, ground y=239)

```
ball c=(120,182) r46   shell: the ball's circle r49 below a zigzag y=193..203
eye line y=165, eyes at axis -+18   mouth top y=177   shoulder (80,172) -> hand (64,188)
sprout (120,140) -> (121,122), leaves to (103,113)   feet c=(104,232), behind the shell
```

## Draw (one `egg_import_svg`)

```svg
<svg width='240' height='250' viewBox='0 0 240 250' light='-5,-5'>
<g id='Body' pivot='120,239'>
<ellipse id='FootL' cx='104' cy='232' rx='12' ry='7' fill='#ffd34d' shade='#f2b02e' stroke='#3b2a20' stroke-width='4' mirror='x'/>
<circle id='Ball' cx='120' cy='182' r='46' fill='#ffd34d' shade='#f2b02e' stroke='#3b2a20' stroke-width='4'/>
<ellipse inside='Ball' id='Tummy' cx='120' cy='196' rx='30' ry='20' fill='#fff1b8'/>
<g id='Sprout' pivot='120,140'>
<capsule id='Stem' x1='120' y1='140' r1='2.6' x2='121' y2='122' r2='2.6' fill='#5cc35a' stroke='#3b2a20' stroke-width='3'/>
<capsule id='LeafL' x1='119' y1='124' r1='2' x2='103' y2='113' r2='7' fill='#5cc35a' stroke='#3b2a20' stroke-width='3' mirror='x:120'/>
</g>
<path id='Shell' d='M74,200 L83,193 L92,203 L101,193 L110,203 L120,193 L130,203 L139,193 L148,203 L157,193 L166,200 A49,49 0 0,1 74,200 Z' fill='#fffaf0' shade='#e9dfc9' stroke='#3b2a20' stroke-width='4' stroke-linejoin='round'/>
<capsule id='ArmL' x1='80' y1='172' r1='8' x2='64' y2='188' r2='7' fill='#ffd34d' shade='#f2b02e' stroke='#3b2a20' stroke-width='4' mirror='x' pivot='80,172'/>
<g id='Head' pivot='120,182'>
<g id='EyeL' mirror='x' pivot='102,165'><ellipse cx='102' cy='165' rx='7.5' ry='9.5' fill='#2b1d16'/><circle cx='99.4' cy='161.2' r='2.9' fill='#ffffff'/></g>
<ellipse id='CheekL' cx='93' cy='180' rx='7' ry='4.5' fill='#ff9a8a' fill-opacity='0.6' mirror='x'/>
<path id='Mouth' d='M111,177 C112,189 128,189 129,177 Q120,180 111,177 Z' fill='#7a2e2e' stroke='#3b2a20' stroke-width='3' stroke-linejoin='round' pivot='120,177'/>
</g>
</g></svg>
```

The same as one `egg_run_script`, with the first two animations keyed on the named parts the
import returns (`r.parts`):

```egg-luau
local pip = egg.import_svg{x=80, y=20, svg=[[
<svg width='240' height='250' viewBox='0 0 240 250' light='-5,-5'>
<g id='Body' pivot='120,239'>
<ellipse id='FootL' cx='104' cy='232' rx='12' ry='7' fill='#ffd34d' shade='#f2b02e' stroke='#3b2a20' stroke-width='4' mirror='x'/>
<circle id='Ball' cx='120' cy='182' r='46' fill='#ffd34d' shade='#f2b02e' stroke='#3b2a20' stroke-width='4'/>
<ellipse inside='Ball' id='Tummy' cx='120' cy='196' rx='30' ry='20' fill='#fff1b8'/>
<g id='Head' pivot='120,182'>
<g id='EyeL' mirror='x' pivot='102,165'><ellipse cx='102' cy='165' rx='7.5' ry='9.5' fill='#2b1d16'/><circle cx='99.4' cy='161.2' r='2.9' fill='#ffffff'/></g>
<path id='Mouth' d='M111,177 C112,189 128,189 129,177 Q120,180 111,177 Z' fill='#7a2e2e' stroke='#3b2a20' stroke-width='3' stroke-linejoin='round' pivot='120,177'/>
</g>
</g></svg>]]}
local p = pip.parts

egg.add_animation{name="idle", seconds=2.4, loop="loop"}
for _, k in ipairs({{0, 1}, {1.2, 0.97}, {2.4, 1}}) do
  egg.add_key{animation="idle", id=p.Body, property="scale_y", time=k[1], value=k[2], ease="ease"}
end
for _, k in ipairs({{0, -2}, {1.2, 2}, {2.4, -2}}) do
  egg.add_key{animation="idle", id=p.Head, property="rotation", time=k[1], value=k[2], ease="ease"}
end

egg.add_animation{name="blink", seconds=3.6, loop="loop"}
for _, eye in ipairs({p.EyeL, p.EyeR}) do
  for _, k in ipairs({{0, 1}, {3.4, 1}, {3.5, 0.1}, {3.6, 1}}) do
    egg.add_key{animation="blink", id=eye, property="scale_y", time=k[1], value=k[2]}
  end
end
```

## Rig to the contract

1. Export names: `Body`, `Head`, `EyeL`, `EyeR`, `Mouth`, `ArmL`, `ArmR` (`egg_set_export_name`).
2. Animations by those parts: `idle` (Body scale y 1 -> 0.97 -> 1 over 2.4 s, Head rotation +-2,
   the sprout swaying), `blink` (eyes scale y to 0.1 for 0.1 s every 3.6 s), `talk` (Mouth
   scale y 1 -> 0.4 -> 1.4 -> 1 in 0.36 s), `happy` (Body up 26 units and down with squash and
   stretch, arms up 80 degrees), `sad` (Head down 8 degrees, Mouth scale y -0.6: a frown), `think`
   (Head tilted 7 degrees, an arm to the chin, eyes up 3), `point`, `wave` (ArmR -95 .. -125
   degrees three times), `enter` (scale 0 -> 1.12 -> 1), `exit`.
3. View model: `mood` (idle, happy, sad, think), `talking`, `look_x` (bind each eye's x to
   `base + clamp(x, -1, 1) * 4`, smoothed), triggers `cheer`, `wave`, `point`.
4. Machine `character`: layers Mood, Blink, Talk, Gestures as in `drawing/house-style`.
5. Check: `egg_lint_drawing` with `kit: "ova"` (no colour or outline off the kit) and `egg
   check-character`.
