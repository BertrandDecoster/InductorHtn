"""Player-perspective play over a level's plan space.

A playtest, not an oracle. The planner has already enumerated every plan
for the level; this module lets a caller *walk* that space the way the
player would:

  - `observe()`   what the player can see - their region, their skills and
                  charges, where the companions and enemies are, and what
                  each companion says it is about to do. No strategy names.
  - `actions()`   the player's own legal next moves. Companion-only steps
                  are advanced first by the planner's preference (the
                  method order the author wrote), so the player is only
                  asked when there is something to decide. `wait` is offered
                  when a companion could act instead.
  - `act(a)`      take a move. Off-plan moves are refused unless `force=True`,
                  in which case the operator's grounded effects are applied
                  and the level is re-planned from the resulting world -
                  which is how a mistake becomes observable.
  - `undo()`      back to the previous decision.
  - `explain()`   afterwards: the strategy class reached, the ones missed,
                  and the planner's alternatives at every decision.

Every session writes a playthrough JSON so the design loop has a record of
what was offered and what was chosen.

That guided mode shows only moves that lie on a winning plan, so it measures
nothing the planner does not already give. `BlindLevelSession` is the other
mode: the caller controls every companion, is offered every legal verb call
(winning or not), sees the state and nothing of the plans, and has to find a
win. What it logs is discoverability: moves to the first win, legal actions
per decision, dead ends entered, and whether the win is one the strategies
produce.
"""

