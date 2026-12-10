# Cartoon Path Artist v2 (`cartoon-path-artist`) — Rive Marketplace & Studio Vector Engine

An **in-depth Agent Skill that helps an AI draw Rive Marketplace and studio-grade vector `<path>` (SVG)
art**, working with **Google Antigravity**, **Claude Code**, **Codex**, **Cursor** and **OpenCode**.

100% Python standard library (no outside `pip` or `npm` packages). It brings a sculpting engine for
**lineless 2.5D clay/plush** looks, **subsurface bounce glow**, **grazing rim light** and a **pinless
capsule bone rig (`data-pivot`)**, learned from Featured work on **`https://rive.app/marketplace/`**
(*Sobo*, *Owly*, *JcToon Marty/Zombie*, *Interactive Aquarium*), together with the best of **6 open-source
GitHub repositories** (`MengTo/Skills`, `arlinamid/draw-better-svg`, `Griffin2/claudedraw`,
`nolangz/pixel2motion`, `JDhruv14/line-art-animation`, `code-katz/claude-illustrate-skill`).

---

## Seven style modes (Rive 2.5D and classic 2D vector)

| Group | Mode | Inspiration and `<path>` technique |
|---|---|---|
| **Rive 2.5D** | **`R1: rive-clay-plush`** | **Lineless 2.5D plush/clay** (*Sobo*, *Owly*): no black outlines, a 4-stop spherical gradient with bounce light, warm peach subsurface scattering (`subsurface_svg`), feathered AO shadows that lift forms in 3D, 5-layer glass eyes (`rive_glossy_eye`) and glowing fireflies. |
| **Rive 2.5D** | **`R2: rive-neon-rig`** | **JcToon pinless character rig** (*Marty*, *Zombie*, *Jazz Manouche*): capsule joints with shared tangents that show no gap when they rotate (`pinless_capsule_path` + `data-pivot`), far and near limbs told apart by value and AO shadow, and **sharp cyan/amber rim light** on a dark stage. |
| **Rive 2.5D** | **`R3: rive-world-scene`** | **Multi-depth atmospheric world** (*Interactive Aquarium*, *StudioRun*): 5 atmospheric depth layers, volumetric god rays through water, a cast of 2.5D characters and a cluster of interactive state machine buttons. |
| **Studio 2D** | **`C1: outlined-cartoon`** | Warm ink `#1e1b1b`, three outline weights (`2.8 / 2.0 / 1.4 px`), welded silhouettes with `union_outline`, tapered strokes with `tapered_sliver`. |
| **Studio 2D** | **`C2: cel-sticker`** | Three-tone cel shading and a white die-cut decal border (`sticker_wrap`) with a kiss cut that stands out on light and dark UI. |
| **Studio 2D** | **`C3: ink-brush`** | No rigid `stroke=` attributes: pressure-brush polygons (`brush_outline_broken`), offset fills (`slipped_brush_shape`) and `-52°` hatching. |
| **Motion** | **`C4: draw-on`** | Characters split into semantic layers, with `pathLength="1"` strokes that draw themselves smoothly in CSS, GSAP, Rive, VideoScribe or ActivePresenter. |

---

## Folder layout

```text
cartoon-path-artist/
├── SKILL.md                                    # The 7-mode router (R1–R3 and C1–C4) and the 6-step process
├── references/
│   ├── rive-marketplace-25d-craft.md           # 5 Rive Marketplace laws: clay gradient, subsurface, rim light, pinless rig
│   ├── cartoon-styles-and-palettes.md          # Palettes and stroke settings for outlined, cel-sticker, ink-brush, bold-pop, draw-on
│   ├── path-anatomy-and-construction.md        # Head/body proportions, 3/4 Loomis head, 2-bone IK and the handedness rule
│   └── bezier-craft-and-antipatterns.md        # 16 classic AI SVG mistakes, their fixes, and a 10/10 scoring rubric
├── scripts/
│   ├── cartoon_path_kit.py                     # Python engine v2: G1 cubic Béziers, Rive 2.5D clay, rim light, pinless rig, eyes
│   ├── audit_cartoon_svg.py                    # Linter for path geometry, dangling url(#), filter clipping and an X-ray SVG
│   └── render_and_inspect.py                   # Fast PNG export (resvg), true-vector 6x zoom, QA strip and contact sheet
└── examples/
    ├── 05_rive_sobo_forest_spirit.py & .svg    # [R1] Sobo-style sprout spirit, 2.5D plush, with glowing fireflies
    ├── 06_rive_owly_plush_mascot.py & .svg     # [R1] Owly-style 3D plush owl with state machine buttons (HAPPY/CURIOUS/SLEEPY)
    ├── 07_rive_marty_neon_rig.py & .svg        # [R2] Marty-style rigged character with cyan/amber rim light
    ├── 08_rive_aquarium_world.py & .svg        # [R3] Aquarium world with 5 depth layers and light rays through water
    ├── 01_outlined_coder_fox.py & .svg         # [C1] Outlined cartoon coder fox
    ├── 02_cel_sticker_astro_cat.py & .svg      # [C2] Cel-shaded astronaut cat sticker
    ├── 03_ink_brush_coffee_owl.py & .svg       # [C3] Night-owl coffee drinker in ink brush
    └── 04_draw_on_idea_bulb_bot.py & .svg      # [C4] Light-bulb robot that draws itself in Bézier strokes (draw-on)
```
