# Decision log

This log records every settled design decision, in the order it was made. Each entry has an ID (D1, D2, …), a date,
the decision and its source or reason. Decisions are never deleted: a superseded decision stays in the log, struck
through or marked with the decision that replaced it.

D1–D38 are short and fit in the table below. Later decisions (D39 onwards) have their own sections, listed in the
second table. Codes in brackets point to where a choice came from: review findings (for example "W4" or "m2pre L15",
recorded in `docs/reviews/`), lessons (`92_lessons_learned.md`), open questions (Q, `90_open_questions.md`) and risks
(R, `96_risk_register.md`).

| ID | Date | Decision | Source / reason |
|---|---|---|---|
| D1 | 2026-11-24 | The robot is a **SCARA** that picks and places Go stones on 19×19, 13×13 and 9×9 boards, with the stone supply beside the board (trays, see D13) | Requirement |
| D2 | 2026-11-24 | All printed parts are **PETG** on a **Bambu Lab A1**, fitting 256³ (working limit 240 × 240), with generous clearances | Requirement |
| D3 | 2026-11-24 | ~~Use parts already in stock first; order only what is unavoidable~~ → **Revised:** reuse parts in stock where they fit well; **ordering better parts is fine** | Requirement |
| D4 | 2026-11-24 | Z axis: **front Z preferred** (fixed arm plane); **base Z acceptable** for the first version | Requirement; **resolved by D20 (front Z)** |
| D5 | 2026-11-24 | **No wrist rotation (J3/φ)**, because stones are round. The axes are J1, J2 and Z, plus the effector | Derived; saves a motor and complexity |
| D6 | 2026-11-24 | Board geometry is handled by **corner calibration in software**. The mechanics only need to cover the envelope in 10_constraints | Derived; makes the robot tolerant of board variation |
| D7 | 2026-11-24 | Design documents live in `docs/design/` (Markdown) and are the source of truth; CAD lives in `hardware/` | Project rule |
| D8 | 2026-11-24 | Outside material is used **only as loose guidelines and idea sources, never as exact references.** No copied dimensions, geometry, mechanisms or layouts. Ideas are re-derived and logged in 03_ideas. All designs are original, for open source | Project rule |
| D9 | 2026-11-24 | **No product-specific mechanisms** from commercial Go robots are followed: no cord lift, no magnet guide tube, no staging disc, no clip-in board docking. General Go and engineering facts are fine | Project rule; avoids legal ties |
| D10 | 2026-11-24 | **The pickup is a vacuum suction cup** with a small pump and valve. The pump sits in the base and the hose runs through hollow J1/J2 | A pump and valve were already in stock; picking from the top suits stones that touch |
| D11 | 2026-11-24 | **Reopened, relaxed by D19, resolved by D20:** Z is driven by **1× 28BYJ-48** (4 in stock). That implies a **front Z**, because the motor is too weak to lift the arm. The 3 NEMA 17s drive J1 and J2, leaving 1 spare | One small motor is enough for Z. Reopened because the throughput target (D15/F4) makes the 28BYJ-48 likely too slow; D19 relaxes speed for v1, so a 28BYJ-48 Z head is acceptable for v1 if it is a swappable module |
| D12 | 2026-11-24 | **The robot sits opposite the human player**, centred on the near board edge. The arm never enters the human's side; it stows folded over its base | Requirement: never interfere with the human; keep their movement path open |
| D13 | 2026-11-24 | **Printed stone trays instead of bowls.** The player pours loose stones in, and the tray presents stones for picking. The trays sit left and right of the base (one per colour, D16) | Requirement: usability first; the player never handles single stones |
| D14 | 2026-11-24 | Working arm geometry: **L1 = L2 ≈ 300 mm**, J1 ±120°, J2 0…+165° on one elbow side, arm plane about 100–110 mm above the table, Z stroke target 100 mm | Derived in 12_constraints_workspace; revisit with the base design |
| D15 | 2026-11-24 | **The robot's capabilities:** play the opponent's moves, remove captures of either colour (who removes them is a game setting), set up puzzles (both colours), and clear the board at the end of the game (**clearing deferred: v1 has the human clear**, D19). The human only places their own stones | User requirement; see 04_functional_requirements |
| D16 | 2026-11-24 | ~~Two supply trays with return inlets; captures go back to the trays~~ → **superseded by D18** | — |
| D17 | 2026-11-24 | **The microcontroller is not fixed yet.** Proper low-level engineering is wanted (custom firmware is welcome). A lab supply is used for bring-up | Requirement; options in 13_constraints_electronics |
| D18 | 2026-11-24 | **Tray and bin modules, left and right.** Each module is a **supply tray with a funnel** (the player pours stones in; the robot picks at one point; no return inlet), plus a **clip-on prisoner bin** on the side towards the human. The robot drops captures (and later cleared stones) into the bin of that colour. Colour per side is **not fixed** (set in software). The bins are **optional**: without them the software just counts prisoners. The human empties the bins back into the funnels between games | User instruction |
| D19 | 2026-11-24 | **Speed policy:** design J1/J2 for a **≤ 3 s per stone** cycle, but accept a slower v1 (≤ 6–8 s). The Z/pickup head is a **swappable module** so it can be upgraded later. Board clearing (F4) is deferred, and the human clears for now | Requirement: plan for speed, accept a slower first version; the player clears the board for now |
| D20 | 2026-11-24 | **Architecture C1 adopted** (20_concepts): 2R SCARA, fixed arm plane at about 110 mm, **front Z head** (swappable module), **J2 motor on L1 behind J1** as a counterweight, 2-stage GT2 drives (J1 about 18:1, J2 about 12:1), hollow joints made of a preloaded thrust-bearing pair plus a radial bearing, pump and valve in the base. C2 (base Z on 10 mm rods) is the fallback | Engineering decision; calculations in 20_concepts §7 |
| D21 | 2026-11-24 | **Link spars: 2 × Al tube 16 × 1 mm per link** (4 × 400 mm), clamped in printed joint housings | Half the arm mass of the steel rods and stiffer (20_concepts §2) |
| D22 | 2026-11-24 | **Electronics v1:** **RP2350 (Pico 2)** with custom firmware (PIO step generation); **TMC2209** for J1/J2 (UART config, StallGuard); 28BYJ-48 **unipolar through ULN2003** from GPIO; MOSFETs for the pump and valve; analog vacuum sensor; **12 V 5 A PSU** plus a 5 V buck. A lab supply is for bring-up, and the CNC shield, A4988 and UNO are only a bring-up rig | Engineering decision: low-level engineering wish (D17), cost (D24), safety (I14) |
| D23 | 2026-11-24 | **Trays:** prototype the passive chute **T1** first, with the pocket wheel **T2** (spare 28BYJ-48s) as the fallback. **Prisoner bins hold a full colour set** (about 180). Modules attach to the base with a printed arm (fixed pick positions) | Engineering decision; closes open questions 4, 18 and 22 |
| D24 | 2026-11-24 | **Budget: target ≤ 100 €, cap 150 € per unit** (excluding printer, tools and the bench supply). Estimate about 125 € (v1, incl. D27 items), about 136 € with all options | Requirement (14_budget_bom) |
| D25 | 2026-11-24 | **Roles:** the design engineer takes the technical decisions and logs them here; the builder prints, sources, assembles and tests, and reports measurements and results | Project rule |
| D26 | 2026-11-24 | **Layout v1 (21_layout):** d = 95 mm; **J1 range −50° … +160° (asymmetric), fixed elbow sign +1**; J2 up to 165°; base footprint 230 × 240 (one-piece shell); tray modules at X ±255…±405. All 746 targets are reachable and collision-free in the checked pose | FreeCAD layout script checks (hardware/layout/build_layout.py) |
| D27 | 2026-11-24 | **Joint design rules from physics:** (1) load-carrying bolted joints use **metal compression limiters** or heat-set inserts with a metal clamp path; (2) **thrust-pair preload set by disc springs** (J2 ≥ 150 N, J1 ≥ 400 N); (3) **the base is anchored to the table** with 2 clamp lugs (C-clamps), plus about 1–1.5 kg ballast; (4) Al 16 × 1 spars confirmed (steel rods are strong enough but heavier) | analysis/joint_loads.py → docs/design/22_physics_findings.md |
| D28 | 2026-11-24 | **Budget revised: cap 200 € per unit**, and cost is no longer a primary driver. Choose the better engineering option when the extra cost is moderate | Requirement: 200 € is the working budget, not a ceiling to stay under. The headroom (171 € used, D39) is spent wherever it buys robustness or usability; engineering choices are not trimmed for cost below the cap |
| D29 | 2026-11-24 | **J1 + base design v1** (30_j1_base_design): top plate as the main structure with the thrust pair + 6807; 120T pulley with drive dogs and spring-preloaded M3 bolts; intermediate compound on 2 × 608 in a C-bracket; motor shaft-down; bolt-on clamp lugs; 9 plate bolts with brass sleeves. **Closed GT2-6 belts: J1 202 + 300 mm, J2 180 + 800 mm** (analysis/drivetrain.py) | Engineering decision; model checks are clean |
| D30 | 2026-11-24 | **Module 1 design v2 ("drive deck")** supersedes the D29 drivetrain details: printed intermediate drivers are **30T** (the bore must pass the Ø12 bearing spacer); J1 = 20→90 × 30→120 (belts **240 + 310 mm**), J2 = 20→72 × 30→100 (belts **202 + 852 mm**). Intermediate axle = **cantilevered M8 rod (90 mm) clamped in the top plate**, motor in a **hanger under the plate**, both tensioned **from above**. Preload = 3 × M3 × 18 with **2 par × 2 ser DIN 2093 6 × 3.2 × 0.3** per bolt on DIN 9021 washers (646 N). **Radial ramp home cam** (trigger about −44.5°). J1 output hub with **L1 interface: 6 × M4 on PCD 80 + Ø40 pilot, at Z 112**. 6807 inserted from the top (lower lip only) | analysis/j1_module.py, hardware/1_base/check_report.txt (all checks pass, incl. insertion paths) |
| D31 | 2026-11-24 | ~~**Documentation:** each module gets a LaTeX build manual~~ → **superseded by D71:** generated HTML build guides (`docs/guides/`) | Requirement |
| D32 | 2026-11-24 | **Zero-backlash joints ("rigid rotor"), retrofit to J1 (module 1 v3) and used for J2:** the pulley and spigot are one printed part; the top flange is joined by 3 × Ø4 steel dowels (pressed into drilled holes) plus bolts; there are no clearance dogs. The bearing preload comes from disc-spring pockets in the top flange, set by M3 grub screws (J1: 8 pockets → 861 N; J2: 4 → 431 N). Every printed-to-printed torque interface gets steel dowels (J1 hub ↔ L1: 2 × Ø4) | analysis/l1_module.py: the v2 dog clearance gives ±4.4 mm after a slip; v2 pulley centring gives eccentricity up to 0.15 mm |
| D33 | 2026-11-24 | **Module 2 concept:** spars at y ±30 above the belt plane with 2 bulkheads and M3 cross bolts in the sockets; J2 drivetrain on the L1 tail (M2 at x −112.7, intermediate at −60.3); cables under the belt plane; L2 starts at Z 164 | docs/design/40_l1_j2_design.md |
| D34 | 2026-11-24 | **Accuracy strategy:** random errors of ±0.34 mm RSS are accepted. Systematic errors (pulley eccentricity, link sag/tilt) are kept small by design and removed by an angle-error calibration table per joint plus board-corner calibration. Firmware uses S-curve moves and input shaping at the measured mode frequencies | analysis/l1_module.py §6–7, analysis/belt_te.py |
| D35 | 2026-11-24 | **Independent physics review accepted** (docs/reviews/REVIEW_2026-11-24.md, 26/27 findings): **J2 radial bearing → 6807**; rotor joints with **3 × Ø3 dowels at r 13**; preload with **4-series spring pockets** (J1 8, J2 4; back off 0.15 mm; re-set after 48 h); **J1 stage-2 pretension 30 N**; epoxy-bonded spars + shear plate; homing via switch + motor electrical index; hard end stops; cable twist length ≥ 300/250 mm; accuracy mitigations M1–M4 are requirements (incl. a **9 mm belt on J2 stage 2**); pulley run-out ≤ 0.05 mm (target 0.03), dial-gauge QA | analysis/l1_module.py rev 2 |
| D36 | 2026-11-24 | **Printing-tolerance rules:** critical fits are coupon-tuned (fit coupon designed with module 1 v3); bearing seats with crush ribs; journals sized to the bearing; **J1 bearing seats move into a separate small J1 bearing housing, squared to the table on 3 adjustable points** (plate warp would tilt the J1 axis by up to 6.7 mrad → ±4 mm tip height); dowel holes match-drilled; teardrop horizontal holes; elephant-foot compensation | analysis/print_tolerances.py |
| D37 | 2026-11-24 | **Single parameter source + fit coupon:** all fit values, purchased-part dimensions, printer capability and crush-rib geometry live in `hardware/lib/params/` (CAD, physics and BOM import it; coupon results go into `DELTA` per feature class). **Crush-rib bearing seats:** semicircular ribs r 1.0, 0.45 mm proud, 12 ribs for the 6807 and 8 for the 608, default tip interference 0.20 mm (printed), bore between ribs +0.70 mm clearance, 0.6 mm lead-in. **608 plain seat CAD 22.05 → 22.12** (22.05 predicted −0.10 mm, too tight). The fit coupon (`hardware/test_print/`, 2 plates, 25 specimens) is the first print; no functional part is printed before it is measured | analysis/print_tolerances.py (rib seats 0.12–0.28 mm interference over the full scatter band, plain seats out of window); hardware/test_print/check_report.txt |
| D38 | 2026-11-24 | **Module 1 v3 J1 design** (supersedes the J1 parts of D30/D32/D35): radial bearing **6808** (Ø40 journal = 51108 bore, so the thrust shaft washers centre on the journal); rotor = integral 120T pulley + Ø40 spigot; top flange joined by **3 × Ø3 dowels + 6 × M4 × 20 into M4 standard-length inserts on r 14.5**; **8 spring pockets at r 25 with M3 × 12 cone-point set screws** on the top spring's inner edge; **separate J1 bearing housing** (crush-ribbed 6808 seat, both thrust recesses) on **3 levelling studs at r 58** (lower nut sets height, 2 × DIN 2093 8 × 4.2 × 0.4 under the top nut clamp); **hard stops −60/+170° with Ø10 × 5 rubber bumpers** (dog on the pulley, block under the housing); **closed-box motor hanger**; cable free length ≥ 383 mm (helix in the base). J2 keeps the 6807 | analysis/j1_v3.py: D35 joint fails (M3 insert knurl shear 3.3 MPa vs 1.8 sustained); bare stops overload the dowels (59 MPa); v2 hanger creep loses 43 % of stage-1 tension |


