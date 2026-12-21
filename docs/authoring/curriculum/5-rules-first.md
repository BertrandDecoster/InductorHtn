# Stage 5 · Rules first, with a kit to choose

[Play the pack](README.md) · [The order](../game-design.md) · [Turn rules](../game-concepts.md)

Three rooms built in the order enemy states, world rules, skill pool, strategies. The
player picks two skills of five, one for each companion, and keeps them for the run.
**Not rated yet.**

```bash
./build/Release/companions_loop.exe --pack curriculum5                    # asks for the kit
./build/Release/companions_loop.exe --pack curriculum5 --kit dash,spark   # Ann's, then Bob's
```

`K` chooses another kit after the end of a room.

## 1. Enemy states

| Enemy | State | Starts when | Lasts | Hurt? | Then |
|---|---|---|---|---|---|
| Ogre, 3 hearts | waiting | | | no | `windingUp` |
| | `windingUp` | a companion is next to it; its hearts are full again | 2 turns, on a locked cell | no | slams the 3x3 around that cell: 2 damage and a push, on everyone |
| | `recovering` | the slam landed | 2 turns | **yes** | waiting |
| Keeper, 2 hearts | `shielded` | it is at its pylon | until a push or a pull | no | `protected` |
| | `protected` | its shield broke; it walks to its pylon | 8 turns | no | `exposed`, if it is not home yet |
| | `exposed` | the protection ran out | until it is home | **yes** | `shielded`, hearts full |

## 2. World rules

They are the same in the three rooms.

- An attack is announced on a locked cell, lands, then its owner recovers.
- A stun pauses what an enemy does, not its timers. It lengthens a recovery, and it makes
  an enemy late.
- An enemy goes after the closest companion. No skill takes its aggro: a dash or a hook turns it
  only by moving someone.
- Any push or pull breaks a shield. An enemy's attack counts.
- A slam hits everyone, the other enemy included.
- In water, a shock or a chill stuns everyone there for 1 turn.

## 3. The pool

Every skill does all its effects in one use, then waits 3 turns.

| Skill | Effects |
|---|---|
| Dash | move 3, over holes · push 2 |
| Teleport | move 2, through walls · electrify the 4 cells around the landing |
| Spark | at range 3: electrify a cross · push it outward 1 |
| Hook | at range 3: pull 1 |
| Frost | at range 2: chill · `cannotMove` for 2 turns |

## 4. Effect × rule

| Effect | Ogre recovering | Shield | Keeper walking home | Water |
|---|---|---|---|---|
| dash, teleport (move) | back next to it in one turn | | | |
| electrify | 1 more turn | | 1 turn late | stuns everyone in it |
| push | | breaks it | takes it back | |
| pull | out of its alcove, room for two | breaks it | takes it back, on a long way only | |
| chill | in water, 1 more turn | | | stuns everyone in it |
| `cannotMove` | | | stops it | |

## 5. The strategies found

| Strategy | Chain |
|---|---|
| **Bait**, stunned twice | One draws the slam and walks out. Both stun the ogre as it recovers. The one with the teleport is back next to it at once and hits three times. |
| **Bait**, pulled out | The same bait. The hook pulls the ogre out of its alcove, and both hit it. |
| **Open the shield**, stopped | A push or a pull breaks the shield. Frost keeps the keeper in place until its protection ends. Both hit. |
| **Open the shield**, delayed | The partner stuns it or pushes it back, then the breaker does once more. Spark does both at once. |
| **Open the shield**, blocked (room 3) | The shield breaks. The hook pulls the ogre onto the one cell that leads to the pylon, and the keeper waits behind its body until its protection ends. The ogre is then in the open, and both can hit it. |
| **Open the shield with the slam** (room 3) | Draw the ogre's slam when the keeper walks past. It breaks the shield, and on an open keeper it takes 2 hearts. |

The HTN is `components/rules/world` (verbs) and `components/rules/enemy_states` (`bait`,
`openShield`). `bait` serves rooms 1 and 3 unchanged. The three level files hold facts only.

## 6. Kit × strategy

Order does not matter: each pair gives the same answer either way round.

| Kit | 1. Ogre | 2. Keeper | 3. Both |
|---|---|---|---|
| Dash + Teleport | – | delayed | – |
| Dash + Spark | – | delayed | – |
| Dash + Hook | pulled out | – | pulled out, blocked |
| Dash + Frost | – | stopped | – |
| Teleport + Spark | stunned twice | delayed | stunned twice |
| Teleport + Hook | pulled out | – | pulled out, blocked |
| Teleport + Frost | – | – | stunned twice, with the slam |
| Spark + Hook | pulled out | delayed | pulled out, blocked |
| Spark + Frost | – | stopped | – |
| Hook + Frost | pulled out | stopped | pulled out, blocked |
| **Pairs that win** | **5 of 10** | **7 of 10** | **6 of 10** |

The planner says the same for the 60 assignments, and for 43 cases with
one effect removed in rooms 1 and 2 (`levels/cur5_*/test.py`).

## 7. How sure is this

The search (`companions_win_search`, in PufferLib) plays the real game rules. "Closed" means
it saw every position that can be reached, so the kit cannot win.

| | Room 1 | Room 2 | Room 3 |
|---|---|---|---|
| A – above | closed, both orders | closed, both orders | **not proven**: none found in 33 to 36 turns, both orders, keeping the best 3000 positions of each turn |
| One companion alone, each skill | closed, no win | closed for the five skills; attack only: none in 80 turns | none found in 61 to 100 turns, three of the searches cut short |

**Effects that decide nothing.** Removing one effect at a time in rooms 1 and 2, these lost
no win: the length of Dash (1 cell does as well as 3). Frost's chill only counts in room 3: without it, no win was found for Teleport +
Frost. The others each lose at least one kit a win.

**Left out:** an ogre with a free cell on each side can be beaten by almost any kit, so the
ogre always stands where one cell touches it.

## 8. Blind playtests

One agent a room, playing the real game with only the text on screen. A check, not a rating.
They played **before** the aggro of Dash and Hook was removed; the kit table was measured again after.

| Room | Won | Kit | How |
|---|---|---|---|
| 1 | run 12 of 40 | Spark + Hook | pulled the ogre out, both hit |
| 2 | run 12 of 40 | Dash + Spark | spark, dash, spark: delayed until the protection ended |
| 3 | run 20 of 50 | Dash + Hook | the slam broke the shield; then the hooked ogre's **body blocked** the keeper's way home |

- **A chain the player found first:** the ogre's body in the keeper's way. It is now a way of
  `holdBack`. The four kits with a hook win with it and no other delay. Forbid moving the ogre
  too, and no win was found for them in 40 turns (best 3000 positions of each turn).
- **Fixed after them:** the texts did not say what breaks the shield, that a shock stuns, or that
  the ogre's hearts come back.
- **Still unclear on screen:** the ogre "chases" but never walks; the turns a skill needs to recharge
  read as the attack's; "struck (-2)" is shown when a shield took the hit.
- The three `htn-playtester` sessions before them could not win: the tool offered no action that
  sets off a slam or attacks. The levels' gate fails on its row i for that reason.
