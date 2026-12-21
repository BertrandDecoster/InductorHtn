# The Counterweight

Run from the InductorHtn root. Requires Node and the sibling
`companions-loop` Release build including `build_level_rules.exe`. Pick one
pair before entering. The launcher builds local assets and starts the game.

**Git Bash**

```bash
bash prototypes/coop-play/play.sh dash_teleport
```

**PowerShell**

```powershell
.\prototypes\coop-play\play.ps1 -Kit dash_teleport
```

Other pairs are `dash_spark` and `teleport_spark`. The first skill goes to
Ann, the second to Bob. Enter Ann's order then Bob's. Use WASD to move, F
then a direction for a skill, X then a direction to attack, and period to wait.

Hold both plates and electrify the lock in the same turn. Get **both**
companions through the gate. The lock can trigger the gate even when the
combat log says the electricity has no effect.

| Skill | Effects |
|---|---|
| Dash | Move up to three cells, push on impact and provoke. The crate ignores provocation. |
| Teleport | Move up to two cells through obstacles and electrify neighbors at the landing. |
| Spark | Target the ground at range three, electrify the cross and push outward. |

<details>
<summary>Solutions and playtest findings</summary>

| Pair | Crate use | Winning replay |
|---|---|---|
| Dash + Teleport | Hold the west plate. Dash to the east plate while teleport lights the lock. Teleport again to cross the pit. | 17 turns |
| Dash + Spark | Fill the pit. Cast from the west plate as the partner reaches the east plate. | 15 turns |
| Teleport + Spark | Same bridge and cast. | 15 turns |

**Keep the crate decision.** A blind agent won with all three kits. Filling
the hole with Dash + Teleport leaves the west plate empty when the lock lights.
With Spark, using the crate as a weight can open the gate and strand the caster.
Two aligned walkers or repeated dash impacts can move the crate.

**The choice is mostly at loadout time.** Both Spark kits can use the same
inputs without Ann's skill. Spark's push adds no necessary decision in these
wins. The long walk after the gate opens adds little. This works best as a
teaching puzzle. The [keeper](../../docs/plans/cooperative-htn.md) offers
more choice within one run.

</details>

## Verify

```powershell
.\.venv\Scripts\python.exe prototypes/coop-play/replay.py
$env:PYTHONPATH = "src/Python"
.\.venv\Scripts\python.exe -m htn_components gate prototypes/coop-play/gate/gate.htn
.\.venv\Scripts\python.exe -m htn_components gate prototypes/coop-play/keeper.htn
```

[Grid replays](replay.py) and [HTN plans](gate/gate.htn) are independent
checks. Operators describe decisions. The game runs recorded inputs, with
movement and cooldowns resolved per turn. The source of the map and skills
is [build.js](gate/build.js). Generated files live under `gate/assets`.

The planner checks solo variants. Replaying all three kits with either actor
idle fails to open the gate. This is a sample of grid play, not an exhaustive
search. The two blind agents played the grid directly, so the MCP playthrough
row is skipped. Turn counts are examples, with no optimality claim.
