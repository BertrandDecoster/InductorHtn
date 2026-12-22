# MCP Server

How to run the MCP server and how it is structured for AI-assistant integration.

## InductorHTN MCP Server

MCP server that lets an AI assistant (Claude Code, Cursor, etc.) "play HTN
games": load rulesets, query state, find plans, apply operators, and
checkpoint/restore the world. The server wraps the in-process Python
bindings (`src/Python/indhtnpy.py`) so its behaviour matches the unit-test
framework in `src/Python/htn_test_framework.py`.

## Quick start

```bash
# 1. Build the bindings shared library.
cmake --build /path/to/InductorHtn/build --config Release

# 2. Install the MCP server.
cd /path/to/InductorHtn/mcp-server
pip install -e .

# 3. Launch.
indhtn-mcp
```

When invoked under `claude_desktop_config.json` (or another MCP host), the
`mcp.json` in this directory shows the recommended wiring.

## Library discovery

The server uses these locations to find `libindhtnpy.{dylib,so}` /
`indhtnpy.dll`, in order:

1. `$INDHTN_LIB_PATH` — full path to the library file (set this if the
   library lives somewhere unusual).
2. Path relative to the package: `<repo>/build`, `<repo>/build/Release`,
   `<repo>/build/Debug`, `<repo>/src/Python`. Works when the MCP server is
   installed in-place inside the InductorHTN checkout.
3. `$INDHTN_REPO_ROOT` + the same subpaths. Use this when the server is
   installed elsewhere but the build outputs live in a known repo.
4. Whatever `ctypes.util.find_library("indhtnpy")` finds (system library
   paths).

The first location that resolves wins. The server also pre-loads the
library and augments the OS library search path so subsequent `ctypes.CDLL`
calls inside `indhtnpy.py` find an already-mapped image.

## Tool surface (37 tools: 29 session tools + 8 level-play tools)

### Session lifecycle
- `indhtn_create_session(debug?, memoryBudgetBytes?)` → `{sessionId}`
- `indhtn_end_session(sessionId)`
- `indhtn_list_sessions()`
- `indhtn_reset_state(sessionId)` — drop planner, replay loaded sources
- `indhtn_clear_ruleset(sessionId)` — drop everything (sources, snapshots)

### Loading
- `indhtn_load_files(sessionId, paths, dialect?)`
- `indhtn_load_source(sessionId, source, dialect?, label?)`
- `indhtn_append_source(sessionId, source, dialect?, label?)` — incremental

Dialects: `htn`, `htn_custom_vars` (default — `?var` prefix),
`prolog`, `prolog_custom_vars`, `auto`.

### Introspection
- `indhtn_list_facts(sessionId, filterPredicate?)`
- `indhtn_list_goals(sessionId)` — `goals(...)` directives in the ruleset
- `indhtn_introspect(source)` — static parse: methods, operators, facts
- `indhtn_lint(path)` — diagnostics of a file, as `check` gives them; `indhtn_lint(source)` lints
  a piece of text on its own, so what it takes from elsewhere is reported undefined

### Query / Plan
- `indhtn_query(sessionId, query)` — Prolog query (no `do()`)
- `indhtn_find_plans(sessionId, goal, maxPlans?)` — HTN planning
- `indhtn_get_decomposition_tree(sessionId, solutionIndex?)`
- `indhtn_method_failures(sessionId, goal)` — per-method failure histogram:
  where each method's decomposition blocks (precondition gate vs body subtask).
  Returns `code: "choice_tracking_unavailable"` unless the engine was built with
  `INDHTN_CHOICE_TRACKING`. See `docs/upgrades/method-failure-tracking.md`.
- `indhtn_preview_solution_facts(sessionId, solutionIndex?)`
- `indhtn_get_parallelized_plan(sessionId, solutionIndex?)`

### Application
- `indhtn_apply_plan(sessionId, solutionIndex?)` — apply a cached solution
- `indhtn_apply_operator(sessionId, operator)` — apply one primitive op;
  fails with `code: "preconditions_failed"` if `del()` clauses don't match
  current state, or `code: "expanded_to_multiple_ops"` if the call is a
  method that decomposes into multiple operators.

### Snapshots
- `indhtn_snapshot_state(sessionId, name)`
- `indhtn_restore_state(sessionId, name)`
- `indhtn_list_snapshots(sessionId)`
- `indhtn_delete_snapshot(sessionId, name)`

