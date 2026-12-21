# The Companions

A single-player tactical puzzle game about coordinating a team. The player
reads enemy intent, chooses a tactic and makes an opening for a partner.
The central challenge is discovering **several ways to win that all need teamwork**.

## Player experience

- Choose a small kit before entering. Each companion has an attack and one skill.
- Read the grid, enemy wind-ups, hazards, protection timers and door conditions.
- Decide who creates an opening and who exploits it. Adapt when a move fails.
- Win the stated objective. Replay to try a different idea.

In the [playtest rooms](../authoring/curriculum/README.md), one person orders
both companions. In the target experience, an AI partner can take either role.
Tactical Focus should let the player inspect and steer the team's plan without
giving away every solution.

## AI design

| Layer | Responsibility |
|---|---|
| InductorHTN | Decompose the objective into viable team strategies. Bind roles by capability and plan shared timing explicitly. |
| Coordinator | Collect orders, advance the simulation and compare observed results with the plan. Replan when a step becomes invalid. |
| Execution | Map simple actions directly and use pathfinding for travel. Reserve learned policies for difficult maneuvers such as luring while dodging. Define observable success and demonstrate a replay before training. |
| Simulation | Resolve cells, timing, collisions and enemy behavior. The game determines whether the plan works. |

[Design criteria](../authoring/game-design.md) · [Mechanics](../authoring/game-concepts.md) · [Level tests](../reference/level-design-loop.md)
