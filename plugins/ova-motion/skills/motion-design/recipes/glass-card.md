# Recipe: a frosted glass card over soft light

A card of frosted glass over two blurred glows, the look of many app screens and marketplace
cards. Nothing here is a backdrop blur: the glows are ellipses whose fill is **feathered** (the edge
fades over many pixels), and the glass is a pale, half-transparent rounded rect with a bright
rim, a soft feathered shadow and a highlight along the top. The glows drift slowly so the glass
seems to have depth.

```egg-luau
local NIGHT, INK, WHITE = "#2a1f5c", "#1b1638", "#ffffff"
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill=NIGHT, name="Backdrop"}
-- Light behind the glass: big feathered blobs. feather's blur is how far the edge fades.
local pink = egg.add_shape{kind="ellipse", x=40, y=30, width=180, height=160, fill="#ff5fa2", name="GlowPink"}
egg.set_effects{id=pink, effects={{kind="feather", blur=60}}}
local blue = egg.add_shape{kind="ellipse", x=200, y=120, width=180, height=160, fill="#4f7cff", name="GlowBlue"}
egg.set_effects{id=blue, effects={{kind="feather", blur=60}}}

-- The card's shadow is a feathered dark shape, offset down: softer than a drop shadow.
local shadow = egg.add_shape{kind="rect", x=96, y=86, width=208, height=148, fill="#0a081c88", name="CardShadow"}
egg.set{id=shadow, property="radius", value=24}
egg.set_effects{id=shadow, effects={{kind="feather", blur=24, dy=10}}}
local glass = egg.add_shape{kind="rect", x=90, y=70, width=220, height=150, fill="#ffffff2e", name="Glass"}
egg.set{id=glass, property="radius", value=24}
egg.set_stroke{id=glass, color="#ffffff66", width=1.5}
-- A highlight along the top edge: light catches the glass there.
local shine = egg.add_shape{kind="rect", x=104, y=76, width=192, height=40, fill="#ffffff22", name="Shine"}
egg.set{id=shine, property="radius", value=18}
egg.set_effects{id=shine, effects={{kind="feather", blur=14}}}

local title = egg.add_shape{kind="text", x=112, y=96, width=176, height=30, text="Night mode", fill=WHITE, name="Title"}
egg.set_text{id=title, size=22, weight=700}
local sub = egg.add_shape{kind="text", x=112, y=128, width=176, height=40, text="Easier on the eyes after dark", fill="#ffffffcc", name="Subtitle"}
egg.set_text{id=sub, size=14, auto="fixed"}
egg.set{id=sub, property="w", value=176}
egg.set{id=sub, property="h", value=40}
local chip = egg.add_shape{kind="rect", x=112, y=176, width=96, height=30, fill=WHITE, name="ChipBack"}
egg.set{id=chip, property="radius", value=15}
local label = egg.add_shape{kind="text", x=112, y=176, width=96, height=30, text="Turn on", fill=INK, name="ChipLabel"}
egg.set_text{id=label, size=14, weight=600, align="center", valign="middle", auto="fixed"}
egg.set{id=label, property="w", value=96}
egg.set{id=label, property="h", value=30}
egg.group{ids={shadow, glass, shine, title, sub, chip, label}, name="Card"}

-- The light drifts slowly behind the still glass.
egg.add_animation{name="drift", seconds=8, loop="loop"}
for _, g in ipairs({{pink, 40, 30, 70, 50}, {blue, 200, 120, 170, 100}}) do
  for _, t in ipairs({{0, g[2], g[3]}, {4, g[4], g[5]}, {8, g[2], g[3]}}) do
    egg.add_key{animation="drift", id=g[1], property="x", time=t[1], value=t[2], ease="ease_in_out"}
    egg.add_key{animation="drift", id=g[1], property="y", time=t[1], value=t[3], ease="ease_in_out"}
  end
end
egg.add_state_machine{name="Card", states={"drift"}}
```

Notes:

- **Glass is mostly what is behind it**: without bright, saturated light behind, a pale rect just
  looks grey. Put two or three feathered glows of neighbouring hues under it.
- Keep the glass fill white at 15–25% and the rim brighter (40%); text on it white at full and
  around 80% for the secondary line. Check contrast with `egg_lint_drawing`.
- `feather` softens a shape's own fill; `blur` blurs the whole shape; a `shadow` is a copy behind
  it. For soft light and shadows that blend into the page, feather is the cheapest and smoothest.
- `inner: true` feathers inward: a vignette, or the soft inside edge of a bubble.
