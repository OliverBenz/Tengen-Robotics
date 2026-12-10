# Open questions

This file lists the questions the design still needs answered, and the ones already answered. Each question has a tag:

- **[U]**: only the user (the builder) can answer it.
- **[D]**: a design decision we can work out ourselves.
- **[M]**: it needs a measurement.

Every item is either open, with its owner and the part that waits for it, or closed, with the decision (Dnn in
`docs/design/91_decisions.md`) that answered it. The list was cleaned up on 2026-12-01 (risk register R15). The risks
behind the open items are scored in `docs/design/96_risk_register.md`.

## Open
| # | Question | Tag | Waits on it | Where to answer | Risk |
|---|---|---|---|---|---|
| 29 | **Controller board** on hand (Pico / ESP32 / printer board?) | [U] | firmware FW0 (`docs/design/60_firmware.md`) | builder | R1 |
| 24 | **Overhead clearance:** the Z head rises to ≈ 360 mm above the table. Anything above the robot's spot? | [U] | Z stroke in M4 | builder | R8 |
| 8 | **The user's stones:** diameter, thickness, dome shape (Yunzi and plastic; weights known: 6.0 / 2.6 g) | [M] | tray chute test print (M6), cup choice check (`vacuum_v1` assumes Ø22.5 dome 6) | builder | R4, R2 |
| 2/25 | **Pump, valve, cups:** only **the vacuum bench test** is needed (the sizes are not asked: the zip-tie tray takes any size, D63) | [M] | base layout (M5), cup holder (M4), D60 acceptance | builder | R2 |
| 32 | **What has arrived** from the module 1 + J2 order (rails, 6807, tubes, belts, springs)? *Ordered 2026-12-01: 2 × 900 × 10 belt, 4 × 6807* | [U] | printing and testing order | one line to the designer | R13 |
| 33 | **Placement budget terms:** `j2_v4` §6 (0.70 mm, calibration model only) leaves out the random terms of `l1_module` §6 (±0.38 mm RSS). With them the result is ≈ 0.80 mm against the 0.75 design target. `j2_v4` §6 also misses a tilt term: the J2 lower outer ring sits on bond ribs (RIB_OFF/spacing ≈ 2.7 mrad, ≈ +0.8 mm of first-visit height window; found by the simplify review W4). Next step: map each old term into `j2_v4` (lesson H13). The v1.0 acceptance item A2 (5.5 mm) is not affected, so printing is not blocked | [D] | `j2_v4` §6 text and check | designer | R7 |
| 5 | **Board registration:** a corner stop on the stone modules or the base, plus the 16-point calibration | [D] | M6 tray CAD | designer, M6 | R7 |
| 19 | **Clip interface** between supply tray and prisoner bin, and how the modules locate to the base | [D] | M6 tray CAD | designer, M6 | R4 |
| 13 | **Camera / vision:** is it planned? (Leave a mounting point either way.) | [U] | after v1.0 | builder | — |

## Closed (with the decision that answered it)
| # | Question | Answer |
|---|---|---|
| 34 | Builder cost | **Accepted (2026-12-10):** the order list comes to ≈ 358 € without PETG (it buys whole packs, spares and kits; ≈ 260 € of the parts are used) |
| 30 | Fit coupon plate 1 | **D66 (2026-12-08):** the caliper readings set the fits (`rib` −0.30, `rib_boss` +0.02, `boss` +0.07); the hand tests are dropped; modules 1–2 are re-exported |
| 1 | Z actuator | NEMA 17 pancake on an open GT2 belt, MGN7 rail (D46); the 28BYJ-48 (D20/D22) is superseded |
| 3 | Front Z or base lift | front Z (D20) |
| 4, 22 | Tray funnel / singulation | T1 chute first, T2 wheel fallback (D23) |
| 6 | MCU and drivers | RP2350 + 3 × TMC2209 (D22, D46); firmware plan `docs/design/60_firmware.md` |
| 7 | Optional sensors | vacuum sensor and touch-down opto in v1 (D22, D46); AS5600 encoders optional |
| 9 | The user's boards | 19×19 424 × 460 × 65, grid 23 × 25; 13×13/9×9 double-sided, bowed ≈ 4 mm (D44) |
| 10 | Belt | 5 m open GT2-6 kit with 20T pulleys; the drives use bought closed loops (shopping list) |
| 11 | NEMA 17 | STEPPERONLINE 0.42 N·m, 1.5 A, 38 mm, all the same (D44) |
| 12 | Final PSU | one 24 V 5 A brick + 12 V and 5 V bucks (D59); the 12 V brick of D22 is superseded |
| 14 | Software stack | Python host (planner, calibration, GTP to an engine) + C firmware on the Pico (`docs/design/60_firmware.md`) |
| 15 | Hose through J1/J2 | PU 4/6 in the bundle, static bends R 18, twist lengths checked (`cable_v11`, D52) |
| 17 | J2 preload pockets (M6 set screws) | superseded: J2 spring cassette with 6 coil springs (D56, m2pre L4) |
| 18 | Dial gauge | not needed: calipers only, accuracy by software calibration (D47/D49, D56 B-4) |
| 20, 21 | Concept C1, Al tubes | adopted (D20); L1 spars Al 20 × 1.5 (m2pre L15), L2 spars 16 × 1 |
| 23 | Table | IKEA desk, 51 mm top, F-clamps ≥ 80 mm (D44) |
| 26 | Budget after D54 | ≈ 250 € as a guide accepted (D55, D49); now ≈ 260 € (D59, J2 fixture bar) |
| 27 | J2 stage-2 belt is captive | accepted for v1.0: the check of the replacement path comes after v1.0 (risk R16, m2pre L21) |
| 28 | J1 drive deck layout | D58 |
| — | Earlier concept questions (steppers, end effector, robot position, trays, prisoners, speed, clearing) | D10–D19, kept in git history |

### Closed 2026-12-01 by D63 (no measuring of bought parts). Rows 24 and 29 were closed here by mistake without an answer from the user; reopened 2026-12-04
| # | Question | Status | Waited on it | Where it was asked | Risk |
|---|---|---|---|---|---|
| 16 | **Heat-set inserts (Bolatus kit):** OD and length of M3, M4, M6 | closed | insert hole sizes in every part (the coupon E12–E14 tune them too) | builder | R14 |
| 31 | **Bought-part dimensions:** MGN9 hole-end distance, carriage thread depth (§5e); J1 pulley/shaft (§5f); motor face thread depth (§4) | closed | top plate P01, motor hanger P06 | builder | R14 |
- Follow-up (D63): when module 1 is released, make the P01 rail-insert row and the P06 pulley seat tolerant (slots or
  generous play) instead of relying on measured values (old rows 31/16).

- **Board placement at setup (D70, 2026-12-08):** the near grid row must sit 100 mm in front of the J1 axis, within
  −6 / +3.5 mm. The setup step of the manual needs a simple locating aid: either a printed spacer between the base front
  and the board edge, or a software check of the board's position from the first touch-downs. Decide this together with
  the firmware.
