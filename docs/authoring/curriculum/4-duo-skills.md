# Stage 4. Two companions, one skill of several effects each

**State (2026-11-12): the brief below, in its fourth version, was approved by the owner, and
its six envs are built. None is rated yet.** The pack `curriculum4` holds them; the first
build's eight envs (rated 2 or 3, described under "The first build") are gone but env 5,
`each_its_room`, which keeps its rating of 3.

Play it from the `companions-loop` folder:

```bash
./build/Release/companions_loop.exe --pack curriculum4
```

One human gives both companions' orders each turn (Ann's, then Bob's). Each has the attack
(`x` then a direction) and one skill (`f` then a direction): Ann's dash, Bob's teleport.

## As built (2026-11-12)

The owner's answer to the brief's three open points: "1 yes 2 yes 3 it's ok, we'll figure out
later". So: the brief is approved; `one_stun` keeps "hurt only while stunned"; the second
word for the stun is not picked, and nothing here waits for it.

### The envs

Each env has a builder in companions-loop (`tools/levels/build_<env>.js`) and a test in
`tests/integration/CurriculumTest.cpp` (`Curriculum4Test`). "Wins in" is a tested script in
which no companion is hit. It is a way that works, not the least number of turns.

| # | Env | Wins in | The ways (tested) | What must not work (tested) |
|---|---|---|---|---|
| 1 | `cur4_01_two_keys` | 18 | one: the rock dashed from above onto its plate, Ann dashes onto hers in the turn Bob lands next to the lock | the dash at hand, from where Ann starts: the rock ends against the east wall. Then Ann on her plate and the lock lit: "the gate needs every plate and lock at once" |
| 2 | `cur4_05_each_its_room` | 14 | one, as first built | Bob in Ann's room: one plate at a time |
| 3 | `cur4_02_two_sides` | 8 | one, and either may be seen first (two scripts): the other hits, the watcher turns on that one, the first hits | the one it looks at: "its guard takes the hit", 2 hearts left |
| 4 | `cur4_03_one_stun` | 3 | one: both land in turn 2, both hit in turn 3 | Ann a turn late: the warden wakes with 1 heart, she goes down. No stun: nothing hurts it. Bob by the wall is not seen |
| 5 | `cur4_04_shield_reforms` | 7 and 8 | **two.** The far end (7): Ann breaks the shield at the west end; both hit in the one turn it has no protection, Ann from the lower row, Bob from the alcove. The stun (8): Ann breaks it, Bob lands next to it on its way and hits it twice | a hit on the shield: nothing. Ann at the far end without Bob: one hit, and at its pylon it has 2 hearts again |
| 6 | `cur4_09_exam` | 49 | envs 1, 4 and 5 in a row; the tested script takes the keeper by the far end | Ann at the warden without Bob: nothing hurts it |

The maps as built (`1` Ann, `2` Bob, `e` an enemy, `r` a rock, `p` `q` plates, `L` a lock,
`G` a gate, `R` the keeper's pylon, `_` a pit, `X` the exit):

```
1 two_keys                 3 two_sides        4 one_stun       5 shield_reforms
################           ###########        ###########      ##########
#.......########           #1...######        #1__.e.#.2#      #####.####
#.......########           ####_######        ###########      #..e...R##
#.1..r..#.L....#           ####_######                         #.....####
#.......G....XX#           ####.######                         #1###2####
#.q..p..########           ####e..#.2#                         ##########
#########.2.####           ###########
################

6 exam
##############################
#.......#################.####
#.......#######.....#..e...R##
#.1..r..##L####.###.#.....####
#.......G....__.e.#...###.####
#.q..p..######################
#########.2.........##########
##############################
```

### No env is won by one companion: what the searches found

Rule 2 of the brief, as a search in the real game. The kit builds each env twice more, with
one companion taken out (`<env>_alone_ann`, `<env>_alone_bob`; not in the pack). The search
(`tests/support/AloneSearch.hpp`) plays every order the one left can give (wait, 4 steps, 4
attacks, 4 uses of the skill), turn after turn, each time from the env's start, and keeps
one script per state of the env. The depth is the env's par plus 6, or more.

| Env | Turns searched | Ann alone | Bob alone |
|---|---|---|---|
| `two_keys` | 24 | no win (48 466 states, 405 513 plays, 12 minutes) | no opening of the gate (7 472 states, 63 441 plays) |
| `each_its_room` | 20 | no win (11 792 states, 94 068 plays) | no win (3 653 states, 28 350 plays) |
| `two_sides` | 16 | no win (2 778 states, 33 202 plays) | no win (2 943 states, 31 434 plays) |
| `one_stun` | 10 | no win (116 states, 1 365 plays) | no win (256 states, 2 977 plays) |
| `shield_reforms` | 14 | no win (5 967 states, 57 785 plays) | no win (10 048 states, 103 597 plays) |

What the searches are, and are not:

- They are `Curriculum4AloneTest.DISABLED_*`: minutes each, so they are run by hand and not
  with the suite. A change to an env's builder needs its two searches run again.
- **The exam is not searched** (too large). Its three parts are, each in its own env, and
  the exam's rooms are not cell for cell those envs.
- In `two_keys` and `each_its_room` the search leaves out the attack: nothing there can be
  defeated, and each heart taken off a rock (99 hearts) would be one more state.
- In `two_keys` with Ann taken out, Bob stands on the exit's side of the gate. So that
  search asks whether he opens the gate, not whether he reaches the exit.
- Two scripts that leave the env in the same state count as one. The state is the env's;
  what the game keeps on top (a gate that opened for good) shows in it as open cells.
- The same search on stage 3's env 21 found its least: **9 turns** (its tested script takes
  10).

