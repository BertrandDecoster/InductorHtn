# What good HTN looks like here

This rubric comes from the owner's ratings of 34 rulesets (2026-09-25). Gold: `Examples/Taxi.htn`,
`Examples/Game.htn`, `Examples/TrunkThumper.htn`, and `Examples/Combos.htn` (the reference game
ruleset; rewritten 2026-11-10 to the owner's later rules, R1 and `game-design.md` G2, and
waiting for a new rating). What makes a ruleset fun, as opposed to well written, is in
`game-design.md`. Good architecture (4★): `Examples/CombatLevel1_GreaseTrap.htn`,
`Examples/GameHack8AgentAtTop.htn` and the original `components/{primitives,strategies,goals}`;
`components/gamehack/` was rated 3★. All of them were rewritten in the words of
`vocabulary.md` on 2026-09-25 (the originals are in `archive/pre-vocabulary/`).
Slop: the deleted `components/core/` and `components/abilities/` trees and the levels built
on them (in git history before `6ffa1e9`). The language itself is in
`docs/reference/language.md`.

Each rule has an ID. The reviewer and the linter cite it. On a game ruleset the linter
(`python -m htn_components check`, and the hook on every `.htn` edit) warns about the shapes
that can be seen mechanically:

| Code | What it saw | Rule |
|---|---|---|
| `STY001` | a strategy whose `if()` has two or more `not()` | R1 |
| `STY002` | a `first()` in a strategy that finds something the method never uses | R1 |
| `STY003` | an "already" variant of a strategy | R1 |
| `STY004` | a word or a tag the vocabulary says not to write | R3 |
| `STY005` | a skill named in a rule | R8 |
| `STY006` | `player` named in a rule | `vocabulary.md` |
| `STY007` | an already-true state with an empty `do()` | R6 |
| `STY008` | a state word the vocabulary doesn't have | R3 |

A clean lint is not a good ruleset: these catch known shapes, not design.

## R1. A strategy states what makes it possible, then does it with generic verbs

The strategy's `if()` **binds** what makes the plan possible and passes it on: the target's
weakness, the place, the skills by property, and the roles (distinct companions). Its `do()` is
a handful of generic verbs, parameterized by what `if()` bound.

Good (`Examples/CombosLevel.htn`):

```prolog
defeatWithCombo(?t) :-
    if(enemy(?t), vulnerableToLocationCombo(?t, ?locationTag, ?skillTag), locationCanApplyTag(?location, ?locationTag),
       companion(?lurer), companion(?caster), \==(?lurer, ?caster)),
    do(bringEnemyTo(?lurer, ?t, ?location), applyTag(?caster, ?skillTag, ?t)).
```

`if()` binds, it does not guard (owner, 2026-09-26):

- No stack of `not()` for what the verbs already check (already tagged, immune, static). Those
  are the verbs' own cases.
- No `first()` existence check. It hides a choice the strategy should make: bind the thing and
  pass it to the verb.
- No "already" variant of a strategy. The verb's already case covers it.
- No fact that another one implies (`locationCombo` next to `vulnerableToLocationCombo`).

Slop (the deleted core `the_slipstream`): imperative programming. A chain of one-off helpers,
each very specific, with the feasibility hidden inside them:

```prolog
theSlipstream(?e) :-
    if(role(?e, enemy), not(status(?e, dead)), hazard(?trap, snared), trapSite(?r, ?trap, ?p)),
    do(makeTrap(?r, ?trap, ?p), coverAt(?r), bringTo(?e, ?r), try(gatherIntoTrap(?e, ?r)),
       finishTrap(?e, ?r, ?p)).
```

**Test:** could someone read the `if()` alone and say when this strategy works? Is everything
it binds used by `do()`? Is each subtask in `do()` a verb that other strategies use too?

## R2. Verbs are reusable, and each verb's methods are the ways to do it

A verb like "get this tag onto that target" has one method per **way** to achieve it. Every
strategy that needs the tag calls the verb.

Good (`Examples/Combos.htn`): `prepareToUseSkill` has two cases, "already has the skill" and
"get it from an object first"; every strategy that uses a skill calls it.

