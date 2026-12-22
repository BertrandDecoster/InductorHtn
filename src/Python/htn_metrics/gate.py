"""The gate: one scorecard of hard checks, one exit code.

The families (F1-F7) describe a level's plan space and mostly warn. The gate
keeps only what the owner's rules make non-negotiable
(companions-loop's `docs/rules/game-design.md`) and reads it off a profile built with the
ablation, the solo probe and, when kits are declared, the loadout sweep:

    a. source    compiles, lints without errors, its tests pass
    b. ways      the plan set is the declared one (funWay, funExpect)
    c. solo      no companion wins alone
    d. different every pair of ways rests on different things
    e. depth     causal depth >= 3 in every way
    f. kits      no kit reaches every way, no mandatory pick, no dominant kit
    g. shortcuts funIntended / funForbidden hold
    h. budget    the level goal plans within the manifest's budget
    i. play      blind playtests found a win, and none by one companion alone

Everything else the families find is printed under the table as a warning.
A gate that could not be checked is a FAIL, except where the level declares
nothing to check (SKIP). Passing the gate does not make a level good: only
the owner's rating does.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .config import Config
from .metrics import FAIL, WARN, FamilyResult
from .profile import FunProfile

PASS, FAILED, SKIP = "PASS", "FAIL", "SKIP"
DEFAULT_BUDGET_MS = 5000


@dataclass
class GateRow:
    key: str
    title: str
    status: str
    evidence: str

    def to_dict(self) -> Dict[str, str]:
        return {"gate": self.key, "title": self.title, "status": self.status,
                "evidence": self.evidence}


@dataclass
class GateReport:
    level_id: str
    rows: List[GateRow] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    profile: Optional[FunProfile] = None
    playtest: Optional[Dict[str, Any]] = None

    @property
    def passed(self) -> bool:
        return not any(row.status == FAILED for row in self.rows)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "level_id": self.level_id,
            "passed": self.passed,
            "gates": [row.to_dict() for row in self.rows],
            "warnings": self.warnings,
            "playtest": self.playtest,
            "profile": self.profile.to_dict() if self.profile else None,
        }


def _family(profile: FunProfile, key: str) -> FamilyResult:
    return next(f for f in profile.families if f.key == key)


def _row(key: str, title: str, problems: List[str], ok: str) -> GateRow:
    return GateRow(key, title, FAILED if problems else PASS,
                   "; ".join(problems) if problems else ok)


def _ways_row(profile: FunProfile) -> GateRow:
    title = "plan set = declared ways"
    intent = _family(profile, "f7_intent").metrics
    missed = [e for e in profile.expectations if not e["ok"]]
    problems = [f"{e['source']} not met ({e['reason']})" for e in missed]
    expects = f"{len(profile.expectations)} funExpect ok" if profile.expectations else ""
    ways = intent.get("ways") or []
    if not ways:
        if problems:
            return GateRow("b", title, FAILED, "; ".join(problems))
        return GateRow("b", title, SKIP,
                       "no ways declared (funWay)" + (f"; {expects}" if expects else ""))
    # With kits declared, the level's own world is one kit among several: a
    # way counts as offered when some kit reaches it, and a plan outside the
    # design counts whichever kit opens it.
    f4 = _family(profile, "f4_choice").metrics
    missing = [w for w in intent.get("ways_without_plans") or []
               if w not in (f4.get("ways_across_loadouts") or [])]
    if missing:
        problems.insert(0, "no plan for: " + ", ".join(missing))
    if intent.get("plans_outside_ways"):
        problems.insert(0, f"{intent['plans_outside_ways']} plan(s) outside every declared way")
    off_design = f4.get("kits_with_undeclared_ways") or []
    if off_design:
        problems.append(
            f"kit {' + '.join(off_design[0])} opens a way that is not declared"
            + (f" (+{len(off_design) - 1} more kit(s))" if len(off_design) > 1 else ""))
    per_way = ", ".join(f"{w}={n}" for w, n in (intent.get("plans_per_way") or {}).items())
    ok = f"{len(ways)} ways, {profile.plan_count} plans: {per_way}"
    return _row("b", title, problems, ok + (f"; {expects}" if expects else ""))


def _solo_row(profile: FunProfile) -> GateRow:
    title = "no companion wins alone"
    f6 = _family(profile, "f6_player").metrics
    companions = f6.get("companions") or []
    problems: List[str] = []
    if not companions:
        problems.append("no companion/1 fact: nobody acts")
    winners = f6.get("solo_winners")
    if winners:
        problems.append(f"{', '.join(winners)} wins with the others removed")
    elif winners is None:
        problems.append("solo probe did not run")
    elif not f6.get("solo_probe_conclusive", True):
        problems.append("solo probe did not finish")
    single = f6.get("single_actor_plans", 0)
    if single:
        problems.append(f"{single} of {profile.plan_count} plans have one acting companion")
    return _row("c", title, problems,
                f"solo probe: none of {', '.join(companions)}; 0 single-actor plans")


def _ways_by_kit(profile: FunProfile) -> Optional[GateRow]:
    """Gate d over the kits: every pair of ways has a kit that reaches one and not the
    other, both ways round. None when no kit sweep shows two ways."""
    title = "ways rest on different things"
    kit_ways = _family(profile, "f4_choice").metrics.get("kit_ways") or {}
    ways = sorted({w for reached in kit_ways.values() for w in reached})
    if len(ways) < 2:
        return None

    def only(a: str, b: str) -> Optional[str]:
        return next((kit for kit, reached in kit_ways.items() if a in reached and b not in reached), None)

    problems = [f"'{a}' / '{b}': no kit reaches '{a}' without '{b}'"
                for a in ways for b in ways if a != b and only(a, b) is None]
    extra = [f"+{len(problems) - 3} more"] if len(problems) > 3 else []
    a, b = ways[0], ways[1]
    return _row("d", title, problems[:3] + extra,
                f"{len(ways)} ways over the kits; e.g. '{a}' needs kit {only(a, b)}, "
                f"'{b}' needs kit {only(b, a)}")


def _different_row(profile: FunProfile) -> GateRow:
    title = "ways rest on different things"
    f2 = _family(profile, "f2_distinctness").metrics
    pairs = f2.get("way_pairs")
    if not f2.get("class_pairs") or pairs == []:
        # One way in the level's own world. With kits declared that world is one kit
        # among several: the ways may be one per kit, and then a way rests on its kit.
        by_kit = _ways_by_kit(profile)
        if by_kit is not None:
            return by_kit
        return GateRow("d", title, FAILED, "fewer than 2 ways: a level needs a second way to win")
    if pairs is None:
        return GateRow("d", title, FAILED, "ablation did not run")
    same = [p for p in pairs if not p["different"]]
    problems = [
        f"'{p['a']}' / '{p['b']}': no fact kills only "
        + " or only ".join(
            f"'{name}'" for name, own in ((p["a"], p["a_rests_on"]), (p["b"], p["b_rests_on"]))
            if not own
        )
        for p in same[:3]
    ]
    if len(same) > 3:
        problems.append(f"+{len(same) - 3} more pair(s)")
    if same and not f2.get("ablation_conclusive", True):
        problems.append(f"{f2.get('ablation_unknown_probes', 0)} ablation probe(s) did not finish")
    first = pairs[0]
    ok = (f"{len(pairs)} pair(s); e.g. '{first['a']}' needs "
          f"{(first['a_rests_on'] or ['-'])[0]}, '{first['b']}' needs "
          f"{(first['b_rests_on'] or ['-'])[0]}")
    return _row("d", title, problems, ok)


def _depth_row(profile: FunProfile, cfg: Config) -> GateRow:
    want = cfg.band("f3_depth.causal_depth_min", 3)
    title = f"causal depth >= {want} in every way"
    f3 = _family(profile, "f3_depth").metrics
    depth = (f3.get("causal_depth") or {}).get("min_class")
    if depth is None:
        return GateRow("e", title, FAILED, "no plans to measure")
    per_class = f3.get("per_class") or {}
    shallow = [f"'{label}' {v['causal_depth']}" for label, v in per_class.items()
               if v["causal_depth"] < want]
    problems = ["depth " + ", ".join(shallow[:4])] if shallow else []
    return _row("e", title, problems,
                f"min {depth} over {len(per_class)} class(es) ('{f3.get('shallowest_class')}')")


def _kits_row(profile: FunProfile) -> GateRow:
    title = "kits: none reaches all ways, none mandatory, none dominant"
    f4 = _family(profile, "f4_choice").metrics
    if not f4.get("declared"):
        return GateRow("f", title, SKIP, "no kits declared (funChoiceSpace)")
    if f4.get("error"):
        return GateRow("f", title, FAILED, f4["error"])
    if "winning_loadout_count" not in f4:
        return GateRow("f", title, FAILED, "loadout sweep did not run")
    problems: List[str] = []
    winners = f4.get("winning_loadout_count") or 0
    if not winners:
        problems.append("no kit wins")
    all_ways = f4.get("kits_solving_all_ways") or []
    if all_ways:
        problems.append(
            f"{' + '.join(all_ways[0])} reaches every way "
            f"({len(f4.get('ways_across_loadouts') or [])})"
            + (f" (+{len(all_ways) - 1} more kit(s))" if len(all_ways) > 1 else ""))
    mandatory = f4.get("mandatory_choices") or []
    if mandatory:
        problems.append("mandatory pick: " + ", ".join(mandatory))
    dominated = f4.get("dominated_kits") or []
    if dominated:
        strong, weak = dominated[0]
        problems.append(f"{' + '.join(strong)} dominates {' + '.join(weak)}"
                        + (f" (+{len(dominated) - 1} more)" if len(dominated) > 1 else ""))
    if f4.get("unknown_probes"):
        problems.append(f"{f4['unknown_probes']} loadout probe(s) did not finish")
    return _row("f", title, problems,
                f"{winners} of {f4.get('loadouts_evaluated')} kits win, over "
                f"{len(f4.get('ways_across_loadouts') or [])} ways")


def _shortcut_row(profile: FunProfile) -> GateRow:
    title = "no forbidden shortcut"
    intent = _family(profile, "f7_intent").metrics
    groups, forbidden = intent.get("intended_groups") or {}, intent.get("forbidden") or []
    if not groups and not forbidden:
        return GateRow("g", title, SKIP, "nothing declared (funIntended / funForbidden)")
    problems = [f"{len(plans)} plan(s) skip '{group}'"
                for group, plans in (intent.get("shortcut_plans") or {}).items()]
    problems += [f"{len(plans)} plan(s) use forbidden '{member}'"
                 for member, plans in (intent.get("forbidden_plans") or {}).items()]
    if not profile.plan_count:
        problems.append("no plans to check")
    return _row("g", title, problems,
                f"{len(groups)} intended group(s), {len(forbidden)} forbidden: all hold")


def _budget_row(profile: FunProfile, budget_ms: float) -> GateRow:
    title = f"plans within {budget_ms:g} ms"
    spent = profile.budget.get("plan_ms", -1)
    nodes = profile.budget.get("tree_nodes", 0)
    steps = profile.budget.get("resolution_steps")
    evidence = f"{spent:g} ms, {nodes} tree nodes" + (
        f", {steps} resolution steps" if steps else "")
    problems = []
    if profile.truncated:
        problems.append(f"plan space truncated ({profile.truncation_reason})")
    if spent < 0 or spent > budget_ms:
        problems.append(evidence)
    return _row("h", title, problems, evidence)


def _play_row(play: Optional[Dict[str, Any]]) -> GateRow:
    """Gate i, from the blind playthrough logs (`playthroughs.summarize`).
    The plans cannot show a solo win the verbs allow; play can."""
    title = "blind play: a win found, none by one companion"
    if not play or not play.get("sessions"):
        return GateRow("i", title, SKIP, "no blind playthrough logged (htn-playtester agent)")
    evidence = (f"{play['wins']} of {play['sessions']} session(s) won; "
                f"median {play.get('median_moves_to_first_win')} moves to the first win; "
                f"ways found: {', '.join(play.get('ways_found') or []) or 'none'}; "
                f"{play.get('solo_wins', 0)} solo win(s), "
                f"{play.get('unintended_wins', 0)} win(s) outside the plans")
    problems = []
    if not play["wins"]:
        problems.append("no session found a win")
    if play.get("solo_wins"):
        problems.append(f"{play['solo_wins']} session(s) won with one companion")
    return GateRow("i", title, FAILED if problems else PASS, evidence)


def _play_warnings(play: Optional[Dict[str, Any]]) -> List[str]:
    if not play or not play.get("sessions"):
        return []
    found = []
    others = play.get("unintended_wins", 0) - play.get("solo_wins", 0)
    if others > 0:
        found.append(f"play: {others} win(s) by several companions that no plan produces "
                     "(an upper bound: read the logs before calling it a hole)")
    if play.get("dead_ends_entered"):
        found.append(f"play: {play['dead_ends_entered']} dead end(s) entered "
                     f"({play.get('dead_ends_proven', 0)} proven) - the level can be made unwinnable")
    return found


def evaluate(
    profile: FunProfile,
    source_row: GateRow,
    budget_ms: float = DEFAULT_BUDGET_MS,
    cfg: Optional[Config] = None,
    play: Optional[Dict[str, Any]] = None,
) -> GateReport:
    """Read a profile (built with ablation, the solo probe and the loadouts
    the level declares) into the hard gates. `source_row` is gate a, which
    the caller checks because it is about files, not plans."""
    cfg = cfg or Config.load()
    report = GateReport(level_id=profile.level_id, profile=profile, playtest=play)
    report.rows.append(source_row)
    if not profile.plan_count:
        reason = profile.truncation_reason or "the level goal has no plan"
        for key, title in (("b", "plan set = declared ways"),
                           ("c", "no companion wins alone"),
                           ("d", "ways rest on different things"),
                           ("e", "causal depth in every way")):
            report.rows.append(GateRow(key, title, FAILED, reason))
    else:
        report.rows += [
            _ways_row(profile), _solo_row(profile), _different_row(profile),
            _depth_row(profile, cfg),
        ]
    report.rows += [
        _kits_row(profile), _shortcut_row(profile), _budget_row(profile, budget_ms),
        _play_row(play),
    ]
    for family in profile.families:
        if family.verdict in (WARN, FAIL):
            short = family.key.split("_")[0].upper()
            report.warnings += [f"{short}: {finding}" for finding in family.findings]
    report.warnings += _play_warnings(play)
    report.warnings += [f"note: {note}" for note in profile.notes]
    return report


def unchecked(level_id: str, source_row: GateRow, reason: str) -> GateReport:
    """The report for a level that could not be planned at all."""
    report = GateReport(level_id=level_id, rows=[source_row])
    for key, title in (("b", "plan set = declared ways"), ("c", "no companion wins alone"),
                       ("d", "ways rest on different things"),
                       ("e", "causal depth in every way"), ("f", "kits"),
                       ("g", "no forbidden shortcut"), ("h", "budget")):
        report.rows.append(GateRow(key, title, FAILED, f"not checked: {reason}"))
    return report


def render(report: GateReport) -> str:
    """`gate | PASS/FAIL/SKIP | evidence`, then the families' warnings."""
    width = max(len(f"{row.key}. {row.title}") for row in report.rows)
    lines = [f"Gate: {report.level_id}", ""]
    lines.append(f"{'gate':<{width}} | {'':<4} | evidence")
    lines.append(f"{'-' * width}-+------+{'-' * 40}")
    for row in report.rows:
        lines.append(f"{row.key + '. ' + row.title:<{width}} | {row.status:<4} | {row.evidence}")
    lines.append("")
    failed = [row.key for row in report.rows if row.status == FAILED]
    lines.append("GATE: PASS" if not failed else f"GATE: FAIL ({', '.join(failed)})")
    if report.warnings:
        lines.append("")
        lines.append("Warnings (not gates)")
        lines += [f"  - {warning}" for warning in report.warnings]
    lines.append("")
    return "\n".join(lines)
