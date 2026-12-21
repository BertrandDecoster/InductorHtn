---
name: htn-level
description: Use when designing, checking or playtesting a puzzle level (levels/*): the gate, the fun scorecard, way and kit declarations, verify, and playing a level through the MCP level tools. For writing the rules themselves, use htn-author first.
---

# Level design loop and fun metrics

Design rules first (`game-design.md`, "The order"): enemy states, world rules, skill pool, and
the strategies last, as the names of chains that worked in the real game. `funWay` declares
the ways you **found**.

Iterate a level like this:
1. One hypothesis, about one enemy state, one rule or one skill effect.
2. One change to the facts, the numbers or a skill's effects. Never a method for this level.
3. `gate <level>`: the check. Fix what fails before going on.
4. Blind playtest: run the `htn-playtester` agent on it, three sessions or more. It plays
   through the MCP level tools with `blind=true` and cannot read the level.
5. Run `gate` again: row i now reads the playthrough logs.
6. The owner tries it and rates it.

**`gate` is the check. It is not the verdict.** A level that passes the gate has none of the
known failures. Only the owner's rating says a level is good (`game-design.md` G7), and a
level an agent wrote is suspect until it has one.

Rules: `docs/reference/level-design-loop.md`. Tools: `docs/tools/mcp-server.md`
(`indhtn_load_level`, `indhtn_observe`, `indhtn_actions`, `indhtn_act`, `indhtn_undo`,
`indhtn_explain`, `indhtn_fun`). `.mcp.json` starts the server via `mcp-server/launch.py`, and
`python mcp-server/launch.py --check` verifies the setup. Playthroughs land in `.playthroughs/`
(gitignored).

## The CLI (`PYTHONPATH=src/Python python -m htn_components <command>`)

```
gate <level | file.htn> [--json] # the hard checks: one table, exit 1 if any fails
verify <level>                   # deps + tests + plan + fun scorecard
play <level> [--solution N | --class LABEL] [-i]   # plan narrative (grounded effects)
trace <level> [--goal GOAL]      # decomposition tree
fun <level> [--ablate] [--loadouts] [--json] [--md FILE]   # the scorecard behind the gate
fun-all [--range X Y]            # comparison table; --range = expressive-range grid
fun-compare <a> <b>              # side-by-side profile diff
fun-rate <level> --rating 1..5   # held-out human rating -> levels/fun_ratings.jsonl
fun-calibrate                    # which metrics track the ratings (Spearman)
```

## The gate

`gate` takes a level under `levels/` or a standalone `.htn` file with `goals(...)`. It prints
`gate | PASS/FAIL/SKIP | evidence`, then the scorecard's warnings. These rows are hard, and
nothing else is:

| | gate | fails when |
|---|------|-----------|
| a | source | it does not compile, lint reports an error, or the level's `test.py` fails |
| b | ways | a declared way has no plan, a plan uses no declared way, or a `funExpect` is missed (SKIP: no `funWay`) |
| c | solo | a companion still wins with every other companion removed, or a plan has one acting companion |
| d | different | two ways rest on the same things: no fact kills one and leaves the other (with one way per kit: no kit reaches one without the other) |
| e | depth | some way has causal depth under 3 |
| f | kits | a kit reaches every way, a pick is in every winning kit, or a kit dominates another (SKIP: no `funChoiceSpace`) |
| g | shortcuts | a plan skips a `funIntended` group or uses a `funForbidden` operator (SKIP: none declared) |
| h | budget | planning the goal takes longer than the manifest's `budget.plan_ms` (default 5000) |
| i | blind play | no blind playthrough won, or one won with a single companion (SKIP: none logged) |

A SKIP on b means the design was never written down. Declare the ways.

## Declarations (facts in `level.htn`)

```prolog
% The ways to win (found in play). A plan belongs to a way when it used that
% method, task or operator. A plan that uses no declared way fails gate b.
funWay(wet, wetAndFreeze).
funWay(oil, oilAndBurn).

% Kits (design brief, part 4): pick 1 of these; what each pick adds to the world.
funChoiceSpace(kit, 1).
funChoice(kit, frostSkill).
funChoiceFact(frostSkill, hasSkill(frost, frostSkill)).
% With a slot, the sweep tries every assignment of picks to slots:
% funChoiceFact(frostSkill, frost, hasSkill(frost, frostSkill)).
funBlocker(gob).
funBlockerGoal(gob, defeat(gob)).             % optional; else derived from goals()

% What must not work (part 6), and the expected numbers.
funIntended(combo, opUseSkill).               % every plan uses a member of `combo`
funForbidden(opBribe).                        % no plan uses this
funExpect(plan_count, equals, 4).             % checked by gate, fun and verify

% For the blind playtest: when the level is won, and the verbs the player may use.
% Without them the win is derived from the goal (defeat, clearLocation, everyoneReaches)
% and the verbs are the vocabulary's; a custom goal needs funWin.
funWin(hasTag(gob, dead)).
funAction(goToLocation). funAction(useSkillOnTarget). funAction(getAggro).
```

Operators: a companion acts in an operator that names it, in any argument. Say otherwise
with `funActor(opShield, 0)` (only argument 0 acts) or `funNoop(opWait)` (nobody acts).
"Already true" operators (`opStayInLocation`, `op...Already...`) never count.

## The scorecard

`fun` scores the *shape of a level's solution space* in seven families (F1-F7). They mostly
warn; the gate keeps the hard part. It never claims a level is fun. Definitions, bands and
blind spots: `docs/FUN_METRICS.md`. Bands are data, in `src/Python/htn_metrics/metrics.json`.
Fixtures are in `tests/fun_fixtures/`: metric calibration cases, not style examples
(`gate_clean` passes the gate; that does not make it a good level).

`gate`, `--ablate` and `--loadouts` re-plan many times. Their results are cached on disk in
`.htn_metrics_cache/`.
