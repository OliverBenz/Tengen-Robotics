# Review: module 1 v4.2 CAD gate (J1 joint stack + D58 drive deck), before the first real J1 print — 2026-11-26

Reviewer: independent agent, no author context. Scope: `hardware/1_base/build_parts.py` and its check report, against `j1_v4`, `j1deck_v1`, `params`, the reviews v42b / v42c / coupon42 / j1deck and `.agents/skills/module-gate/cad_gate.md`.
Method: `run_physics.py` ends with **ALL SCRIPTS OK**. I read the CAD script and report line by line, re-derived the deck geometry from `j1deck_v1.GEO`, and ran two small read-only `freecadcmd` queries on `Base.FCStd` (key columns, connector shifted for shorter motors, carriage shifted 0.1 mm, Z maxima). Nothing was saved or rebuilt.

## Verdict

**Not ready to print P01, P05b, P05c or P06.** The J1 joint stack (P03, P10, P17, P19, P20, P21, P22) matches the reviewed physics. Its open CAD items from v42b/v42c are done: cassette slots and holes, glue grooves, Q01 recess and blind socket, keyed collar, plus checks [1]–[8]. After the coupon results it can go to print.

The deck is drawn faithfully from `j1deck_v1.GEO`, but it fails a builder in five ways:

1. **The whole-machine sweep never saw the deck above the plate (G1).** Lugs, posts and knobs now stand up to 15–17 mm above the plate. The system model still checks the folded arm against a flat plate at Z 87, with a 4.0 mm margin. The head circle at J2 163° runs over the cage lug and knob.
2. **The documented deck order cannot be done (G2).** All four cage-to-carriage screws are covered by the foot, and two are also covered by the 90T, before they are driven.
3. **The deck is sized for a 48 mm motor (G3).** The physics, and the motors the builder owns, are 38 mm. With a 38 or 40 mm motor the connector hits the hanger wall.
4. **Fits that will not hold (G4, G5).** The 608 seats are a hand-press window narrower than the print scatter (E11). The glued shaft position has a ±0.9 mm window and no stop or gauge.
5. **Print orientation (G8).** The cage's stated orientation is impossible. No deck part has a stated orientation or support plan.

Most fixes are small CAD edits. G1 can force a deck redesign above the plate, so run it first.

## Findings

