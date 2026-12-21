"""Tests for the world component."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../src/Python")))

from htn_test_framework import HtnTestSuite  # noqa: E402

AREA = ["location(yard)", "location(cave)", "companion(ann)", "companion(bob)", "at(ann, cave)", "at(bob, yard)",
        "enemy(brute)", "at(brute, cave)", "attackTrigger(brute, stomp, melee)", "hasTag(brute, windingUp)"]
SHIELD = ["location(yard)", "location(hall)", "companion(ann)", "companion(bob)", "at(ann, hall)", "at(bob, hall)",
          "enemy(guard)", "at(guard, hall)", "tagStatus(electrified, stunned, 1)"]
LANDS = "opChangeState(brute, windingUp, recovering)"


class WorldTest(HtnTestSuite):
    """Test suite for the world rules."""

    def setup(self):
        self.load_component("rules/world")

    def test_being_close_sets_off_the_attack(self):
        self.set_state([f for f in AREA if "windingUp" not in f and f != "at(ann, cave)"] + ["at(ann, yard)", "hasTag(brute, waiting)"])
        self.assert_plan_set("triggerAttack(ann, brute, stomp, melee).",
                             ["opMoveTo(ann, yard, cave), opChangeState(brute, waiting, windingUp)"])

    def test_escape_on_foot(self):
        self.set_state(AREA + ["reachable(cave, yard, all)"])
        self.assert_plan_set("escapeAttack(ann, stomp).", [f"opMoveTo(ann, cave, yard), {LANDS}"])

    def test_escape_with_a_leap(self):
        for skill, op in (("dash", "opDashTo"), ("teleport", "opTeleportTo")):
            self.setup()
            self.set_state(AREA + [f"reachable(cave, yard, {skill})", "hasSkill(ann, leapSkill)", f"skillHasTag(leapSkill, {skill})"])
            self.assert_plan_set("escapeAttack(ann, stomp).", [f"{op}(ann, cave, yard), {LANDS}"])

    def test_escape_pulled_by_the_partner(self):
        self.set_state(AREA + ["linked(cave, yard)", "hasSkill(bob, ropeSkill)", "skillHasTag(ropeSkill, pull)"])
        self.assert_plan_set("escapeAttack(ann, stomp).",
                             [f"opUseSkill(bob, ropeSkill, ann), opPull(bob, ann, cave, yard), {LANDS}"])

    def test_no_way_out(self):
        self.set_state(AREA)
        self.assert_no_plan("escapeAttack(ann, stomp).")

    def test_hit_only_in_that_state(self):
        self.set_state(AREA)
        self.assert_no_plan("attackWhile(ann, brute, recovering).")
        self.assert_plan_set("attackWhile(ann, brute, windingUp).", ["opStayInLocation(ann), opAttack(ann, brute)"])

    def test_a_push_and_a_pull_break_a_shield(self):
        for effect in ("push", "pull"):
            self.setup()
            self.set_state(SHIELD + ["hasTag(guard, shielded)", "hasSkill(ann, xSkill)", f"skillHasTag(xSkill, {effect})"])
            self.assert_plan_set("breakShield(ann, guard).",
                                 ["opStayInLocation(ann), opUseSkill(ann, xSkill, guard), opChangeState(guard, shielded, protected)"])

    def test_a_stun_does_not_break_a_shield(self):
        self.set_state(SHIELD + ["hasTag(guard, shielded)", "hasSkill(ann, xSkill)", "skillAppliesTag(xSkill, electrified)"])
        self.assert_no_plan("breakShield(ann, guard).")

    def test_one_delay_does_not_hold_it_back(self):
        """The partner's stun alone, or the breaker's push alone."""
        self.set_state(SHIELD + ["hasTag(guard, protected)", "hasSkill(bob, xSkill)", "skillAppliesTag(xSkill, electrified)"])
        self.assert_no_plan("holdBack(ann, bob, guard).")
        self.assert_no_plan("holdBack(bob, ann, guard).")

    def test_a_pull_delays_when_home_is_far(self):
        world = SHIELD + ["hasTag(guard, protected)", "hasSkill(ann, xSkill)", "skillHasTag(xSkill, pull)",
                          "hasSkill(bob, ySkill)", "skillHasTag(ySkill, push)"]
        self.set_state(world + ["home(guard, yard)", "moveCost(hall, yard, 2)"])
        self.assert_no_plan("holdBack(ann, bob, guard).")
        self.setup()
        self.set_state(world + ["home(guard, yard)", "moveCost(hall, yard, 3)"])
        self.assert_plan_set("holdBack(ann, bob, guard).", [
            "opStayInLocation(bob), opUseSkill(bob, ySkill, guard), opStayInLocation(ann), opUseSkill(ann, xSkill, guard), opChangeState(guard, protected, exposed)"])

    def test_a_body_blocks_a_narrow_way_home(self):
        """The partner pulls another enemy onto the one cell that leads home."""
        world = SHIELD + ["hasTag(guard, protected)", "home(guard, yard)", "location(cave)", "linked(cave, hall)",
                          "enemy(brute)", "at(brute, cave)", "hasSkill(bob, ropeSkill)", "skillHasTag(ropeSkill, pull)"]
        self.set_state(world)
        self.assert_no_plan("holdBack(ann, bob, guard).")
        self.setup()
        self.set_state(world + ["narrow(yard)", "hasTag(brute, dead)"])
        self.assert_no_plan("holdBack(ann, bob, guard).")
        self.setup()
        self.set_state(world + ["narrow(yard)"])
        self.assert_plan_set("holdBack(ann, bob, guard).", [
            "opStayInLocation(bob), opUseSkill(bob, ropeSkill, brute), opPull(bob, brute, cave, hall), opChangeState(guard, protected, exposed)"])


def run_tests():
    """Run all tests in this file."""
    suite = WorldTest()
    for method_name in dir(suite):
        if method_name.startswith("test_"):
            suite.setup()
            try:
                getattr(suite, method_name)()
            except Exception as e:
                suite._record(False, method_name, f"{type(e).__name__}: {e}")
    print(suite.summary())
    return suite.all_passed()


if __name__ == "__main__":
    sys.exit(0 if run_tests() else 1)
