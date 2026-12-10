---
name: egg
description: Build and change Ova Motion animations (an interactive vector animation editor) with the egg tools: shapes and style, keyframe animations, interactive state machines, view model data binding, lists and repeaters, components, auto layout, bones and constraints. Use whenever a task touches an egg artboard or an .eggproj file.
---

# egg

egg makes interactive vector animations: an **artboard** holds a tree of **shapes**,
**animations** key their properties over time, and **state machines** pick which animation plays
from **inputs** the app or the pointer sets. A **view model** carries data the app binds to shapes.
The editor saves `.eggproj` projects; apps play the baked `.egg` file.

You change the artboard only through the `egg_*` tools. Through an MCP server the client adds a
prefix to their names (`mcp__ova-motion__egg_add_shape`). On the cloud server
(`https://app.ovamotion.com/mcp`, what the plugin connects to) every call takes `"project"`: a cloud
project id (`egg_list_projects`, `egg_new_project`); the changes show live in the web editor. On the
local server (`egg mcp`) every call takes `"file"`: the path of the `.eggproj`. Inside a script the
functions take neither.

## How to work

1. **Look first**: `egg_inspect` (narrow it with `section` or `node` on big artboards). Ids look
   like `12@345`; names are for people. Most tools take a state, animation, machine, input or
   component by name or id; shapes always by id.
2. **Change in batches**: for more than a few changes write a script for `egg_run_script`
   (`reference/scripting`): every tool is `egg.<name>{...}` in Luau, with loops and arithmetic,
   all or nothing, `dry_run` to try it first. `egg_search_api` looks functions up. `egg_apply` also
   runs many calls at once, and `"$N"` stands for what step N returned (the id it made). Either
   beats one call per round trip.
3. **Check**: `egg_validate` after building or changing a state machine; `egg_render` to look at the
   result (`time` and `animation` for a moment; `filmstrip: true` for a strip of frames, with
   `machine` and `steps` for a state machine); `egg_lint_drawing` and `egg_lint_motion` to measure.
4. **Answer** in a sentence or two: what you changed, and anything you could not do. Not done
   without proof: say you are done only after a fresh render and the lints, with every error
   fixed and any warning left explained. A reviewer agent (`egg-reviewer`), where there is one,
   gives a second opinion on bigger work.

## Drawing

For any request to draw (icons, illustrations, characters, scenes, logos, UI), follow
`drawing/process`: brief, block in big shapes, look (`egg_render`, `egg_lint_drawing`), fix,
detail, look again. Write SVG and `egg_import_svg` it for anything with many parts; give every
moving part a named group so it can be animated. Characters and anything symmetric or shaded
are **constructed** (`drawing/construct`): anchors first, then parts placed by relation
(capsules, mirrors, one light, pivots at the joints), never by guessed points.

For anything new and larger than an icon, write a **direction** first (`drawing/direction`):
the world, a named palette, shape language, light, a motion personality and the one bold place,
then check it is not the picture every similar request would get. Avoid the generated-looking
defaults in `drawing/defaults-to-avoid` and `motion/defaults-to-avoid` unless asked for.

For motion that should look designed (intros, explainers, reveals, onboarding), write the thesis,
cast and timeline, then the beats, with the moves of `motion/choreography` and the numbers of one
`motion/personality`. Look at motion as frames, not one still, before calling it done.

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
| `drawing/brief` | turning a request into a brief, when to ask, options, matching what exists |
| `drawing/svg-markup` | writing SVG for egg_import_svg: what comes in, ids, structure |
| `drawing/construct` | precise characters and symmetric drawings: anchors, capsules, mirror, cel shading, pivots |
| `drawing/composition` | space, focus, balance, proportions, depth |
| `drawing/color` | palettes, value, cel shading, matching the artboard |
| `drawing/styles` | rules for line icons, glyphs, flat, glossy UI, isometric, mascots, logos, scenes |
| `drawing/construction` | faces, characters, animals, plants, buildings, weather, UI pieces from simple shapes |
| `drawing/animation-ready` | groups, pivots, faces, strokes and layers that animate well |
| `drawing/direction` | the direction before building: world, named palette, shape, light, motion, the bold place; directions for open requests |
| `drawing/defaults-to-avoid` | generated-looking defaults (dark void, glow, centred, generic faces) and what to do instead |
| `drawing/critique` | how to look at your drawing and the checklist |
| `drawing/brand` | BRAND.md: the product's look and motion kept across projects; what to ask, when to write it |
| `drawing/illustrate` | mascots, rigs and illustrated scenes: pick a style, build with `art` pieces, judge on the QA board |
| `drawing/house-style` | style kits (palette, outline, light) and the character contract every cast member keeps |
| `motion/choreography` | motion that looks designed: thesis and cast, timeline, beats, named moves, character layers, interaction, continuity between states |
| `motion/personality` | playful, cozy, calm, premium, energetic as numbers: durations, eases, overshoot, stagger, follow-through |
| `motion/defaults-to-avoid` | generated-looking motion (fade up on everything, even stagger, pop from 0, idle breathing) and what to do instead |
| `recipes/hover-button` | a button that reacts to hover and press |
| `recipes/toggle-switch` | an on/off switch driven by a click |
| `recipes/loading-spinner` | a looping spinner with a trim-path arc |
| `recipes/list-of-cards` | cards drawn from a view model list |
| `recipes/bone-arm` | a two-bone arm that bends toward a target |
| `recipes/icon-set` | four matching line icons |
| `recipes/flat-character` | a flat character with named, pivoted parts |
| `recipes/scene-layers` | an outdoor scene in depth layers |
| `recipes/logo-mark` | a geometric logo mark with a wordmark |
| `recipes/mascot` | a constructed, cel-shaded mascot with mirrored parts and pivots at the joints |
| `recipes/ovling` | a cast character drawn to a style kit and rigged to the character contract |
| `recipes/learning-game` | a game for young children that takes lessons as JSON and reports each question and answer |
| `recipes/ui-card` | a profile card in the glossy UI style |
| `reference/tools` | every tool in one table |
| `reference/pitfalls` | mistakes that look fine but do not work |
| `reference/scripting` | egg_run_script: many changes in one Luau script, results, dry runs, patterns |
