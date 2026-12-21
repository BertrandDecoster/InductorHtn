"""Replay orders in the sibling Companions build, without changing its assets."""
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2] / "companions-loop"
EXE = GAME / "build/Release/companions_loop.exe"
ASSETS = GAME / "assets"
KEEPER = "cur4_04_shield_reforms"
WATCHER = "cur4_02_two_sides"
PAIR = ".w|.fw|fw.|d.|d.|fd.|xwxs"
STUN = ".w|.a|fwa|.a|..|.fd|.xw|.xw"
PUSH = "ww|fd.|w.|..|fa.|..|d.|d.|xaxw"
PUSH_STUN = "w.|fd.|w.|..|faw|.a|da|d.|.fd|.xw|.xw"
WEIGHT = "ss|ds|dd|ww|ww|da|sw|fdfa|ds|dd|fdfd|.d|..|.fd|.d|.d|.fd"
BRIDGE = "dd|dd|dw|da|dw|dfa|ds|ds|dd|dd|.d|.d|.d|.d|.d"
GATE = HERE / "gate/assets"


def play(level, orders, assets=ASSETS):
    p = subprocess.run([EXE, "--assets-dir", assets, "--level", level, "--quiet",
                        "--keys", orders], capture_output=True, timeout=10)
    log = re.sub(r"\x1b\[[0-9;]*m", "", (p.stdout + p.stderr).decode(errors="replace"))
    if "RESULT:" not in log:
        raise RuntimeError(log)
    return log


def check(label, level, orders, expected, assets=ASSETS):
    log = play(level, orders, assets)
    result = log.split("RESULT: ")[-1].strip()
    print(f"{label:32} {result}")
    if not result.startswith(expected):
        raise AssertionError(log)
    return log


def enemies():
    check("watcher / Ann seen first", WATCHER, "d.|d.|da|.fa|.a|.xa|fs.|xs.", "VICTORY after 8")
    check("watcher / Bob seen first", WATCHER, "d.|d.|.a|.fa|d.|fs.|xsa|.xa", "VICTORY after 8")
    check("keeper / paired", KEEPER, PAIR, "VICTORY after 7")
    check("keeper / stun", KEEPER, STUN, "VICTORY after 8")
    check("keeper / walk to alcove", KEEPER, ".w|.w|fww|d.|d.|fd.|xwxs", "VICTORY after 7")
    check("keeper / cast at last step", KEEPER, ".w|.a|fwa|..|..|..|.fd|.xw|.xw", "VICTORY after 9")
    check("keeper / push", KEEPER, PUSH, "VICTORY after 9")
    check("keeper / push and alcove", KEEPER, "ww|fdw|ww|..|fa.|..|d.|d.|xaxs", "VICTORY after 9")
    check("keeper / push then stun", KEEPER, PUSH_STUN, "VICTORY after 11")
    missed = check("keeper / early cast", KEEPER, "w.|fd.|w.|..|faw|.a|da|dfd", "UNFINISHED")
    assert "keeper is stunned" not in missed
    loss = check("keeper / body block", KEEPER, "ww|fd.|w.|..|fa.|..|d.|d.|..|xw|xw", "VICTORY after 11")
    assert "Ann is down!" in loss
    check("keeper / Bob alone hits once", KEEPER, PAIR.replace("xwxs", ".xs"), "UNFINISHED")
    check("keeper / one hit", KEEPER, "..|..|fw.|d.|d.|fd.|xw.|..", "UNFINISHED")
    with TemporaryDirectory() as work:
        assets = Path(work)
        for ext in (".htn", ".intent.json", ".snapshot.json"):
            (assets / (KEEPER + ext)).write_bytes((ASSETS / (KEEPER + ext)).read_bytes())
        path = assets / (KEEPER + ".snapshot.json")
        world = json.loads(path.read_bytes())
        world["tag_statuses"] = [s for s in world["tag_statuses"] if s["status"] != "stunned"]
        path.write_text(json.dumps(world))
        check("no stun / paired", KEEPER, PAIR, "VICTORY after 7", assets)
        check("no stun / interception", KEEPER, STUN, "UNFINISHED", assets)
        world = json.loads((ASSETS / path.name).read_bytes())
        next(s for s in world["skills"] if s["name"] == "dash")["impact_push"] = 0
        path.write_text(json.dumps(world))
        check("no push / west break", KEEPER, PAIR, "VICTORY after 7", assets)
        check("no push / lane break", KEEPER, PUSH, "UNFINISHED", assets)


