"""Grouping plans into *ways*, and measuring how far apart those ways are.

A level with 116 plans does not offer the player 116 things to discover. Most
of that count is re-binding: the same idea with companionB instead of
companionA. Plans are grouped into strategy classes two ways:

  - a level that declares its ways (`funWay(label, name)`) is classified by
    them: the class of a plan is the set of declared ways it uses;
  - any other level falls back to `strategy_fingerprint`: the set of method
    choices the plan made in the layers where a choice is a different intent
    (goals / strategies / levels by default; a `primitives` component is
    re-binding). A self-contained ruleset has only the `levels` layer, so
    its verb choices count.

Plans that run the same operators in another order are one plan.

Distance between two classes is a weighted Jaccard over a bag that mixes the
plan's operator-name multiset with its mechanism set, so two classes count as
different when they use different actions *or* different parts of the rule
library.
"""

from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

from .agency import is_noop_name
from .extract import Plan, PlanSpace, split_args


# --------------------------------------------------------------------------
# Task-name parsing (the tree gives us rendered task text, not a signature)
# --------------------------------------------------------------------------

def task_signature(task_name: str) -> str:
    """`"planToDamage(gob)"` -> `"planToDamage/1"`.

    Counts arguments at paren depth 1 so nested compound arguments do not
    inflate the arity.
    """
    text = task_name.strip()
    open_idx = text.find("(")
    if open_idx < 0:
        return f"{text}/0"
    functor = text[:open_idx]
    depth = 0
    args = 0
    seen_content = False
    for ch in text[open_idx:]:
        if ch in "([":
            depth += 1
            if depth == 1:
                continue
        elif ch in ")]":
            depth -= 1
            if depth == 0:
                break
        if depth == 1:
            if ch == ",":
                args += 1
            elif not ch.isspace():
                seen_content = True
    if seen_content:
        args += 1
    return f"{functor}/{args}"


def task_functor(task_name: str) -> str:
    text = task_name.strip()
    open_idx = text.find("(")
    return text[:open_idx] if open_idx >= 0 else text


# --------------------------------------------------------------------------
# Fingerprinting
# --------------------------------------------------------------------------

def path_depths(plan: Plan) -> Dict[int, int]:
    """Decomposition depth of every node on the plan's path (root = 0)."""
    by_id = {n.get("treeNodeID"): n for n in plan.path}
    depths: Dict[int, int] = {}

    def depth_of(node_id: int) -> int:
        if node_id in depths:
            return depths[node_id]
        node = by_id.get(node_id)
        if node is None:
            return 0
        parent_id = node.get("parentNodeID", -1)
        value = 0 if parent_id not in by_id else depth_of(parent_id) + 1
        depths[node_id] = value
        return value

    for node in plan.path:
        depth_of(node.get("treeNodeID"))
    return depths


def doing_nodes(plan: Plan, noops: Set[str] = frozenset()) -> Set[int]:
    """Tree ids of the method nodes with a consequential operator beneath them.

    A method that only shows an "already true" operator, or does nothing,
    is the same way with a step skipped, not another way.
    """
    by_id = {n.get("treeNodeID"): n for n in plan.path}
    op_nodes = [
        n for n in sorted(plan.path, key=lambda n: n.get("treeNodeID", 0))
        if n.get("isOperator")
    ]
    out: Set[int] = set()
    for node, op in zip(op_nodes, plan.operators):
        if op.name in noops or is_noop_name(op.name):
            continue
        cursor = by_id.get(node.get("parentNodeID"))
        while cursor is not None and cursor.get("treeNodeID") not in out:
            out.add(cursor.get("treeNodeID"))
            cursor = by_id.get(cursor.get("parentNodeID"))
    return out


