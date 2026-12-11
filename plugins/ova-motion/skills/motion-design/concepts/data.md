# Data: view model, bindings, lists

The **view model** is the artboard's data the app reads and writes by name: a score, a user's
name, a colour, a list of items.

## Properties and bindings

`egg_add_property` kinds: `number`, `bool`, `string`, `color`, `trigger`, with a `default`.
`egg_bind` connects a property to a shape property (`x`, `y`, `rotation`, `scale_x`, `opacity`,
`fill`, …): when the app changes the value, the shape follows. `target: "text"` makes a text shape
show a string property. `formula` transforms a number on the way, written with `x` (the value):
`x * 3.6` turns 0..100 into degrees, `100 - x`, `clamp(x, 0, 100) / 100`; there are `+ - * / % ^`,
comparisons (1 or 0), `min max clamp lerp smoothstep abs round floor ceil sqrt sin cos if` and
`pi`.

Use a property (not a state machine input) for values the app owns and that are shown directly
(a label, a progress bar's width). Use inputs for what selects animations.

## Lists and repeaters

`egg_add_list` makes a list of items with named `fields` (each `{name, kind}`), `capacity` slots
and `length` items at the start; `length_from` lets a number property set how many there are.
`egg_repeat` makes a group or frame draw once per item, each copy shifted by `dx`, `dy` (or placed
by its parent's auto layout).

Inside the repeated group, bind to the item's fields as `"@field"` (`"@title"`, `"@done"`): each
copy then shows its own item. Outside a repeater, a slot's field is a normal property path like
`cards/0/title`, and each slot has `cards/0/exists` (1 while the item is there). Copies past the
list's length are hidden. `egg_inspect` section `data` lists the exact names.
