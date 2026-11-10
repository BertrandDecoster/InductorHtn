# Authoring rulesets

Superseded. The 940-line authoring guide is replaced by a rubric, a pattern catalogue and a skill.

- The language (syntax, semantics, built-ins, traps), test-backed:
  [`language.md`](language.md)
- What good rulesets look like here: [`../authoring/rubric.md`](../authoring/rubric.md)
- Patterns, with the gold examples to read:
  [`../authoring/patterns.md`](../authoring/patterns.md)
- The workflow: the `htn-author` skill (`.claude/skills/htn-author/SKILL.md`)
- What makes a level fun: [`../authoring/game-design.md`](../authoring/game-design.md)
- Debugging and performance: [`ruleset-debugging.md`](ruleset-debugging.md); recorded rulings
  and acceptable lint codes: [`ruleset-policies.md`](ruleset-policies.md)

The old text is in git history (before commit `6ffa1e9`). It contradicted the engine in
places (`else`, `hidden`, `sortBy`, `try`), so don't use it.
