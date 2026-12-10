# Calculations

The engineering calculations behind the design: loads, bearings, belts, springs, speed, accuracy, power, vacuum. Each
one is a Python script (standard library only) that prints its report and writes it to `results/<name>.md`. Every check
and key number also goes into `results/<name>.json` for the tests. Never edit a report by hand: change the inputs and
run the script again.

```sh
cd arm
python3 tools/run_physics.py                    # all of them (the tests do this first)
python3 tools/run_physics.py --only j1_v4,j2_v4 # a few, while iterating
python3 analysis/j1_v4.py                       # one, printing its report
```

## How a calculation is built

The current calculations (`PHYSICS_CURRENT` in `tests/config.py`) share one layout:

1. **Module docstring:** what is calculated, from which decisions and reviews, and what the report contains.
2. **Inputs** as upper-case constants, each with its source or the review finding that set it. Dimensions of bought
   parts and fits come from `hardware/lib/params/`, never typed in again.
3. **Geometry for the CAD** where the module owns one: a `GEO` dictionary that the CAD scripts read
   (`G4 = j1_v4.GEO`). It is built on import; where a mutation test changes its inputs, by a function the test can
   call again (`geo()`, or `stack()` in j2_v4). Importing a module computes these values and nothing else: no output,
   no files (`tests/test_physics.py` checks it).
4. **Functions** for the models (one physical effect each, with a docstring naming the formula and its source).
5. **`main()`** runs the checks through a `verify.Ledger` (`check(...)` records value, limit and reference), prints and
   writes the report, and returns True when every check passed (cycle_v11 returns its results with an `ok` key). `if
   __name__ == "__main__"` calls it and exits 1 on a failed check.

The mutation tests (`MUTATIONS` in `tests/config.py`) import a module, break one input and call `main()`; the named
check must then fail. So a new check needs a mutation, and an input that a check depends on must stay a module
constant.

The older scripts (v1-v3: `j1_module`, `l1_module`, `j1_v3`, `joint_loads`, `belt_te`, `arm_v1`) are kept as the record
of earlier decisions; `arm_v1` is still the source of the arm masses.

