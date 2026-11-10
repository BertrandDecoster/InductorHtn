"""Tests for the three_paths level: its plans. What the game guarantees for each rule is checked
in the real game (companions-loop, tests/integration/ThreePathsTest.cpp), not here."""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../src/Python")))

from htn_test_framework import HtnTestSuite  # noqa: E402
from indhtnpy import HtnPlanner, findAllPlansResultToPrologStringList  # noqa: E402

LEVEL = os.path.join(HERE, "level.htn")

# The kit in the file: the player rams, the partner chills.
PLAN = (
    # the caster holds the chill
    "opSkillAlreadyHeld(partner, frostSkill), "
    # the way to the lake: the golem notices the player, follows it to the camp, and is rooted there
    "opMoveTo(player, camp, causeway), opAggro(golem, player), opTargetAlreadyAggroed(golem, player), "
    "opMoveTo(player, causeway, camp), opAggroMoveTo(golem, causeway, camp), "
    "opSkillAlreadyHeld(player, ramSkill), opStayInLocation(player), "
    "opSkillAlreadyHeld(partner, frostSkill), opStayInLocation(partner), opSynchronize(player, partner), "
    "opUseSkill(player, ramSkill, golem), opApplyTag(stunned, golem), opTargetAlreadyAggroed(golem, player), "
    "opUseSkill(partner, frostSkill, golem), opApplyTag(rooted, golem), "
    "opMoveTo(player, camp, causeway), opMoveTo(player, causeway, lake), "
    # the ogre notices the player and follows it into the lake
    "opMoveTo(player, lake, causeway), opMoveTo(player, causeway, camp), opMoveTo(player, camp, arena), "
    "opAggro(ogre, player), opTargetAlreadyAggroed(ogre, player), "
    "opMoveTo(player, arena, camp), opAggroMoveTo(ogre, arena, camp), "
    "opMoveTo(player, camp, causeway), opAggroMoveTo(ogre, camp, causeway), "
    "opMoveTo(player, causeway, lake), opAggroMoveTo(ogre, causeway, lake), "
    # the player dashes out as the chill lands on the lake: the ogre is downed
    "opMoveTo(partner, camp, causeway), opStayInLocation(partner), opSynchronize(player, partner), "
    "opDashTo(player, lake, causeway), opUseSkillOnLocation(partner, frostSkill, lake), opApplyTag(downed, ogre), "
    # both take it down
    "opMoveTo(player, causeway, lake), opMoveTo(partner, causeway, lake), opTakeDown(player, partner, ogre)")

# Each kit, both ways round: (player's skill, partner's skill) -> what its one plan must contain.
KITS = {
    ("ramSkill", "frostSkill"): ["opAggroMoveTo(golem, causeway, camp)", "opApplyTag(rooted, golem)",
                                 "opDashTo(player, lake, causeway)",
                                 "opUseSkillOnLocation(partner, frostSkill, lake)",
                                 "opTakeDown(player, partner, ogre)"],
    ("frostSkill", "ramSkill"): ["opAggroMoveTo(golem, causeway, camp)", "opApplyTag(rooted, golem)",
                                 "opDashTo(partner, lake, causeway)",
                                 "opUseSkillOnLocation(player, frostSkill, lake)",
                                 "opTakeDown(partner, player, ogre)"],
    ("ramSkill", "sparkSkill"): ["opSynchronizeOnPlates(player, partner, dashPlate, blinkPlate)", "opUnlock(cage)",
                                 "opAggro(spirit, player)", "opAggroMoveTo(spirit, camp, arena)",
                                 "opDashTo(player, arena, camp)",
                                 "opUseSkillOnLocation(partner, sparkSkill, arena)",
                                 "opTakeDown(player, partner, ogre)"],
    ("sparkSkill", "ramSkill"): ["opSynchronizeOnPlates(partner, player, dashPlate, blinkPlate)", "opUnlock(cage)",
                                 "opAggro(spirit, partner)", "opAggroMoveTo(spirit, camp, arena)",
                                 "opDashTo(partner, arena, camp)",
                                 "opUseSkillOnLocation(player, sparkSkill, arena)",
                                 "opTakeDown(partner, player, ogre)"],
    ("sparkSkill", "frostSkill"): ["opUnlock(forgeDoor)", "opSwapSkill(partner, frostSkill, fireballSkill)",
                                   "opTeleportTo(player, oilPit, arena)",
                                   "opUseSkillOnLocation(partner, fireballSkill, oilPit)",
                                   "opTakeDown(player, partner, ogre)"],
    ("frostSkill", "sparkSkill"): ["opUnlock(forgeDoor)", "opSwapSkill(player, frostSkill, fireballSkill)",
                                   "opTeleportTo(partner, oilPit, arena)",
                                   "opUseSkillOnLocation(player, fireballSkill, oilPit)",
                                   "opTakeDown(partner, player, ogre)"],
}


