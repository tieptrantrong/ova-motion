# Drawing: what holds it up (physics of a still picture)

A drawing is wrong, however well drawn its parts, when the world in it could not stand: a boat
under the water, people showing through the side of the boat they sit in, a cup hovering over
the table, a lamp that touches nothing, a flag blowing against the smoke, a man taller than the
house door. Models make these mistakes because they place each part by its own coordinates
and never ask what it rests on. So ask, for every part, before drawing it.

## 1. Write the physics sheet

With the anchors (`drawing/construct`), write one line per object: what holds it up, what it
is in, what is in front of it, where its shadow falls, how big it is next to a person.

```
Sea: surface y=300 (side view, the top edge is the waterline)
Boat: float Sea 0.3  hull 220 wide x 44 tall → bottom y = 300 + 0.3*44 = 313, top y = 269
Rowers: in Boat, seen from the waist up; drawn before the hull's side
Flags: on the masts, all blown the same way as the smoke (wind from the left)
Person 120 px tall → door 150 px, boat 4-6 rowers long
```

Every y then comes from a relation: a waterline, a table top, a ground line, a rim. Never type a
y for something that rests on something else.

## 2. Say it in the drawing

Put the relation on the part, by its id, in the SVG (`physics="..."`) or later with
`egg_set` (`property: "physics"`). The lints then check it in the drawing and in every frame of
every animation, and say how many px to move.

| Relation | Means | Right when |
|---|---|---|
| `on Table` | rests on the target's top edge (side view) | its bottom touches the top edge under it |
| `stand Ground` | stands on a ground plane seen in depth | its feet are inside the ground's area, not in the sky above it |
| `float Sea 0.3` | floats, this share of its height under the surface (0.3 boat, 0.5 log, 0.1 duck, 0.9 iceberg) | side view: the surface crosses it at that share; seen in depth: water is drawn over its lower part |
| `in Boat` | sits inside a container | its bottom is below the rim and above the floor, and the container's side is drawn over its lower part |
| `hang Branch` | hangs from the target | it touches the target and is below it |
| `touch HandL` | touches (held, leaning, worn) | the two touch |
| `fly` | in the air on purpose (bird, cloud, thrown ball, sun) | nothing to check |

In a drawing with a ground, a sea or a table, `egg_lint_drawing` names every object that says
nothing about what holds it up. Give each one a relation; that is how the drawing gets checked.

## 3. The rules behind it

- **Support.** Everything heavy rests on something: feet on the ground, wheels on the road
  (the tyre flattens a little where it touches), a cup on the table. A contact shadow sits right
  under the contact, darkest where it touches.
- **Buoyancy.** A floating thing is cut by the waterline: above it dry, below it hidden or seen
  through the water (tinted, lighter, wobbly). Ripples and foam sit at the waterline, not under
  the hull. Heavier loads sit lower. People in a boat are above the surface.
- **Containment and overlap.** What is inside is hidden by the container's front: a rower's
  legs by the hull, a cat's body by the box. Split a container into back and front
  (`BoatBack`, `BoatFront`) and draw what it holds between them.
- **Gravity on loose parts.** Hair, cloth, ropes, chains, tails, ears of a soft animal, leaves
  and flags without wind hang down from where they are held; a rope between two posts sags
  in the middle; liquid in a tilted cup stays level.
- **One wind.** Flags, smoke, hair, sails, grass and rain all lean the same way. Sails belly
  away from the wind, flags fly downwind from the pole.
- **One light.** Every shadow falls the same way, away from the light; lit sides face it.
  Reflections in water are under the thing, flipped, darker and broken by ripples.
- **One scale.** Size things against a person: door 1.2 x person, chair seat at knee height,
  table at hip height, car 2.5 x person long, rowing boat 3-5 people long, cup a hand high.
- **One ground in depth.** In a scene seen in depth, farther things stand higher on the ground
  and are smaller, their feet on the ground at their own depth; the horizon is at eye level and
  every figure of the same height has its head near the same line when the eye is at head
  height.
- **Mechanics.** Joints bend the way they bend (knees forward, elbows back); a rigid thing
  does not bend; nothing passes through anything else; a wheel is round and on its axle; a
  door has hinges on one side.
- **Counts.** Two eyes, five fingers (four in a cartoon hand, always the same), one nose, legs
  that match the animal.

## 4. Check

Run `egg_lint_drawing` and fix every physics warning by the px it gives. Then
`egg_render` and ask of every object: what holds it up, is the contact where it should be, is
the wind, light and scale the same as its neighbours. `egg_lint_motion` checks the same
relations in every frame of every animation.

Example (it runs in the tests): a boat floating in a side-view sea, a rower in it behind the
hull's side.

```egg-call
{"tool": "egg_import_svg", "args": {"x": 0, "y": 0, "name": "Harbour", "svg": "<svg width='400' height='200' viewBox='0 0 400 200'><rect id='Sky' width='400' height='100' fill='#c8d6cf'/><rect id='Sea' y='100' width='400' height='100' fill='#5f8f93'/><g id='Boat' pivot='160,112'><capsule id='Rower' x1='110' y1='64' r1='9' x2='110' y2='98' r2='12' fill='#33302e' physics='in Hull'/><path id='Hull' d='M60 72 L260 72 L236 112 L84 112 Z' fill='#7a5048' physics='float Sea 0.3'/></g><rect id='Foam' x='70' y='98' width='180' height='4' rx='2' fill='#e8f0ee' opacity='0.8'/></svg>"}}
```
