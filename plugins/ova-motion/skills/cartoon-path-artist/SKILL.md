---
name: cartoon-path-artist
description: >-
  Studio & Rive-Marketplace-grade SVG vector `<path>` illustration and character-rigging skill.
  Creates lineless 2.5D dimensional clay/plush mascots (Sobo/Owly style with 4-stop spherical
  bounce gradients, subsurface warmth, glassy 3D inset eyes & additive firefly glows), JcToon-style
  rim-lit pinless capsule character rigs (`data-pivot` hierarchical bones ready for Rive/CSS/GSAP
  state machines), multi-depth atmospheric vector worlds (volumetric light shafts & parallax planes),
  outlined editorial cartoons, die-cut vinyl stickers, brush-pen doodles, and `pathLength="1"`
  self-drawing path animations. Includes zero-dependency Python geometry/shading engine
  (`cartoon_path_kit.py`), Bezier/filter auditor (`audit_cartoon_svg.py`), and fast `resvg` 6x
  vector-zoom visual QA (`render_and_inspect.py`). Activate whenever the user asks for Rive-style
  vector characters/scenes, cartoon SVG `<path>` art, mascots, stickers, or "beautiful path art / Rive style".
---

# Cartoon Path Artist (v2 — Rive Marketplace & Studio Vector `<path>` Engine)

Design and render **commercial Rive-Marketplace & Studio-grade vector `<path>` illustrations and character rigs** using exact G1 Cubic Béziers, 2.5D sculptural lighting, pinless capsule joints, and mandatory multi-zoom visual QA.

> **Core Philosophy:** Never hand-guess raw 20-knot Bézier coordinate strings or dump flat lifeless shapes onto a white box. Let the AI design **appeal, silhouette, lighting mood, and rig hierarchy**, while [cartoon_path_kit.py](./scripts/cartoon_path_kit.py) computes **0.00°-kink Cubic Béziers, 4-stop spherical clay gradients, subsurface bounce glows, shifted even-odd rim-lights, and pinless joint capsules**.

---

## 1. Style Router — Pick the Right Visual Grammar

Default to **Rive 2.5D Modes (`R1`–`R3`)** whenever the user asks for modern, polished, Rive-like, 2.5D, mascot, game/hero, or "beautiful path art". Use **Classic 2D Editorial/Motion Modes (`C1`–`C4`)** when specifically asked for inked comic outlines, vinyl stickers, sketchy brush pen, or whiteboard stroke draw-on.

