# Drawing: pixel art and 8-bit looks

Pixel art is a grid and a small palette: every pixel is a choice. Drawn as vectors here, it
stays crisp at any size if every pixel is a whole square on a whole-pixel grid.

## The frame first

Lock these before drawing anything, and keep them for every asset:

- **Pixel size**: one art pixel = 2, 3 or 4 artboard px (whole numbers only); the artboard a
  whole multiple of the old screens: 256 x 240 (NES), 160 x 144 (Game Boy), 128 x 128 (PICO-8).
- **Sprite and tile sizes**: 8 x 8 or 16 x 16 for characters and tiles, 32 x 32 for a boss.
- **Palette**: a named one, never free colours. `art.palettes.pico8` (16 colours, keys 0-9 a-f),
  `art.palettes.gameboy` (4 greens, keys 0-3), or 4–16 colours of your own with clear roles
  (outline, shadow, base, light, accent).
- **Light**: from the top left; the lit side one step lighter, the far side one step darker.

## Draw with `art.pixels`

Write a sprite as rows of characters, one per pixel; `.` is see-through. Each colour becomes one
path of whole squares, so there are no seams.

```egg-luau
art.place{x=40, y=40, width=64, height=64, name="Coin",
  art.pixels{id="CoinSprite", size=8, palette="pico8", physics="fly", rows={
    "..0000..",
    ".09aa90.",
    "09a77a90",
    "09a7aa90",
    "09aaaa90",
    "099aa990",
    ".099990.",
    "..0000..",
  }}}
```

## Rules of the craft

- **Silhouette first**: fill it in one colour; at 1x it must read (a hero, a coin, a key).
- **Outline**: one dark colour (often not black: a dark of the base hue), 1 pixel; inside
  lines only where forms overlap.
- **No jaggies**: lines step evenly (1-1-1, 2-2-2, 1-2-1-2), never 1-3-1; curves change the
  step length smoothly (3-2-1-1).
- **No orphan pixels** (a single pixel of a colour with no neighbour of it) unless it is a
  highlight or an eye.
- **Shading**: 2–3 steps per material; hue shifts as it darkens (shadows cooler, lights warmer),
  never only black mixed in. Dithering (a checkerboard of two colours) for big gradients only.
- **No pillow shading** (dark all round the edge, light in the middle): shade from the light.
- **Colours per sprite**: 3 plus see-through for the NES look, 4 for Game Boy, up to 8 for 16-bit.
- **Text**: a pixel font added with `egg_add_font` ("Pixelify Sans", "Silkscreen", "Press Start 2P";
  "VT323" for Vietnamese) at a whole multiple of its pixel size, or letters drawn as pixels;
  keep the HUD on the same grid.

## Animation

- Frames, not tweens: walk 4–6 frames, idle 2–4, a jump 1 up + 1 down, a hit 2. Show one
  frame at a time with `hold` keys on `opacity` (each frame a group), at 8–12 frames a second.
- Moves step by whole art pixels: key `x`, `y` at whole pixel multiples with `hold`, or round in
  the script (`games/scripting`).
- Keep the feet on the same baseline in every frame; the sprite's box stays the same size.
- Squash in pixels: one row shorter and one column wider on landing.

## Check

`egg_render` at 1x and zoomed (`region`) on the sprite: whole squares, no seams, the palette
only (with a style kit, `egg_lint_drawing` names colours outside it), the silhouette reads.
