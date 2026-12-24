"""What a plan costs: clocks, resources, exchange rates.

Run:  python -m pytest tests/test_plan_cost.py -v
"""

import json
import os
import subprocess
import sys

import pytest

from test_fun_metrics import FIXTURES, PROJECT_ROOT  # noqa: F401

from htn_metrics.cost import CostError, CostTable, OpCost, plan_cost, rank  # noqa: E402
from htn_metrics.extract import OperatorInstance, Plan  # noqa: E402

TABLE = {
    "seconds_per_step": 0.5,
    "seconds_for_one": {"life": 20},
    "travel": {"fact": "moveCost", "default": 3},
    "operators": {
        "opWalk": {"busy": [0], "travel": [1, 2]},
        "opLure": {"busy": [0], "travel": [1, 2], "pace": 2, "joined": "hasAggro", "spends": {"life": {"joined": 1}}},
        "opHit": {"time": 1, "busy": [0], "after": [1], "spends": {"life": {"0": 0.5}}},
        "opMeet": {"time": 1, "busy": [0, 1]},
        "opNote": {},
    },
}


def op(text, dels=(), adds=()):
    name, inner = text[:-1].split("(")
    return OperatorInstance(text, name, [a.strip() for a in inner.split(",")], "?", list(dels), list(adds))


def cost(*ops, facts=(), **kw):
    return plan_cost(ops, facts, CostTable(TABLE), **kw)


def test_two_who_work_apart_cost_the_longest_of_the_two():
    c = cost(op("opWalk(ann, a, b)"), op("opWalk(ann, b, c)"), op("opWalk(bob, a, b)"))
    assert (c.time, c.work) == (6, 9)
    assert c.seconds == 3


def test_a_meeting_waits_for_the_last():
    c = cost(op("opWalk(ann, a, b)"), op("opWalk(ann, b, c)"), op("opMeet(ann, bob)"), op("opWalk(bob, a, b)"))
    assert c.time == 6 + 1 + 3


def test_two_can_hit_the_same_enemy_at_once_when_it_is_there():
    c = cost(op("opLure(ogre, a, b)"), op("opHit(ann, ogre)"), op("opHit(bob, ogre)"))
    assert c.time == 6 + 1


def test_the_distance_is_the_games_then_the_rulesets_then_the_default():
    facts = ["moveCost(b,a,7)"]
    walk = op("opWalk(ann, a, b)")
    assert cost(walk, facts=facts).time == 7
    assert cost(op("opWalk(ann, a, c)"), facts=facts).time == 3
    assert cost(op("opWalk(ann, a, a)"), facts=facts).time == 0
    known = CostTable(TABLE, distance=lambda who, start, end, state: 2.5 if end == "b" else None)
    assert plan_cost([walk], facts, known).time == 2.5
    assert plan_cost([op("opWalk(ann, a, c)")], facts, known).time == 3


def test_walking_toward_a_place_makes_the_plan_that_goes_there_cheaper():
    """How a player's aim shows: what is left of the plan costs less and less."""
    to_lake, to_forge = [op("opWalk(ann, camp, lake)")], [op("opWalk(ann, camp, forge)")]
    left = []
    for steps in range(4):
        table = CostTable(TABLE, distance=lambda who, start, end, state: 5 - steps if end == "lake" else 5 + steps)
        left.append((plan_cost(to_lake, [], table).time, plan_cost(to_forge, [], table).time))
    assert left == [(5, 5), (4, 6), (3, 7), (2, 8)]


def test_whoever_an_enemy_is_after_is_busy_and_pays():
    lure = op("opLure(ogre, a, b)")
    chased = [op("opNote(x)", adds=["hasAggro(ogre,ann)"]), lure]
    c = cost(*chased)
    assert c.clocks == {"ogre": 6, "ann": 6}
    assert c.spent == {"life": {"ann": 1}}
    assert cost(lure).spent == {}


def test_a_life_has_a_price_that_can_change():
    plans = [Plan(0, [op("opHit(ann, ogre)"), op("opHit(ann, ogre)")]),       # 1 s, 1 life
             Plan(1, [op("opWalk(ann, a, b)")] * 10)]                          # 15 s
    order = lambda rates: [p.index for p, _ in rank(plans, [], CostTable(TABLE), rates)]
    assert order(None) == [1, 0]
    assert order({"life": 5}) == [0, 1]
    last_life = lambda c: {"life": 1000 if c.too_much_for("life", {"ann": 1}) else 5}
    assert order(last_life) == [1, 0]


def test_who_has_a_reason_to_dislike_the_plan():
    c = cost(op("opHit(ann, ogre)"), op("opHit(ann, ogre)"), op("opHit(bob, ogre)"))
    assert c.too_much_for("life", {"ann": 1, "bob": 1}) == ["ann"]
    assert c.too_much_for("life", {"ann": 5, "bob": 5}) == []


def test_what_is_left_starts_from_who_is_still_busy():
    assert cost(op("opMeet(ann, bob)"), clocks={"bob": 4}).time == 5


def test_an_operator_without_a_price_is_named():
    c = cost(op("opWalk(ann, a, b)"), op("opSing(ann)"), op("opSing(bob)"))
    assert c.unpriced == ["opSing"] and c.time == 3


