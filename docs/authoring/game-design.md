# What makes a ruleset fun

`rubric.md` says what well-written HTN looks like. This page says what makes a level worth
playing. Both are the owner's rules; each one below carries its date. A level is designed
against this page **before** any HTN is written (`docs/reference/level-design-loop.md`).

The game: the player picks a small kit of skills, once, and must make it interact with the
places and the enemies to find combos. The player is asked to find a plan.

## G1. The fun is finding the combo that fits this enemy

- Different kits solve a level in different ways. A kit is chosen once and never swapped
  during the level (2026-09-10).
- Each enemy declares its weaknesses (`vulnerableToLocationCombo`). The rules never name an
  enemy (2026-09-25).
- A found combo is optional: a combo existing does not mean a plan must use it (2026-09-24).

## G2. No skill kills, and nothing wins by repetition

- **The attack: hearts, as Crypt of the NecroDancer** (2026-11-11). Every companion has two
  actions: its attack and one skill. The attack is a bump (walking into the enemy) and deals 1
  heart. Most enemies have 1 heart, a few have 2 or 3. Companions have hearts too. **This
  reverses, for basic enemies, the two rules marked below** ("nothing grants `dead`", "no
  damage"). A skill still does not kill. How the attack sits next to the combo rules (an enemy
  with a weakness, downed then taken down by both) is not decided: stage 3 of the curriculum
  is built to answer it (`curriculum/README.md`).
  **Changed on 2026-11-12:** the attack is not a bump. It is the companion's second action,
  next to its skill: melee for now (the next cell), on enemies and objects. A companion
  walking into something does not hurt it. An enemy walking into a companion still does.
- **Companions first** (2026-11-12). What the companions do in a turn lands before the
  enemies act, as in NecroDancer. So the player waits for an enemy to come next to them, hits
  it, and only then does it move.
- **Nothing grants `dead`.** `dead` comes only from a combo the enemy is weak to. A generic
  lethal combo would be spammed (2026-09-24). *Reversed for basic enemies on 2026-11-11: the
  attack kills them.*
- **A combo downs; both companions take down** (2026-11-10). The combo an enemy is weak to
  downs it for a few turns, then it gets back up. Both companions come next to it and each
  uses the take-down in that window: then it is `dead`. A companion caught in its own combo
  is not lost; it suffers the result and may miss the window (`game-concepts.md`).
- **No damage.** No health, damage over time or damage modifiers: "we are here to find the
  combos, not tiny incremental things" (2026-09-24). *Reversed in part on 2026-11-11: enemies
  and companions have hearts, and the attack deals 1. Still no damage over time and no damage
  modifiers.*
- **A stun is a setup, not a win.** A controlled enemy is still in the fight (2026-09-24).
- **A stun pauses what an enemy does, not its timers** (2026-11-12): "a pause in the
  behavior, but not a pause in how tags cooldown". It is "what you can directly apply with a
  skill (assuming the target is not immune) and it pauses the NPC (no move, attack, skill)
  for X frames". The result of the HTN combo is another thing and gets another word, not
  picked yet (`vocabulary.md`). That is what makes it a setup. An enemy
  that is safe until it does X, then safe for another reason for a few turns while it gets
  back to its first state, is open for a moment if it is stunned on the way: its protection
  runs out before it is back. The owner's examples: a boss whose shield breaks puts up a
  protection and walks to the point that recharges the shield; two minibosses that cast a
  protection on each other; an enemy timed to miss a regular danger of the place (lava that
  rises, a ram that hits a cell), which a stun puts out of step (`curriculum/4-duo-skills.md`).
- **No always-on answer.** Cut anything that would be the reply to every enemy: a status that
  always removes the enemy, a permanent armour strip, a disarm (2026-09-24).
- Spamming one skill is fine, because one skill never passes a level (2026-09-24).

## G3. A combo makes something new

- The result of a combo is not one of its parts. "If oil + burn = burn, you just burned
  something, so you could have skipped the oil part" (2026-09-25).
- Few tags and few combos. Cut freely. There are three location combos, no chains and no
  counters (`vocabulary.md`).
- A new tag needs a consumer that changes what can be done, and at least two skills that
  apply it. A skill should land several tags, or a tag and a movement. Fewer skills is better
  (2026-09-24).
