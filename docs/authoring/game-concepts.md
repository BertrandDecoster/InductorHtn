# Rules the planner can rely on

The objective determines victory. A room can require a named defeat, an open
gate or a team exit. Check the actual objective after executing a plan.

## One turn

1. Read the enemy's announced intent. It stays fixed for the turn.
2. Choose both companions' orders. They resolve together before enemies act.
   Each companion can wait, move, attack or use its equipped skill.
3. Surviving enemies that can act execute their intent. Enemy contact can hurt
   a companion. A released held door closes at turn end and crushes occupants.

## Movement and combat

| Mechanic | Consequence for planning |
|---|---|
| Movement | A vacated cell is available. Walkers cannot swap. A contested landing goes to teleport, then dash, then walk. Within one type the shorter move wins. Equal ties back off. |
| Dash and teleport | Dash passes allies. Teleport chooses the furthest legal cell in range. A failed teleport spends the use. Check pits and occupied landings. |
| Attack | Melee targets the adjacent cell for one heart. Walking pushes a crate. Attacking can break it. A heavy crate needs two aligned walkers pushing together. |
| Skill | Apply all its effects together. A dash may push and stun. A teleport may stun a neighbor and light a lock. |
| Stun | Movement, attacks and skills pause. Tags and protection count down. A keeper that reaches its pylon recovers its hearts and shield. |
| Watcher | Broad view covers the four cardinal directions. Seeing a companion fixes a guarded direction. A hit from another side turns the guard toward the attacker when aligned. |
| Gates | Check whether a gate latches or requires continued pressure. A body can hold a plate. Locks must be lit together when the gate requires all of them. |

## Check the level data

- **Pursuit.** Distance decides who an enemy is after. A skill turns it only by moving
  someone. (Stages 1 to 4 have a skill that takes aggro.) Check its leash and return path. A rooted body blocks passage.
- **Location combos.** A pool's tag persists for two turns after leaving.
  A combo reaches occupants and adjacent carriers of that tag. A vulnerability
  requiring the location still needs the target there. Include friendly fire.
- **Take-down.** For targets configured to go down, both companions must use
  the adjacent take-down before recovery. Repeating it with one actor counts once.
  A direct stun alone does not establish a take-down.
- **Execution.** Compare observed room, tags, aggro and objective with each
  operator's expected result. If the world invalidates the next step, replan.
  Verify timing and reach in `companions-loop` before relying on an abstraction.

[Play the rooms](curriculum/README.md) · [Predicate names](vocabulary.md)