def strategy_fingerprint(
    plan: Plan,
    method_layer: Dict[str, str],
    fingerprint_layers: Sequence[str],
    max_depth: int = 0,
    noops: Set[str] = frozenset(),
) -> Tuple[str, ...]:
    """The method choices that make this plan *a way*, when the level declares none.

    Each element is `task/arity#methodIndex`: which task was decomposed and
    which of its methods was taken. The fingerprint is the **set** of those
    choices (sorted), so the order two companions act in, and how many times
    a verb is used, do not make a new class. A node contributes when:

      - its defining component sits in a **fingerprint layer**. Methods of a
        `primitives` component are left out: in a layered ruleset they are
        re-binding. A self-contained ruleset defines everything in the
        `levels` layer, verbs included, so its verb choices count: the ways
        of a crossing puzzle live in `crossLink`, not at the top;
      - some consequential operator sits beneath it (`doing_nodes`);
      - in a component layer, it is the *entry* into that layer: the helper
        methods a strategy component decomposes into are how the idea is
        carried out;
      - `max_depth` is 0 (no cap, the default) or the node of the `levels`
        layer sits above that depth.

    Falls back to the operator-name sequence when nothing qualifies, so a
    level still gets meaningful (if coarse) classes rather than one giant one.
    """
    depths = path_depths(plan)
    by_id = {n.get("treeNodeID"): n for n in plan.path}
    doing = doing_nodes(plan, noops)
    elements: Set[str] = set()
    for node in plan.path:
        if node.get("isOperator"):
            continue
        if not node.get("methodSignature"):
            continue
        if node.get("treeNodeID") not in doing:
            continue
        sig = task_signature(node.get("taskName", ""))
        layer = method_layer.get(sig)
        if layer is None or layer not in fingerprint_layers:
            continue
        if layer == "levels" and max_depth and depths.get(node.get("treeNodeID"), 0) >= max_depth:
            continue
        if layer != "levels":
            # Nearest ancestor that is a real method, looking through the
            # try()/anyOf wrappers the planner inserts.
            parent = by_id.get(node.get("parentNodeID"))
            while parent is not None and method_layer.get(
                task_signature(parent.get("taskName", ""))
            ) is None and parent.get("parentNodeID", -1) != -1:
                parent = by_id.get(parent.get("parentNodeID"))
            if parent is not None:
                parent_sig = task_signature(parent.get("taskName", ""))
                if method_layer.get(parent_sig) == layer:
                    continue  # a helper inside the same component layer
        elements.add(f"{sig}#{node.get('methodIndex', -1)}")

    if elements:
        return tuple(sorted(elements))
    return tuple(f"op:{name}" for name in plan.operator_names())


# --------------------------------------------------------------------------
# Declared ways: funWay(label, name)
# --------------------------------------------------------------------------

WAY_PREFIX = "way:"
NO_WAY = "way:"  # the fingerprint element of a plan outside every declared way


def read_ways(facts: Iterable[str]) -> Dict[str, List[str]]:
    """`funWay(label, name)` facts as `label -> [names]`, in declaration order."""
    ways: Dict[str, List[str]] = {}
    for fact in facts:
        if fact.startswith("funWay(") and fact.endswith(")"):
            args = split_args(fact[len("funWay("):-1])
            if len(args) == 2:
                ways.setdefault(args[0], []).append(args[1])
    return ways


def plan_names(plan: Plan) -> Set[str]:
    """Everything a `funWay` name can match in a plan: its operator names and
    the tasks it decomposed, as `functor` and as `functor/arity`."""
    names: Set[str] = set(plan.operator_names())
    for node in plan.path:
        if node.get("isOperator") or not node.get("methodSignature"):
            continue
        sig = task_signature(node.get("taskName", ""))
        names.add(sig)
        names.add(sig.split("/")[0])
    return names


def way_fingerprint(plan: Plan, ways: Dict[str, List[str]]) -> Tuple[str, ...]:
    """The declared ways a plan uses, as a fingerprint. A plan that uses none
    gets `(NO_WAY,)`: it is outside the design."""
    names = plan_names(plan)
    used = sorted(label for label, members in ways.items() if names & set(members))
    return tuple(WAY_PREFIX + label for label in used) or (NO_WAY,)


def ways_of(fingerprint: Sequence[str]) -> List[str]:
    """The units a gate judges. A declared-way fingerprint yields its labels
    (a plan mixing two ways belongs to both); any other fingerprint is one
    way, named by the fingerprint itself."""
    fingerprint = tuple(fingerprint)
    if fingerprint and all(e.startswith(WAY_PREFIX) for e in fingerprint):
        return [e[len(WAY_PREFIX):] for e in fingerprint if e != NO_WAY]
    return ["|".join(fingerprint)]


