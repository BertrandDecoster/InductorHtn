"""The game under levels/three_paths, as a turn machine.

`level.htn` states rules; this file is the game those rules must always hold in. One step is
one simultaneous turn, in the phases of the real env (PufferLib `companions`):

    1. intents   enemies decide from the world as the turn begins; each companion picks one action
    2. motion    teleports, dashes and walks, all at once
    3. tags      every cast lands together, on the world after the motion
    4. timers    closeness, stuns, lit locks and cooldowns tick

What the HTN does not see lives here: how long things last. `LINGER`, `STUN`, `LOCK_LIT` and
`COOLDOWN` are the whole of it, and `design.md` ("The contract with the game") says which
HTN rule each one keeps true. The world itself (places, links, skills, weaknesses) is read
from the facts of `level.htn`, so the two cannot drift apart.

Stdlib only; it never calls the planner.
"""

import os
import re
from collections import deque
from typing import Callable, Dict, Iterable, List, Optional, Tuple

LINGER = 2      # turns a companion who walked out of a place is still close to it (that turn, and the next)
STUN = 2        # turns a stunned enemy cannot act, after the turn the stun landed
LOCK_LIT = 2    # turns a struck lock stays lit (the turn it is struck, and the next)
COOLDOWN = 3    # turns a companion's skill is unusable after a cast, a dash or a teleport

# What the numbers must satisfy for the rules of level.htn to hold (test.py checks the rules):
#   LINGER >= 1      the enemy follows the turn after its target left: a walker must still be
#                    close in the turn it leaves, the only turn the enemy is in the pool without it
#   COOLDOWN >= 1    whoever leapt cannot cast before the enemy has left the pool
#   STUN <= LINGER   a stun cannot hold an enemy in a pool longer than a walker stays close
assert LINGER >= 1 and COOLDOWN >= 1 and STUN <= LINGER

Action = Tuple[str, ...]
WAIT: Action = ("wait",)


# --- reading the level's facts ------------------------------------------------------------

def _statements(text: str) -> Iterable[str]:
    text = "\n".join(line.split("%", 1)[0] for line in text.splitlines())
    depth, start = 0, 0
    for i, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "." and depth == 0 and (i + 1 == len(text) or text[i + 1].isspace()):
            yield text[start:i].strip()
            start = i + 1


def _term(text: str) -> Tuple[str, List[str]]:
    match = re.match(r"^\s*([A-Za-z_]\w*)\s*\((.*)\)\s*$", text, re.S)
    if not match:
        return text.strip(), []
    args, depth, current = [], 0, ""
    for ch in match.group(2):
        if ch == "," and depth == 0:
            args.append(current.strip())
            current = ""
            continue
        depth += ch == "("
        depth -= ch == ")"
        current += ch
    args.append(current.strip())
    return match.group(1), args


def read_facts(path: str) -> Dict[str, List[List[str]]]:
    """Every ground fact of the file, by name. Rules, methods and operators are skipped."""
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    facts: Dict[str, List[List[str]]] = {}
    for statement in _statements(text):
        if statement and ":-" not in statement and "?" not in statement:
            name, args = _term(statement)
            facts.setdefault(name, []).append(args)
    return facts


LEVEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "level.htn")


