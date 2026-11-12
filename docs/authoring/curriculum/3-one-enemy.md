# Stage 3. One companion, one enemy: the attack

**State (2026-11-12, third pass): 21 envs (the burrower, env 16, is removed). To rate: envs
4 to 12 (as before), and envs 7, 13, 14, 21 and 22, whose play changed** (the charger and the
lunge are dashes, the lunger rests 2, every wind-up is drawn, env 21 is rebuilt for the
watcher's two states, its broad view and its narrow view). See "The third pass".
After the second ratings: envs 1 to 3 and 13 to 22 were rated (1 to 4);
envs 4 to 12, replayed with companions first and the attack, are not rated again.** See "The
second ratings". The first ratings (2 to 3) are under "The owner's ratings".
State on 2026-11-11: built, not yet played by the owner. This brief was **not approved
before the build**: the owner's instruction of 2026-11-11 was to build every stage in one go.
Everything below is a proposal until the owner has played and rated the envs.

Play it from the `companions-loop` folder:

```bash
./build/Release/companions_loop.exe --pack curriculum3
```

The companion has two actions, as the owner decided: **the attack** (`x` then a direction: 1
heart from what stands on the next cell) and **one skill** (`f` then a direction). In twenty of
the twenty-two envs the skill slot is empty (envs 10 and 19 have a skill): the enemy is beaten with the attack alone, or (envs 11
and 12) not beaten at all.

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

### The turn order: companions first (the owner's decision of 2026-11-12)

The first build read every action from the start of the turn and resolved them together, and
added a rule to make that playable: "you hit where the enemy will be". The owner's notes on
envs 2, 3, 5 and 6 say it is the wrong way: in NecroDancer the player acts first. So now:

- **All that the companion does lands first** (its move, its hit, a death, a stun), then the
  enemy acts on the world that is left. An enemy killed or stunned in the first half does
  nothing that turn.
- **An enemy's announced step stays what it was** (the arrow beside it): it is decided at the
  start of the turn and not decided again after the companion moves.
- **A hit lands on where the enemy stands now.** The way to fight is NecroDancer's: wait for
  it next to you, hit, it moves after.
- A walk into an enemy does nothing to it. An enemy's walk into a companion still hits.
- A marked strike lands in the enemies' half: walking out of the mark still dodges it.

"Hit where it will be" is withdrawn, and the walk-layer rule that carried it is removed.

## The rules, as built

Every new rule is data whose default is the old behaviour. The enemy rules are named numbers
on an agent ("params"), so adding one changes no file format.

| Rule | Borrowed from | HTN word it will serve | Data | Exists or new |
|---|---|---|---|---|
| **Companions first.** The companions' actions resolve and land, then the enemies' | NecroDancer | | level `turn_order: "companions_first"` (default `simultaneous`) | **new** (env, second pass) |
| **The attack.** An action of its own: 1 heart from what stands on the next cell, an enemy or a thing. Never by walking | the owner, 2026-11-12 | the attack: not in the vocabulary yet | level `skill_slots: 2`; the second slot holds the builtin `attack` | **new** (env and game, second pass) |
| An enemy with a bump hits the companion it walks into | NecroDancer | `hasAggro` | agent param `bump` on the enemy | exists (first pass) |
| A crate has 2 hearts and breaks at 0 | the owner's note on `cur1_10` | not in the vocabulary yet | agent `health` | **new** (second pass) |
| Hearts: the companion has 3 (1 or 2 where the env says so); enemies 1 to 3 | NecroDancer | | agent `health` | exists |
| An enemy steps every turn, or every other turn; the frame shows when | NecroDancer delays | | agent `cadence` (kinds Goblin, Zombie) | exists |
| A patrol: a fixed round of cells, walked whatever the companion does | slimes | | FSM `patrol_path`, notice 0 | exists |
| A strike: it stops next to its target, marks the cell, and hits that cell a turn (or 2) later, then rests | skeleton tell, ogre | | FSM `has_attack`, `telegraph_ticks`, `recovery_ticks` | exists |
| The mark counts the turns down: `!3`, `!2`, then `!!` (it lands next turn) | the owner's note on env 9 | | the env's strike countdown (`companions_get_strike_countdown`) | **new** (second pass) |
| A charge along the line its target stands on, after a turn of wind-up; a wall stuns it | minotaur, armadillo | not in the vocabulary yet | skill `motion: "dash"` with an impact (a `"rush"` until the third pass: it now flies over holes), FSM `skill_use` | exists |
| **Every enemy wind-up is drawn**, a skill's too, from its first turn, with its countdown: the cells to where the use ends (a spit's stop, a dash's landing), the body a dash would end against | Into the Breach (this file's research note) | | the game's frame, the env's `companions_preview_skill` for any agent | **new** (third pass) |
| **A guarded front.** A hit from the cell it faces does nothing. It faces the way it last stepped. The frame draws the shield on that cell (`]`, `[`, `--`) | armored skeleton, orc | not in the vocabulary yet | agent param `guards_front` | **new** (env); drawn in the second pass |
| **Hurt only while stunned** | armadillo | not in the vocabulary yet | agent param `hurt_only_stunned` | **new** (env) |
| **Hurt only while it rests after its strike** | ogre | not in the vocabulary yet | agent param `hurt_only_recovering` | **new** (env) |
| A tag that stuns for N turns | | `tagStatus(?tag, stunned, ?n)` | level rules | exists |
| **Hurt only when...**, as one list on the enemy: it has a status, it carries a tag, it does **not** carry a tag (a shell), it stands on a location's tag, it is in a state (resting), it has not noticed anyone, it is more than N cells from its post. Any one is enough | the plan's list of conditions | not in the vocabulary yet | agent params `hurt_when.status.<s>`, `hurt_when.tag.<t>`, `hurt_when.no_tag.<t>`, `hurt_when.zone.<t>`, `hurt_when.state.<S>`, `hurt_when.unaware`, `hurt_when.off_post` (N) | **new** (env, second pass) |
| **It sees only ahead of it.** Nothing beside or behind it is noticed. The frame draws where it looks (`<<`, `>>`, `^^`, `vv`) | stealth games | not in the vocabulary yet | agent param `sight_facing` | **new** (env, second pass); no env uses it since the third pass |
| **The watcher, two states: broad view and narrow view** (the owner's names). In its broad view it sees along its row and its column (behind it too; nothing on a diagonal). Seeing a companion, its **narrow view** is that way for good: its facing is locked, it sees that one line ahead only, and a hit from that side does nothing. A hit from another side hurts it, and **it switches to the one that hurt it** (the owner, 2026-11-12, after the third pass): its narrow view is that way at once, when that one is on its row or its column; else it is back to its broad view. The frame draws the cell it faces; its HUD line says "broad view (sees its row and its column)" or "narrow view left (a hit from there does nothing)" | the owner, 2026-11-12 | `broad_view`, `narrow_view` (the owner's names, 2026-11-12; not in `vocabulary.md` yet: no ruleset uses them) | agent params `watches`, `narrow_view` (its state) | **new** (env, third pass) |
| **It does not walk after its target** (it still uses its skill from where it stands) | lunger, spitter | not in the vocabulary yet | agent param `holds_post` | **new** (env, second pass) |
| **It rests N turns after its skill** | lunger | not in the vocabulary yet | agent param `skill_recovery` | **new** (env, second pass) |
| **Its skill does not reach closer than N cells** | spitter | not in the vocabulary yet | agent param `skill_min_range` | **new** (env, second pass) |
| **It backs away while its target faces it**, one cell straight away, and stays when it cannot; a target that does not face it is chased | coward | not in the vocabulary yet | agent param `shy` | **new** (env, second pass) |
| ~~It is under the floor~~ (the burrower) | none: invented | | ~~agent param `burrows`~~ | **removed** in the third pass (the owner: no source) |
| A tag that removes a tag (the pick's `cracked` and the `shell`) | | not in the vocabulary yet (`locationCombo` is about a location's tag) | a reaction of the level rules, added by the builder | exists |