- A status that plays the same but looks different is a look, not a tag (2026-09-24).

## G4. Several ways, and they are different

- A level has at least 2 ways to be completed, an enemy 2 or 3 ways to be defeated
  (GDD; 2026-09-26).
- Several skill combinations reach each way; no single skill does (2026-09-24).
- Two ways are different when they rest on different things: a different weakness, a different
  place, a different crossing. **A second way is a second way to defeat, not another way to
  put the same tag on the enemy.**
- Not too short ("I cast fireball and everyone dies") and not too long to find (GDD). Depth
  means an action uses what an earlier action produced; a list of independent actions has no
  depth.
- Add depth by combining the rules that exist (a place that changes, a tag that stays), not by
  adding a rule.

## G5. No companion wins alone

- **No single companion can carry a plan**, whoever controls it. This is the one hard rule of
  cooperation (2026-09-10).
- Companions are interchangeable: they differ only by who controls them. Cooperation comes
  from a task's roles (lurer, caster) bound to distinct companions, never from a skill only
  the player has. "You never need to be a warrior, you need taunt" (2026-09-10).
- **A ruleset forces a synchronized step** (2026-11-10): both companions stand on a plate, or
  one does X and, within a frame or two, the other does Y. Binding two roles in a strategy is
  not enough: with the verbs alone a player can do both roles with one companion (blind
  random play won Combos alone in 74 of 300 sessions). Examples: `unlockDoor` in
  `Examples/CombosLevel.htn` (`opSynchronizeOnPlates`), `stunAndSlow` in `Examples/Combos.htn`
  (`opSynchronize`); `patterns.md` P8.
- **A boss combo is itself synchronized** (2026-11-10). For ogre + water + chill: the
  companion in the water dashes or teleports out, and in the next frame the other casts the
  chill. Walking out is not enough: for example, it takes two turns to stop being wet, and
  the chill hits the water and the wet agents close to it, so the companion that walked is
  chilled too. As built in `levels/three_paths`: the leap and the cast are one turn of the
  game, which plays every motion before every cast. The rule in the game's terms
  (2026-11-10): a location's tag stays 2 turns on whoever leaves it, and a combo on a
  location reaches everyone on it and everyone next to it still carrying its tag.
- **A location combo hits everyone standing there** (2026-11-10), ice + chilled included.
  Otherwise one companion could lure the enemy in and finish the combo itself, standing in
  the water. That is why the lurer needs an escape skill. (`Examples/Combos.htn`,
  `CombosLevel.htn` and the components still stun the target alone for wet or ice + chilled.)