class World:
    """What never changes during a game."""

    def __init__(self, path: str = LEVEL, kit: Optional[Dict[str, str]] = None):
        f = read_facts(path)
        one = lambda name: [a[0] for a in f.get(name, [])]
        self.companions = one("companion")
        self.enemies = one("enemy")
        self.objects = one("object")
        self.locations = one("location")
        self.links = {(a, b) for a, b in f.get("linked", [])}
        self.blockers = {(a, b): _term(c) for a, b, c in f.get("blockedLink", [])}
        self.reach = {(a, b): m for a, b, m in f.get("reachable", [])}
        self.static = set(one("static"))
        self.plates: Dict[str, List[str]] = {}          # door -> the locations of its plates
        where = {x: l for x, l in f.get("at", [])}
        for plate, door in f.get("plateOpens", []):
            self.plates.setdefault(door, []).append(where[plate])
        self.locks = {k: (tag, door) for k, tag, door in f.get("tagOpens", [])}
        self.location_tags = {l: t for l, t in f.get("locationCanApplyTag", [])}
        self.carriers = {c: t for c, t in f.get("carriesLocationTag", [])}
        self.combos = {(b, t) for b, t in f.get("locationCombo", [])}
        self.weak: Dict[str, set] = {}
        for e, base, tag in f.get("vulnerableToLocationCombo", []):
            self.weak.setdefault(e, set()).add((base, tag))
        self.skill_tags: Dict[str, List[str]] = {}
        for s, tag in f.get("skillAppliesTag", []):
            self.skill_tags.setdefault(s, []).append(tag)
        self.skill_props: Dict[str, set] = {}
        for s, prop in f.get("skillHasTag", []):
            self.skill_props.setdefault(s, set()).add(prop)
        self.grants = {o: s for o, s in f.get("canGetSkillFrom", [])}
        self.immune = {(x, tag) for x, tag in f.get("immune", [])}
        self.home = {e: l for e, l in f.get("home", [])}
        self.start = where
        self.locked = set(one("locked"))
        self.skills = dict(kit) if kit else {a: s for a, s in f.get("hasSkill", [])}

    def neighbours(self, l: str) -> List[str]:
        return sorted(b for a, b in self.links if a == l)


# --- the game -------------------------------------------------------------------------------

