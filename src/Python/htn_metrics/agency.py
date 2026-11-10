"""Who did it: actor provenance for operators.

The pillar is "no single companion can carry a plan, whoever controls it";
what the controlled companion does is a seat diagnostic beside it. This
module says who acted in an operator:

  - an operator's **actors** are its arguments that are a `companion/1` of
    the level, wherever they sit. The vocabulary writes some operators
    target-first (`opApplyTag(?tag, ?t)`, `opAggro(?e, ?a)`), so "argument 0"
    is not the actor. A level narrows one operator to a single argument with
    `funActor(opName, index)`: a shield cast *on* a companion names it without
    it acting;
  - an operator is **consequential** unless it is one of the vocabulary's
    "already true" operators (`opStayInLocation`, `opTagAlreadyOnTarget`, ...:
    the name rule the linter uses) or the level has declared it bookkeeping
    with `funNoop(opName)`. Its del/add do not decide it: `opUseSkill` and
    `opSynchronize` change no fact, the engine performs them, and they are
    what the caster does;
  - a **player action** is a consequential operator the player acts in; a
    **passive mention** is an operator that names the player without the
    player acting.

The same convention serves the plan trie (whose forks count as the player's
decisions only when the alternatives are player actions) and the MCP play
tools (which show the player their own actions and the companions'
intentions).
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Set

from .config import Config
from .extract import OperatorInstance, Plan, PlanSpace, split_args

# The vocabulary's "already true" operators: the plan shows them, nobody acts.
# Same rule as gui/backend/htn_linter.py.
NOOP_NAME = re.compile(r"Already|^opStay|Not[A-Z]")


def is_noop_name(name: str) -> bool:
    return bool(NOOP_NAME.search(name))


def companions_in(facts: Sequence[str]) -> List[str]:
    """The level's `companion/1` atoms, in declaration order."""
    out: List[str] = []
    for fact in facts:
        if fact.startswith("companion(") and fact.endswith(")"):
            args = split_args(fact[len("companion("):-1])
            if len(args) == 1 and args[0] not in out:
                out.append(args[0])
    return out


@dataclass
class ActorConvention:
    companions: List[str] = field(default_factory=list)
    overrides: Dict[str, int] = field(default_factory=dict)
    noops: Set[str] = field(default_factory=set)
    player: str = "player"

    # ------------------------------------------------------------ building

    @classmethod
    def from_facts(cls, facts: Sequence[str], cfg: Config) -> "ActorConvention":
        overrides: Dict[str, int] = {}
        noops: Set[str] = set()
        for fact in facts:
            if fact.startswith("funActor("):
                args = split_args(fact[fact.find("(") + 1: fact.rfind(")")])
                if len(args) == 2:
                    try:
                        overrides[args[0]] = int(args[1])
                    except ValueError:
                        continue
            elif fact.startswith("funNoop("):
                args = split_args(fact[fact.find("(") + 1: fact.rfind(")")])
                if args:
                    noops.add(args[0])
        return cls(
            companions=companions_in(facts),
            overrides=overrides,
            noops=noops,
            player=cfg.player_atom,
        )

    @classmethod
    def from_space(cls, space: PlanSpace, cfg: Config) -> "ActorConvention":
        return cls.from_facts(space.facts_used, cfg)

    # ------------------------------------------------------------- queries

    def actors_of(self, op: OperatorInstance) -> List[str]:
        """Every companion acting in `op`: the argument `funActor` names, or
        each argument that is a companion of the level."""
        index = self.overrides.get(op.name)
        if index is not None:
            return [op.args[index]] if 0 <= index < len(op.args) else []
        out: List[str] = []
        for arg in op.args:
            if arg in self.companions and arg not in out:
                out.append(arg)
        return out

    def plan_actors(self, plan: Plan) -> List[List[str]]:
        """Actors of each operator of a plan, in order. An operator that names
        no companion (`opUnlock(gate)`, `opLandTag(wet, gob)`) is the doing of
        the companions its nearest enclosing task names: the unlock belongs
        to whoever `pressPlate(player, ledgePlate)` put on the plate."""
        by_id = {n.get("treeNodeID"): n for n in plan.path}
        op_nodes = [
            n for n in sorted(plan.path, key=lambda n: n.get("treeNodeID", 0))
            if n.get("isOperator")
        ]
        out: List[List[str]] = []
        for i, op in enumerate(plan.operators):
            actors = self.actors_of(op)
            cursor = by_id.get(op_nodes[i].get("parentNodeID")) if i < len(op_nodes) else None
            while not actors and cursor is not None and op.name not in self.overrides:
                text = cursor.get("taskName", "")
                if "(" in text:
                    args = split_args(text[text.find("(") + 1: text.rfind(")")])
                    actors = [a for a in args if a in self.companions]
                cursor = by_id.get(cursor.get("parentNodeID"))
            out.append(actors)
        return out

    def actor_of(self, op: OperatorInstance) -> Optional[str]:
        """The first actor, for callers that show one name per step."""
        actors = self.actors_of(op)
        return actors[0] if actors else None

    def is_consequential(self, op: OperatorInstance) -> bool:
        return op.name not in self.noops and not is_noop_name(op.name)

    def is_player_action(self, op: OperatorInstance) -> bool:
        return self.is_consequential(op) and self.player in self.actors_of(op)

    def is_passive_mention(self, op: OperatorInstance) -> bool:
        return self.player in op.args and self.player not in self.actors_of(op)