| ID | Sev. | Finding (with numbers) | Evidence | Recommendation | Builder time |
|---|---|---|---|---|---|
| G1 | **Blocker** (until re-run) | **The system workspace sweep is stale against D58.** It checks the arm against `M1_drive_deck_plate`, a flat slab at Z 87 with no lugs, posts, knobs or motor top. Its worst margin is **4.0 mm** (lowest arm point ≈ Z 91 with Z up over the base). The deck now reaches **Z 102.5** (P01 lugs, P05b/P06 posts), **104.0** (P23 knobs, P10 top) and **88.2** (motor top) (FreeCAD query). With L1 = L2 = 300 and J2 = 163°, the cup sits at r = 300·√(2 + 2 cos 163°) = **88.7 mm**, heading t1 + 81.5°. At the edge of the grid (system t1 160°) it heads to 241.5°, 8.5° off the belt line (−110°). That puts it **≈ 13 mm** from the cage lug and spring/knob chain (u 79–115, Z up to 104). That is a likely 10–13 mm overlap in Z wherever the head body covers the chain. | `hardware/system/build_system.py:102-103` (flat plate), `:601-653`; `hardware/system/check_report.txt:19`; `build_parts.py:218-225, 374, 423, 512-523` | Before printing P01: add the D58 above-plate bodies (lugs, posts, springs, knobs, motor at 88.2, housing to 104) to the system model, then re-run V4. If it hits: lower the chains (jack axis Z 97 is set by the knob over the motor top), move them outside the head's r ≈ 65–115 band, or add a planner rule for J2 > ~150° over the deck sector, with its cycle cost. | Avoids a crash into the knobs and a reprint of P01 (508 g, the longest print) plus the cage and hanger |
| G2 | **Major** | **The cage-to-carriage screws are unreachable in the documented order.** The report's deck order is "…lower 608 into the foot, foot onto the shaft end, 2 × M3 into the wall; **then** cage and hanger screwed to their carriages". A Ø2.5 key column at each of the 4 cage holes (uI ± 8, y 30.5 / 45.5) hits **P05c_foot at all four**, and **P05 (90T flange)** at the two y 30.5 holes (query). The y 45.5 pair also needs a **Ø6.5 × 46 mm deep** counterbore from the wall bottom (Z 13 → head at Z 59): the screw is dropped in blind and turned with a ≥ 50 mm key. The tool-path check [4] covers only the housing, stop-block and anchor screws. | `build_parts.py:383-388` (bores), `:389-399` (foot), `:552-557` (KEYPATH), `:755-757` (order); `check_report.txt:118` | Fixed order: rail (carriages moved to 3 positions to reach all 7 holes) → cage and hanger onto their carriages → upper 608 → motor + 20T → belts → pulley pair → foot. Add KEYPATHs for every deck screw at its step: carriages 8, rail 7, foot 2, motor 4, 20T set screws, cassette 3. Shorten the wall counterbore, e.g. move that pair into the step region or use a side-entry slot. | Avoids taking the deck apart again (≈ 1 h) or a cage reprint |
| G3 | **Major** | **The motor length does not match.** `j1deck_v1.NEMA_L` = 48 (17HS19, rear-cap connector at Z 78–85). `cycle_v11:273`, `j1_v4:352` and `j2_v4:308` all use **"NEMA17-38"** (17HS15-1504S, 38 mm), the motors the builder owns. The BOM says "40–48 mm" and the shopping list has no J1 motor row. With the connector envelope shifted for a shorter body, it overlaps the hanger's −y wall (Z ≤ 71.5): **185 mm³ (38 mm), 73 mm³ (40 mm), 0 (48 mm)** (query). The plug cannot be fitted, and the plate bay sits 7–10 mm above the connector. | `analysis/j1deck_v1.py:72-77`; `build_parts.py:405-417, 492`; `docs/design/14_budget_bom.md:9` | Choose the J1 motor and write body length and connector position (side of the rear cap, or flying leads) into the shopping list. Read `NEMA_L` from the cycle model's motor. Open the hanger's −y wall above motor_face + L_min − 15, or run the CAD with 38/40/48 and check the connector for each. Ask the builder to measure the motor's connector height (builder's measuring sheet). | Avoids a hanger reprint (28 g) and a stuck motor cable |
| G4 | **Major** | **The 608 outer-ring seats are a plain hand-press window that print scatter cannot hold (E11, G1).** `seat_608` CAD 22.12, want −0.06…0. `print_tolerances` gives **printed −0.11…+0.06**. Coupon tuning removes the bias, not the ±0.08 scatter: the band stays 0.16 wide against a 0.06 window. The loose end (up to +0.05) gives radial play at the intermediate under the reversing lateral stage-2 push (±19.7 N), a clearance in the drivetrain (A1/D32). The tight end (≈ 0.1 mm interference): Lamé on the Ø27 boss gives p ≈ 2000 × 0.11/22 × (1 − (22/27)²)/2 ≈ **1.7 MPa → ≈ 240 N** push, never computed (E20). D56/D58 say "no bearing press". | `hardware/lib/params.py:115`; `analysis/results/print_tolerances.md:26` (and :44, "608 (8 ribs) OK without tuning"); `build_parts.py:378-381, 395` | Glue both 608 outer rings in `bond_ribs` bores, as the 6807s are, in the glue sessions already planned. Or use the 8-rib crush seat that the tolerance table already passes. Drop F1–F3 from the coupon, or keep them as the rib version. | Removes a coupon iteration and a possible cage/foot reprint |
| G5 | **Major** | **The glued shaft position has no stop, no gauge and two look-alike ends.** The bond_8 bore runs through the pair (Z 15.7–56), and the 60 mm shaft must stick out **10.6 below / 9.1 above**. Margins at nominal: top **1.5 mm** to the cage relief ceiling (rotating vs stationary; gate rule 1.5 at the *worst* corner), bottom **0.9 mm** beyond the lower inner ring, **1.1 mm** above the shell floor (floor warp 0.1–0.4, `PRINT.warp_large`). Glued ±0.9 mm off, or with the ends swapped (1.5 mm difference), the shaft rubs the cage roof, or the lower ring sits only 6.4 of 7 mm on the shaft. The bond is permanent. The allow-list entries `("V_shaft","P05b")` and `("V_shaft","P05c")` would hide the collision, and no gap check covers shaft ↔ cage. | `build_parts.py:367, 382, 396, 622`; `analysis/results/j1deck_v1.md` §1 | A printed setting cup: the shaft stands in a 10.6 mm deep blind hole, the pair rests on the cup rim, and an arrow marks "90T down". Or a 0.5 mm internal step at one end of the bond bore. Remove the two allow entries. Add shaft ↔ cage / foot / floor gaps ≥ 1.5 at ±0.5 position tolerance. | Avoids a remade shaft + pair (1 evening + a cure) and a dragging intermediate |
| G6 | Minor | **The cage arm face coincides with the carriage side face** (deck y 28.0, Z 62–70). Moving the carriage 0.1 mm toward the arm gives **21.6 mm³** overlap (query). An oversize print (boss bias +0.05 ± 0.08) rubs as the cage is lifted 8 mm past the carriage, and then cocks it on the carriage face. No gap check covers it. | `build_parts.py:370` (`-JD["car_y"][0]`), `:486` | Arm face at y 27.0 (1 mm gap) and a gap check ≥ 0.5. | Avoids sanding a fit by trial (≈ 15 min) |
| G7 | Minor | **E15: the foot insert sits 1.14 mm from the carriage-screw counterbore.** Insert hole Ø4.0 at (uI ± 13.5, y 42.25) vs counterbore Ø6.5 at (uI ± 8, y 45.5): 6.39 − 2.0 − 3.25 = **1.14 mm** over the insert depth Z 13–19.7, below the 2 mm rule. Heat-setting bulges the web into the tunnel. [8] checks E15 only for the housing and stop-block holes. | `build_parts.py:388-391, 826-831` | Foot screws at y ≈ 40: the wall becomes 2.5 mm. Run the E15 ring test on every deck hole: rail inserts, foot inserts, lugs, posts. | — |
| G8 | **Major** | **Print orientations are wrong or missing.** P05b says "one print, inverted: arm roof on the bed", but the post rises 31 mm above the roof (cage Z 13–102.5 = the 89.5 in [6]), so no flat roof exists. Upright, the arm underside (Z 57.6, ≈ 35 mm overhang) and the step (Z 45) need support, including into the upper 608 seat mouth and onto its locating shoulder. P06 needs support under the carriage flange (21.5 mm at Z 56) and the post arm. P10 upright has a 16 mm flange overhang (r 29 → 45) whose underside is the seating face on the plate (B14). [6] states no orientation for any part, and `hardware/1_base/README.md` is still v3.2. | `build_parts.py:369, 374, 255, 417, 423`; `check_report.txt:122-145` | State orientation and support per part in [6] and the README. Add an overhang scan (down-facing faces > 45° not on the bed) that can fail. Add 45° gussets under the arm, step and flange, or split the post off with a screwed, keyed joint. P10: print it inverted so the seating face is a clean top surface, or add a 45° cone under the flange outside the seat ring. | Avoids failed or support-scarred prints of the precision parts (2–4 h each) |
| G9 | Minor | **The allow-list and the contact checks hide errors (E18, gate 1).** Prefix matching widens pairs: `V_608 × P05b/P05c` also allows upper 608 ↔ foot and lower 608 ↔ cage, and `V_rod`/`V_nut × P05b` also allow the hanger rod and nut against the cage. Whole-part pairs `P01–P02`, `P01–P07`, `P02–P08` and the rotating shaft vs cage/foot (G5) are allowed. The [4] contacts use `distToShape = 0`, which also passes when allowed parts **interpenetrate**: a motor sunk 2 mm into the hanger floor, or a carriage sunk into the cage, fails nothing. Most allowed pairs only touch and need no allowance, because a touching face has zero common volume. | `build_parts.py:617-635, 711-723` | Exact name pairs. Allow only real overlaps (sand band, ribs, threads, screws in holes). Contact = distance ≤ 0.05 **and** common volume < 0.05 mm³. | — |
| G10 | Minor | **Checks that cannot fail, or are formulas (E18/E24).** "pull rods: cut length > 0", "rail holes ≥ 6 … all under the plate" (no position test), "deck from GEO" equalities (allowed as drift guards only). "Hanger tilt" uses a closed-box I = (53⁴ − 46⁴)/12 = 284 000 mm⁴. The two 6 × 30 × 24 mm windows sit in the very walls that resist the u-load: I ≈ 155 000, tilt ×1.8 → 0.18 mrad, still far under ¼°. Carriage rock (D12 carry) is still not in the sum. The `need` values in [4] (0.4, 0.5, 1.0, 0.05) are literals with no derivation (H8). | `build_parts.py:822-824, 528-532, 689-706` | Replace them with geometric tests. Correct I for the windows, add carriage rock, and derive or label each gap need. | — |
| G11 | Minor | **The rail inserts have no sustained-load check (B6).** The hanger's spring/belt couple is permanent: 2.73 N·m pitch at +10 %. Over the 2–4 inserts under the carriage that gives **41–137 N** per M3 insert, i.e. knurl shear 137/(π·4·5.7) = **0.6–1.9 MPa** along Z, against the 1.8 limit. Add the screw preload in PETG. The rail screws are unreachable once the base is closed (B-3: no re-tightening). | `build_parts.py:214-217`; `analysis/results/j1deck_v1.md` §4 | Add a check in `j1deck_v1`. If marginal, use longer M3 inserts, or square nuts in top pockets (PETG in compression). | — |
| G12 | **Major** | **Printed tools the build needs are not drawn.** Physics and decisions list: the **spring length-stop cup** (spring acceptance on arrival, the builder's first step), **feeler forks** (the only tension method, B-6/S4), **Q01 jig pads** (one ring cut in 3) and the **index jig**, and a 608 drift. The CAD has only P21 and P22. Without the fork and the stop, the springs and belts cannot be accepted or set. | `analysis/j1_v4.py:693` (tool list), D56 S2/S4; `build_parts.py:589-599` | Draw them in this script (Tools group, with checks: fork steps from `FORK_STEP`, stop length = 12 mm working length) and export them with the module. | Avoids a stalled build on day 1 |
| G13 | Minor | **CAD-gate carry items still open.** B-20 belt insertion paths are not in [5]. No B-21 lay comb. B-22 hatch: tensioning is now from above, so this is mostly closed by design, but D56 still lists it, and motor, rail, carriage and foot service still need the plate lifted with the arm. D3 cable path not modelled. The J1 sweep [2] stops 1° inside the pads: D54 says the CAD sweeps to the stall overtravel −68.9°/178.9°, but only the dog vs block is checked there. No v4 renders (`render_exploded.py:14` opens the v3 `J1_Base`). Stale: `docs/guides/orders/module1_shopping.csv` (v3), D56 jig-pad circle "Ø66.6" vs `j1_v4.PAD_D` **Ø59** (F4). | `build_parts.py:653, 732-740`; `docs/design/91_decisions.md:237, 246`; `analysis/j1_v4.py:100` | Close each item, or move it explicitly to the manual or a later gate. | — |
| G14 | Minor | **Glue squeeze-out at the upper inner ring goes onto the seal, not only onto rotating parts (E19).** The shaft enters the ring from below, so the ring's lower edge scrapes the epoxy onto its lower face. There the Ø16 DIN 125 washer (Ø8.4–16) is pressed up and spreads the bead outward over the stationary shield/seal annulus (Ø12.5–16, `RING_I_OD` note). The D15 response argued that only the washer and hub, which rotate, can be reached. | `analysis/j1deck_v1.py:52, 61`; review j1deck D15 response | Glue the top 3 mm of the shaft only (entry end, S5), use a washer or collar with OD ≤ 11.5 (DIN 988 8 × 12 or printed on the pair), and turn the pair a few times before the cure. | Avoids a stiff intermediate (new 608 + shaft) |
| G15 | Minor | **The knob nut pocket is exactly 7.00 mm AF** (vertex radius 4.04 literal), and the bore Ø4.4 is a literal (E25/H7). With hole bias −0.15 the pocket prints ≈ 6.85, against a nut of 6.78–7.00, so the nut has to be heat-pressed. | `build_parts.py:517-521` | Use a params fit (nut-slot class, +0.3 AF) and `FIT["m4"]`. | ≈ 10 min |
| G16 | Minor | **Deck screws are neither modelled nor specified (E14/E24).** NEMA M3 holes are ≈ 4.5 mm deep and the hanger floor leaves 2.5 mm under the head, so the stale CSV's M3 × 8 protrudes 5.5 and bottoms out. The MGN9H threads (≈ 3 mm) under 3.0 mm of PETG make M3 × 6 exactly full depth. Rail and foot screw lengths are not stated anywhere. | `build_parts.py:408-410, 383-388, 417-421`; `docs/guides/orders/module1_shopping.csv` | Model them. Specify M3 × 6 (motor), M3 × 5 (carriages, or 3.5 mm of PETG with × 6), M3 × 8 (rail), M3 × 10 (foot). | Avoids a loose motor or a stripped carriage thread |
| G17 | Minor | **The cage post can rub the slot side.** Post ±7.0 in a slot ±7.5: 0.5 mm per side. Rail lateral float on M3 (≈ ±0.25), cage screws in Ø3.4 holes (±0.2) and two prints (±0.08) add up to ≈ ±0.55, so the post can rub. That is an unguided lateral contact in the tensioner (A6), and its friction adds to the set tension. | `build_parts.py:213` | Make the slot ±1.5 in y; only its u-ends are stops. | — |
| G18 | Minor | **Handling on the bench.** (a) With the plate upside down it rests on the rotor collar (Z 120, 33 mm above the plate top), the housing (104) and the lugs/posts (102.5), so it rocks while screws are driven. (b) Before the posts are in their slots, the two loose carriages can run off the open rail ends (B-14). (c) The builder cuts the M4 rod 2 × 55 (D47 B-6). | geometry; shopping list row "M4 threaded rod" | Manual: two ≥ 40 mm blocks under the plate edges; tape or print rail-end clips. For (c), consider a fully threaded DIN 933 M4 × 55 with its head in the 7 AF knob pocket (availability unverified). | ≈ 15–30 min |

## Sourcing

| Part (exact spec) | Where | Status |
|---|---|---|
| 6807-2RS 35 × 47 × 7 | any bearing shop / marketplaces (EU/US) | Common ✓ |
| 608-2RS (J1 deck 2, J2 2) | everywhere | Common ✓. **Missing from the v4.2 order list** (only the BOM, as "608ZZ"; 6 spares in stock). Add it and say 2RS |
| Ø8 **g6** hardened shaft, seller-cut 60 + 40, chamfered | AliExpress / Amazon "8 mm linear shaft × 60" | Plausible, often listed g6; **unverified** |
| MGN9 rail 150 + **2 × MGN9H pre-mounted** | AliExpress (seller option "2 blocks") | Plausible; **unverified**. Fallback means moving a carriage across (B-14 risk) |
| MGN9C + 100 mm rail × 2 | marketplaces | Common ✓ |
| GT2 closed 310 mm, **15 mm** | AliExpress | **Unverified**; 15 mm loops are less common than 6/10 |
| GT2 closed 240 mm, 9 or 10 mm | marketplaces | Common (10 mm) ✓ |
| GT2 20T, 10 mm belt, 5 mm bore, flanged | marketplaces | Common ✓; flange/band/hub lengths vary (the CAD assumes 1 + 11 + 8) |
| **NEMA 17 for J1, 48 mm, side connector at the rear cap** | — | **Not on the order list**; the builder's motors are 38 mm (G3) |
| Springs 0.8 × 7 × 20 (18) | DE "Druckfeder"; US assortments | As reviewed (force acceptance); medium |
| Springs 1.0 × 8 × 25, music wire, ends closed and ground (5) | DE spring shops; US less so | **Unverified** in the US |
| M4 threaded rod DIN 976, DIN 9021 M4, M4 hex nuts | DIY stores | Common ✓ |
| **DIN 562** M4 square nut, 7 × **2.2** | specialist fastener shops; marketplaces often ship DIN 557 (7 × 3.2) under "M4 square nut" | Write the thickness ≤ 2.4 mm in the list; the slot is 2.5 |
| DIN 125 M8 washer (2 per deck shaft) | DIY | Common, **not on the list** (the Glarks kit stops at M6) |
| M3 screws for the deck (≈ 21: carriages 8, rail 7, foot 2, motor 4) | the kit | Lengths not specified (G16) |
| Rubber 15 mm Shore A 70 (J1 pads) | rubber shops | Niche, **unverified**; B-19 (3 mm stack) still open |

## Real-world variation (checks that pass only with assumed values)

- **608 seats:** pass only at a tuned bias with zero scatter (G4).
- **Cage arm ↔ carriage side:** 0.0 mm at nominal (G6). Cage and hanger tops sit 0.5 mm under the plate, at nominal Z, while sliding ±3.75 mm. The plate is a 230 × 240 print (warp 0.1–0.4 over the plate, less locally under the rail).
- **Shaft gaps:** to the cage ceiling 1.5 and to the floor 1.1, at a hand-set glue position and nominal floor flatness (G5).
- **Rotor gaps:** rotor ↔ plate and rotor ↔ P18 are exactly at 1.5, nominal. Gate item 4 asks for the worst tolerance corner.
- **Stage-2 band alignment:** worst case ±0.59 against ±0.50 (accepted in `print_tolerances`; it depends on the printed Z terms).
- **20T band centre:** 0.8 mm from the pilot at the "longest common" 1 + 11 + 8 pulley. The real pulley decides, and it is aligned by eye.
- **Knob 1.8 mm over the motor top:** only with a 48.0 mm body; shorter bodies break the connector instead (G3).

**Coupon first (in this order):** `bond_8` tips (G-series); `seat_608` or its rib or bond replacement; `band_6807_sand` and the warm/cold sanding; `bond_6807_od/_id`; `bond_25`; collar thread and nuts N1–N3 with the keyed bore; `nut_slot_m3`; insert holes Ø4.0 / Ø5.6; GT2 scale (R). Add the M4 DIN 562 slot and a 7 AF hex pocket.

**Measured on real parts before CAD changes:** the builder's NEMA body length and connector height, the 20T flange/band/hub, the MGN9H thread depth and total height H, the 608 dry slide on the g6 shaft.

## Assembly walk-through (one inexperienced builder) with risk flags

1. **Day 0, parts arrive.** Weigh 2 preload springs at 12 mm. **[Blocked]** The length-stop cup is not drawn (G12).
2. **Coupon** (2 plates, ≈ 7 h print, 30 min measuring). Tune `params`.
3. **J1 stack, evening 1** (from j1_v4 §3). Outer rings glued into P10 (upper ring upright; 24 h cure). Tube glued into P03 (rib bore; cure). **[I]** irreversible. **[OK]** grooves are in.
4. **Evening 2.** Lower ring inverted (24 h). Sand the upper band warm, ≈ 25 min. **[F]** fiddly, but planned.
5. **Evening 3.** Rotor up through both rings (lower band glued) (24 h). Spring cassette on the bench: 3 × M3 × 16 into the pusher's square nuts, clips, nut flush with P21, screws out. **[OK]** The cassette holes and slots are in the CAD. The cassette key path is not checked (G2 list).
6. **Plate.** Housing into P01 (3 × M4 button heads on brass sleeves, keyed pattern ✓). Stop block from below, pads (15 mm rubber cut by knife, **[F]**, B-19). Home switch.
7. **Deck: plate upside down on two blocks** (G18a).
   - Rail with 7 × M3, carriages moved to 3 positions to reach all holes; keep the rail ends taped (G18b).
   - Cage and hanger onto their carriages now (G2). The y 45.5 cage screws go into 46 mm deep counterbores. **[F]**
   - Arm side vs carriage: **[R]** may need sanding (G6).
8. **Upper 608 into the arm.** **[R]** It is loose or needs ≈ 240 N, depending on the print (G4).
9. **Motor into the hanger.** The motor goes in from the plate top, connector into the bay. 4 × M3 from below, 20T set screws from the side under the hanger floor. **[R]** With the builder's 38 mm motor the connector hits the hanger wall (G3).
10. **Belts and pair.** The 310 goes over the rotor end onto the 120T, before P18 and the bundle (B-20, not checked). The 240 goes on the 90T and over the 20T.
    - The pulley pair, already glued on the shaft the evening before, goes up through the upper 608 with epoxy on the shaft top. Gravity holds it on the washer.
    - **[R]** The shaft position was set by hand with no gauge (G5). **[R]** Squeeze-out reaches the seal (G14).
    - Cure: 1 evening (adds a glue session not on the B-24 calendar).
11. **Lower 608 into the foot, foot onto the shaft, 2 × M3.** **[R]** The insert web is 1.1 mm (G7). The foot now closes access to the cage screws; that is fine in this order.
12. **P18 and the bundle (lay comb not drawn, B-21).** Plate onto the shell (9 bolts). Plug the motor from above through the bay ✓.
13. **Tension from above.** Thread the rods with the springs free (≥ 1.2 turns ✓), then set with the feeler fork. **[Blocked]** The fork is not drawn (G12).
14. **Q01 / L1 (module 2)** on the jig pads (not drawn, G12).
15. **Service.** Changing a belt, the motor, or a rail/carriage screw means lifting the plate with the arm and unhooking the bundle (the stage-2 belt is captive by the bundle).

Hands-on estimate: J1 stack ≈ 4–5 h over 3 cure evenings; deck ≈ 2.5–3 h plus 1–2 cures; module 1 ≈ 7–8 h, close to D49. The fixes add no steps: they remove a sanding (G6), a coupon iteration (G4) and a likely re-assembly (G2).

## CAD-gate checklist (`cad_gate.md`)

| Item | Status |
|---|---|
| Structure: params + GEO, asserts, `add()` names, groups, numbered checks, RESULT, report | ✓ |
| Exports: STEP + STL per printed part, FCStd | ✓ (22 parts) |
| Renders (`render_exploded.py`) | ✗ (still v3) |
| 1 Static interference with pair-wise allow-list | ◐ (prefix and whole-part pairs, G9) |
| 2 Motion sweep incl. hard-stop overtravel | ◐ (−59…169 only; overtravel only dog vs block) |
| 2 Sweep of the slides over their travel | ✗ (cage/hanger ±3.75 not swept) |
| 2 Sweep against the environment | ✗ (system model stale, G1) |
| 3 Load-path contacts gap ≤ 0.05 | ◐ (cannot see interpenetration, G9; nut-in-slot faces not checked) |
| 4 Clearances at the worst tolerance corner | ✗ (all nominal; shaft and rotor at 1.5 exactly) |
| 4 Belts ≥ 2 | ✓ |
| 5 Insertion paths | ◐ (parts ✓; belts ✗ B-20; no deck order check) |
| 6 Tool access | ✗ for the deck (G2), the cassette and the 20T set screws |
| 7 Size / valid | ✓ |
| 7 Orientation | ✗ (G8) |
| 7 Walls round inserts | ✗ for deck holes (G7) |
| 7 Insert ≤ depth − 1 | ◐ (plate and stop block only) |
| 7 No unsupported precision face | ✗ (G8) |
| 8 Poka-yoke | ◐ (housing and cassette ✓; shaft ends ✗ G5; motor orientation is forced by the bay ✓) |
| 9 Single-source asserts | ✓ |
| Before "print this": coupon regenerated ✓, results and tuning ✗ (not printed yet); shopping list ✗ (608, motor, M8 washers, deck screws, DIN 562 thickness); manual chapter ✗ (deck order) | |

## Lessons-learned compliance

| Item | Status |
|---|---|
| A1 / D32 | ◐ The pair is one print ✓. A loose 608 seat gives drivetrain clearance (G4) |
| A2, A4, A6 | ✓ (A6 ◐: post vs slot side, G17) |
| B6 | ✗ rail inserts (G11) |
| B7, B22 | ✓ spring/washer/knob chain modelled, rod start computed |
| B14 | ✗ support-printed seat faces (G8) |
| C1, C2, C4, C8 | ✓ (physics) |
| E1 | ◐ belts not checked |
| E2 | ✓ |
| E3 | ◐ overtravel |
| E9 | ✓ |
| E13 | ◐ (G5) |
| E14 / E24 | ✗ deck fasteners and tool paths (G2, G16) |
| E15 | ✗ (G7); deck holes not tested |
| E17 / E23 | ✗ system model not updated for D58 (G1) |
| E18 | ✗ (G9, G10) |
| E19 | ◐ (G14) |
| E20 | ✗ 608 press force not computed (G4) |
| E21 | ✓ tension from above; ◐ service needs the plate lifted |
| E25 / H7 | ◐ knob literals (G15) |
| E26 | ✓ every deck position from GEO |
| G1 / E11 | ✗ 608 window (G4) |
| G2 | ✓ |
| G4 | ◐ 0.5 mm sliding gaps under the plate, nominal |
| G5 | ◐ round horizontal M4 holes in lugs and posts (small, acceptable) |
| F4 | ✗ D56 Ø66.6 vs Ø59, README v3.2, BOM CSV v3, D56 open list |
| H1–H3 | ✓ |
| H4 | ✓ bought rail, shaft, bearings |
| H5 | ✓ |
| H6 | ◐ unverified MGN9H 2-block option, 15 mm 310 loop |
| H8 | ◐ gap needs are literals (G10) |

## Author response

Answered 2026-11-26 in two commits: "j1cad G3/G4/G5/G11/G14 physics" (`analysis/j1deck_v1.py`) and "j1cad review response (CAD)" (`hardware/1_base/build_parts.py`, `hardware/lib/cadlib.py`, `hardware/system/build_system.py`). J1 CAD: **RESULT: ALL CHECKS PASS**; system: **ALL CHECKS PASS**; `run_tests` green, baseline unchanged by the CAD batch.

| ID | Status | What changed |
|---|---|---|
| G1 | Closed | The J1 build exports every stationary body that rises above the plate (`j1_fixed_envelope.brep`: lugs, posts, knobs, housing top, plate). `build_system.py` imports it, so the system model stays in step with the J1 CAD automatically. Frames checked: same plate outline, same J1 axis. Workspace sweep min **3.5 mm** (envelope at J1 160°, J2 163°), limit 3.0; arm against the base **7.9 mm** |
| G2 | Closed | Deck screws modelled and key paths checked per deck step (step 1 rail, 2 cage/hanger/motor, 4 foot). Bodies not yet fitted are left out of each step. **23 key paths free**. Hanger carriage heads: key tunnels through the new gusset |
| G3 | Closed (calc) | J1 motor = one of the builder's 38 mm NEMA 17 (`NEMA_L` 38, mass from `cycle_v11`). Motor top Z 78.2; knobs 11.8 mm above it; connector window in the hanger, 1.5 mm clear |
| G4 | Closed | 608 outer rings glued in `bond_608_od` rib bores (22.60 between the ribs, +0.30…+0.70), like the 6807s. Coupon F1–F3 changed to match (ALL PASS; TASK_01 says to reprint plate 1) |
| G5 | Closed (calc) | P24 setting cup sets the shaft to ±0.3 (`SHAFT_SET`). Floor pocket 2 mm: shaft bottom 2.4 mm above it at the worst set plus floor warp (≥ 1.5). Relief up to arm_top − 1: shaft top 5.1 mm below its ceiling (≥ 1.5). The two shaft ends are the same, so the shaft can't go in the wrong way round |
| G6 | Closed | Cage arm face 1.0 mm from the carriage side (`ARM_CAR_GAP`) |
| G7 | Closed | Foot inserts moved to y = wall + 6.5; E15 insert-site check against the counterbores passes |
| G8 | Closed | `PRINT_ORIENT` for all 29 printed parts and tools and `cadlib.overhang_scan` in that orientation. Faces count as overhang if steeper than 44° and more than 1.5 mm from the material they hang from. Bridges (mean width ≤ 10 mm) and thread flanks are excluded. Cage: upright, tree supports under the arm only (not a functional face). Housing: inverted, so the seating face prints as a top face, with supports under the flange top only. Pusher ring inverted. Spanner teeth up. Knobs on an end face. Gussets under the hanger flange and the post. Cone shoulder under the lower 608. Lesson G6 |
| G9 | Closed | Allow-list holds exact part pairs only (no prefixes). A contact check also fails when the parts sink into each other (common volume > 0.05 mm³) |
| G10 | Closed | The formula checks were replaced: hanger I computed with its windows, rail holes checked for equal pitch and end distance; the rod-length line, which could not fail, is now an info line in the report, not a check |
| G11 | Closed (calc) | Rail inserts as a beam on an elastic foundation (K_INS 2…20 kN/mm): **43 N** per insert, **0.61 MPa** against the 1.8 MPa sustained limit; mutation added |
| G12 | Closed | Tools drawn and exported: P24 shaft setting cup, P25 feeler forks (stage 1, stage 2; 5 numbered thicknesses each), P26 spring length stop, P27 jig pads (3, on Ø59). The index jig moves to module 2, where it is used |
| G13 | Partly closed; rest moved to the CAD gate | D56 pad circle corrected to Ø59 (F4). Service (B-22) needs no hatch, because tensioning is from above. **Gate list:** B-20 belt insertion paths, the J1 dog sweep to the stall overtravel −68.9/178.9, v4 hero renders, `docs/guides/orders/module1_shopping.csv` regenerated from v4.2, D3 cable path. These are documentation and verification of geometry the current checks already pass; they get done before the "print this" message |
| G14 | Closed (calc) | Upper DIN 125 washer replaced by a printed Ø11 spacer on the pair, so it stays inside the Ø12.1 inner-ring face. Glue only the top 3 mm of the shaft (manual). Axial float 0.5 mm at the short corner |
| G15 | Closed | Knob hex from `FIT["nut_slot"]`, bore `FIT["m4"]`; the nut drops in |
| G16 | Closed | See G2; lengths picked from standard lengths for engagement: motor M3 × 6 (hole depth 4.5 assumed, asked in the measuring sheet), carriages M3 × 6, rail M3 × 8, foot M3 × 10. Shopping list updated |
| G17 | Closed | Post slot ±1.5 mm wider in y; only its u-ends stop the post |
| G18 | Open (manual) | Goes into the module 1 manual chapter: (a) two ≥ 40 mm blocks under the plate edges when it is upside down; (b) tape over the rail ends until the posts sit in their slots; (c) M4 rods stay cut by hacksaw (2 cuts, B-6 allows it); DIN 933 M4 × 55 left as an alternative in the list once availability is checked |
| Sourcing | Closed | 608 (6 in stock), DIN 125 M8, deck screws, DIN 562 thickness 2.2 added to the shopping list. MGN9H 2-block option and the 15 mm 310 loop are still unverified: availability check with the order (H6) |
