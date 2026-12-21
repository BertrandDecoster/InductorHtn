---
description: Create a new level from a design brief - brief first (owner approves), then the HTN, the checks, a playtest, and the owner's rating.
argument-hint: <level name> <what the level is about>
---

Create the level described in: $ARGUMENTS

Follow `docs/reference/level-design-loop.md` stage by stage. Do not skip a stage, and do not
start a stage before the one before it has passed.

1. **Read** `docs/authoring/game-design.md`, `docs/authoring/rubric.md` and
   `docs/authoring/vocabulary.md`.
2. **Design brief.** Write `levels/<name>/design.md` with the six parts of
   `level-design-loop.md`, step 1, in their order: goal and map, enemy states, world rules,
   skill pool, effect × rule table, what must not work. It promises no ways.
   **Stop and show it to the owner. Write no HTN until the owner approves the brief.**
3. **Find the chains** in the real game (step 2 of the loop). Fill in the brief's "Ways" with
   the ones that won, each with its replay.
4. **HTN.** Use the `htn-author` skill. The level is facts plus a goal over existing
   components, without a method or an operator; a new verb or word needs the owner's
   agreement. Put the ways found and the forbidden shortcuts in the level as `funWay`, `funChoice*`, `funIntended`, `funForbidden`
   and `funExpect` facts, and its win and verbs as `funWin` and `funAction`.
5. **Gate.** `python -m htn_components gate <level>` (the `htn-level` skill). Every row
   passes or the level goes back to its facts, numbers or skill effects; a SKIP on b or f means the brief was not written
   into the level. Show the table.
6. **Blind playtest.** Three sessions of the `htn-playtester` agent, then `gate` again for
   row i.
7. **Report** the brief, the plans, the gate table and the playtest reports. Say plainly that the level
   is not rated yet: only the owner's rating (`fun-rate`) says it is good.
