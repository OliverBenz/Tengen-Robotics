# Release plan: GoArm v1.0, a working finished robot

Written 2026-12-01 at the user's request. **This file decides what gets worked on, and in what order.** Work that
does not move an item below toward its gate goes on the "After v1.0" list at the end of this file and waits.

## 1. What "v1.0 finished" means (the acceptance test)
A builder who follows the manual gets a robot that does the following on the user's table, with the user's 19×19 board
(D44):

| # | Acceptance item | Pass criterion | Source |
|---|---|---|---|
| A1 | Plays the robot's moves (F1) | 50 placements in a row from both trays, no drop, no miss | F1, F3 |
| A2 | Accuracy | every stone within ¼ of the grid spacing (≈ 5.5 mm) of its intersection after the 16-point calibration; no neighbour pushed | D35, j2_v4 calibration |
| A3 | Removes captures (F2) | 20 picks from the board into the right prisoner bin | F2 |
| A4 | Speed | mean ≤ 8 s per stone (v1 acceptance); design target ≤ 2 s is not a gate | F-throughput, D48 |
| A5 | Stays out of the way (F5) | parks off the board between moves; never enters the human's side | F5, D57 |
| A6 | Safe failure | a blocked arm stalls (StallGuard) and stops; restart by re-homing | j2_v4 sec. 5 |
| A7 | Game interface | takes moves from an engine or a remote opponent (GTP or a text protocol) and counts prisoners | F1, F7 |
| A8 | Buildable | one person, hand tools, ≈ 1 week of evenings, ≈ 250 € incl. PETG (D47/D49) | D47 |

Board clearing (F4), 13×13/9×9 boards, the T2 pocket wheel and colour sensing are **after v1.0**.

## 2. Workstreams and where they stand

| WS | Workstream | State 2026-12-01 | Left to do |
|---|---|---|---|
| M1 | J1 base + drive deck | **CAD done, reviewed, BOM, manual.** Waits for the coupon. | apply coupon + rail + pulley measurements, rebuild, release |
| M2 | L1 + J2 elbow | **CAD ≈ 80 %**: all main parts, switch, cable duct, checks pass | cut-down list (sec. 4), BOM, manual chapter, full review |
| M3 | L2 (spars + cable path to the head) | system-model level; the L2 root is part of M2 | part CAD (small), joins M4's review |
| M4 | **Carriage-utility mechanism** (front Z head) | physics `zhead_v1` + system-model level | part CAD, cup/vacuum/touch-down details, review, BOM, manual |
| M5 | **Base completion** | M1 has the shell and deck; controller, 3 drivers, 24 V PSU, pump, valve, vacuum sensor, wiring, ballast are placeholders only | electronics bay + pump mount CAD, wiring plan, review, BOM, manual |
| M6 | Stone modules (trays T1 + prisoner bins + clamps) | placeholders (positions fixed, D45) | part CAD, chute test print, review, BOM, manual |
| M7 | **Firmware + host software** | architecture and milestones in `docs/design/60_firmware.md`; code not started | homing, motion planner (caps, input shaping), vacuum pick/place, calibration, game interface |
| M8 | Build manual + system BOM | M1 chapters done | M2–M6 chapters, one order list, commissioning chapter |

## 3. Gates (each one has a checklist; a gate is passed or not, never "mostly")

**G0 Coupon:** coupon measured → `params/printer.py` corrections tuned → every CAD script rebuilt green.
**Passed 2026-12-08 (D66).**

**MR Module release (per module M1–M6), "printable":**
1. CAD: `RESULT: ALL CHECKS PASS`, registered in `tests/config.py`, `run_tests.py --cad` green.
2. Physics: every check of the module OK; baseline accepted.
3. One **full independent review** with no open Blocker or Major (Minor/Note may go to "After v1.0").
4. BOM from the CAD, shopping list and budget updated.
5. Manual chapter (assembly order, print table with orientations, commissioning steps).
6. Linked into `Assembly.FCStd` and the whole-arm sweep.
→ the user may print and order that module.

**FR Final system review (before R1):** one independent review of the whole machine as built in CAD: interfaces between
modules, the whole-arm sweep, cable paths end to end, total mass/inertia vs the cycle model, the full BOM vs 250 €, the
complete manual for doability (one person, hand tools), and firmware-to-hardware assumptions (switch positions, limits,
currents). No open Blocker or Major.

**R1 Release gate "build it":** all MR passed + FR passed + firmware able to home, jog and run a pick/place loop on the
bench → v1.0 build package (STL set, order list, manual PDF, firmware image) tagged in git.

**AT Acceptance test (user, on the built robot):** items A1–A8 → **v1.0 done.** Findings go into a v1.1 list, not into
the v1.0 release.

## 4. Order of work

| Step | What | Who | Gate |
|---|---|---|---|
| 1 | Coupon measurements → params → rebuild all CAD → **release M1** | user measures, designer applies (≈ 1 session) | G0, MR-M1 |
| 2 | **M2 cut-down list**, then its full review → **release M2** | designer (≈ 2 sessions) | MR-M2 |
| 3 | **M4 carriage-utility mechanism + M3 L2** (recommended next, see below) | designer, user test prints the cup holder | MR-M3/M4 |
| 4 | **M5 base completion** (electronics bay, PSU, pump/valve, wiring) | designer; user confirms the controller board | MR-M5 |
| 5 | M6 stone modules (one chute test print first) | designer, user test prints | MR-M6 |
| 6 | M7 firmware: bench bring-up on module 1 (homing, jog), then each joint as it is built | designer writes, user flashes and tests | part of R1 |
| 7 | M8 manual + system BOM, then **FR**, then **R1** | designer, independent reviewer | FR, R1 |
| 8 | Build + **AT** | user | AT |