| Mode ID | Aesthetic & Inspiration | Primary Reference & Engine Primitives |
|---|---|---|
| **`R1: rive-clay-plush`** *(Recommended Default for Mascots)* | **Lineless 2.5D Plush/Clay Mascot** (*Rive Marketplace: Sobo, Owly*) — zero black strokes, 4-stop off-center spherical bounce gradients, blurred coral/peach subsurface glow, embossed layered details, 5-layer glassy eyes, atmospheric stage & soft contact shadow | [rive-marketplace-25d-craft.md](./references/rive-marketplace-25d-craft.md) · `add_clay_sphere_gradient`, `rive_clay_shape`, `rive_glossy_eye`, `rive_stage_backdrop`, `rive_contact_shadow` |
| **`R2: rive-neon-rig`** *(Recommended for Characters & Animation Rigs)* | **Rim-Lit 2.5D Pinless Character Rig** (*Rive Marketplace: JcToon Marty/Zombie, Jazz Manouche, Raivu*) — pinless common-tangent capsule limbs (`data-pivot` hierarchical bones), tonal depth separation + cast AO shadows, razor-crisp Cyan/Amber Rim-Lights on dark spotlight stage | [rive-marketplace-25d-craft.md](./references/rive-marketplace-25d-craft.md) · `pinless_capsule_path`, `rive_rig_bone_group`, `rive_clay_shape(rim_light=...)` |
| **`R3: rive-world-scene`** *(Recommended for Hero Banners & Worlds)* | **Multi-Depth Atmospheric Vector Scene** (*Rive Marketplace: Interactive Aquarium, StudioRun*) — 4–5 parallax depth planes, diagonal volumetric light rays, clean geometric character cast, interactive mood/state UI pills | [rive-marketplace-25d-craft.md](./references/rive-marketplace-25d-craft.md) · `add_linear_gradient`, `add_radial_glow_gradient`, `scallop_path` |
| **`C1: outlined-cartoon`** | **Hand-Inked Editorial Product Cartoon** — warm `#1e1b1b` ink, 3-tier strokes (`2.8 / 2.0 / 1.4 px`), `union_outline` seamless limbs, `tapered_sliver` brows/folds | [cartoon-styles-and-palettes.md](./references/cartoon-styles-and-palettes.md) · `union_outline`, `tapered_sliver`, `open_root_tube` |
| **`C2: cel-sticker`** | **Die-Cut Vinyl Sticker** — 1-light cel-shading wrapped in white vinyl border + kiss-cut hairline for Light & Dark UIs | [cartoon-styles-and-palettes.md](./references/cartoon-styles-and-palettes.md) · `sticker_wrap`, `cel_shaded_shape` |
| **`C3: ink-brush`** | **Variable-Width Brush Pen & Slipped Marker Doodle** — zero `stroke=` attributes, broken brush polygons, offset fills & `-52°` hatching | [cartoon-styles-and-palettes.md](./references/cartoon-styles-and-palettes.md) · `slipped_brush_shape`, `brush_ribbon`, `hatch_fill` |
| **`C4: draw-on`** | **Whiteboard / Self-Drawing Stroke Path** — semantic actor groups + `pathLength="1"` staggered `stroke-dashoffset` reveal | [cartoon-styles-and-palettes.md](./references/cartoon-styles-and-palettes.md) · `svg_path(..., path_length=1.0)` |

---

## 2. Mandatory 6-Pass Production Workflow

### Pass 1 — Stage, Silhouette, Lighting & Rig Plan
Read [rive-marketplace-25d-craft.md](./references/rive-marketplace-25d-craft.md) (for `R1–R3`) and [path-anatomy-and-construction.md](./references/path-anatomy-and-construction.md):
1. **Stage & Key Light:** Fix ONE key light direction (e.g., upper-left `(-0.7, -0.7)` or dramatic top-right forest sun) + 1 bounce/rim light color. Choose an atmospheric `rive_stage_backdrop` rather than bare white space unless transparent export is requested.
2. **Proportions & Contrapposto:** Lock head height `H` (Chibi/Plush `1:1.9`, Mascot `1:2.5`, JcToon Rig `1:3.8`). Add `6°–15°` torso lean, opposing shoulder/hip tilt, and `10°–25°` 3/4 head turn.
3. **Bone Hierarchy & Handedness:** Place wrists within `0.88 × (L1 + L2)` of shoulders first; solve elbows downward via `ik_natural_elbow()`. Verify `LEFT/RIGHT × PALM/BACK` handedness for every hand/paw.

### Pass 2 — Author a Deterministic Python Scene Generator
Write a clean `.py` generator importing [cartoon_path_kit.py](./scripts/cartoon_path_kit.py):

```python
import sys
from pathlib import Path
sys.path.insert(0, "<skill-dir>/scripts")
import cartoon_path_kit as K

pal = K.PALETTES["rive-sobo-forest"]
cv = K.CartoonCanvas(prefix="sobo", width=480, height=360, title="Sobo Forest Spirit — Rive 2.5D Clay")
cv.add(cv.rive_stage_backdrop(pal["bg_top"], pal["bg_bot"], mid_color=pal["bg_mid"], angle_deg=125))
cv.add(cv.rive_contact_shadow(235, 304, rx=58, ry=11))

body_grad = cv.add_clay_sphere_gradient(
    "body", pal["body_light"], pal["body_mid"], pal["body_shadow"], bounce_hex=pal["subsurface_peach"]
)
blur_sub = cv.add_blur_filter("sub", std_dev=10.0)
blur_ao = cv.add_blur_filter("ao", std_dev=5.5)
```

