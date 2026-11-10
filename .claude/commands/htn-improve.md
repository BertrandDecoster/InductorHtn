---
description: Improve a ruleset from an instruction - baseline the plans, change it with the htn-author skill, and show that the plans changed as intended.
argument-hint: <path to a .htn file or a level directory> <what to improve>
---

Improve: $ARGUMENTS

1. **Baseline.** `python -m htn_components check <file> --goal "<goal>."` for each goal, and
   the tests if it is a component or a level. Keep the plan sets.
2. **Say what will change** before editing: which plans should appear, disappear or stay, and
   which rule of `docs/authoring/rubric.md` or `docs/authoring/game-design.md` the change
   serves. A change to what a level is about goes back to its design brief and the owner
   (`/htn-create`, stage 2).
3. **Change it** with the `htn-author` skill. One change at a time. A new word needs the
   owner's agreement (`docs/authoring/vocabulary.md`).
4. **Verify.** The same commands as the baseline; show the old and the new plan sets side by
   side and explain every difference. Update the tests and `design.md` that state the plans;
   never weaken a test to get past it. For a level, run the `htn-level` skill's checks again.
5. **Review** with the `htn-reviewer` agent, and report its score with the diff. Only the
   owner's rating says the result is good.
