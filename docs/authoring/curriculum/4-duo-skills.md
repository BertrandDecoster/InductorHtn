# Stage 4. Two companions, one skill of several effects each

**State (2026-11-12, third pass): a brief for the owner's approval, revised once the same day
after it was checked against the game. Nothing of it is built.** The pack `curriculum4` still
holds the first build (eight envs, rated 2 or 3, described under "The first build"), with the
skills renamed: the charge is Ann's **dash**, the blink Bob's **teleport**. The brief below
replaces envs 1 to 4, 6, 7 and the exam; env 5 stays.

## The brief (for approval)

### What the check of the first version found

The first version of this brief was read against the env's code and played against the real
game before approval. What changed because of it:

| Found | How | What it changes below |
|---|---|---|
| **A held door crushes an enemy too**, and the first exam is won that way: Ann draws the warden back to the door Bob holds, Bob steps off the plate, the warden is crushed. No stun is used | played; `Curriculum4Test.AHeldDoorCrushesAnEnemy` (companions-loop) | env 2 rests on a tested rule; the exam's last enemy must not reach the door (or it is a second way: question 6) |
| **The door closes as the turn ends, after the enemies moved.** So the plate is let go in the turn the enemy **steps into** the doorway: when it is still drawn one cell before it, with its mark pointing in. An enemy that moves one turn in two is still in the doorway the turn after. A turn early, the door closes in front of it and nothing is lost | the same test | env 2's row says which turn; rule 5 |
| **An open held door is drawn as plain floor.** The header says "door: OPEN (while held)", and nothing says that it crushes, or when | the frame the game prints | rule 5 |
| **Between two companions the watcher narrows on the closest one, and of two equally close on the one it already had.** The first version said it turns to whoever hit it | `TestAWatcherBetweenTwoKeepsItsNarrowViewOnTheOneItHad` (the env) | env 3 has two ways, and neither has a step in the same turn |
| **Bob's teleport passes the watcher's body.** In a straight corridor he lands behind it and stuns it, hits, and does it again: a win alone. "Alone, a companion is always on the side it looks at" was false for Bob | the env's teleport rule (through any body), read, not played | env 3 is redrawn: the watcher holds its post in a nook, with a wall behind it on Bob's line |
| Two sketches contradicted their text: in env 2 Ann stood on the corner under the exit and the guard in a dead end; in env 1 the dash from Ann's start left the rock one cell short of the plate, and a second dash put it on | read | both redrawn; the rows now have one width |
| **Bob's stun was used by no env**, and the first exam's "both hit in the same stun" was dropped. It was the one step that a rule forces into one turn | read | a new env 4, `one_stun` |
| The two searches were nearly one: "one companion alone, the other only walks" is "the other's skill is never used", minus the attack | read | one search per skill |
| The pack's titles and goal lines on screen still said "charge", "blink" and "exactly 2 cells" (the envs were not rebuilt after the builders changed) | the frame | rebuilt (companions-loop `6c5e02a`); nothing to decide |

### What the ratings ask, and the rules for every env of this stage

From the owner's notes on the first build:

1. **No env is won without both skills.** Envs 1 to 4 were soloed ("the level can be soloed"),
   and env 6 was won without the dash ("are the skills supposed to be mandatory? I just
   aggroed and went around"). The proof is a test, one search per skill: over both
   companions' orders, with that skill never used, up to the par plus 6 turns, no win is
   found. A companion that wins alone does not use the other's skill, so this covers "no
   companion wins alone" too. **The owner's note on env 6 is a question, not a rule: whether
   every env must need each skill is question 4.**
2. **A step the two do in the same turn, or a role one holds while the other acts**
   (`../game-design.md` G5: "both companions stand on a plate, or one does X and, within a
   frame or two, the other does Y"). Each env's row says which of the two it has. Only env 4
   has a step that a rule forces into one turn.
3. **The obvious first move is not the way** (stage 1's lesson: envs 4 and 6 rated 2 for it,
   env 11 a 4 for "dashing first will make you lose").
4. **What can kill you is on screen.** A door open only while its plate is held is drawn as a
   door when it is open too (today its cells are plain floor). Its HUD line says: "closes
   when the plate is let go, as the turn ends: what stands in it is crushed". This is the
   only change to the game in this brief (the exam: "how can i solve it? the door kills
   me?").

### The pair of skills, under the third pass's rules

| Skill | What one use does | What it is needed for here |
|---|---|---|
| **Ann's dash** | up to 3 cells in a line, over holes (2 wide at most), through Bob; what stops it (an enemy, a thing) is pushed 2 cells back, and an enemy is provoked: it goes after Ann. Rests 2 turns | crossing a pit 2 wide (envs 3, 4); moving a rock (a walk does not; env 1); drawing an enemy that notices nobody (env 2) |
| **Bob's teleport** | 2 cells, else 1, through anything (a wall, a body); the four cells around where he lands are electrified (an enemy stunned 1 turn, a lock lit). Rests 2 turns | crossing a wall or a closed door 1 thick (envs 2, 3); lighting a lock behind a wall (env 1); the stun (env 4) |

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
| Two hits in the one turn a stun leaves | the first build's exam (its last room) | **no source game checked** |

### The envs

Sketches only: the cells are fixed in the build, when the search of rule 1 passes. `1` Ann,
`2` Bob, `e` an enemy, `r` a rock, `p` `q` plates, `L` a lock, `G` a gate (open for good),
`D` a door open while its plate is held, `_` a pit, `X` the exit.

| # | Env (new name) | Idea | The way | Same turn, or a held role | What must not work |
|---|---|---|---|---|---|
| 1 | `cur4_01_two_keys` (replaces 1 and 4) | the gate needs **three things in one turn**: the plate `p`, the plate `q`, the lock `L`. Two companions: the third is the rock | Ann walks above the rock and dashes down: it lands on `p`. She stands on `q`. Bob teleports through the hall's wall and lands next to `L` | **held role**: Ann stands on `q`, and waits there, until Bob's landing lights `L`. Not a timed step: she can wait as long as he needs | the dash from where Ann starts (she is on the rock's row): the rock ends against the east wall, where no dash moves it back (restart). Bob lighting `L` while Ann is off `q`: the light lasts one turn, nothing opens. Bob in the room on a plate: nobody lights `L` |
| 2 | `cur4_02_crushing_door` (replaces 2, 6 and 7) | a guard (99 hearts) stands on the corner of the only corridor to the exit and **notices nobody**. Only the crush of a held door beats it | Ann dashes at it: provoked, it goes after her. She walks back through the door `D`, which Bob holds from `q`. **The turn the guard steps into the doorway** (drawn one cell before it, its mark pointing in), Bob steps off `q`: the door closes as the turn ends, on the guard. Bob holds `D` again for Ann, then comes through the closed door by the teleport | **same turn**: Bob steps off `q` in the turn the guard steps in. With a guard that moves every turn it is one turn exactly, and it is also the turn Ann steps out of the doorway. With one that moves one turn in two there are two turns (the build picks; I would start with every turn) | Bob alone: nothing moves the guard, and his teleport finds no cell past it (a wall behind it, the corridor on a diagonal). Walking into its sight: it does not notice. Letting go a turn early: Ann is in the doorway, crushed, defeat. A turn late: it is through, and bumps Ann in the dead end. Both on the exit's side with the door shut: only the teleport passes. To check in the build: the guard drawn onto `q` holds the door with its own body |
| 3 | `cur4_03_two_sides` (replaces 3) | the watcher (2 hearts) of stage 3 **holds its post** in a nook: a wall behind it on Bob's line, a wall behind it on Ann's. Its north side is reached only by Ann's dash (a pit 2 wide), its east side only by Bob's teleport (a wall) | **two ways.** (a) Ann dashes in and stays next to it: its narrow view is on her. Bob hits it from the east, twice: both are next to it, so it keeps the one it had. (b) Ann shows herself from the top of the column and stays there. Bob hits once: it turns on him, the closest. Ann dashes in and hits it from the north | **held role**, no step in the same turn: one stays in its narrow view while the other hits | each alone: Ann is always in the narrow view she caused. Bob, with Ann out of sight: it narrows on him as he lands, and his hits do nothing; his teleport cannot pass it (a wall behind it). A straight corridor (the first version): Bob jumps through it and wins alone |
| 4 | `cur4_04_one_stun` (new; the first exam's last room) | the warden (2 hearts) is **hurt only while stunned, and a stun leaves the time for one hit each**. It sees within 3 cells (a wall hides Bob), and its bump takes both of a companion's hearts | Bob comes through the wall, Ann over the pit, **in the same turn**: both land next to it, stunned by Bob's landing. The turn after, both hit: beaten before it wakes | **same turn, forced by a rule**: the two landings in one turn, then the two hits in the next. The one movement rule lands a dash and a teleport together | Bob alone: one hit, then it wakes on him in a dead end, his teleport resting. Ann alone: no stun, nothing hurts it. Ann a turn early: noticed and bumped, a pit behind her. Ann a turn late: her hit lands on a warden that woke |
| 5 | `cur4_05_each_its_room` (kept, rated 3) | two rooms, a plate in each, held in the same turn | as built | **held role**: both plates | as built. The search of rule 1 runs on it too; if it fails, it is redrawn |
| 6 | `cur4_09_exam` (replaces `cur4_08_exam`; a new name, since its rating was of another env) | envs 1, 2 and 4 in a row: the two keys open the hall, the crushing door clears the corridor, the warden of one stun at its end. The watcher stays out: it holds a nook, and a fourth part makes the exam long | | two | each part's own; and the warden must not be able to walk back into the held door (the first exam is won that way), unless question 6 says it may |

```
1 two_keys (sketch)        2 crushing_door (sketch)     3 two_sides (sketch)     4 one_stun (sketch)
################           ##########                   ###########              ###########
#.......########           ######XX##                   #1...######              #1__.e.#.2#
#1...r..#.L....#           #######.##                   ####_######              ###########
#.......G....XX#           #2q.D.1e##                   ####_######
#.q..p..########           #.########                   ####.######
#########.2.####           ##########                   ####e..#.2#
################                                        ###########
```

What the sketches are drawn to show:

- **1.** Ann starts on the rock's row. Dashing right sends the rock 2 cells east, against the
  wall: nothing pushes it west again. From the cell above it, the dash sends it 2 cells down,
  onto `p`. Bob teleports up through the hall's south wall and lands under `L`.
- **2.** The guard is on the corner under the corridor. Bob's plate and the cells behind him
  are the dead end.
- **3.** The watcher sees its column and its row. Ann is seen when she steps on the top of
  the column; Bob when he lands east of the wall.
- **4.** Ann is 4 cells from the warden, out of its notice; her dash lands her next to it.
  Bob's landing cell is the dead end between the warden and the wall he came through.

### Questions this stage is meant to answer

1. Is a step in the same turn (envs 2 and 4) more fun than a role held while the other acts
   (envs 1, 3 and 5)?
2. Is the crush of a held door a puzzle, or a trick? (The owner's 2026-11-12 rule; env 2 rests
   on it.)
3. The watcher in a duo: does "one stays in its narrow view" read on screen without being
   told?
4. **Must every env need each skill, or only both companions?** If each skill must be needed
   in each env, most envs keep a pit or a wall that only one skill passes (see below). If
   only both companions must be needed, the pits and walls can go, and a skill is then the
   short way, not the only one.
5. Each env has one way, env 3 two. Stage 1's crate (three ways) was asked for ("Multiple ways
   to solve the level"); a second way per env is for the pack's next envs, once these are
   rated.
6. In the exam, may the last enemy be drawn back into the held door? It needs both companions
   (one draws, one lets go), and it skips the stun.

### Stated plainly, before approval

- **Envs 1, 3 and 4 make a skill needed by the map** (a rock no walk moves, a pit, a wall).
  That is the "dash ledge" and "teleport ledge" of `three_paths` again, the thing the
  curriculum was started to check. Two needs come from a rule: env 2's dash (only a provoke
  moves the guard) and env 4's teleport (only its stun lets the warden be hurt). The other
  skill of each is needed by the map: in env 2 the teleport passes the door Bob held, in
  env 4 the dash crosses the pit. Question 4 is about this.
- **Env 4 closes Bob's second stun with numbers and a dead end**: a bump of 2 on 2 hearts, a
  landing cell he cannot leave while the teleport rests. The rule (one hit each per stun)
  makes two companions the fast way; the room makes them the only way. If the search finds
  Bob winning alone, the room changes.
- **Env 3's watcher is no threat**: it holds its post, so it bumps nobody. It has to: a
  watcher that walks leaves the nook, and Bob's teleport then passes it. It is a puzzle
  about its two states, not a fight.
- **Env 3 was checked at the level of the rule, not played**: the test shows what the
  watcher does between two companions, in an arena. That its narrow view still guards it
  while it is stunned is read in the code, not played. No duo level with a watcher exists.
- **Env 1's "same turn" is a wait.** Three things in one turn is true, and Ann can stand on
  `q` for as long as Bob needs. Its puzzle is the rock's side.
- **The search is new work.** The game has no copy of its whole state: the env saves
  snapshots, the gates live in the game. A test helper that copies both is needed before the
  first env is built. If it costs too much, the fallback is a script for every route without
  one skill that I can think of, which proves less.
- Env 2's guard has 99 hearts so that only the crush beats it; whether a "door that kills" an
  enemy is fun is question 2.
- Nothing here changes a rule of the env or the game except the drawing of the held door and
  its HUD line (rule 4).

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
- **Found after the ratings: the exam has a way without the stun.** Ann walks through the
  held door, the warden notices her and follows her back, and Bob steps off the plate the
  turn it steps into the doorway: "Warden is crushed by the door", a win in 21 turns
  (`Curriculum4Test.AHeldDoorCrushesAnEnemy`). The warden moves one turn in two, so the turn
  after works too. The goal line says "only while stunned is it hurt", and the door does not
  ask.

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
