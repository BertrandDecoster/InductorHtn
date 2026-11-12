# Stage 3. One companion, one enemy: the attack

**State (2026-11-12): played and rated by the owner (2 to 3). The owner's notes reverse the
turn order and the attack, so every env here is being replayed** (see "The owner's ratings").
State on 2026-11-11: built, not yet played by the owner. This brief was **not approved
before the build**: the owner's instruction of 2026-11-11 was to build every stage in one go.
Everything below is a proposal until the owner has played and rated the envs.

Play it from the `companions-loop` folder:

```bash
./build/Release/companions_loop.exe --pack curriculum3
```

The companion has two actions, as the owner decided: **the attack** (a bump: walking into the
enemy) and **one skill** (`f` then a direction). In eleven of the twelve envs the skill slot
is empty: the enemy is beaten with the attack alone, or (envs 11 and 12) not beaten at all.

## Research note

The reference is Crypt of the NecroDancer.

| Idea | Source |
|---|---|
| The bump goes both ways: "if an enemy moves into your tile, it attacks you", and moving into an enemy attacks it | Ryan Clark's deep dive on Game Developer; <https://necrodancer.miraheze.org/wiki/Monsters> |
| Each enemy acts every N beats, and many show a tell the beat before | <https://necrodancer.miraheze.org/wiki/Skeleton>, <https://necrodancer.miraheze.org/wiki/Ogre> |
| A fixed pattern is a reading problem: the slime that goes round a square | <https://necrodancer.miraheze.org/wiki/Monsters> (orange slime) |
| Parity: against an enemy that steps every beat, an odd distance gives it the first hit; you fix it by spending a beat | <https://necrodancer.miraheze.org/wiki/Monkey>, <https://necrodancer.miraheze.org/wiki/Skeleton_Knight> |
| A front shield: side and back hits ignore it | <https://necrodancer.miraheze.org/wiki/Armored_Skeleton>, <https://necrodancer.miraheze.org/wiki/Orc> |
| A charge that ends against a wall leaves it helpless for some beats | <https://necrodancer.miraheze.org/wiki/Minotaur>, <https://necrodancer.miraheze.org/wiki/Armadillo> |
| A slow raised club, a heavy smash, then it stands still | <https://necrodancer.miraheze.org/wiki/Ogre> |
| The enemy's next action is always on screen | Into the Breach: <https://pixeltwelve.com/guides/into-the-breach-beginner-guide-enemy-attacks-grid> |

### The one big difference from NecroDancer, and the rule it forced

In NecroDancer **the player acts first**. Here every action is read from the start of the
turn, the moves resolve together, and the hits come after. This stays (it is what makes the
synchronized steps of stage 2 work). It changes what a bump is:

- Walk into an enemy that **stays**: you hit it.
- Walk into an enemy that **walks into you**: you both hit. A trade.
- Walk into an enemy that **walks away**: you take its cell and hit nothing.

With only these, an enemy that never rests can only be traded with. So one rule was added:

- Walk into the cell an enemy **is stepping into**: the enemy arrives, and you hit it.

That is the rule the whole stage rests on: **you hit where the enemy will be, not where it
is.** The frame already shows each enemy's next step (the arrow beside it), so this is read,
not guessed. It is the first thing for the owner to judge.

## The rules, as built

Every new rule is data whose default is the old behaviour. The enemy rules are named numbers
on an agent ("params"), so adding one changes no file format.

