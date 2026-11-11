# Stage 1. One companion, no enemy: locomotion

**State (2026-11-11): built, not yet played by the owner.** This brief was **not approved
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
| Distance | "up to N, until stopped" | fixed |

Where the ideas come from:

| Idea | Game | Source |
|---|---|---|
| A dash moves until an obstacle stops it | Crypt of the NecroDancer, Dash Spell | <https://necrodancer.miraheze.org/wiki/Spells> |
| A lunge of 3 cells "unless stopped by a monster or wall" | NecroDancer, Boots of Lunging | <https://necrodancer.miraheze.org/wiki/Boots_of_Lunging> |
| A leap reaches only the outer ring, never a neighbouring cell, so it is never a plain step | Hoplite | <https://the-art-of-x.writeas.com/game-breakdown-hoplite> |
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
| A dash goes up to 4 cells in a line. A wall or a body stops it before. It flies over holes and lands on the furthest cell it can stand on | NecroDancer Dash Spell | `reachable(?from, ?to, dash)` | skill `motion: "dash"`, `distance: 4` | exists |
| A teleport lands exactly 2 cells away, whatever is between. If that cell is a wall, a hole or a body, nothing happens | Hoplite's leap ring | `reachable(?from, ?to, teleport)` | skill `motion: "teleport_exact"`, `distance: 2` | **new** (the env's older teleport falls back to a closer cell; it is unchanged) |
| So: a dash crosses a hole up to 3 wide, a teleport a hole 1 wide | | "dash ledge" | map | exists |
| So: a teleport passes a wall 1 thick or a body; a dash passes neither | | "teleport ledge" | map | exists |
| Ice: who moves onto it keeps going until a wall stops it or it leaves the ice. A hole stops a slide before it. A teleport does not slide | NecroDancer ice | `locationCanApplyTag(?l, ice)` | zone `slide: -1` | exists |
| A bridge lies over holes for a number of turns, then falls. Whoever stands on it then falls, and the level is lost | Into the Breach | `zoneLasts(?tag, ?n)` | zone `bridges`, `steps` | exists |
| A skill rests for a number of turns after a use | every reference game | a cooldown | skill `cooldown` | exists |

The consequence that matters for the levels: **a dash cannot choose where it stops.** It stops
on a cell only if a wall, a body or a hole ends its line there. A teleport always stops on the
same cell.

## The envs

Each env has a builder in companions-loop (`tools/levels/build_<env>.js`) and tests in
`tests/integration/CurriculumTest.cpp`: the script that wins with its number of turns, and the
scripts the game refuses. Keys: `wasd` move, `f` then a direction uses the skill, `.` waits.

| # | Env | What the player has to find | Wins in | What must not work (tested) | Rating |
|---|---|---|---|---|---|
| 1 | `cur1_01_walk` | the way round a hole | 9 | walking into the hole | not rated |
| 2 | `cur1_02_dash_holes` | the wide hole is crossed only from its edge | 3 | walking into a hole; dashing from one cell short | not rated |
| 3 | `cur1_03_teleport_walls` | the way goes where the wall is 1 thick | 7 | teleporting at a wall 2 thick; teleporting from 2 cells before the thin wall | not rated |
| 4 | `cur1_04_routes_dash` | with the dash, the north route (a hole 3 wide) | 5 | the dash at the south wall | not rated |
| 5 | `cur1_05_routes_teleport` | the same map with the teleport: the south route (a wall 1 thick) | 6 | the teleport at the wide hole | not rated |
| 6 | `cur1_06_dash_brake` | approach the exit from the side that has a wall behind it | 4 | dashing from the north or the south: it flies over the exit | not rated |
| 7 | `cur1_07_teleport_exact` | each jump is cast from the one cell that is 2 away from a landing | 6 | a jump onto a hole or a wall: nothing happens | not rated |
| 8 | `cur1_08_ice` | which wall to slide against (two ways) | 6 | walking into the hole before the ice | not rated |
| 9 | `cur1_09_ice_teleport` | slide to the far wall, teleport back 2 onto the exit | 4 | sliding: it passes over the exit both ways | not rated |
| 10 | `cur1_10_crate` | the teleport passes the crate | 5 | walking into the crate | not rated |
| 11 | `cur1_11_timed_bridge` | walk the bridge, keep the dash for the open hole | 7 (8 with a turn wasted) | dashing along the bridge first (the dash rests when the bridge falls); waiting 2 turns | not rated |
| 12 | `cur1_12_exam` | dash, ice and holes together; par 5 | 5 (8 on foot where possible) | walking into the last hole | not rated |

Map sketches (`1` the companion, `X` the exit, `#` wall, `_` hole, `=` ice, `B` bridge, `c`
crate):

```
1 walk          2 dash_holes       3 teleport_walls   4 and 5 routes
########        ############       ##########         ###########
#1.._.X#        #1._..___.X#       #1.#..##X#         #1..___..X#
#.#._..#        ############       ####...#.#         #.#######.#
#......#                           ##########         #...#.....#
########                                              ###########

6 dash_brake    7 teleport_exact   8 ice              9 ice_teleport
#########       ########           #########          ########
#1.....##       #1._..##           #1_====##          #1=====#
#.####_##       ####__##           ##==#===#          #.=====#
#...__X##       #####..#           ##======#          #.==X==#   (the exit is on ice)
#.####_##       #####__#           ##=#=X###          #.=====#
#......##       #####_X#           ##====###          #.=====#
#########       ########           #########          ########

10 crate        11 timed_bridge    12 exam
#########       #############      ############
#1..c..X#       #1.BBBB___.X#      #1.===__==.#
#########       #############      ##########.#
                                   ####X_.__..#
                                   ############
```

## Not built

- **A floor that crumbles after one crossing.** The env's `max_weight` breaks a floor under
  whoever ends its move on it, at once, and that agent falls. A floor that holds once and
  breaks when left needs a new rule. Not added without the owner's word.
- **A dash through a crate lane.** Env 10 has the teleport only; that a dash stops before a
  body is shown by envs 4 and 6 with walls. A second env with the dash would be unwinnable.

## Questions the stage is meant to answer

The owner's ratings and notes answer these. Nothing here is decided.

1. Does "exactly 2" make the teleport a different tool from the dash, or only a weaker one?
   (Envs 3, 5, 7, 9.)
2. Is "a dash cannot choose where it stops" a puzzle (env 6) or an annoyance?
3. Is the ice fun on its own (env 8), and does the teleport on ice (env 9) read at once?
4. Are a timer and a cooldown fun at this size (env 11)? A fall there loses the level.
5. Is a par worth having (env 12)?
6. Which pieces should a "dash ledge" and a "teleport ledge" be made of in a real level? The
   candidates shown: a hole 3 wide; a wall 1 thick; a crate; an exact landing.

## What was checked, and what was not

- Each env was played in the real game from key scripts, and the scripts are tests (`Curriculum1Test`,
  13 tests, all pass). The env's own suites pass (32 of 32) with the new teleport.
- **Not checked: whether any env is fun.** Only the owner's rating says that.
- Several envs are very short (3 to 5 turns). They show one rule each; a low rating for "too
  trivial" is a useful answer.
