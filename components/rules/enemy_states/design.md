# Strategies bound to enemy states

## Purpose

A strategy is the name of a chain of world rules. It binds the facts of the enemy's states, so it
serves any enemy that has them. Each one was written after it won in the real game
(`docs/authoring/curriculum/5-rules-first.md`).

## Methods

| Strategy | Binds | Chain |
|---|---|---|
| `bait(?e)` | `hurtWhen(?e, recovering)`, `attackTrigger` | set off the attack, leave its area, keep the recovery open, hit |
| `openShield(?e)` | `hurtWhen(?e, exposed)` | break the shield, hold it back, both hit |

`keepOpen` has two ways: both stun it and the hitter leaps back in, or it is pulled out and both hit.

## Properties

- Another enemy with the same facts, in another place, gets the same plans.
- No strategy works with one companion.
