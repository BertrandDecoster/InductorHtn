"""Blind play: one mind controls every companion and has to find a win without the plans.

The guided level tools offer only moves that lie on a winning plan, so playing
them measures nothing the planner does not already give. A blind session offers
every legal verb call, shows the state only, checks dead ends silently, and
says afterwards whether the win is one the strategies produce.

These tests drive the session object directly, then the MCP tools.

Run:  python -m pytest mcp-server/tests/test_blind_play.py -v
"""

import json
import os
import sys

import pytest

_HERE = os.path.dirname(os.path.abspath(__file__))
_PROJECT = os.path.abspath(os.path.join(_HERE, "..", ".."))
for _p in (os.path.join(_PROJECT, "src", "Python"), os.path.join(_PROJECT, "mcp-server")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from indhtn_mcp.level_tools import (  # noqa: E402
    GIVE_UP,
    BlindLevelSession,
    BlindModeRefusal,
    LevelSession,
    load_level,
    random_walk,
)
from indhtn_mcp.server import create_server  # noqa: E402

COMBOS = os.path.join(_PROJECT, "Examples", "Combos.htn")
CRISSCROSS = os.path.join(_PROJECT, "Examples", "CrissCross.htn")
REFERENCE_GOOD = os.path.join(_PROJECT, "tests", "fun_fixtures", "reference_good")

# The player lures gob into the lake, frost freezes it: the level's wetAndFreeze.
TWO_COMPANIONS = [
    "goToLocation(player,hut)", "getAggro(gob,player)", "goToLocation(player,lake)",
    "goToLocation(frost,lake)", "useSkillOnTarget(frost,frostSkill,gob)",
]
# Frost lures gob into the lake and freezes it itself.
ONE_COMPANION = [
    "goToLocation(frost,hut)", "getAggro(gob,frost)", "goToLocation(frost,lake)",
    "useSkillOnTarget(frost,frostSkill,gob)",
]
# Frost trades its frost skill away, then the oil is burnt with gob nowhere near.
INTO_A_DEAD_END = [
    "goToLocation(frost,forge)", "getSkillFrom(frost,shrine,fireballSkill)",
    "goToLocation(player,kitchen)", "goToLocation(pyro,kitchen)",
    "useSkillOnTarget(pyro,fireballSkill,player)",
]


def _play(session, script):
    result = None
    for action in script:
        result = session.act(action)
        assert result["accepted"], f"{action}: {result.get('reason')} {result.get('legal')}"
    return result


def _log(tmp_path, level):
    files = list((tmp_path / level).glob("*.json"))
    assert len(files) == 1
    return json.loads(files[0].read_text(encoding="utf-8"))


def _combos_rules():
    """Combos.htn without its sample world, to put a small world under the same rules."""
    with open(COMBOS, "r", encoding="utf-8") as f:
        source = f.read()
    marker = "% Sample world"
    assert marker in source
    head = source[: source.index(marker)]
    return head[: head.rindex("% ====")]


# --------------------------------------------------------------------------
# What a blind player is offered and shown
# --------------------------------------------------------------------------

def test_guided_mode_stays_the_default(tmp_path):
    session = load_level(REFERENCE_GOOD, playthrough_dir=str(tmp_path))
    assert type(session) is LevelSession
    assert "companions" in session.observe() and "intention" in json.dumps(session.observe())


def test_blind_actions_are_every_legal_verb_call_winning_or_not(tmp_path):
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path))
    offered = session.actions()
    actions = {a["action"] for a in offered}
    # No plan stuns a companion, walks to the forge for nothing, or has frost take the aggro
    # and cast too; a blind player may.
    assert "useSkillOnTarget(player,iceBlastSkill,pyro)" in actions
    assert "goToLocation(pyro,forge)" in actions
    assert "getAggro(gob,frost)" in actions
    # Every companion is the player's to move; the enemy is not.
    assert {a["actor"] for a in offered} == {"player", "pyro", "frost"}
    assert not any(a["action"].startswith("goToLocation(gob") for a in offered)
    # Verbs, never operators; and nothing that changes nothing.
    assert {a["verb"] for a in offered} == {"goToLocation", "useSkillOnTarget", "getAggro"}
    assert "goToLocation(player,camp)" not in actions, "already there: a no-op is not an action"

    guided = LevelSession(COMBOS, playthrough_dir=str(tmp_path / "guided"))
    assert len(offered) > len(guided.actions())


