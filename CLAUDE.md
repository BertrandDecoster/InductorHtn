# CLAUDE.md

InductorHTN: a lightweight HTN planner for C++ and Python. SHOP model, memory-constrained,
stackless execution. This fork is used to write game-AI rulesets for a cooperative puzzle game.

Always enter the Python venv first. On Windows: `source .venv/Scripts/activate`.

## Writing HTN rulesets (.htn)

**Use the `htn-author` skill** for any `.htn` work. The short version:

- **The language:** `docs/reference/language.md`. It is test-backed (`python scripts/htn_doctest.py
  docs/reference/language.md`). This is not SWI-Prolog: `\+`, `\=` and `member` are silently
  false; `del`/`add` must be guarded; `else` is not a cut.
- **Quality:** `docs/authoring/rubric.md`, the owner's rules. A strategy's `if()` binds what
  makes it possible (weakness, place, roles), and its `do()` lists the states to achieve with
  generic verbs. Imperative scripts, effect engines, guard stacks and invented jargon are slop.
- **Rules first:** `docs/authoring/game-design.md`, "The order": the enemy's states, the world's
  rules, a pool of skills with several effects, and last the strategies, which are the names of
  chains that worked in the real game. A level file has facts only.
- **Fun:** same page: several different ways, no companion wins alone, no skill kills. A level
  starts as a design brief the owner approves, before any HTN.
- **Only the owner's rating says a ruleset is good.** Checks, metrics and the reviewer catch
  known failures; they are not the verdict.
- **Vocabulary for game rulesets:** `docs/authoring/vocabulary.md`, one word per concept. Never
  coin a synonym.
- **Concepts first:** `docs/authoring/game-concepts.md`. The owner decides a concept, it is
  written as an HTN rule, then the real game (`companions-loop`, the PufferLib env) is changed
  until the rule is true. No model of the game is written here.
- **The basis first (2026-11-11):** `docs/authoring/curriculum/README.md`. Small envs in rising
  complexity (locomotion, two companions without enemies, one enemy), played and rated by the
  owner stage by stage. `levels/three_paths` is parked until then.
- **Examples, by pattern:** `docs/authoring/patterns.md`. Reference game ruleset:
  `Examples/Combos.htn`. Gold: `Examples/Taxi.htn`, `Examples/Game.htn`,
  `Examples/TrunkThumper.htn`. Good architecture but WIP (see their headers and
  `components/README.md`): GameHack8, GreaseTrap, `components/`.
- **Checks:** a PostToolUse hook runs `python -m htn_components check --fast` on every `.htn`
  edit. `check <file> --goal "task."` prints the plans. The `htn-reviewer` agent scores a
  ruleset against the rubric.

Levels, fun metrics and MCP playtesting: the `htn-level` skill.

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
components/              # Reusable HTN components (primitives, strategies, goals, gamehack)
levels/                  # Puzzle levels
bench/                   # Authoring benchmark and reviewer calibration (hidden answers inside)
docs/                    # All documentation; start at docs/README.md
```

## Documentation Map

- **Language** → `docs/reference/language.md` (test-backed; it wins over any other doc);
  **quality** → `docs/authoring/rubric.md`, `docs/authoring/patterns.md`; **fun** →
  `docs/authoring/game-design.md`
- **Debugging and performance** → `docs/reference/ruleset-debugging.md` (why a strategy gave no
  plan, measured optimizations, run-time traps); Prolog → `docs/reference/prolog-reference.md`
- **Recorded rulings and acceptable lint codes** → `docs/reference/ruleset-policies.md`
- **Commands** → `/htn-create` (a level from a brief), `/htn-audit` (check a level),
  `/htn-improve` (change a ruleset). All three go through the `htn-author` and `htn-level`
  skills.
- **Planner internals** → `docs/reference/planner-internals.md`
- **Component system** (layers, manifests, CLI) → `docs/reference/component-system.md`
- **Level design loop** → `docs/reference/level-design-loop.md`; **fun metrics** → `docs/FUN_METRICS.md`
- **Tools** (REPL, tests, Python, GUI, MCP, components CLI) → `docs/TOOLS.md`
- **Design decisions** → `docs/DESIGN.md`; **fork upgrades** → `docs/upgrades/`; **upstream** → `docs/legacy/`

## Component System

Layers: Primitives → Strategies → Goals → Levels. `PYTHONPATH=src/Python python -m
htn_components <command>`: `check`, `status`, `test <path>`, `test-all`, `certify <path>`,
`trace <level>`, `play <level>`, `verify <level>`, `gate <level | file.htn>` (the hard checks
for a level, one exit code), plus the `fun*` commands (`htn-level` skill).

Two component trees, both in the words of `docs/authoring/vocabulary.md` (the originals are in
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
