# Fun Metrics for HTN Levels

> **The claim this document makes is narrow.** We cannot measure fun. We can measure the *shape of
> the solution space the player searches*, and the GDD asserts that certain shapes produce fun. Every
> number below is a proxy for one of those asserted properties. A level that scores well has "the
> structural properties we believe make solving it fun" — never "is fun."

## 1. Why this exists

The point of the level work in this repo is not *does a plan exist*. It is **the player is the
solver**. The HTN planner is an oracle we use while authoring, to confirm that several genuinely
different, satisfying plans exist — so we know the player has interesting things to find.

Before this tooling, nothing measured that. `certify` checks syntax, tests, and design coverage. The
only interestingness assertions in the whole repo were two hand-written lines in one level test
(`levels/gamehack_multipath/test.py`: `>= 10` plans plus a complexity bound). The design intent lived
in prose:

- `docs/game-design/GDD.md` §2 Core Pillars — *"Challenges are designed to be solvable in several distinct
  ways"*; *"No single entity can overcome significant challenges alone"*; *"the player is crucial for
  initiating, enabling, and finalizing key actions."*
- `docs/game-design/GDD.md` §3.6 Core Gameplay Principles — 2-3 ways per enemy; plans neither too long nor too
  short (*"is 'I cast fireball and everyone dies' a satisfying plan?"*); no single companion can solo
  the map, whoever controls it. The human's companion standing idle is a lesser, seat-level concern.
- `docs/game-design/puzzle-ideas.md` — complexity comes from **depth** (combining existing rules), not
  **width** (adding new rules); no ambiguity; no frustration mechanics.

This document turns that prose into a scorecard a human can read, disagree with, and iterate on.

There is one metric system, `src/Python/htn_metrics`, and one command that says pass or fail:
`python -m htn_components gate <level>` (section 4a). Its hard checks are the owner's rules in
[`authoring/game-design.md`](authoring/game-design.md). Everything else here is a warning. Passing
the gate does not make a level good: only the owner's rating does (G7).

## 2. What we actually measure

The player's experience is **search over a lattice of choices**, not the execution of one plan. So the
object measured is not a plan, and not even the plan set. It is three layers:

1. **the plan set** — what can be done;
2. **strategy classes** — plans grouped by the ways they use, i.e. how many genuinely different
   *ideas* exist;
3. **the choice → solvability map** — which of the player's X-of-Y combinations actually work.

The third layer is the target shape this whole design is built around:

> The player chooses **X** things among **Y**. Each choice enables multiple things. The puzzle is
> finding a combination that solves all the blockers.

That is a set-cover / constraint-satisfaction structure. It is the core of the design, not an
afterthought — family F4 exists to measure it directly.

### Vocabulary

| Term | Meaning |
|------|---------|
| **plan** | One solution returned by `FindAllPlansCustomVariables` — an ordered list of ground operators. |
| **way** | A way to win that the level declares: `funWay(label, name)`. A plan belongs to way `label` when its decomposition used the method or task `name`, or an operator `name`. Several `funWay` facts can share a label. |
| **strategy class** | An equivalence class of plans. In a level that declares ways, the class of a plan is **the set of declared ways it uses**; a plan that uses none is in the class `(no declared way)`. In any other level it is the fallback fingerprint below. Plans that are the same ground operators in another order are one plan and share a class. |
| **fallback fingerprint** | Used only when the level declares no way. The **set** of `task/arity#methodIndex` choices on the plan's decomposition path that pass three filters: the method's component sits in a **fingerprint layer** (default `goals`, `strategies`, `levels`); a consequential operator sits beneath it (an "already true" branch is not another way); and, in a component layer, it is the entry into that layer. A `primitives` component is re-binding and never counts. A self-contained ruleset defines everything in the `levels` layer, so its verb choices count: the ways of a crossing puzzle live in `crossLink`. It is a guess at the ways. It splits a strategy by any verb choice under it (a caster who already holds the skill, and one who fetches it), and it treats a mix of two verb ways as a third class. Declare the ways to replace it. |
| **decomposition path** | The plan's *own* decomposition, recovered from the planner's tree. See §3a. |
| **mechanism** | The component that owns an operator, via `ComponentLoader.operator_owner`. The mechanism set of a plan is which parts of the rule library it exercises. |
| **blocker** | A thing the level declares must be solved (`funBlocker/1`). |
| **loadout** | One X-sized subset of the Y declared choices. |

## 3. What a level declares

Everything the checks need to know about a design is declared as **facts in `level.htn`** (or in
a standalone ruleset file), matching the convention that tunable knobs are Prolog facts rather
than manifest fields. They are the rows of the design brief (`game-design.md`):

| Fact | Says | Read by |
|------|------|---------|
| `funWay(label, name)` | a way to win, and the method, task or operator that marks it | classes, gates b, d, e, f |
| `funChoiceSpace` / `funChoice` / `funChoiceFact` / `funBlocker` / `funBlockerGoal` | the kits | F4, gate f |
| `funIntended(group, member)` / `funForbidden(member)` | the idea every plan must use; what must never win | F7, gate g |
| `funExpect(metric, op, value)` | a number the design expects | gate b, `verify` |
| `funActor(op, index)` / `funNoop(op)` | which argument acts in an operator; an operator nobody acts in | F6, gate c |

```prolog
funWay(wet, wetAndFreeze).     % a plan is of way `wet` when it used wetAndFreeze
funWay(oil, oilAndBurn).
```

### The choice space (kits)

F4 needs to know what X-of-Y and "blockers" mean for a given level:

```prolog
funChoiceSpace(skillLoadout, 2).                              % pick 2 ...
funChoice(skillLoadout, waterSkill).                          % ... from these
funChoice(skillLoadout, fireballSkill).
funChoice(skillLoadout, iceBlastSkill).

funChoiceFact(waterSkill, hasSkill(companionA, waterSkill)).  % how a pick alters world state
funChoiceFact(waterSkill, hasSkill(companionB, waterSkill)).  % a pick may carry several facts
% Or with a slot: the fact that holds when `companionA` is the one holding the pick.
% funChoiceFact(waterSkill, companionA, hasSkill(companionA, waterSkill)).

funBlocker(gob).                                              % must be solved
funBlockerGoal(gob, defeat(gob)).                             % optional; else derived from goals()
```

