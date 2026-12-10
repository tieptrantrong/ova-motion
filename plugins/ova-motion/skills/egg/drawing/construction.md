# Drawing: building common things from simple shapes

Start from these blocks, check proportions in a render, then refine. Sizes are for a subject
about 200 px tall; scale everything together.

## Faces and expressions

- Head: circle or squashed ellipse. Eyes on the horizontal middle line (lower for younger,
  cuter), one eye-width apart; each eye a dark ellipse with a small white dot top-left.
- Mouth: an open path with round caps (smile = arc curving up), or a filled half-ellipse when
  open. Cheeks: soft pink ellipses at 40% opacity under the eyes.
- Expressions: happy = eyes curved up arcs + wide smile; sad = brows slanting down outward,
  mouth arc down; surprised = round eyes, small round mouth; angry = brows slanting down inward.

## Characters

Start from the pose, not the parts (`drawing/figure`): a line of action, the weight over one
foot, the head and body turned 3/4. Then the masses: a head with a jaw, a ribcage and a pelvis
(two masses, not one rectangle), limbs as tapered capsules that bend at elbows and knees,
mitten hands with a thumb, wedge feet flat on the ground. Far limbs go behind the body (earlier
in the order, darker), near ones in front and overlapping it. A figure of stacked ovals with
four equal sausages is the default to avoid.

## Animals

Same as characters, with the species' signature shapes: cat = triangular ears, whiskers as
short strokes; dog = floppy ellipse ears, bigger snout; bird = teardrop body, triangle beak;
fish = ellipse body plus triangle tail; bear = round ears on top, round snout.

## Plants

Tree: trunk a tapered rectangle (darker), crown 3–5 overlapping circles in two greens (darker
ones behind). Pine: 3 stacked triangles. Flower: 5–6 ellipse petals rotated around a circle
centre, a stroke stem, two leaf shapes. Grass: a row of thin triangles.

## Buildings and objects

House: rectangle wall, triangle roof overhanging both sides by a little, door (taller than
wide) at the bottom centre or side, square windows with crossbars, a chimney. Car: rounded body,
smaller cabin on top with windows, two wheels (dark circle + lighter hub) just inside the ends.
Cup: tapered rectangle + ring handle (a stroke circle partly hidden by the cup) + steam as
wavy strokes.

## Weather and sky

Sun: circle plus 8 short round-capped rays. Cloud: 3–4 overlapping circles on a flat
rounded-rectangle base, in white or pale blue, one colour. Rain: short slanted strokes or
teardrops. Moon: a circle minus an offset circle (`egg_boolean` `subtract`). Stars: `star`
shapes with `inner` around 0.45.

## UI pieces

Button: rounded rectangle (radius about half the height for a pill), centred label, darker
shade for pressed. Card: rounded rectangle with soft shadow, 16–24 px padding, title, body text,
an action. Toggle: pill track + circle knob inset 3–4 px. Progress: a track rectangle and a
fill rectangle of the same height (animate the fill's `w` or bind it). Input field: light
rectangle with a 1 px border and a placeholder text.