Printing runs in parallel with design: M1 is printed and tested (J1 runs on its own, D56) while M2 is reviewed; M2
is printed while M4 is designed, and so on. A real print beats another CAD check, because test results feed the next
module.

**M2 cut-down list (only items that change a part):**
- ~~J2 lower tie in the Q02 passage~~ (Q20, done 2026-12-01).
- ~~M2 motor cable slack loop~~. No part is needed: the stage-1 slide moves ±2 mm once, at tensioning. The cable runs
  along the +y sled edge outside the posts and down into the hub chamber with ≥ 15 mm slack, tied with the bundle at
  Q18. No stick-on mount fits, because the 900 belt runs 4.2 mm above the hub top. The route goes into the manual
  chapter, and the full M2 review checks it against both belts.
- ~~−60° arrow on P01 + Q01 notch~~ (done: arrow at 240° from +X, r 48–63 on P01 (m2release M1), line at 90° on the
  Q01 hub top; `params.ARM` glue_j1/q01_mark_ang).
- ~~the gluing fixtures~~ (done 2026-12-01: T02 square block on three pads under Q01's pad annulus, T03 C-shaped 100°
  V-block round Q02's +y edge, Al bar 40 × 5 × 350 on the table, a 358–503 g water bottle on the tail; module-2 check
  [14]).
  **Found 2026-12-01 (lesson E30):** the j2_v4 §6 layout (bar under Q01's pad face, V-block standing on it) cannot
  reach the rings, because Q02 is in between. Next: redesign. Direction: the bar runs beside L1 on +y (Q02 ends at
  y 42, the rings at r 23.5), the square block reaches in under the pad annulus, and the V-block comes in above Q02's
  top from +y. Both are drawn as T-parts with contact and insertion checks against the step-[G3] sub-assembly (frame +
  tube + sleeve + dry rings).
- ~~`module2_bom`~~ (done 2026-12-01: `tools/docgen/module2_bom.py` from `parts.json`; 26 prints/tools 844 g ≈ 38 h,
  43 purchased rows ≈ 56 € incl. parts you own at 0 €; screw lengths picked in the CAD from clamp + engagement, check
  [15]).
- ~~manual chapter~~ (done 2026-12-01: `docs/manual/main_m2.tex` + `tex/m2_manual.tex` → `GoArm_Build_Manual_M2.pdf`,
  10 pages, every number a macro from the CAD/physics).

**Cut-down list complete.** **MR gate module 2 passed 2026-12-01:** the full review m2release (M1–M12) and the scoped
review m2fix (X1–X8) are answered, no Blocker/Major is open, and `run_tests.py --cad` is green. Module 2 may be printed
and ordered once the fit coupon is in. (Earlier note: next, the M2 full review (MR gate).) Moved to "After v1.0": L20
(re-done constant checks), L21 (belt replacement path check), extra fixtures.

**Next design focus (the user asked on 2026-12-01: carriage-utility mechanism or base?):** **M4 first** is
recommended. Whether the robot can pick and place a stone reliably is the largest open technical risk, and the vacuum
and touch-down parts set what the base must hold (pump size, valve, sensor). M5 is mostly packaging of bought parts, so
it goes quicker once M4 has fixed those.

## 5. Scope rules for the rest of v1.0
- **Done = the gate checklist.** Work that no gate needs goes on the list below.
- One full review per module at MR, one FR. No extra review rounds for Minor/Note findings.
- A new check is written only if a part, a purchase or a build step would change when it fails.
- Each session ends with one line to the user: the step number from sec. 4 and the next item.

### Lean path to v1.0 (D63, 2026-12-01)
| # | Item | Scope kept lean | Who |
|---|---|---|---|
| L1 | Order modules 1–2 now ([shopping list](../guides/orders/shopping_list.md)) | parts arrive while the rest is designed | user |
| L2 | M1 release | **done 2026-12-08 (D66)**: fits set from the coupon caliper readings (hand tests dropped), modules 1–2 re-exported and released for printing | user prints |
| L3 | M3 + M4 finish (L2 spars, head) | **done 2026-12-01**: CAD passes, review m34 answered, released for printing; build guides in [docs/guides/](../guides/) (2026-12-08) | designer |
| L4 | M5 base completion | **done 2026-12-01**: E01 tray (D64), released for printing; wiring plan comes with L6 | designer |
| L5 | M6 stone trays | one chute + bin, test-print one chute first | designer, user test print |
| L6 | M7 firmware | bring-up on M1 as soon as it is built, then each joint; game interface last | designer writes, user flashes |
| L7 | Manual + one order list, final review, R1 | short chapters, one assembled render per module | designer |
Printing and building M1/M2 runs in parallel with L3–L5.

## After v1.0 (not worked on before R1)
- Board clearing (F4); 13×13 / 9×9 boards; T2 pocket wheel; tip colour sensor.
- m2pre L20 (constant checks re-done on shapes), L21 (belt replacement path check).
- Speed beyond the v1 acceptance (the 1.91 s design point stays the sizing basis).
- Hero renders for modules other than M1 (one assembled render per module is enough for the manual).
