# Risk register for v1.0 (open questions and problems)

This register lists what could stop v1.0 from passing the acceptance test in `docs/design/95_release_plan.md`. It was
written on 2026-12-01 at the user's request. Sources: `docs/design/90_open_questions.md`, every open row of the
`docs/reviews/REVIEW_*.md` responses, the builder's feedback and the workstreams of the release plan.

How to read it:
- **Score** = likelihood **L** (1 rare … 5 expected) × impact **I** (1 cosmetic … 5 the robot does not work).
- Risks are worked from the top down. The Status column is updated as items close.
- Owner: **C** = the designer, **U** = the user (the builder).

| # | Risk | L | I | Score | Why | Mitigation / next action | Owner | Status |
|---|---|---|---|---|---|---|---|---|
| R1 | **Firmware is not started** and is the largest single work package (homing, PIO stepping, planner with caps, calibration, vacuum, game interface) | 4 | 5 | **20** | nothing exists; every acceptance item A1–A7 needs it | firmware architecture + bring-up milestones now (`docs/design/60_firmware.md`); bench bring-up on module 1 as soon as it is printed; controller board choice (§6b) | C, U (board) | **Plan done 2026-12-01** (`docs/design/60_firmware.md`: host/controller split, protocol, pins, FW0–FW6). FW0 needs no prints: it starts when the board is known (§6b) |
| R4 | **Stone supply jams** (T1 chute): domed stones of two sizes, no part CAD, no test | 4 | 4 | **16** | singulation is a classic failure point; stone dimensions still unknown | stone dimensions (§1) → a short chute test print with real stones before the tray CAD; T2 wheel stays the fallback (D23) | U (dims, test), C | Open |
| R2 | **Vacuum pick/place is unproven**: no calculation of hold force, seal on a domed stone or release time; cup size and pump flow unknown | 3 | 5 | **15** | the whole robot depends on it; nothing physical tested yet | `analysis/vacuum_v1.py` (hold force vs stone weight × accelerations, cup Ø vs dome, vent release time) + a 10-minute bench test with the user's pump, valve and cups | C, U (test) | **Calc done 2026-12-01 (D60):** the old grip threshold was 3× too weak for the 2.2 g sideways jerk; bellows cup Ø10 + 21 kPa threshold (1.91 s per stone). **Bench test open (user).** |
| R3 | **Printed fits fail on the user's printer** (bond-rib bores, sand-to-fit bands, inserts) | 3 | 5 | **15** | every joint is glued or sanded into printed seats | fit coupon G0 (user measuring now) → `params/printer.py` → rebuild all CAD | U → C | In progress |
| R5 | **Power architecture contradicts itself**: D22 says a 12 V brick, D46 needs 24 V for the motors, the pump is 12 V, the valve 5–6 V | 4 | 3 | **12** | a wrong PSU order or a burnt valve; the base layout depends on it | decide one architecture (a new decision entry), fix the docs, size the converters | C | **Closed 2026-12-01 (D59, `power_v1`):** 24 V brick + 12 V and 5 V bucks; worst 2.8 A of 4.0; 1000 µF per driver (the calc found 470 µF too small) |
| R6 | **Placement accuracy** (A2, ≈ 5.5 mm) not shown on hardware: printed joints, belt stretch, calibration model only simulated | 2 | 4 | 8 | the physics budget passes, but nothing is measured | J1 repeatability test on the printed module 1 (bench, dial or phone camera) before module 2 is printed | U (test), C | Open |
| R7 | **Board registration and warp** (open Q5): no locator, the 13×13 board is bowed 4 mm | 3 | 3 | 9 | misplaced stones after a bumped board | v1: 16-point calibration + touch-down sensor (exist); add a simple board corner stop to M6 | C | Open |
| R8 | **Carriage-utility mechanism (the front Z head) has no part CAD** (motor mount, quill, cup buffer, opto) | 3 | 4 | 12 | second-largest design package; overhead clearance unknown (Q24) | step 3 of the release plan; ask Q24 (yes/no) now | C, U (Q24) | Planned |
| R9 | **Base completion has no part CAD** (controller bay, driver cooling, pump/valve mounts, wiring, ballast) | 3 | 3 | 9 | packaging risk only; depends on R5 and R2 | step 4 of the release plan, after R5 | C | Planned |
| R10 | **Build effort exceeds a week of evenings** (module 2 alone: ~20 printed parts, 4 glue steps, fixtures) | 3 | 3 | 9 | inexperienced builder (D47) | glue calendar (B-24) and doability pass in the final review FR; count build steps per module | C | Open |
| R11 | **Budget creep past 250 €** once modules 4–6 and the electronics are costed (BOM ≈ 254 € for what is costed) | 3 | 2 | 6 | D49: a guide, not a hard limit | re-sum at each module release; one cost line per release | C | Open |
| R12 | **Bundle wear at J1/J2** (wire helix, PU hose torsion over the J1 range) | 2 | 3 | 6 | `cable_v11` passes; real hose stiffness unknown | first module-1 bench test twists the real bundle 1000 cycles (firmware loop) | U, C | Open |
| R13 | **Order lead time**: it is unclear what has been ordered; MGN9, 6807, tubes and belts come from overseas shops | 3 | 3 | 9 | a 2–4 week wait stalls printing and testing | ask the user what has arrived (one line) | U | Open |
| R14 | **Dimension assumptions for bought parts** (inserts §5b, MGN9 hole ends §5e, pulley/shaft §5f, motor screw depth §4) | 3 | 2 | 6 | a misplaced hole means a reprint | each is asked of the builder, with the part that waits on it named | U | Open |
| R15 | **Stale open-questions file** (Q1 28BYJ-48, Q12 12 V brick, Q21 16 × 1 tubes, Q17 M6 pockets: all superseded) | 4 | 2 | 8 | a builder or reviewer reads the wrong design | clean up `90_open_questions.md` against the decisions | C | **Closed 2026-12-01:** one open table (owner, what waits, risk) and one closed table with the answering decision |
| R16 | **J2 belt is captive** (Q27, m2pre L21): replacing the 900 belt needs a partial teardown | 2 | 2 | 4 | the belt is rated for years at this load | after v1.0 (release plan) | — | Accepted |
| R17 | **PETG creep under preload** (glued bands, J1 pads B-19 stack stiffness) | 2 | 3 | 6 | covered by the spring-set design (D56) | B-19 recheck folded into the module 1 release; creep coupon stays optional | C | Open |
| R18 | **Collision safety relies on StallGuard** at low speed through 12:1 / 18:1 belts (sensitivity unproven) | 3 | 2 | 6 | a jammed arm keeps pushing | bench test in the firmware bring-up; soft limits + current cap as the fallback | C, U | Open |

## Order of work (top-down, the user's instruction 2026-12-01)
1. **R5** power architecture (cheap, unblocks R9 and R2's valve drive).
2. **R2** vacuum calculation and bench test procedure (the user can test while measuring the coupon).
3. **R1** firmware architecture and bring-up milestones.
4. **R15** open-questions cleanup.
5. **R4 / R13 / R14 / R8 (Q24)**: one consolidated, prioritised request to the user.
6. **R7, R10, R17**: folded into the module releases where they belong.
Then back to the release plan, step 2 (module 2 cut-down list).
