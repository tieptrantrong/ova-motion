# Bezier `<path>` Craft, 16 Anti-Patterns & Commercial Quality Rubric

Synthesized from empirical audits across open-source vector illustration benchmarks (`MengTo/Skills`, `arlinamid/draw-better-svg`, `Griffin2/claudedraw`, `nolangz/pixel2motion`).

---

## 1. The Golden Rules of Clean SVG `<path>` Code

1. **Compute Cubic Béziers (`C`), Never Hand-Guess 20 Coordinates:**
   - Write a small deterministic Python generator importing `cartoon_path_kit.py` (`smooth_closed_path`, `smooth_open_path`, `tapered_limb_path`, `tapered_sliver`, `brush_ribbon`, `CartoonCanvas`).
   - Why: Centripetal Catmull-Rom (`α = 0.5`) → exact Cubic Bézier conversion guarantees **G1 tangent continuity (`0.00°` kink jump)** and produces compact, editable `M ... C ... Z` paths instead of 200-vertex `L` polylines!
2. **Self-Contained Presentation Attributes (Inline Embed Safety):**
   - Prefer explicit presentation attributes (`fill="#..." stroke="#..." stroke-width="..." stroke-linecap="round" stroke-linejoin="round"`) over global `<style> .cls-1 { ... } </style>` blocks (except `@keyframes` in `draw-on` animation mode). Generic class names like `.hand` or `.fill` collide disastrously when two SVGs sit on the same HTML page!
3. **Prefix Every `id` (`CartoonCanvas(prefix="fox")`):**
   - Start every `<g id="...">`, `<clipPath id="...">`, `<linearGradient id="...">`, and `<filter id="...">` with a unique 2–5 letter card prefix (`fox-`, `cat-`, `owl-`). Two inline SVGs sharing `id="clip-1"` silently corrupt each other's clipping!
4. **Never Drift Stroke Widths Inside `scale(...)`:**
   - Author coordinates directly in target `viewBox` units (`0 0 480 360` or `0 0 400 400`), OR pre-divide `stroke-width` by `S` whenever scaling a group by `scale(S)`.
5. **No Tangents ("Kissing Edges"):**
   - Two contours that barely touch at a single point flatten depth and look like an alignment bug. Either **overlap them decisively by `>= 6 px`** (establishing clear front/back occlusion) or **separate them by `>= 8 px`** of clean breathing space!

---

## 2. Top 16 AI Cartoon SVG Failure Modes & Exact Fixes

| # | Symptom ("AI Slop SVG") | Root Cause | Exact Fix in `cartoon-path-artist` |
|---|---|---|---|
| 1 | Lumpy / dented curves (`near-kink`) | Hand-typed `C` handles not collinear across an anchor (`4°–18°` jump) | Pass anchor points through `smooth_closed_path()` / `smooth_open_path()` + verify `kinks=0` via `audit_cartoon_svg.py` |
| 2 | Faceted polygon curves (`faceted-curve`) | Approximating tubes/blobs with dozens of short `L` segments | Use `tapered_limb_path()` with G1 Cubic Bézier rails & `_g1_round_cap_cubics()` |
| 3 | Dead 1998 clip-art marker look | Uniform `stroke="#000" stroke-width="2"` on every single line | Warm ink (`#1e1b1b`), 3-tier outlines (`2.8 / 2.0 / 1.4`), and `tapered_sliver()` / `brush_ribbon()` interior marks |
| 4 | Plastic doll seams at shoulders/hips | Torso and sleeves stroked as separate overlapping closed shapes | Wrap same-color body + limbs in `union_outline([torso, arm], fill, WO, ink)` |
| 5 | Seam line cutting across thumb/ear base | Closed `<path>` outline wraps all 4 sides of thumb or ear | Use `open_root_tube()` so fill closes with `Z` while stroke stays open at the root |
| 6 | Thumb on the wrong side of the hand | Guessing thumb side without checking `LEFT/RIGHT × PALM/BACK` | Use `cartoon_paw_or_hand()` / `verify_handedness()` + inspect `--proof` render at `6x` zoom |
| 7 | Broken / dislocated upward elbow | IK pole flipped or grip placed beyond `L1 + L2` arm reach | Place wrist within `0.88 × (L1 + L2)` of shoulder first; solve with `ik_natural_elbow(..., prefer_down=True)` |
| 8 | Blank / cross-eyed lifeless stare | Centered pupils with no specular highlight or tiny thin brows | Offset both `gaze=(dx, dy)` toward the hero prop, add 2 white specular glints, use `3.8 px` tapered brows |
| 9 | Muddy grey/black shading | Black `opacity="0.25"` slapped over warm yellow/orange skin or fur | Shift hue toward warm amber/coral or cool periwinkle (`cel_shaded_shape`) under a single top-left light |
| 10 | Shadow bleeding over ink outline | Clipped shadow group drawn *after* the outer ink stroke | Paint order: `base fill -> clipped shadow & highlights -> top outline stroke` (`cel_shaded_shape` does this automatically) |
| 11 | Disappearing dark ink on dark UI | Dark `#1e1b1b` mascot placed directly on `#131726` dark mode card | Check `--qa-strip` / `--qa-panel` (edge dropout vs dark UI)! Add `sticker_wrap()` die-cut white border or soft backdrop glow/card |
| 12 | Prop balanced on vertical fingertips | Laptop/mug sits on top edge of fingers without palm/thumb support | Cradle flat bases palm-up from underneath, or wrap fingers around front & thumb behind |
| 13 | Unintended sad / blank expression | Horizontal straight mouth line (`M x1,y L x2,y`) | Lift outer mouth corners `1.5–3 px` higher than center or use joyful `cartoon_mouth(..., "happy_open")` |
| 14 | Floating character / ungrounded prop | Feet at different `y` baselines with no surface or contact shadow | Align planted feet on one implicit `y_ground` + add subtle contact shadow ellipse or desk/grass surface |
| 15 | Cluttered noisy background confetti | 25 tiny stars/dots sprinkled uniformly across every pixel | Limit decor to **6–9 grouped accents** in empty corner quadrants, `>= 15 px` clear of character silhouette |
| 16 | Stuttering CSS draw-on animation | `var(--ease)` inside `@keyframes` silently degrades to `linear` in Chromium | Write literal `cubic-bezier(...)` in `@keyframes`, set `pathLength="1"`, stagger actors by `10–18%` |

---

## 3. Commercial Illustration Pack Scoring Rubric (`>= 8 / 10` Required to Ship)

Grade every rendered PNG harshly across **5 criteria (`0 / 1 / 2` points each)** before delivering to the user:

1. **Style & Line Fidelity (`0–2`):** Cohesive palette (zero harsh `#000`), clear stroke-weight hierarchy or brush taper, zero joint seams, clean scoped IDs.
2. **Character & Appeal (`0–2`):** Proportional head-to-body ratio, expressive 3/4 face with dual-glint focused gaze, thick tapered brows, anatomically valid hands/paws.
3. **Pose, Weight & Contact (`0–2`):** Dynamic line of action / tilt (not stiff symmetric T-pose), natural downward elbows, solid prop grip & grounded contact.
4. **Composition & Silhouette (`0–2`):** Instant `1x` read of subject & story, generous balanced margins (`>= 8%` breathing room), zero kissing tangents, restrained corner decor.
5. **Vector Path Craft (`0–2`):** `audit_cartoon_svg.py` passes with `errors = 0`, `near_kinks = 0`, `faceted_runs = 0`, high smooth curve ratio, and `6x` zoom crops show crisp joins.
