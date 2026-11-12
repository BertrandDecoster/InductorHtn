# The game's concepts

The owner's direction (2026-11-10): **design the high-level concepts, write them as HTN rules,
then change the game until the rules are true.** This file is the list of concepts. Each has
the rule that states it, what the game owes the rule, and the number the game needs.

- The rules are in `levels/three_paths/level.htn`, the first ruleset written to these concepts.
- The game is `companions-loop` (CL) driving the env in `PufferLib/pufferlib/ocean/companions`
  (PL). What each must change is in CL's design note of 2026-11-10, "rules-first design",
  in its plans folder.
- The words are in `vocabulary.md`. The ones marked *proposed* there wait for the owner.
- **Since 2026-11-11 the basis comes first.** `levels/three_paths` is parked. The game's
  low-level mechanics are worked out in a curriculum of small envs that the owner plays and
  rates (`curriculum/README.md`). The rules the owner keeps from it are added to this file.

Status: **the concepts are the owner's decisions. The rules, the spellings and the numbers
below are mine and wait for the owner's approval.** The column "In the game" is what the game
does today; it is updated as each milestone lands.

## The owner's decisions (2026-11-10)

1. **Aggro.** An enemy on patrol takes aggro on the first companion it notices, and keeps it.
   Taking it from another companion needs a skill with that effect.
2. **Skills.** One slot, one use, several effects at once (a shield bash dashes to the target,
   pushes it back and takes its aggro). No "cast or leap" choice, no second action.
   **Changed on 2026-11-11:** every companion has two actions, its attack and one skill. The
   attack is a bump that deals 1 heart, as in Crypt of the NecroDancer; enemies and companions
   have hearts. The skill is still one use with several effects. Stage 3 of the curriculum
   (`curriculum/README.md`) builds it; until then the game has one slot, and a skill in it
   replaces the attack.
   **Changed again on 2026-11-12:** the attack is its own action, not a bump. "There are
   always two actions, an attack, and a skill." A companion does not hurt by walking into
   something. For now every companion's attack is melee (the next cell, enemies and objects);
   some will be ranged later, so the attack is data. An enemy still hurts a companion by
   walking into it.
3. **Give up and go home.** An enemy that cannot reach its target gives up and walks home.
4. **A location's tag wears off.** A pool gives `wet`; after leaving, the tag lasts 2 turns.
5. **Combo reach.** A combo on a location hits everyone standing there, and anyone next to it
   still carrying its tag. A weakness still needs the location under the enemy.
6. **Downed, then taken down.** A combo does not kill: the enemy is `downed` for a few turns,
   then gets back up. Both companions come next to it, where their skill is the take-down;
   when each has used it once in that window, the enemy is `dead`. A companion hit by its own
   combo is not lost: it suffers the result and may miss the window.
7. **Bodies always block.** An enemy that bars a way is lured out and rooted elsewhere, then
   walked around. A rooted body is never walked through.
8. **A carried location tag.** The spirit drags a region of its element around itself.
9. **Several doors, each with its openers**: plates (a body on each), or locks (lit a few
   turns when their tag lands on them).
10. **Victory is the level's goal** (`defeat(ogre)`), not "no enemy left".
11. **Enemies stay dangerous** (they strike). The player controls them by luring and by
    reading how they behave.
12. **Lenses.** A lens is a non-trivial atomic HTN action (lure...), played by a trained agent.
    They are set up; they need not work yet. First someone plays the game step by step to
    check that each plan is possible at all.

## The owner's decisions (2026-11-12)

Taken after the first ratings of the curriculum (`curriculum/README.md`).

13. **Companions first.** In a turn, everything the companions do lands first (moves, skill
    effects, deaths); then the enemies act. The two companions are simultaneous with each
    other. An enemy's announced intent is decided as the turn begins and is not re-decided.
    The reference is Crypt of the NecroDancer.
14. **The attack is an action** (see decision 2). Walking into a crate pushes it; the attack
    breaks it.
15. **A held door closes at once.** The turn its plate is let go, the door closes; a body in
    the doorway is crushed.

## The concepts

