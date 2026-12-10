# Drawing: understanding what the person wants

A drawing is right when it is what the person pictured. Most misses come from guessing a style
or subject the person did not mean, or restyling what they already had.

## The brief

Write one line, and put it at the top of your answer:

> Kitten, flat style with soft cel shadows, orange / cream / brown, 200 x 200 in the middle;
> head, tail and eyes are separate groups for animation.

It covers: **subject** (and details asked for), **style**, **palette**, **size and place**,
**mood**, **what will move**.

## Where the brief comes from

1. The words. Take every detail literally ("a red car with a surfboard on top" has a surfboard).
2. The artboard: `egg_inspect` `section: "style"` tells the colours, stroke widths, corner radii
   and fonts in use. When there is a look already, match it: same palette, same stroke, same
   rounding. Do not restyle existing art unless asked.
3. Pictures the person attached (`ref1`, `ref2`, ...): look at them if you can see images;
   `egg_trace` turns one into shapes as a starting point (fewer `colors` and a higher
   `tolerance` give a simpler, cleaner result; redraw the important parts by hand after);
   `egg_add_image` places the picture itself when they want the photo in the design.
4. Defaults, when nothing says otherwise: flat style with soft cel shadows, a small palette (3–5
   colours plus a dark and a light), centred, about 60% of the artboard.

## When to ask

Ask only when the answer would change the result a lot and you cannot tell: the subject is
unclear ("draw the thing"), or two very different styles both fit and the artboard has nothing
yet. Ask **one** question with 2–3 choices, and say what you will do if they do not care. Never
ask about details you can choose well yourself.

## Options for open requests

"Make me a logo", "draw a mascot": draw 2–3 small options side by side in a frame named
"Options", each one labelled, and ask which to finish. Make them real alternatives, each with its
own direction (`drawing/direction`), plus one plain option done well; say which you recommend. Then finish the chosen one at full size
and remove the frame of options.

## Changing on feedback

"Bigger eyes", "warmer colours", "less busy": change exactly that, on the named groups, and
keep everything else. Then look again.

## Say what you assumed

End with the choices you made that the person did not state ("I kept your blue and used a
2 px stroke like the other icons"), so a wrong guess is easy to correct.