The vocabulary has no word yet for the attack, for how often an enemy steps, for a patrol's
round, for a marked strike, or for "hurt only while...". Its `vulnerableToLocationCombo` is
about combos, and it lists `weakTo` as a word not to use. So the envs' `.htn` files say what
is missing in a comment and coin nothing. The words are the owner's to pick.

What the game shows: "Ann hits dummy (-1).", "The crate breaks (Ann's attack).", "Ann's attack
hits nothing.", "pacer hits Ann (-1).", "Ann hits bearer from the front: its guard takes the
hit.", "Ann hits smasher: nothing. It cannot be hurt now."

## The envs

Each env has a builder in companions-loop (`tools/levels/build_<env>.js`) and tests in
`tests/integration/CurriculumTest.cpp` (`Curriculum3Test`). "Wins in" is the tested script
that wins **without the companion being hit**.

### Part A: a roster, beaten with the attack alone

| # | Env | Enemy | What it does | What the player has to find | Wins in | What must not work (tested) | Rating |
|---|---|---|---|---|---|---|---|
| 1 | `cur3_01_attack` (was `cur3_01_dummy`) | a crate (2 hearts), then a dummy (2 hearts) | both stand still | the attack: break the crate, then hit the dummy twice | 7 | walking: the crate is pushed against the dummy and nothing is hurt; one hit on the dummy | **3** (was 2; a 1 first: `x` did not attack) |
| 2 | `cur3_02_pacer` | pacer, 1 heart | walks a lane to and fro, every turn | wait beside the lane and hit it when it stands next to you (5), or stand in the lane and hit it as it comes (4) | 4 | hitting where it was: nothing; standing in the lane without hitting: it walks into you | **3** (was 3) |
| 3 | `cur3_03_circler` | circler, 2 hearts | goes round a 2x2 square, every turn | stand where it comes next to you; hit it there, once a round | 8 | hitting where it was: nothing | **3** (was 3) |
| 4 | `cur3_04_walker` | walker, 2 hearts | comes at you every other turn | let it step next to you; hit it on its rest, and again on the turn it would step | 7 | walking up to it: it walks into you | not rated (was 3) |
| 5 | `cur3_05_runner` | runner, 1 heart; you have 1 | the corridor one cell shorter; it steps every turn | it moves after you: spend a turn waiting so that it is the one that comes next to you, then hit first | 4 | walking on: you step next to it, it walks into you, defeat | not rated (was 3) |
| 6 | `cur3_06_striker` | striker, 3 hearts; you have 1 | the same corridor; it stops next to you, marks your cell, strikes a turn later, rests 2 | hit while it winds up, step out of the mark, come back while it rests and hit twice | 8 (14 by waiting out of reach each time) | standing and hitting: its strike takes your heart, defeat | not rated (was 3) |