Later decisions (D39 onwards) have their own sections below:

| ID | Decision |
|---|---|
| [D39](#d39--module-1-v31-answers-to-the-v3-review-2026-11-24) | Module 1 v3.1: answers to the v3 review |
| [D40](#d40--module-1-v32-answers-to-the-v31-verification-review-2026-11-24) | Module 1 v3.2: answers to the v3.1 verification review |
| [D41](#d41--module-1-v33-answers-to-the-v32-verification-review-2026-11-25) | Module 1 v3.3: answers to the v3.2 verification review |
| [D42](#d42--integration-first-full-mechanism-v10-before-base-v34-2026-11-25) | Integration first: full-mechanism v1.0 before base v3.4 |
| [D43](#d43--v10-integration-results-and-choices-2026-11-25) | v1.0 integration results and choices |
| [D44](#d44--reference-build-parts-and-measurements-adopted-2026-11-25) | Reference-build parts and measurements adopted |
| [D45](#d45--speed-target-3-s-per-stone-v11-simplifies-2026-11-25) | Speed target 3 s per stone; v1.1 simplifies |
| [D46](#d46--fast-z-24-v-trays-forward-the-3-s-operating-point-2026-11-25-analysiscycle_v11py) | Fast Z, 24 V, trays forward: the 3 s operating point |
| [D47](#d47--250--for-the-full-build-built-by-inexperienced-hobbyists-2026-11-25) | 250 € for the full build; built by inexperienced hobbyists |
| [D48](#d48--target--2-s-per-stone-mean-2026-11-25-analysiscycle_v11py-5b) | Target ≤ 2 s per stone (mean) |
| [D49](#d49--buildability-rules-relaxed-to-what-a-hobbyist-really-has-2026-11-25-amends-d47-b-1b-5) | Buildability rules relaxed to what a hobbyist really has |
| [D50](#d50--module-1-v4-simplified-j1-joint-2026-11-25-analysisj1_v4py) | Module 1 v4: simplified J1 joint |
| [D51](#d51--j1-stage-2-gt2-15-mm-belt--24-nm-planner-cap-2026-11-25) | J1 stage 2: GT2 15 mm belt + 2.4 N·m planner cap |
| [D52](#d52--cables-and-hose-cross-j1j2-as-an-axial-twist-bundle-2026-11-25-analysiscable_v11py) | Cables and hose cross J1/J2 as an axial twist bundle |
| [D53](#d53--j2-v4-the-j1-parts-inside-out-stops-tensioners-and-calibration-2026-11-25-analysisj2_v4py-preload-caps-tensioners-stops-and-calibration-superseded-by-d54) | J2 v4: the J1 parts inside out; stops, tensioners and calibration |
| [D54](#d54--v41-joints-coil-spring-preload-ring-fits-by-load-spring-tensioners-on-rails-2026-11-25-reviews-review_2026-11-25_v11md-and-_v41md) | v4.1 joints: coil-spring preload, ring fits by load, spring tensioners on rails |
| [D55](#d55--builder-time-first-common-online-parts-budget--260--accepted-2026-11-25) | Builder time first; common online parts; budget ≈ 260 € accepted |
| [D56](#d56--v42-joints-printed-rotor-on-a-commodity-tube-glued-rings-nut-set-preload-2026-11-25-review-review_2026-11-25_v42_buildermd-analysisj1_v4py-j2_v4py) | v4.2 joints: printed rotor on a commodity tube, glued rings, nut-set preload |
| [D57](#d57--planner-keep-out-over-the-base-z-head-and-j2-drive-at-part-level-2026-11-25-hardwaresystembuild_systempy-v2v4-analysiszhead_v1py) | Planner keep-out over the base; Z head and J2 drive at part level |
| [D58](#d58--j1-drive-deck-v42-at-part-level-2026-11-26-open-question-28-analysisj1deck_v1py-review-review_2026-11-26_j1deckmd) | J1 drive deck v4.2 at part level |
| [D59](#d59--power-architecture-one-24-v-brick-two-bucks-2026-12-01-risk-r5-analysispower_v1py) | Power architecture: one 24 V brick, two bucks |
| [D60](#d60--vacuum-grip-bellows-cup-ø10-grip-confirmed-at-21-kpa-2026-12-01-risk-r2-analysisvacuum_v1py) | Vacuum grip: bellows cup Ø10, grip confirmed at 21 kPa |
| [D61](#d61--j1-frame-fixed-in-the-system-checks-placement-rule-400-mm--firmware-back-wall-2026-12-01-review-m2release-m2) | J1 frame fixed in the system checks; placement rule 400 mm + firmware back wall |
| [D62](#d62--cup-stack-bought-spring-plunger-in-a-printed-cage-fin--slotted-opto-2026-12-01-module-4-analysiszhead_v1py-cup-stack) | Cup stack: bought spring plunger in a printed cage, fin + slotted opto |
| [D63](#d63--hobby-grade-not-industrial-simple-clean-solutions-reprints-are-cheap-2026-12-01) | Hobby-grade, not industrial: simple clean solutions, reprints are cheap |
| [D64](#d64--base-electronics-one-zip-tie-tray-in-the-right-bay-unplug--off-2026-12-01-module-5-d63) | Base electronics: one zip-tie tray in the right bay; unplug = off |
| [D65](#d65--z-idler-a-5-mm-bore-kit-idler-on-an-m5-bolt-2026-12-05-module-4-d63) | Z idler: a 5 mm-bore kit idler on an M5 bolt |
| [D66](#d66--printer-fits-set-from-the-coupon-caliper-readings-hand-tests-dropped-2026-12-08-modules-12-d63) | Printer fits set from the coupon caliper readings; hand tests dropped |
| [D67](#d67--base-hardware-model-four-placement-fixes-found-by-drawing-every-real-fastener-2026-12-08-module-1-d63) | Base hardware model: four placement fixes found by drawing every real fastener |
| [D68](#d68--module-2-hardware-model-switch-screws-m2--12-tail-drive-waits-for-the-fixture-2026-12-08-module-2-d63-h11) | Module 2 hardware model: switch screws M2 × 12; tail drive waits for the fixture |
| [D69](#d69--whole-robot-assembly-with-every-fastener-module-5-boards-moved-off-the-lug-nuts-head-on-the-pancake-2026-12-08-d63-h11) | Whole-robot assembly with every fastener; module 5 boards moved off the lug nuts; head on the pancake |
| [D70](#d70--system-review-2026-12-08-layout-single-source-bin-drop-braking-release-docsreviewsreview_2026-12-08_systemmd) | System review 2026-12-08: layout single source, bin drop, braking, release |
| [D71](#d71--code-organised-for-contributors-before-the-public-release-2026-12-10-contributingmd) | Code organised for contributors before the public release |
| [D72](#d72--m2-pilot-holes-from-one-value-release-checks-2026-12-11-test-gap-review) | M2 pilot holes from one value; release checks |

## D39 — Module 1 v3.1: answers to the v3 review (2026-11-24)
The independent review (`docs/reviews/REVIEW_2026-11-24_m1v3.md`) found 9 major mechanism and geometry faults in v3. All
findings are accepted. Changes:
- **Preload pockets:** Ø6 × 6 hardened plunger + 6 × DIN 2093 6 × 3.2 × 0.3 in series + M4 × 8 cone-point set screw in
  an M4 insert. The M3 screw of v3 would have passed the spring bore. Flat, then back off 116°; re-set at 48 h and 4
  weeks. **J2 (module 2) uses the same pocket.**
- **Steel column** between the J1 thrust housing washers: DIN 988 42 × 52 × 1 shim, 6808 outer ring, shim. No printed
  lip; the printed span is the column + 0.05.
- **Journal:** a snug slide in the 6808, relieved to Ø39.8 above Z 84.
- **Rotor joint:** Ø4 dowels; 2 stacked DIN 125 washers under the heads; 0.2 N·m.
- **Housing:** lobes in close holes Ø4.15 on M4 threaded-rod studs (Loctite 243); the clamp is flat, then back off 45°
  (217 N); recess floor at Z 79.
- **Stops:** the dog covers the full pad; 9 × 8 × 10 Shore A 60 pads in pockets; the stop block stays on the housing (it
  must move with the rotor), and the torque is backed by the studs.
- **Hanger:** disc springs under the slot bolts; tension retention is now checked against a computed requirement.
- **Process:** settling sums over the whole loop (B3); pull directions are stated (B6); vendor parts are checked against
  the holes they bear on (B7); turns are computed from pitch (B8); CAD checks measure the intended pair only (E9).


## D40 — Module 1 v3.2: answers to the v3.1 verification review (2026-11-24)
The verification review (`docs/reviews/REVIEW_2026-11-24_m1v31.md`, V1–V26) found that the steel column could not work,
the squaring method could not see the axis tilt, and two tolerance stacks were hidden by nominal checks. All findings
are accepted. Changes:
- **Preload path:** the printed housing carries the preload on two full faces (Z 75 top surface, Z 84 printed on
  build-plate support). There is no steel column. The **6808 floats** 1 mm from both thrust washers and takes only the
  radial load (V1, V2).
- **6808:** pressed into P10 first, by its outer ring, with the stepped **press ring P12** (the nose sets the 1 mm gap).
  The journal Ø39.87 always slides; the inner ring is **epoxy-bonded** to it (V5, V20).
- **Preload pockets:** **9 pockets** at r 25 (20° + 40k). Each has a Ø6 × 6 plunger, 6 × DIN 2093 6 × 3.2 × 0.3 and an
  **ISO 4026 M6 × 6 flat point** in a **CNC Kitchen M6 short insert** (no reach into the spring bore). Setting: first
  contact → flat (φ must be 259–389°) → back off φ/4. The set screws start flush (V4, V7, V17, V21).
- **Rotor joint:** ISO 7380-2 M4 × 20 flanged button heads + 1 DIN 125 in individual counterbores (V19). Dowels at joint
  positions 0/120/200°: the flange fits one way only.
- **Housing:** Ø4.5 clearance holes and a friction clamp (217 N per stud, 11.3 N·m vs 6.5 N·m stall). Rods are 27 mm,
  bottomed. A DIN 125 goes under each stud nut. There is an orientation notch on lobe 70° and on the plate (V6,
  V13–V15).
- **Squaring:** tram arm **P11** on the L1 interface; caliper depth rod to the table at J1 −50/40/130°; one-pass table
  from `tram_coeffs()` (V3, V26).
- **Stops:** pad faces on the radial contact planes; 9 × 7.5 × 15 pads, 11 mm free; block r 31.5–45, Z 62.5–72 (V8,
  V25).
- **Hanger and belts:** lesson C2 criterion (67 %; the box keeps 69–86 %); **jack screws** (M4 × 25 in nut-trap lugs on
  the plate) for the hanger bolts and the axle (V9, V24). Thermal row on warming +20 K (V10).
- **Documents:** manual numbers are macros (V16); the spring figure is drawn from the rule (V11); the order list is
  generated from the BOM (V12); commissioning uses a firmware current limit, not StallGuard (V18).
- Result: preload set 1073 N; after 201 µm settling, 788 N nominal and 644 N worst (required 594 N). CAD: all checks
  pass (91 bodies).

## D41 — Module 1 v3.3: answers to the v3.2 verification review (2026-11-25)
The verification review (`docs/reviews/REVIEW_2026-11-25_m1v32.md`, W1–W19) found a jack screw nobody could reach, a
squaring method that measured the builder's hand, and a "floating" 6808 that was fixed on both rings. All findings are
accepted. Rebuilding also turned up a v3.2 fault that neither review had seen: the 70° stud lay beyond the plate's front
edge (lesson E15). Changes:
- **6808, no press (W4, W5, W6, W10, W11):** the outer ring slides in a **plain bore** (CAD 52.25), so the bearing is
  axially free and forms no parallel load path (B12). The journal has two bands: the **51108 band** Ø39.87 (always a
  slide) and the **6808 band** CAD 40.03, **sanded to fit** with 240 grit. The inner ring is bonded with **paste epoxy**
  in the top 3 mm of its bore. It sits on the **1.0 mm horseshoe P12** and a PTFE collar, the glue is wiped up and off,
  and it cures for 24 h. Then the housing slides on by hand. Acceptance: **hub-ring run-out ≤ 0.06 mm TIR** (→ 0.18 mm
  TE at rest). The press ring and the crush-rib seat are gone.
- **Preload face (W5):** the support-printed Z 84 face is **lapped** (240 grit on P12's bed face, 6 depth-rod points
  within 0.05). Bedding is 50 µm lapped vs 100 µm unlapped; unlapped the worst case gives 537 N, a fail, so lapping is
  required.
- **Setting (W7, W15):** count the 54 springs into a dish (an empty dish proves the stacks); build each stack from 3
  lens pairs; the set screws start **1 mm proud** (slack 0.35–1.95 mm, contact after 0.4–1.9 turns). Contact is
  uncertain by about ±35°, so φ only screens gross errors. **Two passes** (flat → φ/4): 1015 → 1070 N. Worst after the
  full settling sum: 627 N; 874 N after the 48 h re-set (required 594 N).
- **Stage-2 tension (W1):** a printed **pull yoke P13** sits on the plate under the upper axle washer. An **ISO 4762 M4
  × 25** with its head **outside** passes a fixed lug and pulls the yoke away from J1 (rod +3 mm → 93 mm). Every jack
  screw is modelled with its head, and a CAD check keeps a 3 mm L-key path free.
- **Housing stations (W3, W8, W12, W13, W16, E15):** r 60 at **10/165/285°**, asymmetric so the housing fits one way
  only; the notch is gone. The free-space scan allows 165–220° and 280–330°, plus 10° once the **home switch moves from
  0° to 330°**; the cam moves with it, and the home reference is unchanged at −44.5°. Lower nut = **thumb-wheel P14**
  (Ø26, 36 ribs, 19 µm per rib) over a steel M4 nut. Lobes **24 × 10.5** (R13: ±0.10 mm tip). The rod is 31 mm, screwed
  in by hand until it bottoms on a 2 mm skin (boss under the plate). Lobe top **8.5 mm** above the plate top. Grip rule
  for the flat: spanner between two fingers (≈ 0.3 N·m). **Two diametral torque keys** at 45/225° in plate slots carry
  26 N·m (4× stall), so the torque no longer relies on friction.
- **Squaring (W2, W3):** a **dial gauge** in clamp **P15** on an M8 post hangs from a stiff T-section **P11** (0.033
  mm/N) and reads the **Go board** at J1 −50/0/+50°. The general solver gives ribs per 0.1 mm of A and of B per station
  (clockwise from above = lower). Accept at |A| ≤ 0.08 and |B| ≤ 0.04 mm; 2 passes.
- **Stops (W14):** a Ø2 steel core pin, 3 mm out of the block, stops the pad from buckling.
- **Flange removal (W9):** the dowel pilot is CAD 3.85 (a real drill guide). The flange is levered off; the jacking
  sentence is deleted.
- **Documents (W17–W19):** the target table is generated from params (CAD + expected printed range); the P05 scale note
  is removed; stale numbers are fixed; the BOM, tools and shopping list are completed (P11 screws M4 × 10, dial gauge,
  150 mm calipers, feeler gauges, 240 grit, PTFE tape, paste epoxy, Ø2 × 12 pins, M8 nuts).
- Result: physics passes (the only FAIL rows are the rejected alternatives). CAD: ALL CHECKS PASS (101 bodies, 20
  printed parts). Module 1 is about 79 € and the unit about 181 €.

## D42 — Integration first: full-mechanism v1.0 before base v3.4 (2026-11-25)
Motive: a whole-machine model of the arm and the front Z mechanism shows what the base still needs sooner than more base
iterations would.
- **Module 1 is frozen at v3.3** as the integration baseline. The v3.3 review findings X1–X23
  (`docs/reviews/REVIEW_2026-11-25_m1v33.md`) stay open as the v3.4 backlog and are answered together with whatever the
  integration finds.
- **v1.0 = the whole machine at interface fidelity:** base v3.3 (imported as built), L1 + J2 (module 2), L2 (module 3),
  front Z head (module 4), trays, board, table, electronics and pump in the base. Parts are real-sized solids with their
  bearings, motors and belts, without print-level detail (no teeth, ribs or fit tuning).
- **Masses and centres of mass come from the CAD bodies** (printed parts by volume with a shell + infill model, vendor
  parts by catalogue mass) and feed the physics through a JSON file instead of the hand estimates in `arm_model.py`.
- **Integrated checks:** collisions over the whole workspace and the stroke, cable and hose routing through J1/J2,
  tipping and clamp force over all poses, coupled modes with the base/clamp/table compliance, the accuracy budget, and
  the base volume for electronics, pump and ballast.
- One independent review of the integrated v1.0 follows; then module 1 v3.4 and detailed module 2–4 design.

## D43 — v1.0 integration results and choices (2026-11-25)
Source: `docs/design/50_integration_v1.md`, `hardware/integration_v1/check_report.txt`, `analysis/results/arm_v1.md`.
- **Cables through the joints use clock-spring cavities** (a loose ≈ 1.25-turn spiral of the bundle): J1 under the rotor
  in the base (r 40, Z 5–43), J2 in a drum under the 100T (Ø84, Z 104–120). This replaces the "free twist length" rule
  of D35, which the bore lengths cannot meet (I2).
- **Module 2:** L1 spars end in blind sockets on the J1 side of the J2 housing (I5); the J2 intermediate carries its 2 ×
  608 in a hub above the 72T (I6); M2 face at Z 159.
- **Module 4 (Z head v1):** MGN7 rail 150 + MGN7H carriage on a head plate whose fixed parts stay ≥ Z 106 (I7); slider
  with rack; 28BYJ-48 with a Ø20 pinion on the side away from L1 (I8), **converted to bipolar and driven by a third
  TMC2209**, with a constant-force counter-spring (I9: computed fastest option with ≥ 2× force margin → ≈ 5.3 s per
  stone). This revises D22 for the Z driver.
- **J2 limits:** soft 162°, hard stop 165° (I8).
- **Base interior layout:** controller board in the right-rear bay, pump in the right bay, valve left-front, ≈ 0.87 kg
  steel ballast in the rear-left compartment and on the right-front floor; external 24 V brick (D59; no mains inside the
  printed base).
- **Module 1 v3.4 backlog adds I1 (J1 preload margin at the CAD masses), I3 (rib relief + cable notch), I4 (DC-jack
  hole)** to the review findings X1–X23.
- Clamping stays (D27), but it is not force-critical: the machine stands unclamped in every pose and needs 57 N of
  hold-down against a 20 N push.

## D44 — Reference-build parts and measurements adopted (2026-11-25)
- **Boards:** the 19×19 is 23 × 25 spacing, 424 × 460, **65 mm thick** → board-top envelope 0–**65** mm (v1.0 heights
  clear stones on it by 25–28 mm). The 13×13/9×9 board (23 × 24, 360 × 320 × 20) is warped ≈ 4 mm → **the Z head gets
  touch-down detection** (requirement for module 4).
- **Stones:** plastic 2.5–2.7 g, Yunzi 5.7–6.2 g; the head is sized for 6.2 g.
- **Motors:** 3 × NEMA 17 0.42 N·m, 1.5 A, 38 mm (≈ 0.28 kg). **Drivers:** J1/J2 keep TMC2209 (StallGuard, I14); the Z
  28BYJ-48 runs bipolar on a **DRV8825** in stock (replaces the 3rd TMC2209 of D43).
- **Belts:** a 5 m open GT2-6 roll in stock does not replace the **closed loops** the drives need (continuous stage 1;
  no splice in a precision loop). Its 20T pulleys are used on M1/M2.
- **Vacuum:** 12 V pump; the valve is a 5–6 V NC **2-way** → **vent-valve topology** (cup–T–pump, valve on the T branch
  to air). Hose 4/6 (OD 6) in the bore check; **PU 4/6 tube** through the joints (PVC kinks).
- **Inserts:** Bolatus brass kit replaces the CNC Kitchen types; their dimensions are measured before the coupon
  (E12–E14) is printed.
- **Table:** plan for enough space; the desk top is 51 mm thick → **F-clamps with ≥ 80 mm opening**.
- Budget ≈ 199 € (3rd TMC2209 → DRV8825, F-clamps, PU tube). The CAD/physics changes (NEMA mass and length, 65 mm board,
  hose OD, touch-down switch) are applied in the v1.0 review response.

## D45 — Speed target 3 s per stone; v1.1 simplifies (2026-11-25)
Requirement: 6–8 s per stone is too slow to play against; 3 s is the mark. The build had been getting more complex
without getting better, so complexity now needs a reason.
- **Target: ≈ 3 s per stone** (pick at the tray → place on the board → back), as a computed mean over the board, with
  the worst leg stated. The 6–8 s v1 acceptance of D19 is withdrawn. Every motion part (Z drive, supply voltage, belts,
  ratios) is sized from a **cycle-time model** (motor torque–speed curve, real legs, settling, Z overlapped with XY),
  not from typed leg times.
- First findings (scratch check before the model): the 28BYJ-48 Z (D11) cannot meet it; at 12 V the J1 motor lacks
  torque at ≈ 900 rpm, so **24 V** is the expected supply; faster moves raise the J1 stage-2 belt pull above a 6 mm
  belt.
- **Simplicity rule for v1.1 and v3.4:** a change must remove parts or steps, or justify itself with a number; part
  count and assembly steps are tracked per module.

## D46 — Fast Z, 24 V, trays forward: the 3 s operating point (2026-11-25, `analysis/cycle_v11.py`)
Requirement: a better Z motor is fine. This is a tinkerer's arm, not an industrial one: fast and accurate, but not a
week of assembly. Aim for 3 s.
Computed (`results/cycle_v11.md`: full 2-link inverse dynamics, datasheet torque–speed curves, SF 1.5 on torque at every
instant, +15 % arm mass, the reference 19×19 grid, both trays):
- **The limit was the supply, not the ratios:** 12 V → 2.80 s mean / 4.5 s worst per stone; **24 V → 1.99 / 3.0 s**. J1
  15:1 or J2 9:1 change < 0.1 s → **ratios stay** (18:1, 12:1).
- **Z blends with XY:** height changes between tray and board level happen during the XY leg; only the last 7 mm of each
  dip, the touch-down approach and the vacuum are exposed → 0.51 s per stone incl. the input-shaper delay. So the Z
  motor's cost is its **mass at the tip**, not its speed.
- **Z drive: NEMA 17 pancake (20 mm, 17HS08-1004S class, 13 N·cm, ≈ 140 g, ≈ 10 €) on the MGN7 slider via an open GT2-6
  belt** (20T pulley, idler, belt and clamps from a common GT2 kit). 451 rpm at 300 mm/s, 21 mN·m needed (incl. SF 1.5)
  of 88 available. It removes the rack, the pinion overhang (Y15a), the counter-spring (Y15c), the bipolar PCB
  conversion (Y4f) and the Z home switch (StallGuard homing up). Rejected: NEMA 14 round (weaker, dearer, ≤ 40 g
  lighter); the spare 38 mm NEMA 17 (free, but +140 g more at the tip, +0.8 N·m on the J1 static moment); elbow-mounted
  Z (a belt/line along L2: more parts for 0.02 s).
- **Compliance at the cup, not in a printed guide (Y5):** the quill is bonded into the slider; a spring-buffered cup
  holder (M5 "level compensator", ≈ 10 mm stroke) carries the cup, and one slotted opto on its stroke is the
  **touch-down sensor** for pick and place (warped board, D44).
- **Supply 24 V** (≈ 4–5 A brick). TMC2209 for J1, J2 **and Z** (one driver type, StallGuard on all three; the DRV8825s
  stay spares). Pump: 12 V motor run at ≤ 50 % PWM from 24 V on its MOSFET (no extra converter). Valve and logic from
  the 5 V buck (input ≤ 28 V).
- **Trays forward, bins behind:** pick point (±300, 20) → **(±290, 120)**, bins move behind the trays: −0.23 s per
  stone, the bins leave the tray→board path (Y4c) and the elbow overhang behind the table shrinks (Y8; re-check in
  v1.1).
- **J1 stage 2 (310 mm) becomes a 9 mm GT2 belt** and the planner caps the J1 joint torque at 1.5 N·m: belt pull 76 → 43
  N for +0.19 s.
- **Operating point: 1.95 s mean, 2.82 s worst per stone** (computed with the margins above). The gap to 3 s is reserved
  for resonance, settling and the real torque curve; the first commissioning test is a speed ramp.
- Knock-on for v1.1/v3.4: the Z motor adds 0.61 N·m to the J1 static moment → J1 preload set point (Y9); 120T/30T J1
  stage-2 pulleys widen for 9 mm; budget ≈ 215 € (see `14_budget_bom.md`).

## D47 — 250 € for the full build; built by inexperienced hobbyists (2026-11-25)
Requirement: 250 € for the full build, including filament. Inexperienced hobbyists must be able to build it without it
becoming a long, tedious project. The audience is home tinkerers. Supersedes D28 (200 €).
- **Budget: 250 € per robot, everything included** (parts, PETG, belts, fasteners; not the printer or hand tools).
  Current ≈ 215 € (D46) → ≈ 35 € headroom, to be spent on **buying precision instead of building it**.
- **Buildability rules (binding, checked in every review as the "doability pass"):**
  - B-1 **Tools:** hex keys, screwdriver, pliers, soldering iron (inserts, wiring), calipers, a pipe/tube cutter or
    hacksaw. No dial gauge, drill-press, taps, lapping, files or sandpaper-to-fit.
  - B-2 **No fitting work:** no match-drilling, no sanding/lapping, no shimming, no "set until it feels right". A part
    fits from the printer (coupon-tuned fits, crush ribs) or it is a bought part.
  - B-3 **No re-set or wait steps:** no preload re-set after hours, no adjustment that drifts. Preload comes from a
    single nut/spring set once, or from bought parts.
  - B-4 **Calibrate in software, not with jigs:** accuracy errors that are constant (squareness, link length, offsets)
    are measured by touching known board points with the cup and corrected in firmware. Mechanics only need to be stiff
    and play-free, not exact.
  - B-5 **Counts per module:** ≤ 30 assembly steps, ≤ 15 printed parts, no part in quantities a builder has to count out
    (e.g. 54 disc springs). Total hands-on build ≤ 2 weekends (prints excluded).
  - B-6 **No cutting of threaded rod or tube by the builder** where a stock length or a printed spacer will do;
    aluminium tube may be cut with a tube cutter.
- **First consequence — module 1 becomes v4 (simplification), not a v3.4 patch:** the v3.3 J1 (2 × 51108 + 6808, 9
  set-screw pockets with 54 disc springs, lapped preload face, sanded journal band, 48 h re-set, tram arm, dial-gauge
  squaring, thumb-wheel stations, pull jacks) violates B-1…B-5. Direction for v4, to be sized and reviewed in v1.1: **a
  pair of deep-groove bearings spaced wide on a bought shaft/tube in one printed housing** (tilt moment carried by
  spacing, one preload nut + wave spring), **bought aluminium GT2 pulleys** where run-out matters, one-piece printed
  seats, software calibration (B-4). The v3.3 work stays as the reference for loads and lessons.
- Speed target D45/D46 (≈ 3 s) unchanged.

## D48 — Target ≤ 2 s per stone (mean) (2026-11-25, `analysis/cycle_v11.py` §5b)
Requirement: a stronger power supply is acceptable if it reaches 2 s per stone or less.
- **Target: ≤ 2 s per stone, mean over the board** (worst point stated, ≤ 3 s). Supersedes the 3 s of D45; the D46
  operating point (1.95 s with a 1.5 N·m cap) only just meets it.
- **Base configuration: 24 V, TMC2209 on J1/J2/Z, J1 stage 2 rated ≥ 80 N working (no planner cap) → 1.76 s mean, 2.76 s
  worst**, with SF 1.5 on torque and +15 % arm mass. The belt, not the supply, was the binding limit. The J1 stage-2
  belt and pulleys are chosen in module 1 v4 (candidates: HTD-3M 15 mm, or GT2 15 mm with bought aluminium pulleys).
- **Not 36/48 V as the base:** TMC2209 is rated to 28 V; 36 V needs TMC2240 (rated 36 V: no margin for braking spikes)
  or TMC5160 (≈ 15 € each). The gain is 0.16 s (36 V) and 0.28 s (48 V). Kept as a documented **upgrade path**, so the
  base build stays on the standard, well-documented 24 V hobby parts (D47).
- Shopping: the 9 mm 310 mm J1 belt of D46 is **on hold** until v4 fixes the J1 stage 2.

## D49 — Buildability rules relaxed to what a hobbyist really has (2026-11-25; amends D47 B-1…B-5)
Requirement: some hand sanding and a little hand drilling are acceptable (most people own a drill), but as little as
possible. Re-tightening easily reached screws is fine. A week of evenings for the build is acceptable. No industrial
machines. Complexity needs a good reason.
- B-1 **Tools:** hand tools plus a **hand drill** (straight holes through printed guides, no drill press) and
  **sandpaper by hand** are allowed; use both as little as possible. Still no dial gauge, lapping, taps or precision
  measuring beyond calipers.
- B-2 **Fitting:** light hand sanding of a seat or a print artefact is acceptable; no match-drilling to tolerance, no
  shimming, no "set until it feels right".
- B-3 **Re-tightening** of screws that are reachable with the arm assembled is acceptable as maintenance (e.g. after the
  first hours of use). No re-set that needs disassembly or a measuring tool.
- B-5 **Effort:** a hobbyist may take **about a week** of evenings for the full build (prints excluded). The per-module
  step/part counts stay as guidance, not hard limits.
- **Complexity needs a motive:** any mechanism beyond the plain solution is justified in the decision log with a number
  (what fails without it).
- **When in doubt about a build step, ask the builder** (it is a usability question, D25).
- **Budget is a guide, not a hard rule:** 250 € stays the reference; a well-motivated choice may exceed it. Price tiers
  (cheaper or faster variants) are a later step, after a good design.

## D50 — Module 1 v4: simplified J1 joint (2026-11-25, `analysis/j1_v4.py`)
Motive: v3.3 violates D47/D49 (54 disc springs, lapping, sanded journal, 48 h re-set, levelling with tram arm and dial
gauge, blocked interface bolts Y1). With touch-down Z (D46), J1 axis tilt only changes the cup height, so tilt precision
is no longer needed: the joint only has to be stiff and play-free.
- **Spindle:** Al tube Ø35 × 1.5 (bought cut to length), cable bore Ø32 (11 % fill, Y2 relief).
- **Bearings:** 2 × 6807-2RS, 35 mm apart, in **one printed housing** screwed to the top plate (3 × M4 with compression
  limiters). Lower outer ring in crush ribs under a shoulder, upper outer ring in a slide bore on **one wave washer**
  (46.5 × 40 × 0.4, ≈ 160 N): self-setting preload, 10 N lost to settling, no re-set. Inner rings on the tube with
  retaining compound.
- **Pulley and L1:** the stage-2 120T (15 mm belt, D48) and the L1 hub Q01 are **bonded** on the tube (≥ 9× stall torque
  at 2 MPa). No J1 flange, no interface bolts or dowels, no set screws.
- **No levelling or squaring:** plate tilt ≤ 1.7 mrad → cup height ±1 mm (absorbed), XY 0.05 mm.
- Checks: static safety 5.7 (misuse) … 9.1, sustained PETG ≤ 0.74 MPa on seats, 3.1 MPa at the Q01 socket edge, preload
  ≥ 94 N in every case.
- Removed vs v3.3: 2 × 51108, 6808, 54 disc springs, 9 set screws + inserts, dowels, 6 interface bolts, the flange, 3
  jigs, lapping/sanding/re-set/levelling steps.
- **L1 is glued permanently** to the J1 tube; no detachable clamp.
- Next: independent review of `j1_v4.py` with the v1.1 package; then CAD (`hardware/1_base/` v4), the cable route, the
  J2 joint on the same pattern.

## D51 — J1 stage 2: GT2 15 mm belt + 2.4 N·m planner cap (2026-11-25)
- HTD-3M 15 mm has no published working tension we could source (C6); GT2 15 mm closed loops are sold in 50–175 teeth
  (310 mm = 155T). Stay on **GT2** (one tooth profile, already on the fit coupon): stage 2 = 30T → 120T, **15 mm wide,
  310 mm closed loop**.
- Capacity: 27 N generic GT2-6 working tension × 15/6 ≈ **67 N** → planner cap **2.4 N·m** on J1
  (`cycle_v11.J1_CAP_DESIGN`). Cost vs no cap: 1.76 → **1.78 s mean**, 2.76 s worst per stone.
- j1_v4 now reads the belt pull from the cap: hub load 77 N, all checks OK.

## D52 — Cables and hose cross J1/J2 as an axial twist bundle (2026-11-25, `analysis/cable_v11.py`)
- The PU 4/6 hose runs **on the joint axis**; loose **silicone wires** (J1: 12, J2: 7; 24/26/28 AWG) lie in one layer
  around it. The bundle is tied below and above the joint and **twists** over the range. Ties set at mid-range.
- Why not a clock spring / rolling U-loop (review Y3): a round bundle needs R ≥ 7.5 × Ø when it moves; the U-loop would
  reach r ≈ 95 at J1 (the intermediate is at r 45), and at the R ≈ 10 that fits, copper strands see 0.4–0.6 % strain per
  pass (10⁴–10⁵ cycles). Twisting bends the wires into a long helix (R > 500 mm at J1, strand strain 0.008 %). Slip
  rings would force the pump onto the arm (the hose can't share the axis) and add 15–40 € per joint.
- J1: free length 90 mm (v4.1: 108 mm, D54) (P18 tie ring under the pulley → Q01 tie at the tube top), ±115° → hose
  shear 6.7 %, torque 0.03 N·m (1 % of the cap), wires shorten 0.3 mm (3 mm slack given). Below the ring the bundle
  bends (R 18 ≥ hose 15) to the floor and crosses the relieved partition into the right bay.
- **Requirement for module 2:** J2 free twist length ≥ 55 mm on the J2 axis, bore ≥ Ø13, static bends R ≥ 18, bundle
  never in a belt's Z band (Y2 b–d).
- Pump, valve and vacuum sensor stay in the base (D44).


## D53 — J2 v4: the J1 parts inside out; stops, tensioners and calibration (2026-11-25, `analysis/j2_v4.py`; preload, caps, tensioners, stops and calibration **superseded by D54**)
- **Same bought parts as J1:** Al tube Ø35 × 1.5, 2 × 6807, one wave washer. At J2 the **tube is the stationary axle**,
  bonded upright in a 21 mm socket in the L1 elbow floor. **One printed J2 rotor** holds both outer rings (lower in
  crush ribs under a shoulder, upper in the slide bore on the washer), carries the **100T GT2-9 teeth** and the **L2
  spar sockets**. A printed collar bonded on the tube top holds the upper inner ring; a floor boss carries the lower
  inner ring. Compression 2.0 mm set by the tube length → 80–185 N, ≥ 60 N under a 20 N lift. The L2 weight goes into
  the lower bearing, not against the spring.
- Why inside out: the belt band then lies at the bearing height, so the L2 spars stay at Z 184–200 (v1.0: 187). J1's
  order (pulley, housing, hub) would lift L2 by ≈ 40 mm and lengthen the Z head (Y5). Teeth and seats in one print:
  concentric by construction (A2), no printed torque joint (A1).
- Bearing spacing 20 mm: static safety 8.4 in misuse (20 N at the head), tilt 0.4 mrad under gravity (absorbed by
  touch-down).
- **Bundle (D52):** along L1 in a duct between the spars (v4.1: open channel with snap lids, D54) (centre Z 143 at Q01 →
  122 at J2, 4.5°), up R 18 into the tube bottom, tie at Z 140–144, twist inside the stationary tube, tie in the L2
  cover at 204.5–208.5 → **68 mm** free length (≥ 50 for ±74°). Belt band 170–180 sits ≥ 20 mm above the bundle at Q01.
- **J2 planner cap 1.0 N·m** (peak 1.79 N·m unlimited): 36 N on the 9 mm belt (≈ 40 N working), cost +5 ms per stone
  (1.78 s mean). `cycle_v11.TAU2_CAP`.
- **Tensioning (Y6):** stage 2 by an x-slot (7 mm) for the intermediate axle with an M4 jack screw in the tail end face;
  stage 1 by an M2 slide plate (5 mm) with an M3 jack screw; stage 2 first. Targets by pluck frequency with a phone
  tuner app: **62 Hz** (stage 2, 23 N), **416 Hz** (stage 1, 13 N).
- **Limits (Y7):** d = 100 (near row 160.8°), soft 20…162°, **hard stops 15°/163°** (`params.ARM`). The stop is the L2
  socket body on a 3 mm Shore 70 pad in an L1 elbow wall at r 48 that fills the 212° L2 never visits: 0.91° overtravel
  at motor stall. **Module 2 CAD requirement:** ≥ 3 mm clearance at J2 = 163.91°.
- **Bonding fixture and lengths:** the fixture (2 mandrels in a printed base) only sets J1/J2 parallelism (≤ 3 mrad).
  L1, L2, the J2 offset and the board pose are **calibrated by jogging the cup over 9 board points**: 0.61 mm worst (95
  %) with 0.3 mm σ alignment noise, vs 0.75 mm allowed; 5 points would give 0.76 mm.
- Cure clamp for the bonded collars (J2 collar, J1 Q01): M8 threaded rod + 2 nuts through the tube.

## D54 — v4.1 joints: coil-spring preload, ring fits by load, spring tensioners on rails (2026-11-25, reviews `REVIEW_2026-11-25_v11.md` and `_v41.md`)
- **Ring fits by load direction (Z5, P4, B17).** J1: both outer rings crush-ribbed against a central housing web (Z
  69–97); the **lower inner ring** carries the stationary belt load (≈ 105 N) as well as the rotating gravity load, so
  it is **bonded with retaining compound** (lower seat band only); the **upper inner ring slides, greased**. J2: inner
  rings on the stationary tube with retaining compound, lower outer ring crush-ribbed on a 1.5 mm lip at the rotor
  bottom (inserted from above), upper outer ring in the coupon-tuned slide bore (`seat_6807_slide`, 0.02–0.15). J2
  bearing spacing 30 mm. 6807 crush ribs: 18 ribs of r 2 mm (`params.RIB`) so the stationary load stays ≤ 5 MPa per rib;
  a week-long seat creep coupon comes before the build.
- **Preload by coil springs** (`params.SPRING`: music wire d 0.8 × De 7 × L0 20, 7 active coils, 2.5 N/mm; working
  length 12 mm): **J1 8 springs** in Q01 pockets at r 24, **J2 6 springs** in the L2 cap at r 27, each on a printed
  pusher (foot 2 / 1.5 + body 6 mm: ring eversion ≤ 3.2 MPa). The full stack at its corners: J1 95–227 N (160 nominal),
  J2 80–158 N; after the friction of the floating ring, the arm weight and a 20 N push the lower bearing keeps ≥ 31 N
  (J1) / 40 N (J2). Q01 bottoms on the tube end; pusher-to-Q01 and pusher-to-cap gaps stay open at the shortest working
  length. The wave washer is gone.
- **Tube** (`params.TUBE35`): drawn precision tube ordered "OD 35 −0.05/0"; acceptance is functional (both 6807s slide
  on by hand without a felt rock; sand a band if tight, exchange the tube if it rocks). J1 tube 106.5 mm.
- **Belt caps from sourced data with a setting tolerance:** SDP-SI 2M GT2 recommended working tension (111 N per 25.4
  mm) as the tight-side limit; the pluck target T0 = (F/2 + 5 N slack + 2 N drag)/0.9 holds the slack side at −10 %
  setting error, the tight side is checked at +10 %. **J1 cap 1.8 N·m, J2 cap 0.72 N·m → 1.86 s mean, 2.76 s worst**
  (`cycle_v11`). J1 stage 1 is a **9 mm** belt.
- **Spring tensioners on MGN9 rails (Z6, P1, P2):** every tensioned slide (J1 intermediate block, J1 motor hanger, J2
  sled, M2 on the sled) runs on a bought **MGN9C carriage (Z0)**: the reversing lateral belt push (J1 block ±13 N) meets
  no clearance. A jack screw pushes each slide through a spring (`params.TENS_SPRING`); the slides are not clamped, so
  thermal drift stays ≤ 0.3 N. At J1 the stages are collinear: the stage-1 belt pulls the block, so the stage-2 spring
  is sized for the net force (one spring). Pluck targets: J1 315 / 349 Hz, J2 62 / 439 Hz (±10 % T windows in the
  results).
- **Stops:** J2 two printed posts at r 48 with 3 mm Shore 70 pads (post 512 N/mm bending with shear, pad one face
  pressed) → 0.76° at stall. J1 pads Shore 70 (was 60), 8.2° overtravel at a full-current stall (fault case; CAD sweeps
  to −68° / 178°). Homing: the switch only selects the motor's **electrical index**, approached at 30 % (J1) / 20 % (J2)
  current; StallGuard collision stop; a full-speed hit is a fault mode.
- **Calibration (Z7, P6):** board pitch measured over 18 spaces, then a pointer jogged over **16 points** (4 × 4 on
  lines 1/7/13/19). Truth model with board pitch error, J1 run-out (0.06° + 0.02°), J2 run-out, index-homing scatter:
  0.70 mm (95 %, worst of 3 × 1000 builds) ≤ 0.75. Trays are jogged and stored separately.
- **J1 angle (Z8):** a printed index jig on the housing flange holds L1 at the J1 stop angle while Q01 cures; cure clamp
  M8 rod with a printed pressure disc and a **wing nut, by hand** (310–625 N; a spanner would crush Q01).
- **Tilt budget (Z9, P13; v42c):** J2 axis vs J1 axis 21.1 mrad worst (all rib rings at design clearance + scatter, R1).
  Binding limits (derived in `j2_v4` §6): XY 0.126 ≤ 0.15 mm at 6 mm height offset; in-service height drift 2.6 ≤ 3 mm
  touch window, because each board point and tray pocket is reached in one pose and the firmware learns a per-point
  height map.

## D55 — Builder time first; common online parts; budget ≈ 260 € accepted (2026-11-25)
- **Priority order:** the builder's time comes before machine speed. Finding a problem on paper or in CAD is better than
  a builder printing, assembling and then finding out that it does not work. The 2 s/stone target stays a target, not a
  driver: no change that costs build time or risk is made for speed.
- **Sourcing:** prefer parts that are easy to get online for a broad audience (common marketplaces, standard sizes). A
  special-tolerance part (e.g. the "OD −0.05/0" precision tube) needs either a common substitute or a design that
  tolerates the common grade.
- **Budget:** ≈ 260 € (D54, +10 € over the guide for the MGN9 tensioner rails) is accepted.
- **Gates:** the first gate is the module 1 v4.1 J1 CAD with checks that can fail, exported for printing; the fit coupon
  is not printed yet and is regenerated with the D54 rib change before anything else is printed.

## D56 — v4.2 joints: printed rotor on a commodity tube, glued rings, nut-set preload (2026-11-25, review `REVIEW_2026-11-25_v42_builder.md`, `analysis/j1_v4.py`, `j2_v4.py`)
- **Tube (B-1):** no precision tube. A commodity **Al tube 25 × 2, any tolerance** (accepted OD 24.6–25.4) is only the
  core and cable conduit, glued with a gap into printed parts. All bearing fits are on printed surfaces that are either
  glued or sanded to fit.
- **J1 rotor (B-1…B-5, B-23):** one print carries the 120T pulley, both Ø35 bearing bands and an M34 × 2 collar. **Both
  outer rings and the lower inner ring are glued** (epoxy in bond-rib bores, no press: B-8). **The upper inner ring
  floats** (point load, B17) on a band that prints oversize and is **sanded until the ring just slides without rock**
  (0.01–0.06 mm). **10 springs** (B-7) stand in a keyed pusher; a keyed, stepped spring plate and the collar nut (set
  **flush**, ≤ 1.8 N·m) compress them. The preload loop stays on the rotor and the housing web; no glue joint or tube is
  in it. J1 runs and can be tested before L1. Q01 is glued afterwards on 3 jig pads, by gravity: **no cure clamp**. Tube
  top stays at Z 139 (Q01 socket 18 mm), so L1 and J2 do not move.
- **J1 numbers (`j1_v4`, v4.2; superseded: see the amendments below):** preload 200 N nominal, 132–271 N at the corners,
  **59 N left** at the worst corner (57 N after v42b, see the amendment). With the marketplace stainless spring and L0
  ±1: **29 N** (≥ 20). Bonds 6.9 × stall. Seat pressure 0.7 MPa. Tilt 4.4 mrad (6.1 before). Tension set by spring
  length: ±6.7 % (≤ 10 %).
- **J2 (B-10, B-11, B-17):** the inner rings are glued on a printed inner sleeve (both bands and the spacer in one
  print) on the same tube. The lower outer ring is glued on the lip. The upper outer ring sits in a **sand-to-fit bore**
  (0.01–0.06). Tilts use full c/s for both joints: **J2 vs J1 13.9 mrad** (16.1 before) against the 16.7 limit (v4.2;
  superseded by the derived limits in amendment v42c). Calibration 0.70 mm, unchanged.
- **One adhesive:** structural epoxy, pot life ≥ 60 min. No retaining compound (B-17).
- **Tensioning (B-6):** belt tension is set by spring length. Each tensioner spring is weighed once at its target length
  on a kitchen scale, and a printed feeler fork serves each belt. The spring seats sit above the plate. Pluck is
  optional.
- **Firmware requirements:**
  - endstop phase: the firmware chooses the electrical index after 10 homings, so the switch is never moved by hand
    (B-12);
  - no deliberate stall test (B-13);
  - same-direction final approach to every pick and place point (B-15).
- **Sourcing:**
  - MGN9C on **stock 100 mm rails**, never slid off (B-14);
  - J1 stage-1 and J2 stage-2 belts and pulleys take **9 or 10 mm** (B-16);
  - preload springs accepted by force on the kitchen scale (v42b S2; was caliper and coil count, B-7).
- **Budget:** ≈ 247 €.
- **Amendment v42b (scoped review `REVIEW_2026-11-25_v42b.md`, S1–S16):**
  - **Spring cassette (S1, R2/R3):** 3 temporary M3 × 16 screws through the plate into captive M3 square nuts (DIN 562)
    in the pusher pull the stack onto 3 printed split clips (W 12.5) on the bench; the nut starts with ≥ 1.2 turns
    engaged at the worst corner and is turned to flush; the screws are loosened half a turn each in turn and taken out
    with the clips. No hold-down within the pot life. **Amended (review m1final K3):** the nut goes on only to contact;
    screws and clips come out; then the nut turns the last ≈ ¼ turn to flush (the 2.0 mm clips block the last 0.5 mm).
    **Order amended (K1):** the housing is screwed into the plate first; the plate + housing is lowered over the rotor
    standing hub-down on three printed legs (P28).
  - **Spring acceptance by force (S2, R4):** 2 springs per batch at 12 mm, each **≥ 1695 g** (superseded by the
    dead-weight method in amendment m1final: P26 cup + cap, fill 1726 g) (one number for J1 and J2, J2 sets it);
    replaces caliper and coil count. A spring at its weak catalogue corner can be rejected (a return, never a joint).
  - **One feeler fork per belt (S4):** its 0 step is the length stop for weighing, so its print error cancels; 0.25 mm
    steps; tension error 8.6 %.
  - **Glue paths (S5):** 1 × 1 glue-relief grooves at every bonded face corner, non-sag epoxy on the entry half only,
    seals inspected and wiped with IPA.
  - **J2 fixture (S6, R9):** V-block on the two J2 6807s slid dry onto the inner sleeve (rubber band pulls them into the
    V), square block on Q01's pad face; bonded before Q01 goes onto J1. J2 bearing spacing stays **30 mm** (36 in v42b,
    reverted in v42c), J2 tube 65.5 mm.
  - **Stresses (S7):** spring-plate rim 2.5 mm (3.1 MPa at the highest corner), thread 1.5 MPa.
  - **Sanding temperature (S9, R10):** J1 band sanded warm (dip in ≈ 35 °C tap water, try within 20 s, ≈ 25 min), J2
    bore cold (rotor in a zip bag in ice water 3 min, ≈ 30 min): at 20 °C J1 40–90 µm, J2 51–101 µm; neither locks in a
    normal room.
  - **Q01 (S10, S11):** jig pads on the plate roof at Ø59 (`j1_v4.PAD_D`; the earlier Ø66.6 was stale, review j1cad G13)
    (no pull tabs: the pads sit between two rotor parts, carry no load after the cure and stay in, review j1cad2 H10);
    socket blind 1.5 mm deeper than the tube top; tape ring closes the tube/collar gap during the cure.
  - **2026-11-26 pusher walls:** the spring pockets at r 24 left 0.2 mm to the pusher rim (r 28), found while building
    the fit coupon. Spring circle r 25.5, pusher/plate r 17.3–31.5: walls ≥ 1.13 mm incl. beside the square-nut slots
    (check `pusher walls`); ring eversion −3.5 %, tilt −3.6 % (wider pads).
  - **Two cures for the J1 outer rings (S16):** upper ring upright, lower ring inverted.
  - **Why the upper inner ring floats (N1):** an outer ring loose in PETG creeps under circumferential load (210° of J1
    travel); a point-loaded inner ring does not.
  - J1 numbers: preload 130–269 N, **57 N left**, substitute **27 N**, tilt 7.1 mrad in the rotor frame (+ 4.6 mrad J1
    axis vs the table). J2: preload 40 N left, substitute 21 N.
- **Amendment v42c (scoped review `REVIEW_2026-11-25_v42c.md`, R1–R12):**
  - **Height and XY limits derived (R1):** the literal "±5 mm cup height" is replaced by (1) XY tilt error ≤ 0.15 mm at
    6 mm height offset (D35) and (2) in-service drift of the learned height map ≤ the 3 mm touch window; the 10 mm cup
    buffer covers the 2.9 mm Z stop. Rib-glued rings count at design clearance + print scatter (0.08 mm radial), every
    rib ring counted.
  - **Firmware requirement:** a per-point height map (board points and tray pockets) learned from every touch-down;
    first visit of a point with a slow approach over ±14.7 mm (once per point).
  - Tube stress checked at the thinnest accepted wall (25 × 1.5: 26.6 MPa ≤ 50).
- **Amendment m1final (review `REVIEW_2026-11-27_m1final.md` K4/K5/K14/K16, 2026-11-27): hanging dead-weight weighing.**
  - **Why:** the hand never presses on the scale (it added its own force to the reading), and the weight hangs (a load
    standing on one spring leans and sticks: ~4–7 N friction, K14).
  - **Stand:** the P29 bracket is clamped to the table edge with a base C-clamp. The spring sits on its seat around an
    80 mm M4 rod (washer + nut on top). The rod hangs through a 0.6 mm clearance hole, with the P29b hook and a bucket
    of water, all weighed on the kitchen scale with rod, nut, washer and hook (rod drag 0.1 N, self-centring).
  - **Preload springs:** filled to **1712 g** (`j2_v4` spring_accept_g; 1705 before m2pre). Pass = the 12 mm go-gauge
    P26 still slips between washer and seat.
  - **Tensioner springs:** filled to 3421 / 3379 g. The fork pair "step n slips in, n + 1 does not" is written on the
    spring and set on the robot (same interval both times; worst one full step apart, K16).
  - **Forks:** steps of **0.2 mm** = one print layer (step error 0.02 mm), **17 steps** per belt from the spring corners
    (`j1_v4.fork_range`), forks in 3 pieces per belt. Setting error ±9.6 % (limit 10 %).
  - **Hook:** 8 × 12 bar, 35 N at 18 mm → 5 MPa, printed on its side.
- **Amendment m2pre (review `REVIEW_2026-11-27_m2pre.md` L1/L2/L3/L5, 2026-11-27), J2:**
  - **L1:** the J2 inner sleeve is a plain tube with two bond-rib bands (no shoulder); a **separate loose printed spacer
    ring** sits between the inner rings. One axial locator per ring: lower inner on the floor boss, upper inner on the
    spacer, lower outer on the rotor lip, upper outer under the pusher. The dry fixture rings slide off upward.
  - **L2:** J2 stage 2 belt **900 × 10 mm** closed GT2 (852 is sold only in 6 mm); C 384.4 → intermediate at x −84.4,
    tail wall at −199.3 (the tail layout is relative to the intermediate, `l1drive_v1`). 100T/30T band **11.5 mm** (a 9
    or 10 mm belt fits). Sled travel ±4.0 (belt length ±1 mm assumed). Calculations at 10 mm (allowance 43.7 N).
  - **L3:** epoxy as a 0.1 mm film on the entry half of each band; 1 × 1 relief groove under each bore corner holds 2.9×
    the whole film (`j2_v4` check 'glue relief').
  - **L5:** J2 belts set like J1: weighed spring (hanging stand P29) + fork interval. Stage 2 fill 4674 g (5 kg scale, ≥
    5 l bucket), error ±7.8 %; stage 1 2864 g, error ±10.8 % against its **own tolerance 11 %** (`tensioner(tol=)`; T0
    aimed so the low end keeps the slack side, tight side 22.6 of 26.2 N). Forks 21 / 16 steps of 0.2 mm.
- **Amendment m2pre batch 2 (L4/L6/L10/L11, 2026-11-27):**
  - **L4 J2 spring cassette** (J1 pattern): springs in pusher pockets (1.5) and cap pockets; 3 temporary M3 screws
    through Ø7 cap holes into DIN 562 nuts in the pusher pull the cap onto 3 printed split tubes Ø6 × 2.0 (W 12.5, ≤ 139
    N). Cap screws **M3 × 10** (flange 4, seated 6.0 in a 6.7 mm insert hole; 9 turns engaged at first contact). Order:
    cap screws to contact → temporary screws slack and out → tubes out through the holes → cap home in two passes.
  - **L6 jack screws from geometry:** stage 2 **M4 × 40** (Ø5 tip pocket 2.4 mm in the stage-1 wall), stage 1 **M3 ×
    45**; least engagement 1 mm past the nut at the longest spring + slide spread, deepest tip at the shortest spring
    (`l1drive_v1`).
  - **L10:** L1 spars **2 × 483.8 mm** from one 1 m bar.
  - **L11 J2 intermediate** (D58 rule): pulley pair + lower 608 inner ring glued on the Ø8 g6 × 40 shaft on the bench
    (squeeze-out visible at the shaft end); lower outer ring glued in the sled boss; **upper 608 in a separate bridge**
    screwed to the legs (2 M3, clearance holes, the shaft aligns it), its inner ring sliding with 1.1 mm float. No glue
    passes a bearing; the bridge opens the belt replacement path.
- **Amendment m2pre batch 3 (L8/L9/L15, 2026-11-27):**
  - **L15 L1 spars Al 20 × 1.5** at y ±28 (was 16 × 1 at ±30): with the frame bending + torsion in the tilt budget (÷
    0.5 for the printed end blocks) the 16 × 1 frame gave 29.1 mrad > 25; 20 × 1.5 gives **23.9 mrad** (XY 0.143 of 0.15
    mm). Spar top stays 1.5 under the sled; the outer edge stays at ±38 (J2 fold-back clearance). +106 g on L1: masses
    are re-fed from the module 2 CAD (L16). The D33/D35 bulkheads and shear plate stay dropped: the two tubes carry
    bending and torsion (`j2_v4` §6).
  - **L9:** the J2 tube sits in a **plain glue bore Ø26.2** in Q02 (`socket_25_gap`, no ribs): ≥ 27 mrad of tilt room vs
    ≤ 18 mrad frame error → the L1 frame is bonded first without a jig, the tube later in the fixture.
  - **L8:** while Q01 cures on J1, a **small freezer bag of coins or rice** hangs on a short loop from the stage-2
    jack-screw head (a bottle would stand on the desk; window in grams from the module-2 CAD check 'Step G', real masses
    and the pad triangle, m2release M3/M10); the rotor is taped on its −60° pad and Q01's centreline notch sits over a
    **−60° arrow in the top plate rim** (P01 CAD change; done 2026-12-01: Q01 line on the hub top at 90° in the L1
    frame, P01 arrow at 90 − (−60) + 90 = **240° from +X** (J1 is measured from +Y toward +X; review m2release M1
    corrected a first arrow at 30°, which would have glued L1 210° off), r 48–63 outside the J1 housing flange; both
    checked for material and seen from above).
- **Amendment m2pre re-review (L22–L32, 2026-11-27):** J2 band glue filled **flush with the rib tips** (fills the
  0.20–0.35 bond gap), 1.5 × 1.5 relief grooves hold 3.3× the overfill (L22). J2 pusher r 22.2–32.4, 0.5 mm skirt gap,
  walls ≥ 1.0 (L23). MGN9C hole pattern in params; **M2 bracket in two parts** (base plate on the carriage first, upper
  bracket with the motor screwed on from above) (L24). Lower intermediate 608 outer ring **not glued** (sand-to-fit
  seat, point load), upper 608 glued in the bridge on the bench (L25). Stage tolerance cap 15 % (L26). Cassette clips
  with pull tabs through skirt windows, temporary screws M3 × 20 from a tip check (L27). Counterweight filled until all
  3 pads touch (L28). **Placement: 450 mm free behind J1** (L29). Spacer bore Ø35.2 (L32).
- **Amendment J2 bonding fixture drawn (2026-12-01, lesson E30):** the j2_v4 §6 layout could not reach the rings past
  Q02. Now: L1 stands upright on an Al flat bar 40 × 5 × 350 on the table; **T02 square block** (printed upright)
  touches Q01's pad annulus from below with three pads at r 26.4; **T03 V-block** is a C round Q02's +y edge (foot on
  the bar under Q02, arm over Q02's top) with one continuous **100° V** on both dry 6807s (printed on its side: V faces
  at 40°, no supports); a rubber band pulls the rings into the V; one F-clamp holds T03's foot on the bar; a **water
  bottle** on a string through the tail-wall jack-screw hole keeps the CG ≥ 5 mm inside the pads (window in grams from
  the module-2 CAD check 'Step C', m2fix X2). Checks (module-2 [14]): pad contact, ring contact, insertion paths (L1
  lowered onto T02, T03 slid in along −y), bar ≥ 10.8 mm from every arm part, balance window. +3 € (bar).
- **Amendment module-2 CAD step 4b (L19, 2026-12-01, `hardware/2_elbow/build_parts.py` [12]/[13]):**
  - **J2 home switch at the LOW end** (5° between soft limit and stop there; 1° at the high end): KW11 roller switch
    flat on a loose bracket Q15 (2 M3 into Q02 inserts, at −90° about J2, fitted after the belt); a lobe on the rotor
    body under the root presses the roller 1.9 mm (as J1). Pressed for J2 10…19°, released below the 20° soft limit.
  - **L1 cable path:** out of the J1 tube top into an open chamber in the Q01 hub (keyed C-shaped tie block Q18 at the
    j2_v4 tie height, one cable tie: J1 twist anchor), R 18 over, one straight 8.8° fall in a printed U duct Q16 between
    the spars (lid Q17 with snap skirts, hub cover Q19), R 18 up under Q02 through a stepped tunnel (flat bridges,
    upright print) into the J2 tube. The duct slides 10 mm along the slope into the Q01 chamber and is held by 2 M3 × 12
    from below into Q02 inserts. Lowest point of the L1 group **Z 110.8** (duct end under J2); the whole-arm sweep
    includes these parts (`hardware/2_elbow/l1_under_envelope.brep`): min 3.5 mm, unchanged.
- **Open for the CAD gate:** shell hatch for drive-deck access (B-22), belt insertion paths (B-20), lay comb (B-21),
  glue calendar (B-24), 3 mm rubber stack for J1 pads (B-19).


## D57 — Planner keep-out over the base; Z head and J2 drive at part level (2026-11-25, `hardware/system/build_system.py` V2–V4, `analysis/zhead_v1.py`)
- **Keep-out rule (firmware):** whenever the cup's XY lies over the base footprint (+15 mm), Z runs at the top of its
  stroke. Reason: with J2 folded toward the stop (163°), the cup at hover height (tip Z 84) hits the drive deck top (Z
  87); with Z up the worst clearance over the J1 × J2 grid is 9.9 mm (check `workspace sweep`). No board, tray or bin
  target lies over the base, so the rule costs no cycle time.
- **Z head** follows `analysis/zhead_v1.GEO`: the pancake sits on the plate back above the L2 spar block (21.7 mm
  clear), a 3 mm bumper under the carriage (no detent data for the 17HS08), and L2 spars in 25 mm head-block sockets.
- **L2 root:** the L2 spars sit in 30 mm blind sockets in a body printed with the J2 rotor and the 100T, on the upper
  flange top (as j2_v4). L1 spars run from the tail wall of Q01 into 30 mm sockets in Q02.
- **J2 sweep:** to the hard stop + 1° (pad squeeze); the head clears the L1 spar by 3.8 mm at 164°. The 3° overtravel is
  not reachable, because the post stops L2.
- **Amendment v2 (2026-11-26, review `REVIEW_2026-11-25_system_v2v4.md` S2-1..S2-18):**
  - Z head (`zhead_v1`): belt plane and motor at y −28 (all 4 motor screws in plate material, heads 1.2 mm clear of
    rail, carriage and strand); flanged pulley with outboard hub (shaft reach 18.5 of 20 mm); idler on a slotted sled
    pulled by an M3 screw (T0 4.3 N, pluck 87 Hz, cut 313 mm); bumper pads on printed ledges; quill Ø8 × 0.5 (PU 4/6
    hose inside).
  - J2 drive on L1 (`l1drive_v1`): 30T/72T glued on a rotating Ø8 × 40 dowel pin in two 608s that straddle both belts;
    M2 rail (100 mm stock) at y −20; jack screws pulled into DIN 562 nuts, DIN 9021 washers under the heads; L1 spars at
    Z 143.5 under the sled.
  - J2 stops: the L2 root's side faces hit the pads. The lower-stop post stands on the +x side, and the upper-stop pad
    sits on a finger over the lower stage-2 strand from a column outside the belt loop (contact r 52, stall 66 N, column
    4.7 MPa, overtravel 0.56°). Root socket walls are 3 mm (wall stress 2.2 MPa).
  - Power-down: the cup moves off the base footprint first, then Z parks low.
  - Open: the 852 belt is captive (open question 27).

## D58 — J1 drive deck v4.2 at part level (2026-11-26, open question #28, `analysis/j1deck_v1.py`, review `REVIEW_2026-11-26_j1deck.md`)
- **Intermediate:** the 90T/30T pair (one print) is glued on a rotating **Ø8 g6 hardened shaft × 60** (seller-cut) in
  two 608s that straddle both belts. The upper 608 sits in the cage arm, its inner ring glued. The lower 608 sits in a
  bolted foot, its inner ring sliding: 1.1 mm axial float (0.4 at the short print corner). No dowel pins and no bearing
  press (D56); J2 (`l1drive_v1`) uses the same 40 mm shaft.
- **Cage:** arm and wall are one print, hung from a carriage; the wall stands 3.4 mm outside the 90T flange.
- **Rail:** ONE 150 mm MGN9 rail with **two pre-mounted MGN9H** carriages (cage and motor hanger) on the plate
  underside, on the −x side of the belt line. Combined moment ratio: cage 0.33, hanger 0.51 of the halved rating ÷ 1.5.
  MGN9C would reach 1.0.
- **Stage 1:** 11.5 mm band at Z 17.2–28.7, which takes a 9 or 10 mm belt.
- **Motor:** face above the 20T hub and the Ø22 pilot; motor face Z 40.2, top Z 88.2 (+1.2 above the plate top, in its
  cut-out). Connector toward −y, which needs a plate bay (CAD).
- **Tension:** M4 threaded rods (DIN 976) cut 55 with a printed Ø14 × 6 knob (captive nut) glued on, turned by hand (≈
  0.04 N·m), at Z 97.0. Fully threaded: a part-threaded ISO 4762 M4 × 55 has no thread where the nut sits (re-review
  finding D17, not decision D17). DIN 562 M4 nuts (7 × 2.2), DIN 9021 washers under the knobs. Cage: nut in the post,
  spring beyond a fixed lug. Hanger: the pull is folded back over the motor so the deck ends at u 185, inside the base.
- **Typed carriage height removed:** `j1_v4` no longer types Z_CAR (E26); its check is now 'belts'.
- **Budget:** +5 € (≈ 253 €).
- **Amended 2026-11-26 (review j1cad G1–G18, `REVIEW_2026-11-26_j1cad.md`):**
  - J1 motor is a **38 mm** NEMA 17; motor top Z 78.2 (supersedes the 48 mm / top 88.2 above).
  - Both 608 outer rings are **glued in `bond_608_od` rib bores** (22.60, +0.30…+0.70), no press; the coupon's F1–F3
    test exactly that fit.
  - The shaft is set by the printed setting cup (P24) to ±0.3. A printed Ø11 spacer replaces the upper M8 washer, so
    squeeze-out stays off the seal.
  - Deck screws: rail M3 × 8 ×7, carriages M3 × 5 ×8 (j1cad2 H4), motor M3 × 6 ×4, foot M3 × 10 ×2.
  - Print orientations are binding (`PRINT_ORIENT`, lesson G6). The cage prints upright with tree supports under the arm
    only.
  - The whole-arm sweep uses the J1 CAD envelope (`j1_fixed_envelope.brep`): min 3.5 mm.
  - Budget +0.5 € (≈ 254 €).

## D59 — Power architecture: one 24 V brick, two bucks (2026-12-01, risk R5, `analysis/power_v1.py`)
- **One external 24 V 5 A brick** feeds the three TMC2209 (J1, J2, Z). **LM2596 24 → 12 V** for the pump, **LM2596 24 →
  5 V** for the Pico 2, the 5–6 V vent valve, the opto and the switches. Pump and valve on logic-level MOSFETs with
  flyback diodes. No mains inside the base.
- Worst instant (all motors at peak power, pump and valve on): **2.8 A** of 4.0 A (80 %). A **1000 µF / 35 V** capacitor
  at each driver keeps the braking pump-up bound at 26.9 V ≤ 28 V (the 100 µF of the carrier boards alone would not).
- 5 A blade fuse after the DC jack, rocker switch, one star ground. Supersedes the "12 V brick" in D22 and in the D57
  base interior layout, and the pump PWM from 24 V in D46 (a 12 V pump at 50 % PWM sees 24 V peaks). Budget +3.5 € (≈
  257 €).

## D60 — Vacuum grip: bellows cup Ø10, grip confirmed at 21 kPa (2026-12-01, risk R2, `analysis/vacuum_v1.py`)
- The tip of the arm accelerates up to **22 m/s²** sideways on the fastest tray → board legs. With µ 0.4 on the cup lip
  and SF 2, a 6 g Yunzi needs **1.02 N** of grip. The cycle's old threshold (6.5 kPa, "3× the stone under 2 g") ignored
  the sideways load: 0.33 N.
- **Bellows cup Ø10** (effective Ø8): its lip takes the ≈ 1 mm sag of the Yunzi dome; a flat Ø10 cup leaks, a flat Ø6
  holds too little. The firmware confirms the grip at **21 kPa** on the vacuum sensor before lifting: +55 ms per pick,
  **1.91 s per stone** mean (was 1.86; target 2 s). Steady pump vacuum (≈ 40 kPa, assumed) gives 2.0× the demand.
- Release through the vent valve ≈ 46 ms (cycle assumes 80).
- **Acceptance:** the bench test in `results/vacuum_v1.md` §4 with the real pump, valve and cups. Stone shapes, cup
  sizes and pump vacuum are assumptions until then.

## D61 — J1 frame fixed in the system checks; placement rule 400 mm + firmware back wall (2026-12-01, review m2release M2)
- **One conversion:** `params.l1_polar(j1) = 90 − J1` (J1 from +Y, clockwise; FreeCAD revolute angle = −J1). The system
  sweep, the back-reach rule and the linked assembly used J1 as a polar angle (mirrored); all now go through it. The
  assembly puts L1 along +Y at J1 0, the J1 limits are [−170, 60] in FreeCAD's sense, and a new check finds the Q01 glue
  line and the P01 arrow as engraved floors in the two CAD files: both at 240° at J1 −60° (closes the M1 cross-check).
- **Interference sweep** now covers the hard stops plus the 8.2° pad overtravel (J1 −68.2…178.2°): min 3.9 mm (limit
  3.0).
- **Back reach:** the commanded poses (361 board points, tray picks, bin drops, park, the J2 homing sweep) reach **366
  mm** behind J1 (right bin drop). The hard-stop box reaches 603 mm, only if the arm is pushed there by hand.
  **Chosen:** placement rule **400 mm** behind J1 (210 mm behind the base; was 450 / 260), enforced by a **firmware back
  wall** J2 ≥ f(J1) (`back_wall.json`; restricts J2 only above J1 135°). Rejected: a rule from the hard-stop box (603
  mm: the robot could not stand near a wall) and narrowing J1 mechanically (the right bin drop needs J1 159.3°).
- **Homing order** Z → J1 → J2: f(J1) never falls as J1 grows (1° grid, checked), so homing J1 with J2 unknown stays
  inside the wall from any parked or commanded pose. Park pose J1 150°, J2 160° before power-off. Manual: fold the arm
  before switching on if it was moved by hand.

## D62 — Cup stack: bought spring plunger in a printed cage, fin + slotted opto (2026-12-01, module 4, `analysis/zhead_v1.py` §Cup stack)
- **No Al quill.** The bought stack (bellows cup 16 + plunger 49 + fitting 15 above the plunger) fills 80 of the 105 mm
  cup drop, so the cup hangs from a **printed U-channel cage** on the slider: one print with the slider, no tube to cut,
  no glue step (D55). The PU 4/6 hose rises from the fitting through a Ø8 hole in the slider (14 mm of free hose at full
  stroke).
- **Plunger:** M10 × 1 body, M5 female both ends, 10 mm stroke (Schmalz FSTIm class; generic copies). The **upper nut is
  screwed flush with the thread end** on the bench; the plunger slides into the cage from the open front; the cage walls
  hold the upper nut's flats while the lower nut is tightened from below. The flush nut fixes the plunger height without
  measuring.
- **Touch-down sensor:** a printed collar with a radial fin is clamped under the push-in fitting (1 mm floor: 3.8 M5
  threads engaged); the fin points to the cage's open front. A **front plate**, screwed on last, closes the U (a box:
  stiffer), guides the fin in a 2.6 mm slot (keeps the plunger from turning) and carries an **LM393 slotted opto
  module** whose fork straddles the fin (digital out, no soldering of resistors). The fin cannot enter a side-wall slot
  when the plunger slides in from the front, hence the front. The cage's back wall sits 8.4 mm behind the axis: the
  upper nut's corners point back (16.2 mm across corners). Rejected: a round flag (a fork opto cannot see a
  rotation-free circle: the 5 mm slot admits only 1.3 mm of a Ø6 rim), a reflective TCRT5000 (analog, ambient light), a
  Hall switch (hysteresis of mm).
- **Numbers:** trigger after 2 mm of plunger travel; Z stops in 2.8 mm at full speed (300 mm/s, 20 m/s², 2 ms), 5.2 mm
  of stroke left; fin 2 mm past the beam, 1.5 mm a side in the slot; 20 N sideways at the cup → 5.8 MPa at the cage root
  (U only); belt clamp 20 mm on the slider, 4.75 teeth per end (head plate +8 mm at the top). Moving Z mass 77 g (was
  61).
- Vendor sizes (plunger, fitting, cup, opto) are typical listings in `params.py`.

**Amendment (2026-12-01, no measuring of bought parts):** the head takes any part that matches the shop spec in the
order list; nothing is measured. Why the head tolerates this: the M10 nuts set the plunger height on its own thread (any
thread ≥ 15 mm long works); the M5 fitting and cup only screw into the plunger; the opto board hangs on one M3 screw in
the front-plate standoff (any 5 mm-slot LM393 module); the M2/M3 insert holes follow the coupon's insert rows. A part
that still does not fit costs a reprint of one small part (H05 collar 1 g, H07 front plate 3 g), never a measurement.

## D63 — Hobby-grade, not industrial: simple clean solutions, reprints are cheap (2026-12-01)
**Decision:** v1.0 is a hobby model that must work well enough, not perfectly. Easy printing and easy assembly stay
requirements; everything else is kept minimal.
- Acceptable on purpose: squeezing a screw a little, drilling a hole slightly wider by hand, imperfect but working
  geometry. A part that does not fit is reprinted (cheap); the design does not chase that case with extra features or
  checks.
- Bought parts are chosen by shop spec, never measured (D62 amendment); the fit coupon is the only measuring task.
- **Cables run loose or zip-tied** for v1.0: no cable ducts, clips or routing checks in new modules (M3–M6). The M2 duct
  already built stays as it is; the vacuum hose rides with the cables.
- Checks: only those whose failure changes a part, a purchase or a build step (docs/design/95 §5): interference, the
  motion
  sweep, print size/orientation, insertion of the main assemblies. No new checks for second-order details.
- Reviews: one independent review per module stays, batched: M3 + M4 together, M5 + M6 together, 10–15 min
  scope each; only Blockers/Majors that change a part are fixed before printing.
**Why:** v1.0 is a hobby model. Over-engineering costs builder time and delays a working robot. Builder time and
finishing soon outrank completeness (D55).


## D64 — Base electronics: one zip-tie tray in the right bay; unplug = off (2026-12-01, module 5, D63)
- **E01 tray** (19 g, `hardware/5_electronics/build_parts.py`) drops into the free right-hand bay of the base shell,
  located
  by the partition, the side and rear walls and notches round the two top-plate bosses; feet let cable ties pass under
  it;
  double-sided tape holds it down. A 10 mm slot grid takes any board, pump or valve size: nothing is measured.
- Layout (typical sizes, all checked to fit under the top plate): perfboard 5 × 7 with the Pico 2 and 3 TMC2209 in
  female
  headers at the rear (USB to the rear port), 2 × LM2596 (12 V pump, 5 V logic/valve) along the partition, 2 MOSFET
  modules
  along the side wall, vacuum sensor and vent valve in the middle, the pump at the front; hose and cables leave by
  the partition notch.
- **No power switch:** unplugging the 24 V brick switches it off (the 5 A inline fuse stays). Wiring loose / zip-tied
  (D63).

## D65 — Z idler: a 5 mm-bore kit idler on an M5 bolt (2026-12-05, module 4, D63)
- Common GT2 kits include 20T idlers with a 5 mm bore, and the MGN7 150 rail with an MGN7H carriage is a stock item, so
  the Z drive needs no special parts. The idler (Glarks kit) rides on an **M5 × 30** bolt. The bolt passes through a
  5.5 mm slot in H01 and **cuts its own thread** in a 4.2 mm hole in the H04 sled (7.2 mm engaged; the only load is the
  belt tension, tens of N). The sled has no insert for it.
- Why M5 × 30 (2026-12-05 bench-parts check): M5 × 25 leaves only 4.5 mm of thread for an 11 mm idler. Use exactly one
  1 mm washer; two push the idler off the belt line.
- Pull screw moved 1.5 mm outward (BY + 6.5) to keep wall between the two holes. All head checks pass; H01 and H04
  reprint
  only if already printed (they were not).
- Bench-parts check (`hardware/4_head/check_bench_parts.py`, 2026-12-05): the head assembled with kit parts over
  every typical listing size (spare NEMA 17 body 34–48 / shaft 20–24, kit pulley 16–17.5 long with Ø16–18 flange, kit
  idler
  8.5–11 wide): 16 of 16 fit. **Firmware:** Z soft top limit 1 mm below the mechanical top (a Ø18 pulley flange passes
  the
  slider at 0.4 mm there).

## D66 — Printer fits set from the coupon caliper readings; hand tests dropped (2026-12-08, modules 1–2, D63)
- The caliper readings of coupon plate 1 (A–D, 6 readings each) and the head's small holes (H10) are enough: the
  hand tests (push a 6807 in / over, sanding test, F1–F3) are dropped. `analysis/coupon_fit.py` derives the corrections.
- Plain diameters print as assumed: large holes (B) and small holes (H10) DELTA 0; plain bosses (C) print 0.07 smaller
  than
  assumed → `boss` +0.07, so the sand-to-fit bands print over 35.00 again.
- The bond ribs print ~0.1 mm/side short (A tips 47.44 against 47.08 expected; D tips 34.74 against 34.92): `rib` −0.30
  (full value −0.36) and a new `rib_boss` +0.02 on top of `boss` (full +0.18). Both are deliberately short of the full
  value
  so a taller, truer-printing rib can never become a press: predicted tips 0.13 (bores) / 0.17 (bands) clear of the
  ring,
  worst band tip a 0.14 hand push. Centring error ≤ 0.09 radial, held by the epoxy (hobby grade, D63).
- Modules 1 and 2 re-exported with these values and released for printing. Not measured (plate 2: threads, GT2, Ø25 /
  Ø16
  tube bores, inserts): keep the assumed values; any misfit is a reprint of one part.

## D67 — Base hardware model: four placement fixes found by drawing every real fastener (2026-12-08, module 1, D63)
`hardware/1_base/build_assembly.py` replaces the simple screw bodies by real screws, washers, nuts, sleeves and inserts
and checks overlap and thread length for all 45 screws. It found four clashes the part-level checks could not see, fixed
in `build_parts.py` (all checks pass, STL/STEP re-exported):
- the outer lug screw ran into the rear corner plate-bolt boss, with no room for its nut: lug screws now ±6.5 from the
  lug
  centre (was ±10), rear-right plate bolt (105, −180) → (105, −168), rear-left (−105, −180) → (−75, −180) (at y −168 it
  met the deck rail);
- the lug's gusset ribs leave no room for a wide washer under the head: DIN 125 M4 outside, DIN 9021 M4 only inside;
- the stop block's 185° ear was fused after the anchor's M3 insert hole was cut and half-filled it: holes now cut last.
Changed parts: P01, P02, P08 L/R, P16. Also: the deck may not all go on before the rotor. Rail, carriages, motor hanger,
stop block and knobs can (path free, above the rotor bottom while the plate rests on the 38.5 mm legs); switch, anchor,
cage and motor cannot. The guide orders the steps so that 1–11 need no Ø25 tube.

## D68 — Module 2 hardware model: switch screws M2 × 12; tail drive waits for the fixture (2026-12-08, module 2, D63, H11)
`hardware/2_elbow/build_assembly.py` draws the 41 screws and 27 inserts the module 2 build only listed, each head on the
real face of the part it clamps, and checks overlap, thread length and the J2 sweep (all pass). One finding: the KW11
switch's M2 × 8 self-tappers pass its 6.4 mm body and bite only 1.6 mm into Q15; now M2 × 12 (5.6 mm, inside the 8 mm
pilot). No printed part changed. Shared code: `hardware/lib/hwlib.py` (fastener shapes, insert finder) and
`tools/docgen/guidelib.py` (guide page pieces). Elbow guide order: steps 1–7 need no aluminium tube (bench jobs, the L1
rail); the heavier tail drive waits until the J2 axis is glued in the fixture, so L1 balances as the fixture expects.

## D69 — Whole-robot assembly with every fastener; module 5 boards moved off the lug nuts; head on the pancake (2026-12-08, D63, H11)
`hardware/system/build_assembly.py` now links the hardware-complete documents of modules 1, 2 and 4, the real L2 spars
(module 3) and the electronics tray (module 5); the system-model L2/head placeholders are gone. New checks: L2 spars on
both J2 root socket axes, 28.7 mm deep, 13.3 mm clear of the J2 cap screws (module 3's hardware check: it has no
fasteners); no clash between modules in the display pose (all pass). Findings, fixed:
- module 5's tray notch was a typed copy of the old plate-boss position (D67 moved it): now read from the shell's
  inserts;
- the right lug's nylock nut and screw tip (never drawn before) sat where the Pico perfboard and an LM2596 were laid
  out:
  perfboard along the partition (USB still at the rear port), LM2596 boards in front of the lug screws; module 5 now
  checks
  against the hardware-complete module 1 document. E01 itself is unchanged except its notch;
- the head's hardware model drew the 40 mm bench motor, but the build uses the 20 mm pancake (D46): now the pancake,
  M3 × 6 without washers, 3.0 mm in its thread.

## D70 — System review 2026-12-08: layout single source, bin drop, braking, release (docs/reviews/REVIEW_2026-12-08_system.md)
- `params.LAYOUT` (board, grid, picks, trays, bins, hover) is the one source of the table layout (H12).
- **Bin drop at (±290, 10)**, inside the bin: J1 149° (the bin centre needed 159.3°, 0.7° from the soft limit).
- **Board placement window −6.1 / +3.5 mm** about d = 100 (near row J2 160.8 vs 162; far corner 23.3 vs 20). The J2 low
  soft limit stays 20°: the released module 2 home cam needs the lever released ≥ 1° below it. Setup rule in
  docs/design/90.
- Braking: the arm's 1.23 J worst-leg energy is dissipated by the J1/J2 windings over the deceleration (≈ 6.7 J): no bus
  pump-up; the 1000 µF per driver stays as a margin. Vent release 62 ms (choked then subsonic), budget 80 ms.
- L2 side CAD (every screw): 592 g, first moment −6 %, Izz −8 % against the cycle model → 1.91 s stands.
- **Range of motion with every part (`hardware/system/check_motion.py`):** all targets clear (7.1 mm at travel), the D57
  keep-out
  (cup over the top plate +15 mm → Z up) covers every travel-height contact and holds no target. The only sub-3 mm gap
  at the
  top of the stroke is the head's M3 tensioner screw over the top-plate M4 heads (≥ 2.15 mm, no contact) at J2 ≥ 162°,
  which
  only J1 homing with J2 unknown can reach: accepted, no part change.

## D71 — Code organised for contributors before the public release (2026-12-10, CONTRIBUTING.md)

How the code is organised: [CONTRIBUTING.md](../../CONTRIBUTING.md).

- Modules 1, 2 and 4 are split into `<name>_parts.py` (geometry; `build()` returns a `PartsDoc`), `<name>_checks.py`
  and the entry `build_parts.py`; `build_assembly.py` imports the parts module instead of re-running the parts script.
  Module 5 and the fit coupon use the same `PartsDoc`. The shared library is two documented packages (`params/`,
  `cadlib/`); the calculations import without side effects.
- A cleanup must not change what the design computes or builds: every step was checked against the check reports from
  before it and the test baselines (geometry fingerprints, design inputs), and got an independent review. The
  single-source test also scans import aliases and the assembly scripts.
- The range-of-motion check (`hardware/system/check_motion.py`) sizes its J1 worker pool from the free cores and memory
  (it was fixed at 6: 41 min; 18 workers: 28 min, same report).
- Module 2's 530-line `run_checks` is split into one function per check block (`check_01_print_size` …
  `check_16_feeler_forks`); each says in its docstring which values it takes from earlier blocks and passes on.
  Same report, line for line.

## D72 — M2 pilot holes from one value; release checks (2026-12-11, test-gap review)

- **P07 switch holes Ø2.2 → Ø1.8.** The KW11 home switch on P07 hangs on 2 × M2 × 12 that cut their own thread, but
  P07 drew the holes Ø2.2: a 2.0 mm screw cuts almost nothing there (Q15 on module 2 already used Ø1.8 for the same
  switch). Both brackets now read `params.cad("tap_m2")` = 1.80 (prints ≈ 1.65, the same rule as `tap_m5`). Found by a
  hole-by-hole audit of every screw after the builder asked about the head's M2/M3 holes. Only P07 changes (+21 mm³);
  a P07 printed before this date: reprint it (7 g).
- **H02 is right as drawn:** its 4 carriage holes are Ø2.4 M2 clearance (Ø4.4 counterbore in front for the head, which
  looks like an M3 hole) for the 4 × M2 × 8 into the MGN7H carriage; its 4 M3 inserts are for the clamp H03 and the
  front plate H07.
- **New tests** (`tests/README.md`): every hole fits the screw or insert in it (clearance, insert, sleeve,
  self-tapping: `tests/screw_holes.py`); the committed `.FCStd`, STL, 3MF and STEP files equal what the scripts build
  today, and so do the committed check reports; the CAD fingerprint carries the centre of mass; a crashed calculation
  fails the run; `coupon_fit.py` runs; the speed target and the cable checks have mutation tests, matched by exact
  check name; no `/usr/` paths in code (font and FreeCAD's Assembly module found on any OS).
