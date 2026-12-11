# Drawing: choosing a direction before building

The brief (`drawing/brief`) says what to draw. The direction says how this particular piece will
look and move, in numbers, so it is not the picture every similar request would get. Write it
for anything new and larger than a single icon: a character, a scene, a card, a logo, an
animated piece. Skip it for small changes to existing art: there the artboard is the direction.

## Pass 1: write the direction

Seven lines, before any shape:

```
world     a night bakery for a kids' reading app: warm ovens, flour, sleepy cats
palette   oven glow #f2a65a, crust #b5652b, flour #f7efe2, night window #2b3a55, cat grey #8b8f99
shape     round and soft; one sharp accent (the knife glint)
light     warm, from the oven at the lower left; cool fill from the window
motion    cozy (motion/personality): ease_out entrances 0.5-0.7 s, small spring landings
bold      the oven glow on the cat's face: the one place that gets the strongest colour
read      a cozy reading-app scene for kids, ENERGY 2 / RHYTHM 1 / MOTION 2 (`drawing/anti-slop`)
```

- **World** comes from the subject and its audience, not from "modern" or "clean". Name real
  things that live there; take colours and shapes from them.
- **Palette**: 4-6 colours, each with a name from the world and its hex. One dark, one light, one
  accent; check the values differ in grey (`drawing/color`). Name colours by what they are
  ("crust"), not by hue ("brown 2").
- **Shape**: the shape language (round, angular, blocky, organic) and the one exception.
- **Light**: one direction and its colour; the fill colour if any.
- **Motion**: a personality from `motion/personality`, with its numbers.
- **Bold**: the one place that gets the most contrast, saturation or motion. Everything else is
  quieter so this reads.

## Pass 2: check it against the brief

Answer three questions in your head, and change the lines that fail:

1. **Would a different request with similar words get the same six lines?** If "a cat
   illustration" and "a coffee shop logo" would both get this palette and shape, it is generic.
   Push the world further: which cat, which shop, what time of day, for whom.
2. **Is any line a default from `drawing/defaults-to-avoid` or `motion/defaults-to-avoid`** that
   the brief did not ask for? Replace it.
3. **Does every line come from the brief or the artboard?** When the person gave a colour, a
   style, a reference or a brand, that wins over anything here, even when it is a common look.

Then build to it. When the artboard already has a style (`egg_inspect` `section: "style"`) or a
style kit (`drawing/house-style`), the direction takes its palette, outline and light from there
and only adds what is missing.

## Directions for open requests

For an open request ("make me a mascot", "an intro for my app"), write one direction you
recommend and up to two others that differ in a real way (world, palette and motion, not just
hue). Add one plain option: the look people expect for this kind of thing, done well. Draw them
small in an "Options" frame as `drawing/brief` describes, labelled with their names, say which
one you recommend and why in one line, and let the person pick, push one bolder or calmer, or
mix two.

## Say it back

Put the direction under the brief line in your answer when you finish, marking what came from
the person and what you chose ("palette from your logo; the oven light and cozy motion are my
choice"). A wrong guess is then one sentence to fix.
