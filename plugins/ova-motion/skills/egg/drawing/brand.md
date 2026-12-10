# Drawing: the brand memory (BRAND.md)

A product's look and motion should not be guessed again for every project. `BRAND.md` keeps
what was decided: a short file beside the project (or in a folder above it, so every project of
the product shares it). `egg_inspect { section: "brand" }` reads it through the MCP server.

## At the start

Read it first (`section: "brand"`). When there is one, it wins over your defaults: palette,
outline, light, motion personality, words to use and avoid. Say in one line that you follow it.

When there is none and the work is for a product (an app, a course, a brand), ask at most three
questions, about the product, never about taste:

1. What is it and who is it for (age, setting)?
2. Three words for how it should feel?
3. Anything it must match (a logo, an app screen, colours already in use)?

Then make the direction yourself (`drawing/direction`) and show it. For a one-off drawing ask
nothing; there is no brand to remember.

## When to write it

Write or update `BRAND.md` with your file tools when the user settles a direction ("yes, this
one", "keep this style"), not before. Keep it under a page:

```markdown
# Brand: <product>

## Product
<one line: what it is, for whom>
Feel: <three words>

## Look
Palette: <named colours with hex: ink, base, accent, warm, cool, background>
Outline: <none | colour and width at 1x>; corners <radius>; light from <direction>
Style: <style from drawing/illustrate or drawing/styles>
Type: <font, weights, sizes>

## Motion
Personality: <from motion/personality> - curve <name>, durations <fast/base/slow>, overshoot <n>
Entrances <how>; exits <how>; idle <how>

## Avoid
<looks and moves the user turned down, each with what to do instead>

## Cast
<characters: name, proportions, signature parts, the contract a game drives>
```

Append to "Avoid" whenever the user rejects something; that list is the most useful part. Never
put secrets, accounts or personal data in it.