### Part B: when is an enemy vulnerable

| # | Env | The condition | What creates it | Wins in | What must not work (tested) | Rating |
|---|---|---|---|---|---|---|
| 7 | `cur3_07_charger` | only while **stunned by its own collision** | stepping out of its line: it hits the wall (3 turns); two hits from beside it. Its charge is a dash now (over holes; there are none here), and its line is drawn from the wind-up | 4 | staying in its line: the charge takes both your hearts | not rated (was 3) |
| 8 | `cur3_08_shield` | only from **the side or behind** | a room. Come at it off its line: its step towards you ends beside you, with its shield turned elsewhere. Hit on its rest, and again before it steps | 7 | hitting its shield: nothing, and it walks into you | not rated (was 2, not won) |
| 9 | `cur3_09_smasher` | only **after its heavy attack** | leaving the marked cell in the turn of the smash (the mark counts down), then coming back (3 turns of rest) | 11 | hitting while it winds up: nothing; staying: defeat (you have 1 heart) | not rated (was 3) |
| 10 | `cur3_10_stun` | only while **stunned**, and here **the skill** makes it: a shock (range 3, rests 4) that stuns at once, for that turn and the next 2 | walking next to it, shocking, hitting twice | 7 | shocking from afar: the stun is spent walking, the hits do nothing; hitting without the shock | not rated (was 3) |

### Part C: the open questions, as pairs that differ by one number

