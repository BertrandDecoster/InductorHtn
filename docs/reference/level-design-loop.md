# Level Design Loop

How a level is iterated in this repo. The planner is an oracle for *what can
be done*; the gate checks the level against the owner's hard rules; the
scorecard behind it describes *the shape of the solution space*; the
player-perspective MCP tools are the closest thing to a playtest without a
human. None of them says a level is fun. The loop below uses each for what
it is good at, and ends with a human.

## The loop

```
state one hypothesis            (the ways as funWay; numbers as funExpect; the idea as funIntended)
   -> change ONE rule (a fact, a method, a component)
   -> certify (bottom-up), then gate: every hard check, one exit code
   -> blind playtest: a fresh agent plays it without seeing the rules (htn-playtester)
   -> gate again: it now reads the playthrough logs (row i)
   -> compare metrics and recorded decisions with the hypothesis
   -> a human tries the promising version and records a rating (fun-rate)
```

The shape matches what the literature on generation loops converges on (see
`docs/research/fun-cross-reference.md` §4):
- The agent proposes and symbolic checks certify (ChatHTN; LLM-built PDDL).
- Hard gates are kept apart from soft signals.
- The agent reads per-family findings, never one scalar (Eureka's reflection).
- One change at a time serves as attribution.
- A human signal is held back from the agent so gaming shows up.

### 1. State one hypothesis

Write it in the level's `design.md` before touching anything. It names the
experience you want and the numbers you expect to move:

> Two ideas; median plan 6-12 operators; encounter feasibility 0.2-0.4 with
> no mandatory pick; at least two player decision points; teamwork edges
> above 0.3; no single companion carries a plan alone.

A hypothesis without a number is a wish. A number without an experience is a
target to game.

Keep the numbers in `level.htn` as well, so the hypothesis outlives this
iteration and `verify` re-checks it whenever a shared component changes:

```prolog
funExpect(strategy_classes, atLeast, 2).
funExpect(f6_player, player_decision_points, atLeast, 2).
funExpect(plan_length_median, atMost, 12).
```

Name the ways to win (the design brief's "Ways" rows), the idea the level is
*about*, and anything that must never win:

```prolog
funWay(wet, wetAndFreeze).             % a plan is of way `wet` when it used wetAndFreeze
funWay(oil, oilAndBurn).
funIntended(combo, opSynchronize).     % every plan must use a member of `combo`
funForbidden(opBribe).
```

With the ways declared, the gate checks that the plan set is the declared
one: every way has a plan, and no plan is outside every way.

This is "quantifying over play" (Smith et al. 2013). F7 fails any plan that
skips the idea, and nothing else in the scorecard can see a well-built
shortcut.

### 2. Change one rule

One fact, one method alternative, one component at a time. The scorecard
runs many re-plans; if three things changed you will not know which one moved
the number. Prefer the cheapest source of depth: a fact (a location's tag, an
enemy's weakness) before a new method, a new method before a new operator, a
new operator before a new component.

### 3. Certify, bottom-up, then gate

```bash
PYTHONPATH=src/Python python -m htn_components certify gamehack/primitives/<name>
PYTHONPATH=src/Python python -m htn_components certify gamehack/strategies/<name>
PYTHONPATH=src/Python python -m htn_components certify gamehack/goals/<name>
PYTHONPATH=src/Python python -m htn_components certify levels/<level>
PYTHONPATH=src/Python python -m htn_components gate <level>       # the hard checks, exit 1 on a fail
```

The linter only knows a dependency's `provides` after that dependency is
certified, so order matters.

`gate` prints one row per hard check, with the evidence: it compiles and its
tests pass; the plan set is the declared ways; no companion wins alone; every
pair of ways rests on different things; causal depth is at least 3 in every
way; no kit reaches every way, is forced or dominates; no forbidden shortcut;
planning stays within budget (`docs/FUN_METRICS.md` section 4a). It also
takes a standalone file: `gate Examples/Combos.htn`. A gate failure rejects
the change; it is not traded against a score. The warnings printed under the
table are the scorecard's and do not fail anything.

`verify <level>` remains for the dependency check (are the level's components
certified?). It fails on a missed `funExpect`, an F7 intent fail, or a
scorecard that cannot be computed.

### 3b. The contract with the game

A rule is a promise about the real game (`docs/authoring/game-design.md`, "The rules and the
game"; the concepts and what the game owes each are in `docs/authoring/game-concepts.md`). The
level's `design.md` lists, rule by rule, what the game must do, the number it needs, and
whether the game does it today (`levels/three_paths/design.md` section 7). The check is made
in the real game, in `companions-loop`: every plan is played as a key script cut into one
segment per operator, with the facts read from the game after each; what the rules forbid is
a script the game must refuse. No model of the game is written on this side: `test.py` checks
the plans only.

### 4. Blind playtest

A plan shows what the strategies do. It does not show what a player can do with the verbs:
on `Examples/Combos.htn` every plan uses two companions, yet random play won alone 74 times
in 300 sessions (2026-11-10). So the level is played blind, by an agent that cannot read it.

Run the `htn-playtester` agent (`.claude/agents/htn-playtester.md`) on the level, three
sessions or more, each from a fresh context. Its only tools are the MCP level tools:

```
indhtn_load_level(level, blind=true, player="htn-playtester")
indhtn_observe(id)                      -> the world: who is where, tags, skills, weaknesses
indhtn_actions(id)                      -> every legal action of every companion
indhtn_act(id, action)                  -> take one ("give_up" ends the session)
indhtn_undo(id)
indhtn_explain(id)                      -> refused until the session is finished
```

What blind mode changes (`docs/tools/mcp-server.md`, "Blind playtest"):

- The player controls every companion. The actions are the level's verbs (`funAction(...)`
  facts, or the vocabulary's verbs), grounded on the current world: on-plan or not.
- Nothing says whether the level can still be won. The log records it silently.
- The win is the level's `funWin(...)` facts, or derived from the goal (`defeat`,
  `clearLocation`, `everyoneReaches`). A custom goal needs `funWin`.

Every session writes `.playthroughs/<level>/<timestamp>.json`. `gate` reads them into row i:
it fails when no session won, or when a session won with one companion. A win by several
companions that no plan produces, and a dead end, are printed as warnings: read the log
before calling either a hole.

The guided mode (`blind` left out) is still there for stepping through a plan: it offers
only on-plan moves, so it measures nothing.

### 5. Gate again, and read the playtest

Each playtester report says what it tried, what confused it, and whether the win felt like a
discovery or an accident. `indhtn_explain(id)` on a finished session gives the debrief: the
way reached, the ways missed, and whether the win is one no plan produces. Then, from the
shell:

```bash
PYTHONPATH=src/Python python -m htn_components gate <level>                        # the check
PYTHONPATH=src/Python python -m htn_components fun <level> --ablate --loadouts -v  # every number behind it
PYTHONPATH=src/Python python -m htn_components play <level> --class <label>
PYTHONPATH=src/Python python -m htn_components fun-compare <before> <after>
```

The gate must pass. Then read the families, not the composite. The composite is a diagnostic and is
never a target. Three readings guard against gaming:
- **Plan count up, `plan_uniqueness` down:** the new plans are padding (a
  detour added to an existing plan).
- **`solution_information_bits` near zero:** random method choice solves the
  level, so there is nothing to find.
- **`landmark_ratio` near 1:** every route shares most of its causal work.

In F6, `single_actor_plans` and the solo probe are the pillar (one companion
carried a plan alone, or can: gate c). `soloable_plans`, `player_load` and the
decision points describe the seat you gave the human; they are warnings,
and the numbers to move when that seat feels idle, never violations.

### 6. Compare with the hypothesis

For each number in the hypothesis: did it move the way you said? For the
playthrough: did the decision you meant to create show up in
`actions_offered` with at least two entries, and did `explain` list the
alternative you meant as the road not taken?

A change that improves the scorecard and removes a decision is a regression.

### 7. A human tries it

Before a version is kept, someone who did not write it plays it (the GUI, the
REPL, or the MCP tools with the rules above). Structural analysis needs
qualitative playtesting beside it; telemetry alone is how levels get worse
while their numbers get better.

Record the verdict:

```bash
PYTHONPATH=src/Python python -m htn_components fun-rate <level> --rating 1..5 --rater <who> --note "<why>"
```

The rating goes to `levels/fun_ratings.jsonl` next to the level's scorecard
and source hash. It is held out: the agent iterating on a level does not
read it. Once enough ratings exist, `fun-calibrate` shows which metrics
track human judgement. That is the evidence for moving a band in
`metrics.json`, and for adding the upper band F5 deliberately lacks.

### 8. Across levels

```bash
PYTHONPATH=src/Python python -m htn_components fun-all --range solution_information_bits teamwork_edge_ratio
```

This is expressive range analysis (Smith & Whitehead 2010). If every level
lands in one cell, the loop is making one level repeatedly, however good
that cell is. Pick the next hypothesis to reach an empty cell.

## What the tools cannot see

- Timing, positioning inside a region, animation, anything the engine
  handles. The HTN is room-level by design.
- Whether a decision is *interesting* - only whether it exists and has
  consequences.
- The composite is a weighted mean of verdicts. Two levels with the same
  composite can be nothing alike.

## Where things live

| Thing | Place |
|-------|-------|
| The loop's rules | this file |
| The gate, metric definitions, bands, blind spots | `docs/FUN_METRICS.md` |
| Bands and weights | `src/Python/htn_metrics/metrics.json` |
| The owner's rules (fun, style, words) | `docs/authoring/game-design.md`, `rubric.md`, `vocabulary.md` |
| MCP tools | `docs/tools/mcp-server.md`, `mcp-server/indhtn_mcp/level_tools.py` |
| Playthrough records | `.playthroughs/` (gitignored) |
| Human ratings (held out) | `levels/fun_ratings.jsonl` |
| Why the loop and metrics look like this | `docs/research/fun-cross-reference.md` |
