# The curriculum of small envs

The owner's decision (2026-11-11): the pilot level `three_paths` was built too fast. Its
high-level rules were written before the game was understood at the level of cells and turns.
In the real game one companion downs the ogre alone from the shore, a kited golem does not bar
the way, and the "dash ledge" and "teleport ledge" had to be patched with holes in the map.

So the basis comes first: **a list of small envs, in rising complexity, each showing one
low-level mechanic that a high-level HTN concept will later rest on.** The owner plays each
env and rates whether it is fun. The end product is the list of envs with their ratings. The
answers to the open questions (kiting, luring, ledges) come from playing them.

`three_paths` is parked as it is. Its questions stay open until the curriculum answers them.

## The owner's decisions (2026-11-11)

- **Stage by stage.** For each stage: a brief, the owner approves it, the envs are built, the
  owner plays and rates them, then the next stage starts.
  **Set aside once, the same day:** the owner then said to build all the stages in one go
  while away. So the three briefs below were **not approved before their build**, and stages
  2 and 3 were written without the ratings of the stage before. Each stage's file says so.
  The rule stands for whatever comes next.
- **HTN: a concept table only.** Each env names the one HTN fact or rule it makes true. Its
  `.htn` file is the smallest that loads. Rulesets come after the ratings.
- **The attack: hearts, as Crypt of the NecroDancer.** A bump deals 1 heart. Most enemies have
  1 heart, a few have 2 or 3. Companions have hearts. Every companion has two actions: the
  attack and one skill. This reverses two earlier rules (`../game-design.md` G2,
  `../game-concepts.md` decision 2).
- **The reference when in doubt** is Crypt of the NecroDancer, then other games played on
  cells at a low rate of actions (Hoplite, Into the Breach, Cadence of Hyrule).

## The owner's decisions (2026-11-12), after the first ratings