```prolog
prepareToUseSkill(?a, ?s, ?t) :- if(hasSkill(?a, ?s)), do(goToSameLocation(?a, ?t)).
prepareToUseSkill(?a, ?s, ?t) :- if(companion(?a), not(hasSkill(?a, ?s)), object(?o), canGetSkillFrom(?o, ?s)),
    do(goToSameLocation(?a, ?o), getSkillFrom(?a, ?o, ?s), goToSameLocation(?a, ?t)).
```

Then a strategy is just its roles and its states: in `oilAndBurn(?t)`, `?t` has oil by a
lurer's doing (`applyTag(?lurer, oil, ?t)`, a lure onto the oil), then burning by a second
companion's (`applyTag(?caster, burning, ?t)`, a skill; `applyTag` calls `prepareToUseSkill`,
`useSkillOnTarget`).

**Slop:** helpers used by exactly one strategy (`makeTrap`, `coverAt`, `gatherIntoTrap`,
`finishTrap`).

## R3. Plain game words, and few of them

The vocabulary is the game's, one word per concept (`vocabulary.md`): `companion`, `enemy`,
`at`, `reachable`, `hasSkill`, `skillAppliesTag`, `immune`, `hasTag`, `locationCanApplyTag`,
`hasAggro`. A new predicate needs a reason that the existing ones can't express, and the
owner's agreement.

**Slop:** an invented ontology, e.g. `primer`, `vantage`, `holder`, `exposed`, `guarded`,
`open`, `blast/3`, `reacts/3`, `strike/2`, `mark/2`, `signature/2` as a skill kind,
`suspension`, `ward`, `moment`. Each coined term is one more thing the reader and the planner
must learn.

## R4. Top down, not bottom up

Methods are actually "find a way to achieve state 1", "find a way to achieve state 2"...

The wrong way is to state what to do : "scout the Area, deploy trap, hide in ambush..."

Start from the need and work down: to win I need the enemy dead; dead comes from a combo it is
weak to; the combo needs a location tag and a skill tag; who can bring each? Never start from a
companion and its inventory. And never replace a goal verb (`applyTag`) with the effect verbs
under it just because each state has one way today.

## R4b. The author chooses the plans

The plan set can be written down before any code: one method per winning strategy, operators
with one fixed effect, and the planner only chooses between the strategies. No physics
simulator handed to the planner to search, no optional "in case" branches (a step back, a wait),
no "try every aim, then confirm", no enemy outcome picked by the planner. A step that one
strategy needs lives inside that strategy.

**Test:** state the expected plans for each world first; `check --goal` must return exactly
those.

## R5. The goal is a menu of strategies

The top task's methods are plain alternatives, one per strategy. `FindAllPlans` returns one
plan per strategy that works. `else` is only for "prefer this, else that".

```prolog
defeat(?t) :- if(enemy(?t), not(hasTag(?t, dead))), do(wetAndFreeze(?t)).
defeat(?t) :- if(enemy(?t), not(hasTag(?t, dead))), do(oilAndBurn(?t)).
```

In a puzzle about getting somewhere, the ways live one level down, in the crossing verb
(`crossLink`: walk, a held door, dash, teleport, fill the hole), and solutions come from mixing
them. Don't write one strategy per solution there (`Examples/CrissCross.htn`).

## R6. Operators are game actions with one clear effect

Operators are named `op...`, change only what that action changes, and are what the game
engine executes. An operator with no state effect is fine if it helps the rendering engine
perform (`opSynchronize(?a1, ?a2)`), and so is the no-op operator a verb does when its state is
already true (`opStayInLocation`, `opTagAlreadyOnTarget`: the table in `vocabulary.md`).

## R7. The right level of abstraction

Plan at the level the game needs decisions at: rooms, not tiles; character tags, not stamina
arithmetic. The engine does low-level pathfinding and timing. TrunkThumper is good, but too
fine-grained for this game (health and stamina bookkeeping).

## R8. Levels are facts; components hold no level specifics

A level file is the world (facts) plus its goal. Reusable components don't name specific
characters, areas or skills. killGoblin() is too specific. Skills themselves are not 
named, instead, they have properties, and when you plan, you use skills with said properties

## R9. Short comments that say what a method is for

`% Case 2: the companion doesn't have the skill - get it from an object, then go to the target.` One line per method or
case, and a header that says what the file is. No essays, no design history in the headers.
