"""Tests for the three_paths level: the plans, and the contract with the game (fsm.py)."""

import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../src/Python")))
sys.path.insert(0, HERE)

import fsm  # noqa: E402
from htn_test_framework import HtnTestSuite  # noqa: E402
from indhtnpy import HtnPlanner, findAllPlansResultToPrologStringList  # noqa: E402

LEVEL = os.path.join(HERE, "level.htn")

# The kit in the file: the player rams, the partner chills.
PLAN = ("opSkillAlreadyHeld(partner, frostSkill), opMoveTo(player, camp, arena), opAggro(ogre, player), "
        "opMoveTo(player, arena, causeway), opAggroMoveTo(ogre, arena, causeway), "
        "opSkillAlreadyHeld(player, ramSkill), opStayInLocation(player), opSkillAlreadyHeld(partner, frostSkill), "
        "opMoveTo(partner, camp, arena), opMoveTo(partner, arena, causeway), opSynchronize(player, partner), "
        "opUseSkill(player, ramSkill, golem), opApplyTag(stunned, golem), "
        "opUseSkill(partner, frostSkill, golem), opApplyTag(rooted, golem), "
        "opMoveTo(player, causeway, lake), opAggroMoveTo(ogre, causeway, lake), opStayInLocation(partner), "
        "opSynchronize(player, partner), opDashTo(player, lake, causeway), "
        "opUseSkillOnLocation(partner, frostSkill, lake), opApplyTag(dead, ogre)")

# Each kit, both ways round: (player's skill, partner's skill) -> what its one plan must contain.
KITS = {
    ("ramSkill", "frostSkill"): ["opApplyTag(rooted, golem)", "opDashTo(player, lake, causeway)",
                                 "opUseSkillOnLocation(partner, frostSkill, lake)"],
    ("frostSkill", "ramSkill"): ["opApplyTag(rooted, golem)", "opDashTo(partner, lake, causeway)",
                                 "opUseSkillOnLocation(player, frostSkill, lake)"],
    ("ramSkill", "sparkSkill"): ["opSynchronizeOnPlates(player, partner, dashPlate, blinkPlate)", "opUnlock(cage)",
                                 "opAggro(spirit, player)", "opDashTo(player, arena, camp)",
                                 "opUseSkillOnLocation(partner, sparkSkill, arena)"],
    ("sparkSkill", "ramSkill"): ["opSynchronizeOnPlates(partner, player, dashPlate, blinkPlate)", "opUnlock(cage)",
                                 "opAggro(spirit, partner)", "opDashTo(partner, arena, camp)",
                                 "opUseSkillOnLocation(player, sparkSkill, arena)"],
    ("sparkSkill", "frostSkill"): ["opUnlock(forgeDoor)", "opSwapSkill(partner, frostSkill, fireballSkill)",
                                   "opTeleportTo(player, oilPit, arena)",
                                   "opUseSkillOnLocation(partner, fireballSkill, oilPit)"],
    ("frostSkill", "sparkSkill"): ["opUnlock(forgeDoor)", "opSwapSkill(player, frostSkill, fireballSkill)",
                                   "opTeleportTo(partner, oilPit, arena)",
                                   "opUseSkillOnLocation(player, fireballSkill, oilPit)"],
}
# The operator that ends each kit's path, and the one way each kit can win in the game:
# (doors opened, enemies rooted, the combo that lands last).
PATH_DONE = {"frostSkill+ramSkill": "opApplyTag(rooted, golem)", "ramSkill+sparkSkill": "opUnlock(cage)",
             "frostSkill+sparkSkill": "opSwapSkill("}
ONLY_WAY = {
    ("ramSkill", "frostSkill"): ((), ("golem",), "combo wet+chilled lake", ("castAt", "dash")),
    ("ramSkill", "sparkSkill"): (("cage",), (), "combo wet+electrified ", ("castAt", "dash")),
    ("sparkSkill", "frostSkill"): (("forgeDoor",), (), "combo oil+burning oilPit", ("castAt", "teleport")),
}


