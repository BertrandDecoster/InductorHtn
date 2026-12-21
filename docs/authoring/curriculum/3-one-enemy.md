# Stage 3 · One enemy

[Play the pack](README.md) · [Turn rules](../game-concepts.md)

Turns describe winning scripts. Ratings are out of five.

| Room | What to discover | Turns | Failed shortcut | Rating |
|---|---|---|---|---|
| `cur3_01_attack` | the attack: break the crate, then hit the dummy twice | 7 | walking: the crate is pushed against the dummy and nothing is hurt; one hit on the dummy | 3 |
| `cur3_02_pacer` | wait beside the lane and hit it when it stands next to you (5), or stand in the lane and hit it as it comes (4) | 4 | hitting where it was: nothing; standing in the lane without hitting: it walks into you | 3 |
| `cur3_03_circler` | stand where it comes next to you; hit it there, once a round | 8 | hitting where it was: nothing | 3 |
| `cur3_04_walker` | let it step next to you; hit it on its rest, and again on the turn it would step | 7 | walking up to it: it walks into you | Pending |
| `cur3_05_runner` | it moves after you: spend a turn waiting so that it is the one that comes next to you, then hit first | 4 | walking on: you step next to it, it walks into you, defeat | Pending |
| `cur3_06_striker` | hit while it winds up, step out of the mark, come back while it rests and hit twice | 8 (14 by waiting out of reach each time) | standing and hitting: its strike takes your heart, defeat | Pending |
| `cur3_07_charger` | stepping out of its line: it hits the wall (3 turns); two hits from beside it. The wind-up shows its dash line | 4 | staying in its line: the charge takes both your hearts | Pending |
| `cur3_08_shield` | a room. Come at it off its line: its step towards you ends beside you, with its shield turned elsewhere. Hit on its rest, and again before it steps | 7 | hitting its shield: nothing, and it walks into you | Pending |
| `cur3_09_smasher` | leaving the marked cell in the turn of the smash (the mark counts down), then coming back (3 turns of rest) | 11 | hitting while it winds up: nothing; staying: defeat (you have 1 heart) | Pending |
| `cur3_10_stun` | walking next to it, shocking, hitting twice | 7 | shocking from afar: the stun is spent walking, the hits do nothing; hitting without the shock | Pending |
| `cur3_11_guard_chases` | the guard leaves its doorway to come at you: draw it out two steps, go round it by the other row | 16 | running away: it follows across the whole room and walks you down (tested). Fighting it (played, not a test) | Pending |
| `cur3_12_guard_leash` | Lure the guard out and pass within its leash. beyond 4 cells it turns back and stands in its doorway again | 16 | Running too far resets the guard. | Pending |
| `cur3_13_lunger` | stand on its line, step off when it winds up: it lands on the cell you left, next to you. Two hits while it rests, the third as it winds up again (you act first) | 7 | walking up to it and hitting: two hits, then the lunge takes both hearts | Pending |
| `cur3_14_spitter` | come in by the staircase, to a cell diagonal to it, then next to it. Crossing a line in one turn is safe. **Its wind-up is drawn**: `!!` on the cells to where the spit stops | 8 | the two straight routes (along the bottom then up its column; up then along its row): shot | Pending |
| `cur3_15_coward` | walk at it until the wall stops it (9, no heart lost), or keep your back to it and hit when it arrives (7, one heart lost) | 9 | back turned and waiting: bitten twice | 3 |
| `cur3_17_only_wet` | wait at the pool's edge: one hit while it stands in the water, one more before it steps | 9 | one cell further back: the wet is over after one hit. At the start: it arrives dry | 3 |
| `cur3_18_only_on_ice` | stand where its slide ends: your body stops it on the ice. Two hits | 7 | one cell back: it slides off the ice, nothing hurts it | 3 |
| `cur3_19_shell` | the pick (range 2, rests 3) breaks the shell for good; then it is a walker: hit on its rest and before its step | 7 | the attack alone: nothing | 3 |
| `cur3_20_off_post` | draw it one step past its ground and wait there | 13 | fighting it on its ground: nothing, and it bites. Running: it is back on its post | 3 |
| `cur3_21_from_behind` | Draw the gaze, step aside and hit from the flank. The watcher turns toward the hit. Cross behind it and hit from the new flank. | 10 | hitting the side of its narrow view: its guard takes it, and it bumps you; waiting above it after the first hit: you are in its narrow view when it comes back, and it bumps you | Pending |
| `cur3_22_exam` | bait the lunger, meet the ember at the pool's edge, reach the spitter through the pool, off its lines | 33 | up the spitter's row: shot | Pending |
