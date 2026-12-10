# J1 joint + base — design v1 (superseded by v2, see below)

> **v2 ("drive deck", D30) is current.** Source of truth: `hardware/1_base/build_j1_base.py`; calculations in
> `analysis/j1_module.py`; build manual in `docs/manual/GoArm_Build_Manual.pdf`. The v1 text below is kept for history.
>
> Main v2 changes:
> - 30T printed drivers (belts 240 + 310);
> - a cantilevered M8 axle and a motor hanger under the plate (tensioned from above, no C-bracket or floor slots);
> - a radial ramp home cam on a plate-mounted switch bracket;
> - a J1 output hub with the L1 flange at Z 112;
> - a 6807 without an upper lip;
> - spring stacks of 2 in parallel × 2 in series.


Inputs: C1 (D20), layout (D26), physics rules (D27: compression limiters, spring preload, anchored base), drivetrain
(`analysis/results/drivetrain.md`).
Model: `hardware/1_base/build_j1_base.py` → `hardware/1_base/J1_Base.FCStd` (the script is the source of truth).

## Stack-up along the J1 axis (Z above the table)
```
 Z 140 ┬───────────────────────────┐  L1 J1 hub (rotor; part of L1, spar sockets added in the L1 design)
       │   L1 hub body Ø96          │
 Z  97 ┼──┬─────────────────────┬──┘  ← hub flange face, Ø40 spigot locates the upper shaft washer
       │  │ 51108 upper  (84–97)│     upper thrust: housing washer in a 3 mm plate recess
 Z  87 ├──┴──── TOP PLATE ──────┴──┐  15 mm, 230 × 240, one print
       │  6807 radial (76–83)      │  Ø47 seat, centres the Ø35 hub spigot
 Z  72 ├──┬──── (plate bottom) ─┬──┘
       │  │ 51108 lower  (62–75)│     lower thrust: housing washer in a 3 mm recess
 Z  62 ┼──┴─────────────────────┴──┐  J1 PULLEY 120T (rotor), Ø40 spigot locates the lower shaft washer
       │  teeth 51.5–58.5 (stage 2) │  3 drive dogs engage the hub (1 mm axial float)
 Z  50 ┴───────────────────────────┘  3 × M3 from below into heat-set inserts in the hub, with disc springs (preload)
          stage 1 belt (motor 20T ↔ intermediate 60T) runs at Z 10–16, near the floor
 Z   4    shell floor (ballast compartments)
 Z   0    table
```

## Preload and torque path (D27)
- **Preload path:** L1 hub → upper shaft washer → balls → upper housing washer → **top plate** → lower housing washer
  → balls → lower shaft washer → pulley. The hub end stays **1 mm clear** of the pulley, so the bolts load the bearings
  and not the plastic stack.
- **Preload source:** 3 × M3 bolts with **2 stacked disc springs each** (DIN 2093, 6 × 3.2 × 0.3) under a DIN 125
  washer. Tighten each bolt until the springs are flat, then **back off ½ turn**. That gives about 130–150 N per bolt,
  so **≥ 400 N total** (rule: J1 ≥ 400 N). The PETG pressure under the washer is about 4 MPa, below the 5 MPa
  sustained limit.
- **Torque path:** **3 dogs** on the pulley engage slots in the hub (tangential clearance 0.1 mm, axial 1 mm). The
  bolts don't carry torque. The dog face pressure at a 6.5 N·m stall is about 3 MPa (OK for short loads).
- **Hollow bore Ø18** through the hub and pulley, for the vacuum hose, the J2 motor cable, the head cable and the
  J1–J2 sensor wires. J1 rotates −50…+160°, so the cables twist about ±105° around the mid position.

## Drivetrain in the base (from drivetrain.py)
| Stage | Pulleys | Belt | Centre | Position |
|---|---|---|---|---|
| 1 | M1 20T (metal) → intermediate 60T | GT2-6, 202 mm closed | 59.6 mm | Z 10–16 |
| 2 | intermediate 20T → J1 120T | GT2-6, 300 mm closed | 72.9 mm | Z 51.5–58.5 |

