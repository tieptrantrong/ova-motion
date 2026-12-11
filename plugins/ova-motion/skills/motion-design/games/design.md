# Games: design, feel and done

How to make a small 2D game that is fun to play (arcade, platformer, runner, catcher, puzzle,
quiz, clicker), in any look; `drawing/pixel-art` for the 8-bit one, `games/scripting` for the
code, `recipes/pixel-game` for a whole game that plays. Numbers adapted from
awesome-gamedev-agent-skills (Apache-2.0) and awesome-copilot's game-engine skill (MIT).

## 1. One sentence, one verb

- Write the game as "you [verb] to [goal] while [constraint]" (you jump to pass blocks while
  they speed up). If it does not fit one sentence it is too big.
- Build the loop first, in plain shapes: start, play, win or lose, restart. Art comes after the
  verb feels right; juice multiplies fun but cannot make it.
- Cut by default: a feature the loop works without is a stretch goal; one a player would not
  miss is cut.

## 2. How it is built here

| Part | Where | Holds |
|---|---|---|
| Rules | a node script (`egg_add_script`) | positions, speeds, timers, score, spawns, hits, the round's state |
| State shown | view model properties the script writes | `score`, `lives`, `hero_y`, `over`; bindings show them |
| Input | state machine inputs set by listeners (`key-down:space`, `down`, `up`) | the script reads them each step |
| Screens | the state machine (title, play, paused, game over) or one `screen` number the script writes | what is on screen, transitions with eases |
| Look | drawn shapes and groups (`drawing/*`), moving things the script draws | |

One owner of the truth: the script. The scene only shows what the view model says.

## 3. Feel (juice), in numbers

Fire feedback from events (hit, landed, pickup, died), never every frame, in three sizes:

| Size | Shake | Hit-stop | Particles | Also |
|---|---|---|---|---|
| small | 0.1–0.2 | none | 0–4 | a tick |
| medium | 0.3–0.5 | 0.04–0.06 s | 6–12 | a flash |
| large | 0.7–1.0 | 0.10–0.15 s | 20–40 | flash, number pop |

- Shake: add to a trauma value 0..1, shake by trauma^2, decay about 1.2 a second; at most
  12 px across, 8 px up and down; from summed sines, not new random offsets each frame; shake a
  camera group, never the bodies.
- Hit-stop: slow the step to about 5% for its length, one per impact, input still buffered.
- Squash on landing (1.3, 0.7) back to 1 in 0.18 s with an overshoot (`motion/physics`).
- At most 3 bright flashes a second; offer less shake for those who need it.

## 4. Movement and jumps

Choose the jump by height `h` and time to the top `t`, then derive: gravity `g = 2h / t^2`,
launch speed `v0 = 2h / t`. Starting values (tiles of 16 px):

| Knob | Start | Range |
|---|---|---|
| Jump height | 3.5 tiles | 2–5 |
| Time to the top | 0.35 s | 0.25–0.45 |
| Fall gravity | 1.8 x rising | 1.3–2.5 |
| Short hop on release | speed x 0.5 | 0.4–0.6 |
| Top fall speed | 18–25 tiles/s | |
| Reach full run speed | 0.05–0.1 s | |
| Air control | 0.65 x ground | 0.5–1.0 |
| Coyote time (jump just after leaving a ledge) | 0.1 s | |
| Jump buffer (press just before landing) | 0.12 s | 0.1–0.2 |

Move by speed x time, step at a fixed rate (`games/scripting`), normalise diagonal moves (or
they go 1.4 x faster), keep a tick's move smaller than the thinnest wall.

## 5. Input

- Named actions (jump, left, fire), each from several sources: arrows and WASD, space and a
  tap anywhere, never only a key on a phone.
- A press is an edge (down this step), movement is held. Clear buffered presses on death,
  pause and restart.
- Touch: big zones (half the screen) rather than small buttons over the play area; at least
  44 pt (60 for children).
- Say the controls for the device: "tap to jump" or "space to jump".

## 6. Levels and difficulty

- Teach, test, combine: meet a hazard first where it is safe, then where it matters, then
  with something known.
- Intensity rises in a saw tooth with a rest before each spike; never more than two hard beats
  in a row.
- Gaps on the main path about 0.7 of the measured jump reach; optional ones up to 0.95.
- Endless games: speed up slowly (a few % per point), keep a minimum gap the player can
  always clear, seed the random so a round can be replayed.
- Puzzles: the board as data, undo and restart from the start, every level checked
  solvable.

## 7. Look: the first frame sells it

A still of the play screen must already read as the game. Check it with `egg_render
{ played: true, time: 2 }` before calling it done.

- **The hero is big and clear**: 15–25% of the screen's height (a 32 px sprite on a 300 px
  screen, drawn at 4 px per pixel), the strongest contrast on screen, facing where it goes.
  A hero under 10% of the height reads as a speck.
- **The verb is visible**: the obstacle, gap, coin or enemy the player meets first is on
  screen in the first second, not after a long empty run.
- **Depth in layers**: sky or far backdrop (low contrast), a middle layer that scrolls slower
  (hills, buildings, clouds), the ground with detail (a top edge, tiles, tufts, stones), then
  the actors. A flat ground band and a flat sky is a placeholder, not a look.
- **One palette** for everything (`drawing/pixel-art` for 8-bit, `drawing/color` otherwise);
  the actors brighter and more saturated than the backdrop.
- **Motion everywhere small**: the backdrop drifts, the idle hero breathes or blinks, coins
  bob; a frozen screen looks broken.
- **The HUD's type matches the art**: add a font with `egg_add_font` (pixel looks:
  "Pixelify Sans", "Silkscreen", "Press Start 2P"; it says whether the font has Vietnamese
  letters, and "VT323" does) and set it with `egg_set_text font=`. Without one, text is Inter.
  Write the HUD in the player's language; a font without its letters shows gaps.

## 8. Screens and HUD

- Title (name, how to play, start), play, pause, game over (score, best, again). A press
  restarts without hunting for a button.
- HUD in the corners, inside a safe margin; score text at least 16 px; 4.5:1 contrast
  (`drawing/color`); never colour alone for meaning.
- Keep the best score in a view model property the app can save.

## 9. Done

- The loop runs start → play → lose → restart with no dead end (`egg_add_script` reports
  script errors; play it with `egg_play`).
- A fresh player gets the verb within 30 s without being told.
- The play screen passes the look checks of section 7 in a played render, not only the lints.
- The whole artboard passes `egg_lint_drawing` and `egg_validate`.
