# Recipe: a frosted glass card over a real scene

A sunset widget for a camera or weather app: a frosted glass card over the scene it talks about,
a low sun over water. Glass earns its place only when it floats over a picture with something to
see through it (`drawing/anti-slop`); over an empty dark gradient it is decoration. Nothing here
is a backdrop blur: the sun and its reflection are shapes whose fill is **feathered** (the edge
fades over many pixels), and the glass is a pale, half-transparent rounded rect with a brighter
rim, a soft feathered shadow and a highlight along the top. The reflection shimmers so the scene
behind the still card feels alive.

```egg-luau
local SKY, DUSK, WATER, HILL, INK, WHITE = "#2c4a63", "#e7a06a", "#1d3a4c", "#16303d", "#16303d", "#ffffff"
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill=SKY, name="Sky"}
-- The warm band low in the sky, then the sun: feathered, so they melt into the sky.
local band = egg.add_shape{kind="rect", x=0, y=120, width=400, height=90, fill=DUSK, name="DuskBand"}
egg.set_effects{id=band, effects={{kind="feather", blur=50}}}
local sun = egg.add_shape{kind="ellipse", x=36, y=128, width=90, height=90, fill="#ffd08a", name="Sun"}
egg.set_effects{id=sun, effects={{kind="feather", blur=18}}}
egg.add_path{points={{0, 196}, {60, 172}, {130, 186}, {210, 166}, {300, 184}, {400, 170}, {400, 200}, {0, 200}}, closed=true, fill=HILL, name="Hills"}
egg.add_shape{kind="rect", x=0, y=198, width=400, height=102, fill=WATER, name="Water"}
-- The sun's reflection: a feathered streak on the water.
local glint = egg.add_shape{kind="ellipse", x=62, y=200, width=38, height=96, fill="#ffc27a", name="Reflection"}
egg.set_effects{id=glint, effects={{kind="feather", blur=16}}}

-- The card's shadow is a feathered dark shape, offset down: softer than a drop shadow.
local shadow = egg.add_shape{kind="rect", x=146, y=86, width=208, height=148, fill="#0b1a2288", name="CardShadow"}
egg.set{id=shadow, property="radius", value=20}
egg.set_effects{id=shadow, effects={{kind="feather", blur=24, dy=10}}}
local glass = egg.add_shape{kind="rect", x=140, y=70, width=220, height=150, fill="#ffffff30", name="Glass"}
egg.set{id=glass, property="radius", value=20}
egg.set_stroke{id=glass, color="#ffffff70", width=1.5}
-- A highlight along the top edge: light catches the glass there.
local shine = egg.add_shape{kind="rect", x=154, y=76, width=192, height=40, fill="#ffffff22", name="Shine"}
egg.set{id=shine, property="radius", value=16}
egg.set_effects{id=shine, effects={{kind="feather", blur=14}}}

local title = egg.add_shape{kind="text", x=162, y=94, width=176, height=30, text="Sunset at 18:42", fill=WHITE, name="Title"}
egg.set_text{id=title, size=22, weight=700}
local sub = egg.add_shape{kind="text", x=162, y=126, width=176, height=40, text="Golden light for about 20 more minutes", fill="#ffffffdd", name="Subtitle"}
egg.set_text{id=sub, size=14, auto="fixed"}
egg.set{id=sub, property="w", value=176}
egg.set{id=sub, property="h", value=40}
local chip = egg.add_shape{kind="rect", x=162, y=176, width=110, height=30, fill=WHITE, name="ChipBack"}
egg.set{id=chip, property="radius", value=8}
local label = egg.add_shape{kind="text", x=162, y=176, width=110, height=30, text="Remind me", fill=INK, name="ChipLabel"}
egg.set_text{id=label, size=14, weight=600, align="center", valign="middle", auto="fixed"}
egg.set{id=label, property="w", value=110}
egg.set{id=label, property="h", value=30}
local card = egg.group{ids={shadow, glass, shine, title, sub, chip, label}, name="Card"}
egg.set{id=card, property="physics", value="fly"} -- UI over the scene, held by nothing in it

-- The reflection shimmers behind the still glass: width and opacity breathe, out of step.
egg.add_animation{name="shimmer", seconds=4, loop="loop"}
for _, t in ipairs({{0, 1, 0.9}, {1.6, 0.8, 0.65}, {2.7, 1.1, 1}, {4, 1, 0.9}}) do
  egg.add_key{animation="shimmer", id=glint, property="scale_x", time=t[1], value=t[2], ease="ease_in_out"}
  egg.add_key{animation="shimmer", id=glint, property="opacity", time=t[1], value=t[3], ease="ease_in_out"}
end
egg.add_state_machine{name="Card", states={"shimmer"}}
```

Notes:

- **Glass is mostly what is behind it**: put it over the picture it belongs to (the scene, a
  photo, a map). One glass panel per screen, two at most; the rest of the UI stays solid.
- Keep the glass fill white at 15–25% and the rim brighter (40%); text on it white at full and
  around 85% for the secondary line. Check contrast with `egg_lint_drawing`: over a bright part
  of the scene, darken the glass instead (`#0b1a2240`).
- The words say what happens: "Remind me", not "Learn more"; a real time, not a slogan.
- `feather` softens a shape's own fill; `blur` blurs the whole shape; a `shadow` is a copy behind
  it. For soft light and shadows that blend into the page, feather is the cheapest and smoothest.
- `inner: true` feathers inward: a vignette, or the soft inside edge of a bubble.