def test_blind_observation_is_the_state_and_nothing_of_the_plans(tmp_path):
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path))
    obs = session.observe()
    assert obs["mode"] == "blind"
    assert obs["you_control"] == ["player", "pyro", "frost"]
    assert obs["objective"] == ["gob has dead"]
    assert {c["name"]: c["location"] for c in obs["companions"]} == {
        "player": "camp", "pyro": "camp", "frost": "camp"}
    gob = obs["others"][0]
    assert gob["name"] == "gob" and gob["location"] == "hut"
    assert {"location_tag": "wet", "skill_tag": "chilled"} in gob["weak_to"]
    text = json.dumps([obs, session.actions(), session.load_summary()])
    for hidden in ("wetAndFreeze", "oilAndBurn", "intention", "plans_remaining", "funWin"):
        assert hidden not in text


def test_the_load_summary_says_which_verbs_and_win_were_used(tmp_path):
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path))
    summary = session.load_summary()
    assert summary["objective_source"] == "derived from the goal"
    assert [v["verb"] for v in summary["verbs"]] == [
        "goToLocation/2", "useSkillOnTarget/3", "getAggro/2", "getSkillFrom/3"]
    assert all(v["source"] == "default" for v in summary["verbs"])
    assert any("no funAction fact" in note for note in summary["notes"])
    assert summary["caps"]["max_actions"] > 0 and summary["caps"]["search_time_cap_s"] > 0


def test_an_action_that_is_not_legal_is_refused_with_the_legal_list(tmp_path):
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path))
    # frost is not where gob is: the verb has no plan, and nothing can be forced.
    result = session.act("useSkillOnTarget(frost,frostSkill,gob)", force=True)
    assert result["accepted"] is False
    assert "goToLocation(frost,hut)" in result["legal"]
    assert session.moves == 0


# --------------------------------------------------------------------------
# Winning, and what kind of win it was
# --------------------------------------------------------------------------

def test_a_scripted_win_is_matched_to_a_way_of_the_level(tmp_path):
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path), player="script")
    result = _play(session, TWO_COMPANIONS)
    assert result["won"] is True and result["done"] is True
    assert "gob is now dead" in result["happened"]
    assert "winnable" not in json.dumps(result), "the player is never told about dead ends"

    verdict = session.classification
    assert verdict["unintended_win"] is False and verdict["match"] == "exact"
    assert "wetAndFreeze" in verdict["way"]
    assert verdict["actors"] == ["player", "frost"] and verdict["solo"] is False

    log = _log(tmp_path, "Combos")
    assert log["mode"] == "blind" and log["player"] == "script"
    assert log["won"] is True and log["moves_to_first_win"] == 5 and log["undos"] == 0
    assert log["actors"] == ["player", "frost"]
    acts = [e for e in log["events"] if e["type"] == "act"]
    assert [e["action"] for e in acts] == TWO_COMPANIONS
    assert acts[0]["legal_actions"] == 24
    assert all(e["winnable_after"] is True and not e["dead_end_entered"] for e in acts)
    assert log["dead_ends_entered"] == 0


def test_one_companion_luring_and_casting_wins_and_no_strategy_produces_it(tmp_path):
    """The finding: the verbs let frost lure gob into the lake and freeze it alone, while
    every strategy binds the lurer and the caster to two companions."""
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path))
    result = _play(session, ONE_COMPANION)
    assert result["won"] is True
    verdict = session.classification
    assert verdict["unintended_win"] is True and verdict["way"] is None
    assert verdict["actors"] == ["frost"] and verdict["actor_count"] == 1
    assert verdict["solo"] is True
    assert "wetAndFreeze" in verdict["nearest_way"] and verdict["nearest_overlap"] < 1
    assert _log(tmp_path, "Combos")["classification"]["solo"] is True


def test_a_detour_is_dropped_before_the_win_is_classified(tmp_path):
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path))
    detour = ["goToLocation(pyro,forge)", "goToLocation(player,forge)"] + TWO_COMPANIONS[:3] + [
        "goToLocation(pyro,kitchen)"] + TWO_COMPANIONS[3:]
    _play(session, detour)
    verdict = session.classification
    assert verdict["unintended_win"] is False and "wetAndFreeze" in verdict["way"]
    assert verdict["essential_path"] == TWO_COMPANIONS
    assert verdict["wasted_moves"] == 3 and verdict["minimized"] == "full"
    assert verdict["actors"] == ["player", "frost"]
    assert verdict["actors_on_path"] == ["pyro", "player", "frost"]


