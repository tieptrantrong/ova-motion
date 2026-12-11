# Recipe: an 8-bit arcade game (Pixel Hop)

A small game that really plays: a pixel hero jumps over blocks that come faster and faster;
space or a tap jumps, the score counts the blocks passed, a hit ends the round and the next
press starts again. It shows the split every game here uses (`games/design`, `games/scripting`):

- **the rules in a node script** (`egg_add_script`): a fixed 60 Hz step, physics from a jump
  height and a time to apex, coyote time and a jump buffer, seeded spawns, AABB hits; it draws
  the blocks itself, snapped to whole pixels;
- **the state in the view model**: the script writes `hero_y`, `score` and `over`; bindings show
  them on the drawn scene;
- **the input through the state machine**: listeners set the number input `jump` on space and on
  a press, the script reads it;
- **the look from `art.pixels`** in the PICO-8 palette (`drawing/pixel-art`).

The artboard is 400 x 300; the ground's top is y = 240.

```egg-luau
-- What the rules write and the scene shows.
egg.add_property{name="hero_y", kind="number", default=208}
egg.add_property{name="score", kind="string", default="0"}
egg.add_property{name="over", kind="number", default=0}

-- The world: sky, a tiled ground, the hero (8 x 8 pixels, 4 px each).
local sky = egg.add_shape{kind="rect", x=0, y=0, width=400, height=240, fill="#1d2b53", name="Sky"}
local ground = {string.rep("b", 100), string.rep("3b", 50)}
for _ = 1, 13 do table.insert(ground, string.rep("4", 100)) end
art.place{x=0, y=240, width=400, height=60, name="Ground", art.pixels{id="Tiles", size=4, palette="pico8", rows=ground}}
local hero = art.place{x=60, y=208, width=32, height=32, name="Hero",
  art.pixels{id="HeroSprite", size=4, palette="pico8", physics="fly", rows={
    "..0000..",
    ".0cccc0.",
    "0cc7c7c0",
    "0cc0c0c0",
    "0cccccc0",
    "0cccccc0",
    ".0c00c0.",
    ".00..00.",
  }}}
egg.bind{property="hero_y", id=hero, target="y"}

-- The heads-up display.
local score = egg.add_shape{kind="text", x=12, y=10, width=120, height=24, text="0", fill="#fff1e8", name="Score"}
egg.bind{property="score", id=score, target="text"}
local over = egg.add_shape{kind="text", x=110, y=110, width=180, height=24, text="GAME OVER - JUMP", fill="#ffec27", name="GameOver"}
egg.bind{property="over", id=over, target="opacity"}

-- Input: space or a press sets `jump` to 1, letting go sets it back to 0.
egg.add_animation{name="Play", seconds=1, loop="loop"}
egg.add_state_machine{name="Game", states={"Play"}}
egg.add_input{machine="Game", name="jump", kind="number"}
for _, ev in ipairs({{"key-down:space", 1}, {"key-up:space", 0}, {"down", 1}, {"up", 0}}) do
  egg.add_listener{machine="Game", id=sky, event=ev[1], input="jump", value=ev[2]}
end

-- The rules.
egg.add_script{name="Rules", draws=40, source=[==[
local W, TOP, HERO_X, SIZE = 400, 240, 60, 32
local FLOOR = TOP - SIZE
local JUMP, APEX = 72, 0.34            -- jump height (px) and time to the top (s)
local G, V0 = 2 * JUMP / (APEX * APEX), 2 * JUMP / APEX
local STEP = 1 / 60

local function rnd(self)
  self.seed = (self.seed * 1103515245 + 12345) % 2147483648
  return self.seed / 2147483648
end

local function box(r, x, y, w, h, color)
  local p = Path.new()
  x, y = math.floor(x + 0.5), math.floor(y + 0.5)
  p:moveTo(Vector.xy(x, y)); p:lineTo(Vector.xy(x + w, y)); p:lineTo(Vector.xy(x + w, y + h)); p:lineTo(Vector.xy(x, y + h)); p:close()
  r:drawPath(p, Paint.with({ color = color, style = "fill" }))
end

return function()
  return {
    reset = function(self)
      self.seed, self.acc, self.y, self.vy = 3, 0, FLOOR, 0
      self.buffer, self.coyote, self.cut = 0, 0, false
      self.blocks, self.spawn, self.score, self.over = {}, 1.2, 0, false
    end,

    init = function(self)
      self:reset()
      self.held = false
    end,

    tick = function(self, dt)
      local held = (context:getNumber("jump") or 0) > 0
      local pressed = held and not self.held
      self.held = held
      if self.over then
        if pressed then self:reset() end
        return
      end
      -- Jump: buffered 0.12 s before landing, allowed 0.1 s after leaving the ground.
      if pressed then self.buffer = 0.12 end
      self.buffer = math.max(0, self.buffer - dt)
      self.coyote = if self.y >= FLOOR then 0.1 else math.max(0, self.coyote - dt)
      if self.buffer > 0 and self.coyote > 0 then
        self.vy, self.buffer, self.coyote, self.cut = -V0, 0, 0, false
      end
      -- Let go while rising: a shorter hop. Falling is 1.8 x heavier than rising.
      if self.vy < 0 and not held and not self.cut then
        self.vy, self.cut = self.vy * 0.5, true
      end
      self.vy = math.min(self.vy + (if self.vy > 0 then 1.8 * G else G) * dt, 900)
      self.y += self.vy * dt
      if self.y >= FLOOR then self.y, self.vy = FLOOR, 0 end
      -- Blocks come faster with the score; each one passed scores.
      local speed = 140 + self.score * 4
      self.spawn -= dt
      if self.spawn <= 0 then
        table.insert(self.blocks, { x = W, h = 16 + math.floor(rnd(self) * 3) * 8 })
        self.spawn = 0.8 + rnd(self) * 0.8
      end
      for i = #self.blocks, 1, -1 do
        local b = self.blocks[i]
        b.x -= speed * dt
        if b.x < -16 then
          table.remove(self.blocks, i)
          self.score += 1
        elseif HERO_X + 4 < b.x + 16 and b.x < HERO_X + SIZE - 4 and self.y + SIZE > TOP - b.h + 2 then
          self.over = true
        end
      end
    end,

    advance = function(self, seconds)
      self.acc = math.min(self.acc + seconds, STEP * 5)
      while self.acc >= STEP do
        self:tick(STEP)
        self.acc -= STEP
      end
      context:setNumber("hero_y", math.floor(self.y + 0.5))
      context:setString("score", tostring(self.score))
      context:setNumber("over", if self.over then 1 else 0)
      return true
    end,

    draw = function(self, r)
      for _, b in ipairs(self.blocks) do
        box(r, b.x, TOP - b.h, 16, b.h, Color.rgb(255, 0, 77))
        box(r, b.x, TOP - b.h, 16, 4, Color.rgb(255, 119, 168))
      end
    end,
  }
end
]==]}
```

Check it: `egg_render { played: true, time: 3 }` shows it running, and `egg_play` to try it; a
test plays it (jumps, scores, crashes, restarts).

## Variations

- **Other genres** keep the split and change the rules: a catcher (move on `pointerMove`), a
  shooter (bullets in a list in the script, drawn as boxes), a maze (a tile map as rows of
  characters in the script, `games/scripting`), a quiz (no script: the state machine and the
  view model, `recipes/learning-game`).
- **Game Boy look**: `palette="gameboy"`, colours `0`..`3`, and the script's colours from the
  same four greens.
- **Feel**: tune `JUMP`, `APEX`, the fall factor 1.8 and the spawn gap first; add hit-stop and
  a shake on the crash (`games/design`) only once the jump feels right.
