"""Blind playthrough logs -> one summary per level.

A blind playtest (`indhtn_load_level(level, blind=true)`, see
`docs/tools/mcp-server.md`) writes one JSON per session under
`.playthroughs/<level>/`. This module reads those logs and says what the
sessions found: how many won, how long the first win took, how many legal
actions a decision offered, how often a dead end was entered, which ways were
found, and how many wins were ones the strategies do not produce.

Stdlib only, on purpose: it reads the logs, never the planner.

    from htn_metrics.playthroughs import summarize
    summarize("Combos")                      # .playthroughs/Combos/*.json
    summarize("Examples/Combos.htn")         # same
    summarize("/abs/path/to/a/log/dir")
"""

import glob
import json
import os
import statistics
from typing import Any, Dict, Iterable, List, Optional

DEFAULT_ROOT = ".playthroughs"


def _log_dir(level_name_or_dir: str, root: str) -> str:
    """A directory of logs as given, else `<root>/<level name>`."""
    if os.path.isdir(level_name_or_dir) and glob.glob(os.path.join(level_name_or_dir, "*.json")):
        return level_name_or_dir
    name = os.path.basename(os.path.normpath(level_name_or_dir))
    if name.endswith(".htn"):
        name = name[: -len(".htn")]
    return os.path.join(root, name)


def read_logs(level_name_or_dir: str, root: str = DEFAULT_ROOT) -> List[Dict[str, Any]]:
    """Every blind log of the level, oldest first. Guided logs and unreadable files are skipped."""
    logs: List[Dict[str, Any]] = []
    for path in sorted(glob.glob(os.path.join(_log_dir(level_name_or_dir, root), "*.json"))):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and data.get("mode") == "blind":
            logs.append(data)
    return logs


def _acts(log: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [e for e in log.get("events", []) if e.get("type") == "act"]


def summarize_logs(logs: Iterable[Dict[str, Any]], player: Optional[str] = None) -> Dict[str, Any]:
    """The summary of blind logs already in memory. `player` keeps one player label only."""
    logs = [log for log in logs if log.get("mode") == "blind"]
    if player is not None:
        logs = [log for log in logs if log.get("player") == player]

    wins = [log for log in logs if log.get("won")]
    moves_to_win = [log["moves_to_first_win"] for log in wins
                    if isinstance(log.get("moves_to_first_win"), int)]
    offered = [e["legal_actions"] for log in logs for e in _acts(log)
               if isinstance(e.get("legal_actions"), int)]
    with_dead_end = [log for log in logs if log.get("dead_ends_entered", 0) > 0]

    ways: List[str] = []
    unintended_actor_counts: List[int] = []
    solo = 0
    essential: List[int] = []
    for log in wins:
        verdict = log.get("classification") or {}
        if verdict.get("unintended_win"):
            unintended_actor_counts.append(int(verdict.get("actor_count", 0)))
        elif verdict.get("way") and verdict["way"] not in ways:
            ways.append(verdict["way"])
        if verdict.get("solo"):
            solo += 1
        if isinstance(verdict.get("essential_moves"), int):
            essential.append(verdict["essential_moves"])

    players: Dict[str, int] = {}
    for log in logs:
        label = log.get("player") or "unlabelled"
        players[label] = players.get(label, 0) + 1

    sessions = len(logs)
    return {
        "sessions": sessions,
        "players": players,
        "wins": len(wins),
        "win_rate": round(len(wins) / sessions, 3) if sessions else None,
        "gave_up": sum(1 for log in logs if log.get("gave_up")),
        "median_moves_to_first_win": statistics.median(moves_to_win) if moves_to_win else None,
        "median_essential_moves": statistics.median(essential) if essential else None,
        # Branching: how many legal actions a decision offered, over every decision taken.
        "mean_legal_actions": round(sum(offered) / len(offered), 2) if offered else None,
        "decisions": len(offered),
        # Sessions that walked into a world no win was found from: the strategies had no
        # plan and a search of the legal actions found none either. "Proven" ones are
        # those where that search tried every reachable world; the rest hit its cap.
        "dead_end_rate": round(len(with_dead_end) / sessions, 3) if sessions else None,
        "dead_ends_entered": sum(int(log.get("dead_ends_entered", 0)) for log in logs),
        "dead_ends_proven": sum(int(log.get("dead_ends_proven", 0)) for log in logs),
        # Moves into a world that can still be won but that the strategies cannot plan from.
        "off_plan_moves": sum(int(log.get("off_plan_moves", 0)) for log in logs),
        "undos": sum(int(log.get("undos", 0)) for log in logs),
        "ways_found": sorted(ways),
        # Wins the strategies do not produce, and how many companions each one needed.
        "unintended_wins": len(unintended_actor_counts),
        "unintended_actor_counts": {
            str(count): unintended_actor_counts.count(count)
            for count in sorted(set(unintended_actor_counts))
        },
        "solo_wins": solo,
    }


def summarize(level_name_or_dir: str, root: str = DEFAULT_ROOT,
              player: Optional[str] = None) -> Dict[str, Any]:
    """Read the level's blind logs under `root` and summarize them."""
    directory = _log_dir(level_name_or_dir, root)
    out = summarize_logs(read_logs(level_name_or_dir, root), player=player)
    out["level"] = os.path.basename(os.path.normpath(directory))
    out["log_dir"] = directory
    return out


__all__ = ["DEFAULT_ROOT", "read_logs", "summarize", "summarize_logs"]