Snapshots capture state and the number of loaded sources at capture time.
Restore drops the planner, replays the kept sources, then reconciles facts
back to the snapshot. Sources appended after a snapshot are unwound on
restore.

### State manipulation
- `indhtn_add_facts(sessionId, facts: string[])`
- `indhtn_remove_facts(sessionId, facts: string[])`

### Tracing / metrics
- `indhtn_set_trace(sessionId, enabled, alsoStdout?, traceType?, traceDetail?)`
- `indhtn_get_traces(sessionId, clearAfter?)`
- `indhtn_get_resolution_steps(sessionId)`

Trace state in the C++ engine is process-global. The server enforces "at
most one session capturing at a time" via a process-wide lock.

## Launching from this repo

`.mcp.json` runs `python mcp-server/launch.py`, which re-executes the server
with `.venv/Scripts/python.exe` (or `.venv/bin/python`), sets
`INDHTN_REPO_ROOT` so the bindings are found under `build/`, and joins
`PYTHONPATH` with `os.pathsep` over `mcp-server`, `gui/backend`, `src/Python`.
Check it without starting:

```bash
python mcp-server/launch.py --check
```

## Level play tools (8 tools)

Player-perspective playtest over a level directory. Each level session owns its
own planner (`mcp-server/indhtn_mcp/level_tools.py`) and does not use `sessionId`.
All take `levelSessionId` except `indhtn_load_level` and `indhtn_fun`.

| Tool | What it returns |
|------|-----------------|
| `indhtn_load_level(level, blind=false)` | `levelSessionId`, first observation, first actions. Plans the whole level once. `level` is a level directory or a standalone `.htn` ruleset. `blind=true`: see Blind playtest below. |
| `indhtn_observe` | The player's view: location, skills, charges, companions with **intentions** ("Warden: I'll drag bearer from exit into corridor"), enemies, region features. No strategy names. |
| `indhtn_actions` | The player's own legal moves with narration and consequences. Companion-only steps are auto-advanced by planner preference first. `wait` is offered when a companion could act instead. |
| `indhtn_act(action, force=false)` | Takes the move. Off-plan moves are refused with the legal list, unless `force=true`: then the operator's grounded del/add is applied and the level is **re-planned from the new world**. `plans_remaining` may drop to 0. |
| `indhtn_undo` | Back to the previous decision. |
| `indhtn_explain` | Afterwards: class reached, classes missed, and per decision the alternatives and the classes each led to. |
| `indhtn_state` | Full fact set, operators taken, `plans_remaining`. |
| `indhtn_fun(level, ablate, loadouts)` | The scorecard JSON (`docs/FUN_METRICS.md`). Ablate/loadouts can take minutes; cached under `.htn_metrics_cache/`. |

Every session writes `.playthroughs/<level>/<timestamp>.json`. See
`docs/reference/level-design-loop.md` for how to play honestly.

### Blind playtest

The guided mode above offers only moves that lie on a winning plan, and plays the other
companions along one. Its action list is the solution, so playing it measures nothing the
planner does not already give. `indhtn_load_level(level, blind=true)` is the other mode. It
measures **discoverability**: a player who cannot see the plans has to find a win.

| | Guided (default) | Blind |
|---|---|---|
| Who you play | `player`; companions follow a plan | every companion |
| `indhtn_actions` | operators on a winning plan | every legal verb call, winning or not |
| `indhtn_observe` | your view, with companions' intentions | the state only: who is where, tags, skills, aggro, the map, the objective |
| `indhtn_act` | an offered operator, `wait`, or `force=true` | an offered verb call, or `give_up` |
| `indhtn_explain`, `indhtn_state` | any time | refused (`code: "blind_mode"`) until the session is finished |

**What the level declares** (facts, in `level.htn`):

- `funAction(verb).` names a verb the player does: `funAction(goToLocation).
  funAction(useSkillOnTarget). funAction(getAggro).` Operators are effect-only and a verb
  checks only its own state, so the tool decides what each argument may be: for the
  vocabulary's verbs it knows (the actor is a companion, the target an agent, and so on); for
  another verb, say it: `funAction(taunt(companion, enemy)).` The kinds are `companion`,
  `enemy`, `agent`, `object`, `movable`, `location`, `skill`, `plate`, `entity`, or any unary
  predicate of the ruleset.
