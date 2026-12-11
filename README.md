# Ova Motion plugin

Draw characters, icons and interactive vector animations by asking your AI agent.
[Ova Motion](https://ovamotion.com) is a vector animation editor (artboards, shapes, keyed animations,
state machines); this plugin gives Claude, Codex, ChatGPT and Antigravity its tools, its drawing and
motion know-how (skills), checks that catch weak drawings and stiff motion, and a player that shows
the result inside the chat.

| Part | What it does |
|---|---|
| MCP server `ova-motion` | ~60 tools: create projects, add shapes, keys and state machines, lint drawings and motion, render previews and filmstrips, play the result (`egg_play`), export |
| Skill `motion-design` | Animated UI (buttons, toggles, sliders, spinners, like buttons), characters, logos, icons, scenes and small games in Ova Motion: concepts, 24 recipes, drawing, motion and anti-slop guides |
| Skill `vector-illustration` | SVG mascots, characters, stickers and scenes as clean vector paths, with a Python kit, an auditor and a QA board |
| Agent `motion-reviewer` | Reviews a finished drawing or animation against its brief (Claude, Antigravity) |
| Stop hook | Before the agent says it is done, the projects it changed must pass `egg lint` (Claude, Codex) |

## Install

The local tools run the `egg` command (`egg mcp`) on `.eggproj` files, so `egg` must be on your PATH.
With the Ova Motion app on macOS it is inside the app:

```bash
ln -s "/Applications/Ova Motion.app/Contents/MacOS/egg" /usr/local/bin/egg
egg version
```

**Claude Code**

```bash
claude plugin marketplace add tieptrantrong/ova-motion
claude plugin install ova-motion@egg
```

**Codex**

```bash
codex plugin marketplace add tieptrantrong/ova-motion
codex plugin add ova-motion@ova-motion
```

**Antigravity**

```bash
agy plugin install https://github.com/tieptrantrong/ova-motion
```

**Claude Desktop**: a `.mcpb` bundle per system (it carries `egg` inside and asks for the folder your
projects live in) will be on the Releases page.

**Without installing anything** (Claude, ChatGPT, Antigravity App; opening soon): add the connector
`https://app.ovamotion.com/mcp` and sign in with your Ova Motion account. The tools then work on your
cloud projects, and the editor shows the changes live.

## Use

Ask for the thing you want; the `motion-design` skill takes over for animated UI, characters, games and
any `.eggproj` file. The agent creates a project, draws, keys animations and state machines, renders
and lints its own work, and hands you the file. Clients with MCP Apps show it playing in the chat
(`egg_play`). If the agent starts writing HTML or CSS instead, add "make it with Ova Motion".

- Make a heart like button: a click fills it, it pops, and the count goes up by one
- Make a cartoon girl in profile on bones, with idle, walk, run and jump driven by a speed input
- Make a four-tab bar whose indicator slides to the selected tab
- Make a small catch game: drag a basket to catch falling stars, one point each

For better results, say the style, the audience and where it will be used; name the states and
inputs a character needs; ask for `motion-reviewer` on bigger pieces.

Check or export the result yourself with the CLI:

```bash
egg lint like.eggproj                                  # file, drawing and motion checks
egg play like.eggproj --click 110,110 --advance 0.5 -o after.png
egg gif like.eggproj -o like.gif
egg html5 like.eggproj -o like.html                    # one HTML file that plays it
egg bake like.eggproj -o like.egg                      # for the web, iOS, Android, Flutter runtimes
```

`egg help` lists every command. Only the MCP server, without the plugin:
`claude mcp add ova-motion -- egg mcp` (or `codex mcp add ...`); only the skill: `egg skills claude`.

## Update

Installed copies do not update themselves:

```bash
claude plugin marketplace update egg
claude plugin update ova-motion@egg
```

## About this repository

This is the published copy of the plugin; it is built from the Ova Motion source, so changes made here
directly are overwritten by the next release. Questions and problems: support@ovamotion.com.

[Privacy policy](https://ovamotion.com/privacy) · [Terms](https://ovamotion.com/terms)
