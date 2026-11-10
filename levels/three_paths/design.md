# Three paths (first level) - design brief

Status: **brief approved by the owner 2026-11-10. The rules (`level.htn`) are tested against
`fsm.py`, a Python model of this level that I wrote. That model is not the real game, and the
real game (`companions-loop` driving the env in `PufferLib/ocean/companions`) contradicts it
in several places: see section 10. Not yet played blind, not yet rated.**
Rules it is designed against: `docs/authoring/game-design.md` (G1-G7, "The shape of the first
level", "The rules and the game").

## 1. Borrowed idea

- *A Way Out*, *It Takes Two*: two players, each with one tool, and obstacles that open only
  when both tools are used in the same moment.
- *Divinity: Original Sin 2*: an enemy standing in a surface is beaten by the element that
  combines with it, and the surface hurts whoever else stands in it.

## 2. World

```
                 lake (wet)
                   |
               causeway         <- the golem: never moves, bars the way to the lake
                   |
 oilPit (oil) -- arena -- camp -- gallery --(cage door)-- grotto
                (ogre)    (start)   |  \                  (water spirit)
                            |     ledgeDash, ledgeBlink (one plate each, behind a hole)
                            |
                         lockHall --(forge door)-- forge
                      (two element locks)        (brazier: a new skill)
```

- Two companions start at `camp`. The goal is `defeat(ogre)`, with both companions unharmed
  (a companion caught in its own combo loses the level).
- **The boss**, `ogre`, is in the `arena`, reachable from the start. It has three weaknesses:
  wet + chilled, wet + electrified, oil + burning. At the start none can be completed: there
  is no water in reach, and no skill burns. It cannot be stunned.
- **Path 1, the golem.** It stands on the `causeway` and bars the way to the `lake`. It is
  `static` (it cannot be lured) and has no weakness (it cannot be killed). The only way past
  is to root it: stunned, then chilled while the stun lasts.
- **Path 2, the ledges.** Two plates on two ledges off the `gallery`. One ledge can only be
  reached by a dash, the other only by a teleport. Both plates pressed together open the
  cage door to the `grotto`, where a water spirit lives. The spirit follows whoever taunts
  it, and the place it stands in is wet. It cannot be stunned.
- **Path 3, the locks.** Two locks in the `lockHall`: one answers to `chilled`, one to
  `electrified`. Struck together they open the forge door. In the `forge` a brazier gives a
  new skill.

## 3. Kit pool

Three skills. Each companion equips one, so there are three kits. A skill gives its holder
two things; a companion does one of them per turn.

| Skill | A cast | A second effect |
|---|---|---|
| `frostSkill` | applies `chilled` | `slow`: on an agent it lands only while that agent can't act (a place or a lock can't dodge) |
| `ramSkill` | applies `stunned` | `dash` |
| `sparkSkill` | applies `electrified` | `teleport` |

The reward of path 3 is `fireballSkill` (applies `burning`, `slow`), which replaces the skill
of the companion who takes it.

## 4. Ways

A full solve has two synchronized steps: one on the path, one on the boss.

| Kit | Path it opens, and its synchronized step | What the path gives | Boss combo, and its synchronized step |
|---|---|---|---|
| frost + ram | **The golem.** The ram holder stuns it and the frost lands while the stun lasts: the golem is rooted and both walk past. | the way to the lake: water to lure the ogre into | **wet + chilled.** The ram holder lures the ogre into the lake and dashes out as the other chills the water. |
| ram + spark | **The ledges.** One dashes to its ledge, the other teleports to its own, and they stand on the two plates together. | the water spirit | **wet + electrified.** The ram holder lures the spirit onto the ogre and dashes out as the other electrifies the place. |
| frost + spark | **The locks.** One chills its lock and the other electrifies its own, together. | `fireballSkill`; the frost holder takes it | **oil + burning.** The spark holder lures the ogre into the oil pit and teleports out as the other burns the oil. |

Why each path belongs to one kit only:

| | The golem | The ledges | The locks |
|---|---|---|---|
| frost + ram | yes | frost cannot cross a gap | nothing electrifies |
| ram + spark | a stun alone wears off; nothing chills | yes | nothing chills |
| frost + spark | the frost never lands: nothing stuns | frost cannot cross a gap | yes |

