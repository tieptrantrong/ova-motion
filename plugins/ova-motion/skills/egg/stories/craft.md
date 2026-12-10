# Stories: craft

How to write a short story that an animation, a picture book or a branching tale is built on:
premise, structure, character, pages, words. Plan the story in text and show it to the user
before drawing a page; `stories/build` turns the plan into artboards, animations and a machine.

Many rules here are paraphrased from story-skills (github.com/danjdewhurst/story-skills, MIT),
cut down to what fits a piece of 1–5 minutes or 6–32 pages.

## 1. Premise first

Write one **logline**: who, what they want, what stands in the way, what it costs.
"A fox who has never seen snow wants to play in it before it melts by noon." Then test it:

| Test | Passes when |
|---|---|
| Active hero | they choose and act, even wrongly; things do not just happen to them |
| Concrete want | you could draw the moment it is won or lost |
| Real opposition | failing is possible |
| A cost | getting the want costs something they value |
| A choice at the end | between two things they care about |
| A hook | something unexpected: the wrong hero, an odd cost |
| Fits the length | enough turns for the pages, not more |
| Its own | not a known story with new names |

Mark each pass / weak / fail; fix the weak ones before planning pages. If the user gave only a
spark (an image, a feeling), offer 3–5 what-ifs (flip it, raise the cost, give it to the wrong
person) and let them pick.

## 2. Structure for short pieces

One story changes **one thing**: a character, a relationship, or what someone understands.
1–3 named characters, one or two places, hours or days. Pick a shape:

| Shape | Beats | Good for |
|---|---|---|
| **Try, fail, try** | want → try 1 fails → try 2 backfires worse → low point → try 3 works (changed) | most children's stories, comedy |
| **Story circle** | you, need, go, search, find, take, return, change | adventure, an episode |
| **Kishotenketsu** | set up, develop, twist, reconcile: no villain needed | gentle stories, wonder, learning |
| **Cumulative** | each page adds one thing to a growing list, then it all tumbles | the very young, refrains |
| **Explainer** | question → wrong idea → test → right idea → use it | learning pieces |

- **Try/fail**: each failure comes from the attempt itself, not luck. Outcomes go no, no-and,
  then yes-but; three easy yeses in a row means there is no story. Between tries the hero
  reacts and decides.
- **Rule of three**: two tries set a pattern, the third breaks it (succeeds or goes
  spectacularly wrong).
- **Promises**: everything that matters at the end is shown before it (the sled on page 2 is the
  sled that saves the day). Nothing in the climax appears there for the first time. Every
  question the story asks is answered on the page.
- **Ending**: the last picture echoes or flips the first (Pip alone in green grass → Pip with a
  snow friend). The hero solves it; no adult, no lucky coincidence rescues them.
- **Timing** (animation): set-up ~10%, the turn that starts it by ~15%, the low point ~75%,
  the ending short. A 60 s piece: 6 s to meet the hero, the want by 9 s, the climax by 45 s.

## 3. Characters

For each named character, write five lines before drawing them:

```
Pip, hero        wants: to play in the snow     needs: to share it
flaw: rushes     voice: short, excited questions ("Is it cold? Is it soft?")
look: round orange fox, cream tail tip, green scarf (the same on every page)
```

- **Want vs need**: the want drives the plot, the need is what they learn; the best endings
  give the need, sometimes at the cost of the want.
- **One flaw** that causes the failures (comedy: the hero makes it worse by trying to fix it).
- **Different voices**: two characters never talk alike; read their lines without names.
- **Distinct names and shapes**: no two names share the first letters or sound alike; no two
  characters share a silhouette (`drawing/construction`).
- **A model sheet**: colours, proportions and props fixed once and reused on every page
  (`drawing/figure`); a scarf that changes colour between pages breaks the story.

## 4. Pages and panels