The owner played and rated the three packs (34 ratings, none a 5: "the levels are simply too
simple to get a 5/5. But it's in good track"). The notes ask for changes to the rules, not
only to the maps. Each stage's file has its ratings and notes.

- **Companions first, for everything**, as in NecroDancer. All that the companions do in a
  turn lands (their moves, their skills' effects, the deaths they cause), then the enemies
  act. The two companions stay simultaneous with each other. An enemy's announced intent does
  not change: it was decided as the turn began, so it steps towards where the companion was.
  **This withdraws the rule "you hit where the enemy will be"** that stage 3 was built on.
- **The attack is its own action.** "There are always two actions, an attack, and a skill."
  A companion no longer hurts anything by walking into it. Every companion has a melee attack
  (`x` then a direction) that hits an enemy or an object on the next cell. Later some
  companions will have a ranged attack, so the attack is data. Walking into a crate pushes
  it; hitting it enough breaks it.
- **An enemy still hurts** a companion by walking into it.
- **A held door closes the turn its plate is let go**, and a body in the doorway is crushed
  (a crate or an enemy is destroyed; a companion is lost and the env is a defeat).
- **Stage 4 is a pack that grows**, with one fixed pair of skills.

## The owner's decisions (2026-11-12), after the second ratings

The second ratings asked for changes to the rules again. The owner's answers, built in the
third pass:

- **One movement rule** for every walk, dash and teleport ("teleport is instant, dash is fast,
  walk is slow"). All the motions of a half land together, and a cell left this turn blocks
  nobody, so conga lines follow, walking or by skill. Two on one cell: **the faster keeps
  it** (teleport > dash > walk); of one kind, **the one that went less far**; equally far,
  both back off. Two walkers do not swap. A dash passes its allies.
- **Two motions**: a dash and a teleport. "Why is there blink and teleport, aren't they the
  same thing? Same for dash/rush." The rush became a dash with an impact, the exact teleport a
  teleport: it lands on **the furthest legal cell** up to its distance, else stays (the use is
  spent). A hole is legal where holes swallow (it falls); a wall or a body is not. Stage 4's
  pair is Ann's dash and Bob's teleport.
- **The watcher has two states**, named by the owner **broad view** and **narrow view**
  (`broad_view`, `narrow_view`). In its broad view it sees along its four lines; a companion
  seen on one, its narrow view is that way for good. A hit from another side hurts it, and
  it switches to the one that hurt it (since the owner's second answers, below; the third
  pass sent it back to its broad view); **a hit from the side of its narrow view does nothing**.
  The first build called the two states "searching" and "looking"; "searching" is also what
  an enemy does after losing track of a companion, so the watcher's line said both at once.
- **Every enemy wind-up is drawn** (the spitter's was not), **the lunger rests 2**, **the
  burrower is removed** (it had no source).
- Stage 4: a brief for the owner's approval before its envs are rebuilt (approved and built
  on 2026-11-12: below).

Checked after the third pass (2026-11-12), before the owner rated again:

- The envs of stages 1, 2 and 4 had not been rebuilt after their builders changed: the
  screen still said "THE TELEPORT IS EXACT", "exactly 2 cells", "THE CHARGE PUSHES", "Bob's
  blink". They are rebuilt (companions-loop `6c5e02a`; text only, no map changed). **After
  changing a builder's words, rebuild the stage.**
- A held door crushes an enemy too, and the door closes as the turn ends, after the enemies
  moved (`ComboRulesTest.AGateOpenWhileHeldCrushesAnEnemyInItsDoorway`). The first exam of
  stage 4 was won that way without its stun.

## The owner's decisions (2026-11-12), on stage 4's brief

- **Two actions each.** "In each env, you always have 2 skills, the first one being your
  attack (which can be improved later)."
- **What a good env needs.** The first envs of the curriculum may be won with one skill, or
  none. "The 'good' envs at the end of the curriculum need two things: first both companions
  must work in tandem to win, no soloing the env. Also, there must be different ways to
  solve the env." So an env does not have to need each skill; it has to need both companions.
- **Doors delimit areas**, "and no one wanders from an area to another." A door that closes
  kills the agent on it; that stays a rule, for a blocker inside an area. No env uses a door
  to crush an enemy.
- **A stun pauses what an enemy does, not its timers**: "a pause in the behavior, but not a
  pause in how tags cooldown". Three uses the owner gave: a window (a boss whose shield
  breaks puts up a protection for a while and walks to recharge the shield; stunned, the
  protection runs out first); two minibosses that cast a protection on each other, whose
  rhythm is broken; an enemy timed to miss a regular danger of the place (lava that rises, a
  ram that hits a cell), which a stun makes late.

The owner's second answers, the same day, to the third version's questions:

- **The watcher** "switches to the source of the damage (if it can)". Built: hurt, its narrow
  view turns at once to the one that hurt it, when that one is on its row or its column
  (PufferLib `cc1b8a01`, companions-loop `2f7c066`). Stage 3's env 21 is won with one bait
  since then (10 turns in its test; 9 at the least, by the search), and is to rate with that.
- **The stun is two things and needs two words**: "what you can directly apply with a skill
  (assuming the target is not immune) and it pauses the NPC (no move, attack, skill) for X
  frames", and "the HTN combo, that requires another keyword". The second word is not picked
  (`4-duo-skills.md`, "The two words").
- The keeper's recharge point gives its hearts back; tags count down on a stunned enemy; the
  keeper is accepted as new work in the env.
- The question "the same turn, or a role held" is developed in the brief, as the owner asked.

Stage 4's brief is in its fourth version, from these answers (`4-duo-skills.md`).

**Approved and built the same day.** The owner, on the brief's three open points: "1 yes 2 yes
3 it's ok, we'll figure out later": the brief is approved, `one_stun` keeps "hurt only while
stunned", and the stun's second word waits. The six envs are built (PufferLib `a19c8350`: the
keeper; companions-loop `d9de8d0`: the envs, the searches, the keeper's line, the held door
drawn). Each env but the exam is searched with one companion taken out, in the real game: no
win alone (`4-duo-skills.md`, "As built").

## The stages

| Stage | What it is about | File | State |
|---|---|---|---|
| 0 | The game can play a small env: no enemy, one companion, a list of envs with ratings | this file | built |
| 1 | One companion, no enemy: locomotion (walk, dash, teleport, terrain) | `1-locomotion.md` | 12 envs. **To rate again: 3, 5, 7** (the teleport lands short now; env 7 was a 4). The others: 3 or 4 |
| 2 | Two companions, no enemy: cooperation (plates, crates, pushes, bridges) | `2-duo.md` | 9 envs, rated 3 or 4. **To rate: 6 (reworked), 9 (the movement rule)** |
| 3 | One companion, one enemy: the attack, a roster of enemies, when an enemy is vulnerable | `3-one-enemy.md` | **21 envs** (the burrower removed). Rated: 1 to 3, 15, 17 to 20. **To rate: 4 to 12, and 7, 13, 14, 21 (rebuilt), 22** |
| 4 | Two companions, one skill of several effects each (Ann's dash, Bob's teleport; the charge and the blink until 2026-11-12) | `4-duo-skills.md` | **6 envs, rebuilt 2026-11-12 from the approved brief** (two_keys, each_its_room, two_sides, one_stun, the keeper whose shield reforms, the exam). **To rate: all but `each_its_room`** (kept, a 3). The first build's 8 envs were rated 2 or 3: envs 1 to 4 soloed, the exam not won |

A stage is done when the owner has rated its envs. An env that is reworked goes back to "not
rated". Each stage's file lists what was not built and the questions its ratings are meant to
answer.

Out of scope for now: any change to `three_paths`, lenses, blind playtests, new HTN
strategies.

## The loop of one stage

1. **Research note.** The ideas borrowed from other games, each with its source. Anything not
   checked against a source is marked or dropped.
2. **Brief**, for the owner's approval:
   - the rules at the level of cells and turns, one row each: the rule, the game it is
     borrowed from, the HTN word it will serve, the env data that carries it, and whether it
     exists or is new;
   - the envs: name, a map sketch, what the player has to find, what must not work;
   - the questions the stage is meant to answer.
3. **Engine changes.** Each one is data whose default is today's behaviour, and each has a
   test.
4. **The envs**, each with its tests: one key script that wins (with its number of turns), and
   one script for each thing that must not work, which the game refuses.
5. **The owner plays** the stage's pack and rates each env.
6. **Findings.** The ratings go into the stage's file. The rules the owner kept go to
   `../game-concepts.md`. What was learned changes the next stage's brief.

A stage is done when its envs are rated, not when its tests pass.

## Where things live

| What | Repo and path |
|---|---|
| Research notes, briefs, the list of envs with ratings | InductorHtn, `docs/authoring/curriculum/` |
| The env's rules (data whose default is today's behaviour) | PufferLib, `pufferlib/ocean/companions/src` |
| The envs, their win conditions, the pack player, the tests | companions-loop: `tools/levels/build_cur<stage>_<nn>_<name>.js`, `assets/cur<stage>_<nn>_<name>.*`, `assets/packs/`, `app/combo/`, `tests/integration/CurriculumTest.cpp` |