# --------------------------------------------------------------------------
# The planner's view stays shut until the session is finished
# --------------------------------------------------------------------------

def test_explain_and_state_are_refused_until_the_session_is_finished(tmp_path):
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path))
    _play(session, TWO_COMPANIONS[:2])
    with pytest.raises(BlindModeRefusal):
        session.explain()
    with pytest.raises(BlindModeRefusal):
        session.state()

    gave_up = session.act(GIVE_UP)
    assert gave_up["done"] is True and gave_up["won"] is False
    debrief = session.explain()
    assert debrief["won"] is False and debrief["gave_up"] is True and debrief["moves"] == 2
    assert len(debrief["ways"]) >= 2 and all(not way["found"] for way in debrief["ways"])
    assert any("wetAndFreeze" in way for way in debrief["ways_missed"])
    assert all(way["example_plan"] for way in debrief["ways"])
    assert session.state()["facts"]
    assert session.act("goToLocation(player,lake)")["accepted"] is False, "finished is finished"
    assert _log(tmp_path, "Combos")["gave_up"] is True


def test_undo_is_available_and_logged(tmp_path):
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path))
    before = [a["action"] for a in session.actions()]
    _play(session, ["goToLocation(player,kitchen)"])
    assert "oil" in session.observe()["companions"][0]["tags"]
    undone = session.undo()
    assert undone["undone"] is True and undone["undid"] == "goToLocation(player,kitchen)"
    assert [a["action"] for a in session.actions()] == before
    assert session.observe()["companions"][0]["tags"] == []
    _play(session, TWO_COMPANIONS)

    log = _log(tmp_path, "Combos")
    assert log["undos"] == 1
    assert [e["type"] for e in log["events"]][:2] == ["act", "undo"]
    assert log["moves"] == 6 and log["moves_to_first_win"] == 6, "an undone move was still a move"
    assert log["path"] == TWO_COMPANIONS
    assert log["classification"]["wasted_moves"] == 0


# --------------------------------------------------------------------------
# Dead ends: checked silently, logged, never told
# --------------------------------------------------------------------------

def test_a_dead_end_is_logged_and_not_told(tmp_path):
    session = BlindLevelSession(COMBOS, playthrough_dir=str(tmp_path),
                                caps={"search_time_cap_s": 0.5})
    result = _play(session, INTO_A_DEAD_END)
    told = json.dumps(result)
    assert "winnable" not in told and "dead_end" not in told and "plan_after" not in told
    assert result["won"] is False and result["done"] is False
    assert session.actions(), "the player can go on, and nothing says it is lost"

    acts = [e for e in _log(tmp_path, "Combos")["events"] if e["type"] == "act"]
    assert [e["dead_end_entered"] for e in acts] == [False, False, False, False, True]
    assert acts[1]["plan_after"] is True, "without the frost skill the oil way is still open"
    last = acts[-1]
    # No strategy plans from here, and the search of the legal actions found no win before
    # its cap: this world is too large to try every reachable state.
    assert last["plan_after"] is False and last["winnable_after"] is None
    assert last["dead_end"] == "suspected"

    # Inside the dead end nothing is searched again, and undo leads out of it.
    _play(session, ["goToLocation(frost,hut)"])
    assert session.events[-1]["dead_end"] == "suspected"
    assert session.events[-1]["dead_end_entered"] is False
    session.undo()
    session.undo()
    _play(session, ["goToLocation(frost,hut)"])
    assert session.events[-1]["winnable_after"] is True
    assert _log(tmp_path, "Combos")["dead_ends_entered"] == 1


def test_a_dead_end_is_proven_where_every_reachable_world_can_be_tried(tmp_path):
    """Two locations, one weakness: once the oil has burnt with gob elsewhere, nothing
    can put oil on it. The search tries every world the actions still reach."""
    level = tmp_path / "TinyKitchen.htn"
    level.write_text(_combos_rules() + """
companion(a). companion(b). enemy(gob).
location(kitchen). location(hut).
at(a, kitchen). at(b, kitchen). at(gob, hut).
hasTag(a, oil). hasTag(b, oil).
locationCanApplyTag(kitchen, oil).
hasSkill(a, fireballSkill). skillAppliesTag(fireballSkill, burning).
vulnerableToLocationCombo(gob, oil, burning).
goals(defeat(gob)).
""", encoding="utf-8")
    session = BlindLevelSession(str(level), playthrough_dir=str(tmp_path / "logs"),
                                caps={"search_time_cap_s": 60})
    assert session.winnable_at_start is True
    _play(session, ["useSkillOnTarget(a,fireballSkill,b)"])
    event = session.events[-1]
    assert event["plan_after"] is False and event["winnable_after"] is False
    assert event["dead_end"] == "proven" and event["dead_end_entered"] is True
    assert session.dead_ends_proven == 1


