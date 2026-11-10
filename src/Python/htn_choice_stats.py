"""Report views over the planner's choice-tracking statistics.

`HtnPlanner.GetChoiceStats()` (engine built with INDHTN_CHOICE_TRACKING)
returns the whole-search record of where each method succeeds or fails:
`{"byAtom": [...], "byMethod": [...]}`. These two functions sort it into the
views the method-failure tools show (MCP `indhtn_method_failures`; workflow in
`docs/upgrades/method-failure-tracking.md`). Per method, `furthestCompleted`
is a histogram [fail@subtask0, ..., fail@subtask(N-1), full-success] that says
whether the method dies at its `if()` or at a given subtask of its `do()`.
"""

from typing import Optional


def by_atom_view(choice_stats: Optional[dict]) -> Optional[list]:
    """The "by atom" view.

    Each entry: {atomFunctor, isOperator, tested, fail, clears:[{method, count}]}.
    Sorted by tested-count descending, then functor name. Returns None when the
    feature is not compiled in.
    """
    if choice_stats is None:
        return None
    atoms = list(choice_stats.get("byAtom", []))
    atoms.sort(key=lambda a: (-a.get("tested", 0), a.get("atomFunctor", "")))
    return atoms


def by_method_view(choice_stats: Optional[dict]) -> Optional[list]:
    """The "by method" view.

    Each entry keys the parent clause and lists its do() positions with the
    grounding partition (successS + sum(positions.fail) == groundingsN for
    normal methods). Sorted by clause documentOrder (the synthetic goal clause,
    -1, sorts first); positions sorted by index. Returns None when the feature
    is not compiled in.

    MUTATES ITS INPUT: this sorts each clause's "positions" list in place, so the
    same dicts stored under the caller's choice_stats["byMethod"] come back in
    positionIndex order. The sort is idempotent (stable target order), so calling
    this more than once is harmless, but a caller that needs the original
    C++/document position order should snapshot it before calling.
    """
    if choice_stats is None:
        return None
    clauses = list(choice_stats.get("byMethod", []))
    for clause in clauses:
        # In-place sort: deliberately normalizes the shared dicts (see docstring).
        clause.get("positions", []).sort(key=lambda p: p.get("positionIndex", 0))
    clauses.sort(key=lambda c: c.get("clauseDocOrder", 0))
    return clauses
