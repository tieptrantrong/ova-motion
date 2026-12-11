# Recipe: a set of line icons

Four icons that belong together: the line icon rules from `drawing/styles` (24 x 24 grid, 2 px
round strokes, 1 px margin, radius 2), drawn at 48 px (so 4 px strokes) in a row, each icon its
own named group, 24 px apart.

```egg-call
{ "tool": "egg_import_svg", "args": { "x": 40, "y": 40, "name": "Icons", "svg": "<svg xmlns='http://www.w3.org/2000/svg' width='264' height='48' viewBox='0 0 132 24' fill='none' stroke='#0f172a' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><g id='Home'><path d='M3 10.5 12 3l9 7.5'/><path d='M5 9v11a1 1 0 0 0 1 1h4v-6h4v6h4a1 1 0 0 0 1-1V9'/></g><g id='Search' transform='translate(36 0)'><circle cx='11' cy='11' r='7'/><path d='m20 20-4-4'/></g><g id='Bell' transform='translate(72 0)'><path d='M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9'/><path d='M10 21a2 2 0 0 0 4 0'/></g><g id='Heart' transform='translate(108 0)'><path d='M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 12 5a5.5 5.5 0 0 0-10 3.5c0 2.3 1.5 4 3 5.5l7 7z'/></g></svg>" } }
```

Size each icon to its keyline (`drawing/styles`): Search is round, so its circle spans most of
the 20 px circle; Home and Bell are tall and wide shapes kept inside 20 x 20; nothing touches the
1 px margin. Where Home's roof meets its walls the corner is rounded, not a sharp spike.

To add an icon to an existing set, read the set's stroke and size with `egg_inspect`
`section: "style"` and draw the new one on the same grid. Check the set together: `egg_render`
`node` on `Icons` at `width` 132 (24 px each) and look whether one icon reads darker, lighter or
bigger than the others; then fix that icon, not the rest.
