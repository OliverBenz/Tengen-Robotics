# v1.0 — the whole machine at interface fidelity (D42, D43)

**Status (2026-11-25):** the first integrated model is built and checked; the independent review is pending.
- CAD: `hardware/integration_v1/build_arm_v1.py` → `GoArm_v1.FCStd`, `check_report.txt` (**ALL CHECKS PASS**, with 3
  module-1 changes for v3.4), `mass_props.json`.
- Physics: `analysis/arm_v1.py` → `results/arm_v1.md`, plus `j1_v3_cadmass.md` and `l1_module_cadmass.md` (the module
  reports re-run with CAD masses).
- Module 1 is the frozen v3.3 base, imported as built. Modules 2–4 are real-sized solids (bearings, motors, belts and
  the fasteners that matter), without teeth, ribs or fit tuning. The part names Q01–Q13 are provisional.

## What the model contains
```
SIDE VIEW (Z above the table, mm)                                   head at full lift: slider top Z 353
                                                    28BYJ-48 (Z 216-244) ┐ ┌ pinion Ø20, Z 230
 Z 182 ─ L2 flange ┬─ L2 hub + spars (Z 179-195) ═══════════════ end block ┤ │ head plate (Z 106-262)
 Z 158-170 ─ upper 51107                                                   │ │ MGN7 rail Z 108-258
 Z 146-158 ─ J2 housing web + 6807          M2 (Z 159-207, shaft down)     │ ║ slider + rack (moves 100)
 Z 136-152 ═ L1 spars (y ±30) ═══ end in blind sockets before the 51107    │ ║ quill Ø8, sprung 5 mm
 Z 134-146 ─ lower 51107    72T/20T stage 1 (Z 137-143)                    │ ║
 Z 122-132 ─ 100T ◄═══ 9 mm belt 852 ═══ 30T  (Z 122.5-131.5)              │ ║ cup tip Z 3 … 103
 Z 109-121 ─ cable channel ─ J2 cable drum (Z 104-120, Ø84)                └─┘
 Z 113 ─ L1 adapter on the J1 flange (v3.3 interface, Ø96, PCD 80)
 Z 0-113 ─ module 1 v3.3 (base, J1)
```
- **L1 + J2 (module 2):** adapter/tail Q01 (spar sockets beside the stage-2 belt, J2 intermediate, M2), spars 307 mm, 2
  bulkheads, cable channel Q03, J2 housing Q04 (blind spar sockets on the J1 side), J2 cable drum Q05, intermediate Q06
  (30T + 72T, 2 × 608 in a hub above the 72T).
- **L2 (module 3):** J2 rotor Q07 (100T + spigot, from below), L2 flange/hub Q08, spars 295 mm, end block Q09.
- **Z head (module 4):** head plate Q10, MGN7 rail 150 + MGN7H carriage, slider with rack Q12, 28BYJ-48 with a Ø20
  pinion Q11 on the side away from L1, quill holder Q13, Ø8 quill, bellows cup, Z home switch.
- **Base interior:** controller board (right-rear bay), pump (right bay), valve (left-front), ≈ 0.87 kg steel ballast
  (rear-left compartment, right-front floor), DC jack in the rear wall, J1 cable clock-spring cavity (r 40 under the
  rotor).
- **Environment:** 60 mm board with 13 mm stones (worst case), both trays and bins, table.

## Results

### CAD (check_report.txt)
| Check | Result |
|---|---|
| Interface with module 1 | Flange top Z 113 and Ø96 match; adapter clear of the flange |
| Static interference inside the arm | none (74 bodies, intended contacts whitelisted) |
| Workspace sweep, 281 poses (both grids, tray picks, bins, stow, J1 sweeps at J2 27/90/162°, hard stop 165°), margin 3 mm | **clear**; closest: head plate vs L1 adapter 4.2 mm at the J2 hard stop |
| Z stroke | cup tip Z 3…103: reaches a 6 mm stone on a flat-lying board (3 mm into the sprung quill), clears stones on a 60 mm board by 20 mm, tray pick inside |
| Fixed head parts | lowest Z 106: clear of the J1 stud nuts (Z 102), so the head may pass over the base |
| Base interior | all electronics, pump, valve and ballast fit; **3 module-1 changes** (below) |
| Bores | J1 fill 24 %, J2 fill 14 % (Ø18) |
| Print size | all new parts fit the A1 |

