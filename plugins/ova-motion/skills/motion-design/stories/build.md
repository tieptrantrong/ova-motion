# Stories: build

How a planned story (`stories/craft`) becomes an Ova Motion file: pages, page animations, a
machine that turns pages and takes choices, narration, and the checks. The worked example is
`recipes/picture-book`.

## Which build

| Story | Build |
|---|---|
| **Animated short** (watched, 15 s – 3 min) | one artboard, one long animation (or one per scene in a machine that moves on by exit time); the camera is the scene group (`motion/choreography`) |
| **Picture book** (tap to turn) | a group per page, an animation per page, a machine with a state per page and a `next` trigger |
| **Branching story** | as a picture book, plus choice buttons that fire their own triggers; flags as bool or number inputs |
| **Panels / explainer strip** | one artboard, panels as framed groups revealed one by one by a `next` trigger |
| **Many long pages** | one artboard per page, placed as instances in a book artboard (`egg_add_instance`, `concepts/components`), so each page stays small to edit |

## Pages

- One **group per page** named for the plan (`Page1`, `Choice`, `EndBuild`), the size of the
  artboard. Inside: background, characters, props, words. Only the first page is visible at
  rest (`opacity` 0 on the others), so the pages do not cover each other.
- Characters are drawn once and reused: build the character on the first page, then copy it
  (`egg_duplicate`) or place the same SVG with a new pose, so look and colours stay the same.
- Every thing in a page says what holds it up (`drawing/physical`): `stand Ground`, `on Table`,
  `fly`. The drawing lint then catches a fox sunk in the snow.
- **Words** in a clear space (top or bottom band) with contrast; 22–32 px for children. Name
  them `<Page>Words`.

## Page animations

One animation per page, named as the page (oneshot, 0.8–2 s):

1. at 0 s (hold): this page's opacity 1, every other page's 0;
2. the picture's entrance: the hero's small move (a hop, a look), 0.3–0.8 s;
3. the words fade in from ~0.3 s, after the eye lands on the picture;
4. a loop for idle life (blink, breathing, snow falling) can be a second animation on its own
   layer.

Keep the page turn calm: a 0.2–0.3 s cross-fade (the transition's `seconds`; longer ones dim
the page halfway, as both pages are half see-through), or a slide of the
whole page group. The reveal is in what the next page shows, not in the effect.

## The machine

`egg_add_state_machine{name="Story", states={...pages in order}}`, then:

- a **trigger** per kind of move: `next`, `back`, one per choice (`slide`, `build`), `again`;
- a **transition** per arrow in the plan, with its trigger and `seconds` 0.25;
- **listeners**: a click on the page group fires `next` (pages without a choice); a click on a
  button fires its choice; `key-down:arrowright` fires `next` too;
- **flags**: a choice that matters later sets a bool input (`hasSled`) with a listener action,
  and a later transition or a page's look reads it.

Name buttons `...Button` so they are known as UI (not things on the ground), and give them a
hit area of 44 px at least.

## Narration

- Narration is recorded or generated outside and added in the editor, one clip per page,
  started by the page's animation. Leave the page's animation long enough for it.
- The page waits for the reader: tap to turn even when narration ends; an auto-play mode can
  move on by exit time instead (`egg_edit_transition`).
- Size each page's words by the narration speed (about 110 words a minute for children), so a
  page of 25 words is ~14 s of voice.

## Check

1. `egg_validate` (no unreachable states, every trigger used).
2. `egg_render { filmstrip: true, machine: "Story", steps: [...] }` through every path: each
   frame must show the page its state names, with words readable.
3. `egg_lint_drawing` on the first page and `egg_lint_motion`.
4. Read the words aloud as the filmstrip goes; fix any page whose picture repeats the last.
5. `egg_play` and tap through it.
