# World rules

## Purpose

What companions and enemies do to each other, the same for every enemy and level. One method
for each way the world allows. No enemy, skill or level is named: skills are found by their
effects (`skillHasTag`, `skillAppliesTag`).

## Methods

| Method | Ways |
|---|---|
| `triggerAttack(?a, ?e, ?attack, ?range)` | stand next to it |
| `escapeAttack(?a, ?attack)` | walk, dash, teleport, or be pulled out by the partner |
| `attackWhile(?a, ?e, ?state)` | hit it in that state |
| `breakShield(?a, ?e)` | a push, a pull, another enemy's attack |
| `holdBack(?a, ?b, ?e)` | it cannot move; the partner stuns and pushes it at once; both delay it |
| `delay`, `leapTo`, `pullOut`, `stunTarget` | by the effect of a skill |

## Properties

- A stun does not break a shield. One delay does not hold an enemy back.
- A pull delays an enemy only when its `home` is more than 2 steps away.
- No skill takes aggro: distance decides who an enemy is after, and skills move units.
- `opChangeState` is the one operator for every change of an enemy's state.
- Dash, teleport and the partner's pull are used in `escapeAttack` only when walking is too slow.
  The game's three rooms always leave the time to walk; the other ways are tested here only.
