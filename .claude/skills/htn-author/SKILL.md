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
- companions-loop's `docs/rules/game-design.md` (game rulesets): the design order (enemy states, world rules,
  skills, then strategies) and what makes a level fun. No skill kills, no companion wins
  alone, the ways rest on different things.
- the project's vocabulary (`htn_project.json` names it) (game rulesets): the only words to use. A concept it lacks
  is a question for the owner, not a new predicate.

## 2. Rules first, then name the strategies

For a game ruleset, write these down in this order (`game-design.md`, "The order"):
1. **The enemy's states** as facts: what triggers each, how long it lasts, when it can be hurt.
2. **The world's rules** it meets, the same for every enemy and level.
3. **The skills' effects**, all of them.
4. **The chains** those allow. A strategy is the name of one, and you write it only after a
   replay in the real game shows that the chain works. It must serve any enemy with the same
   state facts. Never start from a strategy and add facts to justify it.

Then, for any ruleset, state:
- **The need**, as a task: `damage(?e)`, `travel(?who, ?to)`, `clearLocation(?l)`.
- **The strategies**, one line each: what must become true, in order. Example: "wet, then
  electrified"; "stunned and slowed together by two companions".
- **What makes each strategy possible**, the things its `if()` will bind and pass on: the
  weakness, the place, the roles. Choose skills by property (`skillAppliesTag(?s, stunned)`),
  never by name. Leave to the verbs what the verbs check (already tagged, immune, static).
- **The expected plans** on the sample world: which strategies should work, with whom, and
  how many plans each gives. The author chooses the plans (rubric R4b); the planner only
  picks between them.

A plan still **decomposes** top-down, from the need to the states that meet it. That is how a
strategy is written, not how a level is designed. A new level starts with a brief the owner
approves (`docs/reference/level-design-loop.md`, step 1).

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
- A level file has facts and `goals(...)` only, no method and no operator (`STY009`). When a
  level needs something, change its facts or a shared rule, never add a method for it.
  Components never name level-specific characters, places or skills.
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