- `funWin(query).` is a state condition; every `funWin` must hold: `funWin(hasTag(gob, dead)).`
- With no `funAction`, the vocabulary's verbs that the ruleset defines are used (`goToLocation`,
  `reachLocation`, `useSkillOnTarget`, `getAggro`, `getSkillFrom`, `forceMove`, `pressPlate`,
  `leavePlate`), and the load result says which. With no `funWin`, the win is derived from the
  goal for `defeat(X)`, `clearLocation(L)` and `everyoneReaches(L)`; any other goal is refused
  with the fact to declare. `win=[...]` and `verbs=[...]` on the call override both, for a
  ruleset that declares nothing yet.

**How an action is found and taken.** For each verb the planner is asked for the plans of
every candidate call; a call with a plan that changes the state is a legal action, and taking
it applies that plan, so enemies follow and location tags land as the ruleset says. A call
with several plans is several actions (`reachLocation(spark,ledge)#1`, `#2`), each with the
operators that tell them apart.

**Dead ends** are checked after every action and never told. The level goal is planned from
the new state; where the strategies have no plan, the legal actions are searched for a win
(the strategies plan from the start of a level and often cannot plan from the middle of
one). The log keeps `plan_after`, `winnable_after` (`true`, `false` for a proven dead end,
`null` for a suspected one: no plan, and the search hit its cap) and `dead_end_entered`.

