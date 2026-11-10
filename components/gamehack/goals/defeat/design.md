# Defeat

## Purpose

Goal: take an enemy out of the fight. A menu of strategies, one plain method each, so `FindAllPlans` returns one plan per strategy (and per binding) that works: `wetAndFreeze`, `oilAndBurn`. Each lands a location combo the enemy is vulnerable to, and the combo adds `dead`. No skill grants `dead`; `stunAndSlow` is a setup, not a way to defeat. An enemy that already has `dead` has no plan.

## Layer

goal

## Dependencies

- `gamehack/strategies/wet_and_freeze` (wetAndFreeze)
- `gamehack/strategies/oil_and_burn` (oilAndBurn)

## Methods

| Method | Description |
|--------|-------------|
| `defeat(?t)` | Enemy `?t`, not yet dead, is taken out by one of the strategies |

## Required Facts

| Fact | Description |
|------|-------------|
| `enemy(?t)` | Target must be an enemy |
| `hasTag(?t, dead)` | Already out of the fight (optional) |

## Examples

Same world as the strategies: player (iceBlastSkill: stunned), frost (frostSkill: chilled), pyro (fireballSkill: burning, slow) at camp; gob at the hut; a wet lake, an ice rink, a kitchen with oil.

### Example 1: Both strategies

**Given:** gob vulnerable to wet + chilled and to oil + burning
**When:** `defeat(gob)`
**Then:** 4 plans: wetAndFreeze with player or pyro luring (frost chills), oilAndBurn with player or frost luring (pyro burns)

### Example 2: Vulnerable to nothing

**Given:** gob vulnerable to no combo
**When:** `defeat(gob)`
**Then:** no plan

### Example 3: Non-enemy fails

**Given:** no `enemy(player)`
**When:** `defeat(player)`
**Then:** no plan

### Example 4: Already dead

**Given:** `hasTag(gob, dead)`
**When:** `defeat(gob)`
**Then:** no plan

## Properties

| ID | Property | Description |
|----|----------|-------------|
| P1 | Ends dead | Every plan leaves `?t` with `dead` |
| P2 | Two companions | In every plan, two different companions act |
