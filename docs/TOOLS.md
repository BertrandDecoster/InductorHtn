# Tools

Every executable and interface in the project. Each tool has its own page under
[`tools/`](tools/).

| Tool | Page | Purpose |
|------|------|---------|
| Interactive REPL (`indhtn`) | [`tools/indhtn-repl.md`](tools/indhtn-repl.md) | Quick interactive exploration of a ruleset |
| Unit test runner (`runtests`) | [`tools/runtests.md`](tools/runtests.md) | Run the C++ unit test suite |
| Python bindings (`indhtnpy`) | [`tools/python-bindings.md`](tools/python-bindings.md) | Drive the planner from Python via ctypes |
| Web IDE (GUI) | [`tools/gui.md`](tools/gui.md) | Visual editor, state diff, tree visualization |
| MCP server | [`tools/mcp-server.md`](tools/mcp-server.md) | Let an AI assistant drive the planner |
| Level gate (`htn_components gate`) | [`FUN_METRICS.md`](FUN_METRICS.md) | The hard checks for a level in one table with one exit code: declared ways, no solo, different ways, causal depth, kits, shortcuts, budget. `fun` prints the full scorecard behind it |
| Components CLI (`htn_components`) | [`tools/htn-components.md`](tools/htn-components.md) | Build, certify, test, and assemble reusable components |

## Related reference

- Writing rulesets: [`reference/language.md`](reference/language.md), [`authoring/rubric.md`](authoring/rubric.md) and [`authoring/patterns.md`](authoring/patterns.md)
- Iterating on rulesets with these tools (debug/analyze/improve): [`reference/ruleset-debugging.md`](reference/ruleset-debugging.md)
- Playing a level through MCP (guided, or a blind playtest): [`tools/mcp-server.md`](tools/mcp-server.md), [`reference/level-design-loop.md`](reference/level-design-loop.md)
