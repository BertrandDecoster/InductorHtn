# Three paths (first level) - design brief, version 2

Status: **version 2, written 2026-11-11 to the owner's decisions of 2026-11-10
(`docs/authoring/game-concepts.md`). It waits for the owner's approval. The first version
(approved 2026-11-10) was checked against a Python model of the game that I wrote; the model
contradicted the real game and is deleted. The level is in the real game since 2026-11-11
(section "In the real game"): each kit's plan wins there, and two things the brief says cannot
work do work. Not yet rated.**

Rules it is designed against: `docs/authoring/game-design.md` (G1-G7, "The shape of the first
level", "The rules and the game").

## 1. Borrowed idea

- *A Way Out*, *It Takes Two*: two players, each with one tool, and obstacles that open only
  when both tools are used in the same moment.
- *Divinity: Original Sin 2*: an enemy standing in a surface is beaten by the element that
  combines with it, and the surface catches whoever else stands in it.
- *Monster Hunter*, *Gears of War*: a big enemy is toppled for a few seconds, and that window
  is when the team finishes it together.

## 2. World

```
                   lake (wet)
                     |
                  causeway        the golem's post: it bars the way to the lake
                     |
  gallery -------- camp -------- lockHall --[forgeDoor]-- forge
   |  |  \        (start)       (two locks)              (brazier: a new skill)
   |  |   \          |
   |  |  [cage]    arena -------- oilPit (oil)
   |  |  grotto    (ogre)
   |  |  (water spirit)
 ledgeDash, ledgeBlink: one plate each, behind a hole
```

- Two companions start at `camp`. The goal is `defeat(ogre)`.
- **The boss**, `ogre`, guards the `arena`. It has three weaknesses: wet + chilled, wet +
  electrified, oil + burning. A weakness downs it for 3 turns; both companions then take it
  down. At the start no weakness can be completed: the lake is behind the golem, the spirit
  is caged, and no skill burns. The oil is in reach but useless without fire. The ogre is too
  big to stun.
- **Path 1, the golem.** It stands guard on the `causeway` and bars the way to the `lake`.
  Nothing downs it. It follows whoever it notices, so it can be lured off its post; then it
  must be held there, or it follows the companion back. Rooted (stunned, then chilled while
  the stun lasts) away from its post, it never bars the way again.
- **Path 2, the ledges.** Two plates on two ledges off the `gallery`. One ledge is reached
  only by a dash, the other only by a teleport. Both plates pressed together open the cage to
  the `grotto`, where a water spirit lives. The spirit follows whoever it notices, and drags
  a region of water around itself.
- **Path 3, the locks.** Two locks in the `lockHall`: one is lit by `chilled`, one by
  `electrified`. Lit together they open the forge door. In the `forge` a brazier gives a new
  skill.

Every enemy starts on patrol: it takes aggro on the first companion that comes to it, and
keeps it. Walking into the arena is enough to have the ogre after you.

## 3. Kit pool

Three skills. Each companion equips one, so there are three kits. One use does everything the
skill does.

| Skill | One use |
|---|---|
| `frostSkill` | applies `chilled`, from a distance |
| `ramSkill` | dashes to the target, applies `stunned`, takes its aggro |
| `sparkSkill` | teleports, applies `electrified` around where it lands |

The reward of path 3 is `fireballSkill` (applies `burning`, from a distance), which replaces
the skill of the companion who takes it.

## 4. Ways

A full solve has two synchronized steps and a shared finish: one step on the path, one on the
boss (the leap and the cast), then the take-down by both.

| Kit | Path it opens, and its synchronized step | What the path gives | Boss combo, and its synchronized step |
|---|---|---|---|
| frost + ram | **The golem.** One companion is noticed by it and walks it off its post. The ram holder stuns it and the frost lands while the stun lasts: rooted there. | the way to the lake | **wet + chilled.** The ram holder lures the ogre into the lake and dashes out as the other chills the water. |
| ram + spark | **The ledges.** One dashes to its ledge, the other teleports to its own, and they stand on the two plates together. | the water spirit | **wet + electrified.** The ram holder leads the spirit onto the ogre and dashes out as the other electrifies the place. |
| frost + spark | **The locks.** One chills its lock and the other electrifies its own, together. | `fireballSkill`; the frost holder takes it | **oil + burning.** The spark holder lures the ogre into the oil pit and teleports out as the other burns the oil. |

Then, in every way: **the ogre is downed for 3 turns; both companions come to it and each
uses the take-down.**

Why each path belongs to one kit only:

| | The golem | The ledges | The locks |
|---|---|---|---|
| frost + ram | yes | frost cannot cross a gap | nothing electrifies |
| ram + spark | a stun alone wears off; nothing chills | yes | nothing chills |
| frost + spark | nothing stuns | frost cannot cross a gap | yes |

The boss step is one method three times (bring the ogre and the element together, the one
standing there leaps clear, the other casts), used three different ways: the ogre goes to a
pool, a pool comes to the ogre, or a companion changes skill.

**Why the boss step needs two** (the owner's rules, 2026-11-10):

- A combo on a pool reaches everyone standing in it, and everyone next to it still carrying
  its tag. A companion keeps a pool's tag for 2 turns after leaving.
- So the lurer cannot cast from inside, and cannot walk out and cast: it is still tagged next
  to the pool, and by the time the tag is gone the ogre has followed it out.
- A dash or a teleport out in the turn of the cast is clear (the game plays motion before
  tags). The lurer's skill is spent on the leap, so the other companion casts.
- A companion caught in the combo is not lost. It is stunned for 3 turns, which is the
  ogre's whole window: the take-down is missed and the ogre gets up.

**Why the finish needs two:** the take-down counts companions, not uses. One companion using
it twice counts once.

## 5. What must not work

Each line is a rule in `level.htn` or a fact of the world. Each becomes a script played in the
real game; the section "In the real game" says which are played, and which turned out false.

- **The boss first.** No pool the ogre can be lured into completes a combo with the skills
  in hand.
- **One companion alone**, on a path, on the boss step, or on the take-down.
- **Walking out of the pool** instead of leaping: the lurer is caught by its partner's cast.
- **Casting a turn late.** The ogre has left the pool.
- **Taking the ogre down late.** After 3 turns it is up again; the combo has to be set up anew.
- **Walking past the golem**, or through it once rooted on its post. A body always blocks.
  Rooting it where it stands guard closes the lake for good.
- **A stun alone on the golem.** It wears off, and the golem follows again.
- **Kiting the golem**: one companion walks it away while the other slips to the lake. This
  is a question for the owner (question 2): the rules here do not offer it.
- **Rooting the ogre.** It cannot be stunned.
- **A kit on another kit's path** (table above), so no kit collects two rewards.
- **Hiding across a hole** from an enemy and casting from there: an enemy that cannot reach
  the companion it is after gives up and walks home.
- **Taking the ogre's aggro by standing closer.** Only the ram takes aggro.

## 6. Expected plans

| Kit | Way | Plans | Operators | Why one plan |
|---|---|---|---|---|
| frost + ram | golem, then wet + chilled | 1 | 38 | the skills fix every role; the golem is lured to the camp, the only way out of its post |
| ram + spark | ledges, then wet + electrified | 1 | 29 | each ledge takes one skill; only the spark electrifies, so the ram holder lures |
| frost + spark | locks, then oil + burning | 1 | 33 | each lock takes one skill; only the spark holder can leap out of the oil |

Measured with `check --goal "defeat(ogre)."` on each kit, both ways round (six runs, one plan
each; `test.py`, 22 tests). The plans are long, and the scorecard warns above 12 operators.
About a third of each plan is `opMoveTo`.

The kit in the file, frost + ram, step by step:

1. The player walks to the causeway; the golem notices it (`opAggro(golem, player)`).
2. The player walks back to the camp; the golem follows.
3. Together at the camp (`opSynchronize`): the player rams the golem (stunned), the partner's
   frost lands (rooted).
4. The player walks to the lake and back, then to the arena; the ogre notices it.
5. The player walks to the lake; the ogre follows, through the camp and the causeway.
6. The partner walks to the causeway, beside the lake.
7. Together (`opSynchronize`): the player dashes to the causeway, the partner chills the
   lake. The ogre is downed.
8. Both walk into the lake and take the ogre down.

Things in these plans the owner may not want (questions 3 to 5): step 4 walks to the lake
and back before fetching the ogre (the planner opens the way first, then lures); with ram +
spark the player stands in the arena with the ogre and the spirit both after it; with frost +
spark the take-down happens in the burning oil.

## 7. The contract with the game

The concepts, their rules and what the game owes each are in
`docs/authoring/game-concepts.md`. For this level:

| Rule in `level.htn` | What the game must do | Number | In the game today |
|---|---|---|---|
| `enemiesNotice`, `onPatrol` | the ogre, the golem and the spirit take aggro on the first companion they notice and keep it | none | missing |
| `applySkillAggro`: the ram takes aggro | the ram's landing makes its user the target | none | missing |
| `enemiesFollow`, `follows` | an enemy walks after its target unless rooted, stunned or downed | none | exists |
| `enemiesGiveUp`, `returnHome` | across a hole the enemy gives up after N turns and walks home | N (proposed 3) | missing |
| `hasTag` from `pool` | a pool's tag is on whoever stands in it, and 2 turns after | `zoneTagLasts(wet, 2)`, `(oil, 2)`, `(burning, 2)` | exists |
| `useSkillOnLocation`, `leapClear` | the combo reaches the pool and the tagged ones next to it; a leap in the same turn is clear | `comboReach(..., 1)` | on the pool only |
| `downVulnerableAt` | the ogre, on the pool, is downed for 3 turns, then gets up | `downedLasts(ogre, 3)` | the combo kills |
| `takeDown` | two different companions next to it use the take-down within those turns | 2 | missing |
| `openLink` with `bars(golem)`, `stunAndChill` | bodies block; stunned + chilled = rooted for good | `tagStatus(stunned, stunned, 3)` | exists |
| `carriesLocationTag(spirit, wet)` | the cells around the spirit count as water | radius (proposed 1) | missing |
| `unlockDoor` with plates | the cage opens when both plates have a body, and stays open | none | one door per level |
| `unlockDoor` with locks | the forge door opens when both locks are lit, and stays open | lit 2 turns | missing |
| `goals(defeat(ogre))` | the level is won when the ogre is dead; the golem and the spirit stay | none | victory = no enemy left |

The last column is the game of 2026-11-10, before the work. Since 2026-11-11 every row exists
in the game as data a level turns on (`game-concepts.md` says how each was done and played);
the section "In the real game" below says where the game still differs from the rule.

## 8. Words this level adds (waiting for the owner)

They are in `docs/authoring/vocabulary.md`, section "Words waiting for the owner", with the
changes to existing words dated 2026-11-10. The ones a reader meets first: `downed`,
`takeDown`, `takesAggro`, `onPatrol`, `follows`, `home`, `pool`, `carriesLocationTag`,
`tagOpens`, `bars(?e)`, `rooted`.

## 9. The reviewer

The `htn-reviewer` agent scored version 2 **4 of 5** (2026-11-11), with one high-severity
finding. It is a check, not the verdict. (Version 1: 3 of 5, then 4 of 5.)

Fixed after it:
- **High: `takeDown` let one companion take down alone** when the verb is called directly
  (`takeDown(player, player, ogre)`), as a blind player can. It now binds two different
  companions; `test_down_5`.
- `crossLink`'s door way and its barring-enemy way left the companion wherever the opening
  had taken it. Every method now ends across the link.
- `getAggro` on an enemy on patrol relied on the walk to be noticed; a companion already
  standing with it got no aggro. It now ends with `landAggro`.
- `followPath` is in the vocabulary.

Not applied, and why (each is a question for the owner below):
- **Drop the walk to the pool before the lure** (`applyTag`, the location way:
  `reachLocation(?a, ?l), bringEnemyTo(?a, ?t, ?l)`). The reviewer reads the walk as an action
  step, and it gives the "to the lake and back" of the frost + ram plan. Measured without it:
  one plan per kit still, 36 operators instead of 38 for frost + ram, but the lurer fetches
  the ogre first and the golem is rooted with the ogre standing next to both companions.
  Kept, because enemies strike. Question 10.
- **The leap in the strategy's `if()`.** That the lurer needs a dash or a teleport is found
  deep in `leapClear`, not stated by `defeatWithCombo`. Binding it needs a word for "a skill
  that leaps". Question 11.
- **"One use, every effect" is half true in the rules.** A leap (`opDashTo`, `opTeleportTo`)
  uses only the skill's movement, and `useSkillOnTarget` only its tags and aggro: the ram
  leaps out of the lake without stunning anything, the spark teleports out of the oil without
  electrifying. Question 12.
- `landSkillTag` picks the combo with `first()` when a target carries two tags that combine
  with the skill's tag (wet and stunned, hit by chilled). It cannot happen on this map.
- The two-companions-together block is written twice (`stunAndChill`, the locks way of
  `unlockDoor`), as in the reference. A shared verb needs a name from the owner.

## How it is checked

- `python levels/three_paths/test.py`: 22 tests, the plans of every kit, the take-down, the
  aggro rules, the golem, the skills.
- `htn_components gate levels/three_paths`: rows a to h pass (2026-11-11). Row i (blind
  play) is still skipped: **no blind playthrough exists.** Three `htn-playtester` sessions
  were run on 2026-11-11, but the MCP server that was connected is the one from before the
  blind mode (its `indhtn_load_level` has no `blind` option; reconnect with `/mcp`). Each
  session was offered one action per step and followed the plan to a win in 18 moves, so
  they say nothing about how findable the level is, and the gate does not count them.
  What the three players could not tell from the screen, all three the same: what an enemy is
  weak to, why the golem had to be dealt with (they had just walked onto its causeway), why
  the lake made the ogre fall (no `wet` shown on anyone), what the walk to the lake and back
  was for (question 10), where `opDashTo` and `opTakeDown` come from (neither is a skill
  shown), and what the partner did (its steps are played without a word).
- The random baseline (`random_walk`, blind, 20 sessions of 60 moves, seed 1): no win, 29
  legal actions per step on average. Too few sessions to say anything about unintended wins.
- In the real game: the section below.
- The owner's rating: `fun-rate three_paths --rating N --note "..."`.

## In the real game (2026-11-11)

The level is built in companions-loop, one level per kit (`three_paths_frost_ram`,
`three_paths_ram_spark`, `three_paths_frost_spark`; its `docs/THREE_PATHS.md` has the map, the
skills and the commands). The rules file there is this `level.htn` with the kit's two
`hasSkill` facts. Enemies do not strike in these levels.

**What holds.** Each kit's one plan, played operator by operator, wins (ticks 67, 64, 69).
Played and refused by the game: walking past the golem, a stun alone on the golem, the lurer
that does not leap (stunned for the ogre's whole window), one companion using the take-down
twice, one plate, one lock, the two locks three ticks apart, the ram to the teleport's ledge,
the spark through the forge door.

**What the brief says and the game does not do.**

1. **The boss step is not synchronized.** "The lurer cannot walk out and cast: by the time the
   tag is gone the ogre has followed it out" is false. An enemy stops next to its target, so
   when the lurer steps from the water onto the shore the ogre stops in the water beside it.
   The lurer waits two ticks and casts: the ogre is downed by one companion, no leap, no
   partner. Played with the frost holder in the lake; the same holds for the oil. The
   take-down still needs both.
2. **Kiting works** (question 2). The golem follows the companion it noticed and stands
   beside it, off its post; the other brings the ogre through. So the lake is open without a
   root, and "a kit on another kit's path" is false for the lake. Played with frost + spark.
3. **The ram passes a body.** Built as a dash of 2, it crosses the golem when the cell behind
   is free. Only companions pass; the ogre does not.
4. **A cast must land on the ogre**, not on the pool beside it: a cast on the water stuns the
   lake and the ogre "cannot be stunned". Enemies move every other tick, so the cast is timed
   on a tick the ogre rests.
5. **The spark cannot be used into water**: its own cast stuns it. It leaps out of the lake
   and cannot blink back.
6. **The spark carries its user** into the location it casts on.
7. **Back into the burning oil**: the lurer still carries `oil` the tick after leaving and
   would be stunned by the fire; it waits one tick, and the take-downs land on the last tick
   of the window.
8. **With enemies that strike** (tried once): the lurer is struck every 4 ticks while it holds
   an enemy. Frost + ram and ram + spark lose, frost + spark wins with 1 HP left.
9. **The spirit's water is a 3x3 square**, not a room: the plan works because the ogre stands
   in the square and the partner lands just outside it.

**The map had to help** in three places: a hole under the lake's corner and a hole beside the
arena's neck (so that a dash lands clear of the water), and a forge door three cells thick
(with one cell the spark blinked into the forge without lighting a lock).

Not done: the rest of section 5 as scripts (the boss first, casting or taking down late,
rooting the golem on its post, hiding across a hole, aggro by standing closer).

A seeded random search in the real game (random play for 14 ticks from the state after each
operator of each plan, 22,000 plays) won only by the plan's own last step. It reaches a few
ticks from the plan and no further: points 1 and 2 were found by reading the map, and the
search found neither.

## Questions for the owner

0. **The two findings above (points 1 and 2).** Rule or game? If the boss step must need two,
   the game needs something that makes the ogre leave the pool with the lurer (it could step
   onto the lurer's last cell), or the pool's shore must be out of the frost's range. If the
   golem must be rooted, it needs to go home when its target is too far.

1. **Every combo's result is `stunned`** (wet + chilled, wet + electrified, oil + burning),
   my choice, so that being caught costs the same in each way: 3 turns, the ogre's whole
   window. The earlier levels had wet + chilled = frozen and oil + burning = damage. Keep one
   result, or one per combo?
2. **Kiting the golem.** With "first noticed, kept" one companion can walk the golem away
   while the other goes to the lake, with no root. The rules here do not offer it (the way
   past `bars(?e)` is lure + root). In the game it would work unless something stops it: the
   golem could give up and go home as soon as its target is too far, which closes the way
   behind the lurer. Is kiting a way you want, or one to close?
3. **The lurer is struck.** Enemies stay dangerous, and the ogre follows the lurer for many
   turns. The rules say nothing about strikes. Should the lurer need something (a shield,
   speed), or is "stay one step ahead" the player's skill?
4. **Two enemies after one companion** (ram + spark: the spirit, then the ogre in the arena).
   Fine, or should the spirit be led by the other companion?
5. **The take-down in the burning oil** (frost + spark): both companions walk into a burning
   place. No damage in the rules; in the game a burning place hurts. The take-down is used
   from next to the ogre, so they could stand at the pit's edge. Keep, or put the fire out
   first?
6. **The frost and the fireball have one effect**, the ram and the spark have two or three.
   "One use, several effects" suggests each skill should have a second effect. Which?
7. **Dash and teleport ledges.** In the env a dash jumps holes and stops before the first
   body, and a teleport ignores walls. One ledge needs "only a dash" and the other "only a
   teleport": the second is easy (a wall), the first needs a hole a teleport cannot cross
   (too far) but a dash can. I will build it as: dash ledge = a hole of the dash's length,
   out of the teleport's range; teleport ledge = behind a wall. Agreed?
8. **The numbers**: stun 3 turns, downed 3 turns, a pool's tag 2 turns after leaving, a lock
   lit 2 turns, give up after 3 turns. All mine except the 2 turns of the tag.
9. **The cage and the forge door stay open** once opened, as before.
10. **Open the way to the pool before fetching the ogre?** Today yes: the lurer walks to
    the lake (rooting the golem on the way), comes back for the ogre, and leads it there.
    Without that walk the plan is 2 operators shorter and the golem is rooted with the ogre in
    tow.
11. **A word for "a skill that leaps"** (dash or teleport), so that the strategy can say the
    lurer needs one.
12. **What does a leap do with the skill's other effects?** The ram "dashes to the target,
    stuns it, takes its aggro": leaping out of the lake with it has no target. Is a leap
    without a target a use of the skill, with nothing stunned?