The boss step is the same method three times (bring the ogre and the element together, the
one standing there leaps clear, the other casts), used three different ways: the ogre goes to
a pool, a pool comes to the ogre, or a companion changes skill.

**The timing rule behind every boss step** (the owner's, 2026-11-10):

- An element cast on a pool hits everyone standing in it, and every companion still close to
  it. Otherwise the lurer could finish the combo itself, standing in the water.
- A companion that walks out of a pool is still close to it for two turns, so it is hit too.
  A dash or a teleport takes it clear.
- The leap and the cast are one turn: the game plays every motion first, then every cast. In
  the next turn the ogre has followed the one who leapt, and the pool is empty.
- Whoever leapt cannot cast for three turns, so only the other companion can use the moment.
  That is why the step needs two.

## 5. What must not work

Each line is checked in the game model (`test.py`; see section 7).

- **The boss first.** No water in reach and no skill that burns: no combo can be completed.
- **One companion alone**, on a path or on the boss.
- **Walking out of the pool** instead of leaping: the lurer is hit by its partner's cast.
- **Casting a turn late.** The ogre has left the pool.
- **A stun alone to get past the golem.** It still bars the way, and the stun wears off.
- **The frost on the golem without the stun**, or on the ogre: it does not land.
- **Rooting the ogre or the spirit.** Neither can be stunned.
- **Killing the golem.** It has no weakness.
- **A kit on another kit's path** (table above), so no kit collects two rewards.
- **Leading the spirit past the ogre and casting as it passes.** The spirit never falls
  behind the companion it follows, so the pool is always where that companion is.
- **Hiding on a ledge** from the ogre and the spirit and casting across the hole: an enemy
  that cannot reach the companion it is after gives up and walks home.
- **Sacrificing the lurer.** Both companions must be unharmed at the end.

## 6. Expected plans

| Kit | Way | Plans | Operators | Why one plan |
|---|---|---|---|---|
| frost + ram | golem, then wet + chilled | 1 | 22 | the skills fix every role |
| ram + spark | ledges, then wet + electrified | 1 | 26 | each ledge takes one skill; only the spark electrifies, so the ram holder lures |
| frost + spark | locks, then oil + burning | 1 | 28 | each lock takes one skill; only the spark holder can get out of the oil |

Measured with `check --goal "defeat(ogre)."` on each kit, both ways round (six runs, one plan
each). The plans are long; the scorecard warns above 12 operators. In each boss step the
caster stands on the side of the pool nearest to it, and the lurer leaps to that side.

## 7. The contract with the game

`level.htn` states rules. `fsm.py` is the game: one step is one simultaneous turn, as in the
real env (`PufferLib/ocean/companions`): intents from the world as the turn begins, then
every motion, then every cast, then the timers. The game reads its world from the facts of
`level.htn`. What it adds is what the rules do not see: how long things last.

| Rule in `level.htn` | What the game always does | Kept true by | Test |
|---|---|---|---|
| `enemiesFollow`: an enemy after a companion walks after it | each turn it walks one link toward where its target stands as the turn begins | no number | game 1-3 |
| `getAggro` needs the companion to stand with the enemy | a taunt is legal only in the enemy's location; a `static` enemy cannot be taunted | no number | game 14 |
| `enemiesGiveUp`: across a hole the enemies lose the companion and walk home | an enemy with no walk to its target drops it and walks to its `home` | `COOLDOWN >= 1`: whoever leapt across cannot cast before they have left | game 13 |
| `useSkillOnTarget`, `landSkillTag`: a slow skill lands only on an object or a stunned agent; chilled on a stunned target = rooted | a `slow` skill misses an agent that can act; a chill on a stunned enemy roots it for good | `STUN = 2`: the frost lands in the turn of the stun or the two after | game 9, 10 |
| `openLink`, `bars(?e)`: nobody passes an enemy that bars the way unless it is rooted | the link is closed to walks, dashes and teleports until then (the game also opens it if the enemy is dead or gone, which cannot happen to the golem) | no number | game 9 |
| `unlockDoor`, plates: two companions stand on them together | the door opens in a turn where every plate has a body on it | no number | game 12 |
| `unlockDoor`, locks: each lock has its tag, landed together | a struck lock stays lit two turns; the door opens when all are lit | `LOCK_LIT = 2`: same turn or the next | game 11 |
| `useSkillOnLocation`: with a companion in the place, it leaps clear and the skill lands in one turn | the motion is played before the casts; the enemy is still in the pool that turn and follows the next | enemies decide as the turn begins | game 7, 8 |
| the same rule: walking out is not a way | a companion who walked out of a place is close to it for `LINGER` turns, and a combo there hits it | `LINGER >= 1` (it is 2, the owner's "two turns to stop being wet") | game 7 |
| `landSkillTagAt`, `defeatVulnerableAt`: the combo tags everyone there and defeats the vulnerable enemies standing there; burning oil becomes a burning place | an enemy dies of a combo only standing in the pool, and only of its weakness; the oil pit gives `burning` afterwards | no number | game 3, 6 |
| `pool`, `hasTag` from a pool, `carriesLocationTag` | a place is a pool while it has its tag or the spirit stands in it | no number | game 6 |
| a companion holds one skill; the brazier replaces it | one skill each, one action per turn, `COOLDOWN = 3` turns after a cast or a leap | no number | game 3, 5 |
| tags that last: `dead`, `rooted`. A stun, a lit lock, a shock are true as they land | the game drops them after their turns; no rule reads one after the step that lands it | `STUN`, `LOCK_LIT` | game 3 |

What the tests show, every claim from tool output (`python levels/three_paths/test.py`,
23 of 23 passing, about a minute; `python levels/three_paths/fsm.py` prints the exploration):

- **Every plan wins in the game**, for the three kits, both ways round, and with idle turns
  added anywhere outside a synchronized step (40 random delay patterns per plan).
- **After a plan, the planner's facts and the game's are the same**: who is where, who is
  after whom, what is locked, who holds what, who is dead or rooted.
- **One companion alone never wins**: every game one companion can reach while the other
  waits was visited, from the start and again from the moment the path is done.
- **Two companions win one way only**: every game two companions can reach was visited (25 813
  games for frost + ram, 69 317 for ram + spark, 106 554 for frost + spark). Every win opens
  the kit's own path, lands the kit's own combo, and ends with a turn where one companion
  leaps and the other casts. With ram + spark the pool goes where the spirit goes, so the
  ogre can die in six different places; the way is the same.

My first version of the game had four holes. The search found the first and the last; I saw
the other two while writing it, and the search confirms them (with the rule removed, it finds
the win). Each one is now a rule:

| Hole | Rule that closes it |
|---|---|
| I made enemies react a turn late, to give the cast a second turn. The spark holder then led the spirit through the arena and cast as it passed, alone. | Enemies decide from the world as the turn begins, as in the real env. The leap and the cast are one turn. |
| Hiding on a ledge with the ogre and the spirit waiting in the gallery, then casting across the hole, alone. | An enemy that cannot reach its target gives up and walks home (`home`, `enemiesGiveUp`). |
| Stun the ogre in the lake, chill it: rooted there for good, then chill the lake at leisure. No leap. | The ogre cannot be stunned (`immune(ogre, stunned)`). |
| Stun the spirit so it falls behind, then cast as it walks past the ogre. No leap. | The spirit cannot be stunned (`immune(spirit, stunned)`). |

The second rule also removed a plan: with ram + spark the planner used to lure the ogre to
the gallery first and take it into the grotto after the ledges. The ogre now goes home when
its target dashes onto a ledge, so that plan is gone and the kit has one plan, as designed.

Not covered: the model is this level's, in Python, not the real env. The real env has no
operator for most of these actions yet (see "Questions").

## 8. Words this level adds (waiting for the owner)

None of these is in `docs/authoring/vocabulary.md`. The lint flags the first five (the facts and
rules), and the test `test_linter_style` fails on them until they are ruled on. The other verbs of the file
are the vocabulary's, written as in `Examples/CombosLevel.htn` and `CrissCross.htn`.

| Word | Meaning | Why no existing word |
|---|---|---|
| `carriesLocationTag(?c, ?tag)` | the place `?c` stands in gives the tag | the water spirit; `locationCanApplyTag` is for places |
| `tagOpens(?lock, ?tag, ?d)` | a lock that the tag lights; all of a door's locks lit open it | `plateOpens` means standing on it |
| `home(?e, ?l)` | where an enemy walks back to when it gives up | see `enemiesGiveUp` |
| `pool(?l, ?tag)` | a rule: the location gives the tag itself, or something that carries it stands there | keeps `locationCanApplyTag` a plain fact |
| `openLink(?from, ?to)` | a rule: nothing is in the way of the link (no blocker, an unlocked door, a rooted enemy that bars it) | one place for what walking and leaping both ask |
| `bars(?e)` | a `blockedLink` nature: an enemy stands in the way | agreed 2026-11-10 as "the nature of the block"; only the spelling is new |
| `rooted` | a tag: held in place for good; chilled landing on a stunned target | the owner's word; `stunned` wears off, `static` is a nature |
| `stunAndChill(?t)` | strategy: one stuns, the other's chill lands while the stun lasts | `stunAndSlow` has the same shape with other tags |
| `useSkillOnLocation(?a, ?s, ?l)` | from beside a place, a skill lands on the place and on everyone there; a companion standing there leaps clear in the same turn | `useSkillOnTarget` needs the same location |
| `applySkillTagsAt`, `landSkillTagAt` | `applySkillTags` and `landSkillTag` for a place, named like `defeatVulnerableAt` | the three location combos, keyed by the place |
| `standBeside(?a, ?l)` | next to a place, not in it: walks toward it and stops one link short | `reachLocation` would need the side chosen by the caller |
| `leapClear(?b, ?from, ?to)` | out in one turn over an open link, by a dash or a teleport | `crossLink` walks an open link |
| `getSkill(?a, ?s)` | holds the skill: already, or from an object | `prepareToUseSkill` also walks to a target; here the skill is fetched before the lure |
| `enemiesGiveUp(?a)`, `returnHome(?e)` | the enemies after a companion lose it and walk home | `loseAggro` exists in the vocabulary but says nothing of where the enemy goes |
| `opUseSkillOnLocation`, `opSkillAlreadyHeld` | operators for the above | |

## 9. The reviewer

The `htn-reviewer` agent scored the first version 3 of 5 and the revised one 4 of 5 (all
seven findings of the first pass fixed, no new high-severity one). It is a check, not the
verdict.

Fixed after it:
- `stunAndChill` was a script of four operators that granted `rooted` itself. It now lists
  the states with the vocabulary's verbs (`prepareToUseSkill`, `useSkillOnTarget`), and
  `rooted` is what chilled does when it lands on a stunned target (`landSkillTag`).
- Rooting an enemy that is already rooted aborted the search; `landTag` now has the case.
- `getSkillFrom` let any companion take any skill at any object.
- A skill used on a pool landed no tag, and the oil vanished. It now tags everyone there and
  the oil becomes `burning`, as the vocabulary's combo table says.
- The frost's "slow" rule was only a comment. `useSkillOnTarget` now reads `skillHasTag(?s, slow)`.
- Fact order chose where the caster stands and where the lurer lands (`first(linked(...))`).
  The caster now stands on the nearest side and the lurer leaps to it.
- `leapClear` ignored what is in the way of a link; it now asks `openLink`, as walking does.
- From the second pass: `stunAndChill` binds `not(immune(?t, stunned))` as `stunAndSlow` does;
  `getAggro` refuses a `static` enemy; a location's own tag (`locationCanApplyTag`, a fact) is
  kept apart from a carried one (`pool`), so the lure never aims at the spirit's own grotto
  and burning never deletes a tag that is not there; the walk home is `opMoveTo`.

Kept, and why:
- **A location's tag is lost on leaving** (`hasTag` derived from `at`). `vocabulary.md` says an
  agent keeps its tags. If the ogre stayed wet after the lake, one companion could shock it
  anywhere and skip the synchronized step. Question 6.
- **`home`, `enemiesGiveUp`, `returnHome`.** No winning plan uses them: they state what the
  game does when a companion crosses a hole with an enemy after it, and without that rule in
  the game one companion wins alone (section 7). The reviewer would drop them. Question 2.
- **`leapClear` repeats the dash and teleport ways of `crossLink`** (four short methods). Left.
- **Only one way past an enemy that bars the way** (root it). `game-design.md` G6 also names
  killing it and luring it away; the golem's facts (`static`, no weakness) rule both out, and
  I did not write ways that no test can exercise here.

## 10. Against the real game (read 2026-11-10, nothing changed there)

The owner's question: why is the check not made in the real loop, which holds the env and its
lenses? It should be. What reading both repositories shows:

| The level needs | The real game today |
|---|---|
| a taunt: the ogre follows whoever took its aggro | no taunt; an enemy chases the nearest companion it perceives and switches each turn |
| an enemy that cannot reach its target gives up and goes home | it stands still and keeps its target; it gives up only by distance |
| walking out of a pool leaves a companion close for two turns | no such rule; the walker keeps `wet` for the zone's duration, and a combo hits only who stands on the zone |
| a companion hit by its own combo loses the level | it takes 1 damage; the game is lost on team down only |
| a skill is a cast or a leap, one per turn | one skill slot, one use: a dash that tags does both at once |
| a rooted golem can be walked past | a living body always blocks its cell; only a teleport or a push gets past |
| the frost misses an agent that can act | any tag lands on whoever stands on the cell |
| two doors, element locks | one gate per level, opened by plates only |
| the spirit makes its place wet | nothing makes a moving agent's cell count as a zone for a weakness |
| `defeat(ogre)` wins | victory is no living enemy, the golem and the spirit included |
| enemies are harmless and share a room | they strike an adjacent companion; two bodies never share a cell |

The same in both: one simultaneous turn (intents, motion, then tags), enemies deciding as the
turn begins, an enemy dying of a combo only standing in the pool, plates pressed by any body
in the same tick with a gate that stays open, dash over holes, teleport, stun as a timed
status, stunned + chilled = rooted as a reaction, immunity, the three weaknesses as data.

What exists to make the check there: the level builders (`tools/levels/build_*.js`), key-script
integration tests that assert victory (`tests/integration/CombosDuoTest.cpp`), a C API that
steps the env and reads the whole state, and room lookup from cells. What does not: a taunt, a
path from this level's operators to the env (most have no lens), and any test that plays an
HTN plan in the env. The real game runs from this repository with
`companions_loop.exe --level <name> --assets-dir <dir> --keys "..."`.

## How it is checked

- `htn_components gate levels/three_paths`: rows a to h pass. Row i (blind play) is skipped
  until a blind playthrough is logged. Row d now counts the ways over the kits when the
  level declares kits (`src/Python/htn_metrics/gate.py`), as row b already did. Row e
  measures the depth of the kit in the file only (6).
- Blind playtest, three sessions per kit: not run yet. The MCP server has to be reconnected
  first (`/mcp`), then the `htn-playtester` agent.
- The owner's rating: `fun-rate three_paths --rating N --note "..."`.

## Questions for the owner

1. **The leap and the cast are one turn**, not "the next frame". With one simultaneous turn
   per step (motion, then casts), a second turn for the cast is what opened the first hole
   above. Is "the dash and the cast in the same turn, the dash played first" what you meant?
2. **Three more rules than the brief had**: enemies give up and go home; the ogre and the
   spirit cannot be stunned. Each closes a way to skip a synchronized step. Keep them?
3. **The words in section 8.**
4. **Where the game lives.** `fsm.py` is a model of this level only. The real env
   (`PufferLib/ocean/companions`, driven by `companions-loop`) has the same turn structure
   but only `opSynchronizeOnPlates` and `opApplyTag` are wired to it, and plates, doors and
   the win are game-layer C++ there. Porting the level means changes in those two
   repositories, which I have not touched.
5. A companion caught in its own combo loses the level: still assumed.
6. **A location's tag is lost on leaving the location** in this level (in the game it lasts
   two turns, your "two turns to stop being wet"). `vocabulary.md` says an agent keeps its
   tags when it leaves, and `Examples/Combos.htn` relies on that. Which one holds from now on?
7. **Stunned + chilled = `rooted` is a fourth combination.** `vocabulary.md` says there are no
   others than the three location combos. Is this one accepted?
8. **The cage and the forge door stay open** once opened (as in `Examples/CombosLevel.htn`).
   The level depends on it: both companions leave their plates to enter the grotto.
   `vocabulary.md` says a door locks again when its plate is left. Keep the latch here?
