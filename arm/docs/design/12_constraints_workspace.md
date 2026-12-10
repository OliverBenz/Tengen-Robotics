# Constraints — workspace, reach, Z stroke, accuracy

**Status:** the layout is decided (D12, D13). The details are **superseded by the FreeCAD layout checks in
[21_layout.md](21_layout.md) (D26)**: d = 95, and a J1 range of −50…+160° with elbow sign +1 (this replaces the J1
±120° below). The hard end stops are at J1 −60/+170° (D35).

## Layout (D12)
```
                         HUMAN PLAYER (keep-out: the arm never goes past the far board edge)
             +--------------------------------------------------+
             |                                                  |
             |      19×19 grid  396 × 427 (std)                 |   +Y (towards the human)
             |                  414 × 450 (envelope)            |   ^
  [PRISONER  |      board outer edge |X| ≤ 240 (envelope)       |  [PRISONER     |
   BIN A]    |                                                  |   BIN B]      +--> +X
  [SUPPLY    +--------------------------------------------------+  [SUPPLY
   TRAY A]          ^ near grid row at Y = d ≈ 80–100                TRAY B]
   (funnel)              [ ROBOT BASE, J1 at origin ]                (funnel)
  X ≈ −255…−405            arm stows here, folded                    X ≈ +255…+405
```
- The origin is the J1 axis on the table surface. +Y points from the robot towards the human across the board, +X to
  the robot's right, and +Z up.
- The board is centred on X = 0, and the near grid row sits at Y = d.
- **Human keep-out:** the arm, including its elbow, must not move into the human's side. Travel is limited to Y ≤ the
  far board edge plus about 20 mm. **The stow pose is folded over the robot base.** The IK should choose the elbow
  sign so the elbow stays on the robot side or over the board, and never swings towards the human.
- The tray and bin modules (D18) sit left and right, outside the board edge, at about X = ±255…±405 and
  Y = −40…+230. The colour per side is set in software. The farthest module point is at r ≈ 470 mm, with
  J1 ≤ about 100°. See 10_constraints.

## Table (D44)
- **Placement rule:** nothing (wall, monitor, shelf) may stand within **400 mm of the J1 axis behind the robot**, at
  the arm's height. That is 210 mm behind the base's back edge. (D61, review m2release M2, 2026-12-01; the rule was
  450 mm, from a mirrored J1 sweep.)
  - Every commanded pose reaches at most **366 mm** behind J1: the right bin drop, at J1 159.3°, J2 120.3°
    (`build_system_v1` check 'free space behind the robot').
  - The firmware enforces a virtual back wall at 397 mm (`hardware/system/back_wall.json`, D61).
  - On the hard stops, pushed by hand, the arm reaches 603 mm, so the manual says to fold it before power-on.
  - The arm may overhang the desk's rear edge.
- **Assumption: there is enough space on the table** for the robot, the board and the trays (user, 2026-11-25). The
  robot will stand on an IKEA desk with a **51 mm top**; the clamps reach over the rear edge (F-clamps with ≥ 80 mm
  opening). The table type does not change the design: `analysis/arm_v1.py` §4 covers a light table too (−7 % on the
  lowest mode, absorbed by the input shaper).

## Reach requirement (equal links, L1 = L2 = L)
The far corner is at `hypot(W/2, d + D)`. Requirement: 2L × 0.97 ≥ far (a 3 % margin, so the elbow is never
straight). The minimum reach `2L·sin((180°−φ_max)/2)` must be ≤ d. With an elbow fold of φ_max = 165°,
r_min ≈ 0.26 L ≈ 75–80 mm.

**Superseded (Y7, review 2026-12-08):** the near-straight limit is now the J2 low soft limit of 20° (r ≤ 590.9). On the
user's board the far corner is at r 587.7 (J2 23.3°), 3.5 mm inside that limit.

| Case (robot opposite the human) | Grid W × D | d = 80 → L ≥ | d = 100 → L ≥ |
|---|---|---|---|
| 19×19 standard | 396 × 427 | 281 | 290 |
| **19×19 envelope** | 414 × 450 | **293** | **303** |
| 13×13 standard | 264 × 284 | about 190 | about 200 |
| 9×9 standard | 176 × 190 | about 140 | about 150 |

- **Working value: L1 = L2 = 300 mm** (reach 0.08–0.58 m), with d ≈ 80–90 mm. Changing to d = 100 needs L of about
  303–305. **Revisit once the base radius is known**, because d must clear the base and the tray footprint.
- **J1 range:** the near board corners are at about ±65–70° from +Y, and trays or bins at (±250, 0–60) are at about
  ±77–90°. **Plan J1 = ±120°.**
- **J2 range:** 0 to +165° on **one fixed elbow side** (I2 in 03_ideas), with a mechanical stop just beyond.
- The tray and bin modules (r ≈ 260–470) lie inside the reach ring. The supply trays need J1 up to about ±100°.

### Concerns
- A **600 mm reach SCARA printed in PETG** is large for a printed arm. Tip deflection and backlash scale with arm
  length, so link stiffness (spars or rods) and a **light tip** are priorities. That supports a light front Z with a
  28BYJ-48 and a suction cup (D11).
- **Tipping:** at full extension, the arm and tip mass act at about 0.3 m. The base needs ballast or a wide footprint
  (I4).
- Each 300 mm link is longer than the A1 bed. See
  [11_constraints_printer_material.md](11_constraints_printer_material.md).

## Z stroke (tip travel, measured at the cup lip)
| Event | Height above the table |
|---|---|
| Stone top on a thin board (0 mm board, 6 mm stone) | 6 |
| Stone top on a thick table board (60 mm + 13 mm stone) | 73 |
| Pick point in the supply funnel (≤ 60) | about 20–60 |
| Drop into the prisoner bin (opening ≥ 60 wide) | drop from travel height, no Z move needed if the bin rim is below the travel height |
| Clear stones on the board during travel | board top + 13 + 10 → **≤ 83** |

- **Required Z stroke: about 80–90 mm. Target 100 mm** at the tip. The trays removed the old 125 mm bowl-rim case.
- With a fixed arm plane (front Z), the arm underside must sit above the highest obstacle (a thick board plus stones,
  or the tray top) with margin. **The arm plane is at about 100–110 mm above the table.**
- A 28BYJ-48 at about 15 rpm with a Ø20 pinion moves about 16 mm/s, so a full 100 mm stroke takes about 6 s. A typical
  move lifts only about 20–30 mm (about 2 s). Faster options: bipolar overdrive, a larger pinion, or a fixed arm
  height set per board thickness.

## Accuracy budget (target)
- A stone of about 22.5 mm sits on a 22.0 mm pitch, so the placement error must be **≤ ±1.5 mm** (ideally ±1), or the
  stones push their neighbours.
- At r = 580 mm, ±1 mm equals ±0.1° at J1. Errors from J1 and J2 add up, so aim for **≤ ±0.05° per joint**.
- Step resolution: a 1.8° motor at 1/16 microstepping gives 3200 steps/rev. Through an example 20:1 reduction that is
  0.0056° per microstep. **Resolution is fine; backlash, belt stretch and link compliance dominate.**
- Mitigations:
  - Tight torque paths (02_design_principles)
  - Two-stage belt reduction, properly tensioned
  - Approach every target from the same direction
  - Corner calibration on each board (D6)
  - Optional joint encoders (I5)
  - Let the stone self-centre: a gentle drop or a compliant cup
