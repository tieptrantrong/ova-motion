# Recipe: an interactive picture book (tap to turn, one choice)

A five-page story a child taps through: two pages that turn on a tap, a page with a choice of
two buttons, two endings, and "again" back to the start. It shows how every story here is built
(`stories/craft`, `stories/build`):

- **one group per page** (`Page1`, `Page2`, `Choice`, `EndSlide`, `EndBuild`), each with its
  picture and its words; only the first is visible at rest, so the pages do not cover each
  other in the editor or the lint;
- **one animation per page** that shows that page and hides the others, then brings its picture
  and words in (the page-turn beat);
- **a state machine `Story`** with a state per page and triggers `next`, `slide`, `build`,
  `again`; listeners on the page and on the buttons fire them; transitions cross-fade 0.25 s.

The artboard is 400 x 300.

```egg-luau
local pages = {
  -- Each page a new picture: Pip stands somewhere else on the hill, the hill changes colour.
  {name="Page1", sky="#bfe3ff", ground="#7cc36b", pip={150, 120}, text="Pip the fox had never seen snow."},
  {name="Page2", sky="#dbe7f3", ground="#f4f8fb", pip={270, 130}, text="One morning, the hill was white."},
  {name="Choice", sky="#dbe7f3", ground="#f4f8fb", pip={60, 130}, text="Slide down, or build a snow fox?"},
  {name="EndSlide", sky="#cfe0f0", ground="#f4f8fb", pip={280, 140}, text="Whoosh! All the way to the pond."},
  {name="EndBuild", sky="#e6eef7", ground="#f4f8fb", pip={40, 140}, text="A snow fox, with Pip's own smile."},
}
local ids = {}
for i, p in ipairs(pages) do
  local g = egg.add_shape{kind="group", x=0, y=0, width=400, height=300, name=p.name}
  ids[p.name] = g
  -- Only the first page shows at rest; each page's animation shows its own.
  if i > 1 then egg.set{id=g, property="opacity", value=0} end
  egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill=p.sky, name=p.name .. "Sky", parent=g}
  art.place{x=0, y=190, width=400, height=110, name=p.name .. "Hill", parent=g,
    "<path id='" .. p.name .. "Ground' d='M0 40 C120 0 280 0 400 30 L400 110 L0 110 Z' fill='" .. p.ground .. "'/>"}
  -- Pip: a round fox, standing on the hill.
  art.place{x=p.pip[1], y=p.pip[2], width=100, height=96, name=p.name .. "Pip", parent=g,
    art.group{id="Pip", physics="stand " .. p.name .. "Ground",
      art.shadow{id="Shadow", cx=50, cy=92, rx=30},
      art.capsule{id="EarL", x1=30, y1=30, r1=10, x2=24, y2=8, r2=3, color="#e8742f", stroke=false},
      art.capsule{id="EarR", x1=70, y1=30, r1=10, x2=76, y2=8, r2=3, color="#e8742f", stroke=false},
      art.sphere{id="Body", cx=50, cy=56, r=36, color="#f08a3c", stroke=false},
      art.eye{id="EyeL", cx=38, cy=50, r=7, look={0.2, 0}, stroke=false},
      art.eye{id="EyeR", cx=62, cy=50, r=7, look={0.2, 0}, stroke=false},
    }}
  local w = egg.add_shape{kind="text", x=20, y=18, width=360, height=30, text=p.text, fill="#1f2a44", name=p.name .. "Words", parent=g}
  egg.set_text{id=w, size=22, align="center", auto="height"}
  ids[p.name .. "Words"] = w
end

-- Buttons on the choice page; "again" on both endings.
local function button(page, name, x, label)
  local b = egg.add_shape{kind="group", x=x, y=236, width=120, height=44, name=name, parent=ids[page]}
  egg.add_shape{kind="rect", x=0, y=0, width=120, height=44, fill="#1f2a44", name=name .. "Plate", parent=b}
  egg.add_shape{kind="text", x=12, y=10, width=96, height=24, text=label, fill="#ffffff", name=name .. "Label", parent=b}
  return b
end
local slide = button("Choice", "SlideButton", 60, "Slide")
local build = button("Choice", "BuildButton", 220, "Build")
local againA = button("EndSlide", "AgainSlideButton", 140, "Again")
local againB = button("EndBuild", "AgainBuildButton", 140, "Again")

-- One animation per page: that page shown, the others hidden, then its words fade in.
for _, p in ipairs(pages) do
  egg.add_animation{name=p.name, seconds=1.2, loop="oneshot"}
  for _, q in ipairs(pages) do
    egg.add_key{animation=p.name, id=ids[q.name], property="opacity", time=0, value=(q.name == p.name) and 1 or 0, ease="hold"}
  end
  -- The picture first, then the words.
  local w = ids[p.name .. "Words"]
  egg.add_key{animation=p.name, id=w, property="opacity", time=0, value=0, ease="hold"}
  egg.add_key{animation=p.name, id=w, property="opacity", time=0.3, value=0, ease="ease_out"}
  egg.add_key{animation=p.name, id=w, property="opacity", time=0.7, value=1, ease="ease_out"}
end

-- The machine: a state per page, triggers to move between them.
local names = {}
for _, p in ipairs(pages) do table.insert(names, p.name) end
egg.add_state_machine{name="Story", states=names}
for _, t in ipairs({"next", "slide", "build", "again"}) do
  egg.add_input{machine="Story", name=t, kind="trigger"}
end
for _, t in ipairs({{"Page1", "Page2", "next"}, {"Page2", "Choice", "next"}, {"Choice", "EndSlide", "slide"},
    {"Choice", "EndBuild", "build"}, {"EndSlide", "Page1", "again"}, {"EndBuild", "Page1", "again"}}) do
  egg.add_transition{machine="Story", from=t[1], to=t[2], input=t[3], seconds=0.25}
end
-- A tap anywhere on a page turns it; the buttons choose.
egg.add_listener{machine="Story", id=ids.Page1, event="click", input="next"}
egg.add_listener{machine="Story", id=ids.Page2, event="click", input="next"}
egg.add_listener{machine="Story", id=slide, event="click", input="slide"}
egg.add_listener{machine="Story", id=build, event="click", input="build"}
egg.add_listener{machine="Story", id=againA, event="click", input="again"}
egg.add_listener{machine="Story", id=againB, event="click", input="again"}
```

A test reads it through: two taps, a choice, the ending, again.

## Grow it

- **Narration**: one clip per page, started by the page's animation; the turn waits for a tap
  (`stories/build`).
- **The page turn as a reveal**: end a page on a question or a door; the next page answers it
  (`stories/craft`).
- **More choices**: keep the branch-and-bottleneck shape (`stories/build`): branches meet again
  so the story stays short to draw.
