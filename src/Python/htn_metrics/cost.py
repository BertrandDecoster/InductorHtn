"""What a plan costs, roughly: time, and what each character spends (life, ammunition...).

The planner does not know costs, and the ruleset does not either: a ruleset says what can be done.
A *cost model* prices one ground operator in one state; `plan_cost` lays the prices on clocks.

  - **One clock per character** (a companion, an enemy). An operator starts when everyone it keeps
    busy is free, so two companions who work apart cost the longest of the two, not the sum.
  - **One unit of time: the step**, one tile walked. Never a frame or a tick, so a game that cuts its
    steps finer changes no cost. `seconds_per_step` turns it into seconds.
  - **A missing cost stops nothing.** `CostTable.gaps` names the operators without one, for a check to run
    when a ruleset changes; the plans that use them rank after the plans whose cost is fully known.
  - **Resources are not time.** They are kept apart, per character, and turned into seconds by an
    *exchange rate* only when plans are compared. The rate can be a function: a life is worth more
    to who has one left.

A cost model is any callable `(operator, state) -> OpCost`. `CostTable` reads one from a JSON file; a
game can pass its own (real distances on its map), or later one that is learned. In the engine, the same
thing is `PlanCosts` (src/FXPlatform/Htn/PlanCosts.h), with one C++ function per operator.
"""

import json
import math
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple, Union

from .extract import OperatorInstance, Plan, replay_states, split_args


# A method's marker: m2_travel(ann, park) says that `travel` was used, and its number of subtasks. Nobody
# performs it: it costs 0, needs no cost, and is not a step (docs/upgrades/query-tracing.md).
MARKER = re.compile(r"m\d+_")


class CostError(Exception):
    """Raised when a cost table does not say something usable."""


@dataclass
class OpCost:
    """The price of one operator."""

    time: float = 0.0                                  # steps
    busy: List[str] = field(default_factory=list)      # whose clocks it takes
    after: List[str] = field(default_factory=list)     # whose clocks it waits for, without taking them
    spent: Dict[str, Dict[str, float]] = field(default_factory=dict)  # resource -> who -> how much


CostModel = Callable[[OperatorInstance, Set[str]], Optional[OpCost]]
Distance = Callable[[str, str, str, Set[str]], Optional[float]]      # who, from, to, state -> steps
Rates = Dict[str, float]                                             # resource -> seconds for one


@dataclass
class PlanCost:
    time: float                             # steps until the last character is done
    work: float                             # steps, one operator after the other
    spent: Dict[str, Dict[str, float]]      # resource -> who -> how much
    clocks: Dict[str, float]
    unpriced: List[str]                     # operators the model does not know (counted as free)
    unpriced_steps: int = 0                 # how many steps of the plan they are
    seconds_per_step: float = 1.0

    @property
    def seconds(self) -> float:
        return self.time * self.seconds_per_step

    def total(self, resource: str) -> float:
        return sum(self.spent.get(resource, {}).values())

    def value(self, rates: Union[Rates, Callable[["PlanCost"], Rates]]) -> float:
        """Everything in seconds, to compare two plans. `rates` may look at the plan's own cost."""
        per_unit = rates(self) if callable(rates) else rates
        return self.seconds + sum(self.total(r) * per_unit.get(r, 0.0) for r in self.spent)

    @property
    def infinite(self) -> bool:
        """The ruleset allows the plan, the game sees no way to do it (no path on its map)."""
        return math.isinf(self.time) or any(math.isinf(n) for paid in self.spent.values() for n in paid.values())

    def too_much_for(self, resource: str, left: Dict[str, float]) -> List[str]:
        """Who would spend all they have left: a plan they have a reason to dislike."""
        return sorted(who for who, n in self.spent.get(resource, {}).items() if who in left and n >= left[who])


def _arguments(fact: str, name: str) -> Optional[List[str]]:
    if not fact.startswith(name + "(") or not fact.endswith(")"):
        return None
    return split_args(fact[len(name) + 1:-1])