class Game:
    def __init__(self, world: World):
        w = self.w = world
        self.pos = {x: w.start[x] for x in w.companions + w.enemies}
        self.things = {x: w.start[x] for x in list(w.locks) + list(w.grants)}
        self.skill = dict(w.skills)
        self.cooldown = {a: 0 for a in w.companions}
        self.aggro: Dict[str, Optional[str]] = {e: None for e in w.enemies}
        self.linger: Dict[str, Tuple[str, int]] = {}   # companion who walked out -> (the place left, turns)
        self.stunned = {e: 0 for e in w.enemies}
        self.rooted: set = set()
        self.dead: set = set()
        self.down: set = set()
        self.locked = set(w.locked)
        self.tags = dict(w.location_tags)
        self.lit: Dict[str, int] = {}
        self.turn = 0

    def copy(self) -> "Game":
        g = Game.__new__(Game)
        g.w = self.w
        for name in ("pos", "things", "skill", "cooldown", "aggro", "linger", "stunned", "tags", "lit"):
            setattr(g, name, dict(getattr(self, name)))
        for name in ("rooted", "dead", "down", "locked"):
            setattr(g, name, set(getattr(self, name)))
        g.turn = self.turn
        return g

    def key(self) -> tuple:
        frz = lambda d: tuple(sorted(d.items()))
        return (frz(self.pos), frz(self.skill), frz(self.cooldown), frz(self.aggro), frz(self.linger),
                frz(self.stunned), tuple(sorted(self.rooted)), tuple(sorted(self.dead)),
                tuple(sorted(self.down)), tuple(sorted(self.locked)), frz(self.tags), frz(self.lit))

    # what the level's goal asks: the ogre dead, nobody of ours caught
    @property
    def won(self) -> bool:
        return all(e in self.dead for e in self.w.weak) and not self.down

    @property
    def lost(self) -> bool:
        return bool(self.down)

    # --- the world as it stands ---

    def pool(self, l: str) -> Optional[str]:
        """The tag location `l` gives now: its own, or one carried by something standing there."""
        if l in self.tags:
            return self.tags[l]
        for c, tag in self.w.carriers.items():
            if self.pos[c] == l and c not in self.dead:
                return tag
        return None

    def can_act(self, e: str) -> bool:
        return e not in self.dead and e not in self.rooted and self.stunned[e] == 0

    def _open(self, a: str, b: str, how: str) -> bool:
        """Can something get from `a` to `b` by walking, a dash or a teleport?"""
        if (a, b) not in self.w.links:
            return False
        kind, args = self.w.blockers.get((a, b), ("", []))
        if kind == "":
            return True
        if kind == "door":
            return args[0] not in self.locked
        if kind == "hole":
            return how != "walk" and self.w.reach.get((a, b)) in (how, "dashTeleport", "all")
        if kind == "bars":
            e = args[0]
            return e in self.dead or e in self.rooted or self.pos[e] not in (a, b)
        return False

    def _has(self, a: str, prop: str) -> bool:
        return prop in self.w.skill_props.get(self.skill.get(a, ""), set())

    def legal(self, a: str) -> List[Action]:
        """Every action companion `a` may take this turn."""
        if a in self.down:
            return [WAIT]
        here, out = self.pos[a], [WAIT]
        ready = a in self.skill and self.cooldown[a] == 0
        for to in self.w.neighbours(here):
            if self._open(here, to, "walk"):
                out.append(("walk", to))
            for how in ("dash", "teleport"):
                if ready and self._has(a, how) and self._open(here, to, how):
                    out.append((how, to))
            if ready:
                out.append(("castAt", to))
        for e in self.w.enemies:
            if self.pos[e] == here and e not in self.dead:
                if e not in self.w.static and e not in self.rooted and self.aggro[e] != a:
                    out.append(("taunt", e))
                if ready:
                    out.append(("cast", e))
        for thing, l in self.things.items():
            if l == here:
                if thing in self.w.locks and ready:
                    out.append(("cast", thing))
                if thing in self.w.grants and self.skill.get(a) != self.w.grants[thing]:
                    out.append(("take", thing))
        return out

    def _walk_toward(self, start: str, goal: str) -> Optional[str]:
        """The first link of a shortest walk from `start` to `goal`; "" when already there,
        None when no walk leads there."""
        if start == goal:
            return ""
        seen, queue = {start}, deque([(start, None)])
        while queue:
            at, first = queue.popleft()
            if at == goal:
                return first
            for to in self.w.neighbours(at):
                if to not in seen and self._open(at, to, "walk"):
                    seen.add(to)
                    queue.append((to, first or to))
        return None

    def _enemy_step(self, e: str, events: List[str]) -> Optional[str]:
        """Where an enemy walks this turn: one link toward where its target stands as the turn
        begins. A target no walk leads to is given up, and the enemy walks home."""
        if e in self.w.static or not self.can_act(e):
            return None
        target = self.aggro[e]
        if target:
            step = self._walk_toward(self.pos[e], self.pos[target])
            if step is not None:
                return step or None
            self.aggro[e] = None
            events.append(f"gave up {e} {target}")
        return self._walk_toward(self.pos[e], self.w.home.get(e, self.pos[e])) or None

    # --- one turn ---

    def step(self, actions: Dict[str, Action]) -> List[str]:
        w, events = self.w, []
        # 1. intents, from the world as the turn begins
        acts = {}
        for a in w.companions:
            act = actions.get(a, WAIT)
            if act not in self.legal(a):
                events.append(f"refused {a} {' '.join(act)}")
                act = WAIT
            acts[a] = act
        moves = {a: (act[1], act[0]) for a, act in acts.items() if act[0] in ("walk", "dash", "teleport")}
        for e in w.enemies:
            to = self._enemy_step(e, events)
            if to:
                moves[e] = (to, "walk")

        # 2. motion: a companion who walks out of a place is still close to it for a while;
        #    one who dashes or teleports out is clear of it
        for x, (to, how) in moves.items():
            frm = self.pos[x]
            if x in w.companions:
                if how == "walk":
                    self.linger[x] = (frm, LINGER)
                else:
                    self.linger.pop(x, None)
            self.pos[x] = to
            events.append(f"{how} {x} {frm} {to}")
        for a, act in acts.items():
            if act[0] in ("dash", "teleport"):
                self.cooldown[a] = COOLDOWN + 1

        # 3. tags: everything lands together
        for a, act in acts.items():
            if act[0] == "taunt":
                self.aggro[act[1]] = a
                events.append(f"taunt {a} {act[1]}")
            elif act[0] == "take":
                self.skill[a] = w.grants[act[1]]
                events.append(f"take {a} {self.skill[a]}")
        casts = [(a, act) for a, act in acts.items() if act[0] in ("cast", "castAt")]
        for a, act in casts:
            self.cooldown[a] = COOLDOWN + 1
        stunned_now = set()
        for a, (_, t) in [c for c in casts if c[1][0] == "cast"]:          # stuns first
            if (t in w.enemies and "stunned" in w.skill_tags[self.skill[a]] and t not in self.rooted
                    and (t, "stunned") not in w.immune):
                self.stunned[t] = STUN + 1
                stunned_now.add(t)
                events.append(f"stunned {t}")
        for a, (kind, t) in casts:
            skill = self.skill[a]
            for tag in w.skill_tags[skill]:
                if kind == "cast" and t in w.locks:
                    if w.locks[t][0] == tag:
                        self.lit[t] = LOCK_LIT
                        events.append(f"lit {t}")
                elif kind == "cast" and t in w.enemies and tag == "chilled":
                    # a slow skill misses whatever can still act; a chill on a stunned enemy roots it
                    held = self.stunned[t] > 0 or t in stunned_now
                    if "slow" in w.skill_props.get(skill, set()) and not held:
                        events.append(f"missed {a} {t}")
                    elif held:
                        self.rooted.add(t)
                        events.append(f"rooted {t}")
                elif kind == "castAt":
                    self._land_on_pool(tag, t, events)
        for door in sorted(self.locked):
            keys = [k for k, (_, d) in w.locks.items() if d == door]
            plates = w.plates.get(door, [])
            standing = {l for x, l in self.pos.items() if x not in self.dead}      # any body presses a plate
            if (keys and all(self.lit.get(k, 0) > 0 for k in keys)) or (plates and all(p in standing for p in plates)):
                self.locked.discard(door)
                events.append(f"unlocked {door}")

        # 4. timers
        for x, (place, turns) in list(self.linger.items()):
            if turns <= 1:
                del self.linger[x]
            else:
                self.linger[x] = (place, turns - 1)
        for e in self.stunned:
            self.stunned[e] = max(0, self.stunned[e] - 1)
        self.lit = {k: n - 1 for k, n in self.lit.items() if n > 1}
        for a in self.cooldown:
            self.cooldown[a] = max(0, self.cooldown[a] - 1)
        self.turn += 1
        return events

    def _land_on_pool(self, tag: str, l: str, events: List[str]) -> None:
        """A skill's tag lands on location `l`. If it combines with the location's own tag, it
        hits everyone standing there, and every companion still close to it (one who walked out
        of it this turn or the last). A companion hit is down. An enemy dies of it only standing
        in the pool, and only if it is its weakness."""
        base = self.pool(l)
        if not base or (base, tag) not in self.w.combos:
            return
        hit = [x for x, at in self.pos.items() if at == l]
        hit += [x for x, (place, _) in self.linger.items() if place == l]
        events.append(f"combo {base}+{tag} {l}")
        for x in sorted(set(hit)):
            if x in self.w.companions:
                self.down.add(x)
                events.append(f"down {x}")
            elif (base, tag) in self.w.weak.get(x, set()) and x not in self.dead:
                self.dead.add(x)
                events.append(f"dead {x}")
            elif tag == "chilled" and (x, "stunned") not in self.w.immune and x not in self.rooted:
                self.stunned[x] = STUN + 1
                events.append(f"stunned {x}")
        if base == "oil" and self.tags.get(l) == "oil":
            self.tags[l] = "burning"

    # --- what the HTN sees of this state ---

    def facts(self) -> set:
        out = {f"at({x},{l})" for x, l in self.pos.items()}
        out |= {f"hasAggro({e},{a})" for e, a in self.aggro.items() if a}
        out |= {f"hasTag({e},dead)" for e in self.dead} | {f"hasTag({e},rooted)" for e in self.rooted}
        out |= {f"locked({d})" for d in self.locked}
        out |= {f"hasSkill({a},{s})" for a, s in self.skill.items()}
        out |= {f"locationCanApplyTag({l},{t})" for l, t in self.tags.items()}
        return out


