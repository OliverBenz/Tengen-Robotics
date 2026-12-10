# Physics findings → design rules

> **Partly superseded (2026-11-24):** the masses, sag and preload values here are from the first estimate. Current
> values: `analysis/results/l1_module.md` (rev 2) and `joint_loads.md` (arm about 1.62 kg, head sag about 1.7 mm, J1
> preload requirement 594 N with 30 N belt pretension). See also `docs/reviews/REVIEW_2026-11-24.md`.

Source: `analysis/joint_loads.py` → `analysis/results/joint_loads.md` (2026-11-24). The masses are estimates
(`analysis/arm_model.py`). Re-run with real weights later.

## Question: is the spar weight too much for the printed middle joint (J2)?
**No, by a wide margin, with either spar material.**

| | Al tube 16 × 1 (design) | Steel rod Ø10 (on hand) |
|---|---|---|
| Mass of one 400 mm spar | 51 g | 247 g |
| Arm total | about 1.23 kg | about 2.0 kg |
| J2 gravity moment | 0.74 N·m | 1.31 N·m |
| J1 gravity moment (arm stretched) | 2.27 N·m | 4.49 N·m |
| Worst PETG stress at J2, static (permanent) | 0.12 MPa, **2 %** of the 5 MPa creep limit | 0.21 MPa, 4 % |
| Worst J2 utilisation, any case | 0.17 (stall torque on bolt holes) | 0.17 |
| Worst J1 utilisation, any case | 0.33 (Al spar bending under a 20 N push) | 0.26 |
| Head sag at full reach (static, elastic) | **about 1.1 mm** | about 1.9 mm |

Why it is fine:
- The loads are spread over large printed areas: 50 mm spar sockets, a 60 × 35 mm hub block, and thrust rings of
  about 1200–1600 mm².
- The steel bearings carry less than 5 % of their static rating.
- The "plastic joint" does not hold the load at a single point; the bearings and the wide sockets do.
- **The steel rods would also be strong enough**, but they double the joint moments, add sag and make tipping worse.
  Keeping **Al 16 × 1 (D21)** is confirmed.

## What actually threatens the joints (new design rules, D27)
1. **Bolt clamping creep, the real "plastic joint" failure.** A hand-snugged M3/M4 bolt clamps PETG at
   **25–52 MPa**, 5–10 × the creep limit. Over weeks the plastic flows, the preload drops, and the joint gets play.
   - **Rule:** every bolted joint that carries load uses a **metal compression limiter** (a brass or steel sleeve
     through the plastic, so the bolt clamps metal to metal), or bolts into **heat-set inserts** with the clamp stack
     bearing on metal.
   - **Rule:** **bearing preload is set by springs, not by plastic.** Use disc springs (DIN 2093, for M4) or a wave
     washer in the thrust-pair stack, so creep doesn't turn into play.
   - Required preload (no lift-off up to 2 × static): **J2 ≥ 150 N, J1 ≥ 400 N**. A 20 N hand push lifts the rings
     temporarily, which is harmless; the springs restore the preload.
2. **Base tipping: a 20 N push on the head tips the robot.** The arm alone is stable (1.66 vs 2.94 N·m resisting),
   but a hand resting on the head adds 11 N·m. Ballast can't fix this: it would take about 16 kg.
   - **Rule:** **anchor the base to the table**, with 2 clamp lugs for small C-clamps (or screws into a mounting
     board). Keep about 1–1.5 kg of ballast for vibration damping.
   - Software also helps: TMC2209 StallGuard and a soft-touch policy (I14).
3. **Sag of about 1.1 mm (vertical) at full reach** is repeatable and depends on the pose. It doesn't shift the XY
   placement; the head's 5 mm sprung quill and the vacuum sensor absorb it. No action needed.
4. **Layer orientation:** hubs printed with the axis vertical carry tilt moments **across the layers**. That load is
   still low (≤ 0.15 utilisation), but it is the weakest direction; keep hub blocks ≥ 35 mm tall and use ≥ 4 walls.
5. **Stall torque** (4–6 N·m at the joints) is the largest load on the torque bolts (0.17–0.25 utilisation). Keep
   ≥ 4 bolts on a ≥ 40 mm pitch circle (PCD) with tap-drill-tight holes, and set the TMC2209 current limit and
   StallGuard.

## Inputs to verify
- Real masses (weigh the printed parts and the head), the NEMA 17 torque (motor label), and the real PETG strength
  (print a test bar if any utilisation later goes above 0.5).