import datetime as _dt
import json
import os
import random
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, FrozenSet, List, Optional, Sequence, Set, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
for _p in (os.path.join(PROJECT_ROOT, "src", "Python"),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from htn_metrics.agency import ActorConvention  # noqa: E402
from htn_metrics.canonical import classify  # noqa: E402
from htn_metrics.config import Config  # noqa: E402
from htn_metrics.extract import (  # noqa: E402
    ExtractError,
    LevelPlanner,
    OperatorInstance,
    PlanSpace,
    collect_operator_templates,
    extract_plan_space,
    ground_solution,
    load_level_spec,
    normalize_fact,
    split_args,
)
from htn_metrics.narrate import (  # noqa: E402
    narrate_effects,
    narrate_fact,
    narrate_intention,
    narrate_operator,
    parse_term,
)
from htn_metrics.playthroughs import summarize_logs  # noqa: E402
from htn_metrics.trie import FINISHED, Choice, PlanTrie  # noqa: E402

WAIT = "wait"
DEFAULT_PLAYTHROUGH_DIR = os.path.join(PROJECT_ROOT, ".playthroughs")


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def _term_dict(text: str) -> Dict[str, Any]:
    """`"opX(a, f(b))"` -> the planner's JSON term shape `{"opX": [{"a": []}, {"f": [{"b": []}]}]}`."""
    name, args = parse_term(text)
    return {name: [_term_dict(a) for a in args]}


def _fact_args(fact: str) -> Tuple[str, List[str]]:
    return parse_term(fact)


def _apply(facts: Set[str], op: OperatorInstance) -> Set[str]:
    out = set(facts)
    for fact in op.dels:
        out.discard(normalize_fact(fact))
    for fact in op.adds:
        out.add(normalize_fact(fact))
    return out


class _World:
    """One planned world: the plan space, its trie, its classes."""

    def __init__(self, space: PlanSpace, cfg: Config):
        self.space = space
        self.convention = ActorConvention.from_space(space, cfg)
        self.trie = PlanTrie(space, self.convention)
        self.classes = classify(space, cfg.fingerprint_layers, cfg.fingerprint_max_depth)
        self.class_of: Dict[int, str] = {}
        for cls in self.classes:
            for idx in cls.plan_indices:
                self.class_of[idx] = cls.label

    def labels(self, plan_indices: Sequence[int]) -> List[str]:
        seen: List[str] = []
        for idx in plan_indices:
            label = self.class_of.get(idx)
            if label and label not in seen:
                seen.append(label)
        return seen


# --------------------------------------------------------------------------
# The session
# --------------------------------------------------------------------------

class LevelSession:
    def __init__(
        self,
        level: str,
        cfg: Optional[Config] = None,
        playthrough_dir: Optional[str] = None,
    ):
        self.cfg = cfg or Config.load()
        self.spec = load_level_spec(level)
        self.level_id = self.spec.level_id
        self.player = self.cfg.player_atom

        space = self._plan(None)
        self.world = _World(space, self.cfg)
        self.goal = space.goal
        # The classes the level offered at the start. After a forced re-plan
        # the world may hold fewer (or none); "missed" is judged against these.
        self.origin_labels: List[str] = [c.label for c in self.world.classes]

        # The walk is global (every operator applied since the start); the
        # prefix is the walk's tail inside the *current* world's trie, which
        # restarts at () after a forced re-plan.
        self.prefix: Tuple[str, ...] = ()
        self.walk: List[OperatorInstance] = []
        self.facts: Set[str] = set(space.initial_facts)
        self.level_facts: Set[str] = {normalize_fact(f) for f in space.facts_used}
        self.replanned = False
        self.steps: List[Dict[str, Any]] = []
        self._undo: List[Dict[str, Any]] = []

        self._playthrough_dir = playthrough_dir or DEFAULT_PLAYTHROUGH_DIR
        stamp = _dt.datetime.now().strftime("%Y%m%dT%H%M%S_%f")
        self._playthrough_path = os.path.join(self._playthrough_dir, self.level_id, f"{stamp}.json")
        self.started = _dt.datetime.now().isoformat(timespec="seconds")

    # ------------------------------------------------------------ planning

    def _plan(self, facts: Optional[Sequence[str]]) -> PlanSpace:
        return extract_plan_space(
            self.spec.path,
            facts=list(facts) if facts is not None else None,
            spec=self.spec,
            max_plans=self.cfg.cap("max_plans", 5000),
            memory_budget=self.cfg.cap("memory_budget_bytes", 0) or 0,
        )

    # ----------------------------------------------------------- properties

    @property
    def step(self) -> int:
        return len(self.walk)

    @property
    def plans_remaining(self) -> int:
        return len(self.world.trie.surviving(self.prefix))

    @property
    def truncated(self) -> bool:
        return self.world.space.truncated

    def _children(self) -> Dict[str, Choice]:
        return self.world.trie.children(self.prefix)

    @property
    def done(self) -> bool:
        if self.plans_remaining == 0:
            return True
        self._advance()
        return FINISHED in self._children()

    # ------------------------------------------------------------ advancing

    def _advance(self) -> None:
        """Auto-play companion-only steps until the player has a say."""
        target = self.world.trie.auto_advance_companions(self.prefix)
        if target == self.prefix:
            return
        for text in target[len(self.prefix):]:
            op = self._children()[text].op
            assert op is not None
            self._take(op)

    def _take(self, op: OperatorInstance) -> None:
        self.prefix = self.prefix + (op.text,)
        self.walk.append(op)
        self.facts = _apply(self.facts, op)
        self.level_facts = _apply(self.level_facts, op)

    # ------------------------------------------------------------- the view

    def _facts_named(self, functor: str) -> List[List[str]]:
        out: List[List[str]] = []
        for fact in sorted(self.facts):
            name, args = _fact_args(fact)
            if name == functor:
                out.append(args)
        return out

    def _where(self, entity: str) -> Optional[str]:
        for args in self._facts_named("at"):
            if len(args) == 2 and args[0] == entity:
                return args[1]
        return None

    def _statuses(self, entity: str) -> List[str]:
        out: List[str] = []
        for functor in ("status", "hasTag"):
            for args in self._facts_named(functor):
                if len(args) == 2 and args[0] == entity:
                    out.append(args[1])
        return out

    def _cast(self, kind: str) -> List[str]:
        names = [args[0] for args in self._facts_named("role") if len(args) == 2 and args[1] == kind]
        if not names:
            legacy = {"companion": ("companion", "ally"), "enemy": ("isEnemy", "enemy")}
            for functor in legacy.get(kind, ()):
                names = [args[0] for args in self._facts_named(functor) if len(args) == 1]
                if names:
                    break
        return [n for n in names if n != self.player]

    def _next_companion_ops(self) -> Dict[str, List[Tuple[int, OperatorInstance]]]:
        """Per companion, the next operator it would take in each surviving
        plan - the intention it can state."""
        conv = self.world.convention
        out: Dict[str, List[Tuple[int, OperatorInstance]]] = {}
        depth = len(self.prefix)
        for idx in self.world.trie.surviving(self.prefix):
            plan = self.world.space.plans[idx]
            seen: Set[str] = set()
            for op in plan.operators[depth:]:
                actor = conv.actor_of(op)
                if actor is None or actor == self.player or actor in seen:
                    continue
                if not conv.is_consequential(op):
                    continue
                seen.add(actor)
                out.setdefault(actor, []).append((idx, op))
        return out

    def observe(self) -> Dict[str, Any]:
        """What the player sees. No plan counts, no strategy names."""
        intentions = self._next_companion_ops()
        companions = []
        for name in self._cast("companion"):
            options = sorted(intentions.get(name, []), key=lambda t: t[0])
            distinct: List[str] = []
            for _idx, op in options:
                line = narrate_intention(op.text, actor=name, dels=op.dels, adds=op.adds)
                if line not in distinct:
                    distinct.append(line)
            companions.append({
                "name": name,
                "location": self._where(name),
                "statuses": self._statuses(name),
                "intention": distinct[0] if distinct else None,
                "intentions": distinct,
            })
        enemies = [
            {"name": e, "location": self._where(e), "statuses": self._statuses(e)}
            for e in self._cast("enemy")
        ]
        regions: Dict[str, List[str]] = {}
        for args in self._facts_named("regionHas"):
            if len(args) == 2:
                regions.setdefault(args[0], []).append(args[1])
        for functor in ("roomHasHazard", "roomHasTag"):
            for args in self._facts_named(functor):
                if len(args) == 2:
                    regions.setdefault(args[0], []).append(args[1])

        skills = [a[1] for a in self._facts_named("hasSkill") if len(a) == 2 and a[0] == self.player]
        charges = [
            {"skill": a[1], "token": a[2]}
            for a in self._facts_named("charge") if len(a) == 3 and a[0] == self.player
        ]
        carrying = [a[1] for a in self._facts_named("carrying") if len(a) == 2 and a[0] == self.player]

        visible = [
            narrate_fact(f) for f in sorted(self.facts)
            if _fact_args(f)[0] in ("at", "status", "regionHas", "hasTag", "roomHasHazard",
                                    "roomHasTag", "cleared", "hasAggro")
        ]
        return {
            "level": self.level_id,
            "step": self.step,
            "you": self.player,
            "location": self._where(self.player),
            "statuses": self._statuses(self.player),
            "skills": skills,
            "charges": charges,
            "carrying": carrying,
            "companions": companions,
            "enemies": enemies,
            "regions": regions,
            "visible": visible,
            "done": self.done,
        }

    # -------------------------------------------------------------- actions

    def _lookup(self) -> Dict[str, Choice]:
        return {normalize_fact(text): c for text, c in self._children().items() if text != FINISHED}

    def actions(self) -> List[Dict[str, Any]]:
        """The player's own legal moves after the companions have had their turn."""
        if self.plans_remaining == 0:
            return []
        self._advance()
        children = self._children()
        player_choices = [
            c for c in children.values()
            if not c.finished and c.actor == self.player and c.consequential
        ]
        companion_choices = [
            c for c in children.values()
            if not c.finished and c.actor != self.player
        ]
        player_choices.sort(key=lambda c: c.preference)
        out: List[Dict[str, Any]] = []
        for choice in player_choices:
            op = choice.op
            assert op is not None
            out.append({
                "action": op.text,
                "actor": self.player,
                "narration": narrate_operator(op.text, dels=op.dels, adds=op.adds, actor=self.player),
                "consequences": narrate_effects(op.dels, op.adds),
            })
        if companion_choices and not (FINISHED in children and not player_choices):
            best = min(companion_choices, key=lambda c: c.preference)
            op = best.op
            assert op is not None
            out.append({
                "action": WAIT,
                "actor": self.player,
                "narration": "Let the companions act - "
                             + narrate_intention(op.text, actor=best.actor or "companion",
                                                 dels=op.dels, adds=op.adds),
                "consequences": narrate_effects(op.dels, op.adds),
            })
        return out

    def _alternatives(self, offered: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Where each offered action leads, in the planner's terms. Kept out
        of `actions()`; surfaced by `explain()`."""
        lookup = self._lookup()
        children = self._children()
        out: List[Dict[str, Any]] = []
        for item in offered:
            if item["action"] == WAIT:
                companion_choices = [
                    c for c in children.values() if not c.finished and c.actor != self.player
                ]
                if not companion_choices:
                    continue
                choice = min(companion_choices, key=lambda c: c.preference)
            else:
                choice = lookup.get(normalize_fact(item["action"]))
                if choice is None:
                    continue
            out.append({
                "action": item["action"],
                "leads_to": self.world.labels(choice.plan_indices),
                "plans": len(choice.plan_indices),
            })
        return out

    def _snapshot(self) -> Dict[str, Any]:
        return {
            "world": self.world, "prefix": self.prefix, "walk": list(self.walk),
            "facts": set(self.facts), "level_facts": set(self.level_facts),
            "steps": list(self.steps), "replanned": self.replanned,
        }

    def _restore(self, snap: Dict[str, Any]) -> None:
        self.world = snap["world"]
        self.prefix = snap["prefix"]
        self.walk = snap["walk"]
        self.facts = snap["facts"]
        self.level_facts = snap["level_facts"]
        self.steps = snap["steps"]
        self.replanned = snap["replanned"]

    def act(self, action: str, force: bool = False) -> Dict[str, Any]:
        """Take a move. Returns `{accepted, forced, ...}`."""
        offered = self.actions()
        snap = self._snapshot()
        record: Dict[str, Any] = {
            "depth": self.step,
            "observed": self._observed_compact(),
            "companion_intentions": [
                c["intention"] for c in self.observe()["companions"] if c.get("intention")
            ],
            "actions_offered": [a["action"] for a in offered],
            "alternatives": self._alternatives(offered),
            "chosen": action,
            "forced": False,
        }

        children = self._children()
        lookup = self._lookup()
        choice: Optional[Choice] = None
        if action == WAIT:
            companion_choices = [
                c for c in children.values() if not c.finished and c.actor != self.player
            ]
            if companion_choices:
                choice = min(companion_choices, key=lambda c: c.preference)
        else:
            choice = lookup.get(normalize_fact(action))

        if choice is not None and choice.op is not None:
            self._undo.append(snap)
            self._take(choice.op)
            self.steps.append(record)
            self._advance()
            self._write_playthrough()
            return {
                "accepted": True, "forced": False,
                "narration": narrate_operator(choice.op.text, dels=choice.op.dels,
                                              adds=choice.op.adds, actor=choice.actor),
                "step": self.step, "done": self.done,
                "observation": self.observe(),
            }

        if not force:
            return {
                "accepted": False, "forced": False,
                "reason": f"{action} is not one of the player's legal moves here; "
                          f"pass force=true to do it anyway and re-plan from the result",
                "legal": [a["action"] for a in offered],
            }

        if action == WAIT:
            return {"accepted": False, "forced": True, "reason": "nothing for the companions to do here"}

        grounded = ground_solution(
            [_term_dict(action)], self.world.space.sources, self.world.space.operator_owner
        )
        op = grounded[0]
        if not op.effects_resolved:
            return {
                "accepted": False, "forced": True,
                "reason": f"cannot apply {action}: no operator template {op.signature} among the "
                          f"level's sources, or its del/add mention a variable the head does not bind",
            }
        self._undo.append(snap)
        self.walk.append(op)
        self.facts = _apply(self.facts, op)
        self.level_facts = _apply(self.level_facts, op)
        record["forced"] = True
        self.steps.append(record)
        try:
            space = self._plan(sorted(self.level_facts))
        except ExtractError as exc:
            self._undo.pop()
            self._restore(snap)
            return {"accepted": False, "forced": True, "reason": f"re-planning failed: {exc}"}
        self.world = _World(space, self.cfg)
        self.prefix = ()
        self.replanned = True
        self._advance()
        self._write_playthrough()
        return {
            "accepted": True, "forced": True,
            "narration": narrate_operator(op.text, dels=op.dels, adds=op.adds,
                                          actor=self.world.convention.actor_of(op)),
            "step": self.step,
            "plans_remaining": self.plans_remaining,
            "done": self.done,
            "note": (
                "no plan survives from this world - the level cannot be completed from here"
                if self.plans_remaining == 0 else
                f"re-planned from the new world: {self.plans_remaining} plans remain"
            ),
            "observation": self.observe(),
        }

    def undo(self) -> Dict[str, Any]:
        if not self._undo:
            return {"undone": False, "reason": "nothing to undo", "step": self.step}
        self._restore(self._undo.pop())
        self._write_playthrough()
        return {"undone": True, "step": self.step, "observation": self.observe()}

    # ------------------------------------------------------------ afterwards

    def _finished_plans(self) -> List[int]:
        children = self._children()
        if FINISHED in children:
            return sorted(children[FINISHED].plan_indices)
        return []

    def explain(self) -> Dict[str, Any]:
        """After the fact: what was reached, what was missed, and what the
        planner would have offered at every decision."""
        all_labels = list(self.origin_labels)
        for cls in self.world.classes:
            if cls.label not in all_labels:
                all_labels.append(cls.label)
        finished = self._finished_plans()
        surviving = self.world.trie.surviving(self.prefix)
        reached = self.world.labels(finished) if finished else []
        reached_class = reached[0] if reached else None
        still_open = self.world.labels(surviving) if not finished else []
        missed = [label for label in all_labels if label not in reached and label not in still_open]
        decisions = []
        for record in self.steps:
            decisions.append({
                "depth": record["depth"],
                "chosen": record["chosen"],
                "forced": record["forced"],
                "alternatives": record["alternatives"],
            })
        return {
            "level": self.level_id,
            "goal": self.goal,
            "done": self.done,
            "replanned": self.replanned,
            "reached_class": reached_class,
            "reached_plan_index": finished[0] if finished else None,
            "still_open_classes": still_open,
            "missed_classes": missed,
            "all_classes": all_labels,
            "plans_remaining": self.plans_remaining,
            "decisions": decisions,
            "operators": [op.text for op in self.walk],
        }

    def state(self) -> Dict[str, Any]:
        return {
            "level": self.level_id,
            "step": self.step,
            "done": self.done,
            "plans_remaining": self.plans_remaining,
            "truncated": self.truncated,
            "operators": [op.text for op in self.walk],
            "facts": sorted(self.facts),
        }

    # ----------------------------------------------------------- recording

    def _observed_compact(self) -> Dict[str, Any]:
        return {
            "location": self._where(self.player),
            "companions": {c: self._where(c) for c in self._cast("companion")},
            "enemies": {e: self._where(e) for e in self._cast("enemy")},
        }

    def playthrough(self) -> Dict[str, Any]:
        finished = self._finished_plans()
        return {
            "level": self.level_id,
            "goal": self.goal,
            "started": self.started,
            "steps": self.steps,
            "final_class": (self.world.labels(finished) or [None])[0],
            "plan_index": finished[0] if finished else None,
            "operators": [op.text for op in self.walk],
            "done": self.done,
            "replanned": self.replanned,
            "plans_remaining": self.plans_remaining,
        }

    def _write_playthrough(self) -> None:
        try:
            os.makedirs(os.path.dirname(self._playthrough_path), exist_ok=True)
            with open(self._playthrough_path, "w", encoding="utf-8") as f:
                json.dump(self.playthrough(), f, indent=2)
        except OSError:
            pass

    @property
    def playthrough_path(self) -> str:
        return self._playthrough_path


# --------------------------------------------------------------------------
# Blind play
# --------------------------------------------------------------------------

GIVE_UP = "give_up"

# The guards on the searches. The planner cannot be interrupted, so the caps
# bound what is asked of it rather than how long it may run.
BLIND_CAPS: Dict[str, Any] = {
    # Legal actions kept per state; beyond it the list is cut and flagged truncated.
    "max_actions": 200,
    # Candidate calls tried one by one when a verb's search aborts on an operator error.
    "max_fallback_candidates": 300,
    # The dead-end check starts by planning the level goal from the current state; it
    # is switched off for the session once one such planning takes longer than this.
    "plan_check_time_cap_s": 2.0,
    # Where the strategies have no plan, the legal actions are searched for a win
    # before a dead end is called: at most this many worlds, for at most this long.
    "search_max_states": 2000,
    "search_time_cap_s": 3.0,
    # Reducing a win to the actions it needed: skipped above this many moves,
    # stopped (and reported partial) after this long; runs of up to this many
    # consecutive actions are dropped together.
    "minimize_max_moves": 120,
    "minimize_time_cap_s": 5.0,
    "minimize_max_run": 4,
    # States remembered per level (actions, won, winnable); cleared when full.
    "state_cache_size": 50000,
}

# The verbs a player does, from docs/authoring/vocabulary.md, each with the
# if() that lists its candidate arguments (?x1.. are the verb's arguments).
# Operators are effect-only and a verb checks only its own state, so who may
# be the actor (a companion) and what kind of thing each argument is are
# stated here; the verb's own methods then decide whether the call has a plan.
_DEFAULT_VERBS: List[Tuple[str, int, str]] = [
    ("goToLocation", 2, "companion(?x1), location(?x2)"),
    ("reachLocation", 2, "companion(?x1), location(?x2)"),
    ("useSkillOnTarget", 3, "companion(?x1), hasSkill(?x1, ?x2), funBlindAgent(?x3)"),
    ("getAggro", 2, "enemy(?x1), companion(?x2)"),
    ("getSkillFrom", 3, "companion(?x1), canGetSkillFrom(?x2, ?x3)"),
    ("forceMove", 3, "companion(?x1), funBlindMovable(?x2), \\==(?x1, ?x2), location(?x3)"),
    ("pressPlate", 2, "companion(?x1), funBlindPlate(?x2)"),
    ("leavePlate", 1, "companion(?x1)"),
]
# One link at a time, only where the ruleset has no verb that goes to a location.
# crossLink does not check where its actor stands (its caller does), so the
# candidates do.
_STEP_VERB: Tuple[str, int, str] = (
    "crossLink", 3, "companion(?x1), at(?x1, ?x2), linked(?x2, ?x3)"
)
_MOVE_VERBS = ("goToLocation/2", "reachLocation/2")

# Argument kinds a level may name in `funAction(verb(kind, kind))`. Any other
# kind is taken as a unary predicate of the ruleset (companion, enemy, location...).
_KIND_PREDICATES = {
    "agent": "funBlindAgent",
    "movable": "funBlindMovable",
    "skill": "funBlindSkill",
    "plate": "funBlindPlate",
    "entity": "funBlindEntity",
    "any": "funBlindEntity",
}

_BLIND_HELPERS = """
funBlindAgent(?x) :- companion(?x).
funBlindAgent(?x) :- enemy(?x).
funBlindAgent(?x) :- neutral(?x).
funBlindMovable(?x) :- funBlindAgent(?x).
funBlindMovable(?x) :- object(?x).
funBlindSkill(?x) :- hasSkill(?w, ?x).
funBlindSkill(?x) :- canGetSkillFrom(?o, ?x).
funBlindPlate(?x) :- plateOpens(?x, ?d).
funBlindEntity(?x) :- funBlindMovable(?x).
funBlindEntity(?x) :- location(?x).
funBlindEntity(?x) :- funBlindSkill(?x).
funBlindEntity(?x) :- funBlindPlate(?x).
opFunBlindCall(?c) :- del(), add().
opFunBlindWon() :- del(), add().
"""

# Facts the blind observation turns into its structured view; the rest are
# listed as they are. `fun*` facts are the designer's notes and never shown.
_OBSERVED_FUNCTORS = {
    "companion", "enemy", "neutral", "object", "location", "at", "hasTag", "hasSkill",
    "hasAggro", "vulnerableToLocationCombo", "immune", "static", "canGetSkillFrom",
    "canFillHole", "locationCanApplyTag", "linked", "blockedLink", "locked", "plateOpens",
    "onPlate", "skillAppliesTag", "skillHasTag",
}


class BlindModeRefusal(RuntimeError):
    """Asked for the planner's view while a blind session is still being played."""


@dataclass
class _Verb:
    name: str
    arity: int
    generator: str          # the if() that lists candidate arguments
    source: str             # "declared", "default" or "untyped"

    @property
    def signature(self) -> str:
        return f"{self.name}/{self.arity}"

    def call(self) -> str:
        return f"{self.name}({', '.join(f'?x{i + 1}' for i in range(self.arity))})"


@dataclass
class _BlindAction:
    id: str                 # what the player passes to act()
    call: str               # the grounded verb call
    verb: str
    args: List[str]
    actor: Optional[str]
    ops: List[Tuple[str, str]]   # (operator text, signature), the call's plan
    dels: List[str]
    adds: List[str]

    @property
    def op_names(self) -> Tuple[str, ...]:
        return tuple(sig.split("/")[0] for _text, sig in self.ops)


@dataclass
class _StateInfo:
    won: bool
    actions: List[_BlindAction] = field(default_factory=list)
    truncated: bool = False
    notes: List[str] = field(default_factory=list)
    plan: Optional[bool] = None          # the strategies plan the goal from here
    plan_checked: bool = False
    reach: Optional[str] = None          # "win", "none" or "capped": see _search


def _solutions(raw: Optional[str]) -> List[List[Any]]:
    """`FindAllPlans` JSON -> the list of plans (empty when there is none)."""
    if not raw:
        return []
    data = json.loads(raw)
    if not data or not isinstance(data[0], list):
        return []
    return data


def _op(term: Any) -> Tuple[str, str]:
    """A planner JSON term -> (normalized text, name/arity)."""
    from indhtnpy import termToString  # the bindings are loaded by now
    text = normalize_fact(termToString(term))
    if isinstance(term, dict):
        name = next(iter(term))
        return text, f"{name}/{len(term[name])}"
    return text, f"{text}/0"


def _inner(fact: str) -> str:
    """`funWin(hasTag(gob,dead))` -> `hasTag(gob,dead)`."""
    return fact[fact.find("(") + 1: fact.rfind(")")]


class BlindLevelSession(LevelSession):
    """One mind plays every companion, without the plans.

    The actions are the grounded calls of the level's player verbs
    (`funAction` facts, or the vocabulary's when none is declared) that have a
    plan and change the state. Taking one applies that plan, so what follows
    from it (enemies following, location tags landing) happens as the ruleset
    says. The win is a state condition (`funWin` facts, or derived from the
    goal). After each action the level goal is planned again from the new
    state; a state with no plan is a dead end, which is logged and not told.
    """

    blind = True

    def __init__(
        self,
        level: str,
        cfg: Optional[Config] = None,
        playthrough_dir: Optional[str] = None,
        win: Optional[Sequence[str]] = None,
        verbs: Optional[Sequence[str]] = None,
        player: str = "",
        record: bool = True,
        caps: Optional[Dict[str, Any]] = None,
        template: Optional["BlindLevelSession"] = None,
    ):
        if template is None:
            # Plans the level once: the plan set a win is compared with, the
            # operators' effects, and the facts the world starts from.
            super().__init__(level, cfg, playthrough_dir)
            space = self.world.space
            templates = collect_operator_templates(space.sources)
            self._op_signatures: Set[str] = set(templates)
            self._effectful: Set[str] = {
                sig for sig, tmpl in templates.items() if tmpl.dels or tmpl.adds
            }
            self._origin_order: List[str] = [normalize_fact(f) for f in space.facts_used]
            self._start_facts: FrozenSet[str] = frozenset(self.facts)
            self._start_level_facts: FrozenSet[str] = frozenset(self.level_facts)
            self.caps: Dict[str, Any] = dict(BLIND_CAPS)
            self.caps.update(caps or {})
            self.verb_notes: List[str] = []
            self.objective, self.objective_text, self.objective_source = self._resolve_win(win)
            self.verbs = self._resolve_verbs(verbs)
            self._extra_source = self._build_extra_source()
            self._cache: Dict[FrozenSet[str], _StateInfo] = {}
        else:
            # Another session of the same level: share what loading computed.
            for name in ("cfg", "spec", "level_id", "player", "world", "goal", "origin_labels",
                         "_op_signatures", "_effectful", "_origin_order", "_start_facts",
                         "_start_level_facts", "caps", "verb_notes", "objective",
                         "objective_text", "objective_source", "verbs", "_extra_source",
                         "_cache"):
                setattr(self, name, getattr(template, name))
            self.facts = set(self._start_facts)
            self.level_facts = set(self._start_level_facts)
            self._playthrough_dir = playthrough_dir or template._playthrough_dir
            stamp = _dt.datetime.now().strftime("%Y%m%dT%H%M%S_%f")
            self._playthrough_path = os.path.join(
                self._playthrough_dir, self.level_id, f"{stamp}.json")
            self.started = _dt.datetime.now().isoformat(timespec="seconds")

        self.player_label = player
        self.record = record
        self.won = False
        self.gave_up = False
        self.moves = 0                      # actions taken, undone ones included
        self.undos = 0
        self.dead_ends_entered = 0
        self.moves_to_first_win: Optional[int] = None
        self.classification: Optional[Dict[str, Any]] = None
        self.events: List[Dict[str, Any]] = []
        self.session_notes: List[str] = []
        self._path: List[_BlindAction] = []
        self._blind_undo: List[Tuple[Set[str], Set[str], List[_BlindAction], Any]] = []
        self._plan_check_enabled = True
        self.dead_ends_proven = 0
        self.off_plan_moves = 0             # moves into a world the strategies cannot plan from, though it can be won

        # (the strategies plan from here, a win is reachable, "proven"/"suspected" dead end)
        self._verdict = self._judge()
        self.plan_at_start, self.winnable_at_start, _dead = self._verdict
        if self._info().won:
            self.session_notes.append("the win condition already holds at the start")
            self.won = True
            self.moves_to_first_win = 0
        self._write_playthrough()

    # ---------------------------------------------------- what the level says

    def _resolve_win(self, override: Optional[Sequence[str]]) -> Tuple[List[str], List[str], str]:
        """(queries that must all hold, the same in words, where they come from)."""
        if override:
            queries = [normalize_fact(q.strip().rstrip(".")) for q in override]
            return queries, [narrate_fact(q) for q in queries], "argument"
        declared = [_inner(f) for f in self._origin_order if f.startswith("funWin(")]
        if declared:
            return declared, [narrate_fact(q) for q in declared], "declared"
        name, args = parse_term(self.goal)
        derived = "derived from the goal"
        if name == "defeat" and len(args) == 1:
            return [f"hasTag({args[0]},dead)"], [f"{args[0]} has dead"], derived
        if name == "clearLocation" and len(args) == 1:
            return ([f"not(enemy(?funE),at(?funE,{args[0]}),not(hasTag(?funE,dead)))"],
                    [f"every enemy at {args[0]} has dead"], derived)
        if name == "everyoneReaches" and len(args) == 1:
            return ([f"not(companion(?funC),not(at(?funC,{args[0]})))"],
                    [f"every companion is at {args[0]}"], derived)
        raise ValueError(
            f"blind mode needs a win condition and the goal {self.goal} does not give one: "
            f"declare funWin(<query>) facts in the level, e.g. funWin(hasTag(gob, dead)). "
            f"(every funWin must hold), or pass win=[...]"
        )

    def _resolve_verbs(self, override: Optional[Sequence[str]]) -> List[_Verb]:
        defined = set(self.world.space.method_layer)
        defaults = {f"{n}/{a}": gen for n, a, gen in _DEFAULT_VERBS + [_STEP_VERB]}
        declared = [normalize_fact(v.strip().rstrip(".")) for v in override] if override else [
            _inner(f) for f in self._origin_order if f.startswith("funAction(")
        ]
        verbs: List[_Verb] = []
        if declared:
            for item in declared:
                name, kinds = parse_term(item)
                if kinds:
                    sig = f"{name}/{len(kinds)}"
                    if sig not in defined:
                        raise ValueError(f"funAction({item}): the ruleset has no method {sig}")
                    generator = ", ".join(
                        f"{_KIND_PREDICATES.get(kind, kind)}(?x{i + 1})"
                        for i, kind in enumerate(kinds)
                    )
                    verbs.append(_Verb(name, len(kinds), generator, "declared"))
                    continue
                arities = sorted(int(s.split("/")[1]) for s in defined if s.split("/")[0] == name)
                if not arities:
                    raise ValueError(f"funAction({item}): the ruleset has no method {name}")
                for arity in arities:
                    sig = f"{name}/{arity}"
                    if sig in defaults:
                        verbs.append(_Verb(name, arity, defaults[sig], "declared"))
                    else:
                        generator = ", ".join(f"funBlindEntity(?x{i + 1})" for i in range(arity))
                        verbs.append(_Verb(name, arity, generator, "untyped"))
                        self.verb_notes.append(
                            f"{sig} is not a vocabulary verb and funAction({name}) gives no "
                            f"argument kinds: every entity is tried in every argument. Declare "
                            f"funAction({name}(companion, ...)) to say what each one is."
                        )
            return verbs

        for name, arity, generator in _DEFAULT_VERBS:
            if f"{name}/{arity}" in defined:
                verbs.append(_Verb(name, arity, generator, "default"))
        if not any(sig in defined for sig in _MOVE_VERBS):
            name, arity, generator = _STEP_VERB
            if f"{name}/{arity}" in defined:
                verbs.append(_Verb(name, arity, generator, "default"))
        if not verbs:
            raise ValueError(
                "blind mode needs the player's verbs and this ruleset has none of the "
                "vocabulary's (goToLocation, useSkillOnTarget, getAggro, getSkillFrom, forceMove, "
                "pressPlate, leavePlate, reachLocation): declare funAction(<verb>) facts in the "
                "level, e.g. funAction(taunt(companion, enemy))., or pass verbs=[...]"
            )
        self.verb_notes.append(
            "no funAction fact in the level: the vocabulary's verbs that this ruleset defines "
            "were used (" + ", ".join(v.signature for v in verbs) + ")"
        )
        return verbs

    def _build_extra_source(self) -> str:
        """The probe compiled next to the level: one task whose plans are the legal
        actions (each starts with a marker naming its call), and the win checks."""
        lines = [_BLIND_HELPERS]
        for i, verb in enumerate(self.verbs):
            call = verb.call()
            for task in ("funBlindProbe()", f"funBlindVerb{i}()"):
                lines.append(f"{task} :- if({verb.generator}), do(opFunBlindCall({call}), {call}).")
            lines.append(f"funBlindCand{i}() :- if({verb.generator}), do(opFunBlindCall({call})).")
        for i, query in enumerate(self.objective):
            lines.append(f"funBlindWon{i}() :- if({query}), do(opFunBlindWon()).")
        return "\n".join(lines) + "\n"

    # ------------------------------------------------------------- the planner

    def _ordered(self, level_facts: Set[str]) -> List[str]:
        """The level's facts in the order the author wrote them, new ones after."""
        kept = [f for f in self._origin_order if f in level_facts]
        return kept + sorted(level_facts - set(kept))

    def _planner(self, level_facts: Set[str]):
        """A fresh planner on this world. Never reused across worlds: a search
        that finds no plan can leave the rule set locked against compiling."""
        builder = LevelPlanner(
            self.spec, memory_budget=self.cfg.cap("memory_budget_bytes", 0) or 0)
        planner, _loader = builder.build(facts=self._ordered(level_facts))
        error = planner.HtnCompileCustomVariables(self._extra_source)
        if error:
            raise ExtractError(f"Compile error in the blind probe: {error}")
        return planner

    def _holds(self, planner) -> bool:
        """Every win condition holds in the planner's current state."""
        for i in range(len(self.objective)):
            error, raw = planner.FindAllPlansCustomVariables(f"funBlindWon{i}().")
            if error:
                raise ExtractError(f"win condition {self.objective[i]}: {error}")
            if not _solutions(raw):
                return False
        return True

    @staticmethod
    def _full_facts(planner) -> Set[str]:
        error, raw = planner.GetStateFacts()
        if error:
            raise ExtractError(f"Could not read state facts: {error}")
        return {normalize_fact(f) for f in json.loads(raw)}

    def _read_actions(self, planner, raw: Optional[str], full: Set[str],
                      call: Optional[str] = None) -> List[_BlindAction]:
        """The plans of a probe search as actions. Each plan's outcome is the
        planner's own (`GetSolutionFacts`); a plan that changes nothing is dropped."""
        companions = {parse_term(f)[1][0] for f in full if f.startswith("companion(")}
        out: List[_BlindAction] = []
        for index, solution in enumerate(_solutions(raw)):
            terms = list(solution)
            this_call = call
            if this_call is None:
                marker = terms.pop(0)
                this_call = _op(marker["opFunBlindCall"][0])[0]
            error, after_raw = planner.GetSolutionFacts(index)
            if error:
                continue
            after = {normalize_fact(f) for f in json.loads(after_raw)}
            dels, adds = sorted(full - after), sorted(after - full)
            if not dels and not adds:
                continue
            verb, args = parse_term(this_call)
            actor = next((a for a in args if a in companions), None)
            out.append(_BlindAction(
                id=this_call, call=this_call, verb=verb, args=args, actor=actor,
                ops=[_op(t) for t in terms], dels=dels, adds=adds,
            ))
        return out

    def _probe(self, level_facts: Set[str]) -> Tuple[bool, List[_BlindAction], List[str], Any]:
        """(won, legal actions, notes, planner) for one world."""
        notes: List[str] = []
        planner = self._planner(level_facts)
        if self._holds(planner):
            return True, [], notes, planner
        full = self._full_facts(planner)
        error, raw = planner.FindAllPlansCustomVariables("funBlindProbe().")
        if not error:
            return False, self._read_actions(planner, raw, full), notes, planner

        # An operator error (a del of a missing fact, an add of a present one)
        # aborts a whole search. Ask verb by verb, then call by call, so one
        # unguarded call does not hide the others.
        actions: List[_BlindAction] = []
        for i, verb in enumerate(self.verbs):
            one = self._planner(level_facts)
            error, raw = one.FindAllPlansCustomVariables(f"funBlindVerb{i}().")
            if not error:
                actions += self._read_actions(one, raw, full)
                continue
            lister = self._planner(level_facts)
            error, raw = lister.FindAllPlansCustomVariables(f"funBlindCand{i}().")
            candidates = [_op(s[0]["opFunBlindCall"][0])[0] for s in _solutions(raw)]
            cap = int(self.caps["max_fallback_candidates"])
            dropped = 0
            for candidate in dict.fromkeys(candidates[:cap]):
                single = self._planner(level_facts)
                error, raw = single.FindAllPlansCustomVariables(candidate + ".")
                if error:
                    dropped += 1
                    continue
                actions += self._read_actions(single, raw, full, call=candidate)
            notes.append(
                f"{verb.signature}: {dropped} of {min(len(candidates), cap)} candidate calls abort "
                f"on an operator error and are not offered (the verb does not guard them)"
                + (f"; {len(candidates) - cap} candidates beyond the cap were not tried"
                   if len(candidates) > cap else "")
            )
        return False, actions, notes, None

    def _name_actions(self, actions: List[_BlindAction]) -> Tuple[List[_BlindAction], bool]:
        """Drop repeats, give the ways of one call their own ids, apply the cap."""
        seen: Set[Tuple[str, Tuple[str, ...]]] = set()
        unique: List[_BlindAction] = []
        for action in actions:
            key = (action.call, tuple(text for text, _sig in action.ops))
            if key not in seen:
                seen.add(key)
                unique.append(action)
        count = Counter(a.call for a in unique)
        numbering: Dict[str, int] = {}
        for action in unique:
            if count[action.call] > 1:
                numbering[action.call] = numbering.get(action.call, 0) + 1
                action.id = f"{action.call}#{numbering[action.call]}"
        cap = int(self.caps["max_actions"])
        return unique[:cap], len(unique) > cap

    def _expand(self, level_facts: Set[str], want_plan: bool = False) -> _StateInfo:
        """What a world offers: won or not, its legal actions and, when asked,
        whether the strategies still plan the goal from it. Cached per world,
        shared by the level's sessions."""
        key = frozenset(level_facts)
        info = self._cache.get(key)
        planner = None
        if info is None:
            won, actions, notes, planner = self._probe(set(level_facts))
            actions, truncated = self._name_actions(actions)
            info = _StateInfo(won=won, actions=actions, truncated=truncated, notes=notes)
            if len(self._cache) >= int(self.caps["state_cache_size"]):
                self._cache.clear()
            self._cache[key] = info
        if want_plan and not info.plan_checked and self._plan_check_enabled:
            if info.won:
                info.plan = True
            else:
                planner = planner or self._planner(set(level_facts))
                started = time.perf_counter()
                error, raw = planner.FindAllPlansCustomVariables(self.goal.rstrip(".") + ".")
                elapsed = time.perf_counter() - started
                info.plan = None if error else bool(_solutions(raw))
                if error:
                    info.notes.append(f"the goal could not be planned from here: {error}")
                if elapsed > float(self.caps["plan_check_time_cap_s"]):
                    self._plan_check_enabled = False
                    self.session_notes.append(
                        f"dead-end check switched off: planning the goal took {elapsed:.1f}s "
                        f"(cap {self.caps['plan_check_time_cap_s']}s); later moves log "
                        f"winnable_after=null"
                    )
            info.plan_checked = True
        return info

    def _info(self) -> _StateInfo:
        return self._expand(self.level_facts)

    def _search(self, start: FrozenSet[str]) -> str:
        """Can a win still be reached through legal actions? Breadth-first over
        the worlds the actions lead to: "win" (one is reachable), "none" (every
        reachable world was tried: a proven dead end) or "capped" (the search
        stopped at its cap without finding one)."""
        deadline = time.perf_counter() + float(self.caps["search_time_cap_s"])
        budget = int(self.caps["search_max_states"])
        parent: Dict[FrozenSet[str], Optional[FrozenSet[str]]] = {start: None}
        seen: Dict[FrozenSet[str], _StateInfo] = {}
        queue: List[FrozenSet[str]] = [start]
        complete = True
        head = 0
        while head < len(queue):
            state = queue[head]
            head += 1
            info = seen[state] = self._expand(set(state))
            if info.won or info.reach == "win" or info.plan is True:
                cursor: Optional[FrozenSet[str]] = state
                while cursor is not None:
                    seen[cursor].reach = "win"
                    cursor = parent[cursor]
                return "win"
            if info.reach == "none":
                continue
            complete = complete and not info.truncated
            for action in info.actions:
                child = frozenset((state - set(action.dels)) | set(action.adds))
                if child not in parent:
                    parent[child] = state
                    queue.append(child)
            if head < len(queue) and (head >= budget or time.perf_counter() > deadline):
                return "capped"
        if not complete:
            return "capped"         # a cut action list may hide the way out
        for info in seen.values():
            info.reach = "none"
        return "none"

    def _judge(self, inherited: Optional[str] = None) -> Tuple[Optional[bool], Optional[bool], Optional[str]]:
        """The current world, silently: (the strategies still have a plan, a win
        is still reachable, "proven" or "suspected" when it is a dead end).

        A plan means winnable. No plan does not mean lost: the strategies plan
        from the start of a level and may not plan from the middle of one, so
        the legal actions are searched before a dead end is called. A world
        inside a suspected dead end stays suspected without a new search."""
        info = self._expand(self.level_facts, want_plan=True)
        if info.won:
            return True, True, None
        if not info.plan_checked:
            return None, None, None
        if info.plan is True:
            info.reach = "win"
            return True, True, None
        if info.reach is None:
            if inherited == "suspected":
                # Not remembered: reached another way, this world gets its own search.
                return info.plan, None, "suspected"
            info.reach = self._search(frozenset(self.level_facts))
        if info.reach == "win":
            return info.plan, True, None
        if info.reach == "none":
            return info.plan, False, "proven"
        return info.plan, None, "suspected"

    # ------------------------------------------------------------- properties

    @property
    def finished(self) -> bool:
        return self.won or self.gave_up

    @property
    def done(self) -> bool:
        return self.finished

    @property
    def step(self) -> int:
        return len(self._path)

    # --------------------------------------------------------------- the view

    def observe(self) -> Dict[str, Any]:
        """The state, and nothing of the plans: no intentions, no hints."""
        by: Dict[str, List[List[str]]] = {}
        other: List[str] = []
        for fact in self._ordered(self.facts):
            name, args = _fact_args(fact)
            if name in _OBSERVED_FUNCTORS:
                by.setdefault(name, []).append(args)
            elif not name.startswith("fun"):
                other.append(fact)

        def pairs(functor: str, key: str, index: int = 0, value: int = 1) -> List[str]:
            return [a[value] for a in by.get(functor, []) if len(a) > max(index, value) and a[index] == key]

        def where(entity: str) -> Optional[str]:
            found = pairs("at", entity)
            return found[0] if found else None

        def unary(functor: str) -> List[str]:
            return [a[0] for a in by.get(functor, []) if len(a) == 1]

        companions = [{
            "name": c, "location": where(c), "tags": pairs("hasTag", c),
            "skills": pairs("hasSkill", c), "on_plate": (pairs("onPlate", c) or [None])[0],
        } for c in unary("companion")]
        others = []
        for kind in ("enemy", "neutral"):
            for e in unary(kind):
                others.append({
                    "name": e, "kind": kind, "location": where(e), "tags": pairs("hasTag", e),
                    "skills": pairs("hasSkill", e), "after": pairs("hasAggro", e),
                    "weak_to": [{"location_tag": a[1], "skill_tag": a[2]}
                                for a in by.get("vulnerableToLocationCombo", [])
                                if len(a) == 3 and a[0] == e],
                    "immune_to": pairs("immune", e), "static": e in unary("static"),
                })
        objects = [{
            "name": o, "location": where(o), "grants": pairs("canGetSkillFrom", o),
            "fills_holes": o in unary("canFillHole"), "static": o in unary("static"),
            "on_plate": (pairs("onPlate", o) or [None])[0],
        } for o in unary("object")]
        locations = [{
            "name": loc, "gives": pairs("locationCanApplyTag", loc),
            "here": [a[0] for a in by.get("at", []) if len(a) == 2 and a[1] == loc],
        } for loc in unary("location")]
        links, seen = [], set()
        locked = set(unary("locked"))
        blockers = {(a[0], a[1]): a[2] for a in by.get("blockedLink", []) if len(a) == 3}
        for a in by.get("linked", []):
            if len(a) != 2 or (a[1], a[0]) in seen:
                continue
            seen.add((a[0], a[1]))
            blocker = blockers.get((a[0], a[1])) or blockers.get((a[1], a[0]))
            link: Dict[str, Any] = {"between": [a[0], a[1]], "blocker": blocker}
            if blocker and blocker.startswith("door("):
                link["locked"] = _inner(blocker) in locked
            links.append(link)
        plates = [{
            "name": a[0], "location": where(a[0]), "opens": a[1],
            "held_by": pairs("onPlate", a[0], index=1, value=0),
        } for a in by.get("plateOpens", []) if len(a) == 2]
        skills: Dict[str, Dict[str, List[str]]] = {}
        for functor, slot in (("skillAppliesTag", "applies"), ("skillHasTag", "properties")):
            for a in by.get(functor, []):
                if len(a) == 2:
                    skills.setdefault(a[0], {"applies": [], "properties": []})[slot].append(a[1])
        return {
            "level": self.level_id,
            "mode": "blind",
            "move": self.moves,
            "objective": list(self.objective_text),
            "you_control": [c["name"] for c in companions],
            "companions": companions,
            "others": others,
            "objects": objects,
            "locations": locations,
            "links": links,
            "plates": plates,
            "skills": skills,
            "other_facts": other,
            "won": self.won,
            "done": self.finished,
        }

    # ---------------------------------------------------------------- actions

    def actions(self) -> List[Dict[str, Any]]:
        """Every legal action, winning or not. Empty once the session is finished."""
        if self.finished:
            return []
        out: List[Dict[str, Any]] = []
        for action in self._info().actions:
            item: Dict[str, Any] = {"action": action.id, "actor": action.actor, "verb": action.verb}
            if action.id != action.call:
                item["how"] = list(action.op_names)     # the ways of one call differ by what is done
            out.append(item)
        return out

    def _find(self, action: str, legal: Sequence[_BlindAction]) -> Optional[_BlindAction]:
        wanted = normalize_fact(action.strip().rstrip("."))
        for candidate in legal:
            if candidate.id == wanted:
                return candidate
        return None

    def act(self, action: str, force: bool = False) -> Dict[str, Any]:
        """Take one legal action, or `give_up`. Nothing can be forced: every
        legal action is already offered."""
        if self.finished:
            return {"accepted": False, "done": True, "won": self.won,
                    "reason": "the session is finished; load the level again to play another"}
        if action.strip() == GIVE_UP:
            self.gave_up = True
            self.events.append({"type": "give_up", "depth": len(self._path)})
            self._write_playthrough()
            return {"accepted": True, "done": True, "won": False, "gave_up": True,
                    "move": self.moves}

        info = self._info()
        chosen = self._find(action, info.actions)
        if chosen is None:
            variants = [a.id for a in info.actions
                        if a.call == normalize_fact(action.strip().rstrip("."))]
            reason = (f"{action} can be done in several ways here: pick one of {variants}"
                      if variants else f"{action} is not a legal action here")
            return {"accepted": False, "forced": False, "reason": reason,
                    "legal": [a.id for a in info.actions]}

        _plan_before, winnable_before, dead_before = self._verdict
        self._blind_undo.append(
            (set(self.facts), set(self.level_facts), list(self._path), self._verdict))
        for target in (self.facts, self.level_facts):
            target.difference_update(chosen.dels)
            target.update(chosen.adds)
        self._path.append(chosen)
        self.moves += 1

        # Silent: none of this is in what the player is told.
        self._verdict = plan, winnable, dead = self._judge(inherited=dead_before)
        won = self._info().won
        entered = winnable_before is True and dead is not None
        if entered:
            self.dead_ends_entered += 1
            self.dead_ends_proven += dead == "proven"
        if plan is False and winnable is True and not won:
            self.off_plan_moves += 1
        self.events.append({
            "type": "act", "move": self.moves, "depth": len(self._path),
            "action": chosen.id, "actor": chosen.actor,
            "legal_actions": len(info.actions),
            "operators": [text for text, _sig in chosen.ops],
            "plan_after": plan,             # the strategies still plan the goal from here
            "winnable_after": winnable,     # true, false (proven dead end) or null (suspected, or not checked)
            "dead_end": dead,
            "dead_end_entered": entered,
            "won_after": won,
        })
        if won:
            self.won = True
            self.moves_to_first_win = self.moves
            self.classification = self._classify(
                won_from_suspected_dead_end=dead_before is not None)
        self._write_playthrough()
        return {
            "accepted": True, "forced": False,
            "move": self.moves,
            "happened": [narrate_operator(text) for text, _sig in chosen.ops],
            "changes": narrate_effects(chosen.dels, chosen.adds),
            "won": self.won,
            "done": self.finished,
            "observation": self.observe(),
        }

    def undo(self) -> Dict[str, Any]:
        if self.finished:
            return {"undone": False, "reason": "the session is finished", "step": self.step,
                    "observation": self.observe()}
        if not self._blind_undo:
            return {"undone": False, "reason": "nothing to undo", "step": self.step,
                    "observation": self.observe()}
        undid = self._path[-1].id
        self.facts, self.level_facts, self._path, self._verdict = self._blind_undo.pop()
        self.undos += 1
        self.events.append({"type": "undo", "undid": undid, "depth": len(self._path)})
        self._write_playthrough()
        return {"undone": True, "undid": undid, "step": self.step, "observation": self.observe()}

    # ------------------------------------------------------------- afterwards

    def _effect_ops(self, ops: Sequence[Tuple[str, str]]) -> Counter:
        """The operators that change the state, as a multiset. No-op operators
        (`opUseSkill`, the "already true" ones) say nothing about who did what."""
        return Counter(
            text for text, sig in ops
            if sig in self._effectful or sig not in self._op_signatures
        )

    def _replay(
        self, actions: Sequence[_BlindAction]
    ) -> Optional[Tuple[List[_BlindAction], List[Tuple[str, str]]]]:
        """Play a sequence of calls from the start on one planner, up to the
        first win. Returns the calls that got there, without the loops (calls
        that only led back to a world already seen), and the operators they
        took; None if a call has no plan or the win never holds."""
        planner = self._planner(set(self._start_level_facts))
        states: List[FrozenSet[str]] = [frozenset(self._full_facts(planner))]
        kept: List[_BlindAction] = []
        ops: List[List[Tuple[str, str]]] = []
        for action in actions:
            error, raw = planner.FindAllPlansCustomVariables(action.call + ".")
            plans = _solutions(raw) if not error else []
            if not plans:
                return None
            index = 0
            for i, plan in enumerate(plans):
                if tuple(_op(t)[1].split("/")[0] for t in plan) == action.op_names:
                    index = i
                    break
            if not planner.ApplySolution(index):
                return None
            state = frozenset(self._full_facts(planner))
            if state in states:
                back = states.index(state)
                del states[back + 1:], kept[back:], ops[back:]
                continue
            states.append(state)
            kept.append(action)
            ops.append([_op(t) for t in plans[index]])
            if self._holds(planner):
                return kept, [op for step in ops for op in step]
        return None

    def _essential(self) -> Tuple[List[_BlindAction], Optional[List[Tuple[str, str]]], str]:
        """The win, reduced to the actions it needed: loops are cut, then each
        action, and each run of a few actions, is dropped in turn and stays
        dropped when the rest still wins."""
        path = list(self._path)
        if len(path) > int(self.caps["minimize_max_moves"]):
            return path, None, "skipped"
        replayed = self._replay(path)
        if replayed is None:
            self.session_notes.append("the path does not replay to a win on a fresh planner; "
                                      "the win is classified on the whole path")
            return path, None, "skipped"
        path, ops = replayed
        deadline = time.perf_counter() + float(self.caps["minimize_time_cap_s"])
        changed = True
        while changed:
            changed = False
            for width in range(1, int(self.caps["minimize_max_run"]) + 1):
                for i in range(len(path) - width, -1, -1):
                    if time.perf_counter() > deadline:
                        return path, ops, "partial"
                    if i + width > len(path):
                        continue
                    shorter = self._replay(path[:i] + path[i + width:])
                    if shorter is not None and len(shorter[0]) < len(path):
                        path, ops = shorter
                        changed = True
                if changed:
                    break       # single actions first, again, before longer runs
        return path, ops, "full"

    def _classify(self, won_from_suspected_dead_end: bool = False) -> Dict[str, Any]:
        """Is this win one the strategies produce? The essential actions'
        state-changing operators are compared, as a multiset, with each plan's.
        The way is the matched plan's class: the level's `funWay` label where it
        declares its ways, the strategy the plan chose otherwise."""
        essential, ops, minimized = self._essential()
        if ops is None:
            ops = [op for action in essential for op in action.ops]
        mine = self._effect_ops(ops)
        space = self.world.space
        way: Optional[str] = None
        nearest: Tuple[float, Optional[str]] = (0.0, None)
        for plan in space.plans:
            theirs = self._effect_ops(
                [(normalize_fact(op.text), op.signature) for op in plan.operators])
            label = self.world.class_of.get(plan.index)
            if theirs == mine:
                way = label
                nearest = (1.0, label)
                break
            union = sum((mine | theirs).values())
            overlap = sum((mine & theirs).values()) / union if union else 0.0
            if overlap > nearest[0]:
                nearest = (overlap, label)
        actors = list(dict.fromkeys(a.actor for a in essential if a.actor))
        on_path = list(dict.fromkeys(a.actor for a in self._path if a.actor))
        verdict: Dict[str, Any] = {
            "way": way,
            "match": "exact" if way else "none",
            "unintended_win": way is None,
            "actors": actors,
            "actor_count": len(actors),
            "solo": len(actors) == 1,
            "actors_on_path": on_path,
            "essential_path": [a.id for a in essential],
            "essential_moves": len(essential),
            "wasted_moves": len(self._path) - len(essential),
            "minimized": minimized,
            "nearest_way": nearest[1],
            "nearest_overlap": round(nearest[0], 3),
            "won_from_suspected_dead_end": won_from_suspected_dead_end,
        }
        return verdict

    def _refuse_while_playing(self, what: str) -> None:
        if not self.finished:
            raise BlindModeRefusal(
                f"{what} is the planner's view and this is a blind session: finish it first "
                f"(win, or act('{GIVE_UP}'))"
            )

    def explain(self) -> Dict[str, Any]:
        """The debrief, once the session is finished: what the win was, the ways
        the level has, and the log of every move."""
        self._refuse_while_playing("explain")
        found = (self.classification or {}).get("way")
        ways = []
        for cls in self.world.classes:
            plan = self.world.space.plans[cls.plan_indices[0]]
            ways.append({
                "way": cls.label,
                "plans": len(cls.plan_indices),
                "found": cls.label == found,
                "example_plan": [op.text for op in plan.operators],
            })
        return {
            "level": self.level_id,
            "mode": "blind",
            "goal": self.goal,
            "objective": list(self.objective),
            "won": self.won,
            "gave_up": self.gave_up,
            "moves": self.moves,
            "undos": self.undos,
            "moves_to_first_win": self.moves_to_first_win,
            "dead_ends_entered": self.dead_ends_entered,
            "dead_ends_proven": self.dead_ends_proven,
            "off_plan_moves": self.off_plan_moves,
            "path": [a.id for a in self._path],
            "classification": self.classification,
            "ways": ways,
            "ways_missed": [w["way"] for w in ways if not w["found"]],
            "events": list(self.events),
            "notes": self._notes(),
        }

    def state(self) -> Dict[str, Any]:
        self._refuse_while_playing("state")
        return {
            "level": self.level_id,
            "mode": "blind",
            "step": self.step,
            "done": self.finished,
            "won": self.won,
            "truncated": self.truncated,
            "operators": [text for a in self._path for text, _sig in a.ops],
            "facts": sorted(self.facts),
        }

    # -------------------------------------------------------------- recording

    def _notes(self) -> List[str]:
        return list(self.verb_notes) + list(self.session_notes) + list(self._info().notes)

    def load_summary(self) -> Dict[str, Any]:
        """What a blind session tells its player at the start."""
        return {
            "mode": "blind",
            "objective": list(self.objective_text),
            "objective_queries": list(self.objective),
            "objective_source": self.objective_source,
            "verbs": [{"verb": v.signature, "source": v.source} for v in self.verbs],
            "caps": dict(self.caps),
            "notes": self._notes(),
            "rules": (
                "You control every companion. Actions are verb calls; all legal ones are listed, "
                "winning or not. Nothing tells you whether the level can still be won. undo takes "
                f"back the last action; act('{GIVE_UP}') ends the session. explain and state are "
                "refused until the session is finished."
            ),
        }

    def playthrough(self) -> Dict[str, Any]:
        acts = [e for e in self.events if e["type"] == "act"]
        return {
            "mode": "blind",
            "level": self.level_id,
            "goal": self.goal,
            "objective": list(self.objective),
            "objective_source": self.objective_source,
            "verbs": [{"verb": v.signature, "source": v.source} for v in self.verbs],
            "player": self.player_label,
            "started": self.started,
            "caps": dict(self.caps),
            "events": list(self.events),
            "moves": self.moves,
            "undos": self.undos,
            "mean_legal_actions": (
                round(sum(e["legal_actions"] for e in acts) / len(acts), 2) if acts else None),
            "plan_at_start": self.plan_at_start,
            "winnable_at_start": self.winnable_at_start,
            "dead_ends_entered": self.dead_ends_entered,
            "dead_ends_proven": self.dead_ends_proven,
            "off_plan_moves": self.off_plan_moves,
            "won": self.won,
            "gave_up": self.gave_up,
            "done": self.finished,
            "moves_to_first_win": self.moves_to_first_win,
            "path": [a.id for a in self._path],
            "operators": [text for a in self._path for text, _sig in a.ops],
            "actors": list(dict.fromkeys(a.actor for a in self._path if a.actor)),
            "classification": self.classification,
            "notes": list(self.verb_notes) + list(self.session_notes),
        }

    def _write_playthrough(self) -> None:
        if self.record:
            super()._write_playthrough()


def random_walk(
    level: str,
    sessions: int = 300,
    max_moves: int = 60,
    seed: int = 0,
    win: Optional[Sequence[str]] = None,
    verbs: Optional[Sequence[str]] = None,
    playthrough_dir: Optional[str] = None,
    caps: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """The baseline a blind player is compared with: a player that picks a
    legal action uniformly at random, never undoes, and gives up after
    `max_moves`. Logs are written only when `playthrough_dir` is given (keep
    them out of `.playthroughs/`, which holds the real sessions)."""
    rng = random.Random(seed)
    logs: List[Dict[str, Any]] = []
    template: Optional[BlindLevelSession] = None
    stuck = 0
    for _ in range(sessions):
        session = BlindLevelSession(
            level, playthrough_dir=playthrough_dir, win=win, verbs=verbs, player="random",
            record=playthrough_dir is not None, caps=caps, template=template,
        )
        template = template or session
        while not session.finished and session.moves < max_moves:
            legal = session.actions()
            if not legal:
                stuck += 1
                break
            session.act(rng.choice(legal)["action"])
        if not session.finished:
            session.act(GIVE_UP)
        logs.append(session.playthrough())
    summary = summarize_logs(logs)
    summary.update({
        "level": template.level_id if template else level,
        "player": "random", "max_moves": max_moves, "seed": seed,
        "sessions_with_no_legal_action": stuck,
    })
    return summary


def load_level(level: str, blind: bool = False, playthrough_dir: Optional[str] = None,
               **blind_options: Any) -> LevelSession:
    """A guided session (the default), or a blind one."""
    if blind:
        return BlindLevelSession(level, playthrough_dir=playthrough_dir, **blind_options)
    return LevelSession(level, None, playthrough_dir)


# --------------------------------------------------------------------------
# Module-level helpers the MCP server exposes
# --------------------------------------------------------------------------

def fun_profile(level: str, ablate: bool = False, loadouts: bool = False) -> Dict[str, Any]:
    """The fun scorecard as JSON. Long with `--ablate`/`--loadouts`: many re-plans."""
    from htn_metrics.profile import profile_level
    return profile_level(level, ablate=ablate, loadouts=loadouts).to_dict()


__all__ = [
    "BLIND_CAPS", "BlindLevelSession", "BlindModeRefusal", "GIVE_UP", "LevelSession", "WAIT",
    "fun_profile", "load_level", "random_walk",
]
