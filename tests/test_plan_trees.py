"""Each plan comes with its whole tree: which method did what, at every level.

The check, for every plan: one root, no orphan, parents and children agree, a method's children are the
subtasks of its do(), an operator has none, and the tree's leaves, read in order, are the plan.

Run:  python -m pytest tests/test_plan_trees.py -v
"""

import json
import os
import random

import pytest

from test_fun_metrics import PROJECT_ROOT

from indhtnpy import HtnPlanner, termToString  # noqa: E402

from htn_metrics.extract import split_args, split_statements  # noqa: E402

MARKS = {"beginParallel", "endParallel"}         # parallel()'s own marks in the plan


def plain(text):
    return text.replace(" ", "")


def names(tasks):
    """The children that tasks make: parallel()'s own tasks come beside it."""
    out = []
    for task in split_args(tasks):
        name = task.strip().split("(")[0]
        if name != "countAnyOf":                             # The engine's own, in no tree
            out += [name, *names(inside(task))] if name == "parallel" else [name]
    return out


def inside(call):
    return call[call.index("(") + 1:call.rindex(")")]


def children_are_right(node, children):
    method = node["methodSignature"]
    if node["isOperator"]:
        return children == []
    if not method:                                           # try(): its tasks, or nothing when they fail
        name = node["taskName"].split("(")[0]
        return children == [] or (name == "try" and children == names(inside(node["taskName"])))
    wanted = names(inside(method[method.rindex(" do("):]))
    if "=> anyOf" in method:                                 # A try() for each answer
        return set(children) == {"try"}
    if "=> allOf" in method:                                 # The do() for each answer
        return children == wanted * (len(children) // max(1, len(wanted)))
    return children == wanted


def problems(nodes, plan):
    """What is wrong with a plan's tree ([]: nothing)."""
    by_id = {n["treeNodeID"]: n for n in nodes}
    roots = [n for n in nodes if n["parentNodeID"] == -1]
    if len(by_id) != len(nodes) or len(roots) != 1:
        return [f"{len(nodes) - len(by_id)} ids used twice, {len(roots)} roots"]
    found, leaves, seen = [], [], set()

    def walk(node):
        seen.add(node["treeNodeID"])
        children = [by_id[c]["taskName"].split("(")[0] for c in node["childNodeIDs"] if c in by_id]
        if not children_are_right(node, children):
            found.append(f"{node['taskName']}: wrong children {children}, method {node['methodSignature']}")
        if node["isOperator"]:
            leaves.append(plain(node["taskName"]))
        for child in node["childNodeIDs"]:
            if child not in by_id or by_id[child]["parentNodeID"] != node["treeNodeID"]:
                found.append(f"{node['taskName']}: child {child} is missing or has another parent")
            else:
                walk(by_id[child])

    walk(roots[0])
    if len(seen) != len(nodes):
        found.append(f"not under the root: {[n['taskName'] for n in nodes if n['treeNodeID'] not in seen]}")
    if leaves != plan:
        found.append(f"leaves {leaves}, plan {plan}")
    return found


def outline(nodes):
    """The tree as nested lists: ["travel", "walk", ["pay", "set-cash"]]."""
    by_id = {n["treeNodeID"]: n for n in nodes}

    def of(node):
        name = node["taskName"].split("(")[0]
        return name if node["isOperator"] else [name, *(of(by_id[c]) for c in node["childNodeIDs"])]

    return of(next(n for n in nodes if n["parentNodeID"] == -1))


def trees(rules, goal):
    """Every plan's (operators, nodes), checked."""
    planner = HtnPlanner(False)
    assert planner.HtnCompileCustomVariables(rules) is None
    error, result = planner.FindAllPlansCustomVariables(goal + ".")
    assert error is None
    out = []
    for i, solution in enumerate(json.loads(result)):
        plan = [plain(termToString(op)) for op in solution if next(iter(op)) not in MARKS]
        error, tree = planner.GetDecompositionTree(i)
        assert error is None
        nodes = json.loads(tree)
        assert problems(nodes, plan) == [], f"plan {i}: {plan}"
        out.append((plan, nodes))
    return out


def test_taxi():
    with open(os.path.join(PROJECT_ROOT, "Examples", "Taxi.htn"), encoding="utf-8") as f:
        rules = "\n".join(s for s in split_statements(f.read()) if not s.startswith("goals("))
    assert [outline(nodes) for _, nodes in trees(rules, "travel-to(park)")] == [
        ["travel-to", "walk"],
        ["travel-to", "hail", "ride", ["pay-driver", "set-cash"]],
        ["travel-to", "wait-for", ["pay-driver", "set-cash"], "ride"]]


OPS = "".join(f"op{c}(?x) :- del(), add(). " for c in "ABCD")


def test_four_levels_with_their_arguments():
    rules = OPS + ("win(?x) :- if(), do(first(?x), opD(?x)). first(?x) :- if(), do(second(?x, lake), opC(?x))."
                   "second(?x, ?y) :- if(), do(third(?y), opB(?x)). third(?y) :- if(), do(opA(?y)).")
    [(_, nodes)] = trees(rules.replace("first(", "one("), "win(ann)")
    assert outline(nodes) == ["win", ["one", ["second", ["third", "opA"], "opB"], "opC"], "opD"]
    assert "second(ann,lake)" in [plain(n["taskName"]) for n in nodes]


def test_a_choice_made_late_leaves_nothing_of_the_other_plans():
    rules = OPS + ("win(?x) :- if(), do(start(?x), middle(?x), end(?x)). start(?x) :- if(), do(opA(?x))."
                   "middle(?x) :- if(), do(opB(?x)). middle(?x) :- if(), do(end(?x), opB(?x))."
                   "end(?x) :- if(), do(opC(?x)). end(?x) :- if(), do(opD(?x)).")
    assert [outline(nodes)[1:] for _, nodes in trees(rules, "win(ann)")] == [
        [["start", "opA"], ["middle", "opB"], ["end", "opC"]],
        [["start", "opA"], ["middle", "opB"], ["end", "opD"]],
        [["start", "opA"], ["middle", ["end", "opC"], "opB"], ["end", "opC"]],
        [["start", "opA"], ["middle", ["end", "opC"], "opB"], ["end", "opD"]],
        [["start", "opA"], ["middle", ["end", "opD"], "opB"], ["end", "opC"]],
        [["start", "opA"], ["middle", ["end", "opD"], "opB"], ["end", "opD"]]]


def test_a_failed_attempt_is_not_in_the_tree():
    rules = OPS + ("win(?x) :- if(), do(opA(?x), sub(?x)). win(?x) :- if(), do(opB(?x)). sub(?x) :- if(never(?x)), do(opC(?x)). never(nobody).")
    assert [outline(nodes) for _, nodes in trees(rules, "win(ann)")] == [["win", "opB"]]


def test_recursion_and_a_method_that_does_nothing():
    rules = ("clear :- if(first(dirty(?p))), do(clean(?p), clear). clear :- if(not(dirty(?p))), do()."
             "clean(?p) :- if(), do(opClean(?p)). opClean(?p) :- del(dirty(?p)), add(). dirty(a). dirty(b).")
    assert [outline(nodes) for _, nodes in trees(rules, "clear")] == [
        ["clear", ["clean", "opClean"], ["clear", ["clean", "opClean"], ["clear"]]]]


@pytest.mark.parametrize("kind, tree", [
    ("allOf", ["win", ["beat", "opA"], "opB", ["beat", "opA"], "opB"]),
    ("anyOf", ["win", ["try", ["beat", "opA"], "opB"], ["try", ["beat", "opA"], "opB"]]),     # A try() for each
])
def test_a_method_done_for_each_answer(kind, tree):
    rules = OPS + f"win :- {kind}, if(foe(?f)), do(beat(?f), opB(?f)). beat(?f) :- if(), do(opA(?f)). foe(imp). foe(ogre)."
    plans = trees(rules, "win")
    assert [plan for plan, _ in plans] == [["opA(imp)", "opB(imp)", "opA(ogre)", "opB(ogre)"]]
    assert outline(plans[0][1]) == tree


def test_anyof_when_one_of_them_fails():
    rules = OPS + ("win :- anyOf, if(foe(?f)), do(beat(?f)). beat(?f) :- if(weak(?f)), do(opA(?f)). foe(imp). foe(ogre). weak(ogre).")
    assert [outline(nodes) for _, nodes in trees(rules, "win")] == [["win", ["try"], ["try", ["beat", "opA"]]]]


@pytest.mark.parametrize("inside, expected", [
    ("try(can(?x))", [["try", ["can", "opA"]]]),
    ("try(cannot(?x))", [["try"]]),
    ("parallel(can(?x), opC(?x))", [["parallel"], ["can", "opA"], "opC"]),     # Beside it, not under it
])
def test_try_and_parallel(inside, expected):
    rules = OPS + ("win(?x) :- if(), do(%s, last(?x)). can(?x) :- if(), do(opA(?x)). cannot(?x) :- if(never(?x)), do(opD(?x))."
                   "last(?x) :- if(), do(opB(?x)). never(nobody)." % inside)
    assert outline(trees(rules, "win(ann)")[0][1]) == ["win", *expected, ["last", "opB"]]


def random_rules(rng, special):
    """Methods m0 (the goal) to m5, each made of later ones, operators, and try()/parallel() if special."""
    def task(level, deep=0):
        kind = rng.random()
        if special and deep < 2 and kind < 0.3:
            count = rng.randint(1, 3)
            return f"{rng.choice(['try', 'parallel'])}({', '.join(task(level, deep + 1) for _ in range(count))})"
        return f"m{rng.randint(level + 1, 5)}(?x)" if level < 5 and kind < 0.75 else f"op{rng.choice('ABCD')}(?x)"

    lines = []
    for level in range(6):
        for _ in range(rng.choice([1, 1, 1, 2])):
            condition = rng.choice(["", "", "", "never(?x)"]) if level else ""
            body = ", ".join(task(level) for _ in range(rng.randint(0 if level else 1, 3)))
            lines.append(f"m{level}(?x) :- if({condition}), do({body}).")
    return OPS + "never(nobody). " + " ".join(lines)


@pytest.mark.parametrize("special", [False, True])
def test_random_rulesets(special):
    rng, checked = random.Random(7), 0
    for _ in range(300):
        rules = random_rules(rng, special)
        planner = HtnPlanner(False)
        assert planner.HtnCompileCustomVariables(rules) is None
        error, result = planner.FindAllPlansCustomVariables("m0(ann).")
        if error:
            assert "out of memory" in error                  # Too many plans
            continue
        for i, solution in enumerate(json.loads(result)[:40]):
            if "false" in solution:
                break                                        # No plan
            plan = [plain(termToString(op)) for op in solution if next(iter(op)) not in MARKS]
            assert problems(json.loads(planner.GetDecompositionTree(i)[1]), plan) == [], rules
            checked += 1
    assert checked > 200


def test_the_check_sees_a_broken_tree():
    [(plan, nodes)] = trees(OPS + "win(?x) :- if(), do(sub(?x), opB(?x)). sub(?x) :- if(), do(opA(?x)).", "win(ann)")
    for broken in (nodes[:-1], [dict(n, childNodeIDs=n["childNodeIDs"][::-1]) for n in nodes],
                   [dict(n, parentNodeID=-1) for n in nodes]):
        assert problems(broken, plan) != []
