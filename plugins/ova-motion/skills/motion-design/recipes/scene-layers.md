# Recipe: an outdoor scene in depth layers

Sky, sun, far hills, near hills, a tree and clouds, each a named group from back to front.
Further layers are paler and simpler, so the scene reads in depth and the layers can slide at
different speeds for a parallax effect.

```egg-call
{ "tool": "egg_import_svg", "args": { "x": 0, "y": 0, "name": "Scene", "svg": "<svg xmlns='http://www.w3.org/2000/svg' width='400' height='300' viewBox='0 0 400 300'><defs><linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#7dd3fc'/><stop offset='1' stop-color='#e0f2fe'/></linearGradient></defs><g id='Sky'><rect width='400' height='300' fill='url(#sky)'/></g><g id='Sun'><circle cx='310' cy='70' r='34' fill='#fde047'/></g><g id='FarHills'><path d='M0 200 C70 150 130 150 200 190 S330 140 400 180 V300 H0Z' fill='#a7f3d0'/></g><g id='NearHills'><path d='M0 240 C90 200 170 205 250 235 S360 215 400 230 V300 H0Z' fill='#4ade80'/></g><g id='Tree'><rect x='92' y='196' width='14' height='44' rx='3' fill='#78350f'/><circle cx='99' cy='182' r='26' fill='#15803d'/><circle cx='84' cy='196' r='18' fill='#16a34a'/><circle cx='114' cy='196' r='18' fill='#16a34a'/></g><g id='Cloud1'><rect x='40' y='60' width='90' height='24' rx='12' fill='#ffffff'/><circle cx='70' cy='60' r='18' fill='#ffffff'/><circle cx='98' cy='56' r='22' fill='#ffffff'/></g><g id='Cloud2'><rect x='190' y='100' width='70' height='18' rx='9' fill='#ffffff'/><circle cx='214' cy='100' r='14' fill='#ffffff'/><circle cx='236' cy='97' r='16' fill='#ffffff'/></g></svg>" } }
```

To animate: key `Cloud1` and `Cloud2` `x` slowly across (looping, linear), `FarHills` a few
pixels and `NearHills` more for parallax, the `Sun` `y` for a sunrise.
