"""Tests for cur5_01_ogre: the ogre is only hurt while it recovers.

The tables are what the real game gave: companions-loop's room cur5_01_ogre, every pair of skills searched in
both orders (docs/authoring/curriculum/5-rules-first.md). The planner must say the same."""

import json
import os
import re
import sys
from itertools import permutations

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, os.path.join(ROOT, "src", "Python"))

from htn_test_framework import HtnTestSuite  # noqa: E402
from indhtnpy import findAllPlansResultToPrologStringList  # noqa: E402

GOAL = "defeat(ogre)."
POOL = ("dash", "teleport", "spark", "hook", "frost")
WINS = {frozenset(p.split("+")) for p in (
    "dash+hook", "teleport+hook", "spark+hook", "hook+frost", "teleport+spark")}
# (an effect taken away, a pair, does it still win in the game)
EFFECTS = [
    ("skillHasTag(teleportSkill, teleport)", "teleport+spark", False),
    ("skillAppliesTag(teleportSkill, electrified)", "teleport+spark", False),
    ("skillAppliesTag(sparkSkill, electrified)", "teleport+spark", False),
    ("skillHasTag(sparkSkill, push)", "teleport+spark", True),
    ("skillHasTag(hookSkill, pull)", "hook+dash", False),
    ("skillHasTag(hookSkill, pull)", "hook+frost", False),
    ("skillHasTag(hookSkill, takesAggro)", "hook+dash", True),
    ("skillHasTag(hookSkill, takesAggro)", "hook+teleport", True),
    ("skillHasTag(hookSkill, takesAggro)", "hook+spark", True),
    ("skillHasTag(hookSkill, takesAggro)", "hook+frost", True),
    ("skillHasTag(dashSkill, dash)", "hook+dash", True),
    ("skillHasTag(dashSkill, push)", "hook+dash", True),
    ("skillHasTag(teleportSkill, teleport)", "hook+teleport", True),
    ("skillAppliesTag(teleportSkill, electrified)", "hook+teleport", True),
    ("skillHasTag(sparkSkill, push)", "hook+spark", True),
    ("skillAppliesTag(sparkSkill, electrified)", "hook+spark", True),
    ("skillAppliesTag(frostSkill, chilled)", "hook+frost", True),
    ("skillAppliesTag(frostSkill, cannotMove)", "hook+frost", True),
]


class Cur5OgreTest(HtnTestSuite):
    """Test suite for the cur5_01_ogre level."""

    def setup(self):
        self.load_component("rules/enemy_states")

    def _plans(self, ann, bob, without=()):
        with open(os.path.join(ROOT, "levels", "cur5_01_ogre", "level.htn"), encoding="utf-8") as f:
            level = re.sub(r"(?m)^hasSkill\(.*\n", "", f.read())
        for fact in without:
            assert fact + "." in level, fact
            level = level.replace(fact + ".", "")
        level += "".join(f"hasSkill({who}, {s}Skill).\n" for who, s in (("ann", ann), ("bob", bob)) if s)
        self.load_component("rules/enemy_states")
        error = self._planner.HtnCompileCustomVariables(level)
        assert error is None, error
        error, result = self._planner.FindAllPlansCustomVariables(GOAL)
        assert error is None, error
        found = json.loads(result)
        if not found or (isinstance(found[0], dict) and "false" in found[0]):
            return []
        return findAllPlansResultToPrologStringList(result)

    def test_example_1_every_pair_of_skills_as_in_play(self):
        """A pair has a plan exactly when it wins in the game."""
        for ann, bob in permutations(POOL, 2):
            plans = self._plans(ann, bob)
            assert bool(plans) == (frozenset((ann, bob)) in WINS), f"{ann}+{bob}: {len(plans)} plans"
            assert len(plans) == len(set(plans)), f"{ann}+{bob}: the same plan twice"

    def test_example_2_one_companion_alone_has_no_plan(self):
        """With the partner gone, no skill wins."""
        for s in POOL:
            assert not self._plans(s, None, ["companion(bob)"]), s
            assert not self._plans(None, s, ["companion(ann)"]), s

    def test_removing_one_effect_as_in_play(self):
        """Without one effect of a skill, a pair wins or loses as it does in the game."""
        for fact, pair, wins in EFFECTS:
            for ann, bob in permutations(pair.split("+")):
                assert bool(self._plans(ann, bob, [fact])) == wins, f"{ann}+{bob} without {fact}"


def run_tests():
    """Run all tests in this file."""
    suite = Cur5OgreTest()
    for method_name in dir(suite):
        if method_name.startswith("test_"):
            suite.setup()
            try:
                getattr(suite, method_name)()
                suite._record(True, method_name)
            except Exception as e:
                suite._record(False, method_name, f"{type(e).__name__}: {e}")
    print(suite.summary())
    return suite.all_passed()


if __name__ == "__main__":
    sys.exit(0 if run_tests() else 1)