def test_a_mistake_in_the_table_is_said():
    with pytest.raises(CostError, match="opWalk: unknown key bussy"):
        CostTable({"operators": {"opWalk": {"bussy": [0]}}})
    assert CostTable(TABLE).gaps(["opWalk/3", "opHit/1", "opSing/1"]) == [
        ("opHit/1", "its cost names argument 1, counting from 0, and it has 1"), ("opSing/1", "no cost")]
    assert plan_cost([op("opHit(ann)")], [], CostTable(TABLE)).unpriced_steps == 1
    unpriced_life = CostTable({"operators": {"opHit": {"spends": {"life": {"0": 1}}}}})
    assert unpriced_life.gaps(["opHit/2"]) == [("opHit/2", "it spends life, which has no price in seconds_for_one")]


def test_a_method_marker_costs_nothing_and_needs_no_cost():
    c = cost(op("m2_travel(ann, b)"), op("opWalk(ann, a, b)"), op("m0_stay(ann)"))
    assert (c.time, c.unpriced, c.unpriced_steps) == (3, [], 0)
    assert CostTable(TABLE).gaps(["m2_travel/2", "opWalk/3", "march/1"]) == [("march/1", "no cost")]


def test_a_plan_with_a_gap_ranks_after_the_known_ones_by_how_many_steps():
    walk, sing = op("opWalk(ann, a, b)"), op("opSing(ann)")
    never = CostTable(TABLE, distance=lambda who, start, end, state: float("inf") if end == "moon" else None)
    plans = [Plan(0, [sing, sing]), Plan(1, [op("opWalk(ann, a, moon)")]), Plan(2, [sing, walk]), Plan(3, [walk] * 9), Plan(4, [sing]), Plan(5, [walk])]
    assert [p.index for p, _ in rank(plans, [], never)] == [5, 3, 4, 2, 0, 1]


def test_the_example_table_loads():
    table = CostTable.load(os.path.join(PROJECT_ROOT, "tests", "fixtures", "costs", "two_companions.json"))
    assert table.rates == {"life": 20}
    assert plan_cost([op("opMoveTo(ann, a, b)")], [], table).seconds == 1.5


def test_a_model_can_be_any_function():
    learned = lambda operator, state: OpCost(time=len(operator.args), busy=[operator.args[0]])
    assert plan_cost([op("opWalk(ann, a, b)"), op("opHit(ann, ogre)")], [], learned).time == 5


def cli(*args):
    return subprocess.run([sys.executable, "-m", "htn_components", *args], capture_output=True, text=True,
                          env=dict(os.environ, PYTHONPATH=os.path.join(PROJECT_ROOT, "src", "Python")))


def test_the_check_names_each_leaf_without_a_cost(tmp_path):
    rules, table = tmp_path / "rules.htn", tmp_path / "costs.json"
    rules.write_text("go(?a) :- if(at(?a, ?p)), do(opWalk(?a, ?p, lake), opSing(?a)).\n"
                     "opWalk(?a, ?from, ?to) :- del(at(?a, ?from)), add(at(?a, ?to)).\nopSing(?a) :- del(), add().\n")
    table.write_text(json.dumps(TABLE))
    run = cli("cost-check", str(rules), "--costs", str(table))
    assert run.returncode == 1 and "opSing/1: no cost" in run.stdout and "opWalk" not in run.stdout
    table.write_text(json.dumps(dict(TABLE, operators=dict(TABLE["operators"], opSing={"time": 1, "busy": [0]}))))
    run = cli("cost-check", str(rules), "--costs", str(table))
    assert run.returncode == 0 and "every operator has a cost" in run.stdout


def test_a_level_is_checked_with_the_components_it_loads(tmp_path):
    component, level = tmp_path / "components" / "primitives" / "song", tmp_path / "levels" / "meadow"
    component.mkdir(parents=True)
    level.mkdir(parents=True)
    (component / "src.htn").write_text("sing(?a) :- if(), do(opSing(?a)).\nopSing(?a) :- del(), add().\nopHide(?a) :- hidden, del(), add().\n")
    (component / "manifest.json").write_text(json.dumps({"name": "song", "version": "0.1.0", "layer": "primitive"}))
    (level / "level.htn").write_text("goals(sing(ann)).\n")
    (level / "manifest.json").write_text(json.dumps({"name": "meadow", "version": "0.1.0", "layer": "level", "dependencies": ["primitives/song"]}))
    table = tmp_path / "costs.json"
    table.write_text(json.dumps(TABLE))
    for what in (["meadow"], ["components"], []):
        run = cli("--project", str(tmp_path), "cost-check", *what, "--costs", str(table))
        assert run.returncode == 1 and run.stdout.count("opSing/1: no cost") == 1 and "opHide" not in run.stdout, (what, run.stdout, run.stderr)


def test_the_command_ranks_a_levels_plans(tmp_path):
    level = tmp_path / "two_roads.htn"
    level.write_text(
        "at(ann, camp). road(camp, hill, lake). road(camp, tunnel, lake). moveCost(camp, hill, 9). moveCost(camp, tunnel, 2).\n"
        "travel(?a, ?to) :- if(at(?a, ?from), road(?from, ?by, ?to)), do(opWalk(?a, ?from, ?by), opWalk(?a, ?by, ?to)).\n"
        "opWalk(?a, ?from, ?to) :- del(at(?a, ?from)), add(at(?a, ?to)).\n"
        "goals(travel(ann, lake)).\n")
    table = tmp_path / "costs.json"
    table.write_text(json.dumps(TABLE))
    run = cli("cost", str(level), "--costs", str(table), "--json")
    assert run.returncode == 0, run.stdout + run.stderr
    found = json.loads(run.stdout)
    assert [p["steps"] for p in found["plans"]] == [5, 12]
    assert "opWalk(ann, camp, tunnel)" in found["plans"][0]["operators"][0]