### What differs from the brief

| The brief | As built | Why |
|---|---|---|
| env 1: Ann starts on the rock's row, 4 cells from it | she starts 2 cells from it | played: a dash that uses its whole distance slams nothing, so from 4 cells the rock did not move, and the move at hand was no trap |
| env 4: the warden "sees within 3 cells (a wall hides Bob)" | it has sight (a wall stops it) | played: built with a range, it noticed Bob through the wall |
| env 5: two corridors, an alcove above and one below | one corridor, an open row under it, one alcove | played: with two corridors Ann was one turn short of the far end's hit. She runs along the open row; Bob waits in the alcove |
| env 5, the stun: "paused 2 turns, hit twice" by the two | Bob lands, and hits it twice himself; Ann's part is the break | played: the tested script. Whether Ann can take one of the two hits was not tried |
| the keeper: "an FSM state and an agent param" | three agent params (`shield_protection`, `shield`, `protection`), and its round sends it to its first cell when the shield is broken | the smallest change to the env that does it (PufferLib `a19c8350`) |
| rule 7: an enemy's protection shows its turns left | the keeper's line says "its shield holds", "shield broken, protection: N more turns" or "shield broken, no protection" | as asked. **No line in the log** says that the shield broke or is back: the keeper's line and "Ann slams into keeper." tell it |
| rule 7: an open held door is drawn, and says it crushes | drawn `][`; its gate line says "let go, it closes as the turn ends and crushes what stands in it" | as asked. No env of this stage has one; it shows in stage 2 (`cur2_02_hold_door`) |
| the exam: "the two keys open the hall, the warden, the keeper" | Bob goes back through the wall and round by a lower corridor to land east of the warden | the gate lets Ann through; Bob's side of the warden needed its own way in |

### Stated plainly, before the owner plays them

- **The word "shield" is on screen for two things**: the keeper's, and the front guard of
  stage 3's env 8 ("shield left"). The owner's to settle.
- **Env 4 is 3 turns long** and has one way. It is the pack's plainest env.
- **In env 5's stun, Ann stands by after the break.** Both are needed (the search), but it
  is "one after the other", and the second part is all Bob's.
- **The exam is long (49 turns)** because of the walks between its rooms, and its tested
  script waits 7 turns for the keeper to come round.
- **Not tested as scripts**: breaking the keeper's shield near its pylon (it is whole again
  before its protection ends), and standing in its way. The searches cover them for one
  companion; two companions standing in its way were not tried.
- **My readings of the watcher's rule** (a stunned watcher turns too; a walking one keeps
  walking) decide nothing in env 3, as the brief said.

### What was checked, and what was not

