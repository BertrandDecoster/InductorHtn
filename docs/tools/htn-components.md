# Components CLI (`htn_components`)

Build, certify, test, and assemble the reusable HTN component library.

```bash
PYTHONPATH=src/Python python -m htn_components <command>
```

## Commands

```
check <file.htn>... [--goal "task(args)."] [--plans N] [--fast]
                                 # C++ compile (after the manifest's deps) with the real
                                 # line:col, lint, and with --goal the plan set. Exit 1 on
                                 # any error. A PostToolUse hook runs it with --fast on
                                 # every .htn edit (.claude/hooks/htn_check.py).
status                           # List all components with certification status
test <path>                      # Run tests for a component
certify <path> [--dry-run]       # Full certification (linter + tests + design)
new <path>                       # Create a component from template
coverage <path>                  # Check design-to-test coverage

play <level> [--solution N | --class LABEL] [-i]   # Plan narrative (grounded effects)
trace <level> [--goal GOAL]      # Decomposition tree visualization

test-all [--layer <layer>]       # Run all component tests
verify <level>                   # deps + tests + plan + fun scorecard (fails on funExpect, F7,
                                 # or a scorecard that cannot be computed)
gate <level | file.htn> [--json] # The hard checks, one table, exit 1 if any fails
                                 # (docs/FUN_METRICS.md section 4a)

cost <level | file.htn> --costs <table.json> [--goal GOAL] [--without FACT] [--fact FACT] [--json]
                                 # The plans, cheapest first, by what each operator costs
cost-check [paths...] --costs <table.json>
                                 # Names the operators without a cost, exit 1 if any
                                 # (default: every component and level of the project)

fun <level> [--ablate] [--loadouts] [--json] [--md FILE]   # Fun scorecard (docs/FUN_METRICS.md)
fun-all [levels...]              # Comparison table across levels
fun-compare <a> <b>              # Side-by-side profile diff
fun-all --range X Y [--bins N]   # Expressive-range grid over two metrics
fun-rate <level> --rating 1..5   # Record a human rating next to the scorecard
fun-calibrate                    # Spearman: which metrics track the ratings

assemble <level> [-o <path>]     # Assemble level + deps into a single .htn
  [--no-verify]                  #   write output without running the verifier
  [--verify-only]                #   run the verifier but skip writing output
  [--skip-compile-check]         #   skip the C++ HtnCompile round-trip
```

## What a plan costs

The planner and the rulesets hold no cost. `htn_metrics/cost.py` prices each operator from outside,
with a *cost model*: any function `(operator, state) -> time, who is busy, what it spends`.
`CostTable` is one written as data (its keys are in its docstring; an example is
`tests/fixtures/costs/two_companions.json`).

- **Every operator needs a cost, and a missing one stops nothing.** `cost-check` names it. The order is: the
  plans whose cost is fully known, by value; then the others, by how many steps have no cost; then the
  plans of an infinite cost (no path on the map). A method's marker
  (`m2_travel(...)`, [query tracing](../upgrades/query-tracing.md)) costs 0 and needs no cost.
- In the engine, `PlanCosts` (`src/FXPlatform/Htn/PlanCosts.h`) does the same with one C++ function per
  operator. Call `CheckRuleset` once, after loading: it logs one message that names what is missing.
- Time is counted in **steps**, one tile walked, never in ticks.
- Each character has a clock, so two who work apart cost the longest of the two, not the sum.
- Life and the like are kept apart, per character, and get a price in seconds only to compare plans.
- A distance comes from the game if it gives one (`CostTable(data, distance=f)`), else from the table's
  fact, else from its default.
- `htn_metrics/grid.py` is such an `f`, from a grid map: `Grid(ground, places).distance(closed, at)`. It floods
  the map once per place and keeps the result, so a distance is a lookup. A place without a way is infinitely far.
- With `leaps`, that distance also uses dashes (over gaps) and teleports (through walls), and waits for their
  cooldown. `CostTable(data, distance, leaping)` keeps them for the operators whose row says `"leaps": true`.

## Concepts

The component system has four layers — **Primitives → Strategies → Goals →
Levels** — with a certification workflow and a 3-layer assembly verifier. The
full conceptual model, directory layout, certification rules, typed-parameter
diagnostics, and assembly verifier codes are documented in
[`../reference/component-system.md`](../reference/component-system.md).

To play an assembled level, guided or blind, see
[`mcp-server.md`](mcp-server.md) and step 4 of
[`../reference/level-design-loop.md`](../reference/level-design-loop.md).
