# Module 2 — link L1 + elbow J2: concept and calculations

> **Current (2026-11-27, review m2pre):** `analysis/j2_v4.py` (v4.3) and `analysis/l1drive_v1.py`, with the D56/D57
> amendments from review m2pre:
> - J2 belt 900 × 10 (band Z 170–181.5);
> - a plain inner sleeve + a loose spacer ring;
> - a spring cassette;
> - L1 spars Al 20 × 1.5 at y ±28;
> - belt tension weighed, with forks;
> - 16-point calibration.
>
> Everything below is history.

> **v4 (D53, 2026-11-25) supersedes the J2 joint, the drive layout heights and the cable route below.** J2 uses the
> J1 v4 parts inside out: a stationary Ø35 tube in the L1 elbow floor, and one printed rotor with both 6807 seats, the
> 100T GT2-9 teeth and the L2 sockets. Preload comes from a wave washer, and the bundle twists inside the tube (D52).
> Belt band Z 170–180, L2 spars Z 184–200, hard stops 15/163°, tensioners on the tail, 9-point calibration. Numbers:
> `analysis/results/j2_v4.md`. The rev 1/2 text below (thrust pairs, spring pockets, clock-spring drum) is history.

**Status (rev 2, after the independent review, D35):** see `analysis/results/l1_module.md` and
`docs/reviews/REVIEW_2026-11-24.md`. The key-results table below is from rev 1. **Rev 2 changes:**
- 6807 at J2, Ø3 dowels at r 13;
- spring pockets with 4 springs in series (J1 728 N / J2 364 N after 0.12 mm of settling);
- J1 stage-2 pretension 30 N;
- coupled modes 8.4–11.5 Hz (5.6 Hz at EA 12 kN);
- J2 torque 0.33 N·m;
- the accuracy budget closes only with mitigations M1–M4 and run-out ≤ 0.05 mm.

**Rev 1 status:** calculations done (`analysis/l1_module.py` → `analysis/results/l1_module.md`, with sensitivity
ranges). CAD not started. The calculations also found **two defects in module 1 v2**, which need a v3 retrofit before
printing P03/P04 (D32).

## Concept (inputs to the calculations)
```
SIDE VIEW along L1 (x from J1 at 0 to J2 at 300 mm; Z above the base underside)

 Z 200 ─                                         ┌──────────── L2 (module 3) ─────────
 Z 164 ─            M2 (shaft down)              │ L2 flange: 4 spring pockets + grub screws, 3 dowels, 3 bolts
       ┌──────┐ ┌──────┐                         ├─ 51107 upper
 Z 150 ┤ tail │ │ 72T  │ stage 1 (Z 133-140)     │  J2 plate (15) + 6806
 Z 140 ┤ block│ └──┬───┘ ══ 2 × Al 16×1 spars (y ±30), 2 bulkheads ══╡
       │      │ 30T│ ─────── stage 2 belt 852 (Z 120.5-127.5) ───── 100T (integral with the J2 spigot)
 Z 112 ┴──────┴────┴── L1 adapter on the J1 hub flange (6 × M4 + 2 × Ø4 dowels, PCD 80)
       x -113   -60   0 (J1)                                  300 (J2)
       cables: J1 bore → under the belt (Z 108-118) → up through the J2 bore
```
- **Drivetrain:** M2 20T → 72T (202 mm belt, C 52.4), then 30T → 100T (852 mm belt, C 360.3), 12:1 in total. The J2
  intermediate is at x = −60.3 and M2 at x = −112.7, both counterweighting the arm.
- **Spars:** 2 × Al 16 × 1 at y = ±30 mm, above the belt plane, with **2 bulkheads** clamped to both spars at the 1/3
  points and **one M3 cross bolt per spar socket**.
- **J2 joint, "rigid rotor":** the 100T pulley and spigot are one printed part, inserted from below. The L2 flange on
  top is joined by 3 × Ø4 steel dowels (pressed into drilled holes) and 3 × M3. The preload comes from 4 disc-spring
  pockets in the L2 flange set by M3 grub screws.
- **Height:** L1 spans Z ≈ 108–155 and L2 starts at Z 164, about 20 mm higher than the layout v1 assumption. The Z head
  (module 4) needs a longer static body, while the stroke is unchanged.

## Key results (nominal; ranges in the report)
| Item | Result |
|---|---|
| Masses | L1 1.11 kg (CG +59 mm), L2 + head 0.51 kg (CG 164 mm from J2) |
| Inertia | about J1 0.154 kg·m² (stretched), about J2 0.0215 kg·m² |
| Motor torque needed (3 s cycle) | J1 53 mN·m (margin about 3×), J2 22 mN·m (about 7×) at 206 rpm |
| L1 spar stress | 8.7 MPa static, 42 MPa with a 20 N push (Al 150) |
| L1 stiffness | sag 0.5 mm at J2; in-plane 439 N/mm (bulkheads ×5); torsion 1246 N·m/rad |
| J2 preload | required ≥ 215 N; 4 pockets give 431 N (354 N after settling) |
| Drive stiffness (EA 30 kN) | J1 676 N·m/rad, J2 121 N·m/rad (**the long belt is the softest element**) |
| Mode frequencies | J1 ≈ 10.5 Hz, J2 ≈ 11.7 Hz (9–15 Hz over the EA range) |
| Settling (unshaped) | 0.1–0.6 s depending on damping → input shaping |
| Accuracy, random part | ±0.34 mm RSS (±0.62 mm worst case), target ±1.5 mm |
| Accuracy, systematic part | pulley eccentricity ±0.9 mm (at 0.05 mm), tilt and sag ≈ 0.6 mm → calibration table |

## Findings that change the design (D32)
1. **Module 1 v2 drive dogs have 0.1 mm clearance (±4.4 mm at the tip).** In normal moves the J1 coupling is held only
   by washer friction (1.26 N·m vs 0.74 N·m dynamic). It slips at stall or in a collision, and leaves a permanent offset
   that homing cannot see, because the cam sits on the pulley. → **Rigid rotor with steel dowels.**
2. **The module 1 v2 pulley is centred only through clearance features** (eccentricity up to about 0.15 mm → ±2 mm at
   the tip). → **Integral pulley + spigot**, with teeth concentric to the 6807 journal.
3. **Eccentricity analysis:** the simple e/R estimate overestimates belt transmission error 2.5–16×. A two-strand
   kinematic model (`analysis/belt_te.py`) gives the realistic values used in the budget.
4. **The J1 preload requirement rises to 476 N** with the realistic module 2 masses → **8 spring pockets** in the J1 top
   flange (708 N after settling).
5. **Torque interfaces between printed parts get steel dowels** (J1 hub ↔ L1 adapter: 2 × Ø4 on PCD 80). Bolts with
   sleeves seated on inserts close a metal loop and don't clamp the plastic faces.
6. **Firmware:** S-curve moves, input shaping at the measured mode frequencies, an angle-error calibration table per
   joint, same-direction approach, and 40–50 % current with StallGuard.

## Next
1. Module 1 → **v3** (CAD, checks, manual): integral P03 (pulley + spigot), new P04 top flange with 8 spring pockets +
   grub-screw inserts + 3 dowel holes + 4 bolts, and 2 interface dowel holes on PCD 80.
2. Module 2 CAD: L1 adapter/tail, spars with bulkheads, J2 housing, J2 rotor, the J2 intermediate on the tail, and
   checks (incl. the tail sweep over the base hardware and the fold of L2 over L1).