def counterweight():
    check("weight / walk together", "dash_teleport", WEIGHT, "VICTORY after 17", GATE)
    check("weight / dash twice", "dash_teleport",
          "s.|s.|d.|d.|fw.|..|..|fw.|da|..|fdfw|ds|ds|dd|dd|.d|.fd|.d|.d|.d|.d",
          "VICTORY after 21", GATE)
    for level in ("dash_spark", "teleport_spark"):
        check(level + " / bridge", level, BRIDGE, "VICTORY after 15", GATE)
        early = check(level + " / early cast", level, "dd|dd|dw|da|dw|.fa|d.", "UNFINISHED", GATE)
        assert "gate grinds open" not in early
    check("bridge / dash twice", "dash_spark",
          ".s|fd.|..|..|fd.|dw|dw|dd|dw|.fa|ds|ds|dd|dd|.d|.d|.d|.d|.d", "VICTORY after 19", GATE)
    empty = check("teleport vacates plate", "dash_teleport", "dd|dd|dw|da|dw|dfa", "UNFINISHED", GATE)
    assert "lock is electrified" in empty and "gate grinds open" not in empty
    stuck = check("open gate, stranded caster", "dash_spark",
                  "ss|dd|s.|d.|ww|ww|da|fdfa|ds|dd|dd|dd|.d|.d|.d", "UNFINISHED", GATE)
    assert "gate grinds open" in stuck
    for i in (0, 1):
        for level, orders in [("dash_teleport", WEIGHT), ("dash_spark", BRIDGE), ("teleport_spark", BRIDGE)]:
            turns = [re.findall(r"[fx]?[.wasd]", t) for t in orders.split("|")]
            for turn in turns:
                turn[i] = "."
            log = play(level, "|".join(map("".join, turns)), GATE)
            assert "gate grinds open" not in log and "RESULT: VICTORY" not in log
    print("Both idle-partner substitutions failed to open the gate for all three kits.")


def relay():
    # Orders up to the west turn of the patrol. A star is the optional arena station.
    bridge = "sw|dfd|d.|d.|d.|dd|ds|dd|sd|.d|.d|.d|.d"
    weight = "ss|dd|s.|d.|ww|ww|da|ee|fdfa|ds|dd|wd|.d|.d|.fd|.d|.d|.d|.d|"
    fill = "dd|dd|dw|da|.e|dw|dfa|"
    reload = "sw|dd|de|dw|w.|e.|fdfa|"
    starts = {
        "fill / dash": fill + "ds|ds|dd|ed|fdd|dd|dd|dd|.d|.e|.fd|.d|.*|.d|sd|.d|.d|.d" + "|.." * 7,
        "weight / dash": weight + "se|dfd|.d|.*|fdd|dd|dd|dd|sd" + "|.." * 4,
        "reload / dash": reload + "ds|dd|ds|.e|.fd|.d|fdd|dd|d.|dfd|sd|.*|.d|.d|.d|.d|.d" + "|.." * 8,
        "fill / bridge": fill + "ds|da|de|es|wd|ad|.d|.d|.d|.d|.d|.d|" + bridge,
        "weight / bridge": weight + bridge,
        "reload / bridge": reload + "ds|da|we|.d|.d|.s|..|.fd|.d|.d|.d|.d|" + bridge,
    }
    for label, start in starts.items():
        for finish, load, orders, turns in [
            ("paired", ".", "|fwd|dw|.w|fd.|xwxs", 37),
            ("delay", "e", "|fwa|.a|..|.fd|.xw|.xw", 38),
        ]:
            log = check(label + " / " + finish, "relay", start.replace("*", load) + orders,
                        f"VICTORY after {turns} ticks", GATE)
            assert "gate grinds open" in log and "is down!" not in log
            assert ("bridge is held open" in log) == label.endswith("bridge")
            assert ("keeper is stunned" in log) == (finish == "delay")
            if label == "fill / dash":
                assert log.count("Loaded dash.") == 2
    crushed = check("early release", "relay", weight + "sw|dfd|d.|dd", "DEFEAT after 23", GATE)
    assert "crushed by the bridge" in crushed
    spark = "dd|.w|.e|.a|.a|.a|.s|.fd|dd|dd|dd|dw|dw|.fa"
    log = check("Spark pushes and charges", "relay", spark, "UNFINISHED", GATE)
    assert "crate is pushed back" in log and "crate fills the hole" in log and "gate grinds open" in log
    impacts = "ss|dw|dw|de|w.|e.|s.|a.|fw.|..|..|fw.|d.|..|fdfa|..|..|..|..|"
    log = check("dash impacts / bridge / delay", "relay",
                impacts + weight.split("fdfa|")[1] + bridge + "|fwa|.a|..|.fd|.xw|.xw",
                "VICTORY after 48 ticks", GATE)
    assert log.count("Ann slams into crate") == 2


