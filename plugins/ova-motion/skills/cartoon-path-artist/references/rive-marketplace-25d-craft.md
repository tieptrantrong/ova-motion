# Rive Marketplace 2.5D Vector Craft — Lighting, Clay Gradients & Pinless Rigs

Distilled from visual analysis of top featured community artworks on `https://rive.app/marketplace/` (*Sobo* by Patgrivet, *Owly* by charmotion, *Marty* & *Zombie Character* by JcToon, *Interactive Aquarium* by nickyinprogress, *StudioRun* by TheLittleLabs, *Character Poses* by avocadenko).

Why do Rive Marketplace samples look unmistakably modern, tactile, and alive compared to ordinary 2D flat SVG clipart? Because Rive artists **sculpt 2.5D volume inside lineless `<path>` silhouettes** using multi-stop bounce gradients, subsurface warmth, grazing rim lights, tonal limb separation, and pinless capsule bone rigs.

---

## 1. The 4 Signature Rive Marketplace Archetypes

| Archetype | Exemplars on Rive Marketplace | Defining `<path>` & Lighting Signature |
|---|---|---|
| **Rive Mode A: `rive-clay-plush`** | *Sobo* (251♥), *Owly* (10 moods) | **Zero black outlines!** Soft rounded silhouettes sculpted via 4-stop off-center `add_clay_sphere_gradient` (including 100% reflected bounce rim), clipped blurred coral/peach subsurface glow blobs, feathered inner AO shadows, and 5-layer glassy inset eyes (`rive_glossy_eye`). |
| **Rive Mode B: `rive-neon-rig`** | *Marty* & *Zombie* (`JcToon`), *Jazz Manouche*, *Raivu Hero* | **Pinless capsule bone hierarchy** (`pinless_capsule_path` + `rive_rig_bone_group` with `data-pivot="x,y"`), moody dark radial spotlight stage, tonal separation (far limbs 18% darker + cast AO shadows), and **razor-crisp 2px Cyan/Warm Rim-Light crescents** carving the silhouette! |
| **Rive Mode C: `rive-world-scene`** | *Interactive Aquarium*, *StudioRun*, *Maasai Hero* | **4–5 atmospheric depth planes**: rich multi-stop environment backdrop -> translucent diagonal volumetric god-rays -> low-contrast distant silhouette ridges/corals -> high-contrast geometric hero cast -> foreground framing props & 2-tier feathered contact shadows. |
| **Rive Mode D: `rive-state-sheet`** | *Character Poses* (`avocadenko`), *Audio Player* | Interactive-ready hero character or tactile hardware widget paired with **state-machine mood selector pills/badges** or recessed OLED bezels with layered elevation shadows and glowing LED indicators. |

---

## 2. Law 1 — 4-Stop Spherical Clay Gradients & Subsurface Bounce

Never fill a Rive character body with a single flat hex color or a centered 2-stop gradient (centered radial gradients put a dark ring around all sides like a flat Web 2.0 button!).

1. **Off-Center Focus (`light_xy=(0.34, 0.28)`):** Use `cv.add_clay_sphere_gradient(name, light_hex, mid_hex, shadow_hex, bounce_hex)`.
   - Stop `0.00`: Specular-tinted highlight (`#d6dcff` or `#cce0a6`) shifted toward the key light.
   - Stop `0.44`: True saturated local hue (`#94a0f2` or `#88ab75`).
   - Stop `0.82`: Deep cool/warm core terminator shadow (`#5965bd` or `#4a6b4e`).
   - Stop `1.00`: **Grazing Bounce Light** (`#8390e8` or `#ea8572`) — lighter than the core shadow! This simulates ambient stage floor light bouncing back onto the underside/rim of the 3D form.
2. **Subsurface Warmth (*The Sobo Secret*):**
   - Living characters (*Sobo*, skin, ears, cheeks, fingertips, feet) glow warmly where light scatters under translucent skin/moss.
   - Inside `cv.rive_clay_shape(..., subsurface_svg=...)`, place coral/peach ellipses (`#ea8572` or `#ff7e8a`, `opacity=0.45..0.65`) blurred by `cv.add_blur_filter("sub", std_dev=10)` at cheeks, lower belly, ear tips, and paws!

