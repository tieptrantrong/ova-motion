# Components

A **component** is a reusable group: one **source** you edit, any number of **instances** that
show it. Changing the source changes every instance.

- `egg_make_component` turns shapes into a component; an instance takes their place and the
  source moves beside the artboard (it is not exported). It returns `source=<id> instance=<id>`.
- `egg_add_instance` places another instance (source by id or name).
- `egg_add_component_input` gives the component an input (`number`, `bool` or `color`) that
  drives one property of a shape inside the source: a label colour, an icon's rotation, whether a
  badge shows (opacity).
- `egg_set_instance_value` sets an instance's own value, so the instances can differ.

Make a component when the same thing appears more than once (buttons in a toolbar, cards, list
rows); edit the source, not the instances.
