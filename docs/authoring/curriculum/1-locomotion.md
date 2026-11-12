# Stage 1. One companion, no enemy: locomotion

**State (2026-11-12, third pass): envs 3, 5 and 7 to rate again.** The exact teleport is
retired (the owner: "Why is there blink and teleport, aren't they the same thing?"): a teleport
now lands 2 cells away, else 1. What a wrong cast does in envs 3, 5 and 7 changed, so their
ratings are reset. See "The third pass".
After the second ratings, every env was rated 3 or 4: the six reworked envs (4, 5, 6, 8, 9, 10)
were played again and each was a 3. See "The second ratings".
State on 2026-11-11: built, not yet played by the owner. This brief was **not approved
before the build**: the owner's instruction of 2026-11-11 was to build every stage in one go.
Everything below is a proposal until the owner has played and rated the envs.

Play it from the `companions-loop` folder:

```bash
./build/Release/companions_loop.exe --pack curriculum1
```

## Research note

The principle the stage rests on: **a dash is about its path, a teleport is about its landing
cell.**

| | Dash (path) | Teleport (landing) |
|---|---|---|
| What it checks | every cell on a straight line | only the landing cell |
| Obstacles | the first one stops it | ignored, but it cannot land on one |
| Distance | "up to N, until stopped" | N, else closer (the furthest cell it can land on) |

Where the ideas come from:

| Idea | Game | Source |
|---|---|---|
| A dash moves until an obstacle stops it | Crypt of the NecroDancer, Dash Spell | <https://necrodancer.miraheze.org/wiki/Spells> |
| A lunge of 3 cells "unless stopped by a monster or wall" | NecroDancer, Boots of Lunging | <https://necrodancer.miraheze.org/wiki/Boots_of_Lunging> |
| A leap reaches only the outer ring, never a neighbouring cell, so it is never a plain step (the exact teleport; retired on 2026-11-12) | Hoplite | <https://the-art-of-x.writeas.com/game-breakdown-hoplite> |
| Ice: slide in the last direction until stopped | NecroDancer | <https://necrodancer.miraheze.org/wiki/Floor_hazards> |
| A pit that a jump crosses and a walk does not | Into the Breach (chasm), Hoplite (lava) | <https://www.ludo.guide/guide/into-the-breach/game-mechanics> |
| A dash in 4 directions only is enough on a grid | Celeste (its designer wished for 4 instead of 8) | <https://en.wikipedia.org/wiki/Celeste_(video_game)> |