---

## 3. Law 2 — Tonal Plane Separation & Automatic Rim Lights (Zero Black Outlines!)

When you remove black outlines, overlapping parts of the same color (an arm crossing a torso, a wing resting against an owl body, overlapping chest feathers) will merge into one flat blob **unless** you apply Rive's 3 separation cues:

1. **Far vs. Near Value Step (`15–22%`):** Make the far arm, far leg, and back wing `15–22%` darker/cooler than the torso; make the near arm/wing slightly brighter at its upper crown.
2. **Clipped Cast AO Shadow:** Where a near wing, head, leaf, or arm overlaps the torso, draw a slightly shifted dark copy (`opacity=0.24..0.35`, blurred `std_dev=4..6`) clipped inside the torso!
3. **Shifted Even-Odd Rim-Light & Inner AO (`rive_clay_shape`):**
   - `cv.rive_clay_shape()` automatically computes razor-sharp directional rim highlights and feathered inner AO shadows on **any** complex Cubic Bézier `<path>` using an internal shifted even-odd knockout:
     - `rim_light=((+2.4, +2.4), "#a5f3fc", 0.85, None)` exposes a crisp `2.4 px` top-left rim crescent that tapers to `0.0 px` needle points at tangent horizons!
     - `ao_shadow=((-7.0, -8.0), "#1b243b", 0.36, blur_id)` wraps a plush feathered 3D shadow along the entire bottom-right contour!

---

## 4. Law 3 — Pinless Capsule Bone Rigs (`pinless_capsule_path`)

On Rive Marketplace (*JcToon*'s *Marty* & *Zombie*, *Runner*), limbs rotate smoothly in state machines without elbow notches or gaps because every limb segment is a **Pinless Tangent Capsule**:

```python
sh_r = (210.0, 152.0)
el_r = K.ik_natural_elbow(sh_r, (164.0, 206.0), 40.0, 38.0)
wr_r = (164.0, 206.0)

# Exact common-tangent capsules: both upper & lower share a circle of radius 11.5 centered at `el_r`!
upper_d = K.pinless_capsule_path(sh_r, el_r, r_a=13.5, r_b=11.5)
lower_d = K.pinless_capsule_path(el_r, wr_r, r_a=11.5, r_b=9.5)

forearm_svg = K.rive_rig_bone_group("rig-forearm-r", pivot=el_r, children_svg=cv.rive_clay_shape(lower_d, sleeve_grad) + hand_svg)
arm_svg = K.rive_rig_bone_group("rig-arm-r", pivot=sh_r, children_svg=cv.rive_clay_shape(upper_d, sleeve_grad) + forearm_svg)
```

- Because `upper_d` ends with an exact circle of radius `11.5` centered on `el_r` and `lower_d` begins with an exact circle of radius `11.5` centered on `el_r`, rotating `#rig-forearm-r` around `data-pivot` by **any angle (`-90°..+120°`)** in CSS, JS, or Rive produces **zero joint cracking**!

---

## 5. Law 4 — Unclipped `userSpaceOnUse` Blur Filters & Stage Grounding

- **Never write bare `<filter><feGaussianBlur stdDeviation="8"/></filter>`!** SVG's default `objectBoundingBox` filter box (`-10%..120%`) chops blurred ground ellipses and fireflies into ugly hard rectangles. Always call `cv.add_blur_filter(name, std_dev)` which sets `filterUnits="userSpaceOnUse"` padded across the full artboard.
- **Stage Backdrop + Grounded Contact Shadow:** Every Rive Marketplace card places its subject on a curated atmospheric stage (`cv.rive_stage_backdrop(...)`) with a 2-tier feathered contact shadow (`cv.rive_contact_shadow(cx, cy, rx, ry)`) directly beneath the feet/base, plus subtle ambient floating glow particles or depth props.
