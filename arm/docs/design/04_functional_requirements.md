# Functional requirements — what the robot must do

Source: the user, 2026-11-24 (D15, D18, D19). The human **only places their own stones**, and resets the trays between
games.

## Capabilities
| ID | Capability | Priority | Notes |
|---|---|---|---|
| F1 | **Play the opponent's moves** (engine or remote opponent) | v1 | Pick from the supply tray of the robot's colour and place on an intersection |
| F2 | **Remove captured stones** of either colour | v1 | **Setting:** the robot or the human removes captures. Captured stones go to the **prisoner bin of their colour** |
| F3 | **Set up puzzles (tsumego)** | v1 | Places **both colours** anywhere, so it picks from both supply trays |
| F4 | **Clear the board at the end of a game** | **Later** (v1: the human clears) | When enabled, every stone goes into the prisoner bin of its colour |
| F5 | **Stay out of the human's way** | v1 | Robot side only; stow between moves (D12) |
| F6 | **Usability** | v1 | During the game the human does nothing but place their own stones. Between games, the human empties the bins into the supply funnels |
| F7 | **Prisoner counting** | v1 | The software always counts prisoners. The physical prisoner bins are optional clip-ons (D18) |

## Stone flow (one game)
```
 user pours stones ──> SUPPLY TRAY (funnel, colour A) ──robot pick──> board
                                                                      │
          robot drop (captures; board clear later) <──────────────────┘
                     │
                     v
            PRISONER BIN (clip-on, colour A) ──user empties between games──> back into the supply funnel
```
- The left and right modules are identical, and the colour per side is set in software.
- The human's own stones come from the human's own bowl. Any of them captured by the robot go into the bin of that
  colour. **The human sorts out their bowl between games** (accepted by the user).
- The robot **never returns stones into a supply tray**, so the tray needs no return inlet.
- **Colour knowledge** comes from the game state in software. A colour sensor at the tip is optional
  (13_constraints_electronics).

## Throughput (D19)
The user asked us to plan for faster than the baseline, but speed wasn't the main concern at that point. A slower v1
arm is acceptable, with upgrades later.

| | Cycle time per stone (pick, travel, place, return) |
|---|---|
| **Design target** (sizing motors, belts and stiffness) | **≤ 3 s** |
| **v1 acceptance** | ≤ 6–8 s is fine |
| Engine move, including the arm | Not critical; a game move every 10 s or so is OK |

- Board clearing (F4) is deferred, so long sequences only happen in puzzle setup (typically 5–30 stones, about
  0.5–4 min at 8 s each).
- **Design for upgradeability:** the Z/pickup head should be a **swappable module** with a defined mechanical and
  electrical interface, so a 28BYJ-48 v1 head can later be replaced by a faster actuator. Size the J1/J2 drives for the
  3 s target from the start, because they are hard to change later.