Not used: a floor that crumbles after one crossing (Into the Breach's cracked ground). See
"Not built" below.

## The rules, as built

All numbers are level data. "Exists" means the env already did it; "new" was added for this
stage.

| Rule | Borrowed from | HTN word it will serve | Env data | Exists or new |
|---|---|---|---|---|
| A walk is 1 cell in 4 directions. A wall, a hole or a body refuses it | NecroDancer | `linked(?a, ?b)` | grid cells | exists |
| A dash goes up to 4 cells in a line. A wall, an enemy or a thing stops it before; it passes its allies. It flies over holes and lands on the furthest cell it can stand on | NecroDancer Dash Spell | `reachable(?from, ?to, dash)` | skill `motion: "dash"`, `distance: 4` | exists (passes its allies: **third pass**) |
| A teleport lands 2 cells away, whatever is between, else 1: the furthest cell that is no wall and that it can stand on (a hole that swallows is a landing: it falls). None: nothing happens, the use is spent | the owner, 2026-11-12 | `reachable(?from, ?to, teleport)` | skill `motion: "teleport"`, `distance: 2` | **changed in the third pass** (it was exact: 2 cells or nothing, `teleport_exact`) |
| So: a dash crosses a hole up to 3 wide, a teleport a hole 1 wide | | "dash ledge" | map | exists |
| So: a teleport passes a wall 1 thick or a body; a dash passes neither | | "teleport ledge" | map | exists |
| Ice: who moves onto it keeps going until a wall stops it or it leaves the ice. A hole stops a slide before it. A teleport does not slide | NecroDancer ice | `locationCanApplyTag(?l, ice)` | zone `slide: -1` | exists |
| A bridge lies over holes for a number of turns, then falls. Whoever stands on it then falls, and the level is lost | Into the Breach | `zoneLasts(?tag, ?n)` | zone `bridges`, `steps` | exists |
| A skill rests for a number of turns after a use | every reference game | a cooldown | skill `cooldown` | exists |
| **The attack** is an action of its own: it takes 1 heart from what stands on the next cell. A walk into something never hurts it | the owner, 2026-11-12 | not in the vocabulary yet | the second skill slot (`skill_slots: 2`), the builtin `attack` | **new** (second pass) |
| A crate is pushed by a walk and has hearts (2): hit twice, it breaks | the owner's note on env 10 | not in the vocabulary yet | agent `walk_pushed`, `health` | **new** (second pass) |

The consequence that matters for the levels: **a dash cannot choose where it stops.** It stops
on a cell only if a wall, a body or a hole ends its line there. A teleport stops 2 cells away
when it can; at a wall or a hole that does not swallow, it lands 1 short, which is no further
than a walk.

## The envs

Each env has a builder in companions-loop (`tools/levels/build_<env>.js`) and tests in
`tests/integration/CurriculumTest.cpp`: the script that wins with its number of turns, and the
scripts the game refuses. Keys: `wasd` move, `f` then a direction uses the skill, `x` then a
direction attacks, `.` waits.

| # | Env | What the player has to find | Wins in | What must not work (tested) | Rating |
|---|---|---|---|---|---|
| 1 | `cur1_01_walk` | the way round a hole | 9 | walking into the hole | 3 |
| 2 | `cur1_02_dash_holes` | the wide hole is crossed only from its edge | 3 | walking into a hole; dashing from one cell short | 3 |
| 3 | `cur1_03_teleport_walls` | the way goes where the wall is 1 thick | 7 | teleporting at a wall 2 thick; teleporting from 2 cells before the thin wall: it lands 1 short | **to rate again** (was 3) |
| 4 | `cur1_04_routes_dash` | the hole in front of the start leads into a pocket (a dead end); the dash's way is the long one, north, over the hole 3 wide | 9 | the dash into the pocket: a wall ends it | 3 (was 2) |
| 5 | `cur1_05_routes_teleport` | the same map with the teleport: the thin wall beside the start opens on a corridor that a hole 2 wide cuts (a dead end); its way is north, down through a thin wall into the pocket, and out through the pocket's east wall | 9 | the teleport into the pocket from the start (it lands 1 short); the corridor's hole; the hole 3 wide | **to rate again** (was 3) |
| 6 | `cur1_06_dash_brake` | the exit is straight ahead and the only move is to dash at it: the dash flies over. The way that stops on it is round by the east, where a wall stands behind the exit | 4 | walking (a hole); dashing over the exit, there and back | 3 (was 2) |
| 7 | `cur1_07_teleport_exact` ("WHERE TO TELEPORT FROM") | each jump that gains ground is cast from the one cell that is 2 away from a landing | 6 | a jump onto a hole (it does not swallow here): it lands 1 short; onto a wall with a hole before it: nothing happens | **to rate again** (was 4) |
| 8 | `cur1_08_ice` | a dash that lands on ice slides on: 6 cells, then 7. The dash is needed twice: over the hole before the first lake, and over the hole in the second | 4 | walking into the hole before the ice; walking onto the second lake: the slide stops at the hole's edge | 3 (was 2) |
| 9 | `cur1_09_ice_teleport` | slide to the far wall, teleport back 2 onto the exit. The map is the same; the frame's legend and the goal now say that the exit lies on the ice | 4 | sliding: it passes over the exit both ways | 3 (was 2) |
| 10 | `cur1_10_crate` | three things to do with the crate: teleport past it (3 turns with three teleports; the tested script walks more and takes 5), break it with two hits (8 turns), or push it, which ends with the crate on the exit | 5, or 8 (3 is possible) | walking only: the crate is pushed onto the exit and stays in the way | 3 (was 2, then 1: the attack key) |
| 11 | `cur1_11_timed_bridge` | walk the bridge, keep the dash for the open hole | 7 (8 with a turn wasted) | dashing along the bridge first (the dash rests when the bridge falls); waiting 2 turns | 4 |
| 12 | `cur1_12_exam` | dash, ice and holes together; par 5 | 5 (8 on foot where possible) | walking into the last hole | 4 |

Map sketches (`1` the companion, `X` the exit, `#` wall, `_` hole, `=` ice, `B` bridge, `c`
crate):

```
1 walk          2 dash_holes       3 teleport_walls
########        ############       ##########
#1.._.X#        #1._..___.X#       #1.#..##X#
#.#._..#        ############       ####...#.#
#......#                           ##########
########

4 and 5 routes       6 dash_brake    7 teleport_exact   8 ice
#############        #######         ########           ###########
#.....___...#        ##1####         #1._..##           #1._=====##
#.#########.#        ##_####         ####__##           ########=##
#1.__.#...X.#        ##X__.#         #####..#           #X===_==.##
###########.#        ##_##.#         #####__#           ###########
#....__.....#        ##....#         #####_X#
#############        #######         ########

9 ice_teleport       10 crate        11 timed_bridge    12 exam
########             #########       #############      ############
#1=====#             #1..c..X#       #1.BBBB___.X#      #1.===__==.#
#.=====#             #########       #############      ##########.#
#.==X==#   (the exit is on ice)                         ####X_.__..#
#.=====#                                                ############
#.=====#
########
```

## The owner's ratings (2026-11-12)

Read from `companions-loop/assets/packs/curriculum1.ratings.jsonl`. The notes are the owner's
words.

| Env | Rating | The owner's note | What changed in the second pass |
|---|---|---|---|
| 1 walk | 3 | | nothing |
| 2 dash_holes | 3 | | nothing |
| 3 teleport_walls | 3 | | nothing |
| 4 routes_dash | 2 | "the immediate route is the good one, the tricky route is the one i have to go out of my way" | the map is redrawn: what each skill opens at once is a dead end, and its way is the long one |
| 5 routes_teleport | 3 | (left once without a win, then won in 11 turns) | redrawn with env 4: it is the same map |
| 6 dash_brake | 2 | "the obvious route is the good one. The path to the right route should be a longer one" | redrawn: the exit is straight ahead and flown over; the braking wall is reached by the long way round |
| 7 teleport_exact | 4 | | nothing |
| 8 ice | 2 | "The teleport is useless. this is a standard "ice" level, but it does not use any dash/teleport meaningfully" | rebuilt: "a dash on ice goes further than its length", the dash needed twice |
| 9 ice_teleport | 2 | "Why does sliding on the exit work the previous game, but not this one. Otherwise, it's better, the teleport is used meaningfully" | the rule is the same in both (only the cell you stop on counts); in env 8 the exit was plain floor beside the ice, in env 9 it lies on ice, and the frame drew both the same. An exit on ice is now drawn as such |
| 10 crate | 2 | "no different from a wall. I would have liked to hit it to destroy it. Multiple ways to solve the level" | the crate is pushed by a walk and broken by two hits; the teleport way costs 5 turns, the breaking way 8 |
| 11 timed_bridge | 4 | "tight puzzle, dashing first will make you lose" | nothing |
| 12 exam | 4 | | nothing |

What the ratings answer of the questions below: 1 (the exact teleport is its own tool: env 7
is a 4); 2 (the dash's brake is a puzzle only if the right approach is not the obvious one);
3 (the ice alone is "a standard ice level": it needs a skill); 4 (yes: env 11 is a 4). 5 and 6
are not answered.

### The second ratings (2026-11-12, after the second pass)

The same file, the lines from 10:56. The owner also replayed env 1, which had not changed.

| Env | First | Second | The owner's note |
|---|---|---|---|
| 1 walk | 3 | 3 | |
| 4 routes_dash | 2 | **3** | |
| 5 routes_teleport | 3 | 3 | |
| 6 dash_brake | 2 | **3** | |
| 8 ice | 2 | **3** | |
| 9 ice_teleport | 2 | **3** | |
| 10 crate | 2 | 1, not won, then **3** | "Attack doesnt work. Which means you can fail the level if you push the barrel on the end" |

The 1 on env 10 was the keyboard: `x` did not attack in the live game (the scripts used another
path). Fixed in companions-loop (`0ac04c9`); the owner then won it and rated it 3. The note
also says that a crate pushed to the end of the corridor blocks the env for good when it
cannot be broken. With the attack working it can be.

Every rework went from 2 to 3 and none to 4. What rates 4 in this stage is still env 7 (exact
landings), env 11 (the tempting first move loses) and env 12 (the exam).

## The third pass (2026-11-12)

The owner's answers of 2026-11-12: a dash and a teleport are the only motions (the rush and the
exact teleport were the same things), and one movement rule for every motion (stage 4's file
has its detail). For this stage:

- **The teleport lands 2 cells away, else 1.** A wall, or a hole that does not swallow (stage
  1's holes do not), is no landing; a hole that swallows is one (it falls). With nowhere to
  land it stays and the use is spent. Every teleport of the curriculum is 2 cells, so the
  landing 1 short is a cell a walk reaches too: no env gains a route by it.
- **The dash passes its allies.** Stage 1 has one companion, so nothing changes here.
- Envs 3, 5 and 7: the wrong cast used to do nothing and now lands 1 short. Their wins are the
  same scripts; their tests now say where the wrong cast lands. Env 7's idea stays (the cell
  to cast from), and its title is now "WHERE TO TELEPORT FROM"; its name is kept, since the
  ratings are keyed by it. It was a 4 for its "exact landings": **whether the idea survives a
  teleport that is no longer exact is the owner's to say.**
- Envs 7, 9 and 10 were searched for shorter wins (every key script up to 5 turns). Env 7:
  none under 6. Env 9: 3 turns (a slide, then two teleports). Env 10: 3 turns, **three
  teleports** (over the crate in the second), not the 5 its row says: the tested script walks
  more. Both were so before this pass (the landings are free cells).
- **The words on screen were stale until the envs were rebuilt** (companions-loop `6c5e02a`,
  after the third pass): env 7 still showed "THE TELEPORT IS EXACT" and "exactly 2 cells, or
  nothing", env 3 "exactly 2 cells". Their titles and goal lines now say what the teleport
  does.

## Not built

- **A floor that crumbles after one crossing.** The env's `max_weight` breaks a floor under
  whoever ends its move on it, at once, and that agent falls. A floor that holds once and
  breaks when left needs a new rule. Not added without the owner's word.
- **A dash through a crate lane.** Env 10 has the teleport and the attack; that a dash stops
  before a body is shown by envs 4 and 6 with walls.

## Questions the stage is meant to answer

The owner's ratings and notes answer these. Nothing here is decided.

1. Does "exactly 2" make the teleport a different tool from the dash, or only a weaker one?
   (Envs 3, 5, 7, 9.) **Answered on 2026-11-12: the owner retired it** (one teleport, 2 cells
   else closer).
2. Is "a dash cannot choose where it stops" a puzzle (env 6) or an annoyance?
3. Is the ice fun on its own (env 8), and does the teleport on ice (env 9) read at once?
4. Are a timer and a cooldown fun at this size (env 11)? A fall there loses the level.
5. Is a par worth having (env 12)?
6. Which pieces should a "dash ledge" and a "teleport ledge" be made of in a real level? The
   candidates shown: a hole 3 wide; a wall 1 thick; a crate; an exact landing.

## What was checked, and what was not

- Each env was played in the real game from key scripts, and the scripts are tests (`Curriculum1Test`,
  13 tests, all pass). The env's own suites pass (33 of 33).
- Second pass: the six reworked envs were replayed, their wins and their wrong ways are tests.
  Env 6 is small (four dashes win it): whether its long way is long enough is the owner's to say.
- **Not checked: whether any env is fun.** Only the owner's rating says that.
- Several envs are very short (3 to 5 turns). They show one rule each; a low rating for "too
  trivial" is a useful answer.
