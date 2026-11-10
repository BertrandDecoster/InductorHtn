"""Tests for `htn_components gate` and the checks behind its rows.

`gate_clean` passes every gate. Each `gate_*` fixture beside it is that level
with one thing changed, and must fail its own gate and no other: a gate that
fires on a neighbour's flaw is as wrong as one that misses its own.

Run:  python -m pytest tests/test_fun_gate.py -v
"""

import argparse
import os

import pytest

from test_fun_metrics import FIXTURES, PROJECT_ROOT, family  # noqa: E402

from htn_metrics.agency import ActorConvention  # noqa: E402
from htn_metrics.canonical import classify  # noqa: E402
from htn_metrics.config import Config  # noqa: E402
from htn_metrics.extract import extract_plan_space, load_level_spec  # noqa: E402
from htn_metrics.gate import PASS, GateRow, evaluate  # noqa: E402
from htn_metrics.profile import profile_level  # noqa: E402
from htn_metrics.structure import method_alternatives  # noqa: E402
from htn_metrics.trie import PlanTrie  # noqa: E402

_SOURCE_OK = GateRow("a", "compiles, lints, tests pass", PASS, "not under test")
_REPORTS = {}


def gate_for(fixture):
    """The gate report of a fixture, with gate a (files) taken as passed."""
    if fixture not in _REPORTS:
        profile = profile_level(os.path.join(FIXTURES, fixture), ablate=True, loadouts=True)
        _REPORTS[fixture] = evaluate(profile, _SOURCE_OK)
    return _REPORTS[fixture]


def failed(report):
    return {row.key: row.evidence for row in report.rows if row.status == "FAIL"}


def _space_for(fixture):
    path = os.path.join(FIXTURES, fixture)
    return extract_plan_space(path, spec=load_level_spec(path))


# ==========================================================================
# The gate: one fixture per hard gate
# ==========================================================================

def test_gate_clean_passes_every_gate():
    report = gate_for("gate_clean")
    expected = {key: "PASS" for key in "abcdefgh"}
    expected["i"] = "SKIP"                       # no blind playthrough is passed in
    assert {row.key: row.status for row in report.rows} == expected, failed(report)
    assert report.passed


@pytest.mark.parametrize("fixture, gate, evidence", [
    ("gate_undeclared_way", "b", "outside every declared way"),
    ("gate_solo_way", "c", "pyro wins with the others removed"),
    ("gate_shallow_way", "e", "'oil' 1"),
    ("gate_dominant_kit", "f", "stormSkill reaches every way"),
])
def test_each_gate_fixture_fails_exactly_its_own_gate(fixture, gate, evidence):
    report = gate_for(fixture)
    assert set(failed(report)) == {gate}, failed(report)
    assert evidence in failed(report)[gate]
    assert not report.passed


def test_ways_that_rest_on_the_same_fact_fail_gate_d(tmp_path):
    """Gate d has no fixture of its own among the four; this is it. A third
    "way" is the wet way with a cheer in front: same weakness, same place,
    same skill. No fact kills it and leaves the wet way alive."""
    source = open(os.path.join(FIXTURES, "gate_clean", "level.htn"), encoding="utf-8").read()
    twin = source.replace(
        "defeat(?t) :- if(enemy(?t), not(hasTag(?t, dead))), do(oilAndBurn(?t)).",
        "defeat(?t) :- if(enemy(?t), not(hasTag(?t, dead))), do(oilAndBurn(?t)).\n"
        "defeat(?t) :- if(enemy(?t), not(hasTag(?t, dead))), do(soakAndFreeze(?t)).\n"
        "soakAndFreeze(?t) :- if(enemy(?t)), do(opCheer(player), wetAndFreeze(?t)).\n"
        "opCheer(?a) :- del(), add().",
    ).replace(
        "funWay(wet, wetAndFreeze).",
        "funWay(wet, wetAndFreeze).\nfunWay(soak, soakAndFreeze).",
    ).replace("funExpect(plan_count, equals, 4).", "")
    level = tmp_path / "gate_twin_way"
    level.mkdir()
    (level / "level.htn").write_text(twin, encoding="utf-8")
    (level / "manifest.json").write_text('{"name": "twin", "dependencies": []}', encoding="utf-8")

    report = evaluate(profile_level(str(level), ablate=True, loadouts=True), _SOURCE_OK)
    assert "d" in failed(report), [r.to_dict() for r in report.rows]
    assert "'soak'" in failed(report)["d"]