def source_for(kit, extra=""):
    """The level with another kit (the two hasSkill facts replaced), and more facts if asked."""
    with open(LEVEL, "r", encoding="utf-8") as f:
        text = f.read()
    assert "hasSkill(player, ramSkill)." in text and "hasSkill(partner, frostSkill)." in text
    return (text.replace("hasSkill(player, ramSkill).", f"hasSkill(player, {kit[0]}).")
                .replace("hasSkill(partner, frostSkill).", f"hasSkill(partner, {kit[1]}).")) + extra


def operators(plan):
    """A plan's operators, each as text."""
    return re.findall(r"\w+\((?:[^()]|\([^()]*\))*\)", plan)


def planner_for(kit, extra=""):
    planner = HtnPlanner(False)
    error = planner.HtnCompileCustomVariables(source_for(kit, extra))
    assert error is None, f"compile error: {error}"
    return planner


def plans_for(kit, goal="defeat(ogre).", extra="", planner=None):
    """Every plan of the goal with this kit, each as its list of operators."""
    planner = planner or planner_for(kit, extra)
    error, result = planner.FindAllPlansCustomVariables(goal)
    if error is not None:
        return []
    solutions = json.loads(result)
    if not solutions or (isinstance(solutions[0], dict) and "false" in solutions[0]):
        return []
    return [operators(p) for p in findAllPlansResultToPrologStringList(result)]


RAM_FROST = ("ramSkill", "frostSkill")
RAM_SPARK = ("ramSkill", "sparkSkill")
SPARK_FROST = ("sparkSkill", "frostSkill")


