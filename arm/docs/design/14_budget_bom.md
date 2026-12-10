# Budget & per-unit BOM (estimate)

**Budget (D24 → D28 → D47):** **250 € per robot, PETG included** (D47). Any headroom goes to bought precision parts
that remove build steps. "Per unit" means everything a builder must buy for one robot, excluding the 3D printer, the
tools and the lab PSU.

Prices are **estimates (2026, budget online-shop tier), unverified**. Update them with real quotes when ordering.
Parts the user already has still count, because the BOM is per unit for any builder.

| Group | Item | Qty | € each (est.) | € |
|---|---|---|---|---|
| Motion | NEMA 17 stepper, 40–48 mm (J1, J2) | 2 | 8.00 | 16.0 |
| Motion | NEMA 17 pancake 20 mm (17HS08-1004S class, Z head, D46) | 1 | 10.00 | 10.0 |
| Motion | Z belt drive: GT2 20T pulley + idler + 0.4 m open GT2-6 + clamps (from the user's kit, D46) | 1 | 1.50 | 1.5 |
| Motion | MGN7 rail 150 mm + MGN7H carriage (Z head, D43) | 1 | 7.00 | 7.0 |
| Motion | Spring plunger M10 × 1, M5 female both ends, 10 mm stroke (≈ 2.4) + push-in fitting PC6-M5 (≈ 0.5) + LM393 slotted opto module (≈ 0.6) (touch-down, D46/D62; no quill tube) | 1 | 3.50 | 3.5 |
| Motion | GT2 15 mm closed belt 310 mm (J1 stage 2, D51); pulleys printed | 1 | 6.00 | 6.0 |
| Motion | GT2-10 closed belt 900 mm (J2 stage 2, D35 M4, m2pre L2) | 1 | 3.00 | 3.0 |
| Motion | GT2 20T metal pulley, 5 mm bore (motor side) | 2 | 1.00 | 2.0 |
| Motion | Large GT2 pulleys (60T/96T/80T…) | — | printed | 0.0 |
| Bearings | 6807-2RS (2 per joint, J1 + J2, D50/D53) | 4 | 4.00 | 16.0 |
| Bearings | 608-2RS (2 intermediate shafts × 2; outer rings glued, j1cad G4) | 4 | 0.30 | 1.2 |
| Bearings | Al round tube Ø25 × 2, any tolerance (core only, D56), 1 m: J1 106.5 + J2 65 + spare | 1 | 4.00 | 4.0 |
| Motion | MGN9C carriage + 100 mm stock rail (J2 belt-tensioner slides, D54, B-14) | 2 | 7.00 | 14.0 |
| Motion | MGN9 rail 150 mm + 2 × MGN9H pre-mounted (J1 drive deck, D58) | 1 | 15.00 | 15.0 |
| Structure | J1 deck hardware (D58): Ø8 g6 shafts 60 + 40 mm (seller-cut) (J1 + J2 axles, replace the J2 dowel), M4 threaded rod 0.3 m + DIN 9021 + DIN 562 M4 | 1 | 4.00 | 4.0 |
| Motion | GT2 closed belts: 202 mm × 6 (J2 stage 1) + 240 mm × 9 (J1 stage 1, D54) | 1 | 6.00 | 6.0 |
| Motion | GT2 20T pulley for 9 mm belt (J1 motor, D54) | 1 | 3.00 | 3.0 |
| Structure | Al tube 1 m 20 × 1.5 (L1 spars 2 × 483.8, m2pre L10/L15) + 1 m 16 × 1 (L2 spars) | 1 | 7.00 | 7.0 |
| Structure | Al flat bar 40 × 5, 0.5 m, cut to 350 (J2 bonding fixture reference, j2_v4 §6, m2pre L13) | 1 | 3.00 | 3.0 |
| Structure | PETG, about **2.5 kg** including waste (the base alone is about 1.2 kg, D29) | 2.5 kg | 15.00 | 37.5 |
| Structure | Fasteners (M3/M4/M5 share incl. 21 J1-deck M3 screws, 4× M8 × 45, nuts, washers, 4 × DIN 125 M8 for the deck shafts) | 1 | 6.50 | 6.5 |
| Structure | Heat-set inserts M3/M4/M4-long (about 60) + M6 short (about 15, J1/J2 set screws, D40) | 1 | 7.00 | 7.0 |
| Structure | Ballast ≈ 0.9 kg steel (cut flat bar or the spare Ø10 rods, D43 layout) | 1 | 0.00 | 0.0 |
| Vacuum | Mini pump 12 V + 5 V NC 2-way vent valve + cup + 4/6 hose and fittings (D44) | 1 | 9.00 | 9.0 |
| Vacuum | PU tube 4/6 mm, 2 m (through the joints, kink-resistant) | 1 | 3.00 | 3.0 |
| Electronics | RP2350 board (Pico 2 or clone) | 1 | 5.00 | 5.0 |
| Electronics | TMC2209 driver module (J1, J2, Z; D46) | 3 | 3.00 | 9.0 |
| Electronics | Logic-level MOSFET module (pump, valve) | 2 | 0.80 | 1.6 |
| Electronics | Buck converter LM2596 (3 A, input ≤ 40 V): 24 → 5 V logic + valve, 24 → 12 V pump (`power_v1`, R5) | 2 | 1.50 | 3.0 |
| Electronics | 3 × 1000 µF / 35 V low-ESR capacitor (driver VM), 5 A blade fuse + holder, rocker switch (`power_v1`) | 1 | 2.00 | 2.0 |
| Electronics | Vacuum pressure sensor (analog) | 1 | 3.00 | 3.0 |
| Electronics | Roller micro switches (J1, J2, Z) | 3 | 0.20 | 0.6 |
| Electronics | PSU **24 V** 5 A brick + DC jack (D46) | 1 | 12.00 | 12.0 |
| Electronics | Wire (high-flex 4-core), connectors, perfboard or small PCB | 1 | 6.00 | 6.0 |
| Structure | Coil springs: 18 × (0.8 × 7 × 20) preload (10 J1 + 6 J2 + 2) + 5 × (1.0 × 8 × 25) tensioners (D54, D56) | 1 | 8.50 | 8.5 |
| Structure | Joint hardware v4.2 (D56): grease, rubber 15 mm and 3 mm Shore 70, Ø2 pad pins, M3/M4 screws, 60-min epoxy, 400 grit (no retaining compound, no cure rod) | 1 | 12.00 | 12.0 |
| Structure | Brass tube 6 × 0.5 mm, 1 m (cut into compression-limiter sleeves for M4/M5, D27) | 1 | 3.00 | 3.0 |
| Structure | 2 F-clamps, opening ≥ 80 mm (base anchor, D27; 51 mm desk top, D44) | 2 | 4.00 | 8.0 |
| Structure | System model additions (D57): 4 × DIN 9021 washers M3/M4, 2 × DIN 562 square nuts M3/M4, M4 × 40 + M3 × 45 jack screws (tensioners, m2pre L6) | 1 | 1.50 | 1.5 |
| **Total (v1)** | | | | **≈ 260 €** (J2 fixture: +3 € Al flat bar; power_v1, R5: +3.5 € 12 V buck, driver caps, fuse and switch; j1cad: +0.5 € M8 washers for the deck shafts; D58: +5 € J1 deck rail and shafts; D57: +1.5 € tensioner/axle hardware; D56 netted: precision tube → commodity Ø25 tube −4, retaining compound and cure rod −10, 2 more springs +0.5; D54 before: v3 thrust bearings, 6808 and disc springs removed; 4 × 6807, 4 MGN9 rails, coil springs, 9 mm J1 stage-1 belt added). About 10 € over the 250 € guide, accepted as a guide, not a hard rule (D47/D49) by ≈ 2 € |

**What the builder pays (2026-12-10):** the generated order list
([shopping_list.md](../guides/orders/shopping_list.md)) adds up to ≈ 358 € without PETG: mechanics ≈ 242 €,
electronics ≈ 89 €, screw and insert kits ≈ 27 €. The table above counts only the share of each pack that the robot
uses (≈ 260 € with PETG), while the order list buys whole packs, spares and kits. The user accepted the gap (≈ 100 €)
on 2026-12-10 (open question 34, closed).

## Optional or upgrades
| Item | € (est.) | When |
|---|---|---|
| 2× AS5600 + diametric magnets (joint encoders) | about 4 | If belt play limits accuracy (I5). Mounting features go in from v1 |
| T2 tray wheels: 2× 28BYJ-48 + ULN2003 | about 4 | If the passive chute (T1) jams |
| 74HC595 shift register (frees pins for the T2 wheels) | about 0.5 | With T2 |
| **All options** | **≈ 224 €** | Inside 250 € (D47); options are still bought only when a test shows the need |

## Ways to get under 100 € if needed (in order of impact)
1. A cheaper or second-hand PSU (12 V 3 A is enough for v1 speeds): −4 €.
2. A4988 instead of TMC2209 (this loses StallGuard): −4 €.
3. No vacuum sensor (pick check by timing only): −3 €.
4. Lighter infill and thinner covers (PETG down to about 1.0 kg): −4 €.

## Not in the per-unit BOM (the user has them; useful but not needed by C1)
- 10 mm steel rods, LM10UU bearings and Tr8 screws: reserved for the C2 fallback. The rods can also serve as base
  ballast.
- CNC Shield V3 + A4988 + Arduino UNO (UNO to order if wanted): a **bring-up rig** for motor and belt tests only.
- 6806 ×3, 6807 ×1 and 608 ×6 spares.
