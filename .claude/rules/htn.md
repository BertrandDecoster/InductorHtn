---
paths:
  - "**/*.htn"
---

# Writing .htn files

Before you write or change a ruleset, use the `htn-author` skill. It covers the workflow,
the rubric, the patterns and the checks.

**The owner's quality rule** (`docs/authoring/rubric.md`):
- **R1.** A strategy's `if()` binds what makes it possible and passes it on: the target's
  weakness, the place, the skills chosen **by property**, the roles (distinct with `\==`). It
  does not guard: no `not()` stack for what the verbs check, no `first()` existence check, no
  "already" variant. Its `do()` lists the **states to achieve**, with generic verbs that other
  strategies share.
- **Rules first:** enemy states, then world rules, then skills. A strategy is the name of a
  chain they allow. It is written after a replay shows it works, and serves any enemy with the
  same state facts (companions-loop's `docs/rules/game-design.md`, "The order").
- A file under `levels/` has facts only, no method or operator (`STY009`).
- The author chooses the plans: write the expected plan set first (R4b).
- What makes a level fun (several different ways, no solo, no skill that kills): companions-loop's `docs/rules/game-design.md`.
- A script of one-off helpers ("scout, deploy trap, hide, finish") is slop.
- An effect or reaction engine that the strategies go through is slop.
- Invented jargon is slop. Use plain game words, and few of them.

**Vocabulary** (the project's vocabulary (`htn_project.json` names it)): one word per concept (`companion`, `enemy`,
`at`, `hasSkill`, `skillAppliesTag`, `hasTag`, `immune`, `locationCanApplyTag`, `hasAggro`). Never
coin a synonym; a concept that isn't listed is a question for the owner. The reference game ruleset is
`Examples/Combos.htn`.

**Dialect traps** (`docs/reference/language.md` explains and tests each one):
- Variables are `?x`, constants lowercase, and `if()` is required even when empty.
- `del` of a missing fact, or `add` of an existing one, is an error that **aborts the whole
  search**. Guard every operator in the calling method's `if()`.
- `else` is not a cut. A do-nothing `else, if()` fallback can let a plan skip work. Use the
  negated condition.
- `try()` commits: once it has run, the plan without it is never tried.
- An SWI built-in (`\+`, `\=`, `member`, `length`, `append`, `atom`, `var`) is **silently
  false**. There is no `;`. `/` on integers is integer division.
- Game rulesets move in one step (`goToLocation`; the engine pathfinds). Elsewhere, navigate by
  `pathNext` recursion, never 1-, 2- and 3-hop ladders.

**Checks:** a hook runs `python -m htn_components check --fast` after every `.htn` edit. Run
`check <file> --goal "task(args)."` to see the plans. Before calling the work done, have the
`htn-reviewer` agent score it.
