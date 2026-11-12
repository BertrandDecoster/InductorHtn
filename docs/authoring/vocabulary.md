# The game's vocabulary

One word per concept, so every ruleset speaks the same language, and a new predicate stands
out as a design decision rather than a habit. The owner picked each word on 2026-09-25, from
the words the rated rulesets used (the originals are in `archive/pre-vocabulary/`).

A component or level that needs a concept not listed here should ask first. Don't coin a
synonym.

## Agents

An **agent** is any character. Every agent is exactly one of `companion`, `neutral` or
`enemy`.

| Fact | Meaning | Don't write |
|---|---|---|
| `companion(?c)` | the player's hero or a bot; all have the same abilities, they differ only by who controls them | `ally`, `agent(?c)` as a fact, `role(?c, player)`, `player` in a rule |
| `enemy(?e)` | a hostile agent | `isEnemy` |
| `neutral(?n)` | an agent on neither side | `npc` |
| `agent(?x)` | any agent: a rule, `agent(?x) :- companion(?x).` and the same for `neutral` and `enemy` | `mob`, `entity`, `actor`, `unit`, `character` |
| `object(?o)` | a thing that isn't an agent (it can grant a skill) | `item` |
| `static(?x)` | never moves; can't be lured or pushed. A fact (its nature), or a rule: a `rooted` agent is static | `immobile`, `heavy` |
| `canFillHole(?o)` | object `?o`, pushed into a hole, fills it, and the link opens | |

A level may name the controlled companion `player` (the fun metrics read that name), but a
rule never names it. Actors in a strategy are distinct: `companion(?a1), companion(?a2),
\==(?a1, ?a2)`. Roles (lurer, primer, detonator) are variables bound in a strategy's `if()`,
never facts.

## Places and movement

| Fact | Meaning | Don't write |
|---|---|---|
| `location(?l)` | an area the planner reasons about: a room, not a tile (rubric R7) | `room`, `corridor`, `zone` |
| `at(?x, ?l)` | where an agent or an object is | `npcAt`, `objectAt`, `switchAt`, `position` |
| `linked(?a, ?b)` | the map: `?a` and `?b` are adjacent (list both directions). Static | `connected`, `pathThrough` |
| `blockedLink(?a, ?b, ?blocker)` | the link is not normal: `?blocker` is its nature, `wall`, `hole`, `door(?d)` or `bars(?e)` (an enemy stands in the way; 2026-11-10). The nature decides the ways past. A door's `locked(?d)` is what changes; a filled hole's `blockedLink` is removed (both directions) | `blocked`, `gateBlocking`, `blockedConnection` |
| `reachable(?from, ?to, ?means)` | provided by the game engine: how `?to` can be reached from `?from`. `?means` is `all` (walkable, so dash and teleport work too), `dash`, `teleport` or `dashTeleport` (either, but not walking) | |
| `moveCost(?from, ?to, ?cost)` | the cost of moving (not used by any ruleset yet) | `effort`, `moveEffort` |

**Where nothing blocks the way, the HTN doesn't walk paths.** An agent goes to any location in one step (`goToLocation`),
and the engine finds the path (it will account for `blockedLink`; not yet). `linked` and
`blockedLink` describe the map for strategies that need adjacency (a slide into the next
location); a strategy that depends on how a location is reached asks `reachable` in its
`if()`. A puzzle about getting past blockers walks the engine's path link by link
(`reachLocation`, `crossLink`: `Examples/CrissCross.htn`), with one method for each way past a
blocker. A hole can be dashed over, teleported over, or filled; a door opens while its plate is held.

## Skills

| Fact | Meaning | Don't write |
|---|---|---|
| `hasSkill(?who, ?s)` | an agent holds a skill | `knows`, `skill(wet)` |
| `skillAppliesTag(?s, ?tag)` | using the skill puts that tag on the target | `canApplyTag` (spell out `hasSkill` + `skillAppliesTag` in each `if()`), `skillApplyEffect` |
| `skillHasTag(?s, ?property)` | a property of the skill itself: `dash`, `teleport` (it moves its user), `takesAggro` (the enemy it is used on is after its user from now on; 2026-11-10) | `skillKind` |
| `canGetSkillFrom(?o, ?s)` | object `?o` grants the skill to a companion who reaches it; it stays for the next one | `canGetSkillAtLocation` |
| `hasMana(?a, ?m)`, `manaCost(?s, ?cost)` | a skill's resource cost (not used by any ruleset yet) | `effort` |