**Picture book**: 12–16 story spreads (on screen: pages), one moment each, usually 10–40 words
per page (very young: 0–12), the whole text under 500 words. On screen, 6–12 pages is a good
size; each page is a tap.

- **The page turn is the reveal**: end a page on a question, a door, a half sentence; the next
  page answers it. Plan the turns first.
- **Words do not describe the picture**: the picture shows the hill is white; the words say
  what Pip feels or does. Better still, the picture contradicts the words ("Nobody noticed."
  while everyone stares).
- **Every page a new picture**: never the same pose and place twice in a row; change the
  distance (wide, medium, close), the angle or the time of day.
- **A quiet page before the big one**; a wordless page for the strongest moment.
- **Brief each page** before drawing it: moment, who (feeling, pose), where, what must show
  (a setup for later), what must not show yet, where the words go (clear space).

**Panels** (a comic or an explainer strip): one moment per panel, 3–6 panels a screen, at most
~25 words in a balloon. Fewer, bigger panels slow down and add weight; more speed it up. Leave
some panels wordless.

## 5. Choices (interactive stories)

- **Shape**: branch and bottleneck: paths split for a page or two and meet again at a key
  event; what differs is carried in a flag (a bool or number input). A time cave (every choice
  splits for good) only for tiny stories: 3 choices of 2 already mean 8 endings to draw.
- **A real choice**: each option leads somewhere different or shows a different side of the
  hero. Two buttons to the same page is a false choice.
- **Informed**: the reader can guess what each option means; no deaths from nowhere.
- **Acknowledged**: the next page shows what was chosen, even in one picture.
- **Button words** are the reader's action, of similar length: "Slide down" / "Build a fox".
- **Rejoining**: at the meeting page, show only what is true on every path, or vary it by the
  flag. Every flag is set before it is read on every path, and read somewhere.
- **Endings**: 2–3, each paying off its path, each worth reaching; "Again" leads back.
- **Every page reachable, every path ends**, every loop has a way out.

## 6. Words

- Read it aloud. Subject and verb early; no breath-stealing sentences; no tongue-twisters
  unless they are the joke.
- Short sentences for impact, longer for flow; do not alternate mechanically.
- A **refrain** (a line that returns, changing a little each time) helps the very young and
  ties the pages together. Rhyme only if every line scans; bad rhyme is worse than none.
- Concrete nouns ("a gull", not "a bird") and strong verbs; no adverb + weak verb.
- Show feelings by action (ears flat, tail low); never name a feeling the picture already
  shows.
- Narration runs about 150 words a minute (English), slower for children (~110): size pages and
  audio by it.

## 7. Avoid the generated-story look

- Stock phrases: "a testament to", "tapestry", "beacon of hope", "little did they know",
  "a breath they didn't know they were holding", "in a world where".
- Stock names (Lily, Max, Luna, Sparkle) and the hero who is "kind and curious" and nothing
  more. Give a specific want, flaw and habit.
- Openings on waking up or the weather, unless that is the point.
- Morals said out loud at the end ("And Pip learned that sharing is caring"). Let the last
  picture show it.
- Everything works out because a grown-up or luck steps in.
- Every page the same layout: hero in the centre, text on top.

## 8. Check the plan

Before drawing, write the plan as a table and check it:

```
page  moment                    words                                   turn / choice
1     Pip on green grass        Pip the fox had never seen snow.        (tap)
2     the hill white            One morning, the whole hill was white.  (tap)
3     Pip at the top            Slide down, or build a snow fox?        Slide | Build
4a    whoosh to the pond        Whoosh! All the way to the pond.        Again
4b    a snow fox, same smile    A snow fox, with Pip's own smile.       Again
```

- The logline passes its tests; the shape's beats are on pages.
- Every promise is planted before it pays; every question is answered.
- Each page is a different picture; turns end on a question.
- Choices are real, informed, acknowledged; all pages reachable; every path ends.
- Read the whole text aloud once.
