"""Travel times on a grid, for the costs of a plan: on foot, by dash, by teleport.

No search per question: **one flood per place**, from the place backward, gives the time from every
cell at once. Then a time is a lookup, for any walker and any plan, until the ground changes.

  - Times are in steps: one tile walked, or one leap. A position may be between two tiles (a game that
    cuts its tiles finer): the time then goes down smoothly, on the same scale.
  - A **leap** is one more edge between two cells: over a gap, or through a wall. It takes one step like
    any other move, so the flood stays a plain breadth-first one.
  - A leap must be ready. Where one stands is then not enough: the flood runs on (cell, steps to wait
    for each leap). Waiting on the spot is a move too.
  - The ground can change (a door): a flood is kept for each set of closed cells it was asked for.
"""

import math
from collections import deque
from dataclasses import dataclass
from itertools import product
from typing import Callable, Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

Cell = Tuple[int, int]                 # row, column
Position = Tuple[float, float]         # the same, in tiles; may be between two
Closed = Callable[[Set[str]], Iterable[Cell]]      # the facts now -> the cells nobody can cross

NOWHERE = math.inf
SIDES = ((-1, 0), (1, 0), (0, -1), (0, 1))


@dataclass(frozen=True)
class Leap:
    """A move of up to `reach` cells in a straight line, in one step."""

    reach: int
    cooldown: int = 0              # steps it cannot be used, after the one it was used in
    through_walls: bool = False    # a teleport; else a dash: a wall stops it, a gap does not


Leaps = Tuple[Leap, ...]
LeapsOf = Callable[[str, Set[str]], Leaps]         # who, the facts now -> what they can leap with