Skill constants end in `Skill`: `iceBlastSkill`, `fireballSkill`. Skills are never named in
rules (rubric R8): a strategy asks for "a skill that applies `stunned`".

**One slot, one use, several effects** (the owner, 2026-11-10). A companion holds one skill.
Using it does everything it does at once: a shield bash dashes to the target, pushes it back
and takes its aggro. There is no "cast or move" choice and no second action. A rule that uses a
skill applies all of its effects (`useSkillOnTarget`: its tags, and its aggro).

## Tags: status of agents and places

| Fact | Meaning | Don't write |
|---|---|---|
| `hasTag(?who, ?tag)` | an agent's current status | `condition`, `hasEffect`, `status` |
| `hasTag(?e, dead)` | the enemy is out of the fight. Only a take-down gives it (2026-11-10) | `health`, `damaged`, `cleared`, `defeated` |
| `hasTag(?e, downed)` | the enemy lies where a combo it is weak to caught it, and gets back up after a few turns unless both companions take it down (2026-11-10) | |
| `immune(?who, ?tag)` | the tag can never be put on it | `resists` |
| `locationCanApplyTag(?l, ?tag)` | the location's one tag, which it gives to whoever arrives there: `wet`, `oil`, `burning` or `ice` | `terrain`, `roomHasHazard`, `locationProperty` |
| `locationCombo(?locationTag, ?skillTag)` | the physics: a skill's tag combines with the location tag its target has | `tagCombines` |
| `vulnerableToLocationCombo(?e, ?locationTag, ?skillTag)` | that combo defeats the enemy (the skill alone never does) | `vulnerableTo`, `weakTo` |

**Location tags land on agents.** An agent that arrives at a tagged location gets its tag
(`goToLocation`, and the enemies that follow), and so does everyone standing at a location when it
gains a tag (the oil catching fire). A world that starts an agent on a tagged location states its
tag too: `at(gob, lake). hasTag(gob, wet).`
`wet`, `oil` and `ice` come only from locations; no skill applies them.

**A location's tag wears off** (the owner, 2026-11-10). Whoever stands on the location has its
tag; after leaving, the tag stays a few turns (two) and then goes. So an agent that stepped out
is still wet next to the water, and dry once it has walked away. A ruleset written to this rule
reads the tag from the place (`hasTag(?x, ?tag) :- at(?x, ?l), pool(?l, ?tag).`,
`levels/three_paths`); the turns are the game's number. The rulesets written before
(`Examples/Combos.htn`, `CombosLevel.htn`, the components) still let an agent keep its tags when it
leaves.

**The tags and what they do in the HTN:**

| Tag | Where it comes from | Effect in the HTN |
|---|---|---|
| `wet` | a wet location | none (half of a combo) |
| `oil` | an oil location | slowed |
| `ice` | an ice location | slowed |
| `burning` | a burning location, a skill | none alone (half of a combo; there is no damage) |
| `electrified` | a skill | interrupted: loses its current action |
| `chilled` | a skill | none alone (half of a combo) |
| `stunned` | a combo, or a skill | can't act, for a few turns |
| `rooted` | `chilled` landing on a `stunned` target | never moves again (`static`) |
| `downed` | a location combo on a vulnerable enemy | lies there; gets back up after a few turns |
| `dead` | both companions taking down a `downed` enemy | out of the fight |

Not `oily`, `frozen`, `fire`, `electrocute`, `stun`, `interrupted`.

**`stunned` is two concepts, to be two words** (the owner, 2026-11-12). One is the pause: "what
you can directly apply with a skill (assuming the target is not immune) and it pauses the NPC
(no move, attack, skill) for X frames"; its tags and timers keep counting. The other is the
result of the HTN combo, which "requires another keyword". **The second word is not picked.**
Until it is, the table above and the combos below still say `stunned` for both; do not coin
one (`curriculum/4-duo-skills.md`, "The two words").

**The three location combos** (a skill's tag lands on a target that has a location's tag):

| Target's tag + skill tag | Result |
|---|---|
| `wet` + `electrified` | in water, everyone there is `electrified` and the location stays wet; elsewhere, the target alone |
| `oil` + `burning` | on the oil, everyone there is `burning` and the oil becomes `burning` (the only location tag that changes); elsewhere, the target alone |
| `wet` or `ice` + `chilled` | in water or on ice, everyone there is `stunned` (the owner, 2026-11-10: otherwise the lurer finishes the combo alone, standing in the water); elsewhere, the target alone. `Examples/Combos.htn`, `CombosLevel.htn` and the components still stun the target alone |