def planner_checks():
    sys.path.insert(0, str(HERE.parents[1] / "src/Python"))
    from indhtnpy import HtnPlanner, findAllPlansResultToPrologStringList

    def plans(source, goal):
        planner = HtnPlanner(False)
        error = planner.HtnCompileCustomVariables(source)
        assert not error, error
        error, result = planner.FindAllPlansCustomVariables(goal)
        assert not error, error
        data = json.loads(result)
        if not data or (isinstance(data[0], dict) and "false" in data[0]):
            return []
        found = findAllPlansResultToPrologStringList(result)
        for n in range(len(found)):
            error, facts = planner.GetSolutionFacts(n)
            assert not error, error
            state = set(json.loads(facts))
            if goal.startswith("defeat"):
                assert "hasTag(keeper,dead)" in state
            else:
                assert {"at(ann,exit)", "at(bob,exit)"} <= state
                assert not {"locked(gate)", "onPlate(ann,east)", "onPlate(bob,west)"} & state
        return found

    for level, route, count in [("dash_teleport", "opPushOntoPlate", 2),
                                ("dash_spark", "opFillHole", 2), ("teleport_spark", "opFillHole", 1)]:
        source = (GATE / (level + ".htn")).read_text()
        goal = "everyoneReaches(exit)."
        found = plans(source, goal)
        assert len(found) == len(set(found)) == count and all(route in p for p in found)
        if level == "dash_teleport":
            adjacent = source.replace("moveCost(west, lock, 3)", "moveCost(west, lock, 1)")
            assert any("opFillHole" not in p and "opPushOntoPlate" not in p for p in plans(adjacent, goal))
        for actor in ("ann", "bob"):
            assert not plans(source.replace(f"companion({actor}).", ""), goal)

    source = (HERE / "keeper.htn").read_text()
    goal = "defeat(keeper)."
    for removed, paired, delayed in [("", 3, 2), ("hasSkill(ann, attackSkill).", 0, 2),
                                     ("tagStatus(electrified, stunned, 1).", 3, 0),
                                     ("moveCost(patrol, west, 2).", 1, 1),
                                     ("companion(ann).", 0, 0), ("companion(bob).", 0, 0)]:
        found = plans(source.replace(removed, ""), goal)
        assert len(found) == len(set(found)) == paired + delayed
        assert sum("opAttackTogether" in p for p in found) == paired
        assert sum("opAttackTwice" in p for p in found) == delayed
    source = (GATE / "relay.htn").read_text()
    routes = plans(source, goal)
    assert len(set(routes)) == len(routes) == 24
    for opening in ("opFillHole", "opPushOntoPlate", "opDashToFarPlate"):
        for bridge in (True, False):
            for ending in ("opAttackTogether", "opAttackTwice"):
                assert sum(opening in p and ("opPressPlate" in p) == bridge and ending in p
                           for p in routes) == 2
    for fact in ("companion(ann).", "companion(bob).", "plateOpens(east, gate)."):
        assert not plans(source.replace(fact, ""), goal)
    assert not plans(source.replace("moveCost(turnaround, pylon, 5)", "moveCost(turnaround, pylon, 3)"), goal)
    print("Planner variants, terminal states and solo checks passed.")


if __name__ == "__main__":
    subprocess.run(["node", HERE / "gate/build.js"], check=True, stdout=subprocess.DEVNULL)
    planner_checks()
    relay()
    counterweight()
    enemies()
