# Motion: moves to avoid unless asked

Motion that looks generated is motion where every element does the same thing in the same way.
These are the defaults models reach for. Each is fine once, on purpose; repeated everywhere it
is noise. Use the alternative unless the brief asks for the default.

## The list

| Default move | Do this instead |
|---|---|
| **Fade up on everything**: each part fades in while rising 10-20 px | Give each part a move that fits its role (`motion/choreography`): the lead gets the one designed entrance, support parts a short fade or nothing, static parts are just there |
| **Even stagger**: a row where every item starts the same 0.1 s after the last | Vary the gap by importance (the first two close together, the rest quicker) and keep the whole stagger under 0.5 s |
| **Pop from nothing**: `scale_x`/`scale_y` from 0 | Start at 0.9-0.95 with `opacity` 0; things never appear from a point in real life. A true pop from 0 only for bubbles, sparks and particles |
| **Linear travel**: `linear` keys on something that moves from A to B | `ease_out` for things arriving, `ease_in` for things leaving, `ease` for things moving within the frame. `linear` only for constant motion that loops (a wheel, a conveyor, a spinner) |
| **Spring on everything** | `spring` only on landings and pops of light, playful things; never on things that travel far, on colour, or on opacity |
| **Idle breathing**: a slow scale 1 → 1.03 → 1 loop on every resting character or button | A hold with life in one place: a blink every 3-6 s at irregular times, an ear twitch, a tail that settles. Resting UI stays still |
| **Drifting title**: a heading that keeps moving or scaling after it lands | Land, then hold perfectly still; move it again only when it leaves or something happens to it |
| **Everything at once**: all parts enter in the same 0.3 s | Beats (`motion/choreography`): one idea at a time; never more than a third of the parts moving at the same moment |
| **Exit = entrance in reverse** | Exits are shorter (60-70% of the entrance), happen together, and use `ease_in`; nobody wants to watch things leave |
| **Bounce on every hover** | Hover and press are seen hundreds of times: make them fast (0.1-0.15 s) and small (a colour shift, scale 1.02-1.04) or leave them still |
| **Wiggle for attention**: shaking a button or icon to say "look here" | One indicate move (`motion/choreography`) when something actually changed, then stop |
| **Camera float**: the whole scene slowly drifting or zooming for no reason | A still frame; move the camera (the scene group) only to follow the subject or to reveal something |

## Checking yourself

After you key a piece, list its moves in one line ("logo: pop, title: fade up, tagline: fade
up, button: fade up") before rendering. If one move covers most of the list, or a row of the
table shows up that the brief did not ask for, change it before looking at frames.
`egg_lint_motion` catches the measurable ones (linear easing, growing from 0, everything at once,
dragging staggers, dead time).