def test_shortcut_fixture_fails_gate_g():
    report = gate_for("shortcut")
    assert "g" in failed(report)
    assert "skip 'combo'" in failed(report)["g"]


def test_gate_h_reads_the_budget():
    profile = gate_for("gate_clean").profile
    assert profile.budget["plan_ms"] >= 0 and profile.budget["tree_nodes"] > 0
    over = evaluate(profile, _SOURCE_OK, budget_ms=0)
    assert set(failed(over)) == {"h"}


def test_undeclared_levels_skip_gate_b_and_say_so():
    row = next(r for r in gate_for("companions_solo").rows if r.key == "b")
    assert row.status == "SKIP" and "no ways declared" in row.evidence


def test_gate_command_takes_a_level_or_a_ruleset_file(capsys):
    from htn_components.cli import cmd_gate

    code = cmd_gate(argparse.Namespace(
        level=os.path.join(FIXTURES, "gate_clean"), json=False))
    out = capsys.readouterr().out
    assert code == 0, out
    assert "GATE: PASS" in out and "a. compiles, lints, tests pass" in out

    code = cmd_gate(argparse.Namespace(
        level=os.path.join(FIXTURES, "gate_solo_way"), json=True))
    assert code == 1
    assert '"passed": false' in capsys.readouterr().out

    # A standalone ruleset with goals(...) is gated like a level.
    code = cmd_gate(argparse.Namespace(level="Examples/CrissCross.htn", json=False))
    out = capsys.readouterr().out
    assert code in (0, 1) and "Gate: CrissCross" in out


def test_verify_fails_when_the_scorecard_cannot_be_computed(monkeypatch, capsys):
    """An exception while profiling used to print 'scorecard unavailable' and
    let verify pass."""
    import htn_metrics.profile as profile_module
    from htn_components.cli import cmd_verify

    def broken(*_args, **_kwargs):
        raise RuntimeError("scoring blew up")

    monkeypatch.setattr(profile_module, "profile_level", broken)
    code = cmd_verify(argparse.Namespace(level="gamehack_mvp", verbose=False))
    out = capsys.readouterr().out
    assert code == 1
    assert "Scorecard: FAIL" in out and "scoring blew up" in out
    assert "NOT VERIFIED" in out


# ==========================================================================
# Declared ways, and the fallback fingerprint
# ==========================================================================

def test_declared_ways_classify_the_plans():
    profile = gate_for("gate_clean").profile
    assert {c["label"] for c in profile.strategy_classes} == {"wet", "oil"}
    f7 = family(profile, "f7_intent")
    assert f7.metrics["plans_per_way"] == {"oil": 2, "wet": 2}
    assert f7.verdict == "pass"


def test_undeclared_way_is_its_own_class_and_fails_f7():
    profile = gate_for("gate_undeclared_way").profile
    assert "(no declared way)" in {c["label"] for c in profile.strategy_classes}
    f7 = family(profile, "f7_intent")
    assert f7.verdict == "fail" and f7.metrics["plans_outside_ways"] == 2


def test_fallback_fingerprint_sees_ways_that_live_in_verbs():
    """CrissCross has one strategy; its ways are in `crossLink` and
    `pressPlate`. A fingerprint capped near the top of the plan called its
    five plans one class."""
    space = extract_plan_space("Examples/CrissCross.htn",
                               spec=load_level_spec("Examples/CrissCross.htn"))
    cfg = Config.load()
    classes = classify(space, cfg.fingerprint_layers, cfg.fingerprint_max_depth)
    assert space.plan_count == 5
    assert len(classes) == 3, [c.label for c in classes]
    assert any("crossLink" in c.label for c in classes)
    capped = classify(space, cfg.fingerprint_layers, 2)
    assert len(capped) == 1


