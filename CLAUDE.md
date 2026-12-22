# CLAUDE.md

InductorHTN: a lightweight HTN planner for C++ and Python. SHOP model, memory-constrained,
stackless execution. This repo is the planner and the tools that check a ruleset (linter, metrics,
gate, MCP server, GUI). **The game's rulesets, vocabulary and design docs are in companions-loop**
(`rulesets/`, `companions-loop/docs/rules/`). How the repos fit: `companions-loop/docs/SYSTEM.md`.

Always enter the Python venv first. On Windows: `source .venv/Scripts/activate`.

**Which rulesets the tools work on:** `--project <dir>` or `HTN_PROJECT_DIR`, a folder with
`components/`, `levels/` and an `htn_project.json` naming its vocabulary
(`src/Python/htn_project.py`). Without one: this repo's `components/`, `levels/` and
`components/vocabulary.md`, which are frozen samples for the tests and docs. No new game rule here.

## Writing HTN rulesets (.htn)

**Use the `htn-author` skill** for any `.htn` work. The short version:

- **The language:** `docs/reference/language.md`. It is test-backed (`python scripts/htn_doctest.py
  docs/reference/language.md`). This is not SWI-Prolog: `\+`, `\=` and `member` are silently
  false; `del`/`add` must be guarded; `else` is not a cut.
- **Quality:** `docs/authoring/rubric.md`, the owner's rules. A strategy's `if()` binds what
  makes it possible (weakness, place, roles), and its `do()` lists the states to achieve with
  generic verbs. Imperative scripts, effect engines, guard stacks and invented jargon are slop.
- **Only the owner's rating says a ruleset is good.** Checks, metrics and the reviewer catch
  known failures; they are not the verdict.
- **A game ruleset** follows `companions-loop/docs/rules/`: the vocabulary, the design order (enemy
  states, world rules, skills, then strategies), the turn rules, the curriculum.
- **Examples, by pattern:** `docs/authoring/patterns.md`. Reference game ruleset:
  `Examples/Combos.htn`. Gold: `Examples/Taxi.htn`, `Examples/Game.htn`,
  `Examples/TrunkThumper.htn`. Good architecture but WIP (see their headers and
  `components/README.md`): GameHack8, GreaseTrap, `components/`.
- **Checks:** a PostToolUse hook runs `python -m htn_components check --fast` on every `.htn`
  edit. `check <file> --goal "task."` prints the plans. The `htn-reviewer` agent scores a
  ruleset against the rubric.

Levels, fun metrics and MCP playtesting: companions-loop's `htn-level` skill.

## Build & Test

See `BUILD.md` for full commands.

```bash
cmake --build ./build --config Release        # build
./build/Release/runtests.exe                  # C++ tests
./build/Release/indhtn.exe Examples/Taxi.htn  # interactive REPL
python -m pytest                              # every Python suite (tests, src/Python/tests, mcp-server/tests, gui/tests)
python -m pytest tests                        # Python: metrics, gate, parity, built-ins sync
python -m pytest src/Python/tests             # Python: bindings, linter, components CLI
PYTHONPATH=src/Python python -m htn_components test-all   # every component and level
PYTHONPATH=src/Python python -m htn_components gate <level>   # the hard checks for a level
```

## Directory Structure

```
src/FXPlatform/Htn/      # HTN engine (HtnPlanner, HtnMethod, HtnOperator)
src/FXPlatform/Prolog/   # Prolog engine (HtnGoalResolver, HtnRuleSet, HtnTerm)
src/FXPlatform/Parser/   # Lexer and parser framework
src/Python/              # Python bindings (indhtnpy), htn_components CLI, htn_metrics
gui/                     # Web IDE (Flask backend with the linter, React frontend)
mcp-server/              # MCP server for AI assistants
Examples/                # .htn examples (the gold ones are listed above)
components/, levels/     # Frozen samples (their words: components/vocabulary.md)
bench/                   # Authoring benchmark and reviewer calibration (hidden answers inside)
docs/                    # All documentation; start at docs/README.md
```

## Documentation Map

- **Language** → `docs/reference/language.md` (test-backed; it wins over any other doc);
  **quality** → `docs/authoring/rubric.md`, `docs/authoring/patterns.md`
- **Debugging and performance** → `docs/reference/ruleset-debugging.md` (why a strategy gave no
  plan, measured optimizations, run-time traps); Prolog → `docs/reference/prolog-reference.md`
- **Recorded rulings and acceptable lint codes** → `docs/reference/ruleset-policies.md`
- **Planner internals** → `docs/reference/planner-internals.md`
- **Component system** (layers, manifests, CLI) → `docs/reference/component-system.md`
- **Level design loop** → `docs/reference/level-design-loop.md`; **fun metrics** → `docs/FUN_METRICS.md`
- **Tools** (REPL, tests, Python, GUI, MCP, components CLI) → `docs/TOOLS.md`
- **Design decisions** → `docs/DESIGN.md`; **fork upgrades** → `docs/upgrades/`; **upstream** → `docs/legacy/`

## Component System

Layers: Primitives → Strategies → Goals → Levels. `PYTHONPATH=src/Python python -m
htn_components <command>`: `check`, `status`, `test <path>`, `test-all`, `certify <path>`,
`trace <level>`, `play <level>`, `verify <level>`, `gate <level | file.htn>` (the hard checks
for a level, one exit code), plus the `fun*` commands (`docs/FUN_METRICS.md`).

Two component trees, both in the words of `components/vocabulary.md` (the originals are in
`archive/pre-vocabulary/` and `archive/pre-tag-system/`): the original tree (primitives
`locomotion`, `tags`, `aggro`, `skills`; strategies `oil_and_burn`, `wet_and_freeze`; goals `defeat`, `clear_location`;
challenge `door`; level `puzzle1`) and GameHack (`components/gamehack/`: primitives
`gh_movement`, `gh_tags`, `gh_aggro`, `gh_skills`, `gh_doors`; strategies `wet_and_freeze`,
`oil_and_burn`, `stun_and_slow`; goals `defeat`, `complete_toy_level`;
levels `gamehack_*`). Run `status` for which are certified.

## C++ Engine Rules

- All terms must come from the same `HtnTermFactory` for unification to work.
- Clear state before each test: `compiler->ClearWithNewRuleSet();`
- Expected test formats:
  - success: `"[ { operator1(args) } ]"`
  - empty plan: `"[ { () } ]"`
  - failure: `"null"`
  - bindings: `"((?X = value))"`
- C++11. Platform code goes in `Win/`, `iOS/` and `Posix/`.