Each combo downs the enemies there that are `vulnerableToLocationCombo` it. There are no
chains and no counters. One more combination exists, on a single target: `chilled` landing on a
`stunned` target makes it `rooted`.

**A combo does not kill** (the owner, 2026-11-10). It downs the enemy for a few turns. Both
companions come next to it; there their skill is the take-down, and when each has used it once
before the enemy gets up, the enemy is `dead`. One companion alone never takes an enemy down.
(`Examples/Combos.htn`, `CombosLevel.htn` and the components still go from the combo to `dead`.)

**Who a combo on a location reaches** (the owner, 2026-11-10): everyone standing there, and
anyone next to it still carrying its tag. A companion caught in it suffers the result (stunned)
and can miss the take-down; it is not lost. So the one standing there leaps clear (a dash or a
teleport) in the turn the skill lands; a walk leaves it next to the place, still tagged.
`levels/three_paths` is the first ruleset that plays this (`useSkillOnLocation`).

## Threat

| Fact | Meaning | Don't write |
|---|---|---|
| `hasAggro(?e, ?target)` | enemy `?e` is after `?target` and follows it | `aggro`, `taunted`, `lured` |

**Aggro is taken once and kept** (the owner, 2026-11-10). An enemy on patrol is after nobody; it
takes aggro on the first companion it notices, and keeps it. Another companion takes it only with
a skill that has that effect (`skillHasTag(?s, takesAggro)`). An enemy that cannot reach the
companion it is after gives up and walks back home.

## Doors

| Fact | Meaning | Don't write |
|---|---|---|
| `locked(?d)` | the door is locked; what it guards is `blockedLink(?a, ?b, door(?d))` | `gateBlocking`, `gate` |
| `plateOpens(?p, ?d)` | standing on plate `?p` helps open door `?d` | `switchControls` |
| `onPlate(?x, ?p)` | a companion or an object holds plate `?p` down; a held plate's door stays unlocked, and it locks again when the plate is left | |

## Verbs (methods) and operators

Reuse these before writing new ones. Their reference implementation is `Examples/Combos.htn`
(and `components/gamehack/`).

| Verb | What it achieves |
|---|---|
| `defeat(?t)` | goal: enemy `?t` has `dead` |
| `clearLocation(?l)` | goal: every enemy at `?l` has `dead` |
| `applyTag(?a, ?tag, ?t)` | `?t` has the tag, by `?a`'s doing: already, `?a` uses a skill that applies it, or `?a` lures `?t` onto a location that gives it. The combo strategies are two of these, one per companion |
| `landSkillTag(?tag, ?t)` | a skill's tag lands on `?t`, with the combo of the location tag `?t` has |
| `landTag(?tag, ?t)` | `?t` has the tag, unless it is immune |
| `landLocationTag(?x, ?l)` | `?x`, arriving at `?l`, gets its tag, if it has one |
| `tagEveryoneAt(?tag, ?l)` | every agent at `?l` has the tag |
| `defeatVulnerable(?e, ?locationTag, ?skillTag)`, `defeatVulnerableAt(?locationTag, ?skillTag, ?l)` | the enemies vulnerable to that combo (`?e`, or everyone at `?l`) are `dead` |
| `prepareToUseSkill(?a, ?s, ?t)` | `?a` holds `?s` and stands with `?t` |
| `getSkillFrom(?a, ?o, ?s)` | `?a` learns `?s` from object `?o` (it replaces their skill, if any) |
| `useSkillOnTarget(?a, ?s, ?t)` | the skill is used; its tags land on `?t` |
| `applySkillTags(?s, ?t)` | each of the skill's tags lands on `?t` (`landSkillTag`) |
| `goToLocation(?a, ?l)` | `?a` is at `?l` and has its tag; enemies after `?a` follow |
| `goToSameLocation(?a, ?t)` | `?a` stands with `?t` |
| `forceMove(?a, ?x, ?l)` | `?a` pushes `?x` into the next location `?l` and follows it; pushed into a hole, a `canFillHole` object fills it |
| `reachLocation(?a, ?l)` | `?a` is at `?l`: it steps off its plate and follows the engine's path, getting past each link's blocker |
| `crossLink(?a, ?from, ?to)` | `?a` gets past one link: walk, a door held open, dash or teleport over a hole, or fill the hole first |
| `pressPlate(?a, ?p)` | `?p`'s door unlocks while the plate is held: `?a` stands on it, or pushes an object onto it |
| `leavePlate(?a)` | `?a` steps off its plate; the door locks unless another of its plates is held |
| `everyoneReaches(?l)` | goal: every companion is at `?l` |
| `getAggro(?e, ?a)`, `loseAggro(?e, ?a)` | `?e` is after `?a`, or no longer (no ruleset uses `loseAggro` now). The ways to get it: already, `?a` is the first it notices, `?a` uses a skill that takes aggro |
| `takeDown(?a1, ?a2, ?t)` | `?t`, downed, is `dead`: both companions stand with it and each uses the take-down before it gets up |
| `enemiesFollow(?a, ?from, ?to)` | the enemies after `?a` move with it |
| `bringEnemyTo(?lurer, ?e, ?l)` | `?lurer` lures enemy `?e` to `?l`; the caller's `if()` chooses the lurer |
| `unlockDoor(?d)` | `?d` is not locked |

