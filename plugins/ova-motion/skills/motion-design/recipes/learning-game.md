# Recipe: a learning game for young children

A game a learning app pours lessons into and hears answers from (the Ova games: listen and pick,
spell, match, trace, say it). Build it so the app needs no code per game.

1. Audience: children (`egg_set_responsive` / "Made for children"): taps at least 60 points,
   text at least 16 points on every screen. Lay it out for the five screens (small phone, phone,
   phone on its side, tablet both ways) with breakpoints, the host beside the play area when wide.
2. The lesson goes in through the view model: one property per thing a lesson changes (`target`,
   `word`, `w0`..`w2`), a list when the count varies, a `replay` trigger that starts the next
   round. Default values make a playable first round.
3. Report the learning protocol: `ask {item}` when the question is up (and said), `answer {item,
   choice, correct}` on each answer, `correct` a boolean bound to a view model property. The event
   that ends a round (`correct`, `matched`, `traced`) is what the lesson's `on` names.
4. Kind feedback: a wrong answer shakes and says "try again", never takes anything away; a right
   one cheers (host `cheer`, confetti emitter) and waits for `replay`.
5. A host Ovling nested from the cast (enum `host` bound to the nested board), its mouth on
   `voice_level`, its mood on `host_mood`.
6. Check before it goes out: `egg check-publish game.egg --lesson lesson.json` must say "ready to
   publish": the screens, the characters' contract, the protocol, every part of the lesson, a
   round played to a right answer. When the app answers for the child (speech), the lesson says
   how in `play` (`{"tap": "Microphone", "set": {...}, "fire": "spoken"}`).
