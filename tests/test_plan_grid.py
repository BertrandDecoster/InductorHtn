"""Travel times on a grid: one flood per place, then lookups.

Run:  python -m pytest tests/test_plan_grid.py -v
"""

import math

from test_plan_cost import TABLE, op

from htn_metrics.cost import CostTable, plan_cost, rank  # noqa: E402
from htn_metrics.extract import Plan  # noqa: E402
from htn_metrics.grid import Grid, Leap  # noqa: E402

# Two rooms, a door between them (D), a long way round, and a pond nobody walks to.
MAP = ["aaaDbbb",
       ".#####.",
       ".......",
       "#######",
       "pp#####"]
DOOR = (0, 3)


def grid():
    cells = {(r, c): ch for r, row in enumerate(MAP) for c, ch in enumerate(row) if ch != "#"}
    return Grid(cells, {name: [at for at, ch in cells.items() if ch == name] for name in "abp"})


def test_from_a_cell_to_the_nearest_cell_of_a_place():
    g = grid()
    assert g.from_position((0, 0), "b") == 4
    assert g.from_position((0, 5), "b") == 0
    assert g.from_position((9, 9), "b") == math.inf


def test_from_somewhere_in_a_place_it_is_the_mean():
    assert grid().between("a", "b") == (4 + 3 + 2) / 3


def test_a_closed_door_is_walked_around():
    g = grid()
    assert g.from_position((0, 2), "b") == 2
    assert g.from_position((0, 2), "b", closed=[DOOR]) == 2 + 2 + 6 + 2
    assert g.from_position((0, 2), "b") == 2


def test_a_place_without_a_way_is_infinitely_far():
    assert grid().from_position((0, 0), "p") == math.inf
    assert grid().between("a", "p") == math.inf


def test_the_ground_cut_finer_gives_the_same_distances():
    """Eight small moves are one step, and each of them counts for an eighth."""
    g = grid()
    walk = [g.from_position((0, small / 8), "b") for small in range(0, 33)]
    assert walk == [4 - small / 8 for small in range(0, 33)]


def test_the_plan_opens_the_door_and_then_uses_it():
    g = grid()
    model = CostTable(TABLE, distance=g.distance(lambda facts: [] if "open(door)" in facts else [DOOR], {"ann": (0, 2)}))
    walk = op("opWalk(ann, a, b)")
    assert plan_cost([walk], [], model).time == 12
    assert plan_cost([op("opNote(door)", adds=["open(door)"]), walk], [], model).time == 2


def test_an_impossible_walk_makes_the_plan_the_last_choice():
    model = CostTable(TABLE, distance=grid().distance())
    plans = [Plan(0, [op("opWalk(ann, a, p)")]), Plan(1, [op("opWalk(ann, a, b)")])]
    ranked = rank(plans, [], model)
    assert [p.index for p, _ in ranked] == [1, 0]
    assert ranked[1][1].time == math.inf


def test_a_place_the_map_does_not_have_uses_the_tables_distance():
    model = CostTable(TABLE, distance=grid().distance())
    assert plan_cost([op("opWalk(ann, a, moon)")], [], model).time == 3


DASH, BLINK = Leap(3), Leap(2, through_walls=True)


def strip(line, **kw):
    """One line of ground: `.` floor, `~` gap, `#` wall, letters are places."""
    cells = {(0, c): ch for c, ch in enumerate(line)}
    return Grid([at for at, ch in cells.items() if ch not in "~#"],
                {n: [at for at, ch in cells.items() if ch == n] for n in "ab"},
                gaps=[at for at, ch in cells.items() if ch == "~"], **kw)


def test_a_dash_goes_over_a_gap_and_a_wall_stops_it():
    assert strip("a~~b").between("a", "b") == math.inf
    assert strip("a~~b").between("a", "b", leaps=(DASH,)) == 1
    assert strip("a~#b").between("a", "b", leaps=(DASH,)) == math.inf
    assert strip("a~~~b").between("a", "b", leaps=(DASH,)) == math.inf


def test_a_teleport_goes_through_a_wall():
    assert strip("a#b").between("a", "b", leaps=(BLINK,)) == 1
    assert strip("a##b").between("a", "b", leaps=(BLINK,)) == math.inf


def test_a_teleport_whose_end_is_a_gap_falls_or_lands_before():
    long_blink = Leap(3, through_walls=True)
    assert strip("a#b~").between("a", "b", leaps=(long_blink,)) == 1
    assert strip("a#b~", gaps_swallow=True).between("a", "b", leaps=(long_blink,)) == math.inf


def test_a_leap_always_goes_as_far_as_it_can():
    """So the player may have to start further away."""
    assert strip("a.#..").landing((0, 1), (0, 1), BLINK) == (0, 3)
    assert strip("....").landing((0, 0), (0, 1), DASH) == (0, 3)


def test_a_closed_door_stops_a_dash_not_a_teleport():
    g = strip("a.b")
    door = [(0, 1)]
    assert g.between("a", "b", closed=door, leaps=(DASH,)) == math.inf
    assert g.between("a", "b", closed=door, leaps=(BLINK,)) == 1


def test_the_second_leap_waits_for_the_cooldown():
    twice = "a~.~b"
    assert strip(twice).between("a", "b", leaps=(Leap(2),)) == 2
    assert strip(twice).between("a", "b", leaps=(Leap(2, cooldown=3),)) == 1 + 3 + 1
    assert strip("a~~b").from_position((0, 0), "b", leaps=(Leap(3, cooldown=3),), wait=[2]) == 2 + 1


def test_two_leaps_have_two_cooldowns():
    both = (Leap(2, cooldown=3), Leap(2, cooldown=3, through_walls=True))
    assert strip("a~.#b").between("a", "b", leaps=both) == 2


def test_a_leap_makes_open_ground_shorter_too():
    assert strip("a......b").between("a", "b") == 7
    assert strip("a......b").between("a", "b", leaps=(DASH,)) == 3
    assert strip("a......b").between("a", "b", leaps=(Leap(3, cooldown=3),)) == 1 + 3 + 1


def test_a_table_can_keep_the_leaps_for_the_operators_that_say_so():
    table = dict(TABLE, operators={"opWalk": {"busy": [0], "travel": [1, 2]}, "opDash": {"busy": [0], "travel": [1, 2], "leaps": True}})
    g = strip("a......b")
    model = CostTable(table, distance=g.distance(), leaping=g.distance(leaps=lambda who, facts: (DASH,)))
    assert plan_cost([op("opWalk(ann, a, b)")], [], model).time == 7
    assert plan_cost([op("opDash(ann, a, b)")], [], model).time == 3


def test_only_who_has_the_skill_takes_the_short_way():
    model = CostTable(TABLE, distance=strip("a~~b").distance(leaps=lambda who, facts: (DASH,) if f"hasSkill({who},dash)" in facts else ()))
    facts = ["hasSkill(ann,dash)"]
    assert plan_cost([op("opWalk(ann, a, b)")], facts, model).time == 1
    assert plan_cost([op("opWalk(bob, a, b)")], facts, model).time == math.inf