| Operator | Effect |
|---|---|
| `opMoveTo(?who, ?from, ?to)` | an agent walks |
| `opAggroMoveTo(?e, ?from, ?to)` | an enemy follows its target (the engine plays a follow, not a walk) |
| `opDashTo(?who, ?from, ?to)`, `opTeleportTo(?who, ?from, ?to)` | an agent dashes or teleports over a hole |
| `opForceMove(?a, ?x, ?from, ?to)` | `?a` pushes an agent or object, and follows it |
| `opFillHole(?a, ?x, ?from, ?to)` | `?x` falls into the hole between `?from` and `?to`: the object is gone, and the link is open |
| `opPressPlate(?a, ?p)`, `opPushOntoPlate(?a, ?o, ?p)`, `opLeavePlate(?a, ?p)` | a plate is held by `?a`, or by an object `?a` pushes onto it, or left |
| `opUseSkill(?a, ?s, ?t)` | no state change; the engine plays the skill (its tags follow as `opApplyTag`) |
| `opApplyTag(?tag, ?t)` | adds `hasTag` |
| `opAddLocationTag(?tag, ?l)`, `opRemoveLocationTag(?tag, ?l)` | adds or removes `locationCanApplyTag` |
| `opAggro(?e, ?a)`, `opRemoveAggro(?e, ?a)` | sets or clears `hasAggro` |
| `opGetSkill(?a, ?s)`, `opSwapSkill(?a, ?old, ?s)` | learns a skill |
| `opSetMana(?a, ?old, ?new)` | spends mana |
| `opSynchronize(?a1, ?a2)` | no state change; two companions act together |
| `opSynchronizeOnPlates(?a1, ?a2, ?p1, ?p2)` | no state change; two companions stand on two plates together |
| `opUnlock(?d)`, `opLock(?d)` | removes or adds `locked` |
| `opTakeDown(?a1, ?a2, ?t)` | both companions, next to the downed `?t`, use the take-down: `downed` becomes `dead` |

**Already true: a no-op operator named after the state.** When a verb finds its state already
true, its first method does one no-op operator, so the plan shows it:

| Verb | No-op operator |
|---|---|
| `goToLocation` | `opStayInLocation(?a)` |
| `landTag`, `applyTag` | `opTagAlreadyOnTarget(?tag, ?t)` |
| `getAggro` | `opTargetAlreadyAggroed(?e, ?a)` |
| `bringEnemyTo` | `opEnemyAlreadyAtLocation(?e, ?l)` |
| `unlockDoor` | `opDoorAlreadyUnlocked(?d)` |

A fallback that has nothing to do (no follower, no tag left to add) is not an "already true"
state: it keeps an empty `do()`, guarded by the negated condition.

**Strategies** need distinct companions working together: bind the roles (lurer, caster) in
`if()` with `\==`, and give each its state: `do(applyTag(?lurer, oil, ?t), applyTag(?caster,
burning, ?t))`. A plan one companion can manage is too simple. The ones that defeat:
`wetAndFreeze`, `oilAndBurn` (and the generic `defeatWithCombo` of `Examples/CombosLevel.htn`).
`stunAndSlow` is a setup: a stunned enemy is not out of the fight. A strategy has one method;
an enemy that already has its combo's location tag is the lurer's `applyTag` already case, and
only the caster moves: keep enemies off their combos in a level that must need two companions.

## Words waiting for the owner (2026-11-10)

Written for `levels/three_paths` and the rules-first plan (`game-concepts.md`). The owner has
decided the concepts; these spellings are proposals. They are listed here so the lint knows
them. A word the owner renames is renamed everywhere.

