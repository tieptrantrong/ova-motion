# Recipe: a constructed mascot

A sitting fox, front view, flat cel shading from the top left, built only from relations
(`drawing/construct`): every part comes from the anchors, the right side is mirrored, one light
shades everything, and every moving part has its pivot at its joint.

## Anchors

Drawn at 600 x 640 drawing units and shown at 270 x 288 through the `viewBox` (pivots and
lengths stay in drawing units):

```
axis x=300   head: a closed curve around (300,250), eye line y=244, eyes at axis -+52
neck (300,350)   body capsule (300,382) r74 -> (300,490) r104   ground y=584
ear base (226,180) r46 -> tip (188,68) r6   front leg (256,470) r24 -> (254,552) r26
tail root (370,540)
```

## Build

1. Back to front: ground shadow, tail (a closed `curve`, white tip `inside` it), body
   (`capsule` with `shade`, chest `inside` it), front legs (`capsule` with a dark sock
   `inside`, `mirror="x"`), then the head group: ears (`mirror="x"`, inner ear and dark tip
   `inside`), the skull (closed `curve`, white mask `inside`), the face.
2. `light="-14,-14"` once on the `<svg>`; one outline colour and width everywhere.
3. `pivot` on `Fox` (between the feet), `Head` (the neck), `Tail` (its root), `EarL` (its base,
   mirrored for `EarR`), `EyeL` (its centre, for blinks).
4. Animate by the named parts: here the head tilts at the neck and the tail swings at its root.

```egg-call
{"tool": "egg_apply", "args": {"steps": [{"tool": "egg_import_svg", "args": {"x": 65, "y": 6, "name": "Fox", "svg": "<svg width='270' height='288' viewBox='0 0 600 640' light='-14,-14'><ellipse id='Ground' cx='320' cy='586' rx='190' ry='20' fill='#b5d6bf'/><g id='Fox' pivot='300,584'><g id='Tail' pivot='370,540'><curve id='TailFur' closed='true' points='350,560 450,566 525,505 540,420 505,352 470,372 476,450 432,506 370,522' fill='#f08a3c' shade='#cf6a24' stroke='#3b2418' stroke-width='5'/><circle inside='TailFur' id='TailTip' cx='512' cy='372' r='52' fill='#fff7ee'/></g><capsule id='Body' x1='300' y1='382' r1='74' x2='300' y2='490' r2='104' fill='#f08a3c' shade='#cf6a24' stroke='#3b2418' stroke-width='5' pivot='300,594'/><curve inside='Body' id='Chest' closed='true' points='236,352 300,378 364,352 356,452 300,506 244,452' fill='#fff7ee'/><g id='LegL' mirror='x' pivot='256,470'><capsule id='LegLFur' x1='256' y1='470' r1='24' x2='254' y2='552' r2='26' fill='#f08a3c' shade='#cf6a24' light='-8,-8' stroke='#3b2418' stroke-width='5'/><rect inside='LegLFur' id='SockL' x='220' y='524' width='70' height='70' fill='#5b3426'/><path id='ToesL' d='M246 562 L246 574 M262 562 L262 574' stroke='#a87a62' stroke-width='3.5' stroke-linecap='round' fill='none'/></g><g id='Head' pivot='300,350'><g id='EarL' mirror='x' pivot='226,180'><capsule id='EarLFur' x1='226' y1='180' r1='46' x2='188' y2='68' r2='6' fill='#f08a3c' shade='#cf6a24' stroke='#3b2418' stroke-width='5'/><capsule inside='EarLFur' id='EarLInner' x1='228' y1='188' r1='26' x2='198' y2='100' r2='4' fill='#fff7ee'/><capsule inside='EarLFur' id='EarLTip' x1='196' y1='96' r1='18' x2='184' y2='56' r2='18' fill='#5b3426'/></g><curve id='Skull' closed='true' points='300,150 392,170 432,238 420,292 360,334 300,346 240,334 180,292 168,238 208,170' fill='#f08a3c' shade='#cf6a24' stroke='#3b2418' stroke-width='5'/><curve inside='Skull' id='Mask' closed='true' points='160,262 214,292 262,300 300,282 338,300 386,292 440,262 450,380 150,380' fill='#fff7ee'/><g id='Face'><g id='EyeL' mirror='x' pivot='248,244'><ellipse cx='248' cy='244' rx='14' ry='18' fill='#2a1d1a'/><circle cx='244' cy='236' r='5.5' fill='#ffffff'/><circle cx='253' cy='251' r='2.4' fill='#ffffff'/></g><arc id='BrowL' cx='244' cy='226' r='20' start='225' end='300' stroke='#3b2418' stroke-width='4' stroke-linecap='round' mirror='x'/><ellipse id='Nose' cx='300' cy='296' rx='13' ry='9' fill='#2a1d1a'/><path id='Philtrum' d='M300 305 L300 312' stroke='#3b2418' stroke-width='4' stroke-linecap='round' fill='none'/><arc id='MouthL' cx='290' cy='312' r='10' start='0' end='180' stroke='#3b2418' stroke-width='4' stroke-linecap='round' mirror='x'/></g></g></g></svg>"}}, {"tool": "egg_add_animation", "args": {"name": "Idle", "seconds": 3, "loop": "loop"}}, {"tool": "egg_add_key", "args": {"animation": "Idle", "id": "$1.Head", "property": "rotation", "time": 0, "value": 0, "ease": "ease"}}, {"tool": "egg_add_key", "args": {"animation": "Idle", "id": "$1.Head", "property": "rotation", "time": 1.5, "value": -5, "ease": "ease"}}, {"tool": "egg_add_key", "args": {"animation": "Idle", "id": "$1.Head", "property": "rotation", "time": 3, "value": 0, "ease": "ease"}}, {"tool": "egg_add_key", "args": {"animation": "Idle", "id": "$1.Tail", "property": "rotation", "time": 0, "value": 0, "ease": "ease"}}, {"tool": "egg_add_key", "args": {"animation": "Idle", "id": "$1.Tail", "property": "rotation", "time": 1.5, "value": 10, "ease": "ease"}}, {"tool": "egg_add_key", "args": {"animation": "Idle", "id": "$1.Tail", "property": "rotation", "time": 3, "value": 0, "ease": "ease"}}]}}
```

## Variations

- Another animal: keep the anchors, change the signature shapes (cat: shorter ears with a
  pink inside and whiskers from the head's edge; bear: round ears as circles; bunny: tall
  capsule ears).
- Another pose: move one anchor (a raised paw is the leg capsule's end moved up) and let the
  capsule follow; do not redraw the part.
- Another style: drop `shade` for flat, drop the stroke for outline-free, or add a second,
  lighter `shade` part for a highlight.