- **Intermediate:** a printed compound pulley (60T + 20T on one tube). It turns on **2 × 608** on an **M8 bolt held
  at both ends** by a printed C-bracket, and sits behind-left of J1 at (−46.9, −55.8).
- **M1:** mounted **shaft down** on a printed bracket (face at Z 25), centred at (−85.2, −101.5). The motor top
  reaches about Z 73, so the top plate has a 5 mm pocket (motors up to 52 mm long fit).
- **Tensioning:**
  1. The intermediate bracket slides in slots along the J1 line (stage 2).
  2. The motor bracket slides along the intermediate line (stage 1).
  3. Set stage 2 first, then stage 1.

## Base
- **Shell:** 230 × 240 × 72 mm, 3.2 mm walls (4 perimeters), 4 mm floor, printed open-top. Contents:
  - ballast compartments (left-front and rear);
  - pump bay (right-rear) and electronics bay (right);
  - a rear cable/PSU port;
  - 8 corner and edge bosses with M4 heat-set inserts for the top plate, which is bolted on through **brass compression
    sleeves** (D27).
- **Clamp lugs (D27):** 2 ribbed lugs at the back corners (40 × 25 × 8 mm), for C-clamps to the table edge. The
  table edge goes directly behind the robot. The elbow swings above table height, so it can pass beyond the table
  edge.
- **Top plate:** 15 mm thick. It carries the J1 bearings (both thrust recesses Ø60.3 × 3 mm and a Ø47.15 radial
  seat), the motor-top pocket and the J1 endstop mount. It is the main structural member: it transfers the arm moment
  through the 8 bolts into the shell and the clamped lugs.
- **J1 homing:** a roller micro switch under the top plate, triggered by a cam on the pulley rim at the −50° end of
  travel.

## Fits used (from 11_constraints)
- 6807 seat Ø47.15 (+0.15) with crush ribs; hub spigot Ø35 −0.05 with crush ribs.
- Thrust recesses Ø60.30 (+0.3), spigots Ø39.7 (−0.3) to locate the shaft washers.
- M3 bolt holes Ø3.4, M8 Ø8.5, brass-sleeve holes Ø6.1. Heat-set inserts per the datasheet (M3 ≈ Ø4.0,
  M4 ≈ Ø5.6).

## Model check results (build_j1_base.py, run 3)
- **No unintended interferences** (all part pairs checked). The bearing dummies sit in their seats with zero
  overlap.
- All 9 printed parts fit the A1 bed (largest: top plate and shell, 230 × 240).
- Fixes found by the checks:
  - The front-middle plate bolt hit the J1 pulley, so it was replaced by two bolts at (±55, 40), giving 9 bolts.
  - A 608 can't sit inside a 20T pulley (pitch diameter 12.7), so the top 608 moved into a hub boss above it
    (Z 60–67), with the bracket top arm at Z 67–71.
  - The shell was 265 mm deep with the lugs, so the **lugs became separate bolt-on parts (P08)**.
  - The J1 cam was in the belt plane and would sweep through the belt, so it **moved below the pulley (Z 44–50)**.
    The J1 endstop therefore sits on a **floor post** reaching r ≈ 46 mm.
- **The base alone takes about 1.2 kg of PETG** (the top plate is about 545 g and doubles as ballast). The budget is
  updated.

## Open items / next
- GT2 tooth profile for the printed pulleys: a generator, with test prints.
- Detailed L1 hub (spar sockets, L1 tail with M2) belongs to the L1 design.
- Endstop cam angle, once the J1 range zero is fixed in the firmware.

## v3 (2026-11-24, D38): rigid rotor, separate J1 housing
Calculations: `analysis/j1_v3.py` → `results/j1_v3.md`. Geometry: `hardware/lib/params/` (`J1`).
- **Rotor:** integral 120T pulley + Ø40 spigot (journal for the 6808 and both 51108 shaft washers). The top flange
  (output hub, L1 interface) is joined to the spigot end by 3 × Ø3 match-drilled dowels + 6 × M4 × 20 into M4
  standard-length inserts on r 14.5.
