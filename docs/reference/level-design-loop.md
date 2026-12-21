# Design and test a level

## 1. Write a brief

Follow [the order](../authoring/game-design.md): enemy states, world rules, skills, and
only then strategies. Get the owner's approval before implementing. A
[teaching room](../authoring/curriculum/README.md) only needs the mechanic, winning and
failing replays, and one HTN concept.

The brief has these parts, in this order:

1. **Goal and map.** What counts as victory? What can the player see? Which game is the
   idea borrowed from?
2. **Enemy states.** A table: state, what triggers it, how long it lasts, whether the
   enemy can be hurt in it, what comes next.
3. **World rules used.** Only rules that hold for every enemy. Mark each as in the game
   today, or to change.
4. **Skill pool.** Each skill with all its effects, and how many the player takes.
5. **Effect × rule table.** What each effect does to each rule and state above.
6. **What must not work.** Solo attempts, bypasses, and which effect each strategy
   should lose when it is removed.

**The brief promises no ways.** It lists the chains worth trying. "Ways" is a result,
filled in after step 2 with the replay of each one.

## 2. Find the chains in the real game

Go through the effect × rule table and play each candidate chain. Then search each kit
for wins nobody expected. A chain that wins gets a name and a replay test. Then write
its HTN strategy, bound to the enemy's state facts.

When a room fails, change its facts, its numbers or a skill's effects, and search again.

## 3. Try to break the puzzle in the game

Replay every way from the entrance. Test each companion alone and with the
other idle. Try reversing roles, waiting, ordinary attacks, using a crate as a
partner, teleporting past a barrier and kiting a guard. Delay the critical
response until the window closes. Check the objective even when removing an
actor makes the exit easier.

Keep a replay of every shortcut. Report the actions searched, turn limit and
any timeout. A bounded search cannot establish impossibility beyond its limit.
Repeat on the combined map. See the [keeper experiment](../plans/cooperative-htn.md).

## 4. Check the HTN

A level file has facts only: no method and no operator (lint `STY009`). For every kit,
compare the strategies the planner finds with the wins found in play. A win without a
plan is a missing rule. A plan without a win is a false one.

Follow the [rubric](../authoring/rubric.md). Certify primitives, strategies,
goals and the level in dependency order. Declare classes with `funWay`,
required alternatives with `funIntended`, exclusions with `funForbidden`,
thresholds with `funExpect` and custom victory facts with `funWin`.

From the repository root in an activated PowerShell environment, replace
`<level>` with the level name.

```powershell
$env:PYTHONPATH = "src/Python"
python -m htn_components certify levels/<level>
python -m htn_components gate <level>
python -m htn_components fun <level> --ablate --loadouts -v
```

The [gate](../FUN_METRICS.md) checks the modeled solutions, including causal
depth (default minimum 3 per way). For selectable kits it also rejects a kit
covering every way, a mandatory pick or a dominant kit. A fixed-pair teaching
room tests cooperation separately. Verify each plan against observed game
state, including a replan after a missed window.

## 5. Play and revise

Let the player try without the solution. Ask for a second way. Record their
first prediction, first surprise, reason for choosing a route, rating and
one change to test. Change one variable, then repeat the same checks.