- **What a good level needs** (2026-11-12, for the curriculum's last envs): "both companions
  must work in tandem to win, no soloing", and "there must be different ways to solve" it.
  A level does not have to need each skill. A simple first env may be won with one skill, or
  none.
- Two companions winning while the human's companion idles is acceptable (2026-09-10).
- One companion may land an elemental combo alone; a level must need more than that
  (2026-09-25).
- Friendly fire is allowed and encouraged. A win may lose a companion, unless the level
  protects it (2026-09-24, 2026-09-25).

## G6. The map is coarse

- Plan at room level with tags; never tiles, health or stamina (rubric R7).
- **A blocked path names the nature of the block, and the nature decides the ways past it**
  (2026-11-10). The rule must match what happens in the game: if an enemy bars the way,
  luring it far is enough. Natures so far: the enemy holds the key (kill it and take the key,
  or steal it while the enemy can't act); it physically bars the way (kill it, lure it far,
  or make it unable to act); a magical block (kill it, or make it unable to act). The fact
  stays `blockedLink`; the nature is its third argument, as `wall`, `hole` and `door(?d)`
  already are. The first one built is an enemy that bars the way (`levels/three_paths/design.md`).
- Knockbacks stay in their location. Only a lure (or a hook) moves an enemy to another
  location. Dash and teleport reach the next location only (2026-09-24).
- **Doors delimit areas** (2026-11-12): "the vast majority of time, doors delimit areas, and
  no one wanders from an area to another". A door that closes kills the agent on it; that is
  a rule for a blocker inside an area, and no level is built on crushing an enemy with it.
- In a puzzle about getting somewhere, each link's blocker has several ways past it, and the
  solutions come from mixing them (2026-09-26). An object can hold a plate in place of a
  companion.
- Before designing a puzzle, look at how real co-op games do that kind (It Takes Two, Split
  Fiction, Portal 2) and say which idea is borrowed (2026-09-26).

## G7. Who decides that it is good

- Only the owner's rating says a ruleset or a level is good. A ruleset written by an agent is
  suspect until rated (2026-09-25).
- The metrics and the reviewer agent are checks that catch known failures. They are not the
  verdict, and a number that improves while a decision disappears is a regression.
- Every claim about a level is backed by tool output: the plans, the scorecard, a playthrough.

## The shape of the first level

The owner's outline (2026-11-10), for the first level and as a model for the next ones:

- Each companion equips one skill; the pool has three, so there are three kits (pairs).
- A skill has several effects: a movement, an element, a condition.
- Each pair of skills opens one of three paths, and passing a path is a synchronized job:
  overcoming a guard, a jumping puzzle, an environmental puzzle.
- A cleared path gives something new: a pool of an element to lure the boss into, an
  elemental that can be lured, a skill that replaces one the companions hold.
- That reward is the last element of a combo that defeats the boss. Three paths, three
  different combos; they may use the same method in different ways.
- The boss is the fourth path. It is reachable from the start and cannot be beaten until one
  of the three paths is cleared and its reward taken.
- A full solve needs two synchronized steps: one on the path, one on the boss.

## The rules and the game

The owner's rule (2026-11-10): the HTN and the game's state machine are devised together. The
HTN holds high-level rules that the game follows whatever the situation: invariants. Because
X always happens, it can be written as a rule and reasoned about.

The order of work, in the owner's words (2026-11-10): "We design high level concepts, write
them as HTN rules, then iterate on the low level game to make these rules/concepts a reality."

- **Concepts come first.** A concept is decided by the owner, written as an HTN rule in the
  vocabulary's words, and listed with the guarantee the game owes it
  (`docs/authoring/game-concepts.md`). Then the game is changed until the guarantee holds. The
  game is never the reason to shrink a concept.
- A rule in the ruleset is a promise about the game. An operator says what the game will have
  done; a method's `if()` says when the game allows it.
- What the rules do not see stays in the game: how long a stun lasts, how many turns a tag
  stays after leaving its location. Each such number is listed with the rule it keeps true.
- **The game is the real one**: the env in `PufferLib/pufferlib/ocean/companions` driven by
  `companions-loop`. A model written for the check proves nothing (the first one, a
  Python file next to `levels/three_paths/level.htn`, contradicted the env and is deleted).
- The promise is tested both ways, in the real game:
  - Every plan is played step by step: a key script cut into one segment per operator, and
    after each segment the facts the rules expect are read from the game's state (never from
    the plan). The script's operators must be one of the planner's plans.
  - What the rules forbid is a script too (one companion takes down alone, walks out instead
    of dashing), and the game must refuse it. Random two-seat play then looks for wins the
    rules do not describe. A win the rules do not describe is a hole in the game or a missing
    rule.
- **A lens** is a non-trivial atomic action of a plan (lure an enemy to a place, take its
  aggro), played by a deep-RL agent. Walking and waiting are not lenses. A lens is set up
  with its success condition before it is trained; the step-by-step playthrough comes first
  and shows the plan is possible at all.

## The design brief

A level starts as a short `design.md`, approved by the owner before the HTN exists:

1. **Borrowed idea:** the co-op game mechanic this is built on (G6).
2. **World:** locations and their tags, enemies and their weaknesses, objects.
3. **Kit pool:** the skills on offer and how many a companion holds.
4. **Ways:** one row per way to win: what it rests on (weakness, place, crossing), the roles,
   the tags used. At least two rows, resting on different things (G4).
5. **What must not work:** one companion alone, one skill alone, the same action repeated,
   and any shortcut the design is built to rule out (G2, G5).
6. **Expected plans:** how many plans each way gives in this world, and why.

Rows 4 and 5 become facts the checks read (`funIntended`, `funForbidden`, `funExpect`:
`docs/FUN_METRICS.md`).
