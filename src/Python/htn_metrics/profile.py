"""Assemble the family results for one level into a `FunProfile`.

The profile is the deliverable: the family verdicts, the numbers behind them,
the search budget, and a composite that is withheld whenever it would be
dishonest. `gate.py` reads a profile into the hard gates.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence

from .canonical import classify
from .config import Config
from .expect import check_expectations, read_expectations
from .extract import PlanSpace, extract_plan_space, load_level_spec
from .metrics import FAIL, PASS, SKIP, WARN, FamilyResult, compute_all


@dataclass
class FunProfile:
    """One level's scorecard."""

    level_id: str
    goal: str
    families: List[FamilyResult] = field(default_factory=list)
    plan_count: int = 0
    strategy_classes: List[Dict[str, Any]] = field(default_factory=list)
    truncated: bool = False
    truncation_reason: str = ""
    notes: List[str] = field(default_factory=list)
    fun_score: Optional[float] = None
    score_withheld_reason: str = ""
    expectations: List[Dict[str, Any]] = field(default_factory=list)
    # What planning the level goal cost: wall-clock `plan_ms`, `tree_nodes`
    # (decomposition nodes created) and `resolution_steps` (None when the
    # planner does not report them for FindAllPlans).
    budget: Dict[str, Any] = field(default_factory=dict)

    @property
    def expectations_met(self) -> bool:
        """True when every declared `funExpect` holds (vacuously with none)."""
        return all(e.get("ok") for e in self.expectations)

    @property
    def overall(self) -> str:
        """Worst family verdict; `skip` families do not count against a level."""
        order = [SKIP, PASS, WARN, FAIL]
        worst = PASS
        for family in self.families:
            if family.verdict == SKIP:
                continue
            if order.index(family.verdict) > order.index(worst):
                worst = family.verdict
        return worst

    def to_dict(self) -> Dict[str, Any]:
        return {
            "level_id": self.level_id,
            "goal": self.goal,
            "plan_count": self.plan_count,
            "truncated": self.truncated,
            "truncation_reason": self.truncation_reason,
            "overall": self.overall,
            "fun_score": self.fun_score,
            "score_withheld_reason": self.score_withheld_reason,
            "families": [f.to_dict() for f in self.families],
            "expectations": self.expectations,
            "budget": self.budget,
            "strategy_classes": self.strategy_classes,
            "notes": self.notes,
        }


def composite_score(families: Sequence[FamilyResult], cfg: Config) -> Optional[float]:
    """Weighted mean of per-family verdict scores, renormalised over the
    families that actually ran.

    The least trustworthy number this tool produces - it exists so a fitness
    function can be derived later, not because fun is one-dimensional.
    """
    total_weight = 0.0
    accumulated = 0.0
    for family in families:
        value = cfg.verdict_score(family.verdict)
        if value is None:
            continue
        weight = cfg.weight(family.key)
        total_weight += weight
        accumulated += weight * value
    if total_weight <= 0:
        return None
    return round(accumulated / total_weight, 3)


def build_profile(
    level: str,
    cfg: Optional[Config] = None,
    ablation: Optional[Dict[str, Any]] = None,
    lattice: Optional[Dict[str, Any]] = None,
    space: Optional[PlanSpace] = None,
    solo: Optional[Dict[str, Any]] = None,
) -> FunProfile:
    """Plan a level (unless a `PlanSpace` is supplied) and score it."""
    cfg = cfg or Config.load()
    if space is None:
        spec = load_level_spec(level)
        space = extract_plan_space(
            level,
            max_plans=cfg.cap("max_plans", 5000),
            memory_budget=cfg.cap("memory_budget_bytes", 0) or 0,
            spec=spec,
        )

    families = compute_all(space, cfg, ablation=ablation, lattice=lattice, solo=solo)
    classes = classify(space, cfg.fingerprint_layers, cfg.fingerprint_max_depth)

    profile = FunProfile(
        level_id=space.level_id,
        goal=space.goal,
        families=families,
        plan_count=space.plan_count,
        strategy_classes=[c.to_dict() for c in classes],
        truncated=space.truncated,
        truncation_reason=space.truncation_reason,
        notes=list(space.notes),
        expectations=check_expectations(
            read_expectations(space.facts_used), families
        ),
        budget={
            "plan_ms": space.plan_ms,
            "tree_nodes": space.tree_nodes,
            "resolution_steps": (
                space.resolution_steps if space.resolution_steps > 0 else None
            ),
        },
    )

    if space.truncated:
        profile.score_withheld_reason = (
            "plan space truncated - metrics computed over a partial plan set are "
            "meaningless, so no composite is emitted"
        )
    else:
        profile.fun_score = composite_score(families, cfg)
    return profile


def profile_level(
    level: str,
    ablate: bool = False,
    loadouts: bool = False,
    cfg: Optional[Config] = None,
    progress: Optional[Callable[[str], None]] = None,
) -> FunProfile:
    """Plan a level, run the counterfactuals asked for, and score it.

    The one entry point the CLI, the MCP tools and `verify` share. The
    counterfactual harness caches to disk, so it is closed in a `finally`:
    a probe that raises must not lose the probes that ran before it.
    """
    from .counterfactual import (
        CounterfactualHarness, run_ablation, run_loadouts, run_solo,
    )

    cfg = cfg or Config.load()
    spec = load_level_spec(level)
    space = extract_plan_space(
        level,
        max_plans=cfg.cap("max_plans", 5000),
        memory_budget=cfg.cap("memory_budget_bytes", 0) or 0,
        spec=spec,
    )

    # The solo probe always runs: one re-plan per companion, and it is the
    # only check of the cooperation pillar that does not depend on how the
    # operators are written.
    ablation = lattice = solo = None
    if space.plans:
        harness = CounterfactualHarness(spec, cfg)
        try:
            solo = run_solo(harness, space, cfg)
            if ablate:
                if progress:
                    progress("running ablation (one re-plan per fact)...")
                ablation = run_ablation(harness, space, cfg)
            if loadouts:
                if progress:
                    progress("enumerating loadouts...")
                lattice = run_loadouts(harness, space, cfg)
        finally:
            harness.close()

    return build_profile(
        level, cfg=cfg, ablation=ablation, lattice=lattice, space=space, solo=solo
    )