class ThreePathsTest(HtnTestSuite):
    """The plans of level.htn (design.md, "Expected plans")."""

    def setup(self):
        self.load_file(LEVEL)

    # =========================================================================
    # The plans
    # =========================================================================

    def test_plan_1_the_kit_in_the_file_has_one_plan(self):
        """Ram and frost: lure the golem out and root it, lure the ogre into the lake, dash out
        as the frost lands, take it down together."""
        self.assert_plan_set("defeat(ogre).", [PLAN])

    def test_plan_2_every_kit_has_one_plan_through_its_own_path(self):
        for kit, expected in KITS.items():
            plans = plans_for(kit)
            assert len(plans) == 1, f"{kit}: {len(plans)} plans, expected 1"
            for op in expected:
                assert op in plans[0], f"{kit}: no {op} in {plans[0]}"
            assert plans[0][-1].startswith("opTakeDown("), plans[0]

    def test_plan_3_every_plan_has_two_synchronized_steps_and_a_take_down(self):
        """One on the path, one on the boss (the leap and the cast), then the take-down by both."""
        for kit in KITS:
            ops = plans_for(kit)[0]
            syncs = [op for op in ops if op.startswith("opSynchronize")]
            assert len(syncs) == 2, f"{kit}: {syncs}"
            assert len([op for op in ops if op.startswith("opTakeDown(")]) == 1, f"{kit}: {ops}"

    def test_plan_4_a_kit_cannot_open_another_kit_s_path(self):
        self.assert_no_plan("unlockDoor(cage).", "ram + frost: the frost holder reaches no ledge")
        self.assert_no_plan("unlockDoor(forgeDoor).", "ram + frost: nothing electrifies")
        for kit, goal in ((RAM_SPARK, "stunAndChill(golem)."), (RAM_SPARK, "unlockDoor(forgeDoor)."),
                          (RAM_SPARK, "reachLocation(player, lake)."),
                          (SPARK_FROST, "stunAndChill(golem)."), (SPARK_FROST, "unlockDoor(cage)."),
                          (SPARK_FROST, "reachLocation(player, lake).")):
            assert plans_for(kit, goal) == [], f"{kit}: {goal} has a plan"

    def test_plan_5_the_ogre_cannot_be_rooted(self):
        self.assert_no_plan("stunAndChill(ogre).", "the ogre is immune to the stun")

    # =========================================================================
    # A combo downs; both take down
    # =========================================================================

    def test_down_1_a_combo_downs_and_only_the_take_down_kills(self):
        for kit in KITS:
            ops = plans_for(kit)[0]
            assert "opApplyTag(dead, ogre)" not in ops, f"{kit}: a combo killed"
            downed = ops.index("opApplyTag(downed, ogre)")
            taken = next(i for i, op in enumerate(ops) if op.startswith("opTakeDown("))
            assert downed < taken, f"{kit}: {ops}"

    def test_down_2_after_the_plan_the_ogre_is_dead_and_no_longer_downed(self):
        self.assert_state_after("defeat(ogre).", has=["hasTag(ogre,dead)"], not_has=["hasTag(ogre,downed)"])

    def test_down_3_an_enemy_that_is_not_downed_cannot_be_taken_down(self):
        self.assert_no_plan("takeDown(player, partner, ogre).", "the ogre stands")
        self.assert_no_plan("takeDown(player, partner, golem).", "nothing downs the golem")

    def test_down_5_one_companion_never_takes_down_alone(self):
        downed = "\nhasTag(ogre, downed)."
        assert plans_for(RAM_FROST, "takeDown(player, player, ogre).", extra=downed) == []
        assert plans_for(RAM_FROST, "takeDown(partner, partner, ogre).", extra=downed) == []

    def test_down_4_a_downed_enemy_is_taken_down_by_both(self):
        plans = plans_for(RAM_FROST, "takeDown(player, partner, ogre).", extra="\nhasTag(ogre, downed).")
        assert plans == [["opMoveTo(player, camp, arena)", "opMoveTo(partner, camp, arena)",
                          "opTakeDown(player, partner, ogre)"]], plans

    # =========================================================================
    # Aggro: the first companion noticed, kept; taken only with a skill
    # =========================================================================

    def test_aggro_1_an_enemy_on_patrol_takes_aggro_on_the_first_companion_it_notices(self):
        assert plans_for(RAM_FROST, "getAggro(golem, partner).") == [
            ["opMoveTo(partner, camp, causeway)", "opAggro(golem, partner)", "opTargetAlreadyAggroed(golem, partner)"]]
        # already standing with it (it came home while the companion waited there): noticed all the same
        source = source_for(RAM_FROST, "\nat(partner, causeway).").replace(
            "at(player, camp). at(partner, camp).", "at(player, camp).")
        planner = HtnPlanner(False)
        assert planner.HtnCompileCustomVariables(source) is None
        assert plans_for(None, "getAggro(golem, partner).", planner=planner) == [
            ["opStayInLocation(partner)", "opAggro(golem, partner)"]]
        # walking through is enough: nobody asked for the ogre's aggro
        ops = plans_for(RAM_FROST, "reachLocation(partner, oilPit).")[0]
        assert ops == ["opMoveTo(partner, camp, arena)", "opAggro(ogre, partner)",
                       "opMoveTo(partner, arena, oilPit)", "opAggroMoveTo(ogre, arena, oilPit)"], ops

    def test_aggro_2_taking_aggro_from_another_companion_needs_a_skill_that_does(self):
        noticed_partner = "\nhasAggro(ogre, partner)."
        # the ram takes aggro: the player walks up and uses it
        plans = plans_for(RAM_FROST, "getAggro(ogre, player).", extra=noticed_partner)
        assert plans == [["opSkillAlreadyHeld(player, ramSkill)", "opMoveTo(player, camp, arena)",
                          "opUseSkill(player, ramSkill, ogre)", "opRemoveAggro(ogre, partner)",
                          "opAggro(ogre, player)"]], plans
        # the frost does not
        assert plans_for(("frostSkill", "ramSkill"), "getAggro(ogre, player).", extra=noticed_partner) == []

    def test_aggro_3_the_ram_takes_aggro_whatever_it_is_used_for(self):
        """One use, every effect: the stun of stunAndChill also puts the golem after the ram holder."""
        noticed_partner = "\nhasAggro(golem, partner)."
        ops = plans_for(RAM_FROST, "stunAndChill(golem).", extra=noticed_partner)[0]
        assert "opRemoveAggro(golem, partner)" in ops and "opAggro(golem, player)" in ops, ops

    def test_aggro_4_an_enemy_that_cannot_reach_its_target_gives_up_and_goes_home(self):
        """The ogre is after the player, who dashes onto a ledge: the ogre walks back to the arena."""
        extra = "\nhasAggro(ogre, player). at(ogre, gallery). at(player, gallery)."
        source = source_for(RAM_SPARK, extra).replace("at(player, camp). at(partner, camp).", "at(partner, camp).") \
                                             .replace("at(ogre, arena). at(golem, causeway).", "at(golem, causeway).")
        planner = HtnPlanner(False)
        assert planner.HtnCompileCustomVariables(source) is None
        plans = plans_for(None, "reachLocation(player, ledgeDash).", planner=planner)
        assert plans == [["opDashTo(player, gallery, ledgeDash)", "opRemoveAggro(ogre, player)",
                          "opMoveTo(ogre, gallery, arena)"]], plans

    # =========================================================================
    # An enemy that bars the way
    # =========================================================================

    def test_bars_1_the_golem_is_lured_out_and_rooted_away_from_its_post(self):
        ops = plans_for(RAM_FROST, "reachLocation(player, lake).")[0]
        lured = ops.index("opAggroMoveTo(golem, causeway, camp)")
        rooted = ops.index("opApplyTag(rooted, golem)")
        assert lured < rooted < ops.index("opMoveTo(player, causeway, lake)"), ops

    def test_bars_2_rooted_at_its_post_it_bars_the_way_for_good(self):
        """A body always blocks: a rooted golem is never walked through."""
        assert plans_for(RAM_FROST, "reachLocation(player, lake).", extra="\nhasTag(golem, rooted).") == []

    def test_bars_3_rooted_elsewhere_the_way_is_open(self):
        source = source_for(RAM_FROST, "\nhasTag(golem, rooted). at(golem, camp).") \
            .replace("at(ogre, arena). at(golem, causeway).", "at(ogre, arena).")
        planner = HtnPlanner(False)
        assert planner.HtnCompileCustomVariables(source) is None
        plans = plans_for(None, "reachLocation(partner, lake).", planner=planner)
        assert plans == [["opMoveTo(partner, camp, causeway)", "opMoveTo(partner, causeway, lake)"]], plans

    # =========================================================================
    # Skills
    # =========================================================================

    def test_skill_1_a_skill_is_taken_only_from_the_object_that_grants_it(self):
        """The brazier gives the fireball; a lock gives nothing, and nothing gives the spark."""
        at_forge = "\nat(probe, forge). companion(probe). hasSkill(probe, frostSkill)."
        at_locks = "\nat(probe, lockHall). companion(probe). hasSkill(probe, frostSkill)."
        assert plans_for(SPARK_FROST, "getSkillFrom(probe, brazier, fireballSkill).", extra=at_forge) == [
            ["opSwapSkill(probe, frostSkill, fireballSkill)"]]
        assert plans_for(SPARK_FROST, "getSkillFrom(probe, brazier, sparkSkill).", extra=at_forge) == []
        assert plans_for(SPARK_FROST, "getSkillFrom(probe, frostLock, fireballSkill).", extra=at_locks) == []

    def test_skill_2_rooting_twice_is_not_an_error(self):
        """stunAndChill on an enemy that is already rooted plans (the tags are already there)."""
        plans = plans_for(RAM_FROST, "stunAndChill(golem).", extra="\nhasTag(golem, stunned). hasTag(golem, rooted).")
        assert len(plans) == 1 and "opTagAlreadyOnTarget(rooted, golem)" in plans[0], plans

    def test_skill_3_the_lurer_needs_a_leap(self):
        """With the ogre after the frost holder and no skill that takes aggro, there is no plan:
        the frost holder cannot leap clear of its partner's combo."""
        assert plans_for(SPARK_FROST, extra="\nhasAggro(ogre, partner).") == []
        # with the ram in the kit, the ram holder takes the aggro and lures
        ops = plans_for(RAM_FROST, extra="\nhasAggro(ogre, partner).")[0]
        assert "opRemoveAggro(ogre, partner)" in ops and "opDashTo(player, lake, causeway)" in ops, ops


def run_tests():
    """Run all tests in this file."""
    suite = ThreePathsTest()
    suite.setup()

    for method_name in sorted(dir(suite)):
        if method_name.startswith("test_"):
            suite.setup()
            method = getattr(suite, method_name)
            try:
                before = len(suite.results)
                method()
                if len(suite.results) == before:
                    suite._record(True, method_name)
            except AssertionError as e:
                suite._record(False, method_name, str(e))
            except Exception as e:
                suite._record(False, method_name, f"Error: {type(e).__name__}: {e}")

    print(suite.summary())
    return suite.all_passed()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