# --------------------------------------------------------------------------
# What the level declares
# --------------------------------------------------------------------------

def test_a_goal_that_gives_no_win_condition_is_refused_with_what_to_declare(tmp_path):
    with pytest.raises(ValueError, match="funWin"):
        BlindLevelSession(REFERENCE_GOOD, playthrough_dir=str(tmp_path))


def test_the_level_declares_its_verbs_and_its_win(tmp_path):
    with open(COMBOS, "r", encoding="utf-8") as f:
        source = f.read()
    level = tmp_path / "CombosDeclared.htn"
    level.write_text(source + """
funWin(hasTag(gob, dead)).
funWin(at(player, lake)).
funAction(goToLocation). funAction(useSkillOnTarget).
funAction(getAggro(enemy, companion)).
funWay(freezeInTheLake, wetAndFreeze).
""", encoding="utf-8")
    session = BlindLevelSession(str(level), playthrough_dir=str(tmp_path / "logs"))
    summary = session.load_summary()
    assert summary["objective_source"] == "declared"
    assert summary["objective_queries"] == ["hasTag(gob,dead)", "at(player,lake)"]
    assert [(v["verb"], v["source"]) for v in summary["verbs"]] == [
        ("goToLocation/2", "declared"), ("useSkillOnTarget/3", "declared"),
        ("getAggro/2", "declared")]
    assert not any(a["verb"] == "getSkillFrom" for a in session.actions())

    # Both declared conditions must hold: gob dead with the player elsewhere is not a win.
    _play(session, ["goToLocation(pyro,hut)", "getAggro(gob,pyro)", "goToLocation(pyro,lake)",
                    "goToLocation(frost,lake)"])
    assert _play(session, ["useSkillOnTarget(frost,frostSkill,gob)"])["won"] is False
    assert _play(session, ["goToLocation(player,lake)"])["won"] is True
    # The player's walk is not part of any plan, so this win is not one of the level's ways.
    assert session.classification["unintended_win"] is True


def test_fun_way_names_the_way_that_was_found(tmp_path):
    """A level that declares its ways (`funWay(label, name)`) has its plans grouped by them,
    so a win is reported under the designer's label."""
    with open(COMBOS, "r", encoding="utf-8") as f:
        source = f.read()
    level = tmp_path / "CombosWays.htn"
    level.write_text(source + "\nfunWay(freezeInTheLake, wetAndFreeze).\n", encoding="utf-8")
    session = BlindLevelSession(str(level), playthrough_dir=str(tmp_path / "logs"))
    _play(session, TWO_COMPANIONS)
    assert session.classification["way"] == "freezeInTheLake"
    debrief = session.explain()
    assert [w["way"] for w in debrief["ways"] if w["found"]] == ["freezeInTheLake"]


def test_win_and_verbs_can_be_passed_for_a_ruleset_that_declares_none(tmp_path):
    session = BlindLevelSession(
        COMBOS, playthrough_dir=str(tmp_path),
        win=["at(player, lake)"], verbs=["goToLocation"])
    assert session.load_summary()["objective_source"] == "argument"
    assert {a["verb"] for a in session.actions()} == {"goToLocation"}
    assert _play(session, ["goToLocation(player,lake)"])["won"] is True


# --------------------------------------------------------------------------
# A level about getting somewhere
# --------------------------------------------------------------------------