The work is on a branch `curriculum` in each of the three repos, one commit per task, never
pushed.

## How to play

From the `companions-loop` folder:

```bash
./build/Release/companions_loop.exe --pack curriculum1     # stage 1; curriculum2, curriculum3, curriculum4
./build/Release/companions_loop.exe --level cur1_02_dash_holes   # one env
```

A pack opens on its list, each env with its last rating. `Enter` or space plays the env under
the cursor. In an env: `wasd` moves, `f` then a direction uses the skill, `x` then a direction
attacks, `.` waits; with two
companions each turn takes Ann's order, then Bob's. `N` next env, `B` the one before, `R`
restart, `P` back to the list. The exit is drawn `<>`. After a win, or when leaving an env
with `N`, the game asks for a rating: a key from `1` to `5`, then an optional note and Enter. Each rating is one line
appended to `assets/packs/<pack>.ratings.jsonl` (the env, the rating, the note, the number of
turns, the date). The rating column of each stage's file is filled from that file.

## What Step 0 added to the game

The game could not play an env without an enemy. What changed, all in companions-loop:

| Gap | Change |
|---|---|
| A level needed at least one enemy | a level with another objective may have none |
| Victory was only "the enemies of the objective are dead" | a second kind of objective, **reach**: every listed companion stands on an exit cell in the same turn. An opened door needs no kind of its own: the exit is behind it |
| Every level and the test harness assumed two companions | the number is read from the level |
| No list of levels, no "next" | `--pack <name>` reads `assets/packs/<name>.json`: the envs in order, each with one line saying what it shows |
| No way to record what the owner thinks | the rating prompt after a win, saved to `<pack>.ratings.jsonl` |

The HTN word for the reach objective is the goal `everyoneReaches(?l)` of `../vocabulary.md`.

## What the stages added to the rules

Each is data whose default is the old behaviour, and each has a test. The stage files give
the detail.

| Stage | Rule | Where |
|---|---|---|
| 1 | A teleport that lands exactly N cells away, or not at all. **Retired in the third pass** | env (a skill motion) |
| 2 | Walking into a crate pushes it; a heavy crate needs two walkers in a line in the same turn | env (agent params) |
| 2 | A door open only while its plate is held; a door that needs any one of its plates | game (gate data) |
| 3 | The bump: a walk into an enemy hits it; an enemy's walk into a companion hits it; a companion walking into the cell an enemy steps into hits it there. **Withdrawn for companions on 2026-11-12**: only an enemy's walk into a companion still hits | env (agent param, one rule of the walk) |
| 3 | A guarded front; hurt only while stunned; hurt only while resting after a strike | env (agent params) |
| 3, second pass | **Companions first** (a level's turn order); **the attack** as a second action; a strike's **countdown**; a held door **crushes** | env (a level option, the second skill slot, a getter), game (gates, the `x` key, the frame) |
| 3, second pass | **Hurt only when...** as one list (a status, a tag, no tag, a location's tag, a state, unaware, off its post); **sight by facing**; an enemy that **holds its post**, **rests after its skill**, has a **minimum range**, is **shy**, **burrows** | env (agent params: the `hurt_when.` family, `sight_facing`, `holds_post`, `skill_recovery`, `skill_min_range`, `shy`, `burrows`) |
| 4 | none: the charge, the blink, the lock and the gates are data the env and the game already had | |
| third pass | **One movement rule** for walks, dashes and teleports (it replaced six layers); **two motions** (the rush and the exact teleport retired: older files load them as a dash and a teleport); a teleport lands on the furthest legal cell | env (the motion phase; `SkillMotion`) |
| third pass | **The watcher** (two states: broad view, narrow view); the burrower removed | env (agent params `watches`, `narrow_view`; `burrows` gone) |
| third pass | **Every enemy wind-up drawn** (the skill preview for any agent) | env (`companions_preview_skill`), game (the frame) |

The env's snapshot format went from version 10 to 11 for stage 2 (the agent params; older
files still load). The third pass changed no format: `"rush"` and `"teleport_exact"` still
load. The rules of stage 3 are new params and changed no format (the second pass
too: the turn order is written only when it is not the default). The game's
library went to Pure 1.17 for the bump's report.
