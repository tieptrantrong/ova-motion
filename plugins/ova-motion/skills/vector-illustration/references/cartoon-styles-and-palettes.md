# Cartoon Styles, Visual Laws & Measured Palettes

Choose **one distinct style mode per artwork** — never mix incompatible visual grammars (e.g., do not put soft drop-shadow gradients inside a flat `ink-brush` doodle). All numbers below assume a standard **`480 × 360`** (`4:3`) or **`400 × 400`** (`1:1` sticker) viewBox; scale stroke widths proportionally if targeting larger canvases.

---

## Mode 1: `outlined-cartoon` (Classic Hand-Inked Mascot & Character Spot)

**The look in one sentence:** Every flat-filled shape sits inside a warm near-black ink contour (`#1e1b1b`, never `#000000`) in a strict **3-tier weight hierarchy (`2.8 / 2.0 / 1.4 px`)**, seamless `union_outline()` silhouettes at limb joins, and pointed `tapered_sliver()` interior marks for brows, folds, smiles, and hair highlights.

### Visual Rules
- **3-Tier Stroke Hierarchy:**
  - `WO = 2.8 px`: Outer silhouettes (head, hair/ears, torso, legs, shoes, hero prop outer contour).
  - `W = 2.0 px`: Secondary attached parts (hands, cuffs, collars, muzzle/snout, sub-props).
  - `WI = 1.4 px`: Interior crisp boundaries (eye whites, laptop screens, badge insets).
- **Tapered Slivers (Never Uniform Interior Strokes):** Eyebrows (`3.6–4.2 px`), upper eyelids (`2.0 px`), clothing creases (`1.4–1.8 px`), finger/fur splits (`1.15–1.4 px`), and glossy white hair/prop highlight dashes (`2.0–2.5 px`) **must** use `tapered_sliver()` so they swell in the middle and end in sharp needle tips.
- **Seamless Joins:** Same-color touching parts (torso + sleeves, hips + front leg, palm + forearm) **must** wrap in `union_outline([d1, d2], fill, WO, ink)`. Cross-color protruding parts (thumb on palm, ear on head, tail on body) use `open_root_tube()` so the base melts cleanly without an outline seam.
- **Decor Budget (6–9 marks total):** 1 `+` sparkle cluster (`sparkle_plus_cluster`) in the upper corner opposite the heaviest mass, 2–3 small outline rings (`r = 4.5`), 2–3 colored dots, and optional 3 `emphasis_ticks` near the action focal point. Keep 15+ px clear of character contours.

### Palette (`PALETTES["outlined-cartoon"]`)
| Role | Hex | Usage |
|---|---|---|
| Warm Ink | `#1e1b1b` | All outlines, pupils, brows, fold slivers, action ticks |
| Pure White | `#ffffff` | Eye whites, specular glints, teeth, sticker cards, shoe soles, highlight slivers |
| Periwinkle (`base / dark / light`) | `#6b7fd4` / `#4c5fb6` / `#dfe4f8` | Hoodies, tech props, laptops, jeans |
| Fox / Mascot Orange (`base / dark / cream`) | `#f47c3c` / `#c8551d` / `#fff1dc` | Warm animal fur, autumn accents, belly/cheeks |
| Tomato Red (`base / dark`) | `#e5392d` / `#a91d14` | Mugs, tees, sneakers, notification badges |
| Warm Gold (`base / dark`) | `#f6c343` / `#d99a1e` | Stars, trophies, blond hair, bells, buttons |
| Leaf Green (`base / dark`) | `#4ea54a` / `#2f7f2c` | Success checks, plants, batteries |
| Mouth / Tongue / Blush | `#7d1922` / `#f07b80` / `#f4888a` | Open mouth cavity, clipped tongue, unstroked cheek ovals |

---

## Mode 2: `cel-sticker` (2.5D Cel-Shaded Die-Cut Vinyl Sticker)

**The look in one sentence:** A volumetric cartoon mascot built from round 3D solids, shaded with **one consistent key light** (base color + 1 clipped shadow band + 1 crisp rim/gloss highlight), and wrapped in a thick die-cut white vinyl sticker halo (`sticker_wrap()`) that pops on both light and dark UIs.

### Visual Rules
- **Single Key Light (Default Top-Left `(-0.7, -0.7)`):** Every shadow crescent (`cel_shaded_shape`) sits on the **bottom-right** of its form; every white/pale specular pill or rim highlight sits on the **top-left**. Never mix light directions across parts!
- **Cool/Rich Shadow Hues:** Never shade yellow or orange with muddy grey/black. Shift shadow hues warmer/deeper (`#ffb84d` gold -> `#df8226` amber; `#f4f6fc` white suit -> `#c3cde6` cool periwinkle).
- **Die-Cut Sticker Halo:** Collect all outer silhouette path strings into `silhouette_ds` and wrap the mascot group with `sticker_wrap(silhouette_ds, artwork_svg, border_width=12..15)` so the outer white contour bridges small gaps cleanly like a real physical vinyl sticker.

