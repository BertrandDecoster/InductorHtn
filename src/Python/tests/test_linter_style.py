"""The style checks (STY001-STY009) cite the owner's rubric and vocabulary on game rulesets."""

import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "gui", "backend"))
sys.path.insert(0, os.path.join(ROOT, "src", "Python"))

from htn_linter import HtnLinter, load_vocabulary  # noqa: E402


def _style(source, game=None):
    return [(d.code, d.message) for d in HtnLinter(source, game=game).lint() if d.code.startswith("STY")]


def _codes(source, game=None):
    return sorted({code for code, _ in _style(source, game)})


# The version the owner rejected on 2026-09-26, and the "already" variant that came with it.
REJECTED = """
defeatWithCombo(?t) :-
    if(enemy(?t), vulnerableToLocationCombo(?t, ?lt, ?st),
       not(hasTag(?t, ?lt)), not(hasTag(?t, ?st)), not(immune(?t, ?lt)), not(static(?t)),
       first(locationCanApplyTag(?l, ?lt)), first(skillAppliesTag(?s, ?st)),
       companion(?lurer), companion(?caster), \\==(?lurer, ?caster)),
    do(applyTag(?lurer, ?lt, ?t), applyTag(?caster, ?st, ?t)).
defeatWithCombo(?t) :-
    if(enemy(?t), vulnerableToLocationCombo(?t, ?lt, ?st), hasTag(?t, ?lt), companion(?caster)),
    do(applyTag(?caster, ?st, ?t)).
"""

# The owner's own version.
ACCEPTED = """
defeatWithCombo(?t) :-
    if(enemy(?t), vulnerableToLocationCombo(?t, ?locationTag, ?skillTag), locationCanApplyTag(?location, ?locationTag),
       companion(?lurer), companion(?caster), \\==(?lurer, ?caster)),
    do(bringEnemyTo(?lurer, ?t, ?location), applyTag(?caster, ?skillTag, ?t)).
"""


def test_a_level_holds_facts_only():
    source = """
enemy(ogre).
defeat(?e) :- if(enemy(?e)), do(opApplyTag(dead, ?e)).
defeat(?e) :- if(enemy(?e)), do(opApplyTag(dead, ?e), opApplyTag(dead, ?e)).
opApplyTag(?tag, ?t) :- del(), add(hasTag(?t, ?tag)).
agent(?x) :- enemy(?x).
"""
    found = [d for d in HtnLinter(source, game=True, level=True).lint() if d.code == "STY009"]
    assert [(d.line, d.message.split(" in a level")[0], d.severity) for d in found] == [
        (3, "Method 'defeat/1'", "warning"), (5, "Operator 'opApplyTag/2'", "warning")]
    assert "STY009" not in _codes(source, game=True)       # a component has both


def test_the_check_command_knows_a_level_by_its_folder():
    from htn_components.check import lint_path
    source = "defeat(?e) :- if(enemy(?e)), do(opX(?e)).\nopX(?e) :- del(), add().\n"
    codes = lambda *p: [d.code for d in lint_path(os.path.join(ROOT, *p), source)]
    assert codes("levels", "x", "level.htn").count("STY009") == 2
    assert "STY009" not in codes("components", "goals", "x", "src.htn")


def test_the_rejected_strategy_is_flagged_three_ways():
    assert _codes(REJECTED) == ["STY001", "STY002", "STY003"]


def test_the_accepted_strategy_is_clean():
    assert _codes(ACCEPTED) == []


def test_a_verbs_already_case_is_not_a_strategy_variant():
    source = """
unlockDoor(?d) :- if(not(locked(?d))), do(opDoorAlreadyUnlocked(?d)).
unlockDoor(?d) :- if(locked(?d), first(plateOpens(?p1, ?d), plateOpens(?p2, ?d), \\==(?p1, ?p2)), at(?p1, ?l1), at(?p2, ?l2),
       companion(?a1), companion(?a2), \\==(?a1, ?a2)),
    do(goToLocation(?a1, ?l1), goToLocation(?a2, ?l2), opSynchronizeOnPlates(?a1, ?a2, ?p1, ?p2), opUnlock(?d)).
"""
    # first() binds the plates the method uses: a choice made once, not an existence check
    assert _codes(source) == []


