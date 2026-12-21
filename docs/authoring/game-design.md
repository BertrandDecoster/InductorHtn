# Designing a cooperative puzzle

The player picks a small kit, reads the room and finds a way to win. A full puzzle
needs **at least two distinct solutions, each requiring both companions**.
A teaching room can isolate one idea.

## G1. Give the player a choice

Start with the [skill effects](vocabulary.md) and the enemy's state machine.
For each vulnerability, identify its trigger, how long it lasts and which
companion can exploit it. Try every legal kit. Look for an effect that helps
one tactic and interferes with another.

Show the obstacle, the enemy's intent and the cost of committing. Give each route
a reason to exist. One might demand precise positioning while another spends a
skill the player could save. Keep the chosen kit fixed during play.

## G2. Make success depend on setup

Attacks can kill basic enemies. Skills change the situation. Give major threats
a vulnerability the team can create or exploit. Try repeated attacks, control,
kiting and bypasses before accepting a room. A universal answer erases the choice.

## G3. Make effects interact

An effect earns its place when it changes a later decision. Stun a returning keeper
and its protection expires while it stands still. A new tag needs a distinct
consequence and at least two ways to apply it. Reuse the [vocabulary](vocabulary.md).

## G4. Count ways by what makes them work

Aim for two or three ways past a major enemy. Group plans by the weakness,
crossing or timing rule they exploit. Swapping actors, equivalent skills or
independent steps adds variants. A useful test is to disable one enabling
condition and see which solutions survive.

| Room | Decision | Ways |
|---|---|---|
| `two_sides` | Either companion can draw the watcher's gaze so the other hits its flank. | One |
| `shield_reforms` | Arrange two hits in one exposed turn, or stun the keeper en route so one attacker has time for two hits. | Two |

## G5. Require active cooperation

Give both companions a job that changes what the other can do. Require a joint
action, a held condition or a short handoff. Bind roles by capability. Check
whether one actor can perform both jobs in sequence or leave a partner idle.
A level can require both actors without requiring both skills.

## G6. Make the map matter

Plan in rooms and crossings. Let the game resolve cells and turns. Explain what
blocks each route. Luring a guard can clear a passage but cannot give the team
a key it carries. Check landing cells, friendly fire and the timing of doors.

## G7. Watch someone play

Ask what they predicted, why they changed tactics and what they would try next.
A satisfying retry tests a new idea quickly. If the player understands the
solution but spends most of the replay walking, shorten the approach.
Record the owner's rating and reason. Metrics flag issues for review.

[Design brief and tests](../reference/level-design-loop.md) · [Research](../research/fun-cross-reference.md)
