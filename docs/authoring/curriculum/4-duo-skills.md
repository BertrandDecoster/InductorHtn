# Stage 4 · Two companions with multi-effect skills

[Play the pack](README.md) · [Turn rules](../game-concepts.md)

Ann dashes up to three cells, passes allies and can push and provoke on impact.
Bob teleports up to two cells through walls or bodies. His landing electrifies
the four neighboring cells, stunning enemies or lighting locks. Both can attack.
Room 2 is rated 3/5. The other five await ratings. Turn counts are winning
scripts, with no claim of optimality.

| # | Env | Wins in | The ways (tested) | What must not work (tested) |
|---|---|---|---|---|
| 1 | `cur4_01_two_keys` | 18 | one: the rock dashed from above onto its plate, Ann dashes onto hers in the turn Bob lands next to the lock | the dash at hand, from where Ann starts: the rock ends against the east wall. Then Ann on her plate and the lock lit: "the gate needs every plate and lock at once" |
| 2 | `cur4_05_each_its_room` | 14 | Ann dashes the brute into the pit and Bob teleports through the wall. Hold both plates together. | Bob in Ann's room: one plate at a time |
| 3 | `cur4_02_two_sides` | 8 | one, and either may be seen first (two scripts): the other hits, the watcher turns on that one, the first hits | the one it looks at: "its guard takes the hit", 2 hearts left |
| 4 | `cur4_03_one_stun` | 3 | one: both land in turn 2, both hit in turn 3 | Ann a turn late: the warden wakes with 1 heart, she goes down. No stun: nothing hurts it. Bob by the wall is not seen |
| 5 | `cur4_04_shield_reforms` | 7 and 8 | **two.** The far end (7): Ann breaks the shield at the west end; both hit in the one turn it has no protection, Ann from the lower row, Bob from the alcove. The stun (8): Ann breaks it, Bob lands next to it on its way and hits it twice | a hit on the shield: nothing. Ann at the far end without Bob: one hit, and at its pylon it has 2 hearts again |
| 6 | `cur4_09_exam` | 49 | envs 1, 4 and 5 in a row; the tested script takes the keeper by the far end | Ann at the warden without Bob: nothing hurts it |

## Solo searches

| Env | Turns searched | Ann alone | Bob alone |
|---|---|---|---|
| `two_keys` | 24 | no win (48 466 states, 405 513 plays, 12 minutes) | no opening of the gate (7 472 states, 63 441 plays) |
| `each_its_room` | 20 | no win (11 792 states, 94 068 plays) | no win (3 653 states, 28 350 plays) |
| `two_sides` | 16 | no win (2 778 states, 33 202 plays) | no win (2 943 states, 31 434 plays) |
| `one_stun` | 10 | no win (116 states, 1 365 plays) | no win (256 states, 2 977 plays) |
| `shield_reforms` | 14 | no win (5 967 states, 57 785 plays) | no win (10 048 states, 103 597 plays) |


These results cover the listed turn limits. The exam is unsearched.
The two gate rooms omit attacks. In `two_keys`, Bob starts on the exit side,
so his test checks gate opening. The searches remove one companion at a time.
The searches were removed on 2026-12-22: these are past results, and no test
checks them after a map change.

[Keeper experiment](../../plans/cooperative-htn.md)