- **Preload:** 8 pockets at r 25 in the flange underside, 4 × DIN 2093 6 × 3.2 × 0.3 in series each, on the upper shaft
  washer; M3 × 12 cone-point set screws from the top. Flat, then back off 0.15 mm (108°); re-set after 48 h.
- **J1 bearing housing (new part):** core Ø90 in a Ø93 plate hole, holding both thrust housing washers (recesses) and
  the crush-ribbed 6808 seat; 3 lobes to levelling studs at r 58 (70°, 190°, 310°), clamped with 2 disc springs per
  stud. Squared at commissioning (tip height ±0.5 mm over the J1 range).
- **Hard stops −60° / +170°:** dog on the pulley top face, block (115° arc) under the housing, Ø10 × 5 rubber bumpers.
- **Motor hanger:** closed box (ventilation/cable windows), re-tension after 24 h.
- **Cable:** ≥ 383 mm free length below J1, helix on the base floor.

## v3.1 (2026-11-24, D39): answers to the v3 review
Review `docs/reviews/REVIEW_2026-11-24_m1v3.md`, calculations in `analysis/results/j1_v3.md`, CAD checks in
`hardware/1_base/check_report.txt` (all pass).
- **Preload pocket** (flange, r 25, ×8): Ø6 × 6 hardened plunger on the upper shaft washer (Z 97–103), 6 springs 6 × 3.2
  × 0.3 in series (bottom inner edge down), M4 × 8 cone-point set screw in an M4 insert (Z 107.1–112.8). Pocket Ø6.3 to
  Z 105.8. The cone tip stays 0.43 mm above the plunger. Flat, then back off 116°.
- **Steel column:** shim 42 × 52 × 1 (Z 75–76), 6808 (76–83, crush ribs only here), shim (83–84). Printed upper washer
  face at Z 84.05.
- **Rotor:** journal Ø39.95 from Z 61.5 to 84, Ø39.8 above. Dog r 33–43, Z 62–71.5. Dowel pilots Ø3.7 (Ø4 dowels,
  drilled 3.9).
- **Flange:** bolt-head recess floor Z 107.2 (2 × DIN 125).
- **Housing:** lobe holes Ø4.15 (close fit); stop-block faces at 169.6° / 260.4°, each with a 3 mm pad pocket; pad 9 × 8
  × 10 Shore A 60, 7 mm proud. Clamp: flat, then back off 45° → 217 N.
- **Plate:** lobe recess floor Z 79 (squaring range +12.6 / −20.7 mrad). Studs: M4 rod Z 73.5–99.5 with Loctite 243.
- **Hanger:** 2 disc springs 8 × 4.2 × 0.4 under each slot bolt.
- **J2 (module 2)** uses the same pocket design; its M3 cone-point plan is void.

## v3.2 (2026-11-24, D40): answers to the verification review V1–V26 (superseded by v3.3 where they differ)
Review `docs/reviews/REVIEW_2026-11-24_m1v31.md`, calculations `analysis/results/j1_v3.md`, CAD checks
`hardware/1_base/check_report.txt` (all pass, 91 bodies). Supersedes the v3.1 items below where they differ.
- **Preload loop:** flange → 9 pockets → upper 51108 → **printed housing span (faces Z 84 and Z 75, 662 mm², 1.62 MPa;
  corrected per review W18)** → lower 51108 → rotor shoulder → spigot → flange. No steel column.
- **6808** at Z 76–83: crush ribs, mouth **down**; pressed in with press ring P12 (nose 1.0 mm); floats 1 mm from both
  washers; inner ring epoxy-bonded to the journal Ø39.87 (relief Ø39.6 above Z 84).
- **Pocket** (×9, r 25, 20° + 40k): Ø6.3 pocket from Z 97 to 106; M6 short insert hole Ø8.0 from 106 to 113; plunger Z
  97–103; 6 springs (free top 105.7); ISO 4026 M6 × 6 flat point flush at assembly (tip 107), set point tip Z 105.03,
  engagement ≥ 4.4 mm at every setting.
