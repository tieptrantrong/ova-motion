---
name: motion-design
description: Draw and animate interactive vector graphics with Ova Motion (an editor and runtime like Rive): animated UI for apps and sites (buttons with hover and press, like and reaction buttons, toggles, sliders, tab bars, loading spinners, progress bars, animated icons, logo animations, empty states), characters and mascots that move, blink or follow the pointer (bones, expressions), illustrations, scenes and small games, turning an SVG or a logo into an animation (strokes that draw themselves on, bounces, morphs), with state machines, data binding and export to GIF, video, HTML5 or the app runtimes. Use for any request to make, animate, check or export such an animation or interactive graphic, even when Ova Motion, Rive or a file is not named, and whenever a task makes, opens or checks an .eggproj or .egg file (readable text, smooth motion, lint). Not for a plain CSS or code-only transition the user asks to write by hand, charts, or photo editing.
---

# Motion design

egg makes interactive vector animations: an **artboard** holds a tree of **shapes**,
**animations** key their properties over time, and **state machines** pick which animation plays
from **inputs** the app or the pointer sets. A **view model** carries data the app binds to shapes.
The editor saves `.eggproj` projects; apps play the baked `.egg` file.

You change the artboard only through the `egg_*` tools (an MCP client may prefix their names).
Every call takes `"project"` (a cloud project id, `egg_list_projects`) on the cloud server, or
`"file"` (an `.eggproj` path) on the local one (`egg mcp`); script functions take neither.

## How to work

1. **Look first**: `egg_inspect` (`section` or `node` narrow it). Ids look
   like `12@345`; names are for people. Most tools take a state, animation, machine, input or
   component by name or id; shapes always by id.
2. **Change in batches**: for more than a few changes write a script for `egg_run_script`
   (`reference/scripting`): every tool is `egg.<name>{...}` in Luau, with loops and arithmetic,
   all or nothing, `dry_run` to try it first. `egg_search_api` looks functions up. `egg_apply` also
   batches calls (`"$N"` is what step N returned).
3. **Check**: `egg_validate` after building or changing a state machine; `egg_render` to look at the
   result (`time` and `animation` for a moment; `filmstrip: true` for a strip of frames, with
   `machine` and `steps` for a state machine); `egg_lint_drawing` and `egg_lint_motion` to measure.
4. **Answer** in a sentence or two: what you changed, and anything you could not do. Done only
   after a fresh render and the lints, every error fixed and any warning explained. A reviewer
   agent (`motion-reviewer`), where there is one, gives a second opinion on bigger work.

## Drawing

For any request to draw (icons, illustrations, characters, scenes, logos, UI), follow
`drawing/process`: brief, block in big shapes, look (`egg_render`, `egg_lint_drawing`), fix,
detail, look again. Write SVG and `egg_import_svg` it for anything with many parts; give every
moving part a named group so it can be animated. Characters and anything symmetric or shaded
are **constructed** (`drawing/construct`): anchors first, then parts placed by relation
(capsules, mirrors, one light, pivots at the joints), never by guessed points. Figures start
from a pose, not ovals (`drawing/figure`). Scenes must be physically possible
(`drawing/physical`): give each object a `physics` relation (on, stand, float, in, hang, touch,
fly) and the lints check it.

For anything new and larger than an icon, write a **direction** first (`drawing/direction`),
and check it is not the picture every similar request would get. Avoid the generated-looking
defaults in `drawing/defaults-to-avoid` and `motion/defaults-to-avoid` unless asked for.

For motion that should look designed (intros, explainers, reveals, onboarding), write the thesis,
cast and timeline, then the beats, with the moves of `motion/choreography` and the numbers of one
`motion/personality`. Weight moves by `motion/physics`. Look at motion as frames, not one still,
before calling it done.

Games: rules in a node script (`egg_add_script`), state in the view model, input from listeners
(`games/design`, `games/scripting`, `recipes/pixel-game`); 8-bit art with `drawing/pixel-art`.
Stories: plan in text first (`stories/craft`), then build (`stories/build`).

## Ground rules

