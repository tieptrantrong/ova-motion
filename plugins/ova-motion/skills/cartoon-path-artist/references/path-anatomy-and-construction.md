# Cartoon Path Anatomy, Solid Construction & Handedness Law

Great cartoon vector `<path>` art looks effortless because it sits on **solid 3D construction and anatomical rhythm**, never flat 2D boxes pasted together. Follow these construction laws before writing generator coordinates.

---

## 1. Line of Action & Contrapposto (Kill Stiff Symmetry)

- **Line of Action First:** Define one sweeping curve through crown -> spine -> supporting foot/tail. Tilt the character `5°–16°` into or against the action (leaning into a laptop, lunging with a magnifier, arcing upward on a jetpack).
- **Opposing Tilt (Contrapposto):** If the shoulders tilt clockwise (`+6°`), tilt the pelvis/hips slightly counter-clockwise (`-5°`). Bolt-upright horizontal shoulders + horizontal hips + vertical legs immediately read as cheap clip-art.
- **Grounded Contact:** Standing characters share one implicit floor plane (`y_ground`), or rest clearly on a surface (desk, cushion, grass patch, hatched contact shadow ellipse). Nothing hovers by accident.

---

## 2. Cartoon Head-to-Body Proportion Ladder

Choose the ratio that fits the brief and lock `H` (head height including hair/crest) first:

| Archetype | Total Height in Heads (`H`) | Best For | Key Proportions |
|---|---|---|---|
| **Chibi / Vinyl Sticker** | `1.8 – 2.2 H` | Stickers, app badges, cute animal mascots | Huge head (`~48%` of height), stubby tapered limbs, tiny feet |
| **Expressive Mascot** | `2.4 – 3.0 H` | Product empty states, animals (fox, owl, cat, bot) | Big expressive eyes (`25–35%` of head width), clear paws/hands |
| **Outlined Product Cartoon** | `3.2 – 3.8 H` | Human coders, designers, onboarding cards | Face `~46 × 52 px`, torso `~1.1 H`, chunky sneakers `~0.85 ×` face width |
| **Modern Pop / Editorial** | `4.8 – 5.8 H` | Full-scene action cards, bold-pop workspaces | Small expressive head, long tapered dynamic limbs |

---

## 3. The 3/4 Cartoon Loomis Head & Face Appeal

Front-facing (`0°` yaw) symmetrical heads look flat and lifeless. Default to a **`10°–25°` 3/4 turn** toward the hero prop:

1. **Cranium + Soft Cheek Mass:** Build the head as a soft rounded pear/squash (`smooth_closed_path`) slightly wider at the cheeks than the forehead! On animals (fox, cat, bear), pull the near-side cheek tuft outward and shift the muzzle/nose `turn_x = +5..+10 px` toward the facing side.
2. **Near vs. Far Eye Foreshortening:**
   - Place the eye line **at or slightly below vertical head center** (`52–56%` down from crown) — high forehead + low eyes = instant cartoon charm.
   - Make the **near eye ~10–14% wider** than the far eye (`rx_near = 8.2`, `rx_far = 7.2`), and shift **both pupils (`gaze = (dx, dy)`)** toward the object the character is looking at!
   - Always include **two white specular glints** per pupil (one large upper-left/right, one tiny opposite rim glint).
3. **Thick Tapered Brows & Smile Lift:**
   - Thin uniform-stroke brows look weak and generic. Draw brows with `tapered_sliver(pts, max_width=3.6..4.2)`.
   - Curve mouth corners slightly **upward** unless deliberately sad/grumpy; horizontal flat mouths read unintentionally gloomy.
   - Place unstroked pink/coral blush ovals just below the outer eye corners.
4. **Always Give Heads a Neck (or Collar Tuck):** Never float a head Circle gaplessly tangent to a torso box; bridge with a short tapered neck cylinder or tuck the chin cleanly overlapping a hoodie/collar rim.

---

## 4. Limb Rhythm, 2-Bone IK & Seamless Attachment

1. **Place Wrists Within Reach First, Solve Elbows Second:**
   - Upper arm `L1` + forearm `L2` can reach at most `L1 + L2`. Never pick a prop grip `110 px` from the shoulder when `L1 + L2 = 80 px`!
   - Compute the elbow with `ik_natural_elbow(shoulder, wrist, L1, L2, prefer_down=True)` in `cartoon_path_kit.py`.
   - **Broken-Arm Check:** Verify `elbow.y` drops naturally below the shoulder-to-wrist line (unless the character is cheering overhead). An elbow bending upward on a forward reach looks dislocated!
2. **Tapered Widths:** Limbs narrow from root to extremity:
   - Arm / sleeve: `[24, 20, 15]` (shoulder -> elbow -> wrist).
   - Leg / trouser: `[28, 23, 16]` (hip -> knee -> ankle).
3. **Eliminate Joint Seams:**
   - Same-color sleeve + torso -> `union_outline([torso_d, sleeve_l_d, sleeve_r_d], fill, WO, ink)`.
   - Ear, tail, thumb, or wing of same fill joining a body -> `open_root_tube(...)` so the base has zero stroke cutting across the join!

---

## 5. The Handedness Law & Mandatory `--proof` Check

Hands are the #1 defect human designers spot in AI vector illustrations. **Never guess which side the thumb sits on.**

Before drawing any hand or paw, write down three facts in a code comment:
1. **`LEFT` or `RIGHT` arm?** Trace back to its shoulder! (A character facing the viewer has their **RIGHT** arm on the **viewer's left**; a character in 3/4 view facing right has their **RIGHT** arm as the near/front arm and **LEFT** arm as the far/back arm.)
2. **`PALM` or `BACK` (knuckles) facing the viewer?**
3. **Which screen direction do the fingers point (`aim_dir`)?**

| Hand | Visible Side | Thumb Side (when fingers point UP `(0, -1)`) | Screen Rotation Rule from Finger Direction |
|---|---|---|---|
| **Right** | **Back** (knuckles) | **Screen Left** | `90°` counter-clockwise on screen (`cross < 0`) |
| **Right** | **Palm** | **Screen Right** | `90°` clockwise on screen (`cross > 0`) |
| **Left** | **Back** (knuckles) | **Screen Right** | `90°` clockwise on screen (`cross > 0`) |
| **Left** | **Palm** | **Screen Left** | `90°` counter-clockwise on screen (`cross < 0`) |

- `cartoon_paw_or_hand(..., hand="right", view="palm", proof=True)` in `cartoon_path_kit.py` enforces this cross-product invariant automatically (`verify_handedness()`).
- **Holding Flat Props (Laptops, Mugs, Books):** Never balance a laptop or mug on vertical fingertips! Support flat objects from underneath (palm up, thumb hooked over front rim) or wrap curled fingers across the handle/cylinder with the thumb opposing on the other face.
