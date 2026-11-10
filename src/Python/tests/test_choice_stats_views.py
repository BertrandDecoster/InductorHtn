"""Tests for htn_choice_stats.py: the by-atom / by-method report views.

Offline: synthetic GetChoiceStats() payloads, no native library required.
(Moved from test_evaluator.py when htn_evaluator.py was removed.)
"""


class TestChoiceStatsViews:
    """Direct tests for by_atom_view / by_method_view using a synthetic
    {byAtom, byMethod} payload matching the C++ JSON schema."""

    # Mirrors the headline TwoSubtaskPartition example:
    #   head(): 9 groundings, 4 success, func1 fails 3, func2 fails 2.
    SAMPLE = {
        "byAtom": [
            {"atomFunctor": "func1", "isOperator": False, "tested": 9, "fail": 3,
             "clears": [{"method": "func1(?x) => if(path(?x, c)), do(op1(?x))",
                         "methodDocOrder": 3, "count": 6}]},
            {"atomFunctor": "func2", "isOperator": False, "tested": 6, "fail": 2,
             "clears": []},
            {"atomFunctor": "op1", "isOperator": True, "tested": 4, "fail": 0,
             "clears": []},
        ],
        "byMethod": [
            {"clauseDocOrder": 1, "clauseSignature": "head => if(...), do(...)",
             "methodType": "normal", "subtaskCount": 2, "groundingsN": 9, "successS": 4,
             "gateFailCount": 0, "furthestCompleted": [3, 2, 4],
             "positions": [
                 {"positionIndex": 1, "atomFunctor": "func2", "tested": 6, "fail": 2, "clears": []},
                 {"positionIndex": 0, "atomFunctor": "func1", "tested": 9, "fail": 3, "clears": []},
             ]},
            {"clauseDocOrder": -1, "clauseSignature": "goal", "methodType": "goal",
             "subtaskCount": 0, "groundingsN": 0, "successS": 0, "gateFailCount": 0,
             "furthestCompleted": [],
             "positions": [
                 {"positionIndex": 0, "atomFunctor": "head", "tested": 1, "fail": 0, "clears": []},
             ]},
        ],
    }

    def test_none_returns_none(self):
        from htn_choice_stats import by_atom_view, by_method_view
        assert by_atom_view(None) is None
        assert by_method_view(None) is None

    def test_by_atom_sorted_by_tested_desc(self):
        from htn_choice_stats import by_atom_view
        view = by_atom_view(self.SAMPLE)
        tested = [a["tested"] for a in view]
        assert tested == sorted(tested, reverse=True)
        assert view[0]["atomFunctor"] == "func1"

    def test_by_method_partition_invariant(self):
        from htn_choice_stats import by_method_view
        view = by_method_view(self.SAMPLE)
        for clause in view:
            if clause["methodType"] != "normal":
                continue
            sum_fail = sum(p["fail"] for p in clause["positions"])
            assert clause["successS"] + sum_fail == clause["groundingsN"]

    def test_furthest_completed_histogram_sums_to_groundings(self):
        """sum(furthestCompleted) == groundingsN; last bucket == successS."""
        from htn_choice_stats import by_method_view
        view = by_method_view(self.SAMPLE)
        head = next(c for c in view if c["clauseDocOrder"] == 1)
        hist = head["furthestCompleted"]
        assert sum(hist) == head["groundingsN"]
        assert hist[head["subtaskCount"]] == head["successS"]
        # The histogram tells which own subtask blocks: fail@func1=3, fail@func2=2.
        assert hist == [3, 2, 4]

    def test_by_method_positions_sorted_and_goal_first(self):
        from htn_choice_stats import by_method_view
        view = by_method_view(self.SAMPLE)
        # Goal clause (-1) sorts first.
        assert view[0]["clauseDocOrder"] == -1
        # Each clause's positions are sorted by index.
        head = next(c for c in view if c["clauseDocOrder"] == 1)
        indices = [p["positionIndex"] for p in head["positions"]]
        assert indices == sorted(indices)