| Rule | Borrowed from | HTN word it will serve | Data | Exists or new |
|---|---|---|---|---|
| **The bump.** A walk stopped by an enemy hits it for the walker's bump (1). The walker does not move | NecroDancer | the attack: not in the vocabulary yet | agent param `bump` | **new** (env) |
| An enemy with a bump hits the companion it walks into | NecroDancer | `hasAggro` | the same param on the enemy | **new** (env) |
| Both walking into each other: both hit. An agent taken to 0 that turn still hits | (follows from simultaneous turns) | | | **new** (env) |
| A companion walking into the cell an enemy steps into: the enemy takes the cell and is hit | (replaces "the player acts first") | | walk layer rule, only for a companion with a bump | **new** (env) |
| Hearts: the companion has 3 (1 or 2 where the env says so); enemies 1 to 3 | NecroDancer | | agent `health` | exists |
| An enemy steps every turn, or every other turn; the frame shows when | NecroDancer delays | | agent `cadence` (kinds Goblin, Zombie) | exists |
| A patrol: a fixed round of cells, walked whatever the companion does | slimes | | FSM `patrol_path`, notice 0 | exists |
| A strike: it stops next to its target, marks the cell, and hits that cell a turn (or 2) later, then rests | skeleton tell, ogre | | FSM `has_attack`, `telegraph_ticks`, `recovery_ticks` | exists |
| A charge along the line its target stands on, after a turn of wind-up; a wall stuns it | minotaur, armadillo | not in the vocabulary yet | skill `motion: "rush"`, FSM `skill_use` | exists |
| **A guarded front.** A bump from the cell it faces does nothing. It faces the way it last stepped | armored skeleton, orc | not in the vocabulary yet | agent param `guards_front` | **new** (env) |
| **Hurt only while stunned** | armadillo | not in the vocabulary yet | agent param `hurt_only_stunned` | **new** (env) |
| **Hurt only while it rests after its strike** | ogre | not in the vocabulary yet | agent param `hurt_only_recovering` | **new** (env) |
| A tag that stuns for N turns | | `tagStatus(?tag, stunned, ?n)` | level rules | exists |

The vocabulary has no word yet for the attack, for how often an enemy steps, for a patrol's
round, for a marked strike, or for "hurt only while...". Its `vulnerableToLocationCombo` is
about combos, and it lists `weakTo` as a word not to use. So the envs' `.htn` files say what
is missing in a comment and coin nothing. The words are the owner's to pick.

What the game shows: "Ann hits dummy (-1).", "pacer hits Ann (-1).", "Ann hits bearer from
the front: its guard takes the hit.", "Ann hits smasher: nothing. It cannot be hurt now."

## The envs

Each env has a builder in companions-loop (`tools/levels/build_<env>.js`) and tests in
`tests/integration/CurriculumTest.cpp` (`Curriculum3Test`). "Wins in" is the tested script
that wins **without the companion being hit**.

### Part A: a roster, beaten with the attack alone

| # | Env | Enemy | What it does | What the player has to find | Wins in | What must not work (tested) | Rating |
|---|---|---|---|---|---|---|---|
| 1 | `cur3_01_dummy` | dummy, 2 hearts | stands still | walking into it hits it | 5 | one hit is not enough | 2 |
| 2 | `cur3_02_pacer` | pacer, 1 heart | walks a lane to and fro, every turn | stand beside the lane and walk into the crossing as it steps in | 4 | standing in the lane: it walks into you, three times, defeat | 3 |
| 3 | `cur3_03_circler` | circler, 2 hearts | goes round a 2x2 square, every turn | walk into the cell it enters next, twice | 7 | walking where it was: you are on its round and it hits you | 3 |
| 4 | `cur3_04_walker` | walker, 2 hearts | comes at you every other turn | hit it as it steps in, hit again on its rest | 6 | walking at it without counting: a trade | 3 |
| 5 | `cur3_05_runner` | runner, 1 heart; you have 1 | the same corridor, it steps every turn | spend a turn waiting so that it steps into your hit | 4 | rushing it: head-on, both go down | 3 |
| 6 | `cur3_06_striker` | striker, 3 hearts; you have 1 | the same corridor; it stops next to you, marks your cell, strikes a turn later, rests 2 | hit, step out of the mark, come back, hit twice | 8 | standing and hitting: its strike takes your heart, defeat | 3 |

### Part B: when is an enemy vulnerable

| # | Env | The condition | What creates it | Wins in | What must not work (tested) | Rating |
|---|---|---|---|---|---|---|
| 7 | `cur3_07_charger` | only while **stunned by its own collision** | stepping out of its line: it hits the wall (3 turns) | 4 | staying in its line: the charge takes both your hearts | 3 |
| 8 | `cur3_08_shield` | only from **the side or behind** | the alcove: its side is open as it walks past, and it does not turn while it rests | 8 | hitting its front in the corridor: nothing, and it hits you | 2, not won |
| 9 | `cur3_09_smasher` | only **after its heavy attack** | leaving the marked cell in the turn of the smash, then coming back (3 turns of rest) | 11 | hitting while it winds up: nothing; staying: defeat (you have 1 heart) | 3 |
| 10 | `cur3_10_stun` | only while **stunned**, and here **the skill** makes it: a shock (range 3, stuns 2 turns, rests 4) | letting it come next to you, shocking it on its rest, hitting twice | 8 | shocking from afar: the stun is spent walking, the hits do nothing | 3 |

