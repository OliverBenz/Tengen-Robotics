# Layout model v1 (FreeCAD) — results

- Model: `hardware/layout/GoArm_Layout.FCStd`
- Source: `hardware/layout/build_layout.py`. **The script is the source of truth**: change parameters there and
  re-run it in FreeCAD with `exec(open('…/build_layout.py').read())`.

This is a rough-volume model (boxes and cylinders) to check reach, joint ranges, clearances and print sizes. It does
not contain real part geometry.

## What the model contains
- Table, reach rings (r_max 600 / r_min 78), and a human keep-out zone beyond the far board edge.
- A standard 19×19 board (424 × 455 × 30), the envelope board as a ghost (480 × 500 × 60), the grid, and corner
  stones.
- The base (230 × 240 × 85), with the J1 housing, M1, J1 pulleys, pump, electronics and ballast zone.
- Left and right tray modules (supply tray, prisoner bin, pick point, connector arm to the base).
- The arm in the pose for the far-right corner (std), plus ghost poses: right tray pick, near-left corner, and
  stow.

## Check results (run 3, 2026-11-24)
| Check | Result |
|---|---|
| Reach, **746 targets** (all std and envelope intersections, plus tray and bin areas) | **All reachable** with elbow sign **+1** |
| J1 range needed (measured from +Y, positive to the right) | **−39.7° … +150.3°**, so the mechanical range is **−50° … +160°** (asymmetric) |
| J2 range needed | +27.4° … +161.8° (max 165°) |
| One global elbow sign | Works only with the **asymmetric J1 range**. A symmetric ±120° fails with either sign (near corner and same-side tray need about 133–146°) |
| Arm underside vs a thick board plus stone (60 + 13) | 100 vs 73 mm, **27 mm margin** |
| Base front edge vs envelope board edge | **20 mm gap** (d = 95) |
| Tray inner edge vs envelope board edge | 15 mm gap |
| Head vs J1 hub at the nearest target (r = 95) | about 14 mm (95 − hub 48 − head half-diagonal 33) |
| Head vs L1 at max fold | 24 mm lateral |
| L1 tail sweep radius (M2 behind J1) | 144 mm, which clears the trays (r ≥ 255) |
| Base footprint | 230 × 240, so **one-piece base shell fits the A1** |
| Collisions, far-corner pose | None |
| Elbow swing behind the robot | The elbow reaches Y = −261 mm (housing to about −305) for right-hand targets |

## Consequences
1. **J1 has an asymmetric range of −50° … +160° with a fixed elbow sign (+1).** J1 homes at one end. The cable and
   hose twist through the hollow J1 stays within ±105° of the middle of the range.
2. **d = 95 mm** (J1 to the near grid row). The envelope far corner is at r = 583 (J2 27°, 3 % from straight).
   **Now d = 100** (Y7), with J2 soft limits 20…162° and stops at 15/163°, checked with the real parts in
   `hardware/system/check_motion.py`.
3. **Table space for the robot side:** X about ±420 mm (tray modules) × Y from about −310 mm (elbow swing behind the
   base) to the far board edge (+570). Including the board, that is about **850 mm wide × 880 mm deep**, plus the
   human's side. Nothing may stand behind the robot within about 310 mm of J1.
4. **Stow pose:** J1 = 150°, J2 = 165°. The elbow is behind-right (150, −260), and the head is at (72, 30), above the
   base front. Revisit when the cables are known; a stow with the elbow behind-left would also work.
5. The base front is only 20 mm from the envelope board. A printed **board stop** on the base front (to be designed)
   guides the board placement. Corner calibration handles the rest (D6).

## Not yet modelled (next iterations)
- Real joint housings and belt paths, the tray funnel geometry, the cable and hose route, and the head internals.
- Dynamic clearance across all poses (only one pose is collision-checked; the analytic checks cover the
  rest).
