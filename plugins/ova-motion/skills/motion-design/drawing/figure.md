# Drawing: people and animals with depth

A figure drawn as a circle on an oval with four sausages is the drawing every model makes: front
on, symmetric, the same width everywhere, standing like a post. A figure with depth comes from
the same few shapes put together the way a body is: a pose first, masses that turn in space,
limbs that taper and bend at joints, and a silhouette that reads. Draw in this order.

## 1. Gesture: one line for the whole pose

Before any shape, write the **line of action**: one curve from the head through the spine to the
foot that carries the weight (a C or an S, never straight). Then the pose on it:

- **Weight.** Say which foot carries it. The centre of mass (the middle of the hips, roughly)
  sits right above that foot, or between both feet; otherwise the figure falls.
- **Contrapposto.** The hip over the standing leg is higher; the shoulders tilt the other way;
  the head comes back over the standing foot. 5–15 deg each.
- **Twist.** Ribcage and pelvis turn a little differently (10–25 deg): that is what makes a
  torso look alive.
- **Three-quarter view.** Turn the head and body 20–40 deg from the viewer unless the brief
  asks for a front view. Front views and mirrors are for icons, badges and logos.

Write it as anchors: head centre, neck, shoulder line (two points, tilted), hip line (two
points, tilted the other way), knees, ankles, elbows, wrists.

## 2. Masses that turn in space

- **Head**: a ball with a jaw. Draw the centre line down the face as an arc that follows the
  turn, and the eye line as an arc around the ball. In 3/4 view the far eye is narrower (about
  0.7) and closer to the edge, the nose sticks past the centre line toward the near side,
  the far cheek is cut by the silhouette.
- **Ribcage**: an egg, wider at the top. **Pelvis**: a smaller bowl. They are two masses joined
  by a softer waist, not one rectangle. Draw them as closed `curve`s, not ellipses.
- **Overlap** is depth: the near arm crosses the body, the near thigh overlaps the far one,
  the chin overlaps the neck. A drawing with no overlaps is flat.
- **Far side darker and smaller**: far limbs 10–20% darker and a little shorter
  (foreshortening); near limbs drawn last.

## 3. Limbs that taper and bend

- A limb is two capsules per segment, tapering: upper arm r 1, forearm r 0.8 to 0.6 at the
  wrist; thigh r 1.4, calf r 1.0 to 0.6 at the ankle. Never one width from shoulder to hand.
- **Straight against curve**: one side of a limb is straighter, the other curves (the shin
  straight in front, the calf curved behind; the forearm curved on top). Muscles are offset,
  not mirrored.
- **Joints are anchors and pivots**: elbows point back, knees forward. A bent limb shows the
  bend, not a rubber hose; the upper and lower segments are near the same length.
- **Hands**: a palm block (a rounded square), a thumb on the side facing the body, fingers as
  one mitten or 3–4 tapered fingers of the same lengths every time; about 0.75 of the head's
  height. Never a circle.
- **Feet**: a wedge, heel narrow, toes wide, pointing where the weight goes; about the head's
  height long. A foot is flat where it meets the ground.

## 4. Proportions by style

| Style | Heads tall | Notes |
|---|---|---|
| Chibi | 2–2.5 | head big, body a pear, limbs short tapered capsules, hands small mittens |
| Cartoon kid | 3–4 | head 1, torso 1.2, legs 1.5; eyes on the lower half of the head |
| Cartoon adult | 5–6 | ribcage and pelvis visible as two masses, shoulders 2 heads wide (men), hips 1.6 |
| Realistic | 7–7.5 | elbows at the waist, wrists at the crotch, knees halfway from hip to heel |
| Animal, four legs | — | chest deeper than hips, legs under the shoulders and hips, back legs bend forward at the knee then back at the hock |

## 5. Silhouette and appeal

- Fill the figure black in your head (the QA board's C panel does it): the pose, the hands and
  the prop should still read. Arms held away from the body, a gap between the legs.
- Mix big, medium and small shapes; avoid equal sizes and equal spacing.
- Asymmetry everywhere a body has it: hair parting, a raised brow, weight on one leg, one hand
  doing something.
- Clothes fold where the body bends (elbow, waist, knee) and hang from the shoulders and the
  belt (`drawing/physical`).

## 6. Build it

Use `drawing/construct` markup: `curve` for the ribcage, pelvis, hair and clothes; `capsule`
for tapered limb segments with `pivot` at each joint; `shade` with one `light`; no `mirror` on
a 3/4 figure (the two sides differ). Order back to front: far limbs (darker), torso, head, near
limbs, hands. Give the figure a `physics` relation (`stand Ground`) so the lint checks the feet. `recipes/rigged-character` is a worked example:
a cartoon kid in profile, each part constructed and imported into its bone.

Check with `egg_render { qa: true }` and ask: is there one clear line of action, does the
weight sit over the feet, do the masses overlap, do limbs taper and bend, does the silhouette
read? If it looks like stacked ovals, redo the gesture, not the details.