- **Setting:** contact → flat (φ 259–389°, nominal 324°) → back off φ/4 (81°). Set 1073 N; after settling 788 N nominal
  / 644 N worst (need 594 N).
- **Rotor joint:** 3 × Ø4 dowels at 0/120/200° (one-way fit), 6 × ISO 7380-2 M4 × 20 + DIN 125 in Ø10.5 counterbores to
  Z 107.2.
- **Housing:** Ø4.5 lobe holes, friction clamp (lobe → DIN 9021 → 2 springs → DIN 125 → nut; flat − 45° → 217 N); notch
  on lobe 70°. Stop block r 31.5–45, Z 62.5–72, faces at 157.5° / 272.5° (radial contact planes), pads 9 × 7.5 × 15 in 4
  mm pockets.
- **Plate:** stud insert hole to Z 73 (1 mm skin), rods 27 mm bottomed (top Z 100); notch at the 70° recess; 3
  jack-screw lugs (nut traps, M4 × 25 along the tensioning direction, axis Z 91.5).
- **Tools:** P11 tram arm (squaring, step G), P12 press ring (step A1).

## v4 (2026-11-25, D50): simplified J1 — current concept
This supersedes v3.3 for the joint core. Calculations: `analysis/results/j1_v4.md` (ALL CHECKS OK; independent
review pending).
- v4.0 spindle (**superseded by D56**: a printed rotor on a commodity Ø25 × 2 tube, see `analysis/results/j1_v4.md`):
  an Al tube Ø35 × 1.5 spindle (Z 42–121), with 2 × 6807-2RS at Z 62–69 and 97–104 in one printed housing (Z 61–105)
  through the top plate. A wave washer gives ≈ 160 N preload on the upper outer ring; the inner rings sit on retaining
  compound.
- The 120T stage-2 pulley (15 mm belt, D48) is bonded at Z 44–60, and the L1 hub Q01 is bonded on the tube top
  (Z 105.5–121). No flange, no interface bolts, no set-screw pockets.
- No levelling or squaring: the touch-down Z absorbs tilt (≤ 1 mm at the cup), and constant offsets are calibrated in
  software.
- Kept from v3.3: the drive deck layout (motor hanger, intermediate on the M8 axle, push/pull jack screws from above),
  the shell, the clamp lugs, the rubber-pad hard stops and the KW11 home switch.

### v4 CAD (2026-11-25): `hardware/1_base/build_parts.py` → `Base.FCStd`, `check_report.txt`: ALL CHECKS PASS
Final stack (Z from the shell underside; single source `analysis/j1_v4.GEO`):

| Z (mm) | Part |
|---|---|
| 32.5–38.5 | P03 cam ring (home cam) |
| 38.5–57.5 | P03 120T GT2-15 (flanges 1.5, band 40–56) |
| 57.5–62 | P03 hub (Ø38.4) pushes the lower 6807 inner ring; stop dog 57.5–70.5 |
| 61.5–72 | P16 stop block (screwed to the plate from the top, 2 × M4 at r 52), rubber pads 62.8–70.3 |
| 62–69 | lower 6807 in 12 crush ribs, shoulder above the outer ring |
| 72–87 | P01 top plate; P10 housing flange 87–92 (3 × M4 into plate inserts, brass sleeves) |
| 94.6–96 / 96–97 | wave washer (2.0 mm compression) / P17 pusher ring |
| 97–104 | upper 6807 in a slide bore (Ø47.30) |
| 104–125 | Q01 boss on the upper inner ring, socket glued on the tube top (121) |

- The **88.5 mm tube** sets the spring compression; the preload chain is Q01 → tube → P03 → lower inner ring. The
  preload is 80–185 N, including a ±0.5 mm tube cut, ±0.2 print tolerance and settling; ≥ 39 N is left under the
  worst load.
- Stage 2 moved 1.5 mm down, so the upper intermediate 608 sits on a 1.5 mm floor above the 30T (it was a separate
  solid).
