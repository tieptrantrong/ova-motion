# Ova Motion plugin

Draw characters, icons and interactive vector animations by asking your AI agent.
[Ova Motion](https://ovamotion.com) is a vector animation editor (artboards, shapes, keyed animations,
state machines); this plugin gives Claude, Codex, ChatGPT and Antigravity its tools, its drawing and
motion know-how (skills), checks that catch weak drawings and stiff motion, and a player that shows
the result inside the chat.

| Part | What it does |
|---|---|
| MCP server `ova-motion` | ~60 tools: create projects, add shapes, keys and state machines, lint drawings and motion, render previews and filmstrips, play the result (`egg_play`), export |
| Skill `egg` | How to use Ova Motion well: concepts, recipes, drawing and motion guides |
| Skill `cartoon-path-artist` | Drawing cartoon characters as clean vector paths, with a QA board |
| Agent `egg-reviewer` | Reviews a finished drawing or animation against its brief (Claude, Antigravity) |
| Stop hook | Before the agent says it is done, the projects it changed must pass `egg lint` (Claude, Codex) |

## Install

The local tools run the `egg` command (`egg mcp`) on `.eggproj` files, so `egg` must be on your PATH.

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

## Try

- Draw a friendly fox mascot and make it wave hello
- Make an animated toggle switch with hover and press states
- Design a set of four weather icons that gently loop

## About this repository

This is the published copy of the plugin; it is built from the Ova Motion source, so changes made here
directly are overwritten by the next release. Questions and problems: support@ovamotion.com.

[Privacy policy](https://ovamotion.com/privacy) · [Terms](https://ovamotion.com/terms)