- Every env is played in the real game from key scripts; the scripts are tests
  (`Curriculum4Test`, 8 tests; `Curriculum2Test.AHeldDoorThatIsOpenIsDrawn`), and the pack is
  played through the pack player (`CurriculumPackTest.Stage4PlaysThrough`). The game's suite:
  936 tests, the same 22 known failures as before (`three_paths`, the lenses, the plan
  validator, ElementsDuo's ram). The env's: 33 suites pass.
- The env's new rule, the keeper, has its tests there (`tests/test_behaviours.cc`), and so
  has the owner's rule that a tag counts down on a stunned enemy.
- **Not checked: whether any env is fun.** Only the owner's rating says that.
- Not checked: the colours on a real console, the live keyboard beyond the keys stages 1 to
  3 already use, a blind play of any env.

## The brief (approved 2026-11-12)

Kept as it was approved. Where the build differs, the table above says so.

### What the check of the first version found

The first version of this brief was read against the env's code and played against the real
game before approval. The last column is what the second version did with each finding; its
env numbers, rules and questions are that version's, and the owner's answers (next section)
changed some of them again.

| Found | How | What the second version did |
|---|---|---|
| **A held door crushes an enemy too**, and the first exam is won that way: Ann draws the warden back to the door Bob holds, Bob steps off the plate, the warden is crushed. No stun is used | played; `Curriculum4Test.AHeldDoorCrushesAnEnemy` (companions-loop; gone with that exam, the rule stays in `ComboRulesTest.AGateOpenWhileHeldCrushesAnEnemyInItsDoorway`) | env 2 rests on a tested rule; the exam's last enemy must not reach the door (or it is a second way: question 6) |
| **The door closes as the turn ends, after the enemies moved.** So the plate is let go in the turn the enemy **steps into** the doorway: when it is still drawn one cell before it, with its mark pointing in. An enemy that moves one turn in two is still in the doorway the turn after. A turn early, the door closes in front of it and nothing is lost | the same test | env 2's row says which turn; rule 5 |
| **An open held door is drawn as plain floor.** The header says "door: OPEN (while held)", and nothing says that it crushes, or when | the frame the game prints | rule 5 |
| **Between two companions the watcher narrows on the closest one, and of two equally close on the one it already had.** The first version said it turns to whoever hit it | `TestAWatcherBetweenTwoKeepsItsNarrowViewOnTheOneItHad` (the env) | env 3 has two ways, and neither has a step in the same turn |
| **Bob's teleport passes the watcher's body.** In a straight corridor he lands behind it and stuns it, hits, and does it again: a win alone. "Alone, a companion is always on the side it looks at" was false for Bob | the env's teleport rule (through any body), read, not played | env 3 is redrawn: the watcher holds its post in a nook, with a wall behind it on Bob's line |
| Two sketches contradicted their text: in env 2 Ann stood on the corner under the exit and the guard in a dead end; in env 1 the dash from Ann's start left the rock one cell short of the plate, and a second dash put it on | read | both redrawn; the rows now have one width |
| **Bob's stun was used by no env**, and the first exam's "both hit in the same stun" was dropped. It was the one step that a rule forces into one turn | read | a new env 4, `one_stun` |
| The two searches were nearly one: "one companion alone, the other only walks" is "the other's skill is never used", minus the attack | read | one search per skill |
| The pack's titles and goal lines on screen still said "charge", "blink" and "exactly 2 cells" (the envs were not rebuilt after the builders changed) | the frame | rebuilt (companions-loop `6c5e02a`); nothing to decide |

### The owner's answers (2026-11-12), and what they change

The owner read the table above and the second version's questions. In the owner's words where
quoted:

- **What a companion has.** "In each env, you always have 2 skills, the first one being your
  attack (which can be improved later)."
- **What a good env needs.** "Trivial curriculum can be solved with a single skill (or no
  skill, see the very first). But the 'good' envs at the end of the curriculum need two
  things: first both companions must work in tandem to win, no soloing the env. Also, there
  must be different ways to solve the env." So the second version's rule "no env is won
  without both skills" is dropped: **both companions are needed, not each skill.**
- **Doors.** "The vast majority of time, doors delimit areas, and no one wanders from an area
  to another." A door that closes kills the agent on it: the rule stays, as a blocker inside
  an area. "You can drop the fact that you use doors to crush": `crushing_door` leaves the
  pack, and no env uses the crush as a way.
