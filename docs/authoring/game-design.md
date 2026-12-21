# Designing a cooperative puzzle

The player picks a small kit, reads the room and finds a way to win. A full puzzle
needs **at least two distinct solutions, each requiring both companions**.
A teaching room can isolate one idea.

## The order: rules first

Design in this order. Strategies come last, because they are what the rest allows.

1. **The enemy's states.** What triggers each one, how long it lasts, and in which one
   it can be hurt.
2. **The world's rules.** Stun, aggro, push, elements, terrain. They are the same for
   every enemy and every level.
3. **A pool of skills with several effects.** The player takes only some of them.
4. **The strategies.** A strategy is the *name of a chain of rules* that a kit can
   trigger. **Bait**: enter melee, which triggers the heavy attack; leave its area; hit
   during the recovery.

Never start from a strategy ("an ambush") and add the facts that justify it. A room
that fails a check gets different facts, numbers or skill effects. It never gets a
method of its own.

The tool for step 4 is a table, **effect × rule**: one row per skill effect, one column
per rule or enemy state, and in each cell what the effect does there. A chain is a path
through the cells. A row with one filled cell is an effect that adds no decision.

## G1. Give the player a choice

For each state in which the enemy can be hurt, identify its trigger, how long it lasts
and which companion can use it. Try every legal kit. Look for an effect that helps
one tactic and interferes with another.

Show the obstacle, the enemy's intent and the cost of committing. Give each route
a reason to exist. One might demand precise positioning while another spends a
skill the player could save. Keep the chosen kit fixed during play.

## G2. Make success depend on setup

Attacks can kill basic enemies. Skills change the situation. Give major threats
a vulnerability the team can create or exploit. Try repeated attacks, control,
kiting and bypasses before accepting a room. A universal answer erases the choice.

- **No always-on answer** (2026-09-24). Cut a status that always removes the enemy, a
  permanent armour strip, a disarm.
- **A stun is a setup, not a win** (2026-09-24). It pauses what an enemy does, not its
  timers (2026-11-12).
- **The attack deals 1 heart; a skill does not kill** (2026-11-11). No damage over time
  and no damage modifiers.
- **Companions act first** in a turn (2026-11-12).

## G3. Make effects interact

An effect earns its place when it changes a later decision. Stun a returning keeper
and its protection expires while it stands still. A new tag needs a distinct
consequence and at least two ways to apply it. Reuse the [vocabulary](vocabulary.md).

- The result of a combo is not one of its parts: "if oil + burn = burn, you could have
  skipped the oil part" (2026-09-25).
- A status that plays the same but looks different is a look, not a tag (2026-09-24).
- A skill lands several effects. Fewer skills is better (2026-09-24).
- Add depth by combining the rules that exist, not by adding a rule.

## G4. Count ways by what makes them work

Aim for two or three ways past a major enemy. Group plans by the weakness,
crossing or timing rule they exploit. Swapping actors, equivalent skills or
independent steps adds variants. A useful test is to disable one enabling
condition and see which solutions survive.

- A second way is a second way to defeat, not another way to put the same tag on.
- Several skill combinations reach each way; no single skill does (2026-09-24).
- Ways are **found, not promised**. Report the ones replays and searches found.

| Room | Decision | Ways |
|---|---|---|
| `two_sides` | Either companion can draw the watcher's gaze so the other hits its flank. | One |
| `shield_reforms` | Arrange two hits in one exposed turn, or stun the keeper en route so one attacker has time for two hits. | Two |

## G5. Require active cooperation

Give both companions a job that changes what the other can do. Require a joint
action, a held condition or a short handoff. Bind roles by capability. Check
whether one actor can perform both jobs in sequence or leave a partner idle.
A level can require both actors without requiring both skills.

- **No single companion can carry a plan**, whoever controls it (2026-09-10). Companions
  are interchangeable: cooperation comes from roles, never from a skill only one may have.
- **A ruleset forces a synchronized step** (2026-11-10): both hold a plate, or one does X
  and the other does Y within a frame or two. Binding two roles is not enough.
- "Both companions must work in tandem", and "there must be different ways" (2026-11-12).
- A location combo hits everyone standing there (2026-11-10). Friendly fire is
  encouraged, and a win may lose a companion unless the level protects it (2026-09-25).
- Two companions winning while the human's one idles is acceptable (2026-09-10).

## G6. Make the map matter

Plan in rooms and crossings. Let the game resolve cells and turns. Explain what
blocks each route. Luring a guard can clear a passage but cannot give the team
a key it carries. Check landing cells, friendly fire and the timing of doors.

- The nature of a blocker decides the ways past it (2026-11-10), and each blocker has
  several (2026-09-26).
- A push stays in its location. Only a lure or a hook moves an enemy to another one
  (2026-09-24).
- Doors delimit areas, and nobody wanders from one to another (2026-11-12).
- Look at how real co-op games do this kind of puzzle, and name the borrowed idea
  (2026-09-26).

## G7. Watch someone play

Ask what they predicted, why they changed tactics and what they would try next.
A satisfying retry tests a new idea quickly. If the player understands the
solution but spends most of the replay walking, shorten the approach.
Record the owner's rating and reason.

**Only the owner's rating says a level is good** (2026-09-25). Metrics and the reviewer
catch known failures. A number that improves while a decision disappears is a regression.
Back every claim about a level with tool output.

[Design brief and tests](../reference/level-design-loop.md) · [Research](../research/fun-cross-reference.md)
