# InductorHTN Documentation

All documentation lives here. Root keeps only `CLAUDE.md` (AI core rules) and
`BUILD.md` (build/test commands).

## Map

| Area | Where | What |
|------|-------|------|
| **Tools** | [`TOOLS.md`](TOOLS.md) → `tools/` | Every executable/interface: REPL, tests, Python bindings, GUI, MCP server, components CLI |
| **Design** | [`DESIGN.md`](DESIGN.md) → `design/` | Why things are the way they are: legacy engine, language, HDDL, online rulesets |
| **Reference** | [`reference/`](reference/) | The language spec (`language.md`), debugging and performance (`ruleset-debugging.md`), recorded rulings (`ruleset-policies.md`), the level design loop, Prolog, planner internals, component system, build setup |
| **Authoring** | [`authoring/`](authoring/) | The owner's rules: the rubric (style), game design (fun), the vocabulary, and the pattern catalogue |
| **Upgrades** | [`upgrades/`](upgrades/) | What this fork added over upstream: new ruleset keywords, query tracing, method-failure tracking |
| **Legacy** | [`legacy/`](legacy/) | ⚠️ Original upstream InductorHtn docs — superseded, kept for history |
| **Game design** | [`game-design/`](game-design/) | Product/game design drafts for "The Companions" |
| **Other games** | [`other_games/`](other_games/) | Team-coordination beats from great team-based games, mined into reusable HTN method/operator patterns |
| **Plans** | [`plans/`](plans/) | Dated design and review records |
| **Research** | [`research/`](research/) | Literature cross-references behind the fun metrics and the design loop |

## Quick links

- Writing a ruleset? → [`reference/language.md`](reference/language.md) (the language, test-backed), [`authoring/rubric.md`](authoring/rubric.md) (what good looks like), [`authoring/patterns.md`](authoring/patterns.md) (patterns and examples), and the `htn-author` skill
- What makes a level fun, and the design brief? → [`authoring/game-design.md`](authoring/game-design.md)
- What the game promises the rules (aggro, downed and take-down, tag timers)? → [`authoring/game-concepts.md`](authoring/game-concepts.md)
- The small envs the owner plays and rates, stage by stage? → [`authoring/curriculum/README.md`](authoring/curriculum/README.md)
- New to the engine? → [`legacy/engine-readme.md`](legacy/engine-readme.md) for background, then [`reference/language.md`](reference/language.md)
- Debugging a plan? → `python -m htn_components check <file> --goal "task."`, [`tools/mcp-server.md`](tools/mcp-server.md), [`upgrades/query-tracing.md`](upgrades/query-tracing.md), [`upgrades/method-failure-tracking.md`](upgrades/method-failure-tracking.md)
- Creating a level from a design brief? → [`reference/level-design-loop.md`](reference/level-design-loop.md), or the `/htn-create` command
- Is the level worth playing? → `python -m htn_components gate <level>` for the hard checks ([`FUN_METRICS.md`](FUN_METRICS.md)), the `htn-level` skill, or the `/htn-audit` command. Only the owner's rating is the verdict
- A recurring ruling, or which lint codes are acceptable? → [`reference/ruleset-policies.md`](reference/ruleset-policies.md)
- Want a worked example to copy? → [`authoring/patterns.md`](authoring/patterns.md) lists the rated examples by pattern
- Improving a ruleset from an instruction? → the `/htn-improve` command
- Debugging a ruleset, or making it faster? → [`reference/ruleset-debugging.md`](reference/ruleset-debugging.md), [`tools/mcp-server.md`](tools/mcp-server.md), [`upgrades/method-failure-tracking.md`](upgrades/method-failure-tracking.md)
