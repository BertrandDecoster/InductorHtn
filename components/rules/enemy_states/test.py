"""Tests for the enemy_states component."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../src/Python")))

from htn_test_framework import HtnTestSuite  # noqa: E402

# Another enemy with the same state facts, in another place: the strategies are not the ogre's or the keeper's
WORLD = ["location(camp)", "location(cave)", "linked(camp, cave)", "linked(cave, camp)", "reachable(cave, camp, all)",
         "companion(ann)", "companion(bob)", "at(ann, camp)", "at(bob, camp)", "enemy(brute)", "at(brute, cave)"]
BAIT = ["hasTag(brute, waiting)", "attackTrigger(brute, stomp, melee)", "hurtWhen(brute, recovering)"]
ROPE = ["hasSkill(bob, ropeSkill)", "skillHasTag(ropeSkill, pull)"]


class EnemyStatesTest(HtnTestSuite):
    """Test suite for the strategies."""

    def setup(self):
        self.load_component("rules/enemy_states")

    def test_bait_and_pull_out(self):
        self.set_state(WORLD + ["narrow(cave)"] + BAIT + ROPE)
        self.assert_plan_set("defeat(brute).", [
            f"opMoveTo({a}, camp, cave), opChangeState(brute, waiting, windingUp), opMoveTo({a}, cave, camp), "
            "opChangeState(brute, windingUp, recovering), opUseSkill(bob, ropeSkill, brute), opPull(bob, brute, cave, camp), "
            f"opStayInLocation({a}), opAttack({a}, brute), opStayInLocation({b}), opAttack({b}, brute), opApplyTag(dead, brute)"
            for a, b in (("ann", "bob"), ("bob", "ann"))])

    def test_bait_when_it_is_already_out(self):
        """In the open, both can hit it: no skill is needed."""
        self.set_state(WORLD + BAIT)
        self.assert_plan_set("defeat(brute).", [
            f"opMoveTo({a}, camp, cave), opChangeState(brute, waiting, windingUp), opMoveTo({a}, cave, camp), "
            f"opChangeState(brute, windingUp, recovering), opMoveTo({a}, camp, cave), opAttack({a}, brute), "
            f"opMoveTo({b}, camp, cave), opAttack({b}, brute), opApplyTag(dead, brute)"
            for a, b in (("ann", "bob"), ("bob", "ann"))])

    def test_bait_without_a_way_to_keep_it_open(self):
        self.set_state(WORLD + ["narrow(cave)"] + BAIT)
        self.assert_no_plan("defeat(brute).")

    def test_bait_needs_an_enemy_hurt_while_it_recovers(self):
        self.set_state(WORLD + BAIT[:2] + ROPE)
        self.assert_no_plan("defeat(brute).")

    def test_open_shield(self):
        self.set_state(WORLD + ROPE + ["hurtWhen(brute, exposed)", "hasTag(brute, shielded)",
                                       "hasSkill(ann, coldSkill)", "skillAppliesTag(coldSkill, cannotMove)"])
        self.assert_plan_set("defeat(brute).", [
            "opMoveTo(bob, camp, cave), opUseSkill(bob, ropeSkill, brute), opChangeState(brute, shielded, protected), opMoveTo(ann, camp, cave), "
            "opUseSkill(ann, coldSkill, brute), opApplyTag(cannotMove, brute), opChangeState(brute, protected, exposed), opStayInLocation(bob), opAttack(bob, brute), "
            "opStayInLocation(ann), opAttack(ann, brute), opApplyTag(dead, brute)"])


def run_tests():
    """Run all tests in this file."""
    suite = EnemyStatesTest()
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
