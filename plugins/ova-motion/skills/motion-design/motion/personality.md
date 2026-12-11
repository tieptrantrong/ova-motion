# Motion: personality in numbers

Words in a brief ("playful", "premium", "calm", "energetic") have to become numbers, or every
piece moves the same way. Pick **one** personality for a piece (or a whole product) and use its
numbers for every move, so the motion has a signature. Write it in the direction's `motion` line
(`drawing/direction`).

## The personalities

Durations are for a medium element (a card, a character, a 100-200 px shape) on a 400-1000 px
artboard. The overshoot is a key past the target before the final key (see below).

| | Playful | Cozy | Calm / corporate | Premium | Energetic |
|---|---|---|---|---|---|
| Brief words | fun, kids, cheerful, bouncy, game | warm, friendly, soft, gentle | clean, trustworthy, simple, professional | elegant, luxury, refined, minimal | bold, fast, sporty, launch, hype |
| Entrance | 0.4-0.5 s | 0.5-0.7 s | 0.3-0.4 s | 0.6-0.9 s | 0.2-0.3 s |
| Exit | 0.25 s | 0.35 s | 0.2 s | 0.4 s | 0.15 s |
| Emphasis (indicate) | 0.4 s | 0.5 s | 0.3 s | 0.6 s | 0.25 s |
| Entrance ease | `ease_out` + overshoot, or `spring` on pops | `ease_out` | `ease_out` | `ease` | `ease_out` |
| Overshoot | 8-15% | 3-5% | none | none | 4-8% |
| Squash and stretch | yes, 10-20% | slight, 3-5% | no | no | on impacts only |
| Stagger step | 0.06-0.1 s | 0.08-0.12 s | 0.04-0.06 s | 0.1-0.15 s | 0.03-0.05 s |
| Signature entrance | pop with overshoot | fade up with a soft settle | short slide from the side it belongs to | slow fade with a tiny scale (0.98 → 1) | fast slide with a little overshoot and a trail of followers |

When the brief gives no word, use what the artboard already does; failing that, **cozy** for
characters and illustration, **calm** for UI.

## Making the numbers in egg

egg has six eases: `linear`, `hold`, `ease`, `ease_in`, `ease_out`, `spring`
(`concepts/animation`). `spring` always overshoots the same way, so most personalities build
their overshoot from keys:

- **Overshoot of 10%** on a scale entrance 0.95 → 1: keys at 0 s (0.95, `ease_out`), at 70% of
  the duration (1.10, `ease`), at the end (1.0). For a move of 100 px, overshoot 10 px past the
  target at 70%, then settle.
- **Squash and stretch** on a landing: at the contact frame `scale_y` 0.85 and `scale_x` 1.12,
  then back to 1 over 0.12-0.2 s with `ease_out`. Keep the area about the same.
- **Follow-through**: parts hanging off the lead (ears, tail, a tag, a shadow) start 0.05-0.15 s
  later and settle 0.05-0.15 s after it; put them in a child group so the lead carries them.
- **Distance**: a move twice as long takes about 1.3 times as long; four times as long, about
  1.6 times. Do not keep one duration for every distance.
- **Entrances and exits**: an entrance is 30-50% longer than the matching exit.

## One personality, everywhere

Use the same personality for every animation and state of a piece: the hover, the pop of a
reward, the idle blink and the exit all come from the same column. Mixing two personalities is
how motion starts to feel random. The one exception is the bold moment of the direction, which
may push the same personality further (a bigger overshoot, a longer hold), never switch to
another.