def source_for(kit):
    """The level with another kit: the two hasSkill facts replaced."""
    with open(LEVEL, "r", encoding="utf-8") as f:
        text = f.read()
    assert "hasSkill(player, ramSkill)." in text and "hasSkill(partner, frostSkill)." in text
    return (text.replace("hasSkill(player, ramSkill).", f"hasSkill(player, {kit[0]}).")
                .replace("hasSkill(partner, frostSkill).", f"hasSkill(partner, {kit[1]})."))


def planner_for(kit):
    planner = HtnPlanner(False)
    error = planner.HtnCompileCustomVariables(source_for(kit))
    assert error is None, f"compile error: {error}"
    return planner


def plans_for(kit, goal="defeat(ogre).", planner=None):
    """Every plan of the goal with this kit, each as its list of operators."""
    planner = planner or planner_for(kit)
    error, result = planner.FindAllPlansCustomVariables(goal)
    assert error is None, f"planning error: {error}"
    solutions = json.loads(result)
    if not solutions or (isinstance(solutions[0], dict) and "false" in solutions[0]):
        return []
    return [fsm.operators(p) for p in findAllPlansResultToPrologStringList(result)]


def game_for(kit):
    return fsm.Game(fsm.World(kit={"player": kit[0], "partner": kit[1]}))


def play(game, *turns):
    """Play the turns (dicts of companion -> action); every action must be legal."""
    events = []
    for actions in turns:
        now = game.step(actions)
        assert not [e for e in now if e.startswith("refused")], f"refused: {now}"
        events += now
    return events


def at_the_boss_step(kit):
    """The game just before the plan's last synchronized step, everyone rested; and the lurer,
    the caster, the pool, and the way out the plan uses."""
    ops = plans_for(kit)[0]
    last = max(i for i, op in enumerate(ops) if op.startswith("opSynchronize("))
    game = fsm.replay(ops[:last], game_for(kit))
    play(game, {}, {}, {}, {})
    leap = fsm._term(ops[last + 1])
    return game, leap[1][0], fsm._term(ops[last + 2])[1][0], leap[1][1], leap[1][2], leap[0]