# --- playing an HTN plan in the game ----------------------------------------------------------

class ReplayError(AssertionError):
    pass


def replay(plan: List[str], game: Game, jitter: Optional[Callable[[int], int]] = None,
           log: Optional[List[str]] = None) -> Game:
    """Play a plan (operator strings from the planner) in the game, and check after each
    operator that the game did what the operator says. `jitter(i)` is a number of idle turns
    to add before operator i when it is not inside a synchronized step: a plan must not
    depend on them."""
    ops = [_term(op) for op in plan]
    moves = {"opMoveTo": "walk", "opDashTo": "dash", "opTeleportTo": "teleport"}
    pending: Dict[str, Action] = {}
    waiting_for: set = set()

    def turn(actions: Dict[str, Action]) -> None:
        events = game.step(actions)
        if log is not None:
            log.append(f"t{game.turn - 1}: {actions} -> {events}")
        refused = [e for e in events if e.startswith("refused")]
        if refused:
            raise ReplayError(f"the game refused an action of the plan: {refused}")

    def ready(a: str) -> None:
        while game.cooldown[a] > 0:
            turn({})

    held: List[Tuple[Callable[[], bool], str]] = []

    def act(a: str, action: Action) -> None:
        if a in waiting_for:                       # inside a synchronized step: hold it
            pending[a] = action
            waiting_for.discard(a)
            if not waiting_for:
                for who in pending:
                    ready(who)
                turn(dict(pending))
                pending.clear()
                for check, what in held:
                    if not check():
                        raise ReplayError(f"{what} (turn {game.turn})")
                held.clear()
        else:
            if action[0] in ("dash", "teleport", "cast", "castAt"):
                ready(a)
            turn({a: action})

    def expect(check: Callable[[], bool], what: str) -> None:
        """What the operator says is true in the game; inside a synchronized step, once its turn is played."""
        if waiting_for or pending:
            held.append((check, what))
        elif not check():
            raise ReplayError(f"{what} (turn {game.turn})")

    for i, (name, args) in enumerate(ops):
        if jitter and not waiting_for and not pending:
            for _ in range(jitter(i)):
                turn({})
        if name == "opSynchronize":
            waiting_for.update(args)
        elif name in moves and args[0] in game.w.companions:
            act(args[0], (moves[name], args[2]))
            expect(lambda a=args: game.pos[a[0]] == a[2], f"{name}: {args[0]} is not at {args[2]}")
        elif name in ("opAggroMoveTo", "opMoveTo"):           # an enemy walks: wait for it
            for _ in range(8):
                if game.pos[args[0]] == args[2]:
                    break
                turn({})
            expect(lambda a=args: game.pos[a[0]] == a[2], f"{args[0]} did not walk to {args[2]}")
        elif name == "opRemoveAggro":
            for _ in range(4):
                if game.aggro[args[0]] != args[1]:
                    break
                turn({})
            expect(lambda a=args: game.aggro[a[0]] != a[1], f"{args[0]} is still after {args[1]}")
        elif name == "opAggro":
            act(args[1], ("taunt", args[0]))
            expect(lambda a=args: game.aggro[a[0]] == a[1], f"{args[0]} is not after {args[1]}")
        elif name == "opUseSkill":
            act(args[0], ("cast", args[2]))
        elif name == "opUseSkillOnLocation":
            act(args[0], ("castAt", args[2]))
        elif name in ("opSwapSkill", "opGetSkill"):
            thing = next(o for o, s in game.w.grants.items() if s == args[-1])
            act(args[0], ("take", thing))
            expect(lambda a=args: game.skill[a[0]] == a[-1], f"{args[0]} does not hold {args[-1]}")
        elif name == "opSynchronizeOnPlates":
            turn({})
        elif name == "opUnlock":
            expect(lambda a=args: a[0] not in game.locked, f"{args[0]} is still locked")
        elif name == "opApplyTag":
            tag, x = args
            if tag in ("dead", "rooted"):                       # tags that last
                expect(lambda: x in {"dead": game.dead, "rooted": game.rooted}[tag], f"{x} is not {tag}")
            elif tag == "stunned" and x in game.w.enemies:      # a stun wears off: true as it lands
                expect(lambda: game.stunned[x] > 0, f"{x} is not stunned")
            elif x in game.w.locks:                             # a lit lock goes out: true as it lands
                expect(lambda: game.lit.get(x, 0) > 0 or game.w.locks[x][1] not in game.locked, f"{x} is not lit")
        elif name == "opRemoveLocationTag":
            expect(lambda a=args: game.tags.get(a[1]) != a[0], f"{args[1]} still gives {args[0]}")
        elif name == "opAddLocationTag":
            expect(lambda a=args: game.tags.get(a[1]) == a[0], f"{args[1]} does not give {args[0]}")
        elif name == "opSkillAlreadyHeld":
            expect(lambda a=args: game.skill.get(a[0]) == a[1], f"{args[0]} does not hold {args[1]}")
        # opStayInLocation and the other "already" operators: nothing to do
        if game.lost:
            raise ReplayError(f"a companion was caught: {sorted(game.down)} (turn {game.turn})")
    return game