def fingerprint_label(fingerprint: Sequence[str]) -> str:
    """Human-readable name for a class: the declared ways, or the task
    functors it chose."""
    fingerprint = tuple(fingerprint)
    if fingerprint and all(e.startswith(WAY_PREFIX) for e in fingerprint):
        labels = [e[len(WAY_PREFIX):] for e in fingerprint if e != NO_WAY]
        return " + ".join(labels) if labels else "(no declared way)"
    parts: List[str] = []
    for element in fingerprint:
        if element.startswith("op:"):
            parts.append(element[3:])
            continue
        sig = element.split("#")[0]
        name = sig.split("/")[0]
        if not parts or parts[-1] != name:
            parts.append(name)
    return " > ".join(parts) if parts else "(empty)"


# --------------------------------------------------------------------------
# Equivalence classes
# --------------------------------------------------------------------------

@dataclass
class StrategyClass:
    """All plans sharing one fingerprint."""

    fingerprint: Tuple[str, ...]
    label: str
    plan_indices: List[int] = field(default_factory=list)
    representative: Optional[Plan] = None

    @property
    def size(self) -> int:
        return len(self.plan_indices)

    @property
    def ways(self) -> List[str]:
        return ways_of(self.fingerprint)

    def to_dict(self) -> Dict[str, Any]:
        rep = self.representative
        return {
            "label": self.label,
            "fingerprint": list(self.fingerprint),
            "size": self.size,
            "plan_indices": self.plan_indices,
            "representative": {
                "length": rep.length if rep else 0,
                "operators": [op.text for op in rep.operators] if rep else [],
                "mechanisms": sorted(rep.mechanisms()) if rep else [],
            },
        }


def operator_multiset(plan: Plan) -> FrozenSet[Tuple[str, int]]:
    """A plan as its ground operators, whatever their order."""
    return frozenset(Counter(op.text for op in plan.operators).items())


def distinct_plans(space: PlanSpace) -> List[Plan]:
    """One plan per operator multiset, the first the planner found. Two plans
    that run the same operators in another order are one plan to a player."""
    seen: Set[FrozenSet[Tuple[str, int]]] = set()
    out: List[Plan] = []
    for plan in space.plans:
        key = operator_multiset(plan)
        if key not in seen:
            seen.add(key)
            out.append(plan)
    return out


def classify(
    space: PlanSpace,
    fingerprint_layers: Sequence[str],
    max_depth: int = 0,
) -> List[StrategyClass]:
    """Group a plan space into strategy classes, largest first.

    A level that declares `funWay` facts is classified by them: the class of
    a plan is the set of declared ways it uses. Any other level falls back
    to `strategy_fingerprint`. Either way, plans that are the same operators
    in another order share the class of the first of them.

    The representative is the shortest plan in the class, ties broken
    lexicographically on the operator sequence, so reports are stable across
    runs and a class is illustrated by its cleanest member.
    """
    ways = read_ways(space.facts_used)
    noops = {
        args[0] for args in (
            split_args(f[len("funNoop("):-1]) for f in space.facts_used
            if f.startswith("funNoop(") and f.endswith(")")
        ) if args
    }
    buckets: Dict[Tuple[str, ...], List[Plan]] = {}
    by_multiset: Dict[FrozenSet[Tuple[str, int]], Tuple[str, ...]] = {}
    for plan in space.plans:
        key = operator_multiset(plan)
        fp = by_multiset.get(key)
        if fp is None:
            if ways:
                fp = way_fingerprint(plan, ways)
            else:
                fp = strategy_fingerprint(
                    plan, space.method_layer, fingerprint_layers, max_depth, noops
                )
            by_multiset[key] = fp
        buckets.setdefault(fp, []).append(plan)

    classes: List[StrategyClass] = []
    for fp, plans in buckets.items():
        rep = min(plans, key=lambda p: (p.length, tuple(op.text for op in p.operators)))
        classes.append(
            StrategyClass(
                fingerprint=fp,
                label=_class_label(fp, rep, None, space.method_layer),
                plan_indices=sorted(p.index for p in plans),
                representative=rep,
            )
        )
    # Classes that read the same near the top differ in a verb: name each by
    # the choices the others of its group do not make.
    by_label: Dict[str, List[StrategyClass]] = {}
    for cls in classes:
        by_label.setdefault(cls.label, []).append(cls)
    for group in by_label.values():
        if len(group) > 1:
            shared = set.intersection(*(set(c.fingerprint) for c in group))
            for cls in group:
                cls.label = _class_label(
                    cls.fingerprint, cls.representative, shared, space.method_layer)
    classes.sort(key=lambda c: (-c.size, c.label))
    _disambiguate_labels(classes)
    return classes