### Palette (`PALETTES["cel-sticker"]`)
| Role | Hex | Usage |
|---|---|---|
| Deep Plum Ink | `#1b192e` | All outlines (`2.6 / 1.9 / 1.4 px`) and pupils |
| Sticker Border | `#ffffff` | Die-cut outer halo + crisp visor/eye speculars |
| Mascot Gold (`base / shadow / light`) | `#ffb84d` / `#df8226` / `#ffe29e` | Warm mascot fur/body |
| Space Suit (`base / shadow`) | `#f4f6fc` / `#c3cde6` | Helmet shell, suit torso, boots |
| Visor (`base / cyan glow`) | `#262b4d` / `#5ce1e6` | Curved glass helmet dome & rim reflection |
| Rocket Coral (`base / shadow`) | `#ff5468` / `#c92a42` | Jetpack, fins, nose cone, buttons |
| Thruster Flame (`core / outer`) | `#ffe055` / `#ff7b39` | Nested scalloped/teardrop exhaust plumes |

---

## Mode 3: `ink-brush` (Variable-Width Brush Pen & Slipped Marker Doodle)

**The look in one sentence:** **Zero uniform `stroke=` outlines on characters** — every contour is a pressure-swelled filled brush ribbon (`brush_ribbon` / `brush_outline_broken`) with a deliberate lit-side gap and stroke overshoot, laid over marker fills that slip `2.5–4 px` off-register and diagonal `-52°` hatched shadows.

### Visual Rules
- **No Coloring-Book Sealed Loops:** Use `brush_outline_broken()` or 2–4 overlapping `brush_ribbon()` strokes per form. Leave a small breathing gap (`15°–24°`) on the top-left lit rim and a subtle `2–5 px` nib overshoot where strokes cross.
- **Slipped Fills (`slipped_brush_shape`):** Shift the flat color fill `(-3.0, +2.4)` or `(+2.8, +2.2)` relative to the ink outline so paper peeks inside one rim and color bleeds past the opposite rim like a real hand-colored marker/riso print.
- **Hatched Shadows Instead of Solid Black:** Use `hatch_fill()` clipped to shadow zones (`angle=-52°`, `spacing=3.8–4.5 px`, `width=1.1 px`). Never fill large shadow regions with solid black.
- **Signature Googly Eyes:** Oversized touching or slightly asymmetric eyes (`rx = 16–24 px`), subtle `#c9d6ea` lower sclera crescent, gaze-offset pupils, and two crisp white specular dots.

---

## Mode 4: `bold-pop` (Chunky Neo-Pop & Extruded 3D Graphic Block)

**The look in one sentence:** High-energy graphic cartoon objects and characters ringed in uniform deep navy (`#1f1c4d`) and pushed forward by solid stepped down-right navy extrusions (`extrude_block(d, dx=6, dy=6)`), paired with high-saturation candy fills.

### Visual Rules
- **Extrusion Hierarchy:** Big hero frames/windows `dx=7..8`, medium props/badges `dx=5..6`, small bolts/buttons/pills `dx=3..4`. Extrusions **always** step down-right (`+x, +y`).
- **Hue Separation Law:** Two neighbouring faces never share a hue family (pink never touches red; aqua never touches mint). Separate saturated neighbors with `#ffffff` white, `#fff4d8` cream, or `#1f1c4d` navy. Keep ~35% of total area calm white/cream so candy colors pop.

---

## Mode 5: `draw-on` (Animation, Ova Motion, Lottie & Whiteboard Stroke-Draw Ready)

**The look in one sentence:** Clean, minimal-knot Cubic Bézier cartoon artwork structured as **named semantic actor groups** (`<g id="bot-head">`, `<g id="bot-arm-r">`) where every stroked contour carries `pathLength="1"` for effortless `stroke-dashoffset: 1 -> 0` self-drawing choreography.

### Structural Contract
- **Actor Isolation:** Every movable limb, head, eye-blink group, prop, and spark lives in its own `<g id="{prefix}-{part}">` with clean local geometry (no baked skewed matrix transforms).
- **Draw-On Path Readiness:** Every stroke path intended for whiteboard / hand-drawing reveal carries `pathLength="1"`. Author path winding in natural drawing direction (top-to-bottom, left-to-right).
- **Literal Easing & Static-Base Rule:** Wrap initial `opacity: 0` / `stroke-dashoffset: 1` rules inside `@media (prefers-reduced-motion: no-preference) { ... }` so the base SVG always defaults to the **100% finished static frame** in Figma, Illustrator, `resvg`, and reduced-motion views! Inside `@keyframes`, always write literal `cubic-bezier(0.22, 1, 0.36, 1)` (never `var(--ease)`, which Chromium silently drops to linear).
