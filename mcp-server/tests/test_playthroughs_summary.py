"""`htn_metrics.playthroughs.summarize`: blind playthrough logs -> one summary per level.

The logs here are written by hand, in the shape `BlindLevelSession` writes them, so the
summary is checked against numbers that can be read off the test.

Run:  python -m pytest mcp-server/tests/test_playthroughs_summary.py -v
"""

import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_PROJECT = os.path.abspath(os.path.join(_HERE, "..", ".."))
for _p in (os.path.join(_PROJECT, "src", "Python"), os.path.join(_PROJECT, "mcp-server")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from htn_metrics.playthroughs import read_logs, summarize, summarize_logs  # noqa: E402


def _act(move, legal, winnable=True, entered=False):
    return {"type": "act", "move": move, "action": f"step{move}", "actor": "player",
            "legal_actions": legal, "plan_after": winnable, "winnable_after": winnable,
            "dead_end": None if winnable else "suspected", "dead_end_entered": entered,
            "won_after": False}


def _session(player, legal, won=False, way=None, actors=("player", "frost"), undos=0,
             dead_ends=0, proven=0, off_plan=0, essential=None):
    events = [_act(i + 1, n) for i, n in enumerate(legal)]
    events += [{"type": "undo", "undid": "step1", "depth": 0}] * undos
    log = {
        "mode": "blind", "level": "Toy", "player": player, "events": events,
        "moves": len(legal), "undos": undos, "dead_ends_entered": dead_ends,
        "dead_ends_proven": proven, "off_plan_moves": off_plan,
        "won": won, "gave_up": not won, "done": True,
        "moves_to_first_win": len(legal) if won else None, "classification": None,
    }
    if won:
        log["classification"] = {
            "way": way, "match": "exact" if way else "none", "unintended_win": way is None,
            "actors": list(actors), "actor_count": len(actors), "solo": len(actors) == 1,
            "essential_moves": essential if essential is not None else len(legal),
        }
    return log


SESSIONS = [
    _session("agent", [10, 8, 6, 4], won=True, way="defeat > wetAndFreeze", essential=4),
    _session("agent", [10, 9, 9, 8, 7, 5], won=True, way="defeat > oilAndBurn", undos=2,
             essential=5),
    _session("agent", [10, 6, 2], won=True, way=None, actors=("frost",), essential=3),
    _session("agent", [10, 10, 4, 4, 4, 4, 4, 4], won=True, way=None, dead_ends=1, off_plan=2,
             essential=6),
    _session("agent", [10, 5], won=False, dead_ends=2, proven=1, undos=1),
    _session("random", [10] * 20, won=False),
]


def _write(directory, logs):
    os.makedirs(directory, exist_ok=True)
    for i, log in enumerate(logs):
        with open(os.path.join(directory, f"2026110{i}T000000.json"), "w", encoding="utf-8") as f:
            json.dump(log, f)


def test_summary_of_synthetic_blind_logs(tmp_path):
    root = tmp_path / ".playthroughs"
    _write(str(root / "Toy"), SESSIONS)
    # A guided log and a broken file in the same directory are not blind sessions.
    with open(root / "Toy" / "guided.json", "w", encoding="utf-8") as f:
        json.dump({"level": "Toy", "steps": [], "final_class": "x"}, f)
    (root / "Toy" / "broken.json").write_text("{not json", encoding="utf-8")

    out = summarize("Toy", root=str(root), player="agent")
    assert out["level"] == "Toy" and out["sessions"] == 5
    assert out["wins"] == 4 and out["win_rate"] == 0.8 and out["gave_up"] == 1
    assert out["median_moves_to_first_win"] == 5.0          # 3, 4, 6, 8
    assert out["median_essential_moves"] == 4.5             # 3, 4, 5, 6
    # 23 decisions offered 153 legal actions in all.
    assert out["decisions"] == 23 and out["mean_legal_actions"] == round(153 / 23, 2)
    assert out["dead_end_rate"] == 0.4                      # 2 of the 5 sessions entered one
    assert out["dead_ends_entered"] == 3 and out["dead_ends_proven"] == 1
    assert out["off_plan_moves"] == 2
    assert out["undos"] == 3
    assert out["ways_found"] == ["defeat > oilAndBurn", "defeat > wetAndFreeze"]
    # Two wins no strategy produces: one needed one companion, the other two.
    assert out["unintended_wins"] == 2 and out["unintended_actor_counts"] == {"1": 1, "2": 1}
    assert out["solo_wins"] == 1


def test_players_are_counted_and_can_be_kept_apart(tmp_path):
    root = tmp_path / ".playthroughs"
    _write(str(root / "Toy"), SESSIONS)
    everyone = summarize("Toy", root=str(root))
    assert everyone["sessions"] == 6 and everyone["players"] == {"agent": 5, "random": 1}
    baseline = summarize("Toy", root=str(root), player="random")
    assert baseline["sessions"] == 1 and baseline["wins"] == 0 and baseline["win_rate"] == 0.0
    assert baseline["median_moves_to_first_win"] is None and baseline["mean_legal_actions"] == 10.0


def test_a_level_is_named_by_its_name_its_file_or_its_log_directory(tmp_path):
    root = tmp_path / ".playthroughs"
    _write(str(root / "Toy"), SESSIONS[:2])
    by_name = summarize("Toy", root=str(root))
    by_file = summarize("Examples/Toy.htn", root=str(root))
    by_dir = summarize(str(root / "Toy"))
    assert by_name["sessions"] == by_file["sessions"] == by_dir["sessions"] == 2
    assert len(read_logs("Toy", root=str(root))) == 2


def test_no_log_is_an_empty_summary_not_an_error(tmp_path):
    out = summarize("Nowhere", root=str(tmp_path))
    assert out["sessions"] == 0 and out["wins"] == 0
    assert out["win_rate"] is None and out["median_moves_to_first_win"] is None
    assert out["ways_found"] == [] and summarize_logs([])["sessions"] == 0