def test_same_operators_in_another_order_are_one_plan():
    space = _space_for("same_plan_reordered")
    cfg = Config.load()
    assert space.plan_count == 2
    assert len(classify(space, cfg.fingerprint_layers, cfg.fingerprint_max_depth)) == 1
    profile = profile_level(os.path.join(FIXTURES, "same_plan_reordered"))
    f1 = family(profile, "f1_multiplicity")
    assert f1.metrics["distinct_plans"] == 1
    assert f1.metrics["plan_uniqueness"] == 1.0
    # The trie forks at the first step (the player marks, or the ally braces
    # first), but both branches are the same plan: not a decision.
    trie = PlanTrie(space, ActorConvention.from_space(space, cfg))
    assert len(trie.children(())) == 2
    assert trie.player_decision_points() == 0
    assert family(profile, "f6_player").metrics["player_decision_points"] == 0


# ==========================================================================
# F5: methods that can never apply are not alternatives
# ==========================================================================

def test_methods_whose_condition_never_holds_are_not_alternatives():
    """`killLights` has two methods; the second needs hasCutter(companionA),
    which this level never has."""
    space = _space_for("reference_good")
    alternatives = method_alternatives(space)
    assert alternatives["killLights/1"] == 1
    assert alternatives["runHeist/1"] == 2
    space.live_methods = None  # as if the planner returned no tree
    assert method_alternatives(space)["killLights/1"] == 2


# ==========================================================================
# Actors
# ==========================================================================

def test_actors_are_the_companions_an_operator_names():
    space = _space_for("gate_clean")
    conv = ActorConvention.from_space(space, Config.load())
    plan = space.plans[0]
    who = dict(zip((op.text for op in plan.operators), conv.plan_actors(plan)))
    # Target-first: the companion is the second argument.
    assert who["opAggro(gob, player)"] == ["player"]
    # No companion argument: the doing of the enclosing task's companion.
    assert who["opAggroMoveTo(gob, hut, lake)"] == ["player"]
    assert who["opApplyTag(chilled, gob)"] == ["frost"]
    # A cast changes no fact and is still what the caster does.
    cast = next(op for op in plan.operators if op.name == "opUseSkill")
    assert conv.is_consequential(cast) and conv.actors_of(cast) == ["frost"]


def test_already_true_operators_are_nobody_acting():
    space = _space_for("gate_solo_way")
    conv = ActorConvention.from_space(space, Config.load())
    stays = [op for p in space.plans for op in p.operators if op.name == "opStayInLocation"]
    assert stays and not any(conv.is_consequential(op) for op in stays)


def test_solo_probe_finds_the_companion_and_ignores_named_rules():
    f6 = family(gate_for("gate_solo_way").profile, "f6_player")
    assert f6.metrics["solo_winners"] == ["pyro"]
    assert f6.verdict == "fail"
    # `shortcut` writes companionA and player into its rules: with the
    # player's facts removed a plan remains, but the player still acts in it.
    assert family(gate_for("shortcut").profile, "f6_player").metrics["solo_winners"] == []
    # One companion by construction: it wins alone.
    assert family(gate_for("single_path").profile, "f6_player").metrics["solo_winners"]


# ==========================================================================
# Kits
# ==========================================================================

def test_kit_sweep_tries_a_pair_of_picks_both_ways_round():
    """Only the ally stands with the enemy, so the kit wins with the blade
    on the ally and loses with it on the player. The first assignment tried
    is the losing one."""
    f4 = family(gate_for("slot_order").profile, "f4_choice").metrics
    assert f4["slots"] == ["player", "ally"]
    assert f4["winning_loadouts"] == [["bladeSkill", "shieldSkill"]]
    assert f4["order_sensitive_loadouts"] == [["bladeSkill", "shieldSkill"]]