- **The stun.** "A stun introduces a pause in the behavior, but not a pause in how tags
  cooldown." The owner's uses of it:
  1. **A window.** "The NPC is invincible until it does X. When it does X, it's invincible
     for another reason for F frames, and it returns to its state after F frames. So if you
     put a stun, you have a small window." The example: "the boss has a shield and when the
     shield breaks, the boss erects a protection and works to reform the shield, e.g. by
     walking to the recharge point."
  2. **Two that keep each other safe.** "There are 2 minibosses that cast a protective spell
     on each other." Any other way of breaking their synchronization works too.
  3. **Out of step with the environment.** "A regular env damage (lava rises, a ram hits a
     cell, etc.), the NPC of course is synchronized to avoid it, but the stun can make it out
     of sync."

What this changes: env 2 of the second version is dropped; the stun's env becomes the owner's
shield (env 5 below); uses 2 and 3 are the pack's next envs, after these are rated.

### The owner's second answers (2026-11-12), to the third version's questions

- **The watcher between two.** "The watcher switches to the source of the damage (if it
  can)." This replaces what the check had found (it narrowed on the closest, a tie keeping
  the one it had). **Built the same day**, because the watcher is stage 3's: hurt, its narrow
  view turns at once to the one that hurt it. "If it can" is read as: that one is on its row
  or its column; if not, it is back to its broad view. Two things in that reading are mine:
  a stunned watcher turns too (its view is not a move, an attack or a skill), and a watcher
  that walks keeps walking where it was going.
- **The recharge point gives the keeper its hearts back**: "yes".
- **Tags count down on a stunned enemy**: "yes".
- **The keeper is new work in the env**: "ok".
- **The stun is two things, and needs two words.** "One is what you can directly apply with a
  skill (assuming the target is not immune) and it pauses the NPC (no move, attack, skill)
  for X frames. Then, there is the HTN combo, that requires another keyword." This stage
  uses the first only: Bob's landing. "Stun" below always means that pause. The second word
  is the owner's to pick (see "The two words", at the end of the brief).
- **A step in the same turn, or a role held?** The owner asked for the question to be
  developed: see "The same turn, or a role held: what each entails".
- Whether `one_stun` may keep "hurt only while stunned" (question 3 below): not answered
  then; "yes" with the approval.

