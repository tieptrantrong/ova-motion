# Motion: choreography

How to make motion look designed rather than merely animated. The rules come from explainer
video tools (Manim and its descendants): one idea at a time, a small set of named moves, a
calm palette where colour means something, and a look at every beat before moving on.

## 0. Thesis and cast

Before any key, write two things.

**The thesis**: one sentence naming the single moment the piece is about ("the coin drops into
the jar and the jar fills"). Everything else supports it. "Things fade in" is not a thesis.

**The cast**: give every moving part one role.

| Role | Moves | Example |
|---|---|---|
| **Lead** | the one designed entrance and the thesis moment; the strongest move of the piece | the coin |
| **Support** | a short, quieter move that follows the lead and points to it | the jar, the counter |
| **Decoration** | at most a small fade or nothing | sparkles, background shapes |
| **Static** | does not move; it is simply there from the first frame | the frame, labels that never change |

Then write the timeline as a table, before keying (the beats below say how to split it):

```
part      role        starts  length  move            ease      follows
coin      lead        0.20    0.55    drop + squash   ease_in   -
jar       support     0.70    0.30    indicate        ease      coin lands
counter   support     0.80    0.40    count up        ease_out  jar
sparkles  decoration  0.85    0.30    fade            ease_out  coin lands
```

Every number comes from the personality (`motion/personality`). If two rows have the same move,
length and ease, ask whether one of them should be quieter or still.

## 1. Beats

Split the piece into **beats**: one idea each, in order. Write them down before keying:

```
beat 1  0.0–1.2  the stage draws itself (axes, frame)
beat 2  0.8–2.2  the subject draws, then fills
beat 3  2.0–2.6  the moving part appears (pop)
beat 4  2.6–3.2  the caption explains it
```

- A beat lasts 0.4–1.2 s. Overlap neighbours by 20–40% so it flows; never start everything at
  once.
- Hold the result 0.5–1.5 s before the next idea, so people can read it.
- Only one thing should be the focus at a time; everything else is still or dim.
- No more than a third of the parts move at the same moment, and no single move travels more
  than about a third of the artboard in one go; split a long trip into beats or move the camera
  (the scene group) instead.

## 2. The moves

Every entrance, exit and emphasis is one of these. Use the name in your plan.

| Move | In egg | Time, ease |
|---|---|---|
| **Draw** a line or outline | stroke with `trim_end` 0, key `trim.end` 0 → 1 | 0.6–1.0 s, `ease` |
| **Draw then fill** | Draw the outline, then key a fill shape's `opacity` (or `fill` alpha) 0 → 1 as the line ends | fill starts at 80% of the draw |
| **Write** text or a row | a `mask` rect under it whose `scale_x` goes 0 → 1 from pivot `left`; or the words Fade up one by one | 0.5–0.9 s, `ease` |
| **Fade up** | `opacity` 0 → 1 and `y` +10 → 0 | 0.4–0.6 s, `ease_out` |
| **Pop** | `scale_x`, `scale_y` 0.9 → 1 with `opacity` 0 → 1 (from 0 only for bubbles and sparks) | 0.35–0.5 s, `spring` |
| **Wipe** a region | a mask rect scaled from the side the content comes from | 0.8–1.4 s, `ease` |
| **Stagger** (lagged start) | the same move on a row of parts, each 0.06–0.15 s after the last | |
| **Indicate** | scale 1 → 1.15 → 1 and/or a colour flash to the accent and back | 0.5–0.7 s, `ease` |
| **Fade out** | `opacity` 1 → 0 and `y` 0 → -8 | 0.25–0.4 s, `ease_in` |
| **Continuous** (turn, scroll, orbit) | `linear` keys on a `loop` animation | |

Exits are faster than entrances. `spring` only for pops and landings, never for things that
travel far. Avoid the generated-looking defaults in `motion/defaults-to-avoid`.

## 2b. Layers of motion for characters

A character that only does its main action looks stiff. Build its motion in three layers:

1. **Primary**: the action itself (jump, wave, turn), on the lead group, with **anticipation**
   before it (a small move the other way: crouch before a jump, wind up before a throw,
   0.1-0.2 s) and **overshoot** after it (`motion/personality`).
2. **Secondary**: parts that react to the primary a little later: ears, hair, tail, clothes,
   a held prop. Start 0.05-0.15 s after the primary, settle 0.05-0.15 s after it, as children
   of the moving group.
3. **Ambient**: what keeps it alive while it rests: a blink every 3-6 s at uneven times, a small
   look-around, a tail that sways once and stops. One ambient move at a time, and never a
   constant scale pulse.

## 2c. Interaction: frequency decides

The more often something is seen, the less it should move.

- Seen constantly (hover, press, toggle, typing): 0.1-0.15 s, small (colour, scale 1.02-1.04),
  or no motion at all.
- Seen sometimes (opening a panel, a new card, a page change): the personality's normal numbers.
- Seen rarely (a reward, a level complete, a first launch): the place for a full designed moment
  with layers and a hold.

## 3. One parameter drives the rest

Explainers stay consistent because every moving part is derived from one value (an angle, a
progress, a time). In egg:

- **Nest** what follows: a dot at the end of an arm is a child of the arm's group, so turning
  the group carries the dot exactly. Prefer nesting to keying two things in step.
- When parts cannot nest (a projection, a counter), key them from the **same samples**: compute
  the value at 24–48 even times of the loop and key each part with `linear` keys at those times.
  Write a small script for this; never eyeball a sine or a circle.
- For values the app owns, bind every part to one view model number with formulas
  (`concepts/data`).

Split work between groups so two animations never key the same property: an outer group moves,
an inner group fades or pops.

## 4. Colour means something

These colours are the explainer look. For other pieces take the background and palette from
the direction (`drawing/direction`) instead; a dark background is a choice, not the default.

- A dark, quiet background (`#0e1218`–`#161b24`, a soft radial gradient at most), off-white
  text (`#eceff4`), a muted grey for secondary text (`#8a93a6`), guides at 10–20% white.
- 3–4 saturated accents, **one per concept**, used everywhere that concept appears: the circle,
  its label and its value all share one colour. A reader matches by colour before reading.
- Glow by a coloured `shadow` with no offset (blur 10–18) on small bright parts only.

## 5. Layout

- 16:9 artboards for explainers (960 × 540). Keep a margin of 48–64 px; titles top-left,
  captions bottom-left, controls bottom-right.
- Labels sit next to their subject with one fixed gap (12–16 px) and move with it (same group).
- Captions: one short sentence per beat, 15–18 px, in the same place each time; the old one
  fades out before the new one fades up.
- Rows of words or symbols go in an auto layout `row` frame so spacing is exact.

## 6. Steps and interaction

**Continuity between states**: when one state's animation leaves and the next one enters, the
exit decides the entrance. If the old card leaves to the left, the new one comes in from the
right at the same speed, on the same axis. Keep one main direction for the whole piece and
change direction only when it means something (going back, an error, a different place).

A longer piece is a **story layer** in the state machine: one state per section, each playing a
`oneshot` animation that brings that section in. Continuous motion goes on its own layer so it
never stops.

- Each section's animation keys, at time 0, every part the story touches (hidden parts at
  opacity 0, shown parts at their final look), so jumping back restores everything.
- Advance by itself (`exit_time` 1 on a section whose animation ends with a hold) **and** by a
  trigger (a Next button, `key-down:ArrowRight`); the last section offers Replay.
- A small progress indicator (pills or dots) shows where you are.

## 7. Look at every beat

Render the end of each beat (`egg_render` with `time` and `animation`). A single frame only shows
things at rest, so also look at motion as a strip of frames: `egg_render { filmstrip: true,
animation: "intro" }` shows the keys and the moments between them, numbered and timed;
`egg_render { machine: true, steps: [{input: "hover", value: true}, {wait: 1}] }` runs a state
machine and shows 0.2 s and 0.6 s after each step with the state it is in. Then
`egg_lint_motion`: linear moves, scale from 0, hitches at keys, dead time, staggers that drag,
exits slower than entrances, parts pushed past the edge. Gather every fix from one strip, then render again; two or three rounds
are enough. Never say motion is smooth or finished without having looked at frames. Check:

- nothing important is off the artboard or under another part;
- no text overlaps text, no caption is cut off;
- the focus of each beat is the brightest, largest or only moving thing;
- the thumbnail moment (the frame shown in lists) is complete and readable.

Then watch the motion itself: entrances overlap, nothing pops in without a move, loops have no
jump.