def _class_label(
    fingerprint: Tuple[str, ...], rep: Plan, shared: Optional[Set[str]],
    method_layer: Dict[str, str],
) -> str:
    """Name a fallback class: its choices near the top of the plan (the goal
    and the strategy it picks) and, when `shared` is given, the deeper
    choices that are not in it, in the order the plan makes them. Declared
    ways and operator fallbacks are named by `fingerprint_label`."""
    if not fingerprint or any(
        e.startswith(WAY_PREFIX) or e.startswith("op:") for e in fingerprint
    ):
        return fingerprint_label(fingerprint)
    own = set(fingerprint)
    depths = path_depths(rep)
    named: List[str] = []
    for node in sorted(rep.path, key=lambda n: n.get("treeNodeID", 0)):
        if node.get("isOperator") or not node.get("methodSignature"):
            continue
        sig = task_signature(node.get("taskName", ""))
        element = f"{sig}#{node.get('methodIndex', -1)}"
        if element not in own or element in named:
            continue
        near_top = method_layer.get(sig) != "levels" or depths.get(node.get("treeNodeID"), 0) < 2
        if near_top or (shared is not None and element not in shared):
            named.append(element)
    return fingerprint_label(named)


def _disambiguate_labels(classes: List[StrategyClass]) -> None:
    """Suffix colliding labels so a scorecard never lists the same name twice.

    Two classes can share a label when they differ only in *which* method
    of a task they took - the task functor is the same either way. The full
    fingerprint always distinguishes them and is kept in the JSON output.
    """
    seen: Dict[str, int] = {}
    counts = Counter(c.label for c in classes)
    for cls in classes:
        if counts[cls.label] < 2:
            continue
        index = seen.get(cls.label, 0) + 1
        seen[cls.label] = index
        cls.label = f"{cls.label} [alt {index}]"


# --------------------------------------------------------------------------
# Distance
# --------------------------------------------------------------------------

def plan_profile(plan: Plan) -> Counter:
    """The bag a distance is computed over: operator names + mechanisms.

    Operator *names* rather than full ground terms: "companionA burns it" and
    "companionB burns it" are the same idea and must not read as distinct.
    Mechanisms are added so two classes using different components register as
    far apart even when their operator names overlap.
    """
    bag = Counter(plan.operator_names())
    for mechanism in plan.mechanisms():
        bag[f"mech:{mechanism}"] += 1
    return bag


def weighted_jaccard(a: Counter, b: Counter) -> float:
    """Sum-of-mins over sum-of-maxes. 1.0 for identical bags, 0.0 for disjoint."""
    keys = set(a) | set(b)
    if not keys:
        return 1.0
    inter = sum(min(a.get(k, 0), b.get(k, 0)) for k in keys)
    union = sum(max(a.get(k, 0), b.get(k, 0)) for k in keys)
    return inter / union if union else 1.0


def pairwise_distances(classes: Sequence[StrategyClass]) -> List[Tuple[str, str, float]]:
    """`(label_a, label_b, 1 - weighted_jaccard)` for every class pair."""
    out: List[Tuple[str, str, float]] = []
    for i in range(len(classes)):
        for j in range(i + 1, len(classes)):
            rep_a, rep_b = classes[i].representative, classes[j].representative
            if rep_a is None or rep_b is None:
                continue
            distance = 1.0 - weighted_jaccard(plan_profile(rep_a), plan_profile(rep_b))
            out.append((classes[i].label, classes[j].label, distance))
    return out


def mechanism_disjointness(classes: Sequence[StrategyClass]) -> float:
    """Fraction of class pairs whose mechanism sets are not nested.

    Nesting matters more than overlap: if class B uses every component class A
    uses plus one more, B is A with a garnish, not a second idea.
    """
    pairs = 0
    disjointish = 0
    for i in range(len(classes)):
        for j in range(i + 1, len(classes)):
            rep_a, rep_b = classes[i].representative, classes[j].representative
            if rep_a is None or rep_b is None:
                continue
            set_a, set_b = rep_a.mechanisms(), rep_b.mechanisms()
            pairs += 1
            if not (set_a <= set_b or set_b <= set_a):
                disjointish += 1
    return disjointish / pairs if pairs else 0.0
