# Stage 1 · Movement

[Play the pack](README.md) · [Turn rules](../game-concepts.md)

Turns describe winning scripts. Ratings are out of five.

| Room | What to discover | Turns | Failed shortcut | Rating |
|---|---|---|---|---|
| `cur1_01_walk` | the way round a hole | 9 | walking into the hole | 3 |
| `cur1_02_dash_holes` | the wide hole is crossed only from its edge | 3 | walking into a hole; dashing from one cell short | 3 |
| `cur1_03_teleport_walls` | the way goes where the wall is 1 thick | 7 | teleporting at a wall 2 thick; teleporting from 2 cells before the thin wall: it lands 1 short | Pending |
| `cur1_04_routes_dash` | the hole in front of the start leads into a pocket (a dead end); the dash's way is the long one, north, over the hole 3 wide | 9 | the dash into the pocket: a wall ends it | 3 |
| `cur1_05_routes_teleport` | the same map with the teleport: the thin wall beside the start opens on a corridor that a hole 2 wide cuts (a dead end); its way is north, down through a thin wall into the pocket, and out through the pocket's east wall | 9 | the teleport into the pocket from the start (it lands 1 short); the corridor's hole; the hole 3 wide | Pending |
| `cur1_06_dash_brake` | the exit is straight ahead and the only move is to dash at it: the dash flies over. The way that stops on it is round by the east, where a wall stands behind the exit | 4 | walking (a hole); dashing over the exit, there and back | 3 |
| `cur1_07_teleport_exact` | each jump that gains ground is cast from the one cell that is 2 away from a landing | 6 | a jump onto a hole (it does not swallow here): it lands 1 short; onto a wall with a hole before it: nothing happens | Pending |
| `cur1_08_ice` | a dash that lands on ice slides on: 6 cells, then 7. The dash is needed twice: over the hole before the first lake, and over the hole in the second | 4 | walking into the hole before the ice; walking onto the second lake: the slide stops at the hole's edge | 3 |
| `cur1_09_ice_teleport` | slide to the far wall, teleport back 2 onto the exit | 4 | sliding: it passes over the exit both ways | 3 |
| `cur1_10_crate` | three things to do with the crate: teleport past it (3 turns with three teleports; the tested script walks more and takes 5), break it with two hits (8 turns), or push it, which ends with the crate on the exit | 5, or 8 (3 is possible) | walking only: the crate is pushed onto the exit and stays in the way | 3 |
| `cur1_11_timed_bridge` | walk the bridge, keep the dash for the open hole | 7 (8 with a turn wasted) | dashing along the bridge first (the dash rests when the bridge falls); waiting 2 turns | 4 |
| `cur1_12_exam` | dash, ice and holes together; par 5 | 5 (8 on foot where possible) | walking into the last hole | 4 |
