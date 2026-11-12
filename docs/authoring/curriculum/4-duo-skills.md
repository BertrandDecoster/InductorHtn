# Stage 4. Two companions, one skill of several effects each

**State (2026-11-12, third pass): a brief for the owner's approval. Nothing of it is built.**
The pack `curriculum4` still holds the first build (eight envs, rated 2 or 3, described under
"The first build"), with the skills renamed: the charge is Ann's **dash**, the blink Bob's
**teleport**. The brief below replaces envs 1 to 4, 6, 7 and the exam; env 5 stays.

## The brief (for approval)

### What the ratings ask, and the rules for every env of this stage

From the owner's notes on the first build:

1. **No env is won by one companion** (envs 1 to 4 were: "the level can be soloed"). The
   proof is a test: a search over one companion's orders, the other only walking or waiting
   (no skill, no attack), up to the par plus 6 turns, finds no win. Both ways round.
2. **Every skill is needed** (env 6: "are the skills supposed to be mandatory? I just aggroed
   and went around"). The proof is a test too: the same search with one skill never used
   finds no win.
3. **A step the two do in the same turn, or one right after the other** (`../game-design.md`
   G5).
4. **The obvious first move is not the way** (stage 1's lesson: envs 4 and 6 rated 2 for it,
   env 11 a 4 for "dashing first will make you lose").
5. **What can kill you is on screen.** A door open only while its plate is held is drawn apart
   from a gate, and its HUD line says it crushes when let go (the exam: "how can i solve it?
   the door kills me?").

### The pair of skills, under the third pass's rules

| Skill | What one use does | What it is needed for here |
|---|---|---|
| **Ann's dash** | up to 3 cells in a line, over holes (2 wide at most), through Bob; what stops it (an enemy, a thing) is pushed 2 cells back, and an enemy is provoked: it goes after Ann. Rests 2 turns | crossing a hole 2 wide; moving a rock (a walk does not); drawing an enemy that notices nobody |
| **Bob's teleport** | 2 cells, else 1, through anything; the four cells around where he lands are electrified (an enemy stunned 1 turn, a lock lit). Rests 2 turns | crossing a wall 1 thick; lighting a lock behind walls |

Why there were a blink and a teleport, a charge and a rush (the owner's question): they were
the same motions with other effects. The blink was the exact teleport with an electrified
landing; the charge was a rush (a dash that did not fly over holes) with a push and a taunt.
Since the third pass the env has two motions, and a skill is a motion plus its effects.

### Research note

| Idea | Game | Source |
|---|---|---|
| Each one's tool opens the other's way (May's hammer, Cody's nails that hold doors and platforms) | It Takes Two, "The Shed" | <https://segmentnext.com/it-takes-two-the-shed> |
| An object holds a plate in place of a partner | Trine | <https://www.gamesradar.com/trine-review> (stage 2) |
| Two plates held at once | Portal 2 co-op | <https://en.wikipedia.org/wiki/Portal_2> (stage 2) |
| One holds the enemy's attention, the other strikes it from behind | World of Warcraft: Backstab "must be used from behind the target"; the enemy attacks whoever holds its threat | <https://vanilla-wow-archive.fandom.com/wiki/Backstab>, <https://warcraft.wiki.gg/wiki/threat> |
| Push an enemy into a hazard | Into the Breach | <https://www.ludo.guide/guide/into-the-breach/game-mechanics> (stage 1) |
| A door that closes on whoever stands in it | the owner, 2026-11-12 (stage 2) | |

### The envs

Sketches only: the cells are fixed in the build, until the two searches above pass. `1` Ann,
`2` Bob, `e` an enemy, `r` a rock, `p` `q` plates, `L` a lock, `G` a gate (open for good),
`D` a door open while its plate is held, `_` a pit, `X` the exit.

| # | Env (new name) | Idea | The way | Same turn | What must not work |
|---|---|---|---|---|---|
| 1 | `cur4_01_two_keys` (replaces 1 and 4) | the gate needs **three things in one turn**: the plate `p`, the plate `q`, the lock `L`. Two companions: the third is the rock | Ann's dash sends the rock onto `p`, from the one side that lines it up (the side she starts on pushes it into a corner). Ann stands on `q`; Bob teleports through the wall next to `L` | Ann on `q` the turn Bob's landing lights `L` | Ann alone: no light. Bob alone: the rock does not move for a walk. The rock pushed the wrong way (restart). Bob lighting `L` while Ann is off `q`: the light lasts one turn, nothing opens |
| 2 | `cur4_02_crushing_door` (replaces 2, 6 and 7) | a guard (99 hearts) stands in the corner of the only corridor to the exit and **notices nobody**. Only the crush of a held door beats it | Ann dashes at it from the corridor: provoked, it goes after her. She runs back through the door `D`, which Bob holds from `q`. The turn the guard is in the doorway, Bob steps off: crushed. Bob holds `D` again for Ann, then comes through the closed door by the teleport | Bob lets go of `q` the turn the guard is in the doorway, not the turn Ann is | Bob alone: nothing moves the guard; the corner leaves no landing past it. Walking into its sight: it does not notice. Letting go a turn early (Ann crushed: defeat) or late (it follows Ann into the dead end, and bumps her). Both on Ann's side with the door shut: only the teleport passes |
| 3 | `cur4_03_two_sides` (replaces 3) | the watcher (2 hearts) of stage 3, in a corridor. Its west side is reached only by Ann's dash (over a pit 2 wide), its east side only by Bob's teleport (through a wall). **Alone, a companion is always on the side it looks at** | one shows himself on its row: it looks at him for good. The other comes from the other side unseen and hits. Hurt, it searches again, sees the hitter beside it and looks at it: now the first one hits | the second hit the turn after the first, before the watcher bumps the one it looks at | each alone: it looks at the only side they can reach, and a hit from there does nothing. Waiting after the first hit: it bumps the hitter |
| 4 | `cur4_05_each_its_room` (kept, rated 3) | two rooms, a plate in each, held in the same turn | as built | both plates | as built |
| 5 | `cur4_09_exam` (replaces `cur4_08_exam`; a new name, since its rating was of another env) | envs 1, 2 and 3 in a row: the two keys open the hall, the crushing door clears the corridor, the watcher at its end | | three | each part's own |

```
1 two_keys (sketch)        2 crushing_door (sketch)     3 two_sides (sketch)
###############            ##########                   ##############
#1..r..p#######            #######X##                   #1.__....e..#.2#
#.......#..L.##            #######.##                   ##############
#..q....G....X#            #2q.D..1e##
#########..####            #.########
#########...2##            ##########
###############
```

### Questions this stage is meant to answer

1. Is a step in the same turn (envs 1 and 3) more fun than a division of roles (env 2: one
   lures, one times the door)?
2. Is the crush of a held door a puzzle, or a trick? (The owner's 2026-11-12 rule; env 2 rests
   on it.)
3. The watcher in a duo: does "one holds its gaze" read on screen without being told?
4. Each env has one way. Stage 1's crate (three ways) was asked for ("Multiple ways to solve
   the level"); a second way per env is for the pack's next envs, once these are rated.

### Stated plainly, before approval

- **Envs 1 and 3 make each skill needed by the map** (a rock no walk moves, a pit, a wall).
  That is the "dash ledge" and "teleport ledge" of `three_paths` again, the thing the
  curriculum was started to check. Env 2 makes the dash needed by a rule (only a provoke moves
  the guard), which is closer to what the owner asked.
- **The searches are new work.** The game has no copy of its whole state: the env saves
  snapshots, the gates live in the game. A test helper that copies both is needed before the
  first env is built. If it costs too much, the fallback is a script for every solo route I
  can think of, which proves less.
- **Env 3 has two risks the search will show:** Bob's landing next to the watcher stuns it
  (does a stunned watcher still notice him?), and Ann's dash pushes it 2 cells (along the
  corridor, towards Bob's side). If either gives a solo win, the map changes, not the rule.
- Env 2's guard has 99 hearts so that only the crush beats it; whether a "door that kills" an
  enemy is fun is question 2.
- Nothing here changes a rule of the env or the game except the drawing of the held door
  (rule 5).

## The first build (2026-11-12)

The eight envs below are what the pack holds today. Their skills were renamed in the third
pass (the charge is Ann's dash, the blink Bob's teleport); their maps and scripts are
unchanged, and the tests pass under the one movement rule.

**State then (rated): eight envs, rated 2 or 3; envs 1 to 4 are soloed by one
companion, and the exam was not won.** See "The owner's ratings". The owner approved this stage as a table in the plan of the second pass
(2026-11-12): the pair of skills and the list of envs. There was no separate brief. The owner
decided that this stage is **a pack that grows**, with one fixed pair of skills.

Play it from the `companions-loop` folder:

```bash
./build/Release/companions_loop.exe --pack curriculum4
```

One human gives both companions' orders each turn (Ann's, then Bob's). Each companion has the
attack (`x` then a direction) and one skill (`f` then a direction). The turn order is stage
3's: the companions act first, then the enemies.

No research note: the pair of skills comes from the plan, and nothing here was checked against
another game.

## The pair of skills (as first built)

| Skill | What one use does | Data (all of it existed in the env) |
|---|---|---|
| **Ann, the charge** | a rush of up to 3 cells in a line. What stops it (an enemy, a thing) is **pushed 2 cells back**. An enemy is also **provoked**: it goes after Ann. Rests 2 turns | skill `motion: rush`, `distance: 3`, `impact_push: 2`, `impact_tags: provoked`; the enemy's tag response `pursue` |
| **Bob, the blink** | a teleport of **exactly 2 cells**, through anything (a wall, a body, a hole). The four cells around where he lands are **electrified**: an enemy there is stunned, a lock there is lit. Rests 2 turns | skill `motion: teleport_exact`, `distance: 2`, `area: cross`, tag `electrified`; `tagStatus(electrified, stunned, 1)` |

What playing them showed, at the level of cells and turns:

- **The charge needs a run-up.** From the cell next to its target the rush is "blocked" and
  nothing is pushed. One free cell between is enough.
- **A push stops at the edge of a hole**, unless the level's holes swallow what is pushed
  into them (`holesSwallow`). With it, an enemy pushed into a hole is gone, and the hole stays
  a hole. So Ann cannot walk on along the line of her charge: the pit has to be a pocket
  beside the way.
- **A thing is pushed and never provoked** (the kit makes things immune to the tag).
- **The blink goes through any wall or door one cell thick.** Where that would skip an env,
  the door is two cells thick. Bob can also blink past an enemy that bars a corridor.
- **A stun of 1 leaves the time for one hit.** The enemy loses the turn of the landing and
  the next one; a hit lands in that next turn only.
- **A provoked enemy that notices nobody** (the guard of env 2) goes after Ann and keeps her
  only if it keeps its target (`keeps_target`). Without it, it drops her the turn after.

The vocabulary has `skillHasTag(?s, takesAggro)` and `skillHasTag(?s, teleport)`. It has no
word for the push, for a rush (the charge does not cross a hole, so it is no `dash`), for a
lock, or for "it goes after the closest". The envs' `.htn` files say so in comments.

## The envs

Each env has a builder in companions-loop (`tools/levels/build_<env>.js`, kit function
`duoFightLevel` in `tools/levels/curriculumkit.js`) and a test in
`tests/integration/CurriculumTest.cpp` (`Curriculum4Test`). "Wins in" is the tested script
that wins without a companion being hit. Each test also plays what must not work.

| # | Env | Parts | What it shows | Wins in | What must not work (tested) | Rating |
|---|---|---|---|---|---|---|
| 1 | `cur4_01_charge_pushes` | 1, Ann's | the brute (99 hearts) bars the corridor: charged, it falls into the pit behind it. Then the rock: charged, it lands on the plate and holds the door | 17 | Bob alone: he blinks past the brute, cannot move the rock, and the door is too thick to blink through. Ann's attack: 1 of 99 hearts | **2** |
| 2 | `cur4_02_charge_taunts` | 1, Ann's | the guard (99 hearts) in the doorway notices nobody. Charged, it goes after Ann for good and leaves the doorway: Bob walks through, Ann goes round it | 25 | Bob alone: he blinks past the guard, Ann stays behind | **2** |
| 3 | `cur4_03_blink_stuns` | 1, Bob's | two armoured guards (1 heart, hurt only while stunned) in a closed vault. Bob lands between them through the wall: both stunned, one hit. He jumps over the second by the blink, stuns it again, hits | 8 | a turn wasted after the landing: they wake, nothing hurts them, Bob goes down | **2** |
| 4 | `cur4_04_blink_lights` | 1, Bob's | a lock walled in. Bob lands next to it: lit, the gate opens for good | 18 | Ann's charge at the wall: blocked. Bob's blink at the gate: too thick | **2** |
| 5 | `cur4_05_each_its_room` | 2 | two rooms side by side: Ann charges the brute into the pit, Bob blinks through the wall. Each ends on a plate; **both plates held in the same turn** open the gate | 14 | Bob blinks into Ann's room and holds her plate: one plate at a time opens nothing | **3** |
| 6 | `cur4_06_keeps_target` | 2 | the guard (99 hearts, notices within 3) **keeps the one it is after**. Charged, it is Ann's: Bob waits by the doorway and walks past it | 29 | (the pair: see env 7) | **3** |
| 7 | `cur4_07_takes_closest` | 2 | the same hall, one thing changed: the guard goes after **the closest**. Bob has to stay the further one until the guard is deep in the hall | 29 | env 6's script: the guard turns on Bob by the doorway; both go down | **3** |
| 8 | `cur4_08_exam` | 3 | (1) the rock charged onto the plate and the lock lit by the blink open the gate. (2) Bob holds a door from its plate, Ann walks through, Bob blinks through the closed door. (3) The warden (2 hearts, hurt only while stunned): Bob lands next to it while Ann stands next to it, and **both hit in the same turn** | 17 | without the stun: nothing hurts it. One hit in the stun: it wakes with a heart left. Without Bob on the plate: Ann does not pass | **2**, not won |

Map sketches (`1` Ann, `2` Bob, `e` an enemy, `r` a rock, `p` `q` plates, `L` a lock, `D` a
door open while its plate is held, `G` a gate that opens for good, `_` a pit, `X` the exit):

```
1 the charge pushes        2 the charge taunts     3 the blink stuns     4 the blink lights
################           ###############         #############         ###############
#1..e._#########           #......#......#         #....#a.....#         #1...#.L#.....#
#2..#.##########           #......#......#         #2...#......#         #2...#######..#
#...#..r.p######           #1.....e....XX#         #1...#b.....#         #....GG.....XX#
#...#.....DD.XX#           #2.....#......#         #############         ###############
################           #......#......#
                           ###############

5 each its room            6, 7 whose enemy is it  8 exam
###############            ###############         #################
#1..e._########            #......#......#         #1..r.p###......#
#####...pGG...#            #......#......#         #...GG...D....w.#
###########.XX#            #......#......#         #2..#.L#q#......#
#2..#...qGG...#            #1.....e....XX#         #################
###############            #......#......#
                           #......#......#
                           #2.....#......#
                           ###############
```

## Stated plainly, before the owner plays them

- **Six of the eight envs have no synchronized step.** `../game-design.md` G5 asks that every
  way has a step the two companions do in the same turn. Only env 5 (both plates) and env 8
  (the plate and the lock; the two hits in one stun) have one. Envs 1 to 4 show one skill
  each, and the other companion walks behind. Envs 6 and 7 are a division of roles (Ann
  draws, Bob passes), not a synchronized step.
- **Env 3 gives Ann nothing to do.** The vault is closed and the goal is the two guards.
- **Envs 1 and 4 are tutorial-size.** In env 1 the first key of the script is the charge.
- **The pair 6 and 7 has the weakness of stage 3's pair 11 and 12, the other way round.** The
  careful script wins both; only the careless one tells them apart. And when both companions
  are equally close, which one the guard takes is not shown on screen.
- **The exam's last room does not force the pair.** Played: Bob alone stuns the warden twice
  (env 3's way) and wins in 20 turns instead of 17, while Ann stands by and loses a heart.
  The two hits in one stun are only the faster and unhurt way. This is not a test. And the
  charge is not needed there: the plan's "one skill sets up the other's" became "the blink
  sets up both attacks".
- The log says "lock is stunned for 1 tick." when a lock is lit: true to the rule (the tag
  gives the status), and odd to read.

## The owner's ratings (2026-11-12)

Read from `companions-loop/assets/packs/curriculum4.ratings.jsonl`. The notes are the owner's
words.

| Env | Rating | The owner's note |
|---|---|---|
| 1 charge_pushes | 2 | "the level can be soloed by companion 1" |
| 2 charge_taunts | 2 | "solo by companion 1" |
| 3 blink_stuns | 2 | "soloed by companion 2. blink should blink to the furthest legal point, even blinking at the same place is valid" |
| 4 blink_lights | 2 | "soloed by companion 2. Look at how movement used to be handled. You check where all the companions are going to land. if there is no conflict, it's good. Otherwise, you backtrack the companions in conflict, one at a time. Note that this means that companions are allowed to follow each other, to do a conga line (should they be at least 4) and to do it walking or with movement skills. Make it generic, a single umbrella for all movements, from the arrow or the skills" |
| 5 each_its_room | 3 | |
| 6 keeps_target | 3 | "are the skills supposed to be mandatory? I just aggroed and went around" |
| 7 takes_closest | 3 | |
| 8 exam | **2, not won** | "how can i solve it? the door kills me?" |

What the notes ask:

- **No env of a duo stage may be soloed.** "Stated plainly" warned of it for envs 1 to 4; the
  owner's 2s confirm it is a fail, not a weakness (`../game-design.md`: no companion wins
  alone). Envs 1 to 4 must be rebuilt so that each needs both companions, or merged into envs
  that do.
- **A skill the env does not need is a fail too** (env 6: the guard was drawn by walking into
  its sight, without the charge). This is stage 1's lesson again: a level whose obvious route
  is the right one.
- **The blink lands on the furthest legal cell, up to 2**: 2 if it is free, else 1, else
  where Bob stands (a valid use). Today it is "exactly 2 or not at all", the rule of stage 1's
  teleport (env 7 of stage 1, rated 4, rests on it; whether the exact teleport stays as a
  second kind is the owner's to say).
- **One rule for every movement.** Every companion's landing is computed (walk, dash, rush,
  teleport, blink); where no two conflict, all land; where some do, the conflicting ones are
  sent back one at a time until none conflicts. Companions may follow each other, a conga
  line of any length, walking or by a skill. What the env does today (PufferLib
  `base_env.h`, the motion phase): the moves resolve in layers, teleports first, then dashes,
  then walks, then forced moves, then slides. Only the walk layer has the chains ("a walk
  into a cell succeeds only if its occupant leaves; chains and rings of 3 or more move"); a
  teleport or a dash onto a cell that another companion is leaving is not resolved that way.
- **The exam's door.** The tested way: Bob stands on the plate `q`, Ann walks through the
  door `D` and on; then Bob steps off (the door closes behind Ann) and blinks through the
  closed door (one cell thick, the blink covers 2). The door kills whoever stands in the
  doorway in the turn its plate is let go, which is also the turn Bob steps off: Ann in the
  doorway that turn is crushed, and Bob cannot walk after her. The owner's play was not
  recorded beyond the rating, so which of the two happened is not known. The frame does not
  warn that a held door will close.

## What differs from the plan

| The plan | What was built | Why |
|---|---|---|
| env 1: "push a crate over a gap onto a plate" | the rock is pushed along the floor onto a plate | a push does not fly over a hole: it stops at its edge, or the hole swallows the thing |
| env 3: "one hit before they wake" | one hit on the first guard; the second is stunned again by a second blink | a stun of 1 leaves one hit, and there are two guards |
| env 8: "solo rooms, a split, a held door, a last room where one skill sets up the other's" | three parts, see the table | see "stated plainly" |

## Not built

- A push over a gap (a new rule for the env).
- The diagonals around Bob's landing ("within 1 cell" is the four neighbours, as the plan said).
- An env where the charge sets up the blink (a guard pushed to where Bob can land next to it).
- More envs: the pack is meant to grow from the owner's ratings.

## Questions the stage is meant to answer

The owner's ratings and notes answer these. Nothing here is decided.

1. Is one skill with several effects (move, push, taunt; move, stun, light) readable in play,
   or should the effects be learned one env at a time, as here?
2. Is the blink through walls too strong? It skips every door one cell thick.
3. Keeps its target, or takes the closest: which one makes luring fun? (Envs 6 and 7; stage
   3's envs 11 and 12 asked the same of the leash.)
4. Should every env of a duo stage have a synchronized step (G5), or are role envs fine as
   steps towards one?

## What was checked, and what was not

- Each env was played in the real game from key scripts; the scripts are tests
  (`Curriculum4Test`, 8 tests), and the pack is played through the pack player
  (`CurriculumPackTest.Stage4PlaysThrough`). The game's suite has the same 12 known failures
  as before the curriculum (934 tests).
- No env rule is new in this stage: the skills, the push, the taunt, the lock and the gates
  are data the env already had.
- **Not checked: whether any env is fun.** Only the owner's rating says that.
- Not checked: a blind play of any env; whether a first-time player finds the ways.