| # | Concept | The rule (`level.htn`) | What the game must always do | Number | In the game (2026-11-11) |
|---|---|---|---|---|---|
| 1 | First noticed, kept | `onPatrol(?e)`, `enemiesNotice`: arriving where an enemy on patrol stands gives `hasAggro`. `getAggro` has no way to take it from another companion by walking | an enemy keeps its target until it loses it, gives up, or a skill takes it | none | **done**: the enemy's `keeps_target` (level `concept_aggro`) |
| 2 | Take aggro with a skill | `skillHasTag(?s, takesAggro)`, `applySkillAggro`, `landAggro` | a skill with that effect, landing on an enemy, makes its user the target | none | **done**: the tag response `pursue` (level `concept_take_aggro`; the tag a taunt lands is the proposed word `provoked`) |
| 3 | One use, every effect | `useSkillOnTarget` = `opUseSkill`, then `applySkillTags` and `applySkillAggro` | one skill slot; a use moves, pushes, tags and takes aggro as its data says, in one turn | none | **done** as data: motion, push, tags and the aggro response compose in one use |
| 4 | Give up and go home | `follows(?e, ?a)`, `enemiesGiveUp`, `returnHome`, `home(?e, ?l)` | after N turns in which it could move and got no closer, the enemy drops its target, walks home, and ignores that companion until it has lost sight of it once | N turns (proposed 3) | **done**: the enemy's `give_up_after`, the state GoHome (level `concept_give_up`) |
| 5 | A location's tag wears off | `hasTag(?x, ?tag) :- at(?x, ?l), pool(?l, ?tag).` | the tag is on whoever stands there, and stays X turns after leaving | `zoneTagLasts(?tag, 2)` | exists |
| 6 | Combo reach | `useSkillOnLocation`: a companion standing there leaps clear (`leapClear`) as the skill lands; `tagEveryoneAt` | a combo on a location reaches everyone on it, and whoever stands within N of it still carrying its tag; motion is played before tags, so a leap in the same turn is clear | `comboReach(?locationTag, ?skillTag, 1)` | **done**: the reaction's `reach`, read from `comboReach` (level `concept_reach`). The rules have no word for the tag wearing off the one it reached: one asserted mismatch |
| 7 | A combo downs | `downVulnerableAt`, `downVulnerable`: `opApplyTag(downed, ?e)` | an enemy weak to the combo, standing on the location, is downed: it cannot act, strike or move for X turns, then gets up | `downedLasts(?e, 3)` | **done**: read from `downedLasts` (the enemy's `on_zero_health: down`, `down_steps`); it gets up with its full health (level `concept_take_down`) |
| 8 | Both take down | `takeDown(?a1, ?a2, ?t)` = both `goToSameLocation`, then `opTakeDown` | next to a downed enemy a companion's skill is the take-down; two different companions using it before the enemy gets up make it `dead`; one companion twice counts once | 2 users | **done**: the context rule `adjacent_downed_enemy`, the skill's `takedown_needs` (level `concept_take_down`: the plan wins, one companion alone does not) |
| 9 | Bodies always block | `blockedLink(?from, ?to, bars(?e))`, `openLink`: open only when `?e` is rooted away from its `home` post. `crossLink`: `bringEnemyTo` out, then `stunAndChill` | two bodies never share a cell; a rooted enemy never moves | none | exists |
| 10 | Stunned + chilled = rooted | `locationCombo(stunned, chilled, rooted)`, read by `landSkillTag`; `static(?x) :- hasTag(?x, rooted).` | the chill landing while the stun lasts roots the target for good | `tagStatus(stunned, stunned, 3)`, `tagStatus(rooted, rooted, 1000000)` | exists as data |
| 11 | A carried location tag | `carriesLocationTag(?c, ?tag)`, `pool(?l, ?tag)` | the cells around the carrier count as the location tag for landing, reach and weakness; walls and void win | a radius (proposed 1) | **done**: read from `carriesLocationTag` (the enemy's `carries_zone`, a square of radius 1); a combo spreads over it and leaves it there (level `concept_carried_zone`) |
| 12 | Doors with plates | `plateOpens(?p, ?d)`, `unlockDoor`: `opSynchronizeOnPlates` | a door opens in a turn where each of its plates has a body on it, and stays open | none | **done**: the intent's `combo.gates`, any number of doors (level `concept_doors`) |
| 13 | Doors with locks | `tagOpens(?lock, ?tag, ?d)`, `unlockDoor`: `opSynchronize`, each `useSkillOnTarget` | a lock is lit while it carries its tag; a door opens in a turn where all its locks are lit, and stays open | the skill tag's turns (proposed 2) | **done**: a lock is an inert agent, lit while it carries its tag (level `concept_doors`: lit together the door opens, four turns apart it does not) |
| 14 | The goal | `goals(defeat(ogre))`, `funWin(hasTag(ogre, dead))` | victory when the named targets are dead | none | **done**: the intent's `combo.objective` (level `concept_objective`) |
| 15 | Enemies strike | not in the rules: a plan step can fail in the game | an enemy next to its target winds up and strikes; a downed or stunned one does not | the enemy's data | exists; the bug is fixed (a downed enemy's FSM is frozen) |

## How a rule is checked

1. **Play it step by step in the real game.** For each plan, a key script cut into segments,
   one per operator, with the facts expected after each.
2. **The facts come from the game**, not from the plan: `at` from the cell's room, `hasTag`
   from the agent's tags, `hasAggro` from the enemy's target, `locked` from the door,
   `hasSkill` from the equipped skill.
3. **The script must be the plan**: the test asks the planner for the level's plans and
   requires the script's operators to be one of them.
4. **What must not work is a script too**: one companion takes down alone, walks out instead
   of leaping, hides behind a hole. The test asserts the game refuses it.

No model of the game is written on this side. The Python model that the first version of
`levels/three_paths` was checked against contradicted the real game and is deleted.

## Readings I use until the owner says otherwise

- With companions first, a stun cast this turn stops the enemy's action of this turn and of
  the next N turns: "stunned 1" costs it two actions. The timers are unchanged.
- A strike already marked still lands when its source is only stunned; it is dropped when its
  source is killed or downed.
- The downed timer ticks at the end of a turn: downed at the end of turn t, down for turns
  t+1 to t+X, and a take-down used in turn t+X still lands.
- A downed enemy gets up with full health and remembers its target.
- A leap out in the turn of the cast clears the reach (motion comes before tags). A caster
  standing next to the pool while still carrying its tag is hit by its own combo.
- An enemy that gives up ignores the companion it gave up on until it has stopped seeing it
  once, or until a skill takes its aggro. Otherwise standing in a corridor would take aggro
  without a skill.
- Turns in which the enemy is rooted, stunned or downed do not count toward giving up.
- A carried location tag lies where its carrier stood as the turn began and follows one turn
  late, like every change to a location in the env.
- A carried location tag is a square: the cells within 1 of its carrier, diagonals included.
  A rule says "where the carrier stands is a pool" of a whole location; the game says it of
  that square. The two agree only in a location no bigger than the square, which is how
  `concept_carried_zone` is built. In a bigger location the plan step is "stay next to it".
- A combo on a carried location tag does not use it up, whatever the combo does to a
  location's own tag.
- In the game the enemies on patrol notice a companion as it arrives, before the enemies
  after it catch up. `crossLink` says the reverse (`enemiesFollow`, then `enemiesNotice`);
  `concept_carried_zone` uses the game's order.
- A lock is an inert, heavy, named agent. The turn its tag lands counts as the first of its turns.
- A lock is no enemy, so a skill that lights one tags the first agent in its way, whatever it
  is: a companion standing between the caster and the lock is tagged instead.

## Lenses

A lens plays one non-trivial operator. The table is written from playing the plans of
`levels/three_paths` by hand in the real game (2026-11-11). **Only the table exists**: the two
lenses marked "registered" are the ones the game had before (`LevelLoader.cpp`); no new lens
kind is in the env yet, and none is trained.

| Operator | Lens | Success, in the env's terms | Parameters | State |
|---|---|---|---|---|
| `opAggro(?e, ?c)` | take aggro | `?e` is in its aggro state with `?c` as target | the enemy, the companion | kind `Aggro` exists (it lures to a cell); not registered |
| `opAggroMoveTo(?e, ?from, ?to)` | lure to a place | `?e` stands on one of the given cells, still after `?c`, on a tick it does not move | the enemy, the cells (not the room: the cast needs the enemy on the pool and in the caster's line) | kind `Aggro`; not registered |
| `opDashTo`, `opTeleportTo(?c, ?from, ?to)` | leap | `?c` stands in `?to` at the end of the tick the leap is asked for | the companion, the landing cell | new kind |
| `opSynchronizeOnPlates(?c1, ?c2, ?p1, ?p2)` | stand together | a body on each plate in the same tick | the plates' cells | `Synchro`, registered |
| `opUseSkill(?c, ?s, ?t)` then `opApplyTag(?tag, ?t)` | apply a tag | `?t` carries `?tag` | the tag, the target | `TagApply`, registered on `opApplyTag` |
| the two `opUseSkill` on the locks, then `opUnlock(?door)` | light together | each lock carries its tag in the same tick | the locks and their tags | new kind (`TagApply` takes one target) |
| `opSynchronize`, `opUseSkill` x2, `opApplyTag(rooted, ?e)` | root | `?e` carries `rooted` | the enemy | `TagApply` with two companions; not registered |
| `opSynchronize`, the leap, `opUseSkillOnLocation(?c, ?s, ?l)`, `opApplyTag(downed, ?e)` | down | `?e` is down (health 0, not dead) and no companion is stunned | the enemy, the pool's cells | new kind |
| `opTakeDown(?c1, ?c2, ?e)` | take down | `?e` is dead by a take-down | the enemy | new kind |

Not lenses: `opMoveTo`, `opStayInLocation`, `opSwapSkill` (walk onto the brazier and one key),
the "already" operators, and the operators that only record an effect (`opUnlock`,
`opRemoveLocationTag`, `opAddLocationTag`, `opSynchronize` itself).

What playing by hand says a lens will have to learn:

- An enemy moves every other tick and stops next to its target. "Lure to a place" is about
  the cell the enemy ends on, so the lurer chooses where it stands and from which side it
  came.
- A cast must land on the enemy itself, on a tick it rests.
- "Down" is one lens for two companions: the leap and the cast are in the same tick.
- The lurer keeps a pool's tag for 2 ticks after leaving: it cannot come back into a pool
  that now reacts with that tag (burning oil) before the tag is gone.