Semantics: a loadout is evaluated by taking the level's fact set, **removing every `funChoiceFact` of
every declared choice**, then **adding back only those of the selected choices**. The level's **own
goal** (the encounter) is then planned in that world, once, with persistent state. A loadout is
*winning* if the encounter has at least one plan. Each blocker's goal is also probed on its own from
the same start world - those per-blocker answers are **diagnostics**: they say which blocker a losing
loadout failed on and how close it came (`near_miss_count`), and they give
`loadout_feasibility_independent`, the old "wins each fight" number. When the two feasibilities
diverge, a resource that one fight consumes is needed by the next: the loadout wins each fight but
not the level (`shared_resource_loadouts` names them).

With slots, a kit is an assignment of its picks to distinct slots, and the sweep plans **every
assignment**: who holds which skill is part of the choice. A loadout wins when some assignment
wins; `order_sensitive_loadouts` lists those that win one way round and lose the other.

The level's own world should hold the whole pool (every way has a plan there, so gates d and e
can judge it); the kits are the subsets a player can bring.

Read from the level's facts. Levels that declare none of these still get F1-F3, F5 and F6, plus an
explicit **"F4 not declared"** note — never a silent zero.

## 3a. Two things the planner does not hand you

Both were discovered while building this, and both are load-bearing for
everything downstream. They are documented here because the numbers are wrong
in silent, plausible ways if either is got wrong.

### A solution's tree is read by its operators

`GetDecompositionTree(i)` returns solution *i*'s tasks, each with the method taken and the methods
tried before it (`triedMethods`, with the reason each was left). Until the planner fix of
2026-09 it returned every node created up to solution *i*, and used raw it made every plan look as
if it used every strategy. The extraction never trusted the tree's extent, and still does not: a
plan's ground operators must appear as operator nodes in the tree in order; matching them
**backwards, preferring the highest-numbered node at each step**, selects the occurrence that
belongs to this solution. The decomposition is the union of those operators' ancestor chains.
This is self-checked: the operator nodes on the recovered path must equal the plan's operator
sequence exactly, and a mismatch is reported as a note on the profile.

`triedMethods` is also what tells F5 which methods can apply in a level: a method that was taken,
or left for a reason other than "Condition failed", in some solution's tree.

### Operators have no preconditions

HTN operators here are unconditional `del`/`add`. All the gating lives in
method `if()` clauses, which are evaluated *top-down, before* their subtasks
run. So a plan that acquires a skill and then uses it contains no re-check to
observe: nothing in the ruleset ever reads `hasSkill` again after acquisition.

A causal graph built only from "operator *i* adds what operator *j*'s
precondition consumes" therefore reads depth ≈ 2 for every plan in every
gamehack level — not because the plans are shallow, but because the encoding
hides the dependency. F3 adds a third edge kind (`provides`) for exactly this:
*i* is the **first** producer of a fact that was not true initially, and some
method ancestor of *j* consumed it. The world still requires *i* before *j*
even though the planner committed to the order structurally.

### A probe that did not finish proves nothing

Every counterfactual (ablating one fact, trying one loadout) is a planning run that can hit the
memory budget, the plan cap, or a world that will not compile. Such a probe is **`unknown`**, not
"unsolvable". `ProbeResult.status` is tri-state (`solvable | unsolvable | unknown`, with the error
kept), and every conclusion drawn from probes - a lost class, a linchpin, an independent pair, a dead
choice - is computed over the conclusive probes only. The scorecard reports `unknown_probes` and
withholds the affected conclusions when it is non-zero, and says so.

Probes are cached by an identity that covers the level source (its `funWay` facts included), **the
sources of every dependency**, the fingerprint configuration, and the extractor version. Editing a strategy component invalidates
the level's cache.

## 4. The metric families

Each family reports a verdict: **pass**, **warn**, or **fail**, with the offending numbers. Bands live
in `src/Python/htn_metrics/metrics.json` — iterating on calibration means editing that file, not the
code.

F1–F6 grade the solution space. F7 is different: it checks the level against its author's declared
intent, fails outright, and carries no composite weight. The family verdicts are warnings. What is
hard is the gate (section 4a), which reads the same numbers. The literature behind the metrics added on
2026-09-23 (uniqueness, landmarks, world chains, solution information, F7, `funExpect`) is in
[`research/fun-cross-reference.md`](research/fun-cross-reference.md).

## 4a. The gate

```bash
PYTHONPATH=src/Python python -m htn_components gate <level>            # a level under levels/
PYTHONPATH=src/Python python -m htn_components gate Examples/Combos.htn  # or a .htn file with goals(...)
PYTHONPATH=src/Python python -m htn_components gate <level> --json
```

One table, `gate | PASS/FAIL/SKIP | evidence`, then the families' findings as warnings. Exit 1
when any row fails. It runs the ablation, the solo probe and, when kits are declared, the loadout
sweep (cached in `.htn_metrics_cache/`). These rows are hard, and nothing else is:

| | Gate | Rule | Fails when | From |
|---|------|------|-----------|------|
| a | source | — | the file does not compile, the linter reports an error, or the level's `test.py` fails | `check`, the tests |
| b | plan set = declared ways | brief rows 4, 6 | a declared way has no plan; a plan uses no declared way; a `funExpect` is missed. SKIP with "no ways declared" when there is no `funWay` | F7, `funExpect` |
| c | no companion wins alone | G5 | the solo probe finds a plan for some companion; or `single_actor_plans` > 0 | F6 |
| d | ways rest on different things | G4 | for some pair of ways, no initial fact kills one and leaves the other alive; or there are fewer than two ways. When the level's own kit shows one way and kits are declared, the ways are counted over the kits: a pair fails when no kit reaches one without the other | F2 `way_pairs`, F4 `kit_ways` |
| e | causal depth >= 3 in every way | G4 | the shallowest class is under `causal_depth_min` | F3 `causal_depth.min_class` |
| f | kits | G1 | a kit reaches every way; a pick is in every winning kit; a kit's ways are a proper superset of another's; no kit wins. SKIP when no `funChoiceSpace` | F4 |
| g | no forbidden shortcut | brief row 5 | a plan skips a `funIntended` group or uses a `funForbidden` member. SKIP when none is declared | F7 |
| h | budget | — | planning the level goal takes longer than `budget.plan_ms` in the level's `manifest.json` (default 5000 ms), or the plan space is truncated | `plan_ms` |
| i | blind play | G5 | blind playthroughs are logged under `.playthroughs/<level>/` and none won, or one won with a single companion. SKIP when none is logged. A win by several companions that no plan produces, and a dead end, are warnings | `playthroughs.summarize` |