### Physics (results/arm_v1.md)
| Item | Result |
|---|---|
| Arm mass | 1.62 → **1.74 kg (+7 %)**; first moment about J1 +9 %; I_L1 +26 %; L2 + head 0.56 kg at 144 mm |
| Whole machine | ≈ 4.75 kg (base 2.69 incl. ≈ 0.87 kg ballast) |
| J1 static moment / preload requirement | 2.98 → **3.24 N·m**; 594 → **636 N** |
| J1 preload, worst springs, lapped, before the 48 h re-set | **627 N < 636 N → FAIL** (after the re-set 874 N, OK) |
| Station lift, misuse | 239 → 243 N per stud (unchanged verdict) |
| Motors | J1 68 mN·m (2.2×), J2 40 mN·m (3.8×) |
| Tipping | stands **unclamped in every pose**; with a 20 N push on the head the worst edge (front) needs **57 N** of clamp hold-down (SF 1.5): one hand-tight C-clamp is enough |
| Modes, rigid ground | 8.4–11.6 Hz (unchanged by the CAD masses) |
| Modes, light folding table (20 kN/m) | lowest 7.8 Hz (−7 %); solid table: no change. Base yaw through the lugs: negligible (140–700× the J1 drive) |
| Z head | moving 76 g + 6.2 g stone; **28BYJ-48 bipolar on a TMC2209, Ø20 pinion, counter-spring** → 3.0 s of Z per stone, ≈ 5.3 s per stone in total (v1 acceptance 6–8 s) |
| Suction | Ø14 bellows cup holds ≈ 3.1 N vs 0.06 N for the heaviest stone (Yunzi 6.2 g, measured) |

## Integration findings
| # | Finding | Consequence | Where |
|---|---|---|---|
| I1 | **J1 preload margin is used up by the real arm masses:** requirement 636 N vs 627 N worst before the 48 h re-set | v3.4: raise the J1 preload margin (set point or spring stack); also `j1_v3.py` prints "594 N" as text in two sentences (lesson D4) | module 1 v3.4 |
| I2 | **No torsion length for the cables:** a bore of 60–70 mm cannot take ±105° (J1) or ±69° (J2) at ≤ 300°/m. The rev-2 idea "cables unclamped along the L1 channel" gives bending, not torsion (the channel is perpendicular to the J2 axis) | **Clock-spring cavities:** a loose ≈ 1.25-turn spiral of the bundle at J1 (r 40 under the rotor, Z 5–43) and at J2 (drum Ø84 under the 100T, Z 104–120) | modules 1 and 2 |
| I3 | The J1 clock-spring cavity cuts the central floor rib of the base shell (x 15–17.4); the cable must pass that rib to the right bay | v3.4: relieve the rib inside r 42 and notch it for the bundle | module 1 v3.4 |
| I4 | DC jack: no hole in the rear wall | v3.4: Ø8 hole at x 62, Z 47 | module 1 v3.4 |
| I5 | The L1 spars at y ±30 ran through the lower 51107 (r 26) of J2 in the concept (D33) | Spars end in **blind sockets on the J1 side** of the J2 housing (30 mm engagement); housing block x 240–341 | module 2 |
| I6 | A 608 does not fit inside a 30T pulley (PD 19.1) | J2 intermediate: **2 × 608 in a hub above the 72T**, 30T cantilevered below; M2 face raised to Z 159 | module 2 |
| I7 | Head fixed parts at Z 88 hit the J1 housing, studs and plate when the arm folds over the base (stow, near row) | **Head fixed parts ≥ Z 106**; the quill is longer (cup 105 mm below the carriage) | module 4 |
| I8 | At the J2 hard stop (165°) the head reaches the L1 adapter | Motor/pinion on the side away from L1; J2 **soft limit 162°** (the nearest grid row needs 161.8°), hard stop 165° | modules 3–4 |
| I9 | The 28BYJ-48 on ULN2003 (D22) gives 5.6 s of Z per stone: the cycle would miss 6–8 s | **28BYJ-48 converted to bipolar on a 3rd TMC2209**, counter-spring (constant-force) on the slider | module 4, electronics |
| I10 | A light folding table lowers the lowest mode by 7 % and couples with it | Manual: a solid table is recommended; input shaper robust (±20 %) and tuned at commissioning (already required) | firmware, manual |
| I11 | The slider rises to Z 353 at full lift; M2 top at Z 207 | Nothing may hang over the robot within ≈ 360 mm of the table (shelves, lamps) | manual, open question |

## Not yet modelled (next fidelity step, in the module designs)
- J2 preload pockets, rotor joint and stops (module 2 detailed design, using the v3.3 J1 pattern); J2 home switch;
  L2 hub/flange joint.
- Head details: rack teeth, counter-spring, quill spring, Z switch actuation, hose routing on the head.
- Cable harness: real bundle path in the clock-spring cavities, strain reliefs, connectors at the head (D19 swappable).
- Tray funnel geometry (T1), board stop on the base front.