class ThreePathsTest(HtnTestSuite):
    """The plans of level.htn, and that the game of fsm.py always obeys its rules."""

    def setup(self):
        self.load_file(LEVEL)

    # =========================================================================
    # The plans (design.md, "Expected plans")
    # =========================================================================

    def test_plan_1_the_kit_in_the_file_has_one_plan(self):
        """Ram and frost: root the golem, lure the ogre into the lake, dash out as the frost lands."""
        self.assert_plan_set("defeat(ogre).", [PLAN])

    def test_plan_2_every_kit_has_one_plan_through_its_own_path(self):
        for kit, expected in KITS.items():
            plans = plans_for(kit)
            assert len(plans) == 1, f"{kit}: {len(plans)} plans, expected 1"
            for op in expected:
                assert op in plans[0], f"{kit}: no {op} in {plans[0]}"
            assert plans[0][-1].startswith(("opApplyTag(dead, ogre)", "opRemoveLocationTag", "opAggroMoveTo(spirit")), plans[0]

    def test_plan_3_every_plan_has_two_synchronized_steps(self):
        """One on the path, one on the boss."""
        for kit in KITS:
            ops = plans_for(kit)[0]
            syncs = [op for op in ops if op.startswith("opSynchronize")]
            assert len(syncs) == 2, f"{kit}: {syncs}"

    def test_plan_4_a_kit_cannot_open_another_kit_s_path(self):
        self.assert_no_plan("unlockDoor(cage).", "ram + frost: the frost holder reaches no ledge")
        self.assert_no_plan("unlockDoor(forgeDoor).", "ram + frost: nothing electrifies")
        for kit, goal in ((("ramSkill", "sparkSkill"), "stunAndChill(golem)."),
                          (("ramSkill", "sparkSkill"), "unlockDoor(forgeDoor)."),
                          (("sparkSkill", "frostSkill"), "stunAndChill(golem)."),
                          (("sparkSkill", "frostSkill"), "unlockDoor(cage).")):
            assert plans_for(kit, goal) == [], f"{kit}: {goal} has a plan"

    def test_plan_5_the_ogre_cannot_be_rooted(self):
        self.assert_no_plan("stunAndChill(ogre).", "the ogre is immune to the stun")

    def test_plan_7_a_skill_is_taken_only_from_the_object_that_grants_it(self):
        """The brazier gives the fireball; a lock gives nothing, and nothing gives the spark."""
        kit = ("sparkSkill", "frostSkill")
        at_forge = "\nat(probe, forge). companion(probe). hasSkill(probe, frostSkill)."
        at_locks = "\nat(probe, lockHall). companion(probe). hasSkill(probe, frostSkill)."

        def plans(extra, goal):
            planner = HtnPlanner(False)
            assert planner.HtnCompileCustomVariables(source_for(kit) + extra) is None
            return plans_for(kit, goal, planner=planner)

        assert plans(at_forge, "getSkillFrom(probe, brazier, fireballSkill).") == [["opSwapSkill(probe, frostSkill, fireballSkill)"]]
        assert plans(at_forge, "getSkillFrom(probe, brazier, sparkSkill).") == []
        assert plans(at_locks, "getSkillFrom(probe, frostLock, fireballSkill).") == []

    def test_plan_8_rooting_twice_is_not_an_error(self):
        """stunAndChill on an enemy that is already rooted plans (the tags are already there)."""
        planner = HtnPlanner(False)
        with open(LEVEL, "r", encoding="utf-8") as f:
            text = f.read()
        assert planner.HtnCompileCustomVariables(
            text + "\nhasTag(golem, stunned). hasTag(golem, rooted).") is None
        plans = plans_for(None, "stunAndChill(golem).", planner=planner)
        assert len(plans) == 1 and "opTagAlreadyOnTarget(rooted, golem)" in plans[0], plans

    # =========================================================================
    # The contract: every plan wins in the game (design.md, "The contract with the game")
    # =========================================================================

    def test_game_1_every_plan_wins(self):
        for kit in KITS:
            game = fsm.replay(plans_for(kit)[0], game_for(kit))
            assert game.won, f"{kit}: the plan did not win"

    def test_game_2_every_plan_wins_whatever_the_delays(self):
        """Idle turns anywhere outside a synchronized step change nothing."""
        for kit in KITS:
            ops = plans_for(kit)[0]
            for seed in range(40):
                rng = random.Random(seed)
                game = fsm.replay(ops, game_for(kit), jitter=lambda i: rng.choice((0, 0, 1, 2, 5)))
                assert game.won, f"{kit}, seed {seed}: the plan did not win"

    def test_game_3_the_plan_s_end_state_is_the_game_s(self):
        """After the plan, the planner's facts and the game's agree on who is where, who is after
        whom, what is locked, who holds what, what each place gives, and who is dead or rooted."""
        for kit in KITS:
            planner = planner_for(kit)
            ops = plans_for(kit, planner=planner)[0]
            assert planner.ApplySolution(0)
            error, facts = planner.GetStateFacts()
            assert error is None
            game = fsm.replay(ops, game_for(kit))
            agents = tuple(game.pos)
            # Tags that last: dead and rooted. A stun, a lit lock, a shock wear off in the game.
            kept = lambda f: (f.startswith(("hasAggro(", "locked(", "hasSkill(", "locationCanApplyTag("))
                              or (f.startswith("hasTag(") and f.endswith((",dead)", ",rooted)")))
                              or (f.startswith("at(") and f[3:].split(",")[0] in agents))
            planned = {f for f in json.loads(facts) if kept(f)}
            played = {f for f in game.facts() if kept(f)}
            assert planned == played, f"{kit}: planner only {sorted(planned - played)}, game only {sorted(played - planned)}"

    # =========================================================================
    # The contract: what the rules forbid cannot happen in the game
    # =========================================================================

    def test_game_4_one_companion_alone_never_wins(self):
        """Every game one companion can reach while the other waits (exhaustive)."""
        for kit in KITS:
            for actor in ("player", "partner"):
                win, states, exhaustive = fsm.search(game_for(kit), [actor])
                assert exhaustive and not win, f"{kit}: {actor} alone: win={win} after {states} games"

    def test_game_5_the_boss_step_needs_two(self):
        """Once the path is done, neither companion can finish alone (exhaustive)."""
        for kit in (("ramSkill", "frostSkill"), ("ramSkill", "sparkSkill"), ("sparkSkill", "frostSkill")):
            ops = plans_for(kit)[0]
            marker = PATH_DONE["+".join(sorted(kit))]
            done = next(i for i, op in enumerate(ops) if op.startswith(marker))
            for actor in ("player", "partner"):
                game = fsm.replay(ops[:done + 1], game_for(kit))
                win, states, exhaustive = fsm.search(game, [actor])
                assert exhaustive and not win, f"{kit}: after the path, {actor} alone: win={win} ({states} games)"

    def test_game_6_two_companions_win_one_way_only(self):
        """Everything two companions can do, kit by kit (exhaustive, 200 000 games, under a
        minute): every win goes through the kit's own path and its own combo, and its last turn
        is one companion leaping while the other casts."""
        for kit, (doors, rooted, combo, last) in ONLY_WAY.items():
            wins, states, exhaustive = fsm.explore(game_for(kit), ["player", "partner"])
            assert exhaustive, f"{kit}: not exhaustive after {states} games"
            assert wins, f"{kit}: never won"
            for way in wins:
                assert (way[0], way[1], way[3]) == (doors, rooted, last) and way[2].startswith(combo), \
                    f"{kit}: won another way: {way}"

    def test_plan_6_the_spirit_cannot_be_stunned(self):
        """Stunned, it would fall behind the companion it follows, and walk past the ogre alone."""
        game = game_for(("ramSkill", "sparkSkill"))
        assert ("spirit", "stunned") in game.w.immune and ("ogre", "stunned") in game.w.immune

    def test_game_7_walking_out_of_the_pool_is_not_enough(self):
        """The lurer who walks out is still close to the pool: the cast hits it too. A turn
        later the enemy has followed it out, and the cast wins nothing."""
        for kit in KITS:
            game, lurer, caster, pool, out, _leap = at_the_boss_step(kit)
            events = play(game, {lurer: ("walk", out), caster: ("castAt", pool)})
            assert f"down {lurer}" in events and game.lost and not game.won, f"{kit}: {events}"
            game, lurer, caster, pool, out, _leap = at_the_boss_step(kit)
            events = play(game, {lurer: ("walk", out)}, {caster: ("castAt", pool)})
            assert not game.won and "dead ogre" not in events, f"{kit}: {events}"

    def test_game_8_the_cast_lands_in_the_turn_of_the_leap(self):
        """The leap and the cast are one turn: the motion is played first, then the cast lands.
        A turn later the enemy has followed the one who leapt."""
        how = {"opDashTo": "dash", "opTeleportTo": "teleport"}
        for kit in KITS:
            for wait, wins in ((0, True), (1, False), (2, False)):
                game, lurer, caster, pool, out, leap = at_the_boss_step(kit)
                if wait == 0:
                    play(game, {lurer: (how[leap], out), caster: ("castAt", pool)})
                else:
                    play(game, {lurer: (how[leap], out)}, *([{}] * (wait - 1)), {caster: ("castAt", pool)})
                assert game.won == wins, f"{kit}: cast {wait} turn(s) after the leap: won={game.won}"
                assert not game.lost

    def test_game_9_the_golem_needs_the_stun_then_the_frost(self):
        kit = ("ramSkill", "frostSkill")
        to_golem = [{"player": ("walk", "arena"), "partner": ("walk", "arena")},
                    {"player": ("walk", "causeway"), "partner": ("walk", "causeway")}]
        # The frost alone does not land.
        game = game_for(kit)
        events = play(game, *to_golem, {"partner": ("cast", "golem")})
        assert "missed partner golem" in events and "golem" not in game.rooted
        # The stun alone: the golem still bars the way, and the stun wears off.
        game = game_for(kit)
        play(game, *to_golem, {"player": ("cast", "golem")})
        assert ("walk", "lake") not in game.legal("partner")
        events = play(game, {}, {}, {"partner": ("cast", "golem")})
        assert "missed partner golem" in events and "golem" not in game.rooted, "frost 3 turns after the stun"
        # The frost in the turn of the stun, or up to two turns later: rooted, and the way is open.
        for wait in (0, 1, 2):
            game = game_for(kit)
            if wait == 0:
                play(game, *to_golem, {"player": ("cast", "golem"), "partner": ("cast", "golem")})
            else:
                play(game, *to_golem, {"player": ("cast", "golem")}, *([{}] * (wait - 1)), {"partner": ("cast", "golem")})
            assert "golem" in game.rooted and ("walk", "lake") in game.legal("partner"), f"frost {wait} turn(s) after"

    def test_game_10_the_ogre_is_never_rooted(self):
        game = game_for(("ramSkill", "frostSkill"))
        events = play(game, {"player": ("walk", "arena"), "partner": ("walk", "arena")},
                      {"player": ("cast", "ogre"), "partner": ("cast", "ogre")})
        assert "ogre" not in game.rooted and "missed partner ogre" in events

    def test_game_11_the_locks_are_struck_together(self):
        kit = ("sparkSkill", "frostSkill")
        to_locks = {"player": ("walk", "lockHall"), "partner": ("walk", "lockHall")}
        for wait, opens in ((0, True), (1, True), (2, False)):
            game = game_for(kit)
            if wait == 0:
                play(game, to_locks, {"player": ("cast", "sparkLock"), "partner": ("cast", "frostLock")})
            else:
                play(game, to_locks, {"partner": ("cast", "frostLock")}, *([{}] * (wait - 1)), {"player": ("cast", "sparkLock")})
            assert ("forgeDoor" not in game.locked) == opens, f"second lock struck {wait} turn(s) later"

    def test_game_12_the_plates_are_pressed_together(self):
        game = game_for(("ramSkill", "sparkSkill"))
        play(game, {"player": ("walk", "gallery"), "partner": ("walk", "gallery")}, {"player": ("dash", "ledgeDash")},
             {}, {}, {}, {"player": ("dash", "gallery")})
        assert "cage" in game.locked, "one plate at a time"
        play(game, {}, {}, {}, {"player": ("dash", "ledgeDash"), "partner": ("teleport", "ledgeBlink")})
        assert "cage" not in game.locked

    def test_game_13_an_enemy_that_cannot_reach_its_target_goes_home(self):
        game = game_for(("ramSkill", "sparkSkill"))
        play(game, {"player": ("walk", "arena")}, {"player": ("taunt", "ogre")}, {"player": ("walk", "camp")},
             {"player": ("walk", "gallery")}, {}, {})
        assert game.pos["ogre"] == "gallery" and game.aggro["ogre"] == "player"
        play(game, {"player": ("dash", "ledgeDash")}, {}, {}, {}, {})
        assert game.aggro["ogre"] is None and game.pos["ogre"] == "arena", (game.aggro, game.pos["ogre"])

    def test_game_14_taunting_needs_standing_with_the_enemy(self):
        game = game_for(("ramSkill", "frostSkill"))
        assert ("taunt", "ogre") not in game.legal("player")
        play(game, {"player": ("walk", "arena")})
        assert ("taunt", "ogre") in game.legal("player") and ("taunt", "golem") not in game.legal("player")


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