### Part C: the open questions, as pairs that differ by one number

| Question | The pair | The number |
|---|---|---|
| Does it step every turn or every other turn? | env 4 (walker) and env 5 (runner): the same corridor | its cadence |
| Does it step into your cell, or stop next to you and strike? | env 5 (runner) and env 6 (striker): the same corridor | a bump, or a marked strike |
| Does it give up and go home, or never? | env 11 and env 12: the same room, a guard in the doorway to the exit | how far away you may be before it gives up (never, or 4 cells) |

Envs 11 and 12 are the luring question of `three_paths`, alone. The guard cannot be beaten (9
hearts, the companion has 1), so the goal is the exit behind it. It notices within 3 cells and
steps every other turn.

| # | Env | What the player has to find | Wins in | What must not work | Rating |
|---|---|---|---|---|---|
| 11 | `cur3_11_guard_chases` | the guard leaves its doorway to come at you: draw it out two steps, go round it by the other row | 16 | running away: it follows across the whole room and walks you down (tested). Fighting it (played, not a test) | 3 |
| 12 | `cur3_12_guard_leash` | the same, and now running away is safe: beyond 4 cells it turns back and stands in its doorway again | 16 | nothing new: run away and it is back on its post, and you are not hit (tested) | 3 |

**A weakness of this pair, stated plainly:** the same sixteen keys win both. The two guards
differ only when the player retreats. So env 12 is easier than env 11, not a different puzzle.
A pair where the leash is what blocks the win (the guard must be drawn further than its leash
allows, so another way is needed) would need a longer way round; it was not built.

Map sketches (`1` the companion, `e` the enemy, `a` `b` `c` `d` the cells of a patrol):

```
1 dummy    2 pacer    3 circler    4, 5, 6, 9, 10 the corridor   8 shield bearer
#######    #######    ########     ##########                    #########
#1...e#    ###a###    #......#     #1......e#                    ###.#####
#######    ###.###    #1.eb..#     ##########                    #1.....e#
           #1.e..#    #..dc..#                                   #########
           ###.###    #......#     7 charger
           ###b###    ########     #########
           #######                 #.......#
                                   #.......#
                                   #1.....e#
                                   #.......#
                                   #.......#
                                   #########

11, 12 the guard (X the exit)
################
#...........####
#1..........eX##
#...........####
################
```

## The owner's ratings (2026-11-12)

Read from `companions-loop/assets/packs/curriculum3.ratings.jsonl`. The notes are the owner's
words.

| Env | Rating | The owner's note | What changes |
|---|---|---|---|
| 1 dummy | 2 | | folded into "the attack": a dummy and a crate to break |
| 2 pacer | 3 | "Look how priority is handled in crypt of the necrodancer. I thing the player has higher priority than the NPC. So, this is not the good way to solve. Here, we both move in the same space, and if the player has priority, he ends in the central cell first, then the pacer damages him. Instead, the player should wait for the pacer to be at the center cell, and moves at that moment. the pacer gets a damage, then moves (priority is player, then NPC)" | companions first |
| 3 circler | 3 | "same priority issue (confirmed, i played crypt of the necrodance, you have priority)" | companions first |
| 4 walker | 3 | | replayed |
| 5 runner | 3 | "same issue, but good otherwise" | companions first |
| 6 striker | 3 | "good, priority still an issue" | companions first |
| 7 charger | 3 | | replayed |
| 8 shield | 2, not won | "not sure how i can beat it, and the level should be more open" | a room instead of a corridor; the shield's side is drawn |
| 9 smasher | 3 | "this is good, but is it on purpose that for 3 turns the same cell has "will be damaged next turn"?" | the mark shows the turns left before the strike lands |
| 10 stun | 3 | | replayed |
| 11 guard_chases | 3 | | replayed |
| 12 guard_leash | 3 | | replayed |