How to read it:

- **A check that could not run fails.** An ablation or solo probe that did not finish is not a pass.
- **SKIP means nothing was declared.** A SKIP on b says the design was never written down.
- **Without `funWay`, the "ways" of d and e are the fallback classes** (section 2). They are a
  guess: a level whose solutions mix verb-level ways (a dash here, a crate there) gets a class
  per mix, and one mix can rest on everything another does. Declare the ways.
- **b, with kits declared:** a way counts as offered when some kit reaches it, and a kit that
  opens an undeclared way fails b.
- **c, d, e are judged in the level's own world**, not per kit.
- `verify` is the dependency check (are the level's components certified?). It fails on a missed
  `funExpect`, an F7 fail, or a scorecard that cannot be computed. `certify` does not run the gate.

---

### F1 — Multiplicity: *are there several ways?*

Encodes GDD §3.6 "always have at least 2 or 3 ways to defeat an enemy."

| Metric | Definition |
|--------|------------|
| `plan_count` | Number of plans returned. Carries a `truncated` flag. |
| `distinct_plans` | Plans counted once per ground-operator multiset: the same operators in another order are one plan. |
| `ways_declared` | Whether the classes come from `funWay` facts or from the fallback fingerprint. |
| `strategy_classes` | Number of strategy classes (section 2). |
| `redundancy` | `distinct_plans / strategy_classes`. |
| `plan_uniqueness` | Fraction of distinct plans whose ground-operator multiset does **not** strictly contain another plan's (diverse-planning *uniqueness*). A plan that is another plan plus a detour inflates every count without adding an idea. Re-binding variants are not supersets and stay unique. Exact up to 1500 distinct multisets, then a prefix sample (`plan_uniqueness_sampled`). |
| `padded_classes` | `(padded, base)` class pairs: the padded class's representative runs every **ground** operator of the base's, and more — the base idea plus a garnish. Ground terms, not names: freezing oil into sludge and then igniting the sludge is not the burn route plus a detour. |

**Bands.** `strategy_classes` ∈ [2, 5] passes. Below 2 → **fail** (one idea). Above 5 → **warn** (an
author cannot hold that many distinct intents; without `funWay` it is usually the fallback
fingerprint splitting on a verb).
`redundancy` > 10 → **warn**: the plan space is mostly re-binding noise, which inflates `plan_count`
without giving the player anything new to find. `plan_uniqueness` < 0.5 → **warn**; any
`padded_classes` → **warn**. These two are the defence against an agent raising multiplicity with
detour methods (fixture `padded_variants`).

When the planner runs out of memory the family says so ("planner ran out of memory") rather than
reporting "unsolvable". With `--loadouts`, `strategy_classes_across_loadouts` counts the classes that
appear under *any* winning loadout, since the default kit need not expose them all.

**Blind spot.** Without declared ways, `strategy_classes` is only as good as the fallback
fingerprint. It does not count alternatives a level puts in a `primitives` component, and in a
self-contained ruleset it counts every verb choice, including ones the owner would call the same
way (fixture `fake_multiplicity` shows the other direction: two names for the same operators are
one class).

---

### F2 — Distinctness: *are the ways actually different?*

This is the family that catches fake multiplicity — the failure mode a level like `multipath` is most
at risk of.

| Metric | Definition |
|--------|------------|
| `min_pairwise_distance` | Minimum over class pairs of `1 − J(a, b)`, where `J` is **weighted Jaccard** (`Σ min / Σ max`) over a bag combining the plan's operator-name multiset with its mechanism set. Each class is represented by its canonical (shortest, then lexicographically first) member. |
| `mean_pairwise_distance` | Mean of the same over all class pairs. |
| `mechanism_disjointness` | Fraction of class pairs whose mechanism sets are not nested in one another. |
| `way_pairs`, `independent_class_pairs` *(needs `--ablate`)* | For each pair of ways (declared labels, or fallback classes): the facts whose removal kills every plan of one and leaves the other alive. The pair **rests on different things** when each side has such a fact. `independent_class_pairs` counts those pairs; `ways_resting_on_the_same_things` lists the others. A fact both need (the target, a gate) is on neither side by definition. Gate d. |
| `shared_linchpin` *(needs `--ablate`)* | A single fact whose removal kills **all** classes. |
| `goal_target_linchpins` *(needs `--ablate`)* | Linchpins that name an atom from the goal itself — `enemy(gob)` for the goal `defeat(gob)`. Tracked but never counted as a flaw: delete the target and there is nothing to plan against, which is true of every level and says nothing about its design. They are also excluded when comparing classes, since a shared target is shared by definition and would otherwise mask genuine independence. |
| `shared_gates` *(needs `--ablate`)* | Facts every route needs **because a declared blocker needs them** — removing the fact also kills a `funBlockerGoal`. A corridor both routes walk through, or the Warden both routes rely on, is infrastructure the encounter passes through, not one idea under several names. Gates are reported as a note and excluded from independence. Cast facts (`role/2`, `signature/2`) are never linchpin candidates. |
| `ablation_conclusive`, `ablation_unknown_probes` | Whether every ablation probe finished. When any did not, linchpin and independence claims are withheld. |
| `landmark_facts`, `landmark_operators`, `landmark_ratio` | **Landmarks** (Hoffmann, Porteous & Sebastia 2004) over the enumerated set: facts every plan adds, operator names every plan uses, and landmark facts as a share of the mean facts a plan achieves. The goal's own effects are always landmarks; what else is there is the bottleneck every route must pass through. Reported, not banded. Cheap and observational, unlike `shared_linchpin`. |

**Bands.** `min_pairwise_distance` ≥ 0.4 passes; below `0.4 × severe_distance_factor` (0.2) is
*severe* → **fail** unless ablation proves the classes independent. At least one pair of ways
resting on different things passes; a pair that does not is a **warn** here and a fail of gate d.
A non-goal-target, non-gate `shared_linchpin` → **fail**: once gates
and goal targets are set aside, one fact that kills every route means the routes were never
independent (fixture `shared_linchpin`). Sampled or inconclusive ablation is reported as a **warn**.

**Ablation outranks distance.** When ablation confirms the classes depend on different facts, a
syntactic-distance shortfall is downgraded from fail to warn — the classes are surface-similar but
genuinely independent, which is a different (and much smaller) problem than a duplicate idea.

**Blind spot.** Operator-name distance ignores arguments, so "companion A does it" vs "companion B
does it" correctly reads as *identical* — but so does "burn the goblin" vs "burn the ogre," which a
designer might consider different. Ablation is the honest test; the syntactic distance is the cheap
one.

---

### F3 — Depth: *is the plan worth executing?*

Encodes GDD §3.6 — *"is 'I cast fireball and everyone dies' a satisfying plan?"* — and distinguishes a
**combo** from a **chore**.

| Metric | Definition |
|--------|------------|
| `plan_length` | min / median / max operator count across plans. |
| `causal_depth` | Longest path in the plan's **causal DAG**, in operators. Three edge kinds, in decreasing strength of evidence: **consumes** (`i` adds a fact `j` deletes); **enables** (`i` adds a fact a method ancestor of `j` consumed, evaluated *after* `i` ran); **provides** (`i` is the first producer of a fact not true initially that a method ancestor of `j` consumed — see §3a). This is the Primer → Catalyst → Detonator depth. |
| `interlock` | Fraction of operators participating in at least one causal edge. A chore of independent actions scores 0; a true chain scores 1. |
| `decomposition_depth` | Maximum tree depth of the decomposition. |
| `world_chain_ratio` | Share of causal edges whose linking fact names no actor — `wet(goblin)` enabling an electrocution, not `inside(companionA)` enabling a door. Breath of the Wild's "multiplicative" design: the world does the work. Reported, not banded; `null` when no plan has an edge. Inherits the actor convention's blind spot (an enemy-first operator makes the enemy an "actor"). |

**Bands.** `plan_length` ∈ [3, 12] (configurable). `causal_depth.min_class` ≥ 3: the depth is
judged on the **shallowest** class (`shallowest_class`), since one deep way does not excuse a
shallow one. A class's depth is that of its representative, its shortest plan. Gate e.
`interlock` ≥ 0.5.

**Blind spot.** The causal graph links an operator that *adds* a fact to a later condition that
reads it. It does not link an operator that *deletes* a fact to a later `not(...)` condition:
`opUnlock(gate)` deleting `locked(gate)` and a companion then walking through reads as two
unrelated steps. Depth and teamwork are understated in rulesets that work that way (doors).

`interlock` measures *participation*, not *necessity* — an operator on a causal edge
may still be removable. True necessity requires re-planning without it, which is deliberately not done
here for cost reasons. `causal_depth` also cannot see effects that exist only in the game engine
(an operator whose real consequence is visual or spatial, like `opSynchronizeOnPlates`).

---

### F4 — Choice structure: *the X-of-Y lattice*

The user's target structure. `multi_use_factor` is what makes this a puzzle rather than a 1:1
blocker↔pick matching exercise.

| Metric | Definition |
|--------|------------|
| `loadout_feasibility` | Fraction of the C(Y, X) loadouts under which the **encounter goal** has a plan (one persistent world). |
| `loadout_feasibility_independent` | Fraction under which every blocker has a plan **on its own** from the start world - the old rule, kept as a diagnostic. A gap between the two is a shared consumable. |
| `shared_resource_loadouts` | Loadouts that win every fight independently but not the encounter. |
| `unknown_probes` | Loadout probes that did not finish; feasibility is computed over the rest and the shortfall is reported. |
| `winning_loadout_count` | Absolute count of winners. |
| `minimal_cover_count` | Winners with no winning proper subset — the genuinely distinct "answers." |
| `multi_use_factor` | Mean number of blockers a single choice addresses, averaged over the choices that address at least one. A choice *addresses* a blocker when dropping it from an evaluated loadout loses that blocker — so this measures work done, not mere co-presence. Dead choices are excluded from the mean: they are reported separately, and counting them here would conflate "my picks are single-purpose" with "some picks are red herrings", which are different problems with different fixes. |
| `mandatory_choices` | Choices present in *every* winning loadout — a tax, not a choice. |
| `dead_choices` | Choices present in *no* winning loadout — red herrings. |
| `near_miss_count` | Loadouts solving all but exactly one blocker. |
| `slots`, `order_sensitive_loadouts` | The declared slots, and the loadouts that win under one assignment of picks to slots and lose under another. |
| `kit_ways`, `ways_across_loadouts` | The ways each winning kit reaches, and their union. |
| `kits_solving_all_ways` | Winning kits that reach every way: with one of those, the kit choice chooses nothing. |
| `dominated_kits` | `(strong, weak)` pairs: the strong kit reaches every way the weak one does, and more. |
| `blocker_solvers`, `choke_points` | How many kits clear each blocker alone; a blocker under `blocker_solvers_min` (2) is a choke point. |
| `kits_with_undeclared_ways` | Kits under which a plan uses no declared way. |

**Bands.** `loadout_feasibility` ∈ [0.05, 0.4] passes. At or above `feasibility_saturated_at` (0.95)
→ **fail**: no scarcity, any pick wins. At or below `feasibility_unsatisfiable_below` → **fail**:
nothing wins. `multi_use_factor` ≥ 1.5. Not all X mandatory. `dead_choices` ≤ 40% of Y — too many
red herrings are noise; **no minimum**, a level with no dead pick is not penalised. `near_miss_count`
≥ 1 — near misses are what make a wrong attempt feel *close* rather than random. A kit that
reaches every way, a dominated kit and a choke point are each a **warn** here. Gate f makes three
of these hard: a kit that reaches every way, any mandatory pick, any dominated kit. A level that
declares a choice space but was run without `--loadouts` reports **"declared but not measured"**.

**Blind spot.** F4 is combinatorial. Large Y requires sampling, which makes `loadout_feasibility` an
estimate. Whenever a cap or sample is applied it is **reported in the scorecard**, never applied
silently.

---

### F5 — Discovery difficulty: *is it a puzzle to find?*

**This is the weakest family. It is built from proxies and is expected to need the most iteration.**
Read its numbers as conversation starters.

| Metric | Definition |
|--------|------------|
| `decision_breadth` | Mean number of method alternatives of each task signature that appears on some plan's decomposition path. An alternative is a method whose `if()` held at least once in this level's search: a method that can never apply here is not counted, however many a shared library defines. Single-method primitives count, which drags the mean down by design. |
| `search_cost` | Planner resolution steps divided by median plan length. Reported as `unavailable` when the build does not surface a step count. |
| `insight_depth` | Minimum over classes of the number of operators whose added facts are first consumed **≥ 2 operators later** — a setup move you have to plan ahead for, rather than a greedy next step. |
| `red_herring_ratio` | Fraction of world entities (atoms appearing in level facts) that appear in no plan. |
| `solution_information_bits` | **Solution information** (Chen, White & Sturtevant, AIIDE 2023): `−log₂ P(solve)` for a player who, at each task on the way, picks uniformly among the methods that can apply in this level (the same `k` as `decision_breadth` — Pelánek's "alternatives to refute"). Plans are merged into a trie of (task, method) decisions; at each node every distinct winning method contributes `P(child)/k`, and binding variants (the same choices landing on different ground tasks) count by their best, not their sum. |
| `easiest_plan_bits` | The MSI analogue (Shen & Sturtevant 2024): min over plans of `Σ log₂ k` along that plan's decisions — the fewest bits that specify one solution. Always ≥ `solution_information_bits`. |
| `solution_information_per_class` | The easiest plan's bits within each strategy class. |

Two further numbers are reported but not banded, because it is not yet clear what a good value is:
`planner_dead_ends` and `planner_nodes_explored`.

**Bands.** `decision_breadth` ≥ 2. `solution_information_bits` ≥ 1 — below one bit a player picking
methods at random solves the level more often than not. There is deliberately **no upper band** yet:
the only evidence for what "too hard" means comes from human ratings (`fun-calibrate`, §8).
`insight_depth` ≥ 1 — at least one non-greedy move must be
required. Note this is a **minimum over classes**: one route that demands foresight does not make the
level non-greedy if another route can be played straight through. `red_herring_ratio` ≤ 0.6 and **no
minimum** - unused scenery is a tool the author may use, not something the scorecard rewards -
counting only entities outside the declared choice space (those are F4's to judge, via
`dead_choices`, and would otherwise be counted twice).

`planner_dead_ends` counts the failed nodes in the solutions' trees and `planner_nodes_explored`
the distinct nodes across them. Since a tree now holds one solution, the first is usually 0; the
methods that were tried and left are in `triedMethods`. A banded difficulty metric built on them
is still future work.

**Blind spot.** `search_cost` measures the **planner's** difficulty, which correlates with but is not
the player's. On this build it is usually `unavailable`: `FindAllPlans` does not update the Prolog
resolution-step counter, which only tracks `PrologQuery`. The literature agrees this is the wrong
target: in Pelánek's Sudoku study raw backtracking correlated r = .25 with human solve time, a
human-search model r = .95. That is why solution information models the *player's* choice, and why
the planner-effort counts stay unbanded.

`solution_information_bits` has its own blind spots. Its player is a novice: a method whose `if()`
never holds in the level is left out, but one that holds somewhere still counts everywhere, so the
bits overstate difficulty wherever a condition is visibly false at that point. And choices that are bindings rather than methods (which companion, which
tool under `first`) are invisible to it.

---

### F6 — Cooperation: *does any one companion carry the plan alone?*

Encodes GDD §2 (*"No single entity can overcome significant challenges alone"*) and §3.6 (*"no single
companion can solo the map, whoever controls it"*).

**The pillar is cooperation, not human presence.** A plan that two companions complete together is
fine whether or not the human-controlled companion is one of them. What may never happen is one
companion doing everything. Two things say so, and both are hard (gate c): `single_actor_plans`,
read off the plans, and the **solo probe**, read off the world. The seat metrics (`soloable_plans`,
`player_load`, `player_decision_points`, `player_causal_out`) describe how much the controlled
companion has to do and decide *in the seat the level gives it*. They are level-design
diagnostics, useful for choosing which companion the human should be, and never more than a
**warn**.

**Who acts.** The player character and the AI companions are interchangeable in ability, so
cooperation has to come from *task roles*. An operator's **actors** are its arguments that are a
`companion/1` of the level, wherever they sit: the vocabulary writes some operators target-first
(`opAggro(?e, ?a)`). An operator that names no companion (`opUnlock(gate)`, `opApplyTag(wet, gob)`)
is the doing of the companions its nearest enclosing task names. A level narrows one operator to
a single argument with `funActor(opName, index)`: a shield cast *on* a companion names it without
it acting. An operator is **consequential** unless it is an "already true" operator (name matches
`Already|^opStay|Not[A-Z]`, the linter's rule) or is declared `funNoop(opName)`. Its del/add do
not decide it: `opUseSkill` changes no fact and is what the caster does. A **player action** is a
consequential operator the controlled companion (`player_atom`) acts in.

**The solo probe.** For each companion, every fact that mentions another companion is removed and
the level is planned again. A plan found there is a solo win, unless it still names a removed
companion (a rule that writes a companion's name survives the removal of its facts). It runs on
every `fun` and `gate`: one re-plan per companion.

| Metric | Definition |
|--------|------------|
| `single_actor_plans` | Plans whose consequential operators have at most one actor between them - one companion, whoever controls it, does everything. |
| `solo_winners` | Companions that still have a plan with every other companion removed. |
| `soloable_plans` | Plans with no player action: the AI companions complete the level while the controlled companion stands idle. |
| `player_load` | Player actions as a fraction of consequential operators, across all plans. |
| `passive_involvement` | Operators that name the player without the player being the actor (being shielded, being lured to). Reported, not banded. |
| `teamwork_edge_ratio` | Fraction of causal edges (F3's graph) whose two operators have **different actors** - a companion's move that the player's move depends on, or the reverse. |
| `player_causal_out` | Fraction of player actions that feed a later operator. A player whose moves nothing depends on is pressing buttons. |
| `player_decision_points` | Nodes of the plan-space **trie** (all plans overlaid as operator prefixes) where at least two next steps lead to different plans and at least one is the player's own action. Choosing to act, or to let a companion open instead, is a decision; a fork among companion operators alone is the planner's, and a fork whose branches are the same plans in another order is nobody's. |
| `player_criticality` *(needs `--ablate`)* | Whether removing every fact mentioning the player kills all plans. |

**Bands.** `single_actor_plans` == 0 and no `solo_winners` are the family's **hard fails**: one
companion carried a plan alone, or can. Everything else is a **warn** about the seat: `soloable_plans` == 0; `player_load` ∈ [0.2, 0.6]
(below is a spectator, above is micromanagement); `teamwork_edge_ratio` ≥ 0.2;
`player_decision_points` ≥ 1.

**How a ruleset guarantees the pillar.** Not with an ability only the player has, but with task
roles that consume state: a primer role and a pay-off role that the same companion cannot fill
(roles bound to distinct companions with `\==`, or a `free(?slot)` token deleted when a role is
taken). The test is structural, and it is what the solo probe runs: with a single companion the level must have **no plan**, and removing the role
exclusivity must be what brings a single-actor plan back.

The one-companion fixtures (`single_path`, `chore`, `one_shot`, ...) fail F6 on `single_actor_plans`
by construction; their calibration tests pin that reading and assert the controlled companion is
never blamed for it.

**Blind spot.** Every companion an operator names counts as acting in it, so an operator that
names a second companion as its target (`opShield(?a, ?b)`) hides a single-actor plan unless the
level declares `funActor`. The solo probe does not depend on this. The probe has its own limit: it
removes facts, so a ruleset whose rules name a companion is judged by the names its plans use.

---

### F7 — Intent: *is the plan set the one the design declares?*

Encodes Smith, Butler & Popović, *Quantifying over Play* (FDG 2013): puzzle quality depends heavily
on the **absence of unwanted solutions**. An enumerating planner can check "no plan avoids the
intended concept" exactly. A second route the author never meant looks like good design to F1–F6,
since it adds a class, stays distant, and has its own chain (fixture `shortcut`). Only a
declaration can catch it.

```prolog
funWay(wet, wetAndFreeze).           % the ways: every way has a plan, every plan has a way
funWay(oil, oilAndBurn).
funIntended(combo, opElectrocute).   % group `combo`: every plan uses at least one member
funIntended(combo, opIgnite).
funIntended(opClear).                % one-member group named after its member
funForbidden(opBribe).               % no plan may use this
```

A `funIntended` / `funForbidden` member matches a plan when an operator has that name, or the
plan uses the component (mechanism) of that name. A `funWay` name matches a method or task on the
plan's decomposition path (`wetAndFreeze` or `wetAndFreeze/1`), or an operator.

| Metric | Definition |
|--------|------------|
| `declared`, `ways`, `intended_groups`, `forbidden` | What the level declared. |
| `plans_per_way`, `ways_without_plans` | Plans using each declared way; the ways with none. |
| `plans_outside_ways` | Plans that use no declared way: an undeclared way to win (fixture `gate_undeclared_way`). |
| `shortcut_plans` | Per group, the plans that use none of its members. |
| `forbidden_plans` | Per forbidden member, the plans that use it. |

**Verdicts.** Undeclared → **skip**. A way without a plan, a plan outside every way, a shortcut
or a forbidden use → **fail**, with the first offending plan quoted. Gates b and g. Composite weight is **0**: a shortcut is a defect, not a low grade, and must
not be averaged away. `fun` exits 2 on an F7 fail, and `verify` fails the level.

**Blind spot.** It checks names, not meaning. An operator renamed to dodge the check dodges it, and
an intended group that is too broad (a primitive every route uses) passes vacuously.

## 5. The composite score is a diagnostic

A single weighted `fun_score` ∈ [0, 1] is emitted as a convenience for later automated level
generation, computed from explicit per-family weights in `metrics.json`. It is rendered as
"diagnostic composite", it is **never a target**, it is never wired into `certify`, and the `fun`
command's exit code does not depend on it. `fun` exits 2 when the plan set is unusable (truncated,
or F1 fails: unsolvable or a single idea) or the level breaks its declared intent (F7 fails).

**It is the least trustworthy output in this document.** It collapses the F1-F6 verdicts (F7 carries no weight) into
one number and thereby hides exactly the information an author needs. Use the per-family profile.
The composite exists so that a fitness function can be derived from the same extraction layer later,
not because a level's fun is one-dimensional.

The composite is **withheld entirely** when the plan space is truncated (see below).

## 6. Truncation

`FindAllPlans` can return partial results when the memory budget is exhausted. Metrics computed over a
partial plan set are meaningless — `plan_count`, `redundancy`, `loadout_feasibility` and every
distinctness number silently become wrong rather than merely imprecise.

The tool therefore detects truncation (an out-of-memory error, or hitting the configured plan cap),
prints **"plan space truncated"** prominently, and **refuses to emit a composite score**. Individual
family numbers are still shown, marked as unreliable. The same discipline applies to every
counterfactual probe (§3a): an unfinished probe is `unknown`, and nothing is concluded from it.

## 7. Calibration

No current level is a positive exemplar. Metrics are therefore calibrated against fixtures that are
degenerate **by construction** — one tiny level per failure mode in `tests/fun_fixtures/` — rather than
against a ranking of levels nobody likes. They are metric calibration cases, not model levels: a
level can pass every family, and the gate, with a ruleset whose design is poor. The scorecard
measures the shape of the plan space, not the quality of the rules.

| Fixture | Must be flagged by |
|---------|--------------------|
| `single_path` — exactly one plan | F1 |
| `fake_multiplicity` — two named strategies that run the same operators | F1: one class, 12 distinct plans for 24 found |
| `same_plan_reordered` — two methods, the same operators in another order | F1: one distinct plan; F6: the fork is not a decision |
| `shared_linchpin` — three "strategies", all dying to one fact | F2 `shared_linchpin`, under `--ablate` only |
| `one_shot` — a single operator wins | F3 length, `causal_depth` |
| `chore` — causally independent operators | F3 `interlock` |
| `any_loadout_wins` — every X-of-Y works | F4 `loadout_feasibility` ≈ 1 |
| `one_to_one` — each pick solves exactly one blocker | F4 `multi_use_factor` ≈ 1 |
| `slot_order` — a pair of picks that wins one way round only | F4 `order_sensitive_loadouts`; the sweep must find the winning assignment |
| `companions_solo` — two companions win while the controlled one is idle | F6 `soloable_plans` > 0 as a **warn**, with `single_actor_plans` == 0: the pillar holds, the seat is the finding |
| `shared_consumable` — one token, two blockers | F4: `loadout_feasibility_independent` > `loadout_feasibility`; the level has 0 plans under a loadout that wins each fight |
| `nominal_player` — the player waits and is shielded, declared with `funNoop` / `funActor` | F6 `player_load` 0, `passive_involvement` > 0 |
| `actor_override` — `funActor` and `funNoop` declared | F6 reads the declared index |
| `shortcut` — a pit trap wins a level declared to be about soak → conduct → shock | F7 `shortcut_plans`, gate g; F1–F3 and F6 stay clean, which is the point |
| `padded_variants` — two extra "strategies" that are the real plan plus a stroll | F1 `plan_uniqueness` 1/3, `padded_classes` |
| `reference_good` — breach three blockers with the chosen tools, then run the vault one of two ways | no family fails; F4 warns (every winning kit opens both routes) and F5 warns (its alternatives never apply) |

`tests/test_fun_metrics.py` asserts each fixture trips its intended family **and that the families it
is not about stay clean** — that second half is what makes these calibration tests rather than smoke
tests. A metric that flags everything is as useless as one that flags nothing. `reference_good` was
built to pass every family and is kept for that; it is not a target pattern (the owner rated it 1
star: a script of one-off helpers).

The gate has its own set, in `tests/test_fun_gate.py`. `gate_clean` passes every gate; each of the
others is `gate_clean` with one thing changed, and must fail its own gate **and no other**:

| Fixture | The change | Fails |
|---------|------------|-------|
| `gate_clean` | — | nothing |
| `gate_undeclared_way` | a third way, on the ice, that no `funWay` declares | b |
| `gate_solo_way` | the oil way no longer asks for two distinct companions | c |
| `gate_shallow_way` | the oil way skips the oil: a decoy and one cast | e |
| `gate_dominant_kit` | a storm skill that both chills and burns | f |

Gate d is covered by a level the test builds (the wet way again behind a cheer), g by `shortcut`,
h by a zero budget.

The `shared_linchpin` pair of tests is the load-bearing one for ablation: the first asserts F2
**passes** observationally (distance 0.86, three classes, distinct operators), the second that it
**fails** under `--ablate`. If the first ever starts failing, the second stops proving anything.

### The real levels and examples — 2026-11-10

`gate` on each, none of them declaring ways, kits or intent (b, f and g SKIP everywhere):

| ruleset | plans | classes | a | c | d | e | h | gate |
|---------|------:|--------:|---|---|---|---|---|------|
| `gamehack_gh4` | 4 | 1 | pass | pass | FAIL (one way) | pass (4) | pass | FAIL |
| `gamehack_gh7` | 12 | 2 | pass | pass | pass | pass (4) | pass | pass |
| `gamehack_multipath` | 48 | 2 | pass | pass | pass | pass (4) | pass | pass |
| `gamehack_mvp` | 1 | 1 | pass | pass | FAIL (one way) | pass (4) | pass | FAIL |
| `puzzle1` | 1 | 1 | pass | pass | FAIL (one way) | pass (9) | pass | FAIL |
| `Examples/Combos.htn` | 8 | 3 | pass | pass | pass | pass (4) | pass | pass |
| `Examples/CombosLevel.htn` | 6 | 2 | pass | pass | pass | pass (4) | pass | pass |
| `Examples/CrissCross.htn` | 5 | 3 | pass | pass | FAIL | pass (3) | pass | FAIL |

Two of these readings are the fallback fingerprint's, not the level's:

- `Combos` has three classes because the fallback splits `oilAndBurn` by whether the caster holds
  the fire skill or fetches it. By the owner's rule that is one way.
- `CrissCross` fails d because its classes are mixes of crossing ways (a dash; a dash plus a
  crate on the plate), and one mix rests on everything the other does. Declaring the ways
  (`funWay`) replaces the mixes by the ways themselves.

## 8. Usage

```bash
source .venv/Scripts/activate

PYTHONPATH=src/Python python -m htn_components gate gamehack_multipath        # the hard checks (section 4a)
PYTHONPATH=src/Python python -m htn_components gate Examples/CrissCross.htn    # a standalone ruleset

PYTHONPATH=src/Python python -m htn_components fun levels/gamehack_multipath
PYTHONPATH=src/Python python -m htn_components fun levels/gamehack_multipath --ablate --loadouts
PYTHONPATH=src/Python python -m htn_components fun levels/gamehack_multipath --json --md report.md
PYTHONPATH=src/Python python -m htn_components fun-all
PYTHONPATH=src/Python python -m htn_components fun-compare gamehack_mvp gamehack_multipath

# expressive range across levels (Smith & Whitehead): are the levels spread out, or one level many times?
PYTHONPATH=src/Python python -m htn_components fun-all --range solution_information_bits teamwork_edge_ratio

# held-out human signal: record ratings, then see which metrics track them
PYTHONPATH=src/Python python -m htn_components fun-rate gamehack_mvp --rating 4 --rater alice --note "the lure felt clever"
PYTHONPATH=src/Python python -m htn_components fun-calibrate
```

**Declared expectations.** A level's hypothesis can be kept as a regression test:

```prolog
funExpect(strategy_classes, atLeast, 2).                  % any family; refused if ambiguous
funExpect(f6_player, player_decision_points, atLeast, 2). % named family
funExpect(plan_length_median, atMost, 8).                 % nested metrics flatten with _
funExpect(f7_intent, verdict, pass).                      % shorthand for verdict equals
```

Operators are `atLeast`, `atMost` and `equals`. `fun` prints each expectation as ok or MISS.
`gate` fails row b on any miss. `verify` **fails the level** on any miss, on an F7 fail, and when
the scorecard cannot be computed at all (an exception while scoring used to let `verify` pass).
`gate` runs the ablation and the loadouts, so an expectation can name any metric there. `verify`
runs neither, so under `verify` a metric that needs one reads as "no such metric".

**The rating log.** `fun-rate` appends one JSON line to `levels/fun_ratings.jsonl` holding:
- the human's 1–5 rating and a note;
- the level's source hash;
- every numeric scorecard metric at that moment. Metrics keyed by a level's own labels (class
  names, fact names) are left out.

`fun-calibrate` ranks every metric, and the composite, by Spearman correlation with the ratings once
there are at least 5. Keep the ratings away from the agent that iterates on a level. If the visible
metrics rise while ratings fall, the metrics are being gamed.

```bash
PYTHONPATH=src/Python python -m htn_components verify gamehack_mvp            # deps + tests + plan + scorecard; fails on funExpect, F7, or no scorecard
PYTHONPATH=src/Python python -m htn_components play gamehack_mvp --class wetAndFreeze
PYTHONPATH=src/Python python -m htn_components play gamehack_mvp --solution 0 -i
```

`--ablate` and `--loadouts` re-plan many times and are disk-cached under
`.htn_metrics_cache/`, keyed by (level source, dependency sources, fingerprint config, extractor
version, perturbed fact set). A second run over an unchanged level is fast; editing a dependency
invalidates the cache.

From an AI assistant, the same scorecard is `indhtn_fun(level, ablate, loadouts)` on the MCP server,
and the level is *played* rather than scored with `indhtn_load_level` → `indhtn_observe` →
`indhtn_actions` → `indhtn_act` → `indhtn_explain`. See `docs/reference/level-design-loop.md`.

## 9. Deliberately out of scope (v1)

- **Wiring the gate into `certify`.** `gate` is its own command; `certify` is about components.
- **A GUI panel.**
- **Any C++ change.** Including the full-`PlanState` tree export that F5 wants.

## 10. Architecture

`src/Python/htn_metrics/`, consumed by the `htn_components` CLI and the MCP level tools. It reuses
rather than reimplements: `ComponentLoader` (dependency-ordered assembly, `operator_owner`,
`resolve_sources`), `parse_htn` (AST), and `indhtnpy.HtnPlanner`.

| Module | Responsibility |
|--------|----------------|
| `extract.py` | One planning run → a `PlanSpace` dataclass. The single source of raw data for every metric. |
| `canonical.py` | Declared ways (`funWay`), the fallback fingerprint, equivalence classes, distinct plans, pairwise distance (F1, F2). |
| `causal.py` | Per-plan causal graph from operator del/add; `causal_depth`, `interlock`, `insight_depth`, intermediate-state reconstruction (F3, F5). |
| `counterfactual.py` | The shared perturbation harness: single-fact **ablation** (F2, way pairs), the **solo probe** (F6) and **X-of-Y loadout enumeration** with slots, dominance and choke points (F4), over one disk cache. |
| `metrics.py` | The seven families as pure functions over `PlanSpace`. |
| `structure.py` | For-all plan-set properties: intent (F7), uniqueness and padding (F1), landmarks (F2), world chains (F3), solution information (F5). |
| `expect.py` | `funExpect` declarations checked against a flattened scorecard. |
| `calibration.py` | The human rating log and Spearman correlation (`fun-rate`, `fun-calibrate`). |
| `config.py` + `metrics.json` | Bands, weights, caps — the iteration surface. |
| `agency.py` | `ActorConvention`: the companions acting in an operator, whether it is consequential (F6, trie, MCP play). |
| `trie.py` | `PlanTrie`: the plan space as operator prefixes; player decision points; companion auto-advance (F6, MCP play). |
| `narrate.py` | Operators, companion intentions and facts as sentences (`play`, MCP play). |
| `profile.py` / `report.py` | `profile_level` (plan + solo probe + counterfactuals + verdicts + expectations + budget, harness closed in `finally`); terminal scorecard, `--json`, `--md`, the `fun-all` table and `--range` grid. |
| `gate.py` | The hard gates read off a profile; the `gate` table (section 4a). |

Two small additions were made outside the package, both additive:

- `ComponentLoader` gained `sources` and `method_owners` accessors, so metrics can re-parse exactly
  what the planner was given without re-walking the dependency graph.
- `extract.ground_solution` / `extract.replay_states` are public, and are now used by
  `htn_test_framework.get_plan_timeline` and `cli.play_interactive` to reconstruct **intermediate
  states**. The planner exposes only the initial and final fact sets; replaying each operator's
  `del`/`add` fills in every step between, and the result is asserted equal to `GetSolutionFacts` in
  the test suite. This closes the two standing "TODO: implement intermediate state tracking"
  comments.

## 11. Status

Implemented: the seven families, the gate (2026-11-10), declared ways, the solo probe, `funExpect`,
the rating log, the counterfactual harness with tri-state probes and dependency-aware caching,
encounter feasibility with slots and dominance, the agency metrics, the plan trie, narration, and
the player-perspective MCP loop. Tests: `python -m pytest tests` (`test_fun_metrics.py`,
`test_fun_gate.py`, `test_fun_counterfactual.py`, `test_fun_agency.py`, `test_replay_sources.py`,
`test_narrate.py`) and `mcp-server/tests/test_level_tools.py`.

Two older systems were removed on 2026-11-10, their useful checks moved here: the loadout-sweep
harness and DAG tool that lived beside the MCP server (the `indhtn_quality` package: dominance, choke points and the both-orders
sweep are now in F4, causal depth is F3), and `htn_evaluator.py` with the `evaluate` and
`library-coverage` commands.

Not done, deliberately: the gate is not wired into `certify`; there is no GUI panel. Known gaps:
the causal graph does not see a deletion that enables a `not(...)` condition (F3 blind spot); the
planner reports no resolution-step count for `FindAllPlans`, so the budget is wall-clock time and
tree nodes. Backlog, ranked by evidence × computability in
`research/fun-cross-reference.md` §5.5: the catch (tempting dead-end prefixes, from method-failure
tracking), campaign novelty and difficulty steps, noisy-policy leniency, persona spread; also
telegraphed enemy intent (`intends/3`), a cost model (`funCost/2`) for nondominated approaches
across time/risk/resources, companion inclinations, and playthrough-derived metrics (observed
decision breadth, recovery after a mistake) once `.playthroughs/` holds data.

## 12. Design recommendations

Things the metrics and the play loop surfaced that are decisions for the GDD, not for this tool.

- **Tactical Focus should default to the companions' intentions and the local affordances, not to
  full plans.** Playing a level through the MCP tools, the
  interesting moment is reading
  "Arcanist: I'll freeze the corridor" and deciding whether to let her, or to push the swarm onto the
  oil first. A full plan shown up front turns that into a button. Full plans belong behind an
  explicit "show me the whole idea" assistance step.
- **Every decision the scorecard counts must be visible in play.** `player_decision_points` counts
  forks in the plan space; a fork the player cannot see (because the companions have already
  committed) is the planner's, not the player's. Telegraphed companion intent is the cheapest way
  to make a fork visible; telegraphed enemy intent is the next.
- **Persistent terrain is the cheapest source of depth.** The gap between encounter and independent
  feasibility only exists when a fight consumes something the next fight wants. Prefer a reaction
  that rewrites the world over a new ability.
