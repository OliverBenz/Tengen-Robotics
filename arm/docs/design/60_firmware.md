# Firmware and host software (workstream M7, risk R1)

Written 2026-12-01. Goal: the software half of the acceptance test (`docs/design/95_release_plan.md` A1–A7), built in
steps
that each run on hardware the user already has, so the firmware is never waiting for the last print.

## 1. Split: real time on the controller, planning on the host

| Part | Runs on | Language | Does |
|---|---|---|---|
| **Firmware** `firmware/` | RP2350 Pico 2 (D22); an RP2040 Pico works too (no planning on the chip) | C, Pico SDK, CMake | step pulses by PIO from a segment queue; TMC2209 setup over UART (current, microsteps, StallGuard); homing; soft limits; vacuum (pump, vent valve, sensor, grip threshold); touch-down opto; watchdog and safe stop; USB serial protocol |
| **Host** `host/goarm/` | laptop or a Raspberry Pi beside the board | Python 3 | kinematics and calibration (shares `hardware/lib/params/` and the `cycle_v11` profile maths); trajectory planning (modified trapezoid, J1/J2 torque caps, input shaping, keep-out D57, same-direction final approach B-15); per-point height map (D56); game interface (GTP to an engine, or a move list); prisoner count |

Why this split: the trajectory and calibration maths already exist and are tested in Python (`cycle_v11`, `j2_v4`).
The controller keeps only what must be hard real time or safety-critical. On the host side, a desktop debugger, plots
and unit tests come for free.

## 2. Protocol (USB CDC serial, line-based, versioned)
- Host → controller: `SEG <id> <dt_us> <n1> <n2> <nz>` (signed steps per joint over dt, queued; the PIO interpolates),
  `HOME <axis>`, `VAC ON|OFF|VENT`, `GRIP? <kPa>`, `CUR <axis> <mA>`, `STOP`, `STATUS`.
- Controller → host: `OK <id>`, `DONE <id>`, `ERR <code> <text>`, `EV STALL <axis>`, `EV TOUCH`, `EV GRIP <kPa>`,
  `STATUS ...`.
- The controller stops all motion if the queue runs dry mid-move, on any stall or limit, or after 250 ms without a
  host message while moving.

## 3. Pins (Pico 2, 26 GPIO; 19 used)
| Function | Pins |
|---|---|
| STEP/DIR J1, J2, Z | 6 (one PIO state machine per axis) |
| EN (shared, active low) | 1 |
| TMC2209 UART (one bus, addresses 0/1/2 by MS1/MS2) | 2 |
| DIAG (StallGuard) J1, J2, Z | 3 |
| Home switches J1, J2 (Z homes by StallGuard up, D46) | 2 |
| Touch-down opto | 1 |
| Pump MOSFET, vent valve MOSFET | 2 |
| Vacuum sensor (ADC) | 1 |
| Spare (status LED, E-stop input) | 1 |

## 4. Milestones (each ends with a test the user runs and reports)

| FW | Milestone | Needs (hardware) | Test / result | Closes |
|---|---|---|---|---|
| FW0 | **Bench bring-up:** Pico + 1 TMC2209 + 1 NEMA 17 on the lab PSU; UART config, PIO steps, jog from the host | Pico, driver, motor, PSU (no prints) | motor turns 10 000 steps and returns to a marked angle; current set by UART | R1 start |
| FW1 | **J1 on module 1:** homing to the switch + electrical index (B-12), soft limits, jog, StallGuard event | printed module 1 | 20 homings: index spread; repeatability to a dial/phone-camera mark (R6); stall stops the motor (R18); 1000-cycle bundle twist (R12) | R6, R12, R18 |
| FW2 | **Vacuum:** pump, vent valve, sensor, grip at 21 kPa (D60) | pump, valve, sensor, cups | the `vacuum_v1` §4 bench test, automated and logged | R2 |
| FW3 | **J1 + J2:** two-axis segments from the host planner, input shaping, keep-out | module 2 | draws a 19 × 19 grid with a pen tip; leg times vs `cycle_v11` | — |
| FW4 | **Z head:** Z homing by StallGuard, touch-down (refuse a descent when the beam already reads blocked: hose pull or misset trigger, review m34 R4), height map | module 4 | 100 touch-downs: no missed contact | — |
| FW5 | **Calibration:** 16-point fit (D56), board model | modules 1–4, board | A2 accuracy on all 361 points | A2 |
| FW6 | **Game:** pick/place loop from both trays, captures to bins, GTP bridge | everything | A1, A3–A7 | AT |

FW0 can start as soon as the controller board is known and needs nothing printed.

## 5. Firmware requirements collected from the decisions (single list)
The B-numbers are the buildability rules (D47, amended by D49) in `91_decisions.md`.

- Homing picks the electrical index after 10 homings; the switch is never moved by hand (B-12). No deliberate stall
  test (B-13).
- Same-direction final approach to every pick and place point (B-15).
- J2 soft limits are 20…162°, counted from the J2 home switch. Until the first calibration, J2 runs in 30…150° only
  (j2_v4 sec. 5, Z19).
- J2 homing runs at 20 % current and ≤ 20°/s (j2_v4 'J2 homing current').
- J1/J2 joint torque caps come from `cycle_v11` (belt protection).
- Keep-out: Z stays at the top of the stroke whenever the cup is over the base footprint + 15 mm (D57). Power-down
  moves off the base first.
- **Virtual back wall (D61):** J2 ≥ f(J1), from `hardware/system/back_wall.json` (`j2_min_by_j1`, in 5° steps; use the
  next step up; f = 15° up to J1 135°, and 56.5° at 160°). This applies to every target and to the sampled path of
  every move. The J1 soft limits are −50…160° (`params.J1['soft_deg']`); J1 is measured from +Y, clockwise
  (`params.l1_polar`).
- **Homing order (D61):** never J2 first.
  1. Z up (StallGuard).
  2. J1 to its switch. J1 runs toward −45°, so the arm only moves away from the back wall: f never falls from the hard
     stop + overtravel down (checked). **The J2 driver is enabled and holds J2 while J1 homes**, so the 'J2 constant'
     premise holds (review m2fix X5).
  3. J2 to its switch (at J1 −45°, L2 points front-left).
- **Park before power-off** at `params.J1['stow']` (J1 150°, J2 160°): folded, inside the wall.
- Grip is confirmed at 21 kPa before lifting (D60); vent to release.
- A per-point height map is built from every touch-down. The first visit of a point approaches slowly over ±14.7 mm
  (D56).
- Commissioning uses a firmware current limit, not StallGuard (D40 documents rule; module 1 manual).

## 6. Repo and tests
- `firmware/` (CMake, Pico SDK pinned to a release), `host/goarm/` (Python package), `host/tests/` (unit tests run by
  `tests/run_tests.py`: kinematics round trips, planner vs `cycle_v11` leg times, protocol encode/decode).
- A host-side simulator of the controller (same protocol, no hardware), so the planner and the game loop are tested
  before any print.
