# Playtest curriculum

Use small rooms to test one mechanic before writing a strategy. Each room needs a
map, a decision, a winning replay, a failed shortcut and the HTN fact it supports.
Get the owner's approval for the brief, then play and rate the room. Keep one
rating per current layout. A changed mechanic or map needs a fresh rating.

| Pack | Focus | Rooms | Awaiting rating |
|---|---|---:|---|
| [1](1-locomotion.md) | Movement and terrain | 12 | 3, 5, 7 |
| [2](2-duo.md) | Joint movement and gates | 9 | 6, 9 |
| [3](3-one-enemy.md) | Enemy intent and vulnerability | 21 | 4–14, 21, 22 |
| [4](4-duo-skills.md) | Two companions with multi-effect skills | 6 | 1, 3–6 |
| [5](5-rules-first.md) | Enemy states and a kit to choose | 3 | 1–3 |

From `companions-loop`, run `./build/Release/companions_loop.exe --pack curriculum5`.
Select a room with Enter. Give Ann's order then Bob's. Use `wasd` to move,
`x` or `f` then a direction to attack or use a skill, and `.` to wait.
Use R to restart, N/B to change rooms and P for the list. Rate 1–5 and add a
reason. Scores are in `assets/packs/<pack>.ratings.jsonl`.

Rebuild rooms from `tools/levels/build_cur*.js` after edits. Check replays in
`tests/integration/CurriculumTest.cpp`. The simulation lives in
`PufferLib/pufferlib/ocean/companions/src`. Keep the [rules](../game-concepts.md)
consistent with observed play.
