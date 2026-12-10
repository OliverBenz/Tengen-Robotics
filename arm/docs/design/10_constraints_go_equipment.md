# Constraints — Go equipment

All values are in mm. "Nominal" values come from the sources listed at the end. The **design envelope** is what the
robot must handle, with tolerances added.

## Stones
| | Nominal | Design envelope |
|---|---|---|
| Diameter | about 22 (±1). Japanese table: 22.5. Chinese "medium" 22, "large" 23 | **21.0 – 23.5** |
| Thickness | Varies by type: glass about 7–9, Yunzi about 8–9 (one side flat), Japanese slate/shell about 6–13 (biconvex) | **6 – 13** |
| Mass | about 4–10 g | ≤ **12 g** |
| Material | Glass, Yunzi (sintered), slate, shell, plastic | Not magnetic unless we choose special stones |

Important: the 22.5 mm stones are **wider than the 22.0 mm line spacing**, so neighbouring stones touch. The gripper
may only reach **about 1 mm past the stone edge**, or it must approach from above with no side intrusion. Grabbing
from the sides is a problem on a crowded board, which favours **suction or top-contact pickup** (open question).

☐ Measure the user's actual stones: diameter, thickness, shape (biconvex or flat-bottom).
**Weights measured (2026-11-25, 5 stones per weighing):**
- plastic: black 2.53–2.54 g, white 2.64–2.70 g;
- Yunzi: black 5.98–6.20 g, white 5.68–5.94 g.

The head is sized for 6.2 g (analysis/arm_v1.py §5).

## Boards
Line spacing is measured centre to centre. The grid extent is 18 × spacing for 19×19, 12 × for 13×13 and 8 × for 9×9.

| Board | Spacing (W × L) | Grid extent (W × L) | Outer board (W × L) |
|---|---|---|---|
| 19×19 Japanese standard | 22.0 × 23.7 | **396 × 427** | 424 × 455 (about 423 × 455 in other sources) |
| 19×19 design envelope | up to 23 × 25 | **414 × 450** | up to **480 × 500** |
| **User's 19×19 (measured 2026-11-25)** | **23 × 25** | 414 × 450 | **424 × 460, 65 mm thick** |
| **User's 13×13 / 9×9 (one double-sided board, measured)** | **23 × 24** | 276 × 288 / 184 × 192 | **360 × 320, 20 mm thick, warped: centre ≈ 4 mm off the table** |
| 13×13 (same spacing assumed) | 22.0 × 23.7 | 264 × 284 | about 300 × 320 |
| 9×9 (same spacing assumed) | 22.0 × 23.7 | 176 × 190 | about 210 × 225 |

- "W" is the side the players sit along. Each player looks along the 23.7 mm (long) direction.
- **Board thickness:** table boards are about 10–60 mm thick and floor gobans about 150 mm. **Design for board tops at
  0–65 mm above the robot's table surface** (raised from 60 for the user's 65 mm board, D44). A floor goban would need
  the robot on a riser (open question).
- The 13×13 and 9×9 values assume standard spacing. Some small boards use larger spacing, and the design envelope
  covers that.
- **Warped boards (D44):** the user's small board bows ≈ 4 mm. A fixed Z target per board would miss by up to 4 mm,
  which is beyond what the 5 mm sprung quill absorbs with margin. **Requirement for the Z head: touch-down detection**
  (a switch or opto on the quill travel). Z descends until contact, then moves a fixed overtravel. The user's 19×19
  grid is exactly the design-envelope grid (far corner r 583).
- The robot does **not** rely on knowing exact board coordinates. We calibrate it on the four corner points
  (homography/affine), so scale and rotation errors are handled in software. The mechanical job is only to **cover the
  envelope**.

## Stone supply: tray and bin modules (D13, D18)
**Usability is the key requirement: the human player must not be bothered during the game.** Between games, the human
resets the trays.

### Layout per side (left and right of the robot base, robot side of the board)
```
            towards the human (+Y)
   +-------------------+
   |  PRISONER BIN      |  clip-on, optional (D18). The robot drops captured or cleared stones here
   +-------------------+  <- clip interface
   |  SUPPLY TRAY       |  funnel: the user pours stones in, and the robot picks at one pick point
   |   (funnel)         |
   +-------------------+
            towards the robot side (−Y)
```
- **The left and right modules are identical.** The colour is not fixed to a side; it is set in software per game (the
  user may put white left or right).
- Rough placement (to verify with the base design): each module occupies about X = ±255…±405, Y = −40…+230. It sits
  outside the board's outer edge (|X| ≤ 240 for the envelope board) and never on the human's side of the board.
  - Reach check: the farthest module point is at r ≈ 470 mm (L1 + L2 ≈ 580, OK), with J1 ≤ about 100° from +Y (limit
    ±120°, OK).

### Supply tray (funnel)
- **Filling:** the user pours loose stones in. No sorting or placing into pockets.
- **Capacity:** a full colour set, **at least 181 stones** (black 181 / white 180). That is about 0.7 L loose, so about
  150 × 150 × 50–60 mm. ☐ Size properly.
- **Pick point:** the funnel delivers **one stone at a time to a repeatable pick position (±2 mm)**, with the top face
  clear and roughly level so the cup can seal.
- **No jams** across the stone envelope (Ø21–23.5, 6–13 mm thick, biconvex or flat-bottom). Test with the real stones.
- **No robot return inlet is needed:** the robot never puts stones back into the supply tray (D18).
- The pick point should be **no higher than about 60 mm** above the table, to keep the Z stroke short.

### Prisoner bin (clip-on, optional)
- It **clips onto the supply tray** on the side towards the human. It must be easy to take off, empty and re-attach
  (one hand, no tools).
- **The robot drops captured stones here.** That includes the human's stones captured by the robot (F2), and **all
  stones when clearing the board** (F4, when enabled).
- **Capacity:** at least a full colour set if clearing the board goes into the bins (about 180). If clearing is left
  to the human, a prisoner-only size of about 60–80 stones would do. ☐ Decide (open question 18).
- **Drop target:** a wide opening (≥ 60 mm) so a drop doesn't need precise placement. A short Z drop from the travel
  height is fine.
- **Optional:** when the bins aren't fitted, the software just counts prisoners (D18), and the stones go to the same
  bin position or to the human, per a setting.
- **Pour-out:** the shape should let the user pour the bin straight into the supply funnel for the next game. A spout
  or rounded corner helps.

### Printability
- The tray and the bin each fit the A1 (≤ 240 × 240) as a single part. The clip uses PETG's flexibility: a snap-hook
  or dovetail with about 0.3 mm clearance per side.

## Sources
- [Wikipedia — Go equipment](https://en.wikipedia.org/wiki/Go_equipment) (424.2 × 454.5 board, 22 × 23.7 spacing,
  about 1 mm lines, stones about 22 mm)
- [lifein19x19 — Goban dimension questions](https://lifein19x19.com/viewtopic.php?p=179340) (spacing definition,
  variant 22.77 × 23.94)
- [Sensei's Library — board/stone sizing](https://senseis.xmp.net/?topic=2893)
- [jeudego.org — spacing about 24 mm lengthwise](https://www.jeudego.org/_php/rulesOfGo.php)
- [BGA — Make your own set](https://britgo.org/node/445)
