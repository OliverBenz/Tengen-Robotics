# Cables and hose through the joints: axial twist bundle (v1.1, review Y2/Y3)

PU hose 4/6 on the joint axis, silicone wires in one layer around it, tied at an anchor below and above the joint; the bundle twists between the ties. Neutral (untwisted) at mid-range, so it twists ± half the range.

| Joint | Wires | Layer r | Bundle OD | Layer capacity | Twist (hard stop to stop) | Free length | Hose shear | Helix R | Strand strain | Shortening | Torque | Share of cap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| J1 | 12 | 3.8 | 9.2 | 14 | ±115° | 108 mm | 5.6 % | 766 mm | 0.005 % | 0.27 mm | 25 N·mm | 1.4 % | 
| J2 | 7 | 3.7 | 8.8 | 16 | ±74° | 50 mm | 7.7 % | 409 mm | 0.010 % | 0.23 mm | 34 N·mm | 4.8 % | 

Limits: hose shear ≤ 10 %, strand strain ≤ 0.1 % (high-cycle copper), wires ≤ one layer, torque ≤ 5 % of the cap (the 1.5 safety factor leaves 33 %).

## Fit
- J1 bundle Ø9.2 in the tube bore Ø21.0: 5.9 mm per side (≥ 2.0) → OK
- J1 bundle Ø9.2 in the anchor ring P18 (Ø13) Ø13.0: 1.9 mm per side (≥ 1.0) → OK
- Free twist length J1: anchor ring Z 31 → tie in Q01 at the tube top Z 139.

## Slack
- The wires shorten by up to 0.27 mm at full twist. Assembly: the wires get **1 mm more length than the hose** between the ties (≥ shortening + 0.5) and are laid on the hose with **½ turn of pre-lay** over the free length, so twist changes the lay rather than the length. Bow when untwisted ≈ 4.5 mm vs 5.9 mm free in the bore → OK. The hose carries the axial pull; it is held in printed Ø6 saddles at the ties (a cable tie would squeeze the Ø4 bore).
- Tie both ends with J1 (J2) at mid-range, hose and wires untwisted. The manual marks the mid-range position on the plate.

## Static bends at the anchors
- hose, anchor → floor (J1): R 18 mm (≥ 15) → OK
- 24AWG wire: R 18 mm (≥ 8) → OK
- J1 hose torsional buckling (Greenhill 2πEI/L): 116 N·mm vs the twist torque 25 N·mm → OK (≥ 3×)
- J2 hose torsional buckling (Greenhill 2πEI/L): 250 N·mm vs the twist torque 34 N·mm → OK (≥ 3×)
- Below the anchor ring the bundle bends down (R 18) to the shell floor and runs toward +x (−20°) across the partition, which is relieved round J1, into the right bay.

## Conductors
| Joint | Signal | Wire | n | I rms | Drop over the run | Note |
|---|---|---|---|---|---|---|
| J1 | J2 motor | 24AWG | 4 | 1.20 A | 0.12 V (5.9 A/mm²) | OK |
| J1 | Z motor | 26AWG | 4 | 1.00 A | 0.27 V (7.8 A/mm²) | OK |
| J1 | opto 5V/GND/out | 28AWG | 3 | 0.02 A | 0.01 V (0.2 A/mm²) | OK |
| J1 | J2 home switch | 28AWG | 1 | 0.01 A | 0.00 V (0.1 A/mm²) | OK |

Motor phases as twisted pairs (A+/A−, B+/B−); the opto output sits next to its own GND. Steps are low-rate PWM at 24 V: a few hundred mV of drop are irrelevant for a current-controlled driver.

## Requirement for module 2 (J2)
- J2 bundle: 7 wires + hose, Ø8.8. **Free twist length ≥ 50 mm** on the J2 axis between the tie in L1 and the tie in L2 (hose shear 7.7 % at ±74°). The J2 tube bore must pass Ø13.
- The bundle leaves each tie with a static bend R ≥ 18 mm (hose R_min 15).
- Belts and the bundle never share a Z band (review Y2 b–d): the bundle stays inside the tubes and the lidded channels (open-top duct with snap lids, D54).

**ALL CHECKS OK**