What the ratings answer of the questions below:

1. **"Hit where it will be" is not the right rule.** The owner's answer is NecroDancer's: the
   companion acts first. The rule is withdrawn (`README.md`, the decisions of 2026-11-12).
3. **The bump is not the attack.** The attack is its own action, next to the skill.
6. **Yes, the frame must show the shield** (env 8 was not won).

The decisions that follow (2026-11-12): companions first for everything; the attack as an
action, melee for now; an enemy still hurts by walking into a companion.

## Not built

From the plan's roster:

- **Lunger** (lunges 3 when it sees you in line). It is the charger with a shorter line and no
  stun; it would be a third env on the same idea.
- **Coward** (backs off when faced, comes when your back is turned). The enemy would have to
  read the companion's facing. No such rule exists.
- **Spitter** (shoots along lines, cannot hit next to itself). An enemy can use a ranged skill
  today, but "not next to itself" is a new rule (a minimum range).
- **Burrower** (under ground, comes up when blocked). The env has "submerged in deep water";
  under plain ground needs a new rule.

From the plan's list of conditions:

- **Only while it carries a tag from a combo** (wet then chilled), **only on a terrain**
  (lured onto ice), **only once a layer is stripped**, **only off its post**. Each needs the
  enemy's guard to read a tag or a place. The param table takes numbers only; a guard that
  names a tag needs one more kind of data. Env 10 shows the idea with a status instead.
- **Only while it has not noticed you.** The env has an ambush multiplier, and a bump counts
  for it. But an enemy notices by distance today, so walking up to it wakes it. It needs the
  env's sight (a facing, a cone), which exists but was not tried here.

From the plan's pairs:

- **Keeps its first target or takes the closest.** It needs two companions: stage 4.

No exam env was built for this stage.

## Questions the stage is meant to answer

The owner's ratings and notes answer these. Nothing here is decided.

1. **Is "hit where it will be" the right rule?** (Envs 2, 3, 4, 5.) The alternative is
   NecroDancer's: the companion acts first. That would undo the simultaneous turn.
2. **Should a trade exist?** Today two agents walking into each other both hit, and an enemy
   killed that turn still hits. With 1 heart each, both go down and the game calls it a
   victory with a down (env 5). Should that be a defeat?
3. Is the bump enough as the attack, or does the companion need to be able to hit without
   stepping (the env's old `attack`, `f` then a direction, hits the faced cell)? In these envs
   the slot holds a skill that does nothing, so that the bump is the only attack.
4. Walker or runner, striker or bump: which enemy is more fun to read? (Part C.)
5. Is "it can only be hurt when..." fun (envs 7, 9, 10), or is it a lock with one key?
6. The shield bearer's facing is not drawn. The player infers it from its last step. Should
   the frame show it?
7. An enemy that chases picks at random between equal paths when its target is not on its row
   or column. Envs 1 to 10 keep the fight on one line so that it cannot happen. Envs 11 and
   12 do not; their winning keys give the same result with eight different seeds, which is a
   sample and not a proof. Should a chase be predictable everywhere?
8. **Is a guard you cannot beat fun to get past?** (Envs 11, 12.) And which is right for the
   game: an enemy that follows for ever, or one that goes home?

## What was checked, and what was not

- Each env was played in the real game from key scripts, and the scripts are tests
  (`Curriculum3Test`, 12 tests, all pass). The whole pack is also played through the pack
  player, each env won and rated in turn (`CurriculumPackTest.Stage3PlaysThrough`). The env's
  new rules have their own tests (`tests/test_slides.cc`: 6 tests; its 32 suites pass). The
  game's suite has the same 12 known failures as before the curriculum (915 tests).
- **Not checked: whether any env is fun.** Only the owner's rating says that.
- One wording was wrong and is fixed: in env 10 the log said "armoured is stunned, to no
  effect." A tag that gives a status now says so: "armoured is stunned for 2 ticks."
- The game's library changed its exported layout (Pure 1.17: one more list in the turn's
  reports). The build copied its headers and libraries to the Unreal project folder as it
  always does. **Nothing was built or run on the Unreal side.**