class CostTable:
    """A cost model written as data. See `tests/fixtures/costs/two_companions.json`.

    An operator's row (every key is optional; numbers in `busy`... are argument positions):
        time     steps it takes, on top of the travel
        busy     whose clocks it takes
        after    whose clocks it waits for
        travel   [from, to]: adds the distance between two places
        leaps    true: a travel that uses its dash or teleport (`leaping`, the distance with them)
        pace     steps of time for one step of distance (an enemy that walks every other step: 2)
        joined   a fact: whoever is its second argument, for this operator's first, is busy too
        spends   {"life": {"0": 0.5, "joined": 0.2}}: what it costs whom, on average
    """

    KEYS = {"time", "busy", "after", "travel", "leaps", "pace", "joined", "spends"}

    def __init__(self, data: Dict[str, Any], distance: Optional[Distance] = None, leaping: Optional[Distance] = None):
        self.seconds_per_step = float(data.get("seconds_per_step", 1.0))
        self.rates: Rates = {k: float(v) for k, v in data.get("seconds_for_one", {}).items()}
        travel = data.get("travel", {})
        self.distance_fact = travel.get("fact")
        self.default_distance = float(travel.get("default", 1.0))
        self.distance = distance
        self.leaping = leaping or distance
        self.rows: Dict[str, Dict[str, Any]] = data.get("operators", {})
        for name, row in self.rows.items():
            wrong = set(row) - self.KEYS
            if wrong:
                raise CostError(f"{name}: unknown key {', '.join(sorted(wrong))} (known: {', '.join(sorted(self.KEYS))})")

    @classmethod
    def load(cls, path: str, distance: Optional[Distance] = None, leaping: Optional[Distance] = None) -> "CostTable":
        with open(path, encoding="utf-8") as f:
            return cls(json.load(f), distance, leaping)

    def gaps(self, signatures: Iterable[str]) -> List[Tuple[str, str]]:
        """What keeps the plans of a ruleset from being ordered on their full cost: (operator, reason).
        `signatures`: its operators, as "opMoveTo/3"."""
        found = []
        for signature in sorted(set(signatures)):
            name, arity = signature.rsplit("/", 1)
            if MARKER.match(name):
                continue
            row = self.rows.get(name)
            if row is None:
                found.append((signature, "no cost"))
                continue
            named = [*row.get("busy", []), *row.get("after", []), *row.get("travel", []), *([0] if "joined" in row else []),
                     *(int(who) for paid in row.get("spends", {}).values() for who in paid if who != "joined")]
            if any(i >= int(arity) for i in named):
                found.append((signature, f"its cost names argument {max(named)}, counting from 0, and it has {arity}"))
            found += [(signature, f"it spends {resource}, which has no price in seconds_for_one")
                      for resource in row.get("spends", {}) if resource not in self.rates]
        return found

    def _distance(self, given: Optional[Distance], who: str, start: str, end: str, state: Set[str]) -> float:
        """The caller's distance, else the ruleset's fact (either way round), else the default."""
        if start == end:
            return 0.0
        if given:
            found = given(who, start, end, state)
            if found is not None:
                return float(found)
        if self.distance_fact:
            for fact in state:
                args = _arguments(fact, self.distance_fact)
                if args and len(args) == 3 and set(args[:2]) == {start, end}:
                    return float(args[2])
        return self.default_distance

    def __call__(self, op: OperatorInstance, state: Set[str]) -> Optional[OpCost]:
        row = self.rows.get(op.name)
        if row is None:
            return None
        try:
            busy = [op.args[i] for i in row.get("busy", [])]
            after = [op.args[i] for i in row.get("after", [])]
            joined = []
            if "joined" in row:
                known = (_arguments(fact, row["joined"]) for fact in state)
                joined = sorted(args[1] for args in known if args and len(args) == 2 and args[0] == op.args[0])
            time = float(row.get("time", 0.0))
            if "travel" in row:
                start, end = (op.args[i] for i in row["travel"])
                given = self.leaping if row.get("leaps") else self.distance
                time += self._distance(given, busy[0] if busy else "", start, end, state) * float(row.get("pace", 1.0))
            spent: Dict[str, Dict[str, float]] = {}
            for resource, who_pays in row.get("spends", {}).items():
                for where, amount in who_pays.items():
                    for who in (joined if where == "joined" else [op.args[int(where)]]):
                        paid = spent.setdefault(resource, {})
                        paid[who] = paid.get(who, 0.0) + float(amount)
        except IndexError:
            return None             # `gaps` says why
        return OpCost(time, busy + joined, after, spent)


def plan_cost(operators: Sequence[OperatorInstance], initial_facts: Iterable[str], model: CostModel,
              clocks: Optional[Dict[str, float]] = None, seconds_per_step: Optional[float] = None) -> PlanCost:
    """Lay `operators` on the clocks. For what is left of a plan, give the operators still to do and
    the facts as they are now; `clocks` says who is still busy, and for how long."""
    now: Dict[str, float] = dict(clocks or {})
    spent: Dict[str, Dict[str, float]] = {}
    unpriced: List[str] = []
    unpriced_steps = 0
    work = 0.0
    states = replay_states(list(initial_facts), operators)
    for op, state in zip(operators, states):
        if MARKER.match(op.name):
            continue
        cost = model(op, state)
        if cost is None:
            unpriced_steps += 1
            if op.name not in unpriced:
                unpriced.append(op.name)
            continue
        end = max([now.get(w, 0.0) for w in cost.busy + cost.after], default=0.0) + cost.time
        for who in cost.busy:
            now[who] = end
        work += cost.time
        for resource, paid in cost.spent.items():
            sums = spent.setdefault(resource, {})
            for who, amount in paid.items():
                sums[who] = sums.get(who, 0.0) + amount
    if seconds_per_step is None:
        seconds_per_step = getattr(model, "seconds_per_step", 1.0)
    return PlanCost(max(now.values(), default=0.0), work, spent, now, unpriced, unpriced_steps, seconds_per_step)


def rank(plans: Sequence[Plan], initial_facts: Sequence[str], model: CostModel,
         rates: Union[Rates, Callable[[PlanCost], Rates], None] = None) -> List[Tuple[Plan, PlanCost]]:
    """The plans, best first: those whose cost is fully known by their value, then the others by how many
    steps have no cost (and by the value of what is known), then those of an infinite cost. Equal ones keep
    the ruleset's order."""
    if rates is None:
        rates = getattr(model, "rates", {})
    priced = [(plan, plan_cost(plan.operators, initial_facts, model)) for plan in plans]
    return sorted(priced, key=lambda pair: (pair[1].infinite, pair[1].unpriced_steps, pair[1].value(rates)))