### Pass 3 — Sculpt Layered Depth Planes (Back-to-Front)
1. **Plane 0 (Stage & Atmosphere):** `rive_stage_backdrop`, volumetric light beams, distant low-contrast hills/foliage/nebula, `rive_contact_shadow`.
2. **Plane 1 (Far Rig Bones):** Back limbs/wings/tail using a **15–22% darker gradient ramp** wrapped in `rive_rig_bone_group(id, pivot, ...)`.
3. **Plane 2 (Core Body & Subsurface):** Main torso/head via `cv.rive_clay_shape(d, body_grad, subsurface_svg=..., ao_shadow=..., rim_light=...)` + embossed overlapping details (feather scales, jacket vest, collar) + clipped cast AO shadows from front limbs!
4. **Plane 3 (3D Inset Face):** Recessed eye sockets -> `cv.rive_glossy_eye(...)` aimed at the focal prop -> sculpted 3D nose/beak with top catchlight -> expressive mouth & soft blurred blush.
5. **Plane 4 (Near Rig Bones, Hero Prop & Glows):** Near arm (`pinless_capsule_path`), interactive prop (glowing staff, guitar, holographic UI), and `add_radial_glow_gradient` fireflies / state badges!

### Pass 4 — Geometry, Reference & Filter Audit
Run [audit_cartoon_svg.py](./scripts/audit_cartoon_svg.py) (`--mode rive` for Rive 2.5D cards, `--mode cartoon` for 2D inked cards, `--mode draw-on` for stroke-reveal cards):
```bash
python3 <skill-dir>/scripts/audit_cartoon_svg.py output.svg --prefix "sobo-" --mode rive --strict
```
Confirm `errors=0`, `kinks=0`, `faceted=0`, zero `dangling-url-ref`, and zero `filter-clipping-risk`.

The same run also does a **contrast & composition pass** (transform-, gradient- and `<use>`-aware; add `--no-contrast-layout` to skip it):
- **Contrast:** `illegible-text` (< 2:1, error) / `low-contrast-text` (WCAG 4.5:1 body, 3:1 large, checked against the real backdrop shape), `subject-bg-blend` (silhouette part < 1.18:1 against the stage with no outline/rim light to rescue it), `surface-dropout` (transparent export vanishing on light or dark UI), `flat-values` (subject luminance range < 1.9:1), `palette-sprawl`.
- **Layout:** `margin-bleed` (< 3% safe margin), `offcanvas-clip`, `subject-too-small` (< 30% of the dominant dimension), `off-balance` (centroid > 15% off center). Stage planes (full-bleed, horizon bands, `*-bg/-stage/-sky/-ground/-god-rays` ids) and overlay UI (`*-hud/-ui/-badge/-pill/-label`) and free `<text>` are kept out of the subject automatically; world scenes skip the margin/balance rules.
- `--xray out.svg` now also draws thirds, the subject bbox, the visual centroid and orange boxes around contrast failures.

### Pass 5 — True-Vector `4x–6x` Zoom & Sheet Inspection
Render at `2x` + true-vector `4x–6x` zoom crops on face, joints, and lighting edges via [render_and_inspect.py](./scripts/render_and_inspect.py), then **visually inspect every PNG with `read_file`**:
```bash
python3 <skill-dir>/scripts/render_and_inspect.py output.svg scratch/preview.png --scale 2
python3 <skill-dir>/scripts/render_and_inspect.py output.svg scratch/face_zoom.png --zoom "150,80,170,150" --scale 4
python3 <skill-dir>/scripts/render_and_inspect.py output.svg scratch/qa_board.png --qa-panel --mode rive
```
**Auto 4-Panel QA board (`--qa-panel`)** — read this one PNG after every refinement pass:
**A Composition** (thirds, 3% safe margin, measured subject bbox & centroid, zoom box) · **B Values** (grayscale + subject luminance histogram) · **C Silhouette** (stage & UI hidden, subject as ink, 72px thumbnail) · **D Auto Zoom** (true-vector zoom on the densest audit-defect cluster, else the face/focal region; `--zoom` overrides).
The scorecard is measured from rendered pixels: silhouette **edge dropout** (share of outline pixels < 1.25:1 against what is behind them, on light AND dark UI for transparent cards), subject value range (p5..p95, aim >= 4:1), subject span, safe margin, centroid balance, WCAG text contrast and audit counts. Ship only on `PASS` or an understood `WARN`; `--json` dumps all metrics, `--strict` exits 1 on `FAIL`.