def test_forbidden_words_and_tags():
    source = """
companion(hero). ally(bot). hasTag(gob, frozen).
defeat(?t) :- if(enemy(?t), status(?t, alive)), do(opHit(?t)).
"""
    messages = [m for code, m in _style(source) if code == "STY004"]
    assert any("'ally'" in m and "'companion'" in m for m in messages)
    assert any("'status'" in m and "'hasTag'" in m for m in messages)
    assert any("'frozen'" in m for m in messages)


def test_a_word_the_vocabulary_lacks():
    source = """
companion(hero).
defeat(?t) :- if(enemy(?t), unguarded(?t), blockedLink(?a, ?b, door(?d))), do(opHit(?t)).
"""
    messages = [m for code, m in _style(source) if code == "STY008"]
    assert len(messages) == 1 and "'unguarded'" in messages[0]      # door(?d) is data inside a fact


def test_skills_and_the_player_are_never_named_in_a_rule():
    source = """
companion(player). hasSkill(player, fireballSkill).
burn(?t) :- if(enemy(?t), hasSkill(player, fireballSkill)), do(opUseSkill(player, fireballSkill, ?t)).
"""
    assert _codes(source) == ["STY005", "STY006"]                # the facts are fine; the rule is not


def test_an_already_true_state_shows_its_no_op_operator():
    source = """
companion(hero).
goToLocation(?a, ?l) :- if(at(?a, ?l)), do().
goToLocation(?a, ?l) :- if(at(?a, ?from), \\==(?from, ?l)), do(opMoveTo(?a, ?from, ?l)).
followPath(?a, ?l) :- if(at(?a, ?l)), do().
followPath(?a, ?l) :- if(at(?a, ?from), pathNext(?from, ?l, ?next)), do(opMoveTo(?a, ?from, ?next), followPath(?a, ?l)).
landTag(?tag, ?t) :- if(not(hasTag(?t, ?tag)), immune(?t, ?tag)), do().
"""
    messages = [m for code, m in _style(source) if code == "STY007"]
    assert len(messages) == 1 and "'goToLocation'" in messages[0]   # not the recursion's base case


def test_other_domains_are_left_alone():
    source = """
travel(?who, ?to) :- if(position(?who, ?from), health(?who, ?h)), do(opWalk(?who, ?from, ?to)).
position(me, home). health(me, 3).
"""
    assert _codes(source) == []
    assert "STY004" in _codes(source, game=True)                  # unless the caller says it is a game ruleset


def test_the_vocabulary_file_is_read():
    vocab = load_vocabulary()
    assert vocab["words"]["ally"] == "companion" and vocab["words"]["connected"] == "linked"
    assert "frozen" in vocab["tags"] and "companion" in vocab["agents"]
    assert "hasTag" in vocab["allowed"] and "if" not in vocab["words"]


def test_the_gold_examples_and_the_live_components_are_clean():
    files = [os.path.join(ROOT, "Examples", n) for n in ("Taxi.htn", "Game.htn", "TrunkThumper.htn", "Combos.htn",
                                                         "CombosLevel.htn", "CrissCross.htn")]
    game = (glob.glob(os.path.join(ROOT, "components", "**", "src.htn"), recursive=True)
            + glob.glob(os.path.join(ROOT, "levels", "*", "level.htn")))
    for path in files + game:
        source = open(path, encoding="utf-8").read()
        found = _style(source, game=True if path in game else None)
        assert found == [], f"{os.path.relpath(path, ROOT)}: {found[:3]}"
