# Drawing: SVG for egg

Models know SVG well, so write SVG for anything with more than a handful of shapes and import it
with `egg_import_svg`. The import makes egg shapes you can then edit and animate.

## What comes in

- `<path>`, `<rect>`, `<circle>`, `<ellipse>`, `<line>`, `<polyline>`, `<polygon>`, nested `<g>`
  with `transform`, `opacity`.
- Fills and strokes: colours, `linearGradient`, `radialGradient` (no focal point), stroke
  width, caps, joins, dashes, gradient strokes, `fill-rule="evenodd"`.
- `clipPath` (becomes a mask shape), drop shadow and blur filters, blend modes on groups.
- `<text>`: becomes an egg text shape (font family, size, weight, italic, colour,
  `text-anchor`). Text on a path or per-letter positions are simplified.
- **`id` becomes the layer name.** The import answers `name=id` for every named part.

Dropped (and reported): luminance masks, patterns, other filters, embedded images.

**Construction markup** (`drawing/construct`) comes in too: `<capsule>`, `<curve>`, `<arc>`,
and the attributes `mirror`, `shade` / `light`, `inside`, `cut` and `pivot`. Use it for characters,
animals and anything symmetric or shaded: it places parts by relation, not by guessed points.

## How to write it

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <g id="Body"> ... </g>
  <g id="Head">
    <circle id="Face" cx="100" cy="70" r="40" fill="#f59e0b"/>
    <g id="Eyes"> <circle id="EyeL" .../> <circle id="EyeR" .../> </g>
    <path id="Mouth" d="..." fill="none" stroke="#7c2d12" stroke-width="3" stroke-linecap="round"/>
  </g>
</svg>
```

- Same size as on the artboard (`width`, `height` and `viewBox` equal), so numbers read the same.
- Whole numbers for coordinates (`M306 217Q339 183 372 197`): shorter, easier to check and to
  change, and no less exact at artboard size. Decimals only for small details (an eye, a hairline).
- Objects, then their parts: `<g id="Cup">` holds `CupBody`, `Tea` and `Handle`. A request that
  names a thing ("the tea", "the handle") then finds the shapes that draw it, and so does a key.
- Back to front: later elements are drawn on top. Background first.
- One `<g id>` per part that will move, with its pieces inside; ids in TitleCase, unique.
- Prefer primitives (`circle`, `ellipse`, `rect rx`, `polygon`) over long paths; keep paths
  short and close them (`Z`) when filled.
- Hex colours. A small palette (`drawing/color`).
- Materials as named gradients in `<defs>` (`Tea`, `Glass`, `Petal`), each used by every shape
  of that material (`fill="url(#Tea)"`). Glass and water: the same colour with `stop-opacity`
  falling from about .65 to .08, over the thing behind it.
- Things that repeat (candies, leaves, windows, rivets): one shape in `<defs>`, then a `<use>`
  per copy with its own `id` and `transform` (`translate`, `rotate`, `scale`). Each copy comes
  in as its own group, named by its `id`, so it can move on its own.
- Stroke widths and corner radii from the style (`drawing/styles`), the same everywhere.
- Arcs and smooth curves: cubic `C` / `S` with handles about 1/3 of the segment long; a circle
  quadrant is `C` with handles at 0.552 of the radius.

Example (it runs in the tests):

```egg-call
{ "tool": "egg_import_svg", "args": { "x": 100, "y": 50, "name": "Sun", "svg": "<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'><g id='Rays' stroke='#f59e0b' stroke-width='6' stroke-linecap='round'><line x1='60' y1='6' x2='60' y2='22'/><line x1='60' y1='98' x2='60' y2='114'/><line x1='6' y1='60' x2='22' y2='60'/><line x1='98' y1='60' x2='114' y2='60'/><line x1='22' y1='22' x2='33' y2='33'/><line x1='87' y1='87' x2='98' y2='98'/><line x1='22' y1='98' x2='33' y2='87'/><line x1='87' y1='33' x2='98' y2='22'/></g><circle id='Core' cx='60' cy='60' r='28' fill='#fbbf24'/><circle id='Shine' cx='50' cy='50' r='8' fill='#fde68a'/></svg>" } }
```

Materials and copies (it runs in the tests): a glass bowl that shows what is behind it, and two
candies from one shape.

```egg-call
{ "tool": "egg_import_svg", "args": { "x": 40, "y": 40, "name": "Candy", "svg": "<svg xmlns='http://www.w3.org/2000/svg' width='200' height='120' viewBox='0 0 200 120'><defs><linearGradient id='Glass' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#cfe8ff' stop-opacity='.65'/><stop offset='1' stop-color='#cfe8ff' stop-opacity='.08'/></linearGradient><linearGradient id='Cherry' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#ff6b6b'/><stop offset='1' stop-color='#b3122e'/></linearGradient><ellipse id='Bean' cx='0' cy='0' rx='18' ry='11'/></defs><g id='Bowl'><path id='BowlGlass' d='M20 50Q100 140 180 50Z' fill='url(#Glass)' stroke='#8e9ca8' stroke-width='3'/></g><g id='Candies'><use id='Candy1' href='#Bean' transform='translate(80 60) rotate(-30)' fill='url(#Cherry)'/><use id='Candy2' href='#Bean' transform='translate(120 64) rotate(20) scale(.85)' fill='url(#Cherry)'/></g></svg>" } }
```