| Question | The pair | The number |
|---|---|---|
| Does it step every turn or every other turn? | env 4 (walker) and env 5 (runner): the same corridor | its cadence |
| Does it step into your cell, or stop next to you and strike? | env 5 (runner) and env 6 (striker): the same corridor but for one cell (the runner's is shorter, so that walking on loses) | a bump, or a marked strike |
| Does it give up and go home, or never? | env 11 and env 12: the same room, a guard in the doorway to the exit | how far away you may be before it gives up (never, or 4 cells) |

Envs 11 and 12 are the luring question of `three_paths`, alone. The guard cannot be beaten (9
hearts, the companion has 1), so the goal is the exit behind it. It notices within 3 cells and
steps every other turn.

| # | Env | What the player has to find | Wins in | What must not work | Rating |
|---|---|---|---|---|---|
| 11 | `cur3_11_guard_chases` | the guard leaves its doorway to come at you: draw it out two steps, go round it by the other row | 16 | running away: it follows across the whole room and walks you down (tested). Fighting it (played, not a test) | not rated (was 3) |
| 12 | `cur3_12_guard_leash` | the same, and now running away is safe: beyond 4 cells it turns back and stands in its doorway again | 16 | nothing new: run away and it is back on its post, and you are not hit (tested) | not rated (was 3) |

**A weakness of this pair, stated plainly:** the same sixteen keys win both. The two guards
differ only when the player retreats. So env 12 is easier than env 11, not a different puzzle.
A pair where the leash is what blocks the win (the guard must be drawn further than its leash
allows, so another way is needed) would need a longer way round; it was not built.

### The second half: the rest of the roster, and when an enemy can be hurt (envs 13 to 22)

Built in the second pass (2026-11-12), from the list that was "not built". None is rated.

| # | Env | Enemy | What it does | What the player has to find | Wins in | What must not work (tested) | Rating |
|---|---|---|---|---|---|---|---|
| 13 | `cur3_13_lunger` | lunger, 3 hearts; you have 2 | never walks. You on its line within 3 cells: it winds up a turn, lunges 3 cells (2 hearts), **rests 2 turns** where it lands (3 before the third pass) | stand on its line, step off when it winds up: it lands on the cell you left, next to you. Two hits while it rests, the third as it winds up again (you act first) | 7 | walking up to it and hitting: two hits, then the lunge takes both hearts | not rated (was 3) |
| 14 | `cur3_14_spitter` | spitter, 2 hearts; you have 1 | never walks. Spits along its row and column a turn after you step in; not at the cell next to it | come in by the staircase, to a cell diagonal to it, then next to it. Crossing a line in one turn is safe. **Its wind-up is drawn** (third pass): `!!` on the cells to where the spit stops | 8 | the two straight routes (along the bottom then up its column; up then along its row): shot | not rated (was **2**, not won) |
| 15 | `cur3_15_coward` | coward, 2 hearts; you have 2 | backs away while you face it; comes and bites when you do not | walk at it until the wall stops it (9, no heart lost), or keep your back to it and hit when it arrives (7, one heart lost) | 9 | back turned and waiting: bitten twice | **3** |
| ~~16~~ | ~~`cur3_16_burrower`~~ | | **removed in the third pass** (rated **1**, not won: invented, with no source). The pack has 21 envs; the others keep their numbers and names | | | |
| 17 | `cur3_17_only_wet` | ember, 2 hearts; you have 2 | walks at you, every other turn. Hurt only while **wet**: in the pool and 2 turns after | wait at the pool's edge: one hit while it stands in the water, one more before it steps | 9 | one cell further back: the wet is over after one hit. At the start: it arrives dry | **3** |
| 18 | `cur3_18_only_on_ice` | stone, 2 hearts; you have 2 | walks at you. Hurt only while it **stands on ice**, and it slides across ice | stand where its slide ends: your body stops it on the ice. Two hits | 7 | one cell back: it slides off the ice, nothing hurts it | **3** |
| 19 | `cur3_19_shell` | snail, 2 hearts; you have 2 | walks at you. Hurt only **without its shell** | the pick (range 2, rests 3) breaks the shell for good; then it is a walker: hit on its rest and before its step | 7 | the attack alone: nothing | **3** |
| 20 | `cur3_20_off_post` | sentinel, 2 hearts; you have 2 | notices within 3, gives up beyond 4 and walks back. Hurt only **more than 2 cells from its post** (its ground is drawn) | draw it one step past its ground and wait there | 13 | fighting it on its ground: nothing, and it bites. Running: it is back on its post | **3** |
| 21 | `cur3_21_from_behind` ("THE WATCHER", rebuilt in the third pass) | watcher, 2 hearts; you have 1 | **two states**: in its broad view it sees 6 cells along its row and its column; seeing you, its narrow view is your way for good and it walks at you (a bump: 1 heart), and that side is guarded. Hit from another side, it turns on whoever hurt it. An open room 5 by 7 | be seen on its row, step up off it; it walks to where you were, its narrow view to the left: hit it from above. Its narrow view is up now, on you: step down behind it as it walks on to where it first saw you, and hit its side where it stops | 10 | hitting the side of its narrow view: its guard takes it, and it bumps you; waiting above it after the first hit: you are in its narrow view when it comes back, and it bumps you | not rated (was **2**: the old watcher) |
| 22 | `cur3_22_exam` | lunger, ember, spitter | two rooms; the three of envs 13, 17 and 14, met one after the other. The lunger rests 2 and the spit is drawn (third pass) | bait the lunger, meet the ember at the pool's edge, reach the spitter through the pool, off its lines | 33 | up the spitter's row: shot | not rated (was **4**) |

Stated plainly, before the owner plays them:

- **Env 15 is small.** In a closed room the coward is cornered by walking at it; nothing in
  the map resists. The second way (your back turned) is there, and costs a heart.
- **Envs 17, 18 and 20 are one idea each, on one line.** The fight happens at one place (the
  pool's edge, the end of the slide, one step past its ground), and the player has to find
  where. A missed try can be played again in the same room (lure it back).
- **Env 19 is env 10 with a shell instead of a stun**: the skill opens the enemy for good, and
  the fight stays to be fought.
- **Env 21 has a still watcher.** A watcher that walks a round, whose back has to be timed,
  was not built. (Second pass. The third pass rebuilt env 21 for the watcher's two states.)
- Being hit does not make an enemy notice its attacker: the watcher takes both hits without
  turning. (Second pass. The third pass's watcher is back to its broad view when hurt.)
- An enemy's wound-up skill is not called off: a spit already wound up hits a companion that
  has stepped next to the spitter on that line.

Map sketches (`1` the companion, `e` the enemy, `a` `b` `c` `d` the cells of a patrol):

```
1 the attack   2 pacer    3 circler    4, 6, 9, 10 the corridor   5 runner
########       #######    ########     ##########                 #########
#1.c.e.#       ###a###    #......#     #1......e#                 #1.....e#
########       ###.###    #1.eb..#     ##########                 #########
               #1.e..#    #..dc..#
               ###.###    #......#     7 charger, 8 shield bearer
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

| Env | Rating | The owner's note | What changed in the second pass |
|---|---|---|---|
| 1 dummy | 2 | | now `cur3_01_attack`: a crate to break, then the dummy |
| 2 pacer | 3 | "Look how priority is handled in crypt of the necrodancer. I thing the player has higher priority than the NPC. So, this is not the good way to solve. Here, we both move in the same space, and if the player has priority, he ends in the central cell first, then the pacer damages him. Instead, the player should wait for the pacer to be at the center cell, and moves at that moment. the pacer gets a damage, then moves (priority is player, then NPC)" | companions first |
| 3 circler | 3 | "same priority issue (confirmed, i played crypt of the necrodance, you have priority)" | companions first |
| 4 walker | 3 | | replayed: the hits are on its rest and before its step |
| 5 runner | 3 | "same issue, but good otherwise" | companions first; the corridor is one cell shorter, so that the turn spent waiting is still needed |
| 6 striker | 3 | "good, priority still an issue" | companions first |
| 7 charger | 3 | | replayed: two hits while it is stunned |
| 8 shield | 2, not won | "not sure how i can beat it, and the level should be more open" | a room instead of a corridor; the shield is drawn on the cell it guards |
| 9 smasher | 3 | "this is good, but is it on purpose that for 3 turns the same cell has "will be damaged next turn"?" | the mark shows the turns left before the strike lands (`!3`, `!2`, `!!`) |
| 10 stun | 3 | | replayed: the shock stuns at once |
| 11 guard_chases | 3 | | replayed: the same script wins |
| 12 guard_leash | 3 | | replayed: the same script wins |

What the ratings answer of the questions below:

1. **"Hit where it will be" is not the right rule.** The owner's answer is NecroDancer's: the
   companion acts first. The rule is withdrawn (`README.md`, the decisions of 2026-11-12).
3. **The bump is not the attack.** The attack is its own action, next to the skill.
6. **Yes, the frame must show the shield** (env 8 was not won).

The decisions that follow (2026-11-12): companions first for everything; the attack as an
action, melee for now; an enemy still hurts by walking into a companion.

### The second ratings (2026-11-12, after the second pass)

| Env | Rating | The owner's note |
|---|---|---|
| 1 attack | 1, not won, then **3** | "no attack on X" (the keyboard, fixed in companions-loop `0ac04c9`) |
| 2 pacer | 3 | |
| 3 circler | 3 | |
| 4 to 12 | not rated again | |
| 13 lunger | 3 | "good, but make the lunge take 1 less recovery frame (faster recovery)" |
| 14 spitter | **2, not won** | "why no warning of where the strike will be?" |
| 15 coward | 3 | |
| 16 burrower | **1, not won** | "I don't think the mechanics make any sense. What game did you take inspiration from? I mean, there is probably something good with the enemy having an invulnerability and you can disable it. But burrow + crate is not it" |
| 17 only_wet | 3 | |
| 18 only_on_ice | 3 | |
| 19 shell | 3 | |
| 20 off_post | 3 | |
| 21 from_behind | **2** | "does not look up despite the companion being immeditely above" |
| 22 exam | **4** | |

What the notes ask:

- **The lunger rests 2 turns, not 3.** A plain number of env 13 (and of the lunger of env 22).
- **The spitter's wind-up must show where the spit will land**, as the smasher's mark does
  (`!!` on the cells). Today it shows nothing; a player cannot read it. The rule "the enemy's
  next action is always on screen" (the research note, Into the Breach) was broken here.
- **The burrower is dropped as built.** The owner's question has a plain answer: it was taken
  from no game. Its row in "The rules, as built" names no source; it was invented to fill the
  plan's list ("hurt only when..."), against this file's own rule that anything not checked
  against a source is marked or dropped. What the owner keeps: an enemy that cannot be hurt
  until something takes its protection away. Envs 7, 10 and 19 already do that (the wall's
  stun, the skill's stun, the shell); a replacement needs a source first.
- **A watcher must notice a companion next to it.** Sight "ahead only" left a companion on the
  cell beside it unseen, which reads as a bug. Which cells it notices (beside, or also behind)
  and whether a hit turns it are the owner's to say; the env's win, "two hits from behind",
  depends on the answer.
- The exam of the second half is a 4: three enemies met one after the other, each with its own
  reading.

## The third pass (2026-11-12)

The owner's answers of 2026-11-12 to the notes above, as built:

- **The lunger rests 2 turns** (envs 13 and 22). Found when replaying: the turn it winds up
  again is a third hit (Ann acts first), so one bait still wins env 13, with no turn to spare.
  The plan expected the fight to need a second bait; it does not. Whether 2 is right is the
  owner's to say.
- **Every enemy wind-up is drawn**, from its first turn and with its countdown (the Into the
  Breach rule of the research note): the spitter's line (`!!` up to the cell where the spit
  stops, the companion there marked struck), the charger's and the lunger's dash line, the
  body they would end against. Tested in `Curriculum3Test.TheSpitsWindUpIsDrawn`.
- **The watcher has two states** (the owner's answer to "does not look up despite the companion
  being immediately above"), named by the owner **broad view** and **narrow view**: in its
  broad view it sees its four lines; seeing a companion, its narrow view is that way for
  good, that side guarded; a hit from another side hurts it. **A
  watcher in its broad view cannot be hit alone**: whoever stands next to it is on one of
  its lines, so it narrows on them before the hit lands. Alone, the only way is to get its
  narrow view somewhere else first. Env 21 is rebuilt as an open room.
- **Hurt, it switches to the one that hurt it** (the owner, 2026-11-12, answering stage 4's
  brief: "the watcher switches to the source of the damage (if it can)"; the env's test
  `TestAWatcherHurtSwitchesToTheOneThatHurtIt`). Its narrow view turns that way at once,
  when that one is on its row or its column; else it is back to its broad view. It
  replaces what the third pass built (back to its broad view, then narrowing on the closest
  companion, a tie keeping the one it had). Between two companions, each hit turns it, so the
  next hit is the other's (stage 4's brief). **Env 21 changed with it: one bait and 10 turns,
  where it was two baits and 17.** (The least is 9: stage 4's search, run on this env,
  found `s s s d w d xs s xa`. The tested script takes 10.) After the first hit its narrow view is on Ann, above it;
  it walks on to where it first saw her, and she comes at its side there. Shorter, and not
  rated: whether one bait is too little is the owner's to say.
- **The words on its line** (fixed after the third pass): the first build said "searching"
  for its state, which is also the word for an enemy that lost track of a companion, so one
  line read "searching: heads for r4c1 ... looks left". It now says "broad view" or "narrow
  view left".
- **The burrower is removed** (env, game, pack, tests).
- **The charger and the lunge are dashes with an impact** (the rush is retired): they fly over
  holes. Envs 7, 13 and 22 have no hole on their lines; their wins are unchanged.

## Not built

- **Keeps its first target or takes the closest.** It needs two companions: stage 4
  (`4-duo-skills.md`).
- **Only while it carries a tag from a combo** (wet then chilled). The env's rule exists
  (`hurt_when.tag.<t>` reads any tag, a combo's result too); no env uses it, because one
  companion with one skill cannot make a combo.
- **A watcher that walks a round** (see env 21).
- **A replacement for the burrower** (an enemy whose protection something takes away): needs
  a source first.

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

- Third pass: the replays of envs 7, 13, 14, 21 and 22 are tests (the curriculum's 63 tests
  pass, with `TheSpitsWindUpIsDrawn` and env 21's new win and wrong ways); the pack of 21 is
  played through. The env's 33 suites pass, with three new watcher tests
  (`tests/test_behaviours.cc`). The game's suite: the 12 known failures, and 10 new ones
  outside the curriculum (ElementsDuo's ram, which a dash now flies over the pit; ThreePaths,
  parked). **Not checked: whether the drawn wind-ups and the watcher read well on screen**;
  only the owner's play says that. Checked since, from frames the real game printed in plain
  mode: the spitter's and the lunger's lines are marked `!!` from the turn they wind up, and
  the watcher's line names its state (`Curriculum3Test.FromBehind` reads the frame). The
  colours and the live keyboard were not looked at.
- Second half (envs 13 to 22): each was played from key scripts, its winning way and its wrong
  ways are tests (`Curriculum3Test`, 10 more tests), and the pack of 22 is played through the
  pack player. The new env rules have 7 tests (`tests/test_behaviours.cc`); the env's 33
  suites pass; the game's suite has the same 12 known failures (925 tests).
- Each env was played in the real game from key scripts, and the scripts are tests
  (`Curriculum3Test`, 12 tests, all pass). The whole pack is also played through the pack
  player, each env won and rated in turn (`CurriculumPackTest.Stage3PlaysThrough`). The env's
  rules have their own tests (`tests/test_turn_order.cc`: 18 tests; `tests/test_slides.cc`: 8;
  its 33 suites pass). The game's suite has the same 12 known failures as before the
  curriculum (915 tests).
- Second pass, what companions first does to the difficulty, stated plainly: the enemy never
  gets the first hit on a companion that waits. Envs 2, 3 and 4 are now won by waiting and
  hitting; only env 5 (walking on loses) and env 6 (the mark) punish a wrong move at once.
  Whether that is too easy is the owner's to say.
- A stun cast this turn costs the enemy this turn's action and the next 2 (env 10): the text
  of the env says "for 2 turns", and the frame counts them.
- **Not checked: whether any env is fun.** Only the owner's rating says that.
- One wording was wrong and is fixed: in env 10 the log said "armoured is stunned, to no
  effect." A tag that gives a status now says so: "armoured is stunned for 2 ticks."
- The game's library changed its exported layout (Pure 1.17: one more list in the turn's
  reports). The build copied its headers and libraries to the Unreal project folder as it
  always does. **Nothing was built or run on the Unreal side.**