| File | Purpose |
|---|---|
| `materials.py` | Material, bearing, fastener and motor data, plus PETG allowables (shared) |
| `arm_model.py` | Lumped mass model of the C1 arm (shared). **Update it with real weights after printing** |
| `drivetrain.py` | GT2 stages: pulley PDs, centre distances for **stock closed belt lengths**, teeth in mesh, belt loads, resolution. Writes `results/drivetrain.md` |
| `j1_module.py` | Module 1: GT2 printed-pulley walls, disc-spring preload (Almen–László), axial stack-up, bolt/insert engagement, cantilevered axle + plate clamp, motor hanger, plate bolts, clamp lugs, dogs, cable bore. Writes `results/j1_module.md` |
| `belt_te.py` | Belt transmission error from pulley eccentricity: two-strand kinematic model (driver or driven eccentric), compared with the e/R bound |
| `l1_module.py` | Module 2 + whole arm: masses/inertia, joint torques and motors, L1 spars (bending, in-plane, torsion with bulkheads), J2 preload, torque joints (dowels), drive stiffness, mode frequencies, settling, belt resonances, **accuracy budget**. Writes `results/l1_module.md` |
| `j1_v3.py` | Module 1 v3.3 (D41): rotor joint under permanent preload, dowels and bolt heads, preload pockets (plunger, 6 springs, M6 flat point, spring tolerance cases, setting by contact → flat → φ/4), settling sum of the loop, printed housing span + floating bonded 6808, J1 housing studs (friction clamp, squaring by tramming with a one-pass table, tilt variation), hard stops (pad stiffness, hand swing), hanger tension retention, cable twist. Writes `results/j1_v3.md` |
| `j1_v4.py` | **Module 1 v4 J1 joint (D50):** loads on a spring-preloaded 6807 pair on an Al tube spindle (gravity, belt hub, misuse), static safety, PETG seat pressures, coil-spring preload (D54) with tolerance and settling, bonded pulley/L1 hub vs stall, tube stress, tilt stiffness → cup height, v3.3 → v4 removals. Writes `results/j1_v4.md` |
| `cable_v11.py` | **Cables and hose through J1/J2 (D52):** axial twist bundle: build-up and fit, hose shear, wire helix strain and shortening, twist torque vs caps, static bends at the ties, conductor current/drop, J2 free-length requirement. Writes `results/cable_v11.md` |
| `j2_v4.py` | **Module 2 v4 J2 joint (D53):** inverted J1 pattern (stationary tube, printed rotor with seats + 100T + L2 sockets): Z stack with the bundle, bearings, coil-spring preload (D54), bonds, J2 planner cap and belt tension/pluck frequencies, tensioner travel, J2 limits and stop overtravel, tilt, Monte Carlo link-length calibration, mass. Writes `results/j2_v4.md` |
| `vacuum_v1.py` | **Vacuum pick/place (D60, risk R2):** tip accelerations of the real legs, hold force at the grip threshold vs SF × (vertical + lateral/µ), cup seal on the stone dome, steady margin, vent release time, bench-test procedure. Writes `results/vacuum_v1.md` |
| `power_v1.py` | **Power architecture and budget (D59, risk R5):** 24 V brick, 12 V and 5 V bucks, worst-instant load, driver supply incl. braking pump-up, buck loads, valve/pump voltages. Writes `results/power_v1.md` |
| `cycle_v11.py` | **v1.1 cycle time (D45/D46):** full 2-link inverse dynamics with datasheet torque–speed curves (phasor R/L/K model), SF 1.5 at every instant, +15 % mass, modified-trapezoid legs over the user's grid from both trays, Z/XY blending, vacuum timing, Z-drive options, lever table, J1 stage-2 belt load. Writes `results/cycle_v11.md` |
| `arm_v1.py` | **v1.0 integration (D42/D43):** reads `hardware/integration_v1/mass_props.json` (CAD masses), compares with `arm_model.py`, re-runs `j1_v3` and `l1_module` with the CAD masses into `results/*_cadmass.md`, tipping/clamp force over the workspace, coupled modes with base/clamp/table compliance (3-DOF), Z head force/speed/time per stone. Writes `results/arm_v1.md` |
| `print_tolerances.py` | 3D-printing tolerances (inputs from `hardware/lib/params/`): critical fits (printed range × ISO tolerance), Z alignment of belt planes, plate warp → axis tilt, fit-coupon procedure. Writes `results/print_tolerances.md` |
| `j1deck_v1.py` | Module 1 v4.2: the J1 drive deck at part level (open question 28, lesson E26); its `GEO` feeds the base CAD |
| `l1drive_v1.py` | Module 2: the J2 drive on the L1 tail at part level (j2_v4 sec. 4); its `GEO` feeds the elbow CAD |
| `zhead_v1.py` | Module 4: the Z head at part level (D46); its `GEO` feeds the head CAD |
| `coupon_fit.py` | Fit coupon plate 1: derives `params.DELTA` from the caliper readings (D66) |
| `verify.py` | The `Ledger` every calculation writes its checks and key values to (`results/<script>.json`, read by the tests) |
| `joint_loads.py` | J2 and J1 loads: gravity, dynamics, hand push, stall torque. Checks printed sockets, hub bending, thrust seats, spar bending, bolt clamping, sag and base tipping. Writes `results/joint_loads.md` |

## Conventions

- SI units inside the scripts; reports use mm, MPa and N·m.
- **Utilisation** = value / allowable: OK < 0.5, watch 0.5–1, FAIL ≥ 1.
- PETG allowables (the highest stress allowed) are deliberately conservative, because of the printed part, creep and
  layer adhesion: sustained 5 MPa (XY) / 3 MPa (across layers), short-term 15 / 8 MPa.
- Load cases:
  - **LC1** static gravity (permanent)
  - **LC2** 2 × static (touch-down and vibration)
  - **LC3** static plus a **20 N hand push** on the head (misuse)
  - **Stall:** NEMA 17 holding torque through the belt reduction

## Results log

