# Recipe: a responsive screen that reflows from phone to tablet

The home screen of a reading app, built once and shown on any screen: a header, three stat
cards and the book in progress. On a phone the cards stack; on a phone on its side and on a
tablet or desktop they sit in a row, the page gets more room around it, and the cards glide to
their new places when the screen changes. Nothing is placed by `x`, `y`: auto layouts place
everything, so it fits any width.

Start the project phone-sized (`egg_new_project` `width` 390, `height` 844): the base design is
the phone held upright, and breakpoints change what differs on other screens.

```egg-luau
local INK, MUTED, PAGE, CARD, ACCENT = "#1f2937", "#5b6472", "#f6f3ee", "#ffffff", "#2f6f5e"

-- The artboard is a column that fills the screen; fit "layout" (set by set_layout on the
-- artboard) makes the artboard take the screen's size, so everything below reflows. The page
-- colour is there before the layout, so it is pinned to every side and grows with the screen.
egg.add_shape{kind="rect", x=0, y=0, width=400, height=300, fill=PAGE, name="Page"}
egg.set_layout{id="artboard", kind="column", padding={20, 24, 20, 24}, gap=16, animate=0.3}

-- Header: the greeting takes the room left of the avatar (fill); the avatar keeps its size.
-- A frame that only places its children is see-through (fill "none"); a new frame is white.
local header = egg.add_shape{kind="frame", x=0, y=0, width=360, height=48, fill="none", name="Header"}
egg.set_layout{id=header, kind="row", gap=12, align={0, 0.5}, width="fill", height="hug"}
local hello = egg.add_shape{kind="text", x=0, y=0, width=200, height=30, text="Good morning, Mai", fill=INK, parent=header, name="Greeting"}
egg.set_text{id=hello, size=22, weight=700, auto="height"}
egg.set_layout_item{id=hello, width="fill"}
local avatar = egg.add_shape{kind="ellipse", x=0, y=0, width=44, height=44, fill="#e9b872", parent=header, name="Avatar"}

-- Three stat cards: a column on the phone, a row elsewhere (breakpoints below). Each card
-- shares the width equally (fill) and grows to fit its words (hug height).
local stats = egg.add_shape{kind="frame", x=0, y=0, width=360, height=240, fill="none", name="Stats"}
egg.set_layout{id=stats, kind="column", gap=12, width="fill", height="hug", animate=0.3}
local cards = {}
for i, s in ipairs({{"12", "days in a row"}, {"38", "books finished"}, {"4 h 20 min", "read this week"}}) do
  local card = egg.add_shape{kind="frame", x=0, y=0, width=360, height=72, fill=CARD, parent=stats, name="Stat" .. i}
  egg.set{id=card, property="radius", value=14}
  egg.set_layout{id=card, kind="column", gap=2, padding=16, width="fill", height="hug"}
  local n = egg.add_shape{kind="text", x=0, y=0, width=200, height=30, text=s[1], fill=ACCENT, parent=card, name="Value" .. i}
  egg.set_text{id=n, size=24, weight=700, auto="height"}
  egg.set_layout_item{id=n, width="fill"}
  local l = egg.add_shape{kind="text", x=0, y=0, width=200, height=20, text=s[2], fill=MUTED, parent=card, name="Label" .. i}
  egg.set_text{id=l, size=14, auto="height"}
  egg.set_layout_item{id=l, width="fill"}
  cards[i] = card
end

-- The book in progress: title, a progress bar that fills the card, and a button with a real
-- action ("Keep reading"), at least 44 points tall so a thumb can hit it.
local book = egg.add_shape{kind="frame", x=0, y=0, width=360, height=150, fill=CARD, name="Book"}
egg.set{id=book, property="radius", value=14}
egg.set_layout{id=book, kind="column", gap=10, padding=16, width="fill", height="hug"}
local title = egg.add_shape{kind="text", x=0, y=0, width=300, height=24, text="The Paper Boat, chapter 4 of 9", fill=INK, parent=book, name="BookTitle"}
egg.set_text{id=title, size=17, weight=600, auto="height"}
egg.set_layout_item{id=title, width="fill"}
local track = egg.add_shape{kind="frame", x=0, y=0, width=300, height=8, fill="#e6e1d8", parent=book, name="Track"}
egg.set{id=track, property="radius", value=4}
egg.set_layout{id=track, kind="row", width="fill"}
local done = egg.add_shape{kind="rect", x=0, y=0, width=130, height=8, fill=ACCENT, parent=track, name="Progress"}
egg.set{id=done, property="radius", value=4}
egg.set_layout_item{id=done, width="44%"}
local button = egg.add_shape{kind="frame", x=0, y=0, width=160, height=44, fill=ACCENT, parent=book, name="KeepReading"}
egg.set{id=button, property="radius", value=22}
egg.set_layout{id=button, kind="row", padding={20, 12, 20, 12}, align={0.5, 0.5}, width="hug"}
local go = egg.add_shape{kind="text", x=0, y=0, width=120, height=20, text="Keep reading", fill="#ffffff", parent=button, name="KeepReadingLabel"}
egg.set_text{id=go, size=15, weight=600}

-- Other screens. "default" adds Phone landscape (short side under 600, wider than tall) and
-- Tablet (short side 600 or more: tablets and desktops). Only what differs is set there.
egg.set_screens{fit="layout", breakpoints="default"}
for _, bp in ipairs({"Phone landscape", "Tablet"}) do
  egg.breakpoint_value{breakpoint=bp, id=stats, prop="layout.direction", value=0}
end
-- A tablet has room: more space around the page and between the parts, a bigger greeting.
for _, p in ipairs({{"layout.pad_left", 48}, {"layout.pad_right", 48}, {"layout.pad_top", 40}, {"layout.gap_y", 24}}) do
  egg.breakpoint_value{breakpoint="Tablet", id="artboard", prop=p[1], value=p[2]}
end
egg.breakpoint_value{breakpoint="Tablet", id=stats, prop="layout.gap_x", value=16}
-- A phone on its side is short: the book card would fall below the fold, so the cards get
-- tighter instead.
egg.breakpoint_value{breakpoint="Phone landscape", id="artboard", prop="layout.pad_top", value=12}
egg.breakpoint_value{breakpoint="Phone landscape", id="artboard", prop="layout.gap_y", value=10}

-- The button answers a press: it dips and springs back, and the app reads the trigger.
egg.add_animation{name="rest", seconds=0.2, loop="oneshot"}
egg.add_key{animation="rest", id=button, property="scale_x", time=0, value=1}
egg.add_animation{name="press", seconds=0.24, loop="oneshot"}
for _, prop in ipairs({"scale_x", "scale_y"}) do
  for _, k in ipairs({{0, 1}, {0.08, 0.94}, {0.24, 1}}) do
    egg.add_key{animation="press", id=button, property=prop, time=k[1], value=k[2], ease="ease_out"}
  end
end
egg.add_state_machine{name="Home", states={"rest", "press"}}
egg.add_input{machine="Home", name="keepReading", kind="trigger"}
egg.add_transition{machine="Home", from="any", to="press", input="keepReading"}
local back = egg.add_transition{machine="Home", from="press", to="rest"}
egg.edit_transition{machine="Home", transition=back, exit_time=1}
egg.add_listener{machine="Home", id=button, event="click", input="keepReading"}
```

