# Lessons learned — design checklist (read before every design or calculation)

Every item below is a real mistake that was made, or nearly made, in this project. Each row gives the mistake, the
rule that prevents it, and where it was found. Sources are review findings (for example "review F6" or "REVIEW v41
P1", recorded in `docs/reviews/`), decisions (Dnn, in `91_decisions.md`) or the check or script that caught it.

**Before you finish any module, go through this list and confirm each item that applies in the module's check report
or calculation report.**

## A. Joints and torque paths
| # | Mistake | Rule | Source |
|---|---|---|---|
| A1 | Torque between printed parts went through drive dogs with 0.1 mm clearance (backlash ±4.4 mm at the tip after a slip) | **No clearance features in any torque path.** Use steel dowels (light press into drilled holes, or bonded), integral parts, or a clamp with a verified friction margin ≥ 3× at **stall** torque | D32, review |
| A2 | Pulley centred via clearance features (dogs, bolt holes) → eccentricity up to 0.15 mm | **Pulley teeth must be concentric with the bearing journal by construction** (integral part); verify run-out ≤ 0.05 mm with a dial gauge | D32 |
| A3 | Dowel ring at r 15 placed without checking the bearing bores (it cut through the J2 journal) | **Before placing any feature on a rotor, list every bore it must pass through** (rotor inserted from below → everything above must pass the smallest bore). Check the wall thickness to the bore and the journal (≥ 2 mm) | review F6 |
| A4 | Interface sleeves seated on inserts → the faces were not clamped, and the sleeve tolerance became rocking | Clamped joints: sleeves **0.1–0.2 mm shorter** than the plastic stack; otherwise dowel-locate and accept no friction | review F23 |
| A5 | Spar tubes held only by a clamp or a bolt (radial play → lost motion) | Tubes in printed sockets: **epoxy-bonded** + cross bolt at the low-moment end | review F7 |
| A6 | Unclamped spring-tensioner slides in printed slots: the strand-tension difference pushes the slide sideways and reverses with every accel/decel change (review P1) | **A tensioner slide is in the torque path sideways**: guide it without lateral clearance (bought rail) or clamp it with friction ≥ 3× the lateral push and count the clamped thermal drift | REVIEW v41 P1 |

## B. Preload, creep and springs
| # | Mistake | Rule | Source |
|---|---|---|---|
| B1 | Hand-snugged bolts on bare PETG (25–52 MPa → creep → play) | Metal compression limiters, or **spring-maintained** clamp force; PETG sustained pressure ≤ 5 MPa | D27 |
| B2 | Spring stack with 0.2 mm working travel vs 0.08–0.14 mm realistic settling | **Size the spring travel ≥ 3× the expected settling**; tabulate force vs settling (0 → 0.14 mm); add a re-set after 48 h | review F1 |
| B3 | Assumed settling "0.04 mm is conservative" without adding up the creep paths | **Sum every PETG element in the preload loop** (tension spigots, seats, inserts, thermal) before choosing a settling allowance | review F1 |
| B4 | Thin DIN 9021 washer assumed to spread a disc-spring edge load | Concentrated loads on PETG: **2 mm hardened washer**, or seat springs on steel | review F17 |
| B5 | Preload requirement left out a load (the belt hub moment at J1) | **List every tilting moment on a bearing pair** (gravity × 2, belt hub loads, misuse push) before sizing preload | review F16 |
| B6 | The rotor joint was checked for bolt-head pressure only; the permanent spring preload pulling on 4 M3 inserts (3.3 MPa knurl shear, along Z = on the layer planes) was missed by author and reviewer | **Every element in a permanent preload loop gets a sustained-stress check**, inserts included: knurl shear F/(π·d_hole·L) ≤ 1.8 MPa when pulled along Z | j1_v3 §1 |
| B7 | v3 put an M3 cone-point set screw on a DIN 2093 spring with a Ø3.2 bore: the thread passes the bore and the screw lands on the washer, making a rigid preload with no spring. The CAD drew the screw as a Ø3 cylinder standing on a Ø6 disc, so no check could see it | **Every load-transfer contact is checked against the real mating dimensions** (thread major vs bore, cone reach vs stack height, head vs washer spread). Model vendor parts at their real shape where they transfer load | j1_v3 §3, CAD [8] |
| B8 | "A quarter turn past contact" was written for 2 springs in series without dividing by the series count: 131 N instead of 210 N | **Setting instructions in turns are computed in the script** (n_series × s / pitch) and fed to the manual as macros; prefer "flat, then back off X°" (a defined start point) | j1_v3 §6 |
| B9 | v3.1 put a steel column in parallel with a printed span "0.05 mm longer, creep closes it": the printed span creeps only ≈ 15 µm, so the steel never took the load, and the shims would have clamped the rotating 6808 inner ring | **Parallel load paths: the stiffer/longer member takes the load. Compute which one carries it (elastic + creep vs the gap, with print quantisation G4), and design for that one.** Check every stationary part against rotating rings at their real radii (land_i/land_o) | review V1, V2 |
| B10 | Preload checks done with nominal DIN 2093 dimensions: with t −0.06 and Di +0.12 the cone tip reached the plunger before "flat" (≈ 360 N vs 594 N, no symptom) | **Run every spring/stack check at the tolerance corners** (t, h0, Di, screw point), and prefer a setting method that measures the actual springs (contact → flat → back off a fraction of the measured angle) | review V4 |
| B11 | "Turn to flat" with no torque limit: past flat the stack is rigid, so the user's torque goes straight into the insert (6–10 MPa) | Every "tighten until it stops" step gets a **torque or grip rule** and a computed over-torque check | review V7 |
| B12 | v3.2 fixed the 6808 outer ring in crush ribs and bonded the inner ring to the journal: the "floating" bearing became a second axial path in parallel with the printed preload faces (B9 again, one level down) | A floating radial bearing must be **axially free on one ring**: the ring with the stationary load gets a slide fit (plain bore), the other ring is located. Ask for every bearing: which ring is fixed axially, and by what | review W5 |
| B13 | Preload pockets set one at a time, once: every later pocket unloads the earlier ones through the shared flange, so the first ones end low (pass 1: −5 %) | **Coupled adjusters are set in two passes** (or iterated); the script models the sequence (`j1_v3.sequential`) | review W15 |
| B14 | A support-printed face (bedding ~100 µm) carried the preload; the settling sum used 40 µm | Faces printed on support are **lapped flat** (and checked) before they carry preload, or their real bedding goes into the settling sum | review W10 |
| B15 | The wave washer was chosen from a datasheet whose rate × free height did not match its "flat" load, and its working point was past the elastic range (review Z4) | **Spring data must be self-consistent and sourced**; compute rate, block length and stress from the wire (EN 13906-1) and prefer a soft spring whose force barely depends on the stack | REVIEW v11 Z4 |
| B16 | The preload stack counted the tube and one printed height but not the bearing widths, web, pusher and plays (review Z3) | **List every part in the preload loop**, compute W at all corners incl. spring L0/rate tolerance and settling; keep stationary parts (tube, sockets) out of the loop where possible | REVIEW v11 Z3 |
| B17 | J1 v4 used the upper slide bore on the outer ring although the outer ring carries the circumferential load there | **Assign the loose ring by load direction per joint**: point-loaded ring may slide, circumferentially loaded ring is fixed (crush ribs or compound) | REVIEW v11 Z5 |
| B18 | A floating (sliding) ring was assumed to pass the full spring force; under its radial load it sticks with μR (24–40 N at J1, review P3) | **Subtract μ·R of every sliding preload element** from the minimum preload; grease it | REVIEW v41 P3 |
| B19 | "Inner ring carries a point load" was claimed while a stationary belt load of similar size acted on the same bearing (review P4) | **Compare the rotating and the stationary radial load per bearing over all poses** before choosing the loose ring | REVIEW v41 P4 |
| B20 | A printed pusher ring loaded 5.7 mm outside its foot was never checked (21–30 MPa, review P5) | **Every printed part in a preload loop gets a stress check** (ring eversion for pushers) | REVIEW v41 P5 |
| B21 | The J1 preload passed only with the ideal music-wire spring; the stainless marketplace spring left 9 N (review B-7) | **Check every spring stack also with the substitute a builder will get** (material, L0 tolerance) and give an acceptance test that catches the coil count | REVIEW v42 B-7 |
| B22 | The J1 nut could not reach its thread: the free spring length put the nut 4 mm above the collar, so the builder had to hold 100–150 N down during the epoxy pot life (review S1) | **Compute every assembly travel under spring load from the free length:** thread or screw engagement at first contact, the force needed to get there, and who holds it; pre-compress on the bench (cassette) if > 20 N | REVIEW v42b S1 |
| B23 | Caliper and coil-count acceptance passed springs with −31 % rate: the sensitive quantity (d⁴/D³) is below caliper resolution (review S2) | **Accept a bought part by measuring the quantity the check depends on** (force on the kitchen scale, not dimensions), with the threshold computed from the worst stack corner | REVIEW v42b S2 |
| B24 | A rib-centred glued ring was counted at the nominal rib clearance (0.04 radial), not at clearance + print scatter (0.08), and only one of several rib-glued rings was counted (review v42c R1) | **Count every rib- or clearance-located part at its worst printed clearance, and list every such part in the chain** | REVIEW v42c R1 |

## C. Belts and drivetrain
| # | Mistake | Rule | Source |
|---|---|---|---|
| C1 | Printed 20T/24T driver on an M8 axle (1.1 mm wall, no room for the spacer) | Check **root diameter − bore ≥ 4 mm** and that every spacer/axle passes the bore | D30 |
| C2 | Pretension 15 N with peak pull 22–27 N → slack side nearly unloaded | **Slack side ≥ 5 N at peak dynamic torque** (T0 − Fe/2); size the pretension per stage | review F5 |
| C3 | Used e/R as the eccentricity error (2.5–16× too high) and then claimed a calibration table would fix it | Use the **two-strand model** (`belt_te.py`); never rely on a calibration you have no way to measure | belt_te, review F3 |
| C4 | Free span taken as 0.95·C; pluck frequency from C | Exact free span **√(C² − (R − r)²)** everywhere | review F15 |
| C5 | Shrink error computed with the small-pulley wrap on the big pulley | Big-pulley wrap = **360° − small wrap** | review F13 |
| C6 | Unsupported claim "tooth jump needs 4–5×" | **No load-capacity claim without a source or a calculation**; otherwise mark it as an assumption | review F5 |
| C7 | Belt caps chosen from a typed "≈ 40 N working" and rigid jack screws: one turn changed the tension by 74 N, 10 K by several N (review Z6) | **Use a sourced allowable tension** (SDP-SI/Gates) as the tight-side limit, and **tension through a spring** so a screw turn is a few N and drift is absorbed | REVIEW v11 Z6 |
| C8 | Pass/fail on the belt tight side with 1–2 N margin while the pluck setting carries ±10 %; collinear stages loaded each other through a floating block (review P2/P11) | **Put the setting tolerance into T0** (slack at −10 %, tight at +10 %) and do the force balance of every floating part with all belts on it | REVIEW v41 P2/P11 |
| C12 | The J2 852 mm belt was picked from a 6 mm stock list and then specified 9 mm wide: 852 is not sold in 9/10 mm (review m2pre L2) | **Pick a belt length from the stock list of the width you buy**, and give the band room for the next width (9 → 10 mm fits an 11.5 band). Record the shops that list it. |

## D. Dynamics, stiffness, accuracy
| # | Mistake | Rule | Source |
|---|---|---|---|
| D1 | Modes computed per joint (uncoupled) → 10.5 / 11.7 Hz instead of a coupled, pose-dependent 8.4–11.5 Hz | **Multi-link arms: always use the coupled mass matrix** over the pose range and the stiffness range | review F4 |
| D2 | J2 torque without the coupling term M12·q̈1; no Coriolis term | **Full inverse dynamics** (M(q)q̈ + C(q,q̇)), maximised over poses and signs | review F5, F11 |
| D3 | Accuracy budget missing homing repeatability, socket play, interface rocking | Budget checklist: **compliance × friction, microstep, thermal, homing, every joint play, link deflection variation, eccentricity**; random vs systematic; report linear worst case **and** RSS | review F2 |
| D4 | Conclusion text hard-coded ("closes at ≤ 0.05 mm") while the numbers said it didn't | **Conclusions are computed from the numbers in the script**, never typed in as prose ahead of the result | rev 2 |
| D5 | Two-tube frame with "rigid" bulkheads assumed | Printed parts are not rigid: apply a knock-down, or use a shear plate / closed section | review F10 |
| D6 | Stepper stiffness at 50 % current while firmware may drop the hold current | State firmware assumptions as **rules** (IHOLD = IRUN) | review F18 |
| D8 | "Cables unclamped along the L1 channel" was counted as torsion length for J2, but that run is perpendicular to the J2 axis: rotating J2 bends it, it does not twist it | **Torsion length is only the cable length coaxial with the joint axis.** For more rotation than the bore allows, use a clock-spring (loose spiral) or a rolling loop | v1.0 integration |
| D7 | Tram arm: a 4 mm flat bar (0.91 mm/N) read with a hand-pushed caliper depth rod: the measuring force alone bent it more than the tilt to be measured | **Measuring tools get a stiffness check:** compliance × variation of the measuring force ≪ resolution; use a dial gauge (constant force) on a stiff arm | review W2 |
| D9 | The J1/J2 tilt budget counted bearings, rings and the fixture but not the L1 frame (two spars) that carries the L2 moment between them: adding it broke the budget (29 > 25 mrad) and changed the spar size (review m2pre L15) | **Every structural member between two referenced axes is a budget term** (bending + torsion under the real load, D5 knock-down for printed ends). Walk the load path from axis to axis when writing a tilt or accuracy budget. |

## E. Geometry, CAD and assembly
| # | Mistake | Rule | Source |
|---|---|---|---|
| E1 | Bearing captured between two lips (not insertable); clash checks can't see this | **Insertion-path check** for every bearing, rotor and motor (`build_*.py` check [5]) | module 1 v2 |
| E2 | Insert (5.7 mm) in a 5 mm flange | **Check insert length ≤ wall/boss depth − 1 mm.** *Exception (m2release M6):* a through hole in a plate ≥ insert + 0.3 mm, when the insert is set with the part on a flat tile (manual) so it ends flush and cannot bulge out below; checked in the CAD | module 1 v2 |
| E3 | Home cam in the belt plane / switch bracket hitting a boss | **Swept clearance over the full joint range** for every rotor | module 1 v2 |
| E4 | Z values and dimensions duplicated between CAD and physics scripts (drifted) | **Single source of parameters** imported by CAD, physics and BOM | review F14 |
| E5 | Cable twist ±105° over 80 mm (±1300°/m) | Twist rate ≤ 300°/m: free length ≥ 300 mm, torsion-rated cable | review F8 |
| E6 | No hard end stops were planned | Every revolute joint: **mechanical end stops** outside the soft limits | review F9 |
| E7 | CAD self-check measured a bore/OD with a point probe (`distToShape` from one point) and picked up a neighbouring feature (rib flank, base disc) → false FAILs, which could equally have been false passes | Geometry checks measure **inside a thin slice** at the height of interest (common with a slab), never from a bare point in 3D | fit coupon |
| E8 | Manual told the user to scale whole pulley parts +0.4 % in the slicer: that also scales the 608 bore (P05) and, in v3, the integral Ø40 journal → both fits break | **Shrink compensation of teeth goes into the CAD tooth profile only** (`gt2_pulley(scale=params.GT2_SCALE)`); never scale a part that carries a fit | v3 manual |
| E9 | CAD check "dog to block" measured the constant axial gap from the hub ring to the block bottom, not the dog's distance to the block face, so it could never fail (the same class of mistake as E7) | **A clearance check measures exactly the intended pair**: extract the feature solid (the dog alone, the block region alone) and test it at the worst pose (stop + computed deflection) | CAD [7] |
| E10 | Squaring by a dial gauge on the plate reading a face that turns with J1: a rotating face maps onto itself, so the gauge sees only face run-out, never the axis tilt | **A measurement must change with the quantity it checks.** Axis tilt: tram a point on the rotor against a fixed reference (table) at several angles | review V3 |
| E11 | Fits checked with the CAD diameter instead of the printed range (bias + scatter): journal and close holes could be interference | **Fit windows are checked on the printed range** (CAD + bias ± scatter) at both ends; a window narrower than the scatter band is redesigned (clearance + bond, or ribs) | review V5, V6 |
| E12 | Three close-fit pins on three hand-set rods: 6 constraints where 3 are needed, binds when squaring | **Count constraints** (exact constraint): one locating feature per DOF; the rest are clearance + clamp | review V6 |
| E13 | 3-fold symmetric bolt patterns let a part go on 120° wrong (flange vs stops, housing vs stop block) | **Poka-yoke:** parts whose angle matters get an asymmetric pattern or a mark that only fits one way; CAD check for pattern symmetry | v3.2 author |
| E14 | The axle jack screw was drawn as a bare shank: its head ended inside the J1 housing and no key could reach it; the interference check had nothing to find | **Fasteners are modelled at their real envelope (heads, nuts, washers)**, and every screw the user turns gets a **tool-path check** (hex-key short leg + margin must be free) | review W1 |
| E15 | v3.2 put the 70° levelling stud at r 58: y 54.5, beyond the plate's front edge (y 50). The insert hole was cut in air, so neither the CAD nor two reviews noticed; v3.3's first fix (r 60) still lay outside | **Every hole, insert and interface footprint is checked to lie in material** (ring of wall around the hole ⊂ part; footprint ⊂ mating outline). Pick feature angles from a free-space scan of the part, not from symmetry | v3.3 (author) |
| E17 | The base went through four detailed revisions while the arm masses were still hand estimates; the first CAD masses raised the J1 preload requirement by 7 % and used up the worst-case margin. The concept also placed the L1 spars through the J2 bearing and a 608 inside a 30T pulley | **Build a whole-machine model at interface fidelity (real-sized solids, catalogue masses) before detailing any one module**, and feed its masses to the physics; detail a module only once its neighbours exist at that fidelity | v1.0 integration (user) |
| E16 | Formulas silently assumed the old symmetric layout (squaring lever 1.5 r, station force M/1.5 r for 120° stations) after the stations became asymmetric | Write the **general** formula (smallest triangle altitude, 3-point statics for any angles) as soon as a layout parameter can change | v3.3 (author) |
| E18 | The CAD cut away the washer seat it was meant to carry, and the check "contact gap ≥ 0" could not fail (review Z1/Z16) | **Every CAD check must be able to fail**: check a load-path contact as gap ≤ 0.05 and the presence of the seat face by a section, never a distance ≥ 0 | REVIEW v11 Z1/Z16 |
| E19 | Grease for a slide band would be wiped into a glued ring; epoxy from a downward socket would drip into a 0.3 mm gap and glue the preload solid; 8 loose springs had to be aligned within the epoxy pot life (review B-2/B-3/B-4) | **Walk the assembly with every fluid and every loose part:** where each glue and grease goes, what it passes on the way in, what is within drip reach (only same-body parts), and what holds the springs while the glue sets. **Also where squeeze-out goes when a ring is pushed onto a wet band or against a face** (relief groove, glue on the entry half, seals checked) | REVIEW v42 B-2…B-4, v42b S5 |
| E20 | A crush-rib seat needed an estimated 1–2 kN to press in and nobody had computed it (review B-8) | **Every fit needs its assembly force computed and a tool that gives it by hand**; otherwise glue it (bond ribs) or sand it to fit | REVIEW v42 B-8 |
| E21 | The belts could only be plucked with the arm lifted off the base, and the drive deck had no access (review B-6/B-22) | **Every adjustment and service point must be reachable with the robot assembled and clamped**; CAD check | REVIEW v42 B-6/B-22 |
| E22 | The J2 fixture still referenced a Ø35 tube and a Ø32 bore after the tube changed to 25 × 2 with a glued sleeve; the tilt term described a fixture that no longer existed (review S6) | **When a part a jig or fixture references changes, re-derive the fixture and its error term in the same change** | REVIEW v42b S6 |
| E23 | The system model drew the L2 spars touching the J2 rotor's side, while j2_v4 specified sockets above the upper flange; the user saw that L2 looked "weirdly connected". A fused ring also refilled a cut socket, and a socket check first compared constants with themselves | **Every joint between parts in the system model gets a geometric check:** zero interference volume plus overlap ≥ the bond length (`spars seated`). Cut sockets and bores after the last fuse. A check built only from the same constants as the geometry cannot fail (E18) |
| E24 | The system review found 3 of 4 V3 checks computed from the same constants as the geometry, a motor with only 1 of 4 screws usable, an M3 head that slips into its spring, and J2 stop posts drawn through the belt. Two of those surfaced only when checks measured the built shapes: all-pairs clearance and load-path contacts (gap ≤ 0.05) | **System CAD checks measure the built shapes:** every part pairwise ≥ 1 mm except a listed set of intended contacts, and every load path as contact. Fasteners get modelled heads and washers. A stop or post gets swept against everything that moves past it (stops: contact at the stop, free 1° inside). When a physics check derives a dimension from its own limit, make the dimension an input |
| E25 | A helper (`params.bond_ribs`) hard-coded the bore (d + 0.4) and put rib tips at zero clearance, while the physics (`j1_v4.RIB_CLEAR` 0.08) and the coupon each had their own value: the coupon would have tuned a geometry the real parts never use, and the ribs were 0.085 mm high (review K1). | Every fit model (ribs, clearances) lives once in `params` and is called by name (`bond_ribs(fit)`); the physics imports the constant, the coupon calls the same function as the CAD. A coupon specimen must be built by the part's own helper. |
| E26 | The v4.2 physics said the J1 intermediate axle is "clamped in the carriage-mounted block" and sized the rail moments with a typed carriage height (Z_CAR 66); no GEO placed the block, and two reviews accepted the sentence. At CAD the block had 5.5 mm of room and the axle no check (open question #28). | A physics claim about where a part sits needs a GEO entry and a stack-fit check (part between its neighbours, with RUN_GAP) in the script before the review closes; a typed position used in a moment arm is a defect (E18). |
| E27 | The G5 fix raised the cage relief to 1 mm under the arm top for shaft clearance; that undercut the post root sitting above it, and the post-bending check still used the full section (review j1cad2 H2) | **A fix that moves a cut or a boundary gets a check on the part on the other side of it** (section or contact measured in CAD), and the dependent stress check takes its section where the cut ends | review j1cad2 H2, `build_parts.py` post-root check |
| E28 | The manual glued the J1 joint together on the bench and then lowered it into the plate, but the rotor pulley (Ø82) is wider than the plate opening (Ø59). The CAD checked each part's path alone (housing into the plate, belt out of the plate), so both passed (review m1final K1). | Check insertion paths for the **sub-assembly as it exists at that step** of the written order, in the order's direction; the manual order and the CAD order line come from the same sequence. |
| E29 | Screw lengths typed by hand: the stop-block M4 × 16 reached 0.2 mm into its insert, and the housing M4 × 20 would have bottomed 7.5 mm before clamping. The overlap allow-list accepted any length (review m1final K2). | Every screw length is picked from clamp + insert depth in the CAD (`pick_L`), and a check puts each tip inside its hole: ≥ 3 mm of thread, ≥ 0.2 mm above the bottom. Typed screw lengths are not allowed. *Exception (m2release M7c):* MGN9C/MGN7 carriage threads are only 3 mm deep, so carriage screws engage 2.0–2.5 mm (CAR_ENG) in steel: ≥ 4 threads of M3 × 0.5, enough for the low clamp loads there. |
| E30 | The J2 bonding fixture (bar under Q01's pad face, V-block on the bar holding the J2 rings) lived only as text in `j2_v4` §6 and was reviewed as text. In the module-2 CAD the rings (Z 168–205) sit above the Q02 floor block (Z 129–168.5), so a V-block standing on the bar under the pad face (Z 124) would have to pass through Q02 (found while drawing the fixtures, 2026-12-01). | **A fixture or jig gets CAD, with an insertion and contact check against the sub-assembly as it exists at that step (E28), before a review accepts it.** A fixture described only in text counts as open. |
| E31 | The J1 glue arrow was placed at J1 + mark angle in a frame measured from +X, but module 1 measures J1 from +Y toward +X: the arrow would have glued L1 210° off (review m2release M1). The system sweep and the linked assembly carry the same mix-up (M2). | **Every cross-module angle goes through one conversion function in `params` (J1 angle ↔ direction from +X), and a check puts the two features over each other at the named pose in the linked assembly**, not each module on its own. |
| E32 | A counterweight "hung from the tail" was specified by mass only: the 0.5 l bottle (≈ 200 mm) was taller than the hang point above the table (69.5 / 164 mm), so it would have rested on the table and the J2 axis would have cured tilted (review m2release M3). | **Anything that hangs, swings or drops gets a height/clearance check in the CAD**: hang point above what is under it ≥ the object's height + loop + 20 mm. Balance windows use the CG in x and y against the real support polygon, never a circle. |
| E33 | P07 drew its M2 self-tapping holes Ø2.2 while Q15 used Ø1.8 for the same switch, and every check passed: the fastener checks found holes too small (overlap), never too big, and a Ø2.2 hole is also a valid M2 clearance hole (builder question on the head screws, 2026-12-11) | **Every hole size comes from `params`** (`m<d>`, `insert_m<d>`, `tap_m<d>`, `sleeve`), never a literal; `tests/screw_holes.py` measures the hole around every screw and insert against the screw's intent in `assembly_hardware.json` |

## G. 3D-printing tolerances
| # | Mistake | Rule | Source |
|---|---|---|---|
| G1 | Fit values chosen once in a table, never checked against printer scatter (5 of 9 critical fits can't be guaranteed) | **Every critical fit gets a tolerance analysis** (printed range × part ISO tolerance → clearance/interference range vs wanted window); bearing seats use **crush ribs**; journals are sized to the bearing; offsets come from a **fit coupon** | print_tolerances.py |
| G2 | Bearing seats placed in a large flat plate (warp 0.1–0.4 mm → J1-axis tilt → ±1–4 mm tip height variation) | **Precision seats go in small, separate, stiff housings**; the axis is squared on 3 adjustable points | print_tolerances.py |
| G3 | Holes that must align across two printed parts were drawn to size | Dowel holes are **match-drilled** in the assembled position | print_tolerances.py |
| G4 | Z dimensions were assumed to be exact | Heights quantise to ±½ layer, plus first-layer flare: no function may depend on a printed height (use adjusters such as set screws or shims) | print_tolerances.py |
| G5 | Horizontal holes were drawn round | Teardrop/diamond profiles; elephant-foot compensation in the slicer | print_tolerances.py |
| G6 | The deck parts carried a print orientation in prose only; the cage, written as "inverted", had a 31 mm post standing off the bed, and seven older J1 parts had overhangs nobody had looked for (review j1cad G8) | **Every printed part has a `PRINT_ORIENT` entry (rotation, supports yes/no, reason) and passes `cadlib.overhang_scan` in that orientation**; supports only under non-functional faces, said in the entry | review j1cad G8, `build_parts.py` |
| G12 | The coupon sheet said "measure, then a quarter turn and again" for every row; on the 6-rib specimens a quarter turn moves a rib reading into a gap and back, so the two readings measured different features (found on A1, 2026-12-01). | **Every measuring instruction is checked against the specimen's symmetry** (rib count, flats, slots): the second reading must land on the same kind of feature. |
| G13 | The coupon's measuring dots (Ø0.9 × 0.4 mm) did not print on the small F specimens (2.7 mm wall), so the user could not tell ribs from gaps | **Every measuring instruction needs a fallback that works without the marks** (on 6-rib parts: 6 readings at 30°, the smallest over the ribs, the largest between them); marks ≥ 2 nozzle widths (Ø ≥ 1.2) | coupon, 2026-12-01 |

## F. Process
| # | Mistake | Rule |
|---|---|---|
| F1 | Results were trusted after one pass | **Hand-check every key number** (order of magnitude, units N·mm vs N·m, per-bolt vs total, per-spar vs total, radius vs diameter) before reporting |
| F2 | The author has blind spots | **Independent review** (a separate agent without the author's context) for every module's calculations before CAD/printing; document the review + response in `docs/reviews/REVIEW_*.md` |
| F3 | Mass estimates were optimistic (51107 bearings: 45 g assumed vs 75 g each) | Use catalogue masses for purchased parts; **re-run all dependent calculations** when an input changes (`joint_loads`, `j1_module`, `l1_module`) |
| F4 | Old docs still stated superseded numbers | When a value changes, **grep the docs** for the old value and mark superseded text |
| F5 | The user was told to print parts before the dependent calculations were done | **No print recommendation for a part until all calculations touching it have passed review** |
| F6 | Calibration Monte Carlo generated and fitted the data with the same model: it could only fail on noise (review Z7) | **The truth model must contain errors the fit does not model** (pitch, run-out, homing scatter), evaluated after a new power-up |
| F7 | `print_tolerances` reported bosses as part − printed while `params.Fit.want` (and the coupon sheet) use printed − part: the v4.2 bands read inverted, and a stale fit list hid it (2026-11-26) | **One sign convention per quantity, stated where it is defined** (`params.Fit` docstring) and used by every script that compares against it; a fit list in an analysis script is regenerated when the design version changes |
| F8 | Superseded rows in the shopping list stayed as unticked ☐ items (v3 dowel pins, "5-min or 24 h" epoxy). The user ordered from them: 100 unused pins and a 5-min epoxy that cannot do the 60-min J2 glue session (2026-12-01). | **A superseded shopping row is struck through and marked ✗ in the same commit that supersedes it**; a section that is no longer valid says so in its heading. The generated module order lists are the source; the shopping list never contradicts them. |

## H. Requirements before inventory (D45/D46, 2026-11-25)
- **H1 — The target drives the part choice, never the reverse.** The 28BYJ-48 was kept because it was on hand (D11), and
  the speed target was relaxed to 6–8 s to fit it (D19, D43). The user rejected that. Fix the requirement first, size
  every motion part from a cycle model, and treat parts you already own as a cost bonus, not a constraint.
- **H2 — No typed performance numbers.** "0.9 s per leg" (concept budget) and "24 V gives 0.22–0.28 N·m at 900 rpm" (a
  guess in chat) were both unsourced. A speed claim needs the motor's datasheet R/L/K through a torque–speed model and
  the real legs (`analysis/cycle_v11.py`).
- **H3 — Look for the dominant lever before detailing.** Supply voltage (−0.8 s) and pick location (−0.23 s) mattered;
  gear ratios and the Z motor's speed did not. Run the sensitivity table first.
- **H4 — Buy precision, don't build it (D47).** Module 1 v3.x answered each imprecise printed part with another
  adjustment (lapping, sanding, re-sets, jigs, 54 disc springs). Each fix was right on its own, but together they were
  unbuildable for a hobbyist. Before adding an adjustment, check whether a bought part (bearing pair, shaft, metal
  pulley) or a software calibration removes the need, and count steps per module (D47 B-5).
- **H5 — FreeCAD object names may only contain [A-Za-z0-9_].** `addObject("Part::Feature", "P03_..._GT2-15")` silently
  renames the object to `GT2_15`, and `getObject` with the typed name returns None. Name objects without `-` or `.` (the
  v4 build failed on this).
- **H6 — A bought part's precision must itself be buyable (review B-1, D56).** "Al tube OD −0.05/0" had no common
  source, and half of all common tubes are oversize. If common sellers do not state the tolerance, design so that the
  commodity grade works (glue gaps, sand-to-fit surfaces, precise features printed in one piece).
- **H7 — Every tolerance a check depends on is a named module constant (review v42b S4).** The fork ±0.05 was a literal
  inside a lambda, so no mutation could reach it; at a realistic ±0.15 the check failed. Literals in a check formula are
  reviewed like hidden criteria.
- **H8 — Every limit is derived from a requirement, in the script, next to the check (review v42c R1).** The "±5 mm cup
  height" limit was a literal with no derivation; once the review added honest terms it failed, and the derivation
  (per-point height map, touch window, buffer) showed the real binding limits. A literal limit is a hidden assumption:
  derive it or mark it as an assumption with a reason.
- **H9 — Grams and print times are estimates; say so, or slice (2026-12-05).** The parts lists use 55 % of solid PETG;
  the user's slicer (default PETG + 4 walls) gave H01 70 g / 2 h 50 min against the design estimate "≈ 101 g, 5–6 h". The 55 %
  stays in the
  mass budgets (conservative); the print tables scale by 0.7. Never quote a print time without a slicer: say "your
  slicer
  will tell you".
- **H10 — Holes a screw cuts its own thread into need the printer's hole shrink added (2026-12-06).** H04's M5 pilot was
  drawn at the textbook 4.2 mm; the user's printer made it 4.05 (small holes print 0.1–0.2 mm undersize: also 3.4 → 3.2,
  4.0 → 3.9), and the M5 would not turn by hand. Self-tapping pilots in PETG: draw them at the target + 0.15 (M5: 4.55 →
  prints ~4.4). Clearance holes and insert pockets tolerate the shrink.
- **H11 — Draw the real fasteners before release, not only shank-and-head stand-ins (2026-12-08).** The M1 part checks
  passed with simple screw bodies, but no part carried the plate bolts, lug nuts or washers. The full hardware model
  (`build_assembly.py`) found a lug screw inside a post, a washer on a rib and an insert hole half-filled by a later
  fuse, after the release. Every module gets its hardware model (screws, washers, nuts, inserts, sleeves) before its
  print release, and cuts for inserts are made after all fuses.
- **H12 — Never type another module's geometry; read it (2026-12-08).** Module 5 and the M1 diagram script carried typed
  copies of the plate-bolt positions; when D67 moved two bolts, module 5's tray hit the new post and its check (against
  the bolt-free module 1 document) saw nothing. Cross-module positions come from the other module's exported JSON or its
  shapes, and clearance checks run against the hardware-complete document.
- **H13 — A new error budget must carry every term of the one it replaces (2026-12-08).** `j2_v4` §6 judges placement by
  the calibration Monte Carlo alone (0.70 mm 95 % vs 0.75), but `l1_module` §6 had also listed random terms not in that
  model (microstep, thermal 10 K, friction × compliance, interfaces: ±0.38 mm RSS); combined 0.80 mm (found by the
  simplify_v2 review, V8). Rule: when a budget is rebuilt, list the old budget's terms and map each one (kept / modelled
  elsewhere / no longer applies, with a reason).