- Coordinates are pixels; `x`, `y` are a shape's top-left in its parent's space; y grows down.
- Rotation is in degrees; rotation and scale turn around the shape's centre.
- Times are seconds. Colours are `#rrggbb` or `#rrggbbaa`.
- A state machine with no states, or a transition with no condition, is almost always a mistake.
- Do not delete what you were not asked to change. When unsure, ask rather than guess.

## Topics

Read the one you need with `egg_guide` (`topic` as below; without a topic it lists them).

| Topic | When |
|---|---|
| `concepts/shapes` | shapes, paths, groups and frames, fills, strokes, effects, masks, text |
| `concepts/animation` | animations, keys, easing, loops, events |
| `concepts/state-machines` | inputs, states, transitions, layers, listeners, how a step runs |
| `concepts/data` | view model properties, bindings, lists, repeaters |
| `concepts/components` | reusable components, instances and their inputs |
| `concepts/layout` | auto layout (row, column, grid), pins for resizing frames |
| `concepts/rigging` | bones, skinning, IK, constraints |
| `drawing/process` | how to draw anything: brief, block in, look, fix, detail |
| `drawing/brief` | a request into a brief, when to ask, options, matching what exists |
| `drawing/svg-markup` | writing SVG for egg_import_svg: what comes in, ids, structure |
| `drawing/construct` | precise symmetric drawings: anchors, capsules, mirror, cel shading, pivots |
| `drawing/physical` | what holds each part up (`physics`), wind, light, scale, depth |
| `drawing/figure` | people and animals with depth: pose, weight, 3/4 view, tapered limbs, hands |
| `drawing/pixel-art` | 8-bit: grid, palettes, `art.pixels`, frames |
| `stories/craft` | premise, beats, characters, pages, choices, words |
| `stories/build` | pages, page animations, a page-turning machine |
| `games/design` | a small game: loop, feel, jumps, input, levels, screens, done |
| `games/scripting` | node scripts for game rules: step, input, draw, hits, tile maps |
| `drawing/composition` | space, focus, balance, proportions, depth |
| `drawing/color` | palettes, value, cel shading, matching the artboard |
| `drawing/styles` | icons, flat, glossy UI, isometric, logos, emblems, emoji, scenes |
| `drawing/construction` | faces, animals, plants, buildings, UI from simple shapes |
| `drawing/animation-ready` | groups, pivots, faces, strokes and layers that animate well |
| `drawing/direction` | world, palette, shape, light, motion, chosen before building |
| `drawing/defaults-to-avoid` | generated-looking drawing defaults |
| `drawing/critique` | how to look at your drawing and the checklist |
| `drawing/brand` | BRAND.md: the product's look and motion kept across projects |
| `drawing/illustrate` | mascots, rigs and scenes: a style, `art` pieces, the QA board |
| `drawing/house-style` | style kits and the character contract every cast member keeps |
| `motion/choreography` | designed motion: thesis, cast, timeline, beats, named moves |
| `motion/personality` | playful, cozy, calm, premium, energetic as numbers |
| `motion/physics` | gravity, jumps, squash, weight, springs, floating, arcs, walks in numbers |
| `motion/defaults-to-avoid` | generated-looking motion defaults |
| `recipes/...` | worked examples: `recipes/hover-button`, `recipes/toggle-switch`, `recipes/loading-spinner`, `recipes/list-of-cards`, `recipes/bone-arm`, `recipes/icon-set`, `recipes/flat-character`, `recipes/scene-layers`, `recipes/logo-mark`, `recipes/mascot`, `recipes/ovling`, `recipes/pixel-game`, `recipes/picture-book`, `recipes/learning-game`, `recipes/ui-card`, `recipes/value-widget`, `recipes/selection-controls`, `recipes/reaction-button`, `recipes/expression-face`, `recipes/avatar-builder`, `recipes/empty-state`, `recipes/pointer-follow`, `recipes/glass-card` |
| `reference/tools` | every tool in one table |
| `reference/pitfalls` | mistakes that look fine but do not work |
| `reference/scripting` | egg_run_script: many changes in one Luau script, results, dry runs, patterns |
