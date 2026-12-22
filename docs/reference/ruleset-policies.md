# Ruleset policies

Recorded rulings for calls that come up again and again, so a run applies the ruling instead
of asking. The owner's rules for style are in `../authoring/rubric.md`, and for what makes a
level fun in companions-loop's `docs/rules/game-design.md`; where a policy here disagrees with them, they win.
The IDs are stable (POL-2, POL-4 and POL-6 were retired on 2026-11-10: they contradicted the
owner's later rules, or the rubric now covers them).

## POL-1. A mechanic nothing can trigger yet must say so

A world rule with no trigger the player can reach (a hook for a future enemy or place) may
stay only if its comment says it is latent and what would activate it. An unreachable method
without that comment is a bug.

- `SEM004`/`SEM005` on a declared latent method is expected. Report it as "declared latent
  (POL-1)"; don't remove it, and don't accept it on an undeclared method.
- Ruled 2026-07-02.

## POL-3. No dominant kit

Not every kit must win: a kit that fails is content, and finding which challenge stops it is
the player's skill. But no kit may solve most of the level's ways. A kit an order of magnitude
above the others is a bug in the ruleset, not a balance detail. The same goes for a skill that
appears in nearly every winning kit.

- Precedent (2026-06-10): a method that gave one pair of skills 72 full plans, against 6 to 24
  for every other pair, was removed.
- See companions-loop's `docs/rules/game-design.md` G2 ("no always-on answer").

## POL-5. ASCII only in .htn sources

The loader is strict UTF-8 and fails on long dashes and curly quotes. Keep every `.htn` file
pure ASCII, comments included.

## POL-7. Which lint codes are acceptable

The one list. Other docs link here and don't restate it.

| Code | Status | When it is acceptable |
|---|---|---|
| `HTN005` | acceptable | an empty `do()` that is a "nothing to do" fallback, guarded by the negated condition (`components/vocabulary.md`) |
| `HTN006` | acceptable | an operator with no state change that the game engine performs (`opUseSkill`, `opSynchronize`) or that shows an already-true state (rubric R6) |
| `SEM002` | acceptable | a predicate only an operator's `add()` produces, or a fact the level provides (`hasTag/2`, `immune/2`, `hasAggro/2`, `static/1` in a component) |
| `SEM004`/`SEM005` | sometimes | only for (a) a declared latent mechanic (POL-1), and (b) a task a level or another file calls. Anything else is dead code |
| `SEM006` | acceptable | intended recursion, bounded by the world's facts |
| `SYN012` | acceptable | `hidden` or `parallel` as bare atoms; the engine accepts them |
| `VAR003` | **real** | catches typos; the one known false positive is a variable that only chains two conditions |
| `TYP010` | **real** | reported only for provably different types |
| `SEM001` | **real** | an undefined task |
| `STY001`-`STY008` | **real** | the owner's style rules (`../authoring/rubric.md`); a new word (`STY008`) is a question for the owner |
| `STY009` | **real** in a new level; the levels from before 2026-12-21 are reported, not rewritten | a level file holds facts only (rubric R8) |

When the linter and the engine disagree, the engine is right (`check --goal` decides), but
every accepted warning must match a row here or a POL-1 comment.