| Fact | Meaning | Why no existing word |
|---|---|---|
| `carriesLocationTag(?c, ?tag)` | agent `?c` drags a region of the tag around itself (the water spirit) | `locationCanApplyTag` is for places |
| `pool(?l, ?tag)` | a rule: the location gives the tag itself, or something that carries it stands there | keeps `locationCanApplyTag` a plain fact |
| `tagOpens(?lock, ?tag, ?d)` | a lock that the tag lights for a few turns; a door's locks lit together open it | `plateOpens` means standing on it |
| `home(?e, ?l)` | where an enemy stands guard, and walks back to when it gives up | |
| `openLink(?from, ?to)` | a rule: nothing is in the way of the link (no blocker, an unlocked door, an enemy that bars it rooted away from its post) | one place for what walking and leaping both ask |
| `onPatrol(?e)` | a rule: the enemy is after nobody, and takes aggro on the first companion it notices | |
| `follows(?e, ?a)` | a rule: the enemy is after `?a` and nothing holds it (not rooted, stunned, downed or dead) | `hasAggro` alone does not say it can move |

The level's data for the game (companions-loop's `build_level_rules` reads these from the
ruleset and writes them into the level; the first six are used by `Examples/CombosLevelData.htn`):

| Fact | Meaning |
|---|---|
| `locationCombo(?first, ?second, ?result)` | the three-argument form: a target with the first tag, hit by the second, gets the result |
| `comboSpreads(?locationTag, ?skillTag, ?becomes)` | on a location with the location tag the combo reaches everyone there, and the location's tag becomes the third |
| `comboKeeps(?locationTag, ?skillTag, ?kept)` | a combo takes both tags off whoever it reaches, except this one |
| `comboDamage(?locationTag, ?skillTag, ?n)` | a spreading combo hurts everyone it reaches (not used by `levels/three_paths`: no damage) |
| `zoneLasts(?tag, ?turns)`, `zoneDamage(?tag, ?n)`, `zoneThen(?tag, ?next)` | how long a location tag made by a combo lasts, what it costs per turn, what it leaves |
| `tagStatus(?tag, ?status, ?turns)` | what a tag does to its carrier in the game, and for how long |
| `zoneTagLasts(?tag, ?turns)` | how many turns a location's tag stays on an agent that left it |
| `comboReach(?locationTag, ?skillTag, ?n)` | a spreading combo also reaches whoever stands within `?n` of the location still carrying its tag |
| `downedLasts(?e, ?turns)` | how many turns a downed enemy lies before it gets back up |

| Verb | What it achieves |
|---|---|
| `getSkill(?a, ?s)` | `?a` holds the skill: already, or from an object |
| `stunAndChill(?t)` | strategy: one companion stuns `?t` and, while the stun lasts, a second one's chill lands: `rooted` |
| `standBeside(?a, ?l)` | `?a` is next to a location, not in it |
| `useSkillOnLocation(?a, ?s, ?l)` | from beside a location, a skill lands on it and on everyone there; a companion standing there leaps clear in the same turn |
| `leapClear(?b, ?from, ?to)` | `?b` is out of a location in one turn, by a dash or a teleport |
| `applySkillTagsAt(?s, ?l)`, `landSkillTagAt(?tag, ?l)` | `applySkillTags` and `landSkillTag` for a location |
| `downVulnerable(?e, ?locationTag, ?skillTag)`, `downVulnerableAt(?locationTag, ?skillTag, ?l)` | the enemies vulnerable to that combo are `downed` (what `defeatVulnerable` was before a combo stopped killing) |
| `applySkillAggro(?a, ?s, ?t)`, `landAggro(?e, ?a)` | a skill that takes aggro, used on an enemy, puts it after its user |
| `enemiesNotice(?a, ?l)` | the enemies on patrol at `?l` take aggro on `?a`, who just arrived |
| `enemiesGiveUp(?a)`, `returnHome(?e)` | the enemies following `?a` cannot reach it: each forgets it and walks home |
| `changeLocationTag(?l, ?old, ?new)` | a location's own tag becomes another (the oil catches fire) |
| `followPath(?a, ?l)` | the walk of `reachLocation`: one `crossLink` after another until `?a` is at `?l` |

| Operator | Effect |
|---|---|
| `opUseSkillOnLocation(?a, ?s, ?l)` | no state change; the engine plays the skill on the place (its tags follow) |
| `opSkillAlreadyHeld(?a, ?s)` | the no-op operator of `getSkill` |