| Date | Script | Question | Answer (short) |
|---|---|---|---|
| 2026-11-24 | `joint_loads.py` | Is the spar weight too much for the printed middle joint (J2)? | **No.** Worst J2 utilisation is 0.17 (stall torque on bolt holes); gravity stresses are 1–4 % of the long-term allowable. **Real risks found:** bolt clamping creep (snug bolts load PETG at 25–52 MPa) and **base tipping** from a 20 N push. See `docs/design/22_physics_findings.md` |
| 2026-11-24 | `drivetrain.py` | Belt lengths and centre distances for J1 18:1 / J2 12:1 | (First version, superseded by 30T drivers: J1 240 + 310, J2 202 + 852 mm.) **Stall at full current overloads the belt about 5×**, so run the TMC2209 at about 40–50 % current plus StallGuard |
| 2026-11-24 | `j1_module.py` | Full module 1 sizing | 20T/24T printed drivers rejected → **30T**; preload stack 2 par × 2 ser (646 N, 531 N after settling); worst-case hub gap 0.5 mm; cantilevered M8 axle 42 MPa, plate clamp SF 5.3; all PETG stresses below the creep limit |
| 2026-11-24 | `l1_module.py`, `belt_te.py` | Module 2 sizing + whole-arm accuracy | L1/J2 OK with 2 bulkheads; modes about 10–12 Hz (input shaping); random error ±0.34 mm RSS. **Module 1 v2 defects found:** dog clearance (±4.4 mm after a slip) and pulley centring → rigid rotor with dowels (D32). Eccentricity TE is 2.5–16× below the e/R bound (two-strand model). J1 preload requirement now 476 N → 8 spring pockets |
| 2026-11-24 | **Independent review** | Full check of all scripts | Arithmetic clean; 9 Major / 14 Minor findings on models and missing terms, all addressed in `l1_module.py` rev 2 (D35). See `REVIEW_2026-11-24.md` |
| 2026-11-24 | `print_tolerances.py` | Did the design account for printing tolerances? | Only partly: 5 of 9 critical fits can't be guaranteed untuned → coupon tuning + crush ribs; plate warp tilts J1 (±1–4 mm tip height) → separate J1 bearing housing on 3 adjusters (D36); belt planes OK (±0.45 mm worst case) |
| 2026-11-24 | `print_tolerances.py` (now reads `hardware/lib/params/`) | Are the crush-rib seats and the re-centred 608 seat in their windows? | Rib seats 0.12–0.28 mm interference over the full scatter band → OK untuned (assumed window 0.05–0.35, coupon confirms). 608 plain seat CAD 22.05 → 22.12 (was predicted −0.10 mm) |
| 2026-11-24 | `j1_v3.py` | Module 1 v3 sizing | **D35 rotor joint fails** (4 × M3 inserts at 3.3 MPa sustained shear) → **6808 journal + 6 × M4 long inserts** (1.1 MPa); housing studs 210 N clamp (4× static lift); stops need rubber bumpers (bare 59 MPa on dowels → 11 MPa); v2 hanger creep loses 43 % belt tension → closed box (94 % kept); cable ≥ 383 mm free |
| 2026-11-24 | `j1_v3.py` (v3.1) | Answers to review R1–R20 | M4 cone point + Ø6 plunger + 6 springs (R1–R3); settling 0.23 mm worst → 663 N ≥ 594 N (R4); 2 × DIN 125 → 3.3 MPa (R5); close stud holes, stall 37 N per stud (R6); clamp flat − 45° = 217 N (R7); 10 mm pads, ≤ 48 % strain incl. hand swing (R8, R16); steel column (R11); hanger keeps 69–86 % vs 51 % needed (R10) |
| 2026-11-24 | `j1_v3.py` (v3.2) | Answers to verification review V1–V26 | Housing carries the preload (column removed, V1/V2); 9 pockets, M6 flat point, set 1073 N → 788 N nominal / 644 N worst after 201 µm settling vs 594 N (V4, V10); journal always slides → epoxy bond (V5); friction clamp 11.3 N·m vs 6.5 N·m stall (V6); pads on contact planes, ≤ 47 % strain (V8); hanger C2 criterion 67 % vs 69–86 % (V9); tram table (V3) |
| 2026-11-25 | `j1_v3.py` (v3.3) | Answers to verification review W1–W19 | 6808 in a plain slide bore, band sanded to fit and bonded (no press); lapped Z 84 face (unlapped worst 537 N FAIL); two-pass setting 1015 → 1070 N, worst 627 N / 874 N after the 48 h re-set (need 594); stations 10/165/285° (v3.2's 70° stud was off the plate), thumb-wheels, keys 26 N·m; tram with a dial gauge on the board (general solver, 2 passes); pad core pins (buckling 0.38 → 0.72); axle pull jack 2.5 MPa; R13 ±0.10 mm with the real triangle | `results/j1_v3.md`, D41 |
| 2026-11-25 | `arm_v1.py` + `hardware/integration_v1/build_arm_v1.py` | Does the whole machine work together (v1.0)? | Arm +7 % (I_L1 +26 %); **J1 preload requirement 594 → 636 N, worst springs before the 48 h re-set 627 N → FAIL (v3.4)**; machine stands unclamped in every pose, clamps need 57 N; folding table −7 % on the lowest mode; Z head bipolar 28BYJ + counter-spring ≈ 5.3 s/stone. Findings I1–I11 in `docs/design/50_integration_v1.md` |
| 2026-11-25 | `cycle_v11.py` | Can it place a stone in ≈ 3 s, and which Z drive (D45)? | 12 V → 24 V is the big lever (2.80 → 1.99 s); ratios and Z-motor speed barely matter once Z blends with XY; NEMA 17 pancake on GT2 for Z; trays to (±290, 120); J1 stage 2 at 9 mm with a 1.5 N·m cap → **1.95 s mean / 2.82 s worst per stone** (D46) |
| 2026-11-25 | `cycle_v11.py` §5b | ≤ 2 s per stone (D48)? | The J1 belt cap, not the supply, limits: 24 V without the cap (J1 stage 2 ≥ 80 N) → **1.76 s mean / 2.76 s worst**; 36 V 1.60, 48 V 1.48 (needs other drivers) |
| 2026-11-25 | `j1_v4.py` | Can a plain 6807 pair on a bought tube replace the v3.3 J1? | Yes: static safety ≥ 5.7, preload 134–172 N self-setting (≥ 94 N under load), bonds 9× stall, tilt → cup height ≤ 1 mm (absorbed by touch-down); removes 54 springs, lapping, re-sets, levelling (D50) |
| 2026-11-25 | `cable_v11.py` | How do cables and the hose cross J1/J2 (review Y2/Y3)? | Axial twist bundle: J1 ±115° over 90 mm → hose shear 6.7 %, strand strain 0.008 %, 0.03 N·m; no clock spring, no drum, no slip ring. J2 needs ≥ 55 mm free length (D52) |
| 2026-11-25 | `j2_v4.py` | How is J2 built on the J1 v4 parts, tensioned and limited (review Y6/Y7)? | Tube stationary in L1, one printed rotor (2 × 6807 seats + 100T + L2 sockets): L2 stays at Z 184–200; 68 mm twist length; J2 cap 1.0 N·m (+5 ms); pluck 62/416 Hz; stops 15/163° with 0.91° overtravel; 9-point calibration 0.61 mm (D53) |
| 2026-11-25 | `j1_v4.py` + `j2_v4.py` (v4.1, D54) | Review v11 (Z1–Z20): preload, ring fits, tensioners, stops, calibration | 6 coil springs per joint, corner stacks J1 72–170 N / J2 80–158 N; J1 outer rings fixed, J2 inner rings compound; spring tensioners (pluck J1 311/340 Hz, J2 62/431 Hz); caps 2.0/0.85 N·m → 1.82 s; J1 stage 1 9 mm; stop posts 0.57°; calibration 16 points 0.71 mm (95 %). ALL CHECKS OK. |
| 2026-11-25 | `j1_v4.py` + `j2_v4.py` (v4.2, D56) | Builder review v42 (B-1…B-24): can J1/J2 be built from commodity parts without irreversible traps? | Yes: printed J1 rotor on any Al 25 × 2 tube, glued rings + one sand-to-fit floating ring per joint; J1 10 springs 132–271 N, 59 N left (29 N with the stainless substitute); nut 1.8 N·m; tension set by spring length ±6.7 %; tilt J1 4.4, J2 vs J1 13.9 mrad; no cure clamp, no press, no retaining compound |
| 2026-11-25 | `j1_v4.py` + `j2_v4.py` + `cycle_v11.py` (D54 after review v41) | Review P1–P15: tensioner play, ring friction, mixed ring load, pusher stress, calibration margin | MGN9 rails under every tensioner slide; J1 8 springs (95–227 N, ≥ 31 N after friction), J1 lower inner ring bonded; pushers 6 mm (≤ 3.2 MPa); caps 1.8 / 0.72 N·m with ±10 % setting → 1.86 s; homing to the electrical index; calibration 0.70 mm (worst of 3 × 1000). ALL CHECKS OK. |
| 2026-11-25 | `j1_v4.py` + `j2_v4.py` (v42b) | Scoped review S1–S16: can the nut be set, are acceptance and fixtures real, are all loop parts stressed? | Spring cassette (1.5 turns engaged), force acceptance ≥ 1644 g, one fork per belt (8.6 %), plate rim 2.5 (3.1 MPa), V-block fixture + J2 spacing 36 → parallelism 16.1 / 16.7 mrad; J1 57 N left (substitute 27 N), J2 42 N (23 N) |
| 2026-11-25 | `j1_v4.py` + `j2_v4.py` (v42c) | Scoped review R1–R12: are the tilt limits derived, can the cassette be built? | Height/XY limits derived (per-point height map: XY 0.126 ≤ 0.15 mm, drift 2.6 ≤ 3 mm, Z stop 2.9 ≤ 10 mm); J2 spacing back to 30; cassette M3 × 16 + square nuts + clips, ≥ 1.2 turns at the worst corner; acceptance ≥ 1695 g incl. length stop; tube 25 × 1.5 26.6 MPa |
| 2026-11-25 | `zhead_v1.py` (system V2) | Does the D46 Z head fit and work at part level? | Pancake above the L2 spar block (21.7 mm clear), pulley Z 246, idler Z 116, open belt 332 mm, carriage stays on the 150 mm rail (16 mm spare), head 32 mm over board stones, 61 g moving, plate 0.8 MPa at a 20 N push; power-off drop 0.06 J onto a bumper (no detent data) |
| 2026-11-26 | `l1drive_v1.py` (system review S2-5..S2-7) | Does the J2 drive on the L1 tail hold together at part level? | Intermediate on a rotating Ø8 × 40 dowel in two 608s straddling both belts (reactions 35 / 2 N, seats 0.23 MPa, pin 8 MPa); stage-2 band 22 mm over the sled carriage (≤ 25); M2 on a 100 mm rail offset to y −20 (2.0 mm past the 608 boss, yaw 0.8 N·m); jack screws pulled into DIN 562 nuts in bosses (2.0 mm walls) with DIN 9021 washers under the heads; L1 spars lowered to Z 143.5 |
| 2026-11-26 | `j1deck_v1.py` (open question #28, E26) | Does the J1 drive deck with live spring tensioners on MGN9 rails fit the base stack? | Yes: the 90T/30T pair is glued on a rotating Ø8 × 60 pin in two 608s straddling both belts; the cage (arm + wall beside the 90T flange, bolted foot) hangs from an MGN9C. ONE 100 mm rail at y 38 carries the cage and the motor hanger. Stage 1 runs at Z 16–26 (9 mm belt), and the motor top sits 4.5 mm under the plate top. Pin 40 MPa, worst carriage pitch 2.66 / 2.99 N·m (the hanger couple), pin tilt 2.7 / 4.4 mrad. DIN 464 thumb-screw pulls above the plate, the deck ends at u 185 |
| 2026-11-26 | `j1deck_v1.py` after review j1deck D1–D14 | Fixes | Ø8 h6 shaft (no press), 1.0 mm axial float (0.3 at the short corner), 11.5 mm stage-1 band, motor over the pilot (top 87.7), M4 × 55 knob screws at Z 96.2, two MGN9H on one 150 mm rail (combined 0.32 / 0.51), shaft σ 20 MPa (sign fixed), tilt 2.53 mrad with all terms |
| 2026-11-26 | `j1deck_v1.py` after the scoped re-review D15–D21 | Fixes | g6 shaft, M4 threaded-rod pulls with captive-nut knobs (Z 97.0), arm step at y ≥ 22 (2.2 mm to the stage-2 strand), annular Ø16 shoulders, inputs for stage-1/motor/jack heights (float 1.1 / 0.4 at the short corner, motor top 88.2), chains 8.0 mm at the long-spring corner |
| 2026-12-01 | `power_v1.py` | Which supply and rails (R5)? | One 24 V 5 A brick: worst instant 2.8 A; 12 V buck for the pump, 5 V buck for logic + valve; 1000 µF per driver keeps braking pump-up ≤ 26.9 V (470 µF: 28.7 V > 28 V) (D59) |
| 2026-12-01 | `vacuum_v1.py` | Does the cup hold a stone through the moves (R2)? | Tip accel 22 m/s²: a Yunzi needs 1.02 N; the old 6.5 kPa grip threshold gave 0.33 N. Bellows cup Ø10 + grip confirmed at 21 kPa: 1.06 N; +55 ms per pick → 1.91 s per stone (D60). Bench test pending |
| 2026-12-08 | `coupon_fit.py` | What corrections do the coupon readings give (D66)? | Plain holes print as assumed (DELTA 0); bosses 0.07 small (boss +0.07); bond ribs ~0.1 mm/side short (rib −0.30, rib_boss +0.02, both short of full so never a press). Predicted: bore tips +0.13, band tips −0.17, sand band 35.11, sand bore 46.88 |
