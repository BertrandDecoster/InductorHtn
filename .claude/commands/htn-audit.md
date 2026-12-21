---
description: Audit a ruleset or a level against the owner's rules - style (rubric), fun (game-design), and the checks - and report a table with the tool output behind each row.
argument-hint: <path to a .htn file or a level directory>
---

Audit: $ARGUMENTS

Change nothing. Report only.

1. **Read** `docs/authoring/rubric.md`, `docs/authoring/game-design.md`,
   `docs/authoring/vocabulary.md` and `docs/reference/ruleset-policies.md`.
2. **Compile and lint:** `python -m htn_components check <file>` (on Windows, activate the venv
   with `source .venv/Scripts/activate`). Classify each warning by `ruleset-policies.md` POL-7.
3. **Plans:** `check <file> --goal "<goal>."` for each goal. For a level, compare the plans
   with the expected plans in its `design.md`.
4. **Style:** have the `htn-reviewer` agent score the files. For a level, also check the order
   (`game-design.md`, "The order"): the level file has facts only (`STY009`), each strategy
   binds the enemy's state facts and would serve another enemy with the same ones, and each
   declared way has a replay in the real game.
5. **Fun** (levels only): `python -m htn_components gate <level>` (the `htn-level` skill)
   and its table, with any blind playthroughs it found. It answers the questions of
   `game-design.md`: at least two ways resting on different
   things (G4), no companion wins alone (G5), nothing reaches `dead` without a combo the enemy
   is weak to (G2).
6. **Report** one table: check, result, and the evidence (a command and its output line). Then
   the findings, most serious first. End by saying that an audit is not a rating: only the
   owner's rating says the file is good. Don't read `levels/fun_ratings.jsonl`; the ratings
   are held out from agents.