### Pass 6 — Harsh Critique Against Rive Marketplace Bar (`>= 8.5 / 10`)
Compare side-by-side against [bezier-craft-and-antipatterns.md](./references/bezier-craft-and-antipatterns.md) and [rive-marketplace-25d-craft.md](./references/rive-marketplace-25d-craft.md):
- Do overlapping same-color limbs separate cleanly via tonal steps, cast AO shadows, and grazing rim lights?
- Do eyes look deep, glassy, and focused rather than flat pasted stickers?
- Are all blurs soft and unclipped (`userSpaceOnUse`), and is the character grounded by a feathered contact shadow?
Expect **2–3 refinement passes** in the `.py` generator before shipping!

---

## 3. Shipped Reference Gallery (`examples/`)

### Rive Marketplace 2.5D Collection (`R1`–`R3`)
- [05_rive_sobo_forest_spirit.py](./examples/05_rive_sobo_forest_spirit.py) / [.svg](./examples/05_rive_sobo_forest_spirit.svg) — **`R1 (rive-clay-plush)`**: Lineless 2.5D forest sprout spirit with coral-peach subsurface warmth, translucent veined leaves, wooden staff, and additive glowing fireflies.
- [06_rive_owly_plush_mascot.py](./examples/06_rive_owly_plush_mascot.py) / [.svg](./examples/06_rive_owly_plush_mascot.svg) — **`R1 + R4 (rive-clay-plush + mood badges)`**: Sculpted 3D lavender plush owl with embossed scalloped chest feathers, 5-layer glassy eyes, puffy 3D talons & Rive interactive mood pills.
- [07_rive_marty_neon_rig.py](./examples/07_rive_marty_neon_rig.py) / [.svg](./examples/07_rive_marty_neon_rig.svg) — **`R2 (rive-neon-rig)`**: JcToon-style 2.5D character built from pinless pivot-ready capsule bones (`data-pivot`), dramatic cyan/amber rim lighting & moody plum spotlight stage.
- [08_rive_aquarium_world.py](./examples/08_rive_aquarium_world.py) / [.svg](./examples/08_rive_aquarium_world.svg) — **`R3 (rive-world-scene)`**: 5-plane underwater Rive stage with diagonal volumetric god-rays, layered coral silhouettes, and 3D gradient pufferfish cast.

### Classic 2D Editorial, Sticker & Whiteboard Collection (`C1`–`C4`)
- [01_outlined_coder_fox.py](./examples/01_outlined_coder_fox.py) / [.svg](./examples/01_outlined_coder_fox.svg) — **`C1 (outlined-cartoon)`**
- [02_cel_sticker_astro_cat.py](./examples/02_cel_sticker_astro_cat.py) / [.svg](./examples/02_cel_sticker_astro_cat.svg) — **`C2 (cel-sticker)`**
- [03_ink_brush_coffee_owl.py](./examples/03_ink_brush_coffee_owl.py) / [.svg](./examples/03_ink_brush_coffee_owl.svg) — **`C3 (ink-brush)`**
- [04_draw_on_idea_bulb_bot.py](./examples/04_draw_on_idea_bulb_bot.py) / [.svg](./examples/04_draw_on_idea_bulb_bot.svg) — **`C4 (draw-on)`**
