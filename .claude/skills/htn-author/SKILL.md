---
name: htn-author
description: Use when writing, extending or fixing an InductorHTN ruleset (.htn): a level, a component, an example, or a domain in a benchmark task. Covers the design workflow, the owner's quality rubric, pattern-based example lookup, and the compile/lint/plan/review checks.
---

# Writing an InductorHTN ruleset

Correctness is rarely the problem. **Design is.** Rulesets fail when they become imperative
scripts of one-off helpers, effect engines, or invented vocabularies. Follow these steps in
order.

## 1. Read the references (once per session)

- `docs/reference/language.md`: the dialect. Every example in it is tested. Trust it over
  anything you remember from SWI-Prolog, PDDL or other HTN systems.
- `docs/authoring/rubric.md`: the owner's quality rules, R1-R9, with good and bad code.
- `docs/authoring/game-design.md` (game rulesets): what makes a level fun. No skill kills, no
  companion wins alone, the ways rest on different things.
- `docs/authoring/vocabulary.md` (game rulesets): the only words to use. A concept it lacks
  is a question for the owner, not a new predicate.

## 2. State the need and the strategies before any code

Write down in a few lines, in comments or in your head:
- **The need**, as a task: `damage(?e)`, `travel(?who, ?to)`, `clearLocation(?l)`.
- **The strategies**, one line each: what must become true, in order. Example: "wet, then
  electrified"; "stunned and slowed together by two companions".
- **What makes each strategy possible**, the things its `if()` will bind and pass on: the
  weakness, the place, the roles. Choose skills by property (`skillAppliesTag(?s, stunned)`),
  never by name. Leave to the verbs what the verbs check (already tagged, immune, static).
- **The expected plans** on the sample world: which strategies should work, with whom, and
  how many plans each gives. The author chooses the plans (rubric R4b); the planner only
  picks between them.

Work top-down: from the need to the states that meet it, never from a companion and what it
holds. A new level starts one step earlier, with a design brief the owner approves
(`game-design.md`, "The design brief").

If a strategy reads like "go here, do this, then do that", rewrite it as the **states to
achieve** (rubric R4).

## 3. Look up examples by pattern

Open `docs/authoring/patterns.md`. Name the patterns your design uses (P1 strategy menu, P2
`if()` binds what makes it possible, P4 a verb whose methods are the ways, P6 navigation, and so on). Read the
listed lines of 2-3 examples, and imitate their shape. Pick by pattern, not by subject. Don't
imitate anything the rubric calls slop, and don't copy from `bench/` or git history.

## 4. Write it

- Reuse verbs that exist. Search `components/` and the examples for a verb that already
  achieves the state (`applyTag`, `prepareToUseSkill`, `goToLocation`, `bringEnemyTo`)
  before writing a new one.
- Levels are facts plus a goal. Components never name level-specific characters, places or
  skills.
- Operators are game actions, `op...`, with one clear effect. Guard each one: `del` only what
  exists, `add` only what doesn't.
- One short comment line per method or case. No essays.

## 5. Check (the hook also runs step a on every save)

a. `python -m htn_components check <file>`: compile with real line numbers, plus lint. Fix
   every error. Never weaken a check or a test to get past it.
b. `python -m htn_components check <file> --goal "task(args)."`: compare the plan set with
   what you expected in step 2. **Read the plans.** Too many plans usually means a verb has
   alternatives that should exclude each other. Too few means a condition is wrong.
c. No plan? Probe bottom-up: query each subtask alone, or use the MCP tool
   `indhtn_method_failures` to see which method fails and at which condition.
d. Components and levels: `python -m htn_components test <path>`. Tests assert the plan set
   (`assert_plan_set` for the exact plans, `assert_no_plan`, `assert_state_after` in
   `src/Python/htn_test_framework.py`).

## 6. Review

Ask the `htn-reviewer` agent to review the files (it starts from a fresh context). Fix its
high-severity findings, or explain why a finding is wrong. Report its score to the user as a
check, not as a verdict: the reviewer agrees with the owner only roughly, and a ruleset an
agent wrote is not good until the owner has rated it.