def explore(game: Game, actors: List[str], max_states: int = 3000000,
            stop_at_win: bool = False) -> Tuple[Dict[tuple, int], int, bool]:
    """Breadth-first over every game reachable when only `actors` act (the others wait).
    A game where a companion is down is not explored further; neither is a won one.
    Returns (the ways it was won, states seen, the search was exhaustive). A way is
    (doors opened, enemies rooted, the combo that landed last, what each actor did in the
    winning turn), with the number of winning moves found for it."""
    wins: Dict[tuple, int] = {}
    seen, queue = {game.key()}, deque([game])
    while queue:
        g = queue.popleft()
        joint = [()]
        for choices in [g.legal(a) for a in actors]:
            joint = [done + (c,) for done in joint for c in choices]
        for combo in joint:
            nxt = g.copy()
            events = nxt.step(dict(zip(actors, combo)))
            if nxt.lost:
                continue
            if nxt.won:
                way = (tuple(sorted(g.w.locked - nxt.locked)), tuple(sorted(nxt.rooted)),
                       " ".join(e for e in events if e.startswith("combo")),
                       tuple(sorted(action[0] for action in combo)))
                wins[way] = wins.get(way, 0) + 1
                if stop_at_win:
                    return wins, len(seen), False
                continue
            k = nxt.key()
            if k not in seen:
                if len(seen) >= max_states:
                    return wins, len(seen), False
                seen.add(k)
                queue.append(nxt)
    return wins, len(seen), True


