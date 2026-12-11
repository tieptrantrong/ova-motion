# Drawing: a house style (style kits and the character contract)

A product with many drawings (a learning app with hundreds of lessons) looks like one world only
when every drawing follows the same measurable rules. Those rules live in a **style kit**, and
every character of the cast keeps the same **character contract**. Ask for them before drawing
for such a product; if the artboard has a kit (`egg_inspect` shows it, `egg_lint_drawing`
checks it), follow it.

## The style kit

A kit is a palette of named colours (each a base, its shade for cel shading, a light tint), one
outline colour and width, and one light direction. `egg_lint_drawing` with the document's kit
(or `kit: "ova"`) flags colours outside the palette (naming the nearest kit colour) and outlines
much thicker or thinner than the kit's width at the size the drawing is shown.

The **Ova kit** (the Ova learning games):

| Rule | Value |
|---|---|
| Outline | `#3b2a20`, 2.5 pt on the device: 4 units on a 240-unit character, 3.5 on a 120-unit word picture; inner details (eyelids, stems) 2.5-3 |
| Light | from the top left: `light="-5,-5"` on a 240-unit drawing (about 2% of its size) |
| Shading | flat colour plus one cel shade (`shade`) per base; no gradients on characters, no textures |
| Eyes | `#2b1d16`, one white highlight up and to the left |
| Cheeks | a soft pink ellipse under each eye (`#ff9a8a`, `#ffb3c7`, `#e8a0a0` at 60-80% opacity) |
| Mouth | `#7a2e2e`, a rounded D (`C` curves, not a triangle: a triangle reads as a beak) |
| Shapes | round: circles, capsules, smooth curves; sharp corners only for things that are sharp |

Palette (base / shade / light): Pip yellow `#ffd34d` / `#f2b02e` / `#fff1b8`; Yumi purple
`#9b6bd6` / `#7a4fb8` / `#e6d4ff`; cloud `#ffffff` / `#cfe8ff` / `#e3f1ff`; stone `#c9a27a` /
`#a8805a` / `#e2c7a4`; pebble `#b8936d` / `#97724f`; moss `#5cc35a` / `#3fa046`; teal `#6fe0d0` /
`#3cbfae`; eggshell `#fffaf0` / `#e9dfc9`; word pictures: orange fur `#f4a24b` / `#d9822f`, brown
fur `#d39a63` / `#b37b46`, dark fur `#8a5a33` / `#6e4526`, cream `#fff1e2` / `#f3dcc0`, water
`#4fb3ff` / `#2f8fe0` / `#8fd0ff`, apple red `#ff5a5f` / `#e03a44` / `#ffb3b6`; games: sky
`#cfeeff`, right `#58cc02`, wrong `#ff4b4b`, star `#ffc800`, button blue `#1cb0f6`, ink `#3c3c3c`.

## The character contract

Every character of a cast has the same parts, animations and inputs, so any game drives any
character the same way and an app can swap one for another (`egg_set_board`). `egg
check-character file.egg` checks a file against it.

- **Parts by export name** (`egg_set_export_name`): `Body` (the whole character, pivot between
  the feet), `Head` (the face: eyes, mouth, cheeks, hair; pivot at its middle), `EyeL` / `EyeR`
  (pivot at their centre, for blinks), `Mouth` (pivot at its top edge, for talking), `ArmL` /
  `ArmR` (pivot at the shoulder).
- **Animations**: `idle` (a breath, loop), `blink` (loop), `talk` (the mouth, loop), `happy`
  (a jump, arms up), `sad` (head down, frown), `point`, `wave`, `enter` (pop in), `exit`.
- **View model**: `mood` enum with at least `idle`, `happy`, `sad`, `think`; `talking` bool (the
  talk loop); `voice` number (0..1: the mouth opens with it; put `Mouth` in a group `MouthOpen`
  whose scale y is bound to `1 + clamp(x, 0, 1) * 0.9`, so talk and voice add up); `look_x` number
  (-1..1, the eyes follow); triggers `cheer`, `wave`, `point`.
- **Machine** `character`: a mood layer (a state per mood, a transition to each on `mood`), a
  blink layer, a talk layer (`talking`), a gestures layer (the triggers, back to rest at the
  end).

Size: draw every character of a cast on the same artboard (240 x 250 for Ova) with the same
ground line (y=239) and axis (x=120), so they line up and swap without moving. Heights tell the
characters apart (Ova: Pip 0.6, Bibi 0.9, Yumi 1.0, Zuzu 1.1, Rocco 1.3 of the base height).

A game places a character as a nested artboard and binds its own properties to the contract's
(`host_mood` -> `mood`, `host_talking` -> `talking`, `voice_level` -> `voice`: the runtime keeps a
view model number named `voice_level` at the loudness of the sound playing, from the envelope
baked with WAV sounds); an enum bound to the nested artboard's
`nested.board` picks which character hosts.

See `recipes/ovling` for a complete character built this way.
