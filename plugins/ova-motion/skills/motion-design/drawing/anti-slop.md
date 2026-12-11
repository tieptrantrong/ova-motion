# Anti-slop: UI, copy and finish that do not look generated

`drawing/defaults-to-avoid` and `motion/defaults-to-avoid` list the drawing and motion defaults.
This page covers the rest of what makes a piece read as "made by AI": the UI around it (buttons,
cards, badges, screens), its words, unfinished states, and decoration with no reason. It is a
filter, not a style: it removes, it does not choose a look. The look comes from
`drawing/direction`.

One pattern alone is rarely the problem. Slop is many of them together, each there because it
was the default. So every technique below is allowed **with a purpose you can say in a few
words**, and some have a dose cap.

## 1. Set the dials before building

Add one line to the direction (`drawing/direction`):

```
read      a reward screen for a kids' reading game, cozy picture-book look, ENERGY 2 / RHYTHM 1 / MOTION 2
```

| Dial | 1 | 2 | 3 |
|---|---|---|---|
| **ENERGY** (how loud) | calm, few colours, one small accent | confident, one bold moment | loud, saturated, big type |
| **RHYTHM** (how much parts differ) | one repeated layout | repeated with a few breaks | every part composed differently |
| **MOTION** (how much moves) | hover and press only | entrances and state changes | choreographed scenes, idle life |

Hold the dials across the whole piece: MOTION 1 with a bouncing logo, or RHYTHM 3 with six
identical cards, is a fail. When the brief gives no direction and you cannot ask, use 1 / 1 / 1
and say the result is a draft without a direction.

Then make it alive, not only clean:

- **One focal point** per screen; everything else is smaller, quieter or still.
- **One accent**, used at the key moment. None is sterile; everywhere is slop.
- **One motif** specific to this piece (a shape, a gesture, a way of moving) repeated in two or
  three places, so it belongs to this product.
- **Empty space on purpose**: it separates groups and sets the rhythm.

## 2. Purpose gate: allowed with a reason, capped

| Technique | Slop when | Allowed when | Cap |
|---|---|---|---|
| Gradient | blue→purple, purple→pink or rainbow as the main colour | it is the brand, or it shows form (a sky, a rounded body) | one gradient family per piece |
| Glow | on cards, buttons, icons and background at once | the thing emits light, or marks the one focus | 1-2 shapes |
| Frosted glass (`feather`, translucent fills) | every panel is glass | one layer floats over a real picture | 1-2 panels |
| Shadow | every shape floats | it marks the one raised layer | one elevation level, two at most |
| Pill shapes | every button, card, badge and field is a pill | the shape language says round | mix two radii on purpose |
| Icons | sparkle, magic wand, lightning, robot, diamond, orb, a star for "quality" | the icon names the actual thing | no icon beats a vague one |
| Badges | "NEW", "AI", "PRO", "BETA" pills with a dot and thin border | a real status the app sets | one per screen |
| Type | huge monospace, CAPS LABELS WITH WIDE TRACKING | the brand's voice | letter-spacing at most 1 px on labels |
| Background pattern | grid, dot grid, blueprint lines, blobs, noise stacked | it belongs to the world (a notebook page for a school app) | one |
| Decoration | sparkles, confetti, orbs to fill space | it celebrates something that happened | only at that moment |
| Illustration | a generic blob character or stock scene | it shows this product's own world | — |

Write the purpose next to each one you keep (in the direction, or in your answer).

## 3. Words on the artboard

Text in a button, card or screen is design. Check every string:

- **No generic CTAs**: "Get Started", "Learn More", "Explore", "Discover", "Try Now". Say what
  happens: "Start lesson 3", "Save photo", "Play again".
- **No buzzwords**: "AI-powered", "next-gen", "seamless", "revolutionary", "unleash".
- **No invented numbers or claims**: "10K+ users", "99.9%", "4.9 stars", "#1 app". Use the user's
  real figures, or an honest placeholder the app fills by data binding (`concepts/data`).
- **No fake people**: no made-up names, reviews or avatars; ask, or leave a clearly marked slot.
- **No em dash (—) in UI text**; use a comma, a colon or two sentences.
- **Short and specific**: a label of one to three words; a title that says the one thing.
- **The user's language**, with its real letters (`egg_add_font` checks Vietnamese and others).

## 4. Finished, not only the happy path

- **Every control does something**: each button, toggle, tab or chip has states (rest, hover,
  press; on and off) in a state machine and a listener, or it is not a control. Check with
  `egg_render` `filmstrip` and `machine` steps.
- **States the app will hit**: a list or card that shows data also has its empty state
  (`recipes/empty-state`), its loading state and, where something can fail, an error state.
- **Start in a real state**: the first frame shows the selected tab selected, the counter at its
  value, the toggle on or off; never a frame where nothing is chosen.
- **Readable**: text contrast 4.5:1 (3:1 for large text); `egg_lint_drawing` measures it.
- **Calm by default**: loops that never stop are idle life on characters, not on UI.

## 5. Check before you answer

Name, in one line, every row of the section 2 table the piece uses and its purpose; change any
without one. Read every string against section 3. Click through the controls (section 4). Then
ask: with the logo swapped for another product's, would this still look like that product? If
yes, it has no identity yet: go back to the motif and the direction.

---

Adapted from antislop (github.com/miqdadbadjuber/anti-slop), rules for AI coding agents, for
vector animation. Its license:

> MIT License. Copyright (c) 2026 Miqdad Badjuber (antislop). Permission is hereby granted, free
> of charge, to any person obtaining a copy of this software and associated documentation files
> (the "Software"), to deal in the Software without restriction, including without limitation the
> rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the
> Software, and to permit persons to whom the Software is furnished to do so, subject to the
> following conditions: The above copyright notice and this permission notice shall be included
> in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT
> WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
> MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN
> ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR
> THE USE OR OTHER DEALINGS IN THE SOFTWARE.