What this changes: env 3 has one way, and it is a better one (each hit turns the watcher, so
the next hit is the other companion's). Stage 3's env 21 is won in 10 turns with one bait
(it was 17 with two); the search of rule 2, run on it later, found 9.

### The rules for every env of this stage

1. **Two actions each**: the attack and one skill, the same pair in every env.
2. **Every env of this stage needs both companions** (the first build's envs 1 to 4 were
   soloed, and rated 2 for it). The proof is a test: the env with one companion taken out,
   searched over the other's orders up to the par plus 6 turns, has no win. Both ways round.
   A skill may go unused: the env does not have to need it.
3. **The pack rises.** The first envs show one thing and may have one way. **The last envs
   have several ways, and each way needs both companions.** Each way is a tested script, and
   two ways are different when they rest on different things (`../game-design.md` G4).
4. **The obvious first move is not the way** (stage 1's lesson).
5. **A stun pauses what an enemy does, not its timers.** Stunned, it does not move, attack
   or use a skill. What counts down on it (a tag, a protection) keeps counting.
6. **Enemies keep to their area.** No enemy follows a companion through a door. (The first
   exam's warden does: that is how it was crushed.)
7. **What can kill you is on screen.** An open held door is drawn as a door (today its cells
   are plain floor), and its HUD line says: "closes when the plate is let go, as the turn
   ends: what stands in it is crushed". An enemy's protection shows its turns left.

### The pair of skills, under the third pass's rules

| Skill | What one use does |
|---|---|
| **Ann's dash** | up to 3 cells in a line, over holes (2 wide at most), through Bob; what stops it (an enemy, a thing) is pushed 2 cells back, and an enemy is provoked: it goes after Ann. Rests 2 turns |
| **Bob's teleport** | 2 cells, else 1, through anything (a wall, a body); the four cells around where he lands are electrified (an enemy stunned 1 turn, a lock lit). Rests 2 turns |

A stun of 1 turn pauses an enemy for the rest of the turn it lands in and the next turn.

Why there were a blink and a teleport, a charge and a rush (the owner's question): they were
the same motions with other effects. The blink was the exact teleport with an electrified
landing; the charge was a rush (a dash that did not fly over holes) with a push and a taunt.
Since the third pass the env has two motions, and a skill is a motion plus its effects.

### Research note

| Idea | Game | Source |
|---|---|---|
| An object holds a plate in place of a partner | Trine | <https://www.gamesradar.com/trine-review> (stage 2) |
| Two plates held at once | Portal 2 co-op | <https://en.wikipedia.org/wiki/Portal_2> (stage 2) |
| One holds the enemy's attention, the other strikes it from behind | World of Warcraft: Backstab "must be used from behind the target"; the enemy attacks whoever holds its threat | <https://vanilla-wow-archive.fandom.com/wiki/Backstab>, <https://warcraft.wiki.gg/wiki/threat> |
| A shield that breaks, a protection while the boss walks to recharge it, and a stun that makes it late | the owner, 2026-11-12 | **no source game checked** |
| Two hits in the one turn a stun leaves | the first build's exam (its last room) | **no source game checked** |

### The rules this brief needs

| Rule | From | Data | Exists or new |
|---|---|---|---|
| A stun pauses an enemy's behaviour (no move, attack or skill); tags and timers on it keep counting | the owner, 2026-11-12, twice | the env's timers tick once a turn, stunned or not (its doc); **a test of a timed tag on a stunned enemy comes before the build** | exists, to be tested |
| **A watcher that is hurt switches to the one that hurt it**: its narrow view that way, if that one is on its row or its column; else its broad view | the owner, 2026-11-12 | the env's `UseSkill` (`NarrowViewOn`); test `TestAWatcherHurtSwitchesToTheOneThatHurtIt` | **built** (PufferLib `cc1b8a01`, companions-loop `2f7c066`) |
| Hurt only while it does **not** carry a tag (stage 3's shell) | stage 3 | agent param `hurt_when.no_tag.<t>` | exists |
| A tag that removes or replaces a tag (stage 3's pick and shell) | stage 3 | a reaction of the level rules | exists |
| **Its shield broken, an enemy walks to its recharge point; there it is whole again: its shield, and its hearts** | the owner, 2026-11-12 (the hearts: the owner's "yes") | an FSM state and an agent param | **new** (env; the owner: "ok") |
| A protection shows its turns left on the enemy's HUD line | rule 7 | the game's frame | **new** (game) |
| An open held door is drawn, and says it crushes | rule 7 | the game's frame | **new** (game) |
| Enemies keep to their area | the owner, 2026-11-12 | an enemy's leash (`give_up`, its post), set on every enemy of this stage | exists |

### The envs

Sketches only: the cells are fixed in the build, when the search of rule 2 passes. `1` Ann,
`2` Bob, `e` an enemy, `r` a rock, `p` `q` plates, `L` a lock, `G` a gate (open for good),
`R` the keeper's pylon (next to it, it is whole again), `_` a pit, `X` the exit.

| # | Env | Idea | The ways | What the two do together | What must not work |
|---|---|---|---|---|---|
| 1 | `cur4_01_two_keys` (replaces 1 and 4) | the gate needs **three things in one turn**: the plate `p`, the plate `q`, the lock `L`. Two companions: the third is the rock | **one way.** Ann walks above the rock and dashes down: it lands on `p`. She stands on `q`. Bob teleports through the hall's wall and lands next to `L` | a held role: Ann waits on `q` until Bob's landing lights `L` | the dash from where Ann starts (she is on the rock's row): the rock ends against the east wall, where no dash moves it back (restart). Bob lighting `L` while Ann is off `q`: the light lasts one turn. Bob on a plate: nobody lights `L` |
| 2 | `cur4_05_each_its_room` (kept, rated 3) | two rooms, a plate in each, held in the same turn | one way, as built | both plates | as built. The search of rule 2 runs on it too; if it fails, it is redrawn |
| 3 | `cur4_02_two_sides` (replaces 3) | the watcher (2 hearts) of stage 3 **holds its post** in a nook: a wall behind it on Bob's line, a wall behind it on Ann's. **Hurt, it turns on whoever hurt it** | **one way; either companion may be the first.** Ann shows herself at the top of the column: its narrow view is on her. Bob teleports through the wall, walks next to it and hits it from the east: it turns on him. Ann dashes in over the pit and hits it from the north | **one after the other**: the one it looks at cannot hurt it, each hit turns it, so the second hit is the other's. No turn is fixed | each alone: Ann is in the narrow view she caused, and after a hit it would be on her again. Bob: it narrows on him as he lands; his teleport cannot pass it (a wall behind it). The one it looks at hitting first: its guard takes it. A straight corridor: Bob jumps through it and wins alone |
| 4 | `cur4_03_one_stun` (the first exam's last room) | the warden (2 hearts) is **hurt only while stunned**: the plainest window a stun gives. It sees within 3 cells (a wall hides Bob), and its bump takes both of a companion's hearts | **one way.** Bob comes through the wall, Ann over the pit, in the same turn: both land next to it, stunned by Bob's landing. The turn after, both hit | **the same turn**: the two landings, then the two hits | Bob alone: one hit, then it wakes on him in a dead end, his teleport resting. Ann alone: no stun. Ann a turn early: seen and bumped. Ann a turn late: her hit lands on a warden that woke |
| 5 | `cur4_04_shield_reforms` (new: the owner's example) | the keeper (2 hearts) walks a round with a **shield**: nothing hurts it. Ann's dash breaks the shield. It then has a **protection for 4 turns** and walks to its pylon `R`: next to it, it is whole again. From anywhere on its round that is at most 4 turns away, but for one cell: the far end, 5 turns away. Its bump takes both of a companion's hearts | **two ways.** (a) **The stun.** Ann breaks the shield anywhere. Bob lands next to it on its way: paused 2 turns, its protection runs out before `R`, and it is hit twice. (b) **The far end.** Ann breaks the shield when it stands on the far end. Its last step is unprotected, one turn: one follows it, the other waits in the alcove beside that cell, and both hit in that turn | (a) one breaks, the other stuns, within 4 turns. (b) **the same turn**: both hits in the one unprotected turn | Ann alone: no stun, and one hit in way (b) leaves it a heart, which `R` gives back. Bob alone: nothing breaks the shield. Breaking it near `R`: it is back before the protection ends. Standing in its way, to keep it from `R`: its bump takes both hearts |
| 6 | `cur4_09_exam` (replaces `cur4_08_exam`) | envs 1, 4 and 5 in a row: the two keys open the hall, the warden of one stun, the keeper at its end | the keeper's two | | each part's own |

```
1 two_keys (sketch)        3 two_sides (sketch)     4 one_stun (sketch)     5 shield_reforms (sketch)
################           ###########              ###########             ##########
#.......########           #1...######              #1__.e.#.2#             #####.####
#1...r..#.L....#           ####_######              ###########             #..e...R##
#.......G....XX#           ####_######                                      #.###.####
#.q..p..########           ####.######                                      #1...2####
#########.2.####           ####e..#.2#                                      ##########
################           ###########
```

What the sketches are drawn to show:

- **1.** Ann starts on the rock's row. Dashing right sends the rock 2 cells east, against the
  wall: nothing pushes it west again. From the cell above it, the dash sends it 2 cells down,
  onto `p`. Bob teleports up through the hall's south wall and lands under `L`.
- **3.** The watcher sees its column and its row. Ann is seen when she steps on the top of
  the column; Bob when he lands east of the wall. Whoever is seen first has its narrow view;
  the other one comes next to it unseen and hits first. Bob's landing is two cells from it:
  it is not stunned, and no stun is needed.
- **4.** Ann is 4 cells from the warden, out of its sight; her dash lands her next to it.
  Bob's landing cell is the dead end between the warden and the wall he came through.
- **5.** The keeper walks the upper corridor, to and fro, over its five western cells; the
  pylon `R` closes the east end, and the far end is the west end, 5 steps from the cell next
  to `R`. Ann breaks the shield from below the far end. The lower corridor lets a companion
  get ahead of it; the cell above and the cell below its last unprotected cell are the
  alcoves. Bob's teleport reaches the upper corridor through the wall between the two. The
  numbers (4 turns, 5 steps, its pace) are set in the build, when both ways are played.

### The pack's next envs, after these are rated

The owner's two other uses of the stun. Each needs a new rule, and a shape in which one
companion cannot do it alone, which I do not have yet:

- **Two that protect each other.** Each casts a protection on the other, in turn. Stun the
  one about to cast, and the other's protection runs out; or push one out of the other's
  reach. To find: why the one who breaks the rhythm cannot also be the one who hits.
- **Out of step.** An enemy walks a round timed to miss a regular danger (lava that rises, a
  ram that hits a cell). Stunned, it is late, and the danger takes it. To find: Bob's stun
  alone does this, so what the second companion is for.

### The same turn, or a role held: what each entails

The owner asked for this question to be developed. There are three shapes, not two; what
tells them apart is how long the second companion has to do its part.

| Shape | In this pack | What forces two companions |
|---|---|---|
| **The same turn** (a window of 1 turn) | env 4 (both land, then both hit); the keeper's far end (both hits in its one unprotected turn) | the clock: one companion cannot be on two cells in one turn |
| **One after the other, in a window** (a few turns) | the keeper's stun (broken, then stunned within 4 turns); env 3 (no limit, but the order is forced) | the clock, or a rule that makes the second part impossible for the one who did the first (the watcher looks at it) |
| **A role held** (as long as needed) | env 1 (Ann on `q` until `L` is lit), env 2 (both plates) | the place: something needs a body on it for as long as it lasts, and the other part is somewhere that body cannot be |

What each one entails:

- **For the player.** Here one human gives both orders each turn. So the same turn asks for
  no reflex and no talking: it is counting. Both paths are counted, and the one that is
  early waits (`.`). A role held asks for one decision (who holds), and then one companion's
  orders are `.` until the other is done. With a second player, or a companion the game
  plays, it is the other way round: the same turn needs a count that both can see, and a
  role held needs nothing said.
- **What goes wrong.** In the same turn, an error of one turn loses the window. Then it
  matters whether the window comes back: the keeper walks its round again and the shield can
  be broken again, but in env 4 Ann a turn late hits a warden that woke, and the env is
  lost. A role held does not fail on time. It fails by being dull, or by being no tandem at
  all: if nothing stops the holder from also doing the other part, one companion does both
  (the first build's envs 6 and 7: "I just aggroed and went around").
- **What the screen must show.** For the same turn, every count that matters: the turns left
  on a stun, on a protection, on a light, on a skill's rest; and where the enemy will be next
  turn (drawn since the third pass). For a role held, what stops when the holder leaves (rule
  7: the held door).
- **What the level needs.** For the same turn: a safe cell to wait on, out of sight, for the
  one that is early; and a second chance, or a short way back to the try. For a role held: a
  wall, a pit or a rule that keeps the holder from the other part. Until now that was a
  ledge only one skill passes, which is what `three_paths` was patched with; a rule (the
  watcher's view, a plate) does it better than a wall.
- **What the HTN says.** Both exist in `../game-design.md` G5: "both companions stand on a
  plate, or one does X and, within a frame or two, the other does Y" (`opSynchronizeOnPlates`,
  `opSynchronize`). G5 also says that binding two roles is not enough. So a role held counts
  as tandem only when the game makes one companion unable to do both parts; the search of
  rule 2 is the proof.
- **What it costs to build.** The same turn costs numbers: each window is tuned by playing
  it (a stun of 1 leaves one hit; a protection of 4 against a walk of 5). A role held costs
  the shape of the room.

What I expect, as mine and not decided: the width of the window matters less than two other
things, whether the one who waits is in danger while waiting, and whether a missed window
comes back. An exact turn with nothing at stake is counting; a role held under threat is not
dull. The pack has the three shapes, and each env's row names its own, so the ratings can
tell. If the owner already knows which one the game is about, envs 1 and 2 are the ones to
change: they are the two plain roles held.

### Questions this stage is meant to answer

1. The same turn, one after the other, or a role held: which one is fun? (The section
   above; the ratings of envs 1 to 5 answer it.)
2. Does the stun read as a pause? The frame has to show the keeper's protection counting
   down while it stands still.
3. `one_stun` uses the older rule, "hurt only while stunned". Is it a fair first step towards
   the keeper, or should a stun only ever be a pause? (The owner, with the approval: it may
   keep it.)

### The two words

The owner (2026-11-12): the stun is two things. Today `stunned` is one word for both
(`../vocabulary.md`: "a combo, or a skill").

| Concept | The owner's words | Today |
|---|---|---|
| **The pause** | "what you can directly apply with a skill (assuming the target is not immune) and it pauses the NPC (no move, attack, skill) for X frames" | `stunned`; the env's status has that name (`tagStatus(electrified, stunned, 1)`), and the rulesets ask for "a skill that applies `stunned`" (`stunAndChill`, `stunAndSlow`) |
| **The combo's result** | "the HTN combo, that requires another keyword" | also `stunned`: `wet` or `ice` + `chilled` (my reading of which combo is meant) |

No word is picked (the owner, with the approval: "it's ok, we'll figure out later"). What I
would propose, for the owner to take or leave:

- **Keep `stunned` for the pause.** It is the word the env, the frame (`z stunned`) and the
  skill rules already use.
- **A new word for the combo's result.** `frozen` is what water or ice and a chill make, and
  it is a new thing, not one of its parts (G3). It is on the vocabulary's "not" list since
  2026-09, as a synonym; it would come back with a meaning of its own. Or any other word
  of the owner's.
- **One thing the pick depends on**: what the combo's result does that the pause does not. If
  both only stop the enemy from acting, they are one tag with two looks (G3: "a status that
  plays the same but looks different is a look, not a tag").

Nothing in this stage waits for the pick: its envs use the pause only.

### Stated plainly, before approval

Written before the build. What the build found for each is under "As built".

- **The keeper is new work in the env** (the owner: "ok"): a state (walk to the recharge
  point, be whole there) and its numbers. It is the first enemy of the curriculum with a
  second phase. Nothing of it was tried; the two ways are reasoned from the rules, and the
  numbers will move when they are played.
- **That tags count down on a stunned enemy is the owner's rule; that the env does it is
  read in its doc, not tested.** The keeper rests on it, so its test comes first.
- **Env 3 has one way now**, and the second version's two are gone with the rule they
  rested on. It is one of the pack's simple envs (rule 3).
- **The keeper's way (b) needs no skill of Bob's**, only his attack. Rule 2 allows it.
- **Env 4 closes Bob's second stun with numbers and a dead end**: a bump of 2 on 2 hearts, a
  landing cell he cannot leave while the teleport rests. If the search finds Bob winning
  alone, the room changes.
- **The keeper's bump of 2 is there for one reason**: with a bump of 1, one companion stands
  in its way next to `R`, takes one bump, and hits it twice while it is kept from `R`. I
  found this on paper; the search has to confirm that nothing like it is left.
- **Env 3's watcher is no threat**: it holds its post, so it bumps nobody. It has to: a
  watcher that walks leaves the nook, and Bob's teleport then passes it.
- **Env 3 was checked at the level of the rule, not played**: the env's test shows a watcher
  between two companions turning on each one that hurts it, in an arena. No duo level with a
  watcher exists.
- **What "if it can" means is my reading** (the one that hurt it is on its row or its
  column; a stunned watcher turns too). In env 3 both companions hit from its lines, so the
  reading decides nothing there.
- **Envs 1 to 3 have a pit or a wall that only one skill passes**, the "ledge" of
  `three_paths`. Under rule 2 that is allowed and no longer asked for. They are the pack's
  simple envs; the keeper has none.
- **The search is new work.** An env with one companion taken out is a level variant, which
  the kit can build; searching it needs a copy of the game's state (the env saves snapshots,
  the gates live in the game). If the helper costs too much, the fallback is a script for
  every route alone that I can think of, which proves less.

## The first build (2026-11-12)

The eight envs below are what the pack held until the brief above was built. Seven of them,
their builders and their tests are gone from companions-loop (its history has them); env 5
stays. Their skills had been renamed in the third pass (the charge is Ann's dash, the blink
Bob's teleport).

**State then (rated): eight envs, rated 2 or 3; envs 1 to 4 are soloed by one
companion, and the exam was not won.** See "The owner's ratings". The owner approved this stage as a table in the plan of the second pass
(2026-11-12): the pair of skills and the list of envs. There was no separate brief. The owner
decided that this stage is **a pack that grows**, with one fixed pair of skills.

The turn order is stage 3's: the companions act first, then the enemies.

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