def search(game: Game, actors: List[str], max_states: int = 400000) -> Tuple[bool, int, bool]:
    """Can `actors` alone win? Returns (a win was found, states seen, the search was exhaustive)."""
    wins, states, exhaustive = explore(game, actors, max_states, stop_at_win=True)
    return bool(wins), states, exhaustive


def operators(plan: str) -> List[str]:
    """The operators of a plan as the planner prints it: "opA(x, y), opB(z)"."""
    out, depth, current = [], 0, ""
    for ch in plan.strip().strip("[]"):
        if ch == "," and depth == 0:
            out.append(current.strip())
            current = ""
            continue
        depth += ch == "("
        depth -= ch == ")"
        current += ch
    if current.strip():
        out.append(current.strip())
    return out


if __name__ == "__main__":
    # Everything two companions can do with each kit, and every way it can be won.
    # About three minutes: the ram and spark kit has 400 000 games to visit.
    import time
    for first, second in (("ramSkill", "frostSkill"), ("frostSkill", "sparkSkill"), ("ramSkill", "sparkSkill")):
        started = time.time()
        world = World(kit={"player": first, "partner": second})
        wins, states, exhaustive = explore(Game(world), world.companions)
        print(f"{first} + {second}: {states} games, exhaustive={exhaustive}, {time.time() - started:.0f}s")
        for (doors, rooted, combo, last), n in sorted(wins.items()):
            print(f"  won {n} times: doors opened {list(doors)}, rooted {list(rooted)}, {combo}, "
                  f"last turn {' + '.join(last)}")
        if not wins:
            print("  never won")