class Grid:
    def __init__(self, ground: Iterable[Cell], places: Dict[str, Iterable[Cell]],
                 gaps: Iterable[Cell] = (), gaps_swallow: bool = False):
        """`ground`: the cells one can stand on, doors included. `places`: the ruleset's locations.
        `gaps`: holes, deep water. `gaps_swallow`: a teleport lands in one and falls, else it lands before."""
        self.cells: List[Cell] = sorted(set(ground))
        self.index: Dict[Cell, int] = {cell: i for i, cell in enumerate(self.cells)}
        self.gaps = set(gaps) - set(self.cells)
        self.gaps_swallow = gaps_swallow
        self.places = {name: [self.index[c] for c in where if c in self.index] for name, where in places.items()}
        self._ways: Dict[Tuple[Leaps, FrozenSet[int]], List[List[int]]] = {}
        self._floods: Dict[Tuple[str, Leaps, FrozenSet[int]], List[float]] = {}
        self._between: Dict[Tuple[str, str, Leaps, FrozenSet[int]], float] = {}

    def _shut(self, closed: Iterable[Cell]) -> FrozenSet[int]:
        return frozenset(self.index[c] for c in closed if c in self.index)

    def landing(self, start: Cell, side: Cell, leap: Leap, shut: FrozenSet[int] = frozenset()) -> Optional[Cell]:
        """Where a leap ends: the furthest cell it can. None: nowhere, or in a gap."""
        def at(i: int) -> Tuple[Cell, bool]:
            cell = (start[0] + side[0] * i, start[1] + side[1] * i)
            return cell, cell in self.index and self.index[cell] not in shut

        if leap.through_walls:
            for i in range(leap.reach, 0, -1):
                cell, stands = at(i)
                if stands:
                    return cell
                if self.gaps_swallow and cell in self.gaps:
                    return None
            return None
        best = None
        for i in range(1, leap.reach + 1):
            cell, stands = at(i)
            if stands:
                best = cell
            elif cell not in self.gaps:
                break
        return best

    def _ways_in(self, leaps: Leaps, shut: FrozenSet[int]) -> List[List[int]]:
        """For each state, the states one step before it. State = cell * waits + the wait's rank."""
        ways = self._ways.get((leaps, shut))
        if ways is None:
            waits = list(product(*(range(leap.cooldown + 1) for leap in leaps)))
            rank = {w: k for k, w in enumerate(waits)}
            ways = [[] for _ in range(len(self.cells) * len(waits))]
            for i, (r, c) in enumerate(self.cells):
                if i in shut:
                    continue
                walks = [self.index[n] for n in ((r + dr, c + dc) for dr, dc in SIDES) if n in self.index]
                walks = [n for n in walks if n not in shut]
                lands = [{self.index[to] for side in SIDES for to in [self.landing((r, c), side, leap, shut)] if to}
                         for leap in leaps]
                for wait in waits:
                    here = i * len(waits) + rank[wait]
                    after = tuple(max(w - 1, 0) for w in wait)
                    for n in walks + ([i] if after != wait else []):
                        ways[n * len(waits) + rank[after]].append(here)
                    for which, leap in enumerate(leaps):
                        if wait[which] == 0:
                            used = after[:which] + (leap.cooldown,) + after[which + 1:]
                            for n in lands[which]:
                                ways[n * len(waits) + rank[used]].append(here)
            self._ways[leaps, shut] = ways
        return ways

    def _flood(self, place: str, leaps: Leaps, shut: FrozenSet[int]) -> List[float]:
        """Steps from every state to the nearest cell of `place`."""
        steps = self._floods.get((place, leaps, shut))
        if steps is None:
            ways = self._ways_in(leaps, shut)
            waits = len(ways) // len(self.cells)
            steps = [NOWHERE] * len(ways)
            queue = deque(i * waits + k for i in self.places[place] if i not in shut for k in range(waits))
            for s in queue:
                steps[s] = 0
            while queue:
                at = queue.popleft()
                for before in ways[at]:
                    if steps[before] == NOWHERE:
                        steps[before] = steps[at] + 1
                        queue.append(before)
            self._floods[place, leaps, shut] = steps
        return steps

    @staticmethod
    def _wait_rank(leaps: Leaps, wait: Sequence[int]) -> int:
        rank = 0
        for leap, left in zip(leaps, tuple(wait) + (0,) * len(leaps)):
            rank = rank * (leap.cooldown + 1) + min(max(left, 0), leap.cooldown)
        return rank

    def from_position(self, position: Position, place: str, closed: Iterable[Cell] = (),
                      leaps: Leaps = (), wait: Sequence[int] = ()) -> float:
        """Steps from a position to the nearest cell of `place`. `wait`: what is left of each cooldown."""
        steps = self._flood(place, leaps, self._shut(closed))
        waits = len(steps) // len(self.cells)
        rank = self._wait_rank(leaps, wait)
        row, col = position
        best = NOWHERE
        for r in {math.floor(row), math.ceil(row)}:
            for c in {math.floor(col), math.ceil(col)}:
                i = self.index.get((r, c))
                if i is not None:
                    best = min(best, steps[i * waits + rank] + abs(row - r) + abs(col - c))
        return best

    def between(self, start: str, end: str, closed: Iterable[Cell] = (), leaps: Leaps = ()) -> float:
        """Steps from `start` to `end`, for someone who may be anywhere in `start`, every leap ready: the mean."""
        shut = self._shut(closed)
        found = self._between.get((start, end, leaps, shut))
        if found is None:
            steps = self._flood(end, leaps, shut)
            waits = len(steps) // len(self.cells)
            reached = [steps[i * waits] for i in self.places[start] if steps[i * waits] != NOWHERE]
            found = sum(reached) / len(reached) if reached else NOWHERE
            self._between[start, end, leaps, shut] = found
        return found

    def place_of(self, position: Position) -> Optional[str]:
        i = self.index.get((math.floor(position[0] + 0.5), math.floor(position[1] + 0.5)))
        return next((name for name, where in self.places.items() if i in where), None)

    def distance(self, closed: Optional[Closed] = None, at: Optional[Dict[str, Position]] = None,
                 leaps: Optional[LeapsOf] = None):
        """The `distance` a `CostTable` takes. `closed` reads the shut cells in the facts; `at` is where
        everyone stands now, used by the walks that leave the place they are in; `leaps` says who can leap."""
        stands = {who: (position, self.place_of(position)) for who, position in (at or {}).items()}

        def steps(who: str, start: str, end: str, state: Set[str]) -> Optional[float]:
            if start not in self.places or end not in self.places:
                return None
            shut = tuple(closed(state)) if closed else ()
            can = tuple(leaps(who, state)) if leaps else ()
            position, place = stands.get(who, (None, None))
            if position is not None and place == start:
                return self.from_position(position, end, shut, can)
            return self.between(start, end, shut, can)

        return steps