def test_crisscross_win_is_derived_and_a_call_with_two_ways_is_two_actions(tmp_path):
    session = BlindLevelSession(CRISSCROSS, playthrough_dir=str(tmp_path))
    assert session.observe()["objective"] == ["every companion is at exit"]
    assert [v["verb"] for v in session.load_summary()["verbs"]] == [
        "reachLocation/2", "forceMove/3", "pressPlate/2", "leavePlate/1"]
    offered = {a["action"]: a for a in session.actions()}
    # spark reaches the ledge by dashing over the gap or by filling it with the crate.
    assert offered["reachLocation(spark,ledge)#1"]["how"] == ["opDashTo"]
    assert offered["reachLocation(spark,ledge)#2"]["how"] == ["opFillHole", "opMoveTo"]
    ambiguous = session.act("reachLocation(spark,ledge)")
    assert ambiguous["accepted"] is False and "several ways" in ambiguous["reason"]
    assert "reachLocation(player,yard)" not in offered, "the gate is locked"

    result = _play(session, [
        "reachLocation(player,ledge)", "pressPlate(player,ledgePlate)",
        "reachLocation(spark,yard)", "pressPlate(spark,yardPlate)#1",
        "reachLocation(player,exit)", "reachLocation(spark,exit)#1",
    ])
    assert result["won"] is True
    verdict = session.classification
    assert verdict["unintended_win"] is False and "holdDoorsForEachOther" in verdict["way"]
    assert verdict["actor_count"] == 2

    log = _log(tmp_path, "CrissCross")
    acts = [e for e in log["events"] if e["type"] == "act"]
    # Standing on the plate is the middle of the strategy: it cannot plan from there (pressPlate
    # has no "already held" case), but the legal actions still reach a win. Not a dead end.
    assert acts[1]["plan_after"] is False and acts[1]["winnable_after"] is True
    assert log["dead_ends_entered"] == 0 and log["off_plan_moves"] >= 1


def test_a_verb_that_does_not_guard_its_operators_is_asked_call_by_call(tmp_path):
    """crossLink leaves "the actor stands at ?from" to its caller, so most of its calls abort
    the search on a del of a missing fact. The calls are then planned one by one: the ones
    that abort are dropped and counted, the others stay."""
    session = BlindLevelSession(
        CRISSCROSS, playthrough_dir=str(tmp_path),
        verbs=["crossLink(companion, location, location)", "pressPlate"])
    notes = " ".join(session.load_summary()["notes"])
    assert "crossLink/3: 15 of 32 candidate calls abort on an operator error" in notes
    actions = {a["action"] for a in session.actions()}
    assert {"crossLink(player,hall,ledge)", "crossLink(spark,hall,ledge)#1",
            "crossLink(spark,hall,ledge)#2"} <= actions
    # And crossLink does not check that the two locations are linked either: as a player's
    # verb it walks from the hall straight to the exit.
    assert "crossLink(player,hall,exit)" in actions


# --------------------------------------------------------------------------
# The baseline, and the MCP tools
# --------------------------------------------------------------------------

def test_random_walk_gives_the_baseline_numbers(tmp_path):
    summary = random_walk(CRISSCROSS, sessions=4, max_moves=12, seed=3)
    assert summary["sessions"] == 4 and summary["players"] == {"random": 4}
    assert summary["wins"] + summary["gave_up"] == 4
    assert summary["mean_legal_actions"] > 1
    assert not list(tmp_path.iterdir()), "the baseline writes no log unless asked"


@pytest.mark.asyncio
async def test_the_mcp_tools_play_blind(tmp_path):
    srv = create_server()
    loaded = await srv.call_tool_direct("indhtn_load_level", {
        "level": COMBOS, "blind": True, "playthroughDir": str(tmp_path), "player": "test"})
    assert loaded["ok"] and loaded["mode"] == "blind"
    assert "goal" not in loaded and loaded["objective"] == ["gob has dead"]
    sid = loaded["levelSessionId"]
    assert len(loaded["actions"]) == 24

    refused = await srv.call_tool_direct("indhtn_explain", {"levelSessionId": sid})
    assert refused["ok"] is False and refused["code"] == "blind_mode"
    refused = await srv.call_tool_direct("indhtn_state", {"levelSessionId": sid})
    assert refused["ok"] is False and refused["code"] == "blind_mode"

    observed = await srv.call_tool_direct("indhtn_observe", {"levelSessionId": sid})
    assert observed["ok"] and observed["mode"] == "blind"
    for action in ONE_COMPANION:
        acted = await srv.call_tool_direct("indhtn_act", {"levelSessionId": sid, "action": action})
        assert acted["ok"] and acted["accepted"]
    assert acted["won"] is True and "actions" not in acted

    debrief = await srv.call_tool_direct("indhtn_explain", {"levelSessionId": sid})
    assert debrief["ok"] and debrief["classification"]["solo"] is True
    listed = await srv.call_tool_direct("indhtn_actions", {"levelSessionId": sid})
    assert listed["done"] is True and listed["actions"] == []

    # The guided call is what it was.
    guided = await srv.call_tool_direct("indhtn_load_level", {
        "level": REFERENCE_GOOD, "playthroughDir": str(tmp_path)})
    assert guided["ok"] and "goal" in guided and "mode" not in guided
