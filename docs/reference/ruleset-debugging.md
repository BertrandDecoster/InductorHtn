# Debugging a ruleset and keeping it fast

What to do once a ruleset is written: find out why it gives the wrong plans, and keep the
planner's work small. The language is in `language.md`; what good looks like is in
`../authoring/rubric.md`. Tool mechanics are in [`../TOOLS.md`](../TOOLS.md).

The engine is a total-order forward-decomposition planner (SHOP model): tasks decompose left
to right, effects apply forward, the search is a stackless depth-first search. You debug a
ruleset by asking the planner, not by reading the file.

## The loop

Design top-down (rubric R4), but **test** bottom-up, so a failure is local: operators and
verbs first, then strategies, then the goal.

1. `python -m htn_components check <file>` (or `indhtn_lint`): fix what it reports. Which lint
   codes are acceptable is in `ruleset-policies.md` POL-7. When the linter and the engine
   disagree, the engine is right.
2. `check <file> --goal "task(args)."` (or `indhtn_find_plans`): compare the plans with the
   expected set you wrote down first. `indhtn_get_decomposition_tree` shows the hierarchy and
   the bindings.
3. Fewer plans than expected: `indhtn_method_failures` (below), before flipping facts by hand.
4. Scenario tests: `indhtn_snapshot_state`, `add_facts`, `remove_facts`, `restore_state` to
   make each method apply in turn; `indhtn_apply_plan` then `indhtn_list_facts` to check the
   effects.
5. Once the plans are right, check that the level is worth playing:
   companions-loop's `docs/rules/game-design.md` and `level-design-loop.md`.

## Why a strategy gave no plan

`indhtn_method_failures` reports, for each method, a `furthestCompleted` histogram: an array
of `N+1` counts for a method with `N` subtasks.

| Reading | Meaning | Fix |
|---|---|---|
| `gateFailCount > 0`, `groundingsN == 0`, `furthestCompleted == []` | the `if()` never held; the body was never entered | add or correct the facts the `if()` asks for |
| the count sits at index `k < N` | the `if()` held, and the body stops at subtask `k` | make subtask `k` succeed (`positions[k]` names it) |
| the count sits at index `N` (`successS > 0`) | this method completes | the problem is further down; move on |

Fix what the named `if()` or subtask needs, run again, and watch the count move right, toward
index `N`. `anyOf`, `allOf` and `parallel()` merge their groundings: read their inner tasks'
own entries. It needs an engine built with `INDHTN_CHOICE_TRACKING` (OFF by default: `docs/upgrades/method-failure-tracking.md`).
Full reference: `../upgrades/method-failure-tracking.md`.

## Execute, sense, replan

A planner plans against a snapshot. A game executes the plan while the world changes, and
plans again when the running plan stops being valid:

```
indhtn_snapshot_state  "t0"
indhtn_find_plans      "defeat(gob)."      # plan against the current world
indhtn_apply_operator  "<next op>"         # ok:true: continue
                                           # ok:false, preconditions_failed: the world moved
indhtn_add_facts / indhtn_remove_facts     # a sensor fires
indhtn_find_plans      "defeat(gob)."      # plan again from the new state
```

`apply_operator`'s `preconditions_failed` is the signal that the plan is no longer valid. Plan
again when the world changed by itself, not after your own operators' effects.

## Measure before pruning

Use the same build and snapshots for each comparison. Include both routes,
each alone, neither, a mid-fight replan and extra irrelevant actors. Measure
median and p95 time to first plan, time to exhaust failures, full enumeration
time and plan counts per way. Track timeouts separately. Use resolution steps
where the query API provides them.

Change one condition or ordering at a time. Compare legal bindings and terminal
states as well as speed. A faster first result can hide a lost alternative.
Move a test earlier only if intervening effects cannot change its truth.
See [HTN examples in games](../research/fun-cross-reference.md).

## Keeping the search small

Measured on this engine by `prototypes/optimization-proofs/measure.py` (resolution steps for
the same query on a slow and a fast version; `src/Python/tests/test_optimization_patterns.py`
keeps them true):

| Pattern | Slow | Fast | Steps |
|---|---|---|---|
| Most constraining goal first | `findRich(?p) :- person(?p), rich(?p).` | `findRich(?p) :- rich(?p), person(?p).` | 31 to 10 |
| A fact instead of `not()` at query time | `ok(?x) :- item(?x), not(excluded(?x)).` | `ok(?x) :- okItem(?x).` | 61 to 15 |
| Count directly | `findall` then `count` | `teamSize(?n) :- count(?n, member(?x, t)).` | 34 to 19 |
| Cut when exactly one rule applies | three open `classify/2` rules | `classify(?x, positive) :- >(?x, 0), !.` | 12 to 9 |

- Never open an `if()` with `companion(?a), companion(?b), f(?a, ?b)` when `f` alone binds
  both: that walks every pair before filtering. Bind the weakness or the place first, the
  roles last.
- Bind a variable before it appears inside `not()`.
- First-argument indexing gives **no gain** on this engine (same steps and time at 8000
  facts). Order a fact's arguments for reading.
- Interchangeable companions multiply plans, not just steps: bind a companion only in the
  method that needs one (`../authoring/patterns.md` P4), or every plan appears once per
  companion.

Recursion and heavy computation:

- A recursive rule needs a base case and a step that shrinks the problem.
  `reach(?a, ?c) :- linked(?a, ?b), reach(?b, ?c).` loops on a cycle.
- Connectivity, shortest paths, arithmetic and counting belong in built-ins, not in planner
  search: `pathNext(?from, ?to, ?next)` is a native shortest path, taken one step at a time.
  Lists are slow in this engine; don't build paths as lists.
- Derive a set once, in a rule the rest of the ruleset asks, instead of in every `if()`.

To prove a rewrite is faster, count resolution steps on the same query:

```python
from indhtnpy import HtnPlanner
p = HtnPlanner(False)
p.PrologCompileCustomVariables(code)          # ?-prefixed variables
p.PrologQuery(query)
steps = p.GetLastResolutionStepCount()
```

More than 20% fewer steps is a real gain.

## Things that go wrong at run time

- `remove_facts` matches the stored string exactly: `"trunkHealth(t, 3)"` (with a space) misses
  `trunkHealth(t,3)`.
- Use `HtnCompileCustomVariables` and `FindAllPlansCustomVariables` for any file with `?x`
  variables. The plain `HtnCompile` expects capitalized Prolog variables.
- `del()` must be ground when the operator runs.
- Sources must be ASCII (`ruleset-policies.md` POL-5).
- Raise `memoryBudgetBytes` for large plan sets; the 1 MB default fails on hundreds of plans.
- A search that finds no plan can leave the rule set locked: use a fresh planner per world
  (`language.md`, "Running").

## Types (the linter only)

The engine never sees types. The linter infers a constant's type from the unary facts it
appears under (`enemy(gob).` makes `gob` an enemy), infers a type for each argument position,
and reports `TYP010` when an argument is provably of a different type. To state a contract the
inference can't reach, put a directive comment above the rule:

```prolog
%:: bringEnemyTo(?lurer: companion, ?e: enemy, ?l: location)
```