def test_kit_ways_and_dominance():
    clean = family(gate_for("gate_clean").profile, "f4_choice").metrics
    assert clean["kit_ways"] == {"frostSkill": ["wet"], "fireballSkill": ["oil"]}
    assert clean["kits_solving_all_ways"] == [] and clean["dominated_kits"] == []
    assert clean["mandatory_choices"] == []

    storm = family(gate_for("gate_dominant_kit").profile, "f4_choice").metrics
    assert storm["kits_solving_all_ways"] == [["stormSkill"]]
    assert sorted(weak for _strong, weak in storm["dominated_kits"]) == [
        ["fireballSkill"], ["frostSkill"]]


def test_choke_point_is_a_blocker_few_kits_clear():
    f4 = family(gate_for("slot_order").profile, "f4_choice")
    assert f4.metrics["blocker_solvers"] == {"gob": 1}
    assert f4.metrics["choke_points"] == ["gob"]
    assert any("choke point" in finding for finding in f4.findings)


# --- gate i: the blind playthroughs ---

def _play(**over):
    base = {"sessions": 3, "wins": 2, "median_moves_to_first_win": 9, "ways_found": ["freeze"],
            "solo_wins": 0, "unintended_wins": 0, "dead_ends_entered": 0, "dead_ends_proven": 0}
    base.update(over)
    return base


def test_play_row_skips_without_logs_and_fails_on_a_solo_win():
    from htn_metrics.gate import FAILED, PASS, SKIP, _play_row, _play_warnings

    assert _play_row(None).status == SKIP
    assert _play_row({"sessions": 0}).status == SKIP
    assert _play_row(_play()).status == PASS
    assert _play_row(_play(wins=0)).status == FAILED
    solo = _play_row(_play(solo_wins=1, unintended_wins=1))
    assert solo.status == FAILED and "1 solo win" in solo.evidence
    # a win by several companions that no plan produces is a warning, not a gate
    assert _play_row(_play(unintended_wins=2)).status == PASS
    assert any("no plan produces" in w for w in _play_warnings(_play(unintended_wins=2)))
    assert any("dead end" in w for w in _play_warnings(_play(dead_ends_entered=1)))


# ==========================================================================
# Gate d when the ways are one per kit
# ==========================================================================

def _kit_profile(kit_ways):
    """A profile stub: one way in the level's own world, and these ways per kit."""
    from types import SimpleNamespace
    from htn_metrics.gate import _different_row
    families = [SimpleNamespace(key="f2_distinctness", metrics={"class_pairs": 0, "way_pairs": []}),
                SimpleNamespace(key="f4_choice", metrics={"kit_ways": kit_ways})]
    return _different_row(SimpleNamespace(families=families))


def test_gate_d_counts_ways_over_the_kits_when_each_kit_has_one():
    row = _kit_profile({"frost+ram": ["golem"], "ram+spark": ["ledges"], "frost+spark": ["locks"]})
    assert row.status == PASS and "3 ways over the kits" in row.evidence


def test_gate_d_fails_when_no_kit_reaches_one_way_without_the_other():
    row = _kit_profile({"frost+ram": ["golem", "ledges"], "ram+spark": ["ledges"]})
    assert row.status == "FAIL" and "no kit reaches 'golem' without 'ledges'" in row.evidence


def test_gate_d_still_fails_a_single_way_level():
    assert _kit_profile({}).status == "FAIL"
    assert _kit_profile({"frost": ["golem"], "ram": ["golem"]}).status == "FAIL"


def test_three_paths_passes_every_gate_but_blind_play():
    """The first level: one way per kit, three kits."""
    profile = profile_level(os.path.join(PROJECT_ROOT, "levels", "three_paths"), ablate=True, loadouts=True)
    report = evaluate(profile, _SOURCE_OK)
    assert failed(report) == {}
    assert {row.key for row in report.rows if row.status == "SKIP"} == {"i"}
