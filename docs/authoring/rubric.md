# Writing HTN rulesets

Start with the project's vocabulary, world rules and enemy
transitions. Trace each opening back to its trigger. Check which legal kits
can create and exploit it with all effects active. Name the strategies that
emerge, then decompose the objective. Test operators, verbs, strategies and
the goal in that order. Compare the returned plans with the
[wins found in play](../reference/level-design-loop.md).

The rules are promises about the game: each one is tested both ways in the real game
(2026-11-10).

| Rule | Review question |
|---|---|
| R1 | Does `if()` bind the weakness, place and distinct roles used by reusable verbs in `do()`? |
| R2 | Does each verb express one desired outcome, with a method for each way to achieve it? |
| R3 | Does each concept use one word of the vocabulary? |
| R4 | Can you trace each subtask to a state the goal needs? A list of moves ("go here, cast, wait") is a script. |
| R4b | Can you predict the legal plans for this world without letting the planner choose enemy outcomes? No simulator to search, no "in case" branch. |
| R5 | Are independent strategies ordinary alternatives? Reserve `else` for fallback. For navigation, combine choices at each crossing. |
| R6 | Does each `op...` represent an executable action with accurate effects? Explicit synchronization and already-satisfied operators may leave state unchanged. |
| R7 | Do room and tag decisions leave pathfinding and turn resolution to the game? |
| R8 | Are named actors, skills and places confined to level data? Is the level file facts only, without a method or an operator? |
| R8b | Would each strategy serve any enemy with the same state facts? One that fits a single enemy or map is slop. |
| R9 | Does each comment explain a method's purpose in one line? |

**What the owner calls slop:** a script of one-off helpers (`scout`, `deployTrap`, `hide`,
`finish`), an effect engine the strategies go through, an invented list of concepts, a
strategy written for one room.

## Where each thing goes

| File | Holds | Never holds |
|---|---|---|
| `companions-loop/rulesets/components/rules/world` | Verbs, one method for each way the world allows | An enemy, a skill or a level name |
| `companions-loop/rulesets/components/rules/enemy_states` | The strategies, bound to state facts | A position or a level name |
| `levels/<room>/level.htn` | Facts: map, enemy states, skills, goal | A method or an operator |

## Example

```prolog
defeat(?t) :- if(enemy(?t), not(hasTag(?t, dead))), do(wetAndFreeze(?t)).
defeat(?t) :- if(enemy(?t), not(hasTag(?t, dead))), do(oilAndBurn(?t)).
```

Each method offers a way to win. A method can yield several plans through
different bindings. In [Combos](../../Examples/Combos.htn), read
`wetAndFreeze` for the two roles and `applyTag` for the shared verb.
Check [synchronization](patterns.md) in the game as well as in the planner.

## Lint warnings

| Code | What it saw | Rule |
|---|---|---|
| `STY001` | a strategy whose `if()` has two or more `not()` | R1 |
| `STY002` | a `first()` in a strategy that finds something the method never uses | R1 |
| `STY003` | an "already" variant of a strategy | R1 |
| `STY004` | a word or a tag the vocabulary says not to write | R3 |
| `STY005` | a skill named in a rule | R8 |
| `STY006` | `player` named in a rule | the vocabulary |
| `STY007` | an already-true state with an empty `do()` | R6 |
| `STY008` | a state word the vocabulary doesn't have | R3 |
| `STY009` | a method or an operator in a file under `levels/` | R8 |

Run `python -m htn_components check <file> --goal "task."` and inspect the
plans. See [debugging and performance](../reference/ruleset-debugging.md).