**The log** (`.playthroughs/<level>/<timestamp>.json`, `"mode": "blind"`): every action with
the number of legal actions offered, undos, dead ends, `moves_to_first_win`, who acted, and
the win's `classification`. The win is reduced to the actions it needed (`essential_path`),
and their state-changing operators are compared with each plan's. A match gives the `way`
(the level's `funWay` label, or the strategy); no match is `unintended_win: true`, with the
companions that were needed (`actor_count`, `solo`) and the nearest way.
`htn_metrics.playthroughs.summarize("<level>")` reads the logs: sessions, wins, median moves
to the first win, mean legal actions per decision, dead-end rate, ways found, unintended and
solo wins. `level_tools.random_walk(level, sessions, max_moves)` gives the same numbers for a
player that picks at random, to compare with.

**Caps** (in the load result): 200 legal actions per state; the goal planning is switched off
for the session once one takes over 2 s; the dead-end search stops at 2000 states or 3 s;
reducing a win stops after 5 s and is skipped above 120 moves. The planner cannot be
interrupted, so the caps bound what is asked of it. On the rulesets in `Examples/` and
`levels/` a move answers in 0.05 to 0.2 s, and in about 3 s when it enters a dead end.

**Rules of a blind playtest:** MCP level tools only. No reading the ruleset, the level, the
docs of the level or an earlier log; no `indhtn_fun`, no session tools on the same file. Play
to win: try the obvious thing first, undo when stuck, give up with `indhtn_act(id,
"give_up")`, and only then call `indhtn_explain`. The `htn-playtester` agent
(`companions-loop/.claude/agents/htn-playtester.md`) has exactly these tools and nothing else.

## Response shape: `ok`, partial failures, and `errors[]`

Every handler returns JSON with an `ok` boolean. The convention:

- `ok: true` means **the call was dispatched without raising**. It does
  *not* mean every item in a batch succeeded.
- `ok: false` is reserved for errors that prevented dispatch entirely
  (invalid arguments, unknown session, bindings raised, call timeout,
  etc.). The payload always carries a `code` discriminant —
  `invalid_argument`, `not_found`, `runtime_error`, `call_timeout`,
  `preconditions_failed`, `expanded_to_multiple_ops`,
  `ambiguous_unification`, `compile_error`, ...
- Tools that take a list of inputs (`indhtn_add_facts`,
  `indhtn_load_files`, `indhtn_remove_facts`) and tools that replay
  multiple sources (`indhtn_reset_state`, `indhtn_restore_state`)
  return per-item status in `errors[]` / `replay[]` alongside the
  success list, with `ok: true` even on partial failure.

**Implication for callers**: never branch only on `ok` for batch tools.
Always inspect `errors[]` / `replay[]` afterwards. Example:

```python
r = await call("indhtn_add_facts", {"sessionId": sid, "facts": facts})
if not r["ok"]:
    raise RuntimeError(r["error"])           # dispatch failure
if r.get("errors"):
    # Some facts compiled, some did not — partial failure.
    handle_partial(r["added"], r["errors"])
```

| Tool                       | `ok=true` payload keys to inspect |
| -------------------------- | ---------------------------------- |
| `indhtn_add_facts`         | `added`, `errors`                  |
| `indhtn_load_files`        | `loaded`, `errors`                 |
| `indhtn_reset_state`       | `replay[].error`                   |
| `indhtn_restore_state`     | `replay[].error`                   |
| `indhtn_remove_facts`      | `removed`, `notPresent`            |

## Parity with the test framework

`mcp-server/tests/test_parity.py` proves the MCP produces the same plans and final
state as the `htn_test_framework.HtnTestSuite` (which the component tests
use) for representative cases. Run with:

```bash
cd /path/to/InductorHtn/mcp-server
python -m pytest tests/ -v
```

The mapping from framework methods to MCP tools:

| `HtnTestSuite` method     | MCP tool                                     |
| ------------------------- | -------------------------------------------- |
| `load_file(path)`         | `indhtn_load_files([path])`                  |
| `compile_additional(src)` | `indhtn_append_source(src)`                  |
| `set_state(facts)`        | `indhtn_add_facts(facts)`                    |
| `get_state()`             | `indhtn_list_facts()`                        |
| `query_all(q)`            | `indhtn_query(q)`                            |
| `run_goal(g, idx)`        | `indhtn_find_plans(g)` + `indhtn_apply_plan(idx)` |
| `snapshot_state()`        | `indhtn_snapshot_state(name)`                |
| `restore_state()`         | `indhtn_restore_state(name)`                 |
| `reset()`                 | `indhtn_clear_ruleset()`                     |

## Demo

Walk through the Taxi domain end-to-end:

```bash
cd mcp-server
python play_taxi_game.py
```

Shows session creation, file load, multi-solution planning, per-solution
preview, apply, query, and snapshot/restore.

## Notes

- The earlier draft of this server shelled out to the `indhtn` executable
  over stdio. That design is gone. To use the raw REPL, run
  `./build/Release/indhtn` directly — the MCP no longer exposes it.
- Each session owns one `HtnPlanner` C++ instance. Multiple sessions in the
  same process are isolated except for **trace state** and the
  **debug-tracing flag**, which are process-global in the engine.

---

## MCP Server

Model Context Protocol server that lets AI assistants drive an in-process
`HtnPlanner`. Each session owns one C++ planner instance via the
`indhtnpy` bindings — no subprocess, no stdio REPL parsing.

## Architecture

```
┌─────────────┐     MCP Protocol      ┌─────────────────────┐
│ AI Assistant│ ◄──────────────────► │  MCP Server (Python)│
└─────────────┘   (stdio JSON-RPC)    │                     │
                                      │  ┌───────────────┐  │
                                      │  │ SessionManager│  │
                                      │  │   ┌─────────┐ │  │
                                      │  │   │ Session │←┼──┼── indhtnpy → libindhtnpy
                                      │  │   │  +lock  │ │  │   (ctypes / C++)
                                      │  │   └─────────┘ │  │
                                      │  └───────────────┘  │
                                      └─────────────────────┘
```

The previous draft of this server shelled out to `indhtn` over stdio and
parsed REPL prompts. That design is gone — see `mcp-server/README.md` for
the migration note and full tool surface.

## File Structure

```
mcp-server/
├── indhtn_mcp/
│   ├── server.py           # MCP protocol implementation + tool dispatch
│   ├── session.py          # HtnSession + SessionManager (in-process)
│   ├── snapshots.py        # Named state snapshots
│   ├── bindings_loader.py  # Resolves the libindhtnpy path
│   └── result_format.py    # JSON parsing helpers
├── mcp.json                # MCP host wiring (claude_desktop_config.json snippet)
└── setup.py                # Package installation
```

## MCP Tools (37 total)

Authoritative list lives in `mcp-server/README.md`. The headline tools:

| Tool | Purpose |
|------|---------|
| `indhtn_create_session` | Create a session, returns `sessionId` |
| `indhtn_end_session` | End a session |
| `indhtn_load_files` / `indhtn_load_source` / `indhtn_append_source` | Compile rulesets |
| `indhtn_query` | Prolog query (no `do()`) |
| `indhtn_find_plans` | HTN planning; caches solutions |
| `indhtn_apply_plan` | Apply a cached solution by index |
| `indhtn_apply_operator` | Apply a single primitive operator |
| `indhtn_list_facts` / `indhtn_add_facts` / `indhtn_remove_facts` | State manipulation |
| `indhtn_snapshot_state` / `indhtn_restore_state` | Checkpoint / undo |
| `indhtn_set_trace` / `indhtn_get_traces` | Capture planner trace |
| `indhtn_lint` / `indhtn_introspect` | Static analysis (no session) |
| `indhtn_get_decomposition_tree` / `indhtn_preview_solution_facts` / `indhtn_get_parallelized_plan` | Plan inspection |
| `indhtn_method_failures` | Per-method failure histogram — where each method's decomposition blocks (gate vs body subtask). Needs an `INDHTN_CHOICE_TRACKING` build |

## Response convention: `ok`, partial failures, and `errors[]`

Every handler returns JSON with an `ok` boolean. The convention is:

- `ok: true` means the call was **dispatched without raising**. The handler
  reached the bindings and returned a structured response.
- `ok: true` does **not** mean every item in a batch succeeded. Tools that
  take a list of inputs (`indhtn_add_facts`, `indhtn_load_files`,
  `indhtn_reset_state`, `indhtn_restore_state`) return per-item status in
  an `errors[]` or `replay[]` array alongside the success list.
- `ok: false` is reserved for errors that prevented dispatch entirely:
  invalid arguments, unknown session, the bindings raised, etc. The
  payload always carries a `code` discriminant (`preconditions_failed`,
  `expanded_to_multiple_ops`, `ambiguous_unification`,
  `compile_error`, `runtime_error`, `not_found`, `invalid_argument`, ...).

**Implication for callers**: never branch only on `ok` for batch tools.
Always inspect `errors[]` / `replay[]` for partial failure. A typical
check looks like:

```python
r = await call("indhtn_add_facts", {...})
if not r["ok"]:
    raise RuntimeError(r["error"])
if r.get("errors"):
    # Partial failure — some facts compiled, some did not.
    raise RuntimeError(f"add_facts had partial failure: {r['errors']}")
```

## Session Management (`session.py`)

- One `HtnSession` per `sessionId`, owning one `HtnPlanner` C++ instance.
- Per-session `asyncio.Lock` serialises calls into the same planner.
- `SessionManager` evicts the oldest session when `max_sessions` is hit.
- A process-wide `trace_lock` serialises planner work whenever trace
  capture is active (because the C++ trace buffer is global).

### Concurrency caveats

- The C++ bindings calls are synchronous from Python. The server wraps
  long-running calls (`find_plans`, `query`, `apply_*`) in
  `asyncio.to_thread` and `asyncio.wait_for`, controlled by
  `$INDHTN_CALL_TIMEOUT_S` (default 60s). On timeout, the caller gets a
  `runtime_error` with code `call_timeout`; the C++ call itself cannot
  be hard-cancelled and will continue to run until it completes naturally.
- Trace state (`g_traceBuffer`, `g_captureActive`, `g_traceCallback`) is
  process-global in the engine. The server holds `trace_lock` across
  every planner-driving call while any session is capturing, so traces
  from other sessions don't bleed into the capture buffer.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `INDHTN_LIB_PATH` | (resolved) | Override path to `libindhtnpy.{so,dylib}` / `indhtnpy.dll` |
| `INDHTN_REPO_ROOT` | (auto)     | Where to look for `build/`, `src/Python/` |
| `INDHTN_MAX_SESSIONS` | 10      | Maximum concurrent sessions |
| `INDHTN_CALL_TIMEOUT_S` | 60     | Per-call timeout for planner-driving tools |
| `INDHTN_LOG_LEVEL` | INFO       | Logging level |

## Adding New Tools

1. Add a `Tool(name=..., description=..., inputSchema=...)` entry in
   `IndHTNMCPServer._tools()`.
2. Implement `async def _h_<tool_name>(srv, args) -> List[TextContent]:`
   in `server.py`. Use `_ok_dict(...)` for success and `_err_dict(...)`
   for errors. Wrap planner-driving calls in
   `srv._run_planner_call(session, lambda: ...)` to inherit the
   to_thread + trace_lock + timeout wrapping.
3. Register in `_HANDLERS`.
4. Add a parity test in `mcp-server/tests/test_parity.py`.

## Testing

```bash
cd /Users/polycea/Projects/InductorHtn/mcp-server
python -m pytest tests/ -v
```

Tests run the bindings in-process — no subprocess setup. `test_parity.py`
asserts the MCP path produces the same plans and final state as
`htn_test_framework.HtnTestSuite` (which the C++ component tests use).
