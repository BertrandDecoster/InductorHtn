# Stage 2. Two companions, no enemy: cooperation

**State (2026-11-12, third pass): envs 6 and 9 to rate.** The one movement rule and the
teleport that lands short changed how they play (see "The third pass"); the seven others keep
their rating.
After the second ratings: envs 3 and 5 were played again and rated 3.
Env 6 (reworked) is not rated again. The six others keep their rating (3 or 4); envs 2 and 9
were replayed with the door that crushes, with the same winning scripts.** See "The second
ratings".
State on 2026-11-11: built, not yet played by the owner. This brief was **not approved
before the build**: the owner's instruction of 2026-11-11 was to build every stage in one go.
Everything below is a proposal until the owner has played and rated the envs.

Play it from the `companions-loop` folder:

```bash
./build/Release/companions_loop.exe --pack curriculum2
```

One human gives both companions' orders each turn (Ann's, then Bob's), as in the game today.

## Research note

Each cooperation verb is classed by what it demands of the two companions:

| Class | What it demands | Does `../game-design.md` G5 count it as a synchronized step? |
|---|---|---|
| **Role** | each has a job; any order works | no |
| **Order** | one acts first, the other after; the turns may differ | no |
| **Both in place** | both stand somewhere in the same turn | yes |
| **Both acting** | both act in the same turn | yes |

Where the ideas come from:

| Idea | Class | Game | Source |
|---|---|---|---|
| Two plates held at once | both in place | Portal 2 co-op buttons, Pico Park | <https://en.wikipedia.org/wiki/Portal_2>, <https://www.wikiwand.com/en/articles/Pico_Park> |
| Hold the door, pass, hold from the other side | order, then both in place | Portal 2 co-op, Pico Park | same |
| An object holds a plate in place of a partner | role | Trine (the Wizard's box) | <https://www.gamesradar.com/trine-review> |
| A heavy block that both push together | both acting | Pico Park ("push blocks together"), Chariot | <https://www.engadget.com/2014-10-15-chariot-review-girl-youre-gonna-carry-that-weight.html> |
| A bridge one makes for a few turns, the other crosses in time | both acting, in a window | Lara Croft and the Guardian of Light (the rope Totec crosses) | <https://www.wikipedia.org/wiki/Guardian_of_Light> |
| One freezes water into a path for the other | role | Degrees of Separation (Rime freezes water into paths) | <https://www.godisageek.com/reviews/degrees-of-separation-review> |
| A countdown so that two act in the same moment | both acting | Portal 2 ping tool | <https://theportalwiki.com/wiki/Ping_Tool> |
| Walking into a crate pushes it | (the rule under three envs) | Sokoban; the NecroDancer family has no pushed crates | common knowledge, not sourced |

One warning from the research is kept in mind: Unravel Two was criticised because most of its
puzzles could be solved by one character, so cooperation felt optional
(<https://www.gamespot.com/reviews/unravel-2-review-partners-in-twine/1900-6416931/>). Each env
below has a test that one companion alone does not win, except env 4, where one alone is the
point (see its row).

## The rules, as built

"Exists" means the game already did it; "new" was added for this stage. Every new rule is data
whose default is the old behaviour.

| Rule | Borrowed from | HTN word it serves | Data | Exists or new |
|---|---|---|---|---|
| A gate opens **for good** in a turn where all its plates are held | Portal 2 | `plateOpens(?p, ?d)`, `opSynchronizeOnPlates` | level `combo.gates` | exists |
| A door is open **only while** its plate is held. It closes the turn the plate is let go, and **crushes** what stands in the doorway: a crate or an enemy is destroyed, a companion is lost and the env with it (the owner's decision of 2026-11-12; it first waited for the doorway to clear) | Portal 2, Pico Park | `onPlate`, `leavePlate` ("the door locks unless another of its plates is held") | gate `whileHeld: true` | **new** (game) |
| A door may need **any one** of its plates instead of all of them | (a plate on each side) | `plateOpens(?p, ?d)`, several per door | gate `needs: "any"` | **new** (game) |
| A gate may be a **bridge**: holes that become floor | | `blockedLink(?a, ?b, hole)` | gate cells of kind `Hazard` | **new** (kit only; the game already opened any cell) |
| **Walking into a crate pushes it** one cell, and the walker follows. A wall, a hole or a second crate behind it holds it, and the walker stays | Sokoban | `forceMove(?a, ?x, ?l)` | agent param `walk_pushed: 1` | **new** (env) |
| A crate has a weight. Walkers lined up behind it, walking the same way in the same turn, add their pushes: weight 2 needs two | Pico Park | not in the vocabulary yet | agent `weight` | **new** (env) |
| A pushed crate fills a hole, and the hole becomes floor | | `canFillHole(?o)` | agent `fills_gaps`, level `holes_swallow` | exists; a walk can now do the push |
| A crate on a plate holds it | Trine | `opPushOntoPlate(?a, ?o, ?p)` | (any living body holds a plate) | exists |
| A lock is lit while it carries its tag; a door's locks lit in the same turn open it for good | | `tagOpens(?lock, ?tag, ?d)` | gate `locks` | exists |
| Frost on deep water makes ice for some turns. Ice over deep water is a bridge; when it melts, whoever stands on it is swept back to the shore it came from | Degrees of Separation, Guardian of Light | `zoneLasts(ice, ?n)`, `zoneThen(ice, wet)` | level rules, zone `bridges` | exists |
| A walk's push that moves nothing hurts nobody (no "slam") | | | | **new** (env; a fix found while playing env 5) |
| **One movement rule** for every walk, dash and teleport: all land together; a cell left this turn blocks nobody (so conga lines follow); the faster keeps a contested cell (teleport > dash > walk), of one kind the one that went less far, equally far both back off; two walkers do not swap. A dash passes its allies | the owner, 2026-11-12 | not in the vocabulary yet | the env's motion phase (no level data) | **new** (third pass; it replaced six layers, and a dash stopped at any body) |

Two things in this table differ from what `../vocabulary.md` says today, for the owner to
settle:

- The vocabulary says a held plate's door "locks again when the plate is left". The game had
  only gates that open for good. Both now exist. Envs 1 and 8 use "for good"; envs 2, 3 and
  5 use "only while held"; envs 6 and 9 use both.
- "An object that only two can push" has no word in the vocabulary. The envs' `.htn` files say
  so in a comment and coin nothing.

## The envs

Each env has a builder in companions-loop (`tools/levels/build_<env>.js`) and tests in
`tests/integration/CurriculumTest.cpp` (`Curriculum2Test`). "Wins in" is the number of turns of
the tested winning script.

| # | Env | Class | What the players have to find | Wins in | What must not work (tested) | Rating |
|---|---|---|---|---|---|---|
| 1 | `cur2_01_two_plates` | both in place | stand on both plates in the same turn | 9 | one plate, then the other | 4 |
| 2 | `cur2_02_hold_door` | order | one holds, the other passes and holds the far plate, the first passes | 10 | the holder walks to the door: it closes in front of it | 4 |
| 3 | `cur2_03_crate_plate` | role | push the crate onto the plate; both pass. The map is the same; the door now crushes | 8 | a companion on the plate: the other passes, the holder is shut out. The holder steps off while the other is in the doorway: crushed, defeat | 3 (was 2) |
| 4 | `cur2_04_crate_hole` | role | push the crate into the hole and walk over it | 9 | walking into the hole | 4 |
| 5 | `cur2_05_heavy_crate` | both acting | line up behind the heavy crate and push in the same turn, twice. The plate lies at the end of the crate's lane: no companion can reach it, so only the crate holds the door | 12 | one pushes, then the other: nothing moves. One push together: the crate stops short of the plate, the door stays shut | 3 (was 1) |
| 6 | `cur2_06_ledges` | order, then both in place | Bob teleports through the thin wall to his plate, which holds a door open; Ann goes through it and dashes over the wide hole to hers; both held, the gate opens for good. Ann comes back through the door, and only then Bob lets go | 16 (17 before Ann's dash passed Bob) | Ann without Bob: the door is shut. Bob lets go once the gate is open: Ann is shut behind his door. Bob lets go while she is in the doorway: crushed, defeat | **to rate** (was 3, before its rework) |
| 7 | `cur2_07_ice_bridge` | both acting, in a window | Bob freezes the lake (2 turns); Ann dashes across at once and holds the plate that lowers Bob's bridge | 14 | Ann walks on the ice, or Bob walks on his own ice: it melts under them and they are swept back | 4 |
| 8 | `cur2_08_two_locks` | both acting | fire both bolts in the same turn (a lock is lit 1 turn) | 10 | one bolt, then the other | 3 |
| 9 | `cur2_09_exam` | all of them | the heavy crate onto its plate (the door stays open), then a ledge for each | 14 (the par) | Bob alone: his teleport does not pass the door (2 thick): it lands 1 short against it, then nothing | **to rate again** (was 4) |

Map sketches (`1` Ann, `2` Bob, `#` wall, `_` hole, `~` deep water, `P` plate, `G`/`D` gate or
door, `c` crate, `C` heavy crate, `L` lock, `B` bridge that is down, `X` exit):

```
1 two plates        2 hold the door   3 crate, plate     4 crate, hole
###########         #########         ##########         ##########
#1..P#....#         #1.P#P.X#         #1.c.P#XX#         #1.c._..X#
#....G..XX#         #2..D..X#         #2....D..#         #2..._..X#
#2..P#....#         #########         ##########         ##########
###########

5 heavy crate       6 a ledge for each      7 a bridge of ice   8 two locks
##########          #############           ############        ###########
#12C.P####          #1....D.___P#           #1..~~~~.PX#        #1...L#####
#..#######          #.###########           #2..BBBB..X#        #.....D.XX#
#.....DXX#          #2.#P########           ############        #2...L#####
##########          #.###########                               ###########
                    #......GG.XX#
                    #############

9 exam
################
#12C.P##########
#.....DD...___P#
########.#######
########.#P#####
########G#######
########G#######
#######XX#######
################
```

## The owner's ratings (2026-11-12)

Read from `companions-loop/assets/packs/curriculum2.ratings.jsonl`. The notes are the owner's
words.

| Env | Rating | The owner's note | What changed in the second pass |
|---|---|---|---|
| 1 two_plates | 4 | | nothing |
| 2 hold_door | 4 | | replayed with the door that closes at once: the same script wins |
| 3 crate_plate | 2 | "bad, the door remains open because someone is on the way? I can see a way to make it natural (someone holds the door) but it's not great anyways" | the rule changes: a held door closes the turn its plate is let go, and crushes the body in the doorway |
| 4 crate_hole | 4 | "fill the hole = good" | nothing |
| 5 heavy_crate | 1 | "I succeeded without using the heavy crate at all (with the same bad way of "door doesn't close if someone walks")" | the door rule, then the map: the plate is only reached by the heavy crate, pushed together |
| 6 ledges | 3 | "good idea, it's just too trivial" | a harder map: Ann's ledge is behind the door that Bob's plate holds, and Bob lets go only once she is back |
| 7 ice_bridge | 4 | | nothing |
| 8 two_locks | 3 | | nothing |
| 9 exam | 4 | | replayed with the door that closes at once: the same script wins, on par |

What the ratings answer of the questions below: 2 (a door held only while its plate is held
must close at once: a body in the doorway does not keep it open); 6 (env 4 is a 4, it stays).
The others are not answered by a note.

### The second ratings (2026-11-12, after the second pass)

| Env | First | Second | The owner's note |
|---|---|---|---|
| 3 crate_plate | 2 | **3** | |
| 5 heavy_crate | 1 | **3** | |
| 6 ledges | 3 | not rated | |

The door that crushes took both from "bad" to 3, with no note. Env 6 is the only env of the
stage still to rate.

## The third pass (2026-11-12)

The one movement rule (in the rules above; stage 4's file has its detail) and the teleport that
lands 2 cells away, else 1 (stage 1's file). What it changed here:

- **Env 6**: Ann's last dash passes Bob, so the same orders win a turn earlier (16). Its other
  tests (Ann alone, Bob letting go early, the crush) are unchanged. It was not rated since its
  rework.
- **Env 9**: the same win, on par. Bob alone now lands 1 short against the door before he is
  stuck: still stuck. Its rating is reset because a rule it is played by changed; whether the
  exam got easier (Ann can now dash through Bob) is not searched (two companions make the
  search too big for one turn budget).
- Envs 1 to 5, 7, 8: their tests pass unchanged.

## Not built

- **A companion pushes the other across a gap** (plan item 6). Walking into a companion does
  not push it (only bodies with `walk_pushed` are pushed), and a push of 1 cell does not cross
  a hole. It needs a throw (Tri Force Heroes) as a skill. Not added without the owner's word.
- **Leap clear** (plan item 11: one stands in the water holding a plate, the other's shock
  must land, the first leaps out in that turn). Without an enemy the shock has nothing to
  land on that matters. It belongs to the later stage with two companions against an enemy.
- **Fire melts the ice** (part of plan item 8). The ice of env 7 melts by itself after 2
  turns, which is what the env is about. A fire skill would need a third companion or a
  second skill slot.
- Plan items 8 and 10 (ice the partner walks on; a bridge made for a few turns) are one env,
  env 7.

## Questions the stage is meant to answer

The owner's ratings and notes answer these. Nothing here is decided.

1. With one human at the keys, are "both in place" (envs 1, 6) and "both acting" (envs 5, 8)
   fun, or only bookkeeping? This is the question G5 rests on.
2. Should a door open for good (env 1) or only while held (env 2)? Which one is `plateOpens`?
3. Is a push a walk (as built: walking into the crate pushes it), or should it be a skill?
4. Is the heavy crate (env 5) a good synchronized step? It asks for a line of two, which needs
   room behind the crate.
5. Is a window of 2 turns (env 7) readable? The frame says how long the ice lasts; the dash is
   the only way across in time.
6. Envs 3 and 4 need no second companion. Are they worth keeping as steps towards env 5 and
   the exam, or should they move to stage 1?
7. Does the exam (env 9) feel like a small level? It is the first env with three steps.

## What was checked, and what was not

- Each env was played in the real game from key scripts, and the scripts are tests
  (`Curriculum2Test`, 10 tests, all pass). The new gate rules have unit tests
  (`ComboRulesTest.AGate*`). The env's suites pass (33 of 33); the game's suite has the same
  12 known failures as before the curriculum (915 tests).
- Second pass: the owner's door trick (a companion in the doorway keeps the door open) is
  a test that loses, in env 3. Env 5 is now a single forced step (nothing else can be done with
  the crate): it shows the rule and asks for no choice.
- **Not checked: whether any env is fun.** Only the owner's rating says that.
- The exam's par (14) is the best script found by hand, not a proven minimum.
- Not checked: the Unreal side. The game's build copies its headers and libraries to the
  Unreal project folder as it always does; nothing was run there.