Check it on every screen with one render: `egg_render` `screen: "all"` shows a phone, a phone on
its side, a tablet and a desktop side by side and names the breakpoint each one uses;
`screen: "tablet"` (or `[w, h]`) shows one. From a terminal: `egg render home.eggproj --screen
820x1180 -o tablet.png`.

## Notes

- **Phone first.** The base design is the phone held upright (390 x 844); breakpoints only hold
  what changes on bigger or sideways screens. A desktop is a Tablet too (short side 600 or more).
- **Layouts, not positions.** A frame's `egg_set_layout` places its children; `fill` shares the
  room, `hug` fits the content, percent sizes follow the parent. A child that flows has no `x`,
  `y` and no constraints. Use `egg_pin` only for what floats over the layout (a badge, a close
  button): `egg_set_layout_item` `absolute: true`, then pin it.
- **Text wraps, it never shrinks.** Text in a layout with `auto` `height` wraps at the width it
  gets; keep body text 14 points or more and labels 12 or more on every screen. A heading that
  must stay on one line on a phone is too long: say it shorter.
- **Thumb-sized targets.** Anything pressed is at least 44 x 44 points, with 8 or more between
  targets.
- **What changes per screen** (`egg_breakpoint_value`): `layout.direction` (a column becomes a
  row), `layout.wrap` (a row of chips wraps), gaps and padding (`layout.gap_x`, `layout.pad_left`
  ...), `layout.collapsed` 1 (a part hidden on that screen: a side panel on phones), fixed sizes.
  Change as little as needed; each value is one more thing to keep in step.
- **Motion when the screen changes**: `animate` on a layout (0.2 - 0.35 s) lets parts glide to
  their new places instead of jumping, when the window is resized or a phone turns.
- **Wide screens**: a line of text much wider than about 70 characters is hard to read; give the
  content a fixed width or more columns on a desktop instead of stretching it.
- **Check every screen** with `screen: "all"` before saying it is done: nothing cut off, nothing
  overlapping, no text squeezed to a word per line, the important part above the fold.
