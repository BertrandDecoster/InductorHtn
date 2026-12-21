# Design evidence and practical tests

## What players enjoy

| Evidence | Test in The Companions |
|---|---|
| [Ryan, Rigby and Przybylski](https://selfdeterminationtheory.org/SDT/documents/2006_RyanRigbyPrzybylski_MandE.pdf) connect perceived autonomy and competence with enjoyment. | Ask which route the player preferred and what they learned from a miss. Two hidden routes may feel like no choice at all. |
| [Research on remote cooperation](https://documentserver.uhasselt.be/bitstream/1942/13935/1/APCHI%20p11.pdf) found closely coordinated play enjoyable but harder without communication. | Preview both orders and the shared deadline. Test whether one player directing both actors can anticipate the outcome. The study involved separate players. |
| [Gwen Katz on puzzle curricula](https://thinkygames.com/events/thinkycon/2025/talks/puzzle-design-through-curriculum-design/) proposes guided discovery and transfer. | Teach stun on a stationary threat. Then ask players to recognize that stopping movement while protection expires creates a new opening. |

## What HTN games teach us

| Source | Apply it here |
|---|---|
| [Transformers: Fall of Cybertron](https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter12_Exploring_HTN_Planners_through_Example.pdf) uses compound tasks to exclude irrelevant branches. | Check a target's vulnerability before exploring every approach and actor pair. |
| [Horizon Zero Dawn](https://www.gamedeveloper.com/design/behind-the-ai-of-horizon-zero-dawn-part-1-) uses group and individual planning. | Put the shared deadline and role assignment in the team method. Let each role reuse movement and attack tasks. |
| [Guerrilla's Decima talk](https://www.guerrilla-games.com/read/htn-planning-in-decima) covers backtracking and debugging decompositions. | Trace the first failed binding or subtask when a route vanishes. |
| [SHOP2](https://arxiv.org/abs/1106.4869) plans in execution order and can order candidate bindings. | Try promising choices early for live play. Enumerate all applicable methods during design review. Use [InductorHTN's syntax](../reference/language.md). |

The game examples concern NPC decisions. Here the planner also describes what
a player might discover. Count distinct causal solutions and test for shortcuts
in the real game. Planner time measures search cost. Player difficulty and
enjoyment require playtests. Treat [metric thresholds](../FUN_METRICS.md) as
project criteria with no independent validation for this game.
