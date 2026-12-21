# Design and test a level

## 1. Write a brief

Use [the design criteria](../authoring/game-design.md). Get the owner's approval
before implementing. A [teaching room](../authoring/curriculum/README.md)
only needs the mechanic, winning and failing replays, and one HTN concept.

- **Goal and map** — What counts as victory? What can the player see?
- **Kit** — What is fixed? What can be chosen before play?
- **Ways** — For each route give the setup, partner response, timing window,
  consequence and reason to choose it. Include the mechanic's source.
- **Failures** — List solo attempts, bypasses and the expected outcome of
  removing each enabling condition.
- **Evidence** — Predict the strategies and valid actor bindings for each test.

## 2. Try to break the puzzle in the game

Replay every way from the entrance. Test each companion alone and with the
other idle. Try reversing roles, waiting, ordinary attacks, using a crate as a
partner, teleporting past a barrier and kiting a guard. Delay the critical
response until the window closes. Check the objective even when removing an
actor makes the exit easier.

Keep a replay of every shortcut. Report the actions searched, turn limit and
any timeout. A bounded search cannot establish impossibility beyond its limit.
Repeat on the combined map. See the [keeper experiment](../plans/cooperative-htn.md).

## 3. Check the HTN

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

## 4. Play and revise

Let the player try without the solution. Ask for a second way. Record their
first prediction, first surprise, reason for choosing a route, rating and
one change to test. Change one variable, then repeat the same checks.