- The stop block is a separate part under the plate (the housing drops in from the top). All its screws and the
  housing screws are reached straight down with a 2.5 mm key before Q01 is glued.
- Removed from v3.3: P04, old P10, P11–P15, 51108 ×2, 6808, 54 disc springs, set screws, levelling studs, dowels,
  torque keys, tram tool. 15 printed parts, ≈ 1.07 kg PETG (the plate is 0.53 kg).
- **Cable/hose bundle (D52):** the P18 bundle anchor hangs from an ear on the stop block (2 × M3 from below) and holds
  a Ø13 tie ring on the J1 axis, 1.5 mm under the pulley. The bundle twists inside the tube up to the Q01 tie. Below
  the ring it bends (R 18) to the floor and runs at −20° across the relieved partition into the right bay. 16 printed
  parts.
- Assembly order:
  1. lower 6807 into the housing (from below);
  2. housing into the plate;
  3. stop block;
  4. wave washer + pusher + upper 6807 (from the top);
  5. tube with the glued pulley, up from below;
  6. Q01 glued onto the tube top (module 2).

## v3.3 (2026-11-25, D41) — superseded by v4 for the joint core: answers to the verification review W1–W19 (current)
Review `docs/reviews/REVIEW_2026-11-25_m1v32.md` (author response included), calculations `analysis/results/j1_v3.md`,
CAD checks `hardware/1_base/check_report.txt` (ALL CHECKS PASS, 101 bodies, 20 printed parts). Supersedes v3.2 where
they differ.
- **6808** at Z 76–83 in a **plain slide bore** (CAD 52.25, printed 52.02–52.18): axially free, no parallel path (B12).
  **Journal bands:** Ø39.87 below Z 75.5 (51108, slide), **CAD 40.03 from Z 75.5 to 84, sanded to fit** (6808), relief
  Ø39.6 above. The inner ring is bonded (paste epoxy, top 3 mm of the bore) on the **1.0 mm horseshoe P12** with a PTFE
  collar. The housing goes on after the cure. Acceptance: hub-ring TIR ≤ 0.06.
- **Preload face Z 84** is lapped (P12 bed face + 240 grit; 6 points within 0.05). Settling sum 211 µm lapped. Set two
  passes → 1070 N; worst after settling 627 N, after the 48 h re-set 874 N (need 594 N).
- **Pocket assembly:** set screws 1 mm proud (slack 0.35–1.95 mm at the tolerance corners); 54 springs counted into a
  dish; 3 lens pairs per stack.
- **Housing stations** r 60 at **10 / 165 / 285°** (asymmetric, one-way fit; the free-space scan of the plate gave
  165–220°, 280–330° and 10° after moving the switch). **Home switch at 330°** (cam moved with it). Stack per station:
  recess floor Z 79 → **thumb-wheel P14** (Ø26, 36 ribs, M4 nut inside, Z 80.8–83.8) → DIN 9021 → **lobe 24 × 10.5 (Z
  85–95.5)** → DIN 9021 → 2 × DIN 2093 8 × 4.2 × 0.4 → DIN 125 → nut (flat − 45° → 217 N). Rods 31 mm, bottomed at Z 72
  on a 2 mm skin (Ø14 boss under the plate, Z 70–72). Lobe top 8.5 mm above the plate top.
- **Torque keys** on the P10 core at 45/225° (6 wide, r 45–48, Z 72–84) in plate slots (0.2 mm play): 26 N·m.
- **Plate:** lobe recesses 32 wide to r 80; key slots; station bosses; hanger push-jack lugs as v3.2; **axle pull
  jack**: yoke P13 (on the plate under the upper DIN 9021, rod 93 mm) + fixed lug 29–37 mm beyond the axle along the
  tension direction, ISO 4762 M4 × 25 head outside.
- **Stops:** Ø2 × 12 core pin per pad (5 mm in the block, 3 mm out of the block face).
- **Tools:** P11 tram arm (T-section, M8 post at r 180), P12 float spacer/lapping disc, P15 gauge clamp; dial gauge on
  the Go board at J1 −50/0/+50°.

