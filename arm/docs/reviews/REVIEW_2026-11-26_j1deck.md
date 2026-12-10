# Review: J1 drive deck v4.2 (`analysis/j1deck_v1.py`, open question #28), first CAD gate — 2026-11-26

Reviewer: independent agent (no author context). Scope: the deck only (intermediate pin and 608s, cage, motor hanger, one MGN9 rail, pull screws, plate cut-outs). Not in scope: the J1 joint stack.
Method: `run_physics.py` ends with ALL SCRIPTS OK. The key numbers were re-derived by hand in a scratch script that imports `j1deck_v1.GEO` and `forces()`. The deck positions were mapped into the base frame of `build_parts.py` (belt line at math angle −110°; `cadlib.polar` uses math angles from +X). No CAD was run.

## Verdict

**Not ready for the CAD gate.** The layout idea works: a straddled rotating pin, a cage hung from one carriage, one rail for both slides, and the springs set above the plate. The load numbers that matter are right or conservative. But several things would make a builder order, print and assemble and then find the deck does not work:

- the specified thumb screws cannot be bought at the needed length, and their real head hits the plate top (D1);
- the 20T hub sits inside the NEMA pilot boss. Once that is fixed, the motor top hits the hanger's thumb-screw head (D2);
- the motor connector sits inside the plate (D3), and missing it means reprinting the largest print;
- the stage-1 band takes only a 9 mm belt, although 10 mm belts are on the order list (D4);
- the 608 stack has zero axial float (D5), and the 608s cannot be pressed onto an m6 pin by hand (D6);
- with pitch and roll combined, the hanger carriage is at 1.00 of its allowable (D7);
- the second carriage on one rail goes against the shopping list and B-14 (D8);
- on one of the two possible rail sides the cage wall cuts the shell partition and the bundle notch, and the physics does not fix the side (D9).

Most fixes are small. D1, D2 and D7 are coupled through one number, the pull-screw height Z 93, so they must be solved together.

## Findings

| ID | Sev. | Finding (with numbers) | Evidence | Recommendation | Builder time |
|---|---|---|---|---|---|
| D1 | **Blocker** | **The pull screws cannot be bought as specified, and their heads hit the plate.** (a) Length: the shank from the head to the far side of the nut is 41.7 mm (cage) / 43.6 mm (hanger) at nominal. To start the thread with the spring free (L0 25 vs Lw 18.3, B22), add 6.7 mm minus the 3.25 mm slide travel. That needs **M4 × 50**, with a tail of 3–8 mm beyond the post or lug. DIN 464 M4 is standardised and stocked only up to about 20 (some lists 30) mm; no common M4 × 50 DIN 464 was found (**unverified**; treat as unavailable). (b) Head: `HEAD_H` "Ø12 × 7.5" is the **M3** size. DIN 464 M4 has a Ø16 knurl (k ≈ 8–9), **vendor value not sourced in the script**. At the jack axis Z 93 the Ø16 head reaches **Z 85, 2 mm into the plate top (87)**. Even the Ø12 washer, and a Ø12 head, end exactly at 87.0: 0 mm, so nothing can be gripped from below, and the washer drags on the plate. No check looks at the lower envelope. | `j1deck_v1.py` `HEAD_H`, `jack_z` = 87 + 0.5 + 2 + 3.5; my chain sums | Use **ISO 4762 M4 × 50** (common) with a **printed knurled knob Ø ≤ 14** pressed or glued over the head. Add a **3 mm deep relief channel in the plate top** under the cage head over its full setting and travel range (the hanger head sits over the motor hole). Model the real envelope: head, knob, washer and screw tail (E14). Add checks that can fail: head/washer bottom ≥ 1.5 mm above the plate or channel floor, engagement ≥ 1.2 turns at L0 with the slide at its stop, tail clear of the J1 housing flange (r 45, Z 87–92) and its M4 head at 250°/r 38. **Do not raise Z 93** (see D7). | Avoids a dead order (1–2 weeks) and a reprinted plate |
| D2 | Major | **The stack ignores the NEMA 17 pilot boss (Ø22 × 2), so the motor sits 2 mm too low. Fixing it makes the motor top hit the hanger thumb head.** `motor_face` = band top 26 + flange 1 + hub 7 + gap 0.5 = 34.5 puts the 20T hub top (34.0) 1.5 mm inside the pilot (32.5–34.5). Corrected: motor face ≥ 36.5, motor top ≥ **84.5** (86.0 with the 11.5 mm band of D4, more with a 20T hub of 8 mm). The folded hanger chain puts its head over the motor body (head u 130.7–138.2 vs motor u 114–156.5) with its bottom at Z 85 (Ø16) / 87 (Ø12): **0.5 mm, or −1.0 mm**. The table row "motor top below the plate top" protects the wrong neighbour: the plate is cut through there for the post. The 20T lengths (1, 7) are typed (H2). | `geo()` `motor_face`; `build_parts.py` `NEMA["boss"] = 22`; STEPPERONLINE 17HS19 drawing (pilot Ø22 × 2) | Add `NEMA_PILOT = 2.0` and size for the longest common 20T (hub 8, band 11). Replace the row with "motor top (incl. the rear connector, D3) ≥ 1.5 below the hanger head / knob / washer envelope". With D1's knob Ø ≤ 14 and the motor top at 86, the head bottom must be ≥ 87.5, so Z 93 still works with a Ø11 knob. Otherwise move the hanger head off the motor footprint by putting the hanger post on the −u side of the motor (check against the cage head chain). Decide this together with D7. | Avoids reprinting the hanger and the plate |
| D3 | Major | **The motor connector is inside the plate.** The motor top is at Z 82.5–86 and the plate runs from 72 to 87. The 17HS19-2004S1 class has its 6-pin plug on the side of the **rear end cap**, about 5–10 mm from the rear face, so at Z ≈ 74–80. Plug, latch and cable bend stick out ≈ 15 mm sideways. The motor cut-out ("lengthened by the travel") is sized only for the body. | STEPPERONLINE 17HS19-2004S1 listing (detachable cable at the rear cap); `geo()` | Fix the motor orientation: connector toward −y, away from the rail. Model a connector + plug + R10 cable envelope, and give the plate hole a side bay for it plus a cable route down past the hanger box to the floor. CAD check: connector envelope clear of everything ≥ 1 mm over the travel; a plug-insertion path from above. | Avoids reprinting P01, the largest print (≈ 15–20 h) |
| D4 | Major | **The stage-1 band fits a 9 mm belt only, but the order list says "9 or 10 mm".** `st1_z` = W_ST1 + 1.0 = **10.0 mm** between the 90T flanges. A 10 mm belt (marketplace width tolerance about ±0.3) gets 0 to −0.3 mm, so it rubs or climbs the flanges. B-16 and D56 asked for bands that take 9 or 10 mm (review: 11.5 + flanges). | `geo()` `st1_z`; the shopping list row "GT2 closed belt, 9 mm or 10 mm"; REVIEW_v42_builder B-16 | Band 11.5 (st1 16–27.5). Everything still fits: hub 27.5 → 29…40 = 11 mm, motor top 86 (see D2), pin span unchanged. Keep the 9 mm allowable in the checks. | Avoids stripping the deck to swap a belt (≈ 1 h) |
| D5 | Major | **The 608 stack has zero axial float.** Shoulder span (lower 608 seat floor 6.0 to upper shoulder 64.5) = **58.5**. Stack = 608 7 + washer 1.5 + pulley pair 41.5 + washer 1.5 + 608 7 = **58.5**. The span is printed across three bodies (foot, 49 mm wall, arm; G4: ±½ layer per face plus first-layer flare, ≈ ±0.3). If it prints short, the foot screws preload both 608s axially through the PETG pulley pair (binding, creep). A DIN 125 M8 washer is 1.6, not 1.5. | `geo()` `lo608_z`, `up608_z`, `st1_z`, `st2_z`, `RUN_GAP` | Design a float of 0.3–0.8 mm at the print corners: the span grows by 0.5 nominal, and the washer is a named part with its real thickness. Locate one 608 outer ring axially (the upper one, on its shoulder) and leave the other axially free in its seat (B12). Add a check `axial float` ≥ 0.2 at the short corner, which can fail. | Avoids a stiff intermediate and a rebuild (≈ 1 h) |
| D6 | Major | **The 608/pin fits are unspecified, and an m6 pin needs a press.** An ISO 8734 Ø8 pin is m6 (+0.006/+0.015); the 608 bore is 0/−0.008. That is a **6–23 µm interference**. By my estimate (Lamé, inner-ring land Ø12, μ 0.15) it takes ≈ **1.2–2.9 kN** per ring, and the upper ring could only be pushed through its balls. It contradicts D56 ("no bearing press") and E20. The outer-ring fit is also undefined. The lower 608's load direction swings ±41°…±64° with the reversing lateral push (Ry ±10 N vs Ru 5–13 N), so any radial clearance there becomes lost motion. **The same applies to `l1drive_v1` (J2, Ø8 × 40 ISO 8734 on the order list).** | my calc; `params.FIT["seat_608"]`; D56; shopping list "Dowel pin Ø8 × 40 (ISO 8734, hardened)" | Specify an **Ø8 h6 shaft** (linear-shaft stock, "8 mm × 60") or ISO 2338 h8. Inner rings slide on and are glued with the project epoxy (one adhesive). Outer rings go in `seat_608` (hand press, zero play; pushed by the outer ring with a printed drift, before the pin goes in). Order: upper 608 into the arm, then the pin through it, then the lower 608 onto the pin, then the foot. Compute the push force (E20). Change both the J1 and J2 order rows. | Avoids a blocked assembly or brinelled 608s (≈ 1 h + parts) |
| D7 | Major | **The hanger carriage has no margin once pitch and roll are combined, and no combined check exists.** Re-derived: hanger pitch = P1(+10 %) · (93 − 21) = 36.92 N × 72 mm = **2.66 N·m** (a pure couple, independent of the reference point) vs 2.99. Roll = 6.76 N × 47.75 + 4.08 N × 38 = **0.48 N·m** vs 4.35. The linear interaction (HIWIN-style equivalent static load, the usual rule) gives 0.889 + 0.110 = **0.999**. Every fix that raises the pull-screw axis (D1, D2) pushes it over 1: +1 mm on Z gives +0.037 N·m. The cage carriage is fine: 1.13/2.99 + 0.73/4.35 = 0.55. | `main()` sec. 4; my calc | Add a check `carriage combined` (ΣM/M_cap ≤ 1, both carriages, all corners). Then free margin for the hanger. Options: (a) **MGN9H** carriages on the same 100 mm rail, with the hanger carriage moved 8 mm toward J1 (rail ends still ≥ 0.7 mm; motor-weight pitch 0.03 N·m). Source the MGN9H rating first. (b) Lower the hanger pull axis only, by cutting the post's nut boss into the plate channel of D1. The author picks; the check must fail on the current numbers + 1 mm. | Avoids a carriage that brinells or rocks (re-order, ≈ 1 h) |
| D8 | Major | **"One rail, two carriages" conflicts with the order list and with B-14.** The "order THIS now" list says 4 × (MGN9C + 100 mm rail). A builder who already holds those sets must slide a carriage off one rail onto another, which is the ball-loss mistake B-14 forbids. Listings for "100 mm rail + 2 × MGN9C" exist for some sellers (**unverified**). The script claims "the list drops from 4 to 3 rails", but the list and the BOM (`14_budget_bom.md` row 21, 4 × 7 €) were not updated (F4). | the shopping list Module 1 v4.2 row; `14_budget_bom.md` | Order spec: "MGN9 rail 100 mm with **2 carriages pre-mounted**" (seller option). If the builder already has single sets, the manual gives the transfer method: butt the carriage's plastic dummy rail against the rail end, never free in the air. Better still, keep a fall-back layout on two rails. Update both lists in the same commit. | Avoids a dead carriage (≈ 1 h + re-order) |
| D9 | Major | **The rail side is undefined in the physics, and one side clashes.** In the base frame (belt line at −110°), with the rail on the +x side of the belt line (the across vector (0.940, −0.342)), the cage wall occupies X 12…26, Y −64…−103. That cuts the **shell partition** (X 15–17.4, Z 4–40, relieved only inside r 46; the wall is at r 66–104, Z 13–62) and blocks the **bundle notch** (X 14–18.4, Y −70…−50). On the −x side the wall sits at X −51…−77 and is clear. The hanger box corner then reaches Y −161.2 (−164.2 with travel) and enters the rear-left ballast compartment above its cross wall (Y −160…−162.4, Z ≤ 30), which is OK only if the hanger face plate stays above Z 30. | `build_parts.py` lines 216–220 (partition, notch, cross wall); my coordinates | Make the rail side an input (`RAIL_SIDE = −x`) and carry it into the CAD. CAD checks: wall/foot vs the partition and the notch; hanger face-plate bottom ≥ 31 (cross wall 30); ballast-height limit stated; bundle path from P18 to the notch clear of the deck. | Avoids reprinting the cage or the shell |
| D10 | Minor | **The pin-moment formula has a sign error (conservative).** `m_at()` adds the bearing loads `Ru_lo`/`Ry_lo` with the sign of the applied loads; they should enter as reactions (−). At the 30T band: from below, −11.6 × 38.5 + 54.1 × 27 = 1014; from above, 78.0 × 13 = 1014 (they agree); y: 211. So **M = 1036 N·mm, σ 21 MPa** (the script says 1992 / 40). `l1drive_v1` is correct. | `j1deck_v1.py` `m_at` | Use −Ru_lo/−Ry_lo and add a self-check: the moment from above equals the moment from below. | — |
| D11 | Minor | **The "pin glue" check uses half the radius and a torque path that does not exist.** It uses `z90/π/2` (14.3 mm) instead of r90 = 28.65, so T 0.26 instead of 0.53 N·m (= `T_int`). The 90T and the 30T are one print, so no belt torque passes through the pin bond. Only bearing drag does. | `main()` sec. 3 | Drop the check, or replace it with "pin does not turn in the pulley under 608 drag". | — |
| D12 | Minor | **Pin tilt leaves out terms, and its load case partly hides that.** Missing: arm bending under R_up (80 N, 33.5 mm, 14 × 27, E × 0.5): **44 µm**; foot bending: 15 µm; y-plane wall bending under Ry_lo 10 N: 44 µm (0.85 mrad). Total 3.9 → **3.95 mrad** of 4.36 (script 2.72). The carriage rock under the steady cage pitch moment (clone play, B-14) is also left out. For stage 1 the misalignment is pin tilt **plus** motor tilt, and both lean the same way relative to each other: pin top toward J1, motor top away. The hanger compliance is not computed. The 2 × tight-side load used here is about 1.8× the live-spring sum, which hides the gaps. The Gates "¼°" limit has no page reference (C6/H8). | my calc; `main()` sec. 3 | Compute stage-1 and stage-2 misalignment at the live-spring loads with all terms, including the carriage rock at the accepted play. Cite the Gates page, or mark the limit as an assumption. | — |
| D13 | Minor | **Checks that cannot fail, or measure the wrong pair (E18/E9).** Stack rows 1 and 2 compare `FLOOR_GAP` and `RUN_GAP` with themselves, so "deck stack fit" is always exactly 0.0. "Carriages on the rail" is 0 by construction at the −u end. The plate slot also allows 0.5 mm more travel than `TRAVEL`, so at the slot stop the carriage end-seal overhangs the rail end by 0.5. "Arm roof below the carriage face" measures the arm thickness above the 608 (6.0), not the carriage: the carriage (Z 62–72, y 28–48) overlaps the arm volume (top 71.5) at y 28–33.5, and the arm root section there is undefined (4.5 mm tall if it stops at Z 57.5 gives 4.1 MPa). "Rail clear of the hanger" compares two faces of the same rigid body. | `main()` sec. 1, 2 | Make `RAIL_U0_GAP` = 1.0 (far-end margin stays 2.2). Drop the tautological rows. Define the arm's step under the carriage in GEO (arm deepens below Z 57.5 for y ≥ 17, clear of the stage-2 strands at y ≤ 15) and check the section at y 28. | — |
| D14 | Minor | **DIN 562 M4 is 7 × 2.2, not 7 × 3.2 (3.2 is DIN 557).** The slot then lets the nut float 1 mm and tilt. The M3 row (5.5 × 1.8) is right. | `l1drive_v1.NUT` | Use `NUT["M4"] = (7.0, 2.2)` for DIN 562, or order DIN 557. Shared with `l1drive_v1`. | — |

Re-derivations that **agree** with the script:

| Quantity | Hand | Script |
|---|---|---|
| T0 and spring force | stage 2 T0 36.1 N, stage 1 18.0 N; Fs 33.1 / 33.6 N; Lw 18.3 / 18.2 (k = 81500 / (8 · 343 · 6) = 4.95 N/mm) | same |
| 608 loads (strength case) | upper Ru −78.0, Ry 16.2 → 80 N; lower Ru +11.6, Ry 10.2 → 15 N | 80 / 15 N |
| Seat pressure | 0.52 MPa | same |
| Cage stresses | arm 1.57, foot 0.53, wall 0.60 MPa | same |
| Wall bending and torsion | wall bending 11 µm; torsion with β 0.23 (exact ≈ 0.249 at b/t 2.48, so conservative): G = 385 MPa, θ = 3.17 mrad, 129 µm | same |
| Pitch moments at the ±10 % corners | cage 0.04–1.13 N·m; hanger 2.17–2.66 N·m | same |
| Yaw | 0: all u-forces at y 0, ΣF_u = 0 on each slide | same |
| Post bending | 1.74 MPa | same |
| Chains apart | 8.75 mm nominal, 6.0 mm with the spring spread (k ±15 %, L0 ±0.5), still ≥ 5 | 8.75 mm |

**Load model:** strength at 2 × tight side is a sound upper bound (1.8× the real strand sum). Moments at the live-spring sum 2·T0 at ±10 % are right, because with a live spring the sum equals the spring force / cos α. A combined pitch + roll check is needed (D7).

**No issue found** (checked):

| Item | Numbers |
|---|---|
| Plate ligaments | housing hole (r 29.5) to the cage slot (u 57.2): 27.7 mm; housing flange edge to the slot: 12.2 mm; the M4 insert at 250°/r 38 to the slot: 16 mm |
| Motor/post hole | at u 107–175 it is far from the housing, so it does not reduce the J1 tilt stiffness noticeably |
| Base edge | the deck end (u 185.2) lies at (−63, −174), 12.8 mm inside the inner wall and 16 mm from the plate edge |
| Stop block, P18, switch | stop block r ≤ 45 vs the cage at r ≥ 57.6 (with travel); the stop-block bolt at 230°/r 52 is 2.5 mm clear of the slot; P18 (168°) and the switch (330°) are far from the deck |
| Belt envelope | stage-2 strands at y ≤ 15 near the cage, 18 mm clear of the wall; stage-1 strand ≥ 4 mm inside the wall face |
| Belt threading | at the cage's −u stop the 310 loop has ≈ 6 mm of slack around the 30T, enough to fit it. The 310 cannot pass over the 90T flange at the same time (minimum loop ≈ 368 mm), which fixes the order in the walk-through |

## Sourcing

| Part | Spec | Where | Risk | Substitute |
|---|---|---|---|---|
| Pull screws | M4 × 50, finger-turned, 2 per robot (+2 for J2) | DIN 464 M4: stocked 6–20 (some 30) mm; **M4 × 50 not found (unverified)** | **High** | ISO 4762 M4 × 50 + printed knob (D1); DIN 466 knurled nut on M4 rod + jam nut |
| Intermediate pin | Ø8 × 60 | ISO 8734 Ø8 × 60 is a catalogue size (Accu, Misumi, eBay), but m6 means a press (D6) | Medium (fit) | Ø8 h6 linear shaft 60 mm ("optical axis", marketplace length options; unverified at exactly 60), or ISO 2338 h8 Ø8 × 60 |
| Linear guide | 100 mm MGN9 rail with **2** × MGN9C | "2 blocks" option exists on some listings (**unverified**); the current list orders 4 single sets | Medium | see D8; MGN9H if D7(a) is taken (rating to source) |
| Motor pulley | GT2 20T, 5 mm bore, 9/10 mm belt | sold as "for 10 mm belt": band ≈ 11, hub 6–8, flanges ≈ 1 (lengths vary; typed in the script) | Medium | design for hub ≤ 8, band 11 (D2, D4) |
| Stage-1 belt | GT2 closed 240 mm, 9 or 10 mm | 9 mm: Gates 240-2MGT-09 (industrial, 10–20 €); 10 mm closed 240 on marketplaces (likely, unverified) | Medium | 10 mm, once the band is 11.5 (D4) |
| J1 motor | NEMA 17, 48 mm (17HS19-2004S1 class) | common | Low | connector at the rear cap (D3) |
| Square nuts | DIN 562 M4 (7 × 2.2) / M3 | common | Low | DIN 557 M4 (7 × 3.2) if the slot stays 3.2 (D14) |
| Washers | DIN 9021 M4 (Ø12 × 1.0) | common | Low | — |
| Tension springs | 1.0 × 8 × 25, ground | common in assortments | Low | weighed on the kitchen scale (B-6), so stainless is fine |
| Bearings | 608ZZ × 2 | builder has spares | Low | — |
| 608 spacer | 8 × (≤ 12–14) × 1.5 shim | DIN 988 shims 8 × 14 × 1.0/1.5; DIN 125 M8 is 16 × 1.6 | Low | name it, with its real thickness (D5) |

## Assembly walk-through (inexperienced builder, plate upside down on the bench, J1 in the plate, before Q01/L1)

1. **Rail + 2 carriages onto the plate underside.** M3 screws from the rail face; slide the carriages to reach all 5 holes. *Risk D8:* moving the second carriage between rails.
2. **Cage top to the cage carriage.** 4 × M3 up into the carriage. The thread in the carriage is only about 3 mm deep, so screw length = flange + ≤ 3. The post goes through the plate slot first. The inner screw pair at y 30.5 lies outside the wall (y ≥ 33.5) in the cage top. The outer pair at y 45.5 needs a counterbore through the 49 mm wall: Ø6 at y 45.5 breaks through the outer face (48) by 0.5 mm (E15). A long ball-end key is needed. *OK on the bench; impossible once the pulley pair is in (key path at r 30.9 vs the 90T flange r 30.1), so this is a fixed order.*
3. **Hanger + motor** (motor screwed to the face plate on the bench) onto the second carriage; the post goes through the motor/post hole. Plug the motor cable now. *Risk D3: no room for the plug.*
4. **Pin into the pulley pair** (bond_8). The pin must stick out 8.5 mm below and 9.0 mm above. *Risk E19:* epoxy pushed along a 41.5 mm bore ends up on both 608 journals. Needs a printed length gauge, glue on the middle third only, and the ends masked.
5. **608s.** With an m6 pin they cannot be fitted by hand (D6). With h6: push the upper 608 into the arm seat by its outer ring, then slide the pin through.
6. **Belts.** The 310 goes onto the 120T first, over the rotor end (it cannot pass the 90T flange together with the 120T flange). The 240 goes onto the 90T in hand and over the 20T past the shaft end. Then bring the pulley pair in with its 30T inside the 310's end loop, with both slides at their J1-side stops. About 6 mm of loop slack is available; that is enough.
7. **Lower 608 + foot.** The foot closes the cage: the belts are now captive until the foot comes off (intended). Foot screws into inserts in the wall end (walls ✓). *Risk D5:* the pulley binds if the span prints short.
8. **Plate onto the shell.** Rail side and hanger face plate vs the partition, the notch and the cross wall (D9).
9. **Pull screws and springs, from above.** Thread each screw with the spring free; that needs about 9.6 turns to the fork length. Set with the feeler fork. *Risks D1/D2:* the head is on the plate or the motor top, and a DIN 464 of this length does not exist. Hand torque ≈ 0.03–0.04 N·m (thread 0.016 + head 0.017): finger-turnable ✓. L1 tail 38 mm above: reachable ✓ (E21).
10. **Service.** Changing a belt needs the plate lifted (foot screws face the floor, 1 mm gap) and the foot off. The stage-2 belt is also linked with the cable bundle, which runs from the tube to P18 to the stop block, so the bundle must be unhooked first. This is outside the deck scope, but the manual should say so.

## CAD-gate checklist (features, plus checks that can fail)

**Geometry from `j1deck_v1.GEO`, with these additions to GEO:**
- rail side (D9);
- hanger box and face-plate Z;
- NEMA pilot and 20T envelope at the longest listing (D2);
- connector envelope (D3);
- arm step under the carriage (D13);
- carriage hole pattern 15 × 10, M3 × 3 deep;
- plate holes: cage slot (u and y), motor/post/connector hole, D1 head channel;
- lug footprints and their inserts;
- screw, knob, washer and tail envelopes;
- the named 608 spacer;
- the axial float (D5).

**Checks (each must fail under a mutation in `tests/config.py`):**

1. All-pairs interference ≥ 1 mm over both slides' full travel (both ends) and the J1 sweep. Must include: cage vs stop block / P18 / housing / 120T; hanger vs cross wall and ballast zone; wall/foot vs partition and bundle notch; motor connector vs plate; heads/knobs/washers vs plate top, motor top and the J1 flange and its head at 250°.
2. Rotating vs stationary ≥ 1.5 (Y13d). **The current GEO fails this:**
   - pin top 0.5 mm under the arm relief;
   - pin bottom 1.0 mm above the floor;
   - 90T flange 3.4 mm from the wall (OK).

   Fix the pin ends or whitelist them with a reason.
3. Load-path contacts gap ≤ 0.05: each screw head/knob → washer → spring → lug/post face; nut in its slot face; 608 outer rings on their shoulders (one located, one free, D5); pin in both inner rings.
4. Carriages on the rail at the **slot** stops (not at `TRAVEL`) ≥ 0.5 mm.
5. Screw engagement ≥ 1.2 turns at spring L0 with the slide at its stop; tail clearances (D1).
6. Holes in material (E15): carriage counterbores in the wall; lug inserts vs the slot/hole edge (both lugs start exactly at a slot end: 0 mm ligament); post nut slot walls; foot inserts.
7. Tool paths (E14): carriage M3 keys before the pulley pair goes in; motor face screws; foot screws; knob finger envelope (≥ 8 mm free beside each knob in ±y, 6 mm between the knobs at the worst corners).
8. Insertion paths (E1): upper 608 into the arm from below; pin through it; pulley pair rises 7.5 mm into place with the belts on; foot onto the lower 608; post through the slot while the cage is bolted on.
9. Band alignment: 20T band centre = 90T band centre ± 0.5 within the 20T set-screw range; 90T band 11.5 (D4).
10. Combined carriage moments from the CAD positions (D7) and the corrected pin moment (D10), reported from shapes, not constants (E23).
11. Print size and orientation: cage (arm + wall + post as one print) ≤ 240; horizontal M4 holes in posts/lugs as teardrops (G5).
12. Plate (P01, 230 × 240): print after the deck checks pass. It is the largest print, and D3/D1 cut-outs on it cannot be added afterwards.

## Lessons-learned compliance

| Item | Status |
|---|---|
| A1 / A2 | ✓ pin outside the torque path. Pulley pair centred by bond ribs (e ≤ ≈ 0.08 at clearance + scatter, B24); not yet in the J1 accuracy budget (partial) |
| A6 | ✓ rails, springs unclamped |
| B1 / B4 / B20 | ✓ PETG stresses 0.5–1.7 MPa; spring ends on PETG at 1.5 MPa |
| B7 | ✗ real mating dimensions: DIN 464 head (D1), DIN 562 thickness (D14), NEMA pilot (D2) |
| B12 | ✗ the axially free ring is undefined (D5) |
| B22 | ✗ thread engagement at spring L0 not computed (D1) |
| B23 | ✓ spring force on the kitchen scale (B-6) |
| C4 / C8 | ✓ exact spans, ±10 % in T0 |
| C6 | ✗ partial: Gates ¼° uncited (D12) |
| E1 | ✗ insertion paths not yet defined (fits, D6) |
| E2 | ✓ nut walls in post and lug |
| E9 / E18 | ✗ D13 |
| E14 | ✗ D1 |
| E15 | ✗ open: counterbore breakout, lug ligaments |
| E19 | ✗ pin glue squeeze-out (walk-through step 4) |
| E20 | ✗ D6 |
| E21 | ✓ adjustments above the plate |
| E24 | CAD gate |
| E26 | ✓ mostly. GEO now exists, but the hanger box, face plate, pilot, connector, carriage screws and plate holes are not placed (D2, D3, D9) |
| G4 | ✗ D5 |
| G5 | CAD gate |
| H2 / F4 | ✗ typed `HEAD_H` and `PULLEY20`; shopping list and BOM not updated for one rail (D8) |
| H7 / H8 | literal limits `TAIL_GAP` 5 and "chains apart" 5 mm (finger room) are unexplained assumptions; state the reason |
| F1 | ✗ two arithmetic errors found by hand (D10, D11), both conservative or irrelevant |

## Author response

| ID | Status | Change (numbers from `results/j1deck_v1.md`) |
|---|---|---|
| D1 | Closed (calc), open (CAD) | Pull screws: ISO 4762 M4 × 55 with a printed knob Ø14 × 8 glued on (no DIN 464). The jack axis is now computed: knob and washer bottoms ≥ 1.5 above the plate top and the motor top → Z 96.2. New check 'screw length': cage needs 50.2, hanger 52.2 → M4 × 55, tails 7.9 / 8.0 mm. CAD: knob part and its glue socket. |
| D2 | Closed | `NEMA_PILOT` 2.0; 20T at 1 + 11 + 8 (longest common). Motor face 39.7, top 87.7. Stack rows "hub below the pilot" (0.5) and "knobs above the motor top" (1.5) replace the old row. |
| D3 | Closed (CAD, 2026-11-27) | Connector envelope in GEO (`conn`: toward −y, 15 out; with the 38 mm motor Z 68.2–75.2). Plate bay widened by the plug travel (12 mm) so the plug comes out sideways from above (CAD [5] insertion path, free past plate and hanger). Cable envelope Ø6 straight down to the shell floor. Check: plug and cable vs plate, shell, stop block, anchor, bundle, rail at both slide stops, worst 2.0 mm ≥ 1.0. |
| D4 | Closed | `BAND1` = 11.5 (Z 16.9–28.4); hub to the 30T band 10.1 mm. |
| D5 | Closed (calc) | Upper 608 is the locating bearing (inner ring glued); the lower inner ring slides on the shaft. `AX_FLOAT` 1.0, washers DIN 125 1.6 ± 0.2, span ±0.3 → 0.3 mm at the short corner. New check 'axial float' (mutation 0.5 fails). |
| D6 | Closed | Ø8 h6 hardened linear shaft (60 J1, 40 J2) on both lists, slip fit to 8 µm interference. Outer rings in `seat_608` (hand press, zero play). Assembly order in the script's assumptions. |
| D7 | Closed | Two MGN9H on one rail (Remlagret rating, `params.MGN9H`). New check 'carriage combined' (ΣM/M_cap): cage 0.32, hanger 0.51. The mutation back to MGN9C fails (1.01). |
| D8 | Closed | Shopping list: J1 rail = "MGN9 rail 150 mm with 2 × MGN9H pre-mounted"; J2 keeps 2 single MGN9C sets (if 4 were ordered, 2 are spare). BOM re-summed: ≈ 253 €. |
| D9 | Closed (calc), open (CAD) | `ANG_U` and `y_dir` (rail on the −x side, −200°/160°) in GEO; the CAD reads them. CAD checks: wall/foot vs partition and notch, hanger face plate ≥ Z 31 (4.6 mm margin in the stack table), bundle path, rail end u 190 inside the shell wall. |
| D10 | Closed | `shaft_loads()` signs reactions as reactions; self-check from below = from above (5.7e-13). M 1020 N·mm, σ 20 MPa. |
| D11 | Closed | Glue check removed (one-print pair: no belt torque through the bond). |
| D12 | Closed (calc), open (CAD) | Tilt at the live-spring loads with arm, foot, wall u + torsion and wall y: 2.53 mrad vs ¼°. The ¼° limit is marked as an assumption. Hanger box stiffness goes to the CAD gate. |
| D13 | Closed | Tautological rows and 'rail clear of the hanger' removed. Slot ends are the hard stops (TRAVEL + 0.5) in 'carriages on the rail' (10.7 mm) and 'carriages apart' (13.5 mm). Arm root under the carriage defined (Z 45–62 for y ≥ 17): 1.06 MPa. |
| D14 | Closed | `l1drive_v1.NUT["M4"]` = (7.0, 2.2), shared. |

Re-review: scoped (this table + the `j1deck_v1.py` diff).

## Re-review (scoped)

Scope: commit 7e2a7d9 (`git diff dbe04c3..7e2a7d9` for j1deck_v1, l1drive_v1, params, tests/config, shopping list, BOM) and `results/j1deck_v1.md`. Running `run_physics.py --only j1deck_v1,l1drive_v1` gives ALL SCRIPTS OK, and the results match git. I re-derived the numbers below by hand.

**Verdict: nearly ready.** D1–D14 are closed, or carried to the CAD gate with a GEO entry. Five small new issues remain:
- the h6 shaft does not always slide (D16);
- the M4 × 55 thread length (D17);
- the arm step against the stage-2 strand (D18);
- two new checks that cannot fail (D19);
- chains-apart at the spring corners (D21).

D15 and D20 are cheap wording or CAD items. Fix D16–D18 before the CAD gate. None needs new physics beyond a few lines.

### Hand checks of the changed numbers

| Item | Hand | Script | Note |
|---|---|---|---|
| Axial float | 1.0 − 0.3 − 2 × 0.2 = **0.3** short corner, 1.7 long | 0.3 / 1.7 | ✓ Built into GEO (`pair_z`), but the check reuses the same constant (see D19) |
| Screw chain, cage | 1 + 25 + 10 + 7.5 + 7 − 1.1 + 0.84 = **50.2** → M4 × 55; tail 55 − 47.05 = **7.95** | 50.2 / 7.9 | ✓ |
| Screw chain, hanger | 1 + 25 + 14 + 7.5 + 5 − 1.1 + 0.84 = **52.2**; tail **8.0** | 52.2 / 8.0 | ✓ Tail tip at the worst corner u ≈ 198.5 → Y ≈ −186.6, inside the plate edge (−190). Cage tail ≥ u 44 vs the housing button head (u ≤ 42.7, Z ≤ 94.2): clear, above (screw bottom Z 94.35) and beside |
| Jack axis | motor top 16.35 + 2 + 11 + 8 + 0.5 + 2 + 48 = **87.85**; + 1.5 + 7 = **96.35** | 96.3 | ✓ (author table and D58 say 96.2 / 87.7 / band 16.9–28.4; results say 96.3 / 87.8 / 17.1–28.6: stale text, F4) |
| Combined, MGN9H | caps 18.62/3 = 6.21, 19.6/3 = 6.53. Hanger 36.92 × 73.5 = 2.71 N·m → 0.437 + roll (6.76 × 45.9 + 4.08 × 38 = 0.465) / 6.53 = 0.071 → **0.51**. Cage 1.33/6.21 + 0.72/6.53 = **0.32** | 0.51 / 0.32 | ✓ Single-vendor rating (Remlagret, generic). The ratios vs MGN9C (MR ×1.5 ≈ C0 ratio; MP ×2.1 for the longer block) are plausible; the margin is large enough that a 30 % lower real rating still passes |
| Shaft moment | reactions Ru_up +75.9, Ru_lo −9.5, Ry_up −16.4, Ry_lo −10.0; at the 30T band 995 (u), −215 (y) → **1018 N·mm**, 20 MPa | 1017 | ✓ The self-check is meaningful: it uses force and moment balance |
| Tilt terms | live +10 % loads 73.4 / 36.9 N → R_up 48, R_lo 13. Arm 26, foot 13, wall-u 6, torsion 73, wall-y 43 µm → 2.50 mrad | 2.50 | ✓ (exact vector sum 2.43; the script is conservative). Carriage rock and hanger tilt are deferred to the CAD gate, so D12 stays carried |
| Arm root | 78 × 28 / (17 × 27² / 6) = **1.06 MPa** | 1.05 | ✓ |

### Status of D1–D14

| ID | Status | Note |
|---|---|---|
| D1 | Closed (calc) | Knob Ø14 × 8 at Z 96.35: 2.35 mm above the plate, 1.5 mm above the motor top. See D17 (thread length) |
| D2 | Closed | Pilot and 20T at 1 + 11 + 8 are modelled; the 20T band is centred on the 90T band |
| D3 | Carried to CAD | Envelope in GEO (Z 77.8–84.8, out to y −36) |
| D4 | Closed | 11.5 mm band |
| D5 | Closed | Upper ring locating, lower ring floating. See D15 (shoulder reliefs) and D16 (the lower ring must really slide) |
| D6 | Closed in principle | See D16 and D20 |
| D7 | Closed | 0.51 |
| D8 | Closed | Shopping list and BOM updated. The BOM text still says "inside the 250 € guide by ≈ 2 €" at 253 € (F4) |
| D9 | Closed (calc), carried to CAD | `y_dir` −200°. I checked: rail end at u 190 lies at X −96.5…−104.9, Y −164…−167, i.e. 6.9 mm inside the inner wall (X −111.8) and 10 mm from the plate-bolt boss at (−105, −180); it sits above the cross wall (Z 65.5 vs ≤ 30). Rail start u 40 is 7 mm outside the stop block (r 45) and 4.7 mm from the stop-block bolt boss |
| D10 | Closed | |
| D11 | Closed | |
| D12 | Closed for the cage terms | Carriage rock and hanger tilt are carried to the CAD gate |
| D13 | Closed | Slot stops are modelled; the arm step is defined (see D18) |
| D14 | Closed | Both scripts |

### New findings

| ID | Sev. | Finding | Recommendation | Builder time |
|---|---|---|---|---|
| D15 | Minor | **The shoulders over and under the 608s must clear the inner rings.** `arm_z` puts a 1 mm roof right on top of the upper 608 (64.6–65.6) with only a "relief" for the shaft end. The foot floor (5–6) sits directly under the lower 608. If either relief is only shaft-sized, the rotating inner ring face (Ø8–12) runs on a stationary shoulder at 0 mm. The roof is also where squeeze-out from the glued upper inner ring collects, because the bench assembly is upside down (E19). | Make both shoulders annular, touching only the outer ring (Ø ≥ 16, outside the inner-ring land and the shield; params `land_o` 19). CAD check: inner-ring face to stationary ≥ 0.5 mm with a section, plus a glue-relief groove under the upper ring. | Avoids a dragging intermediate (≈ 1 h strip) |
| D16 | Major | **An h6 shaft does not reliably slide into a 608.** h6 is 0/−9 µm and the 608 bore is 0/−8 µm, so the pair is interference in roughly half of the random combinations (up to 8 µm). By the same Lamé estimate as D6, 8 µm over 7 mm is ≈ 1.5 kN. The script claims "pushed on by hand", and the floating lower ring (D5) must slide over 8 mm of shaft as the foot goes on. | Specify **Ø8 g6** (−5/−14 µm, also common as 3D-printer shaft, often listed g6). That gives 0–14 µm clearance; the upper ring is glued, the lower slides. Or keep h6 with the acceptance test "the 608 slides on by hand; if not, use the other shaft end or a spare 608". Same for `l1drive_v1`. | Avoids a stuck foot or a hammered bearing (≈ 1 h + parts) |
| D17 | Major | **ISO 4762 M4 × 55 is normally partly threaded (b = 20 mm), and the nut can sit outside the threaded zone.** The nut's near face from the head is 38.95 nominal (cage) / 40.85 (hanger). At the near stop with the spring at its high-force or stiff-spring length (S 43 N, k −15 %, Lw ≈ 14.7) it is ≈ **31.6 / 33.6 mm**, but the thread starts at 55 − 20 = **35**. The screw then bottoms on its shank before the tension is reached. The `screw` check does not model the thread length. | Order "M4 × 55 **fully threaded**", or M4 threaded rod cut to 55 with a jam nut under the glued knob. Add `THREAD_B` and a check: nut near face ≥ L − b at the shortest chain. | Avoids a second order (1–2 weeks) |
| D18 | Major | **The arm step at y ≥ 17 (down to Z 45) meets the stage-2 strand.** The +y strand leaves the 30T at (Δu +3.7, y 8.8) relative to the shaft, with slope tan α = 0.417. At the arm's −u edge (Δu −13.5) its pitch line is at y 15.9 and its back (+≈1.1) at **y 17.0**, inside the Z 40–56 band. That is **0 mm** to `ARM_LOW_Y` 17, with a 68.7 mm free span that flutters. The comment "strands stay at y ≤ 15" is wrong at the arm edge. | `ARM_LOW_Y` ≥ 20 (3 mm clear), or keep the arm above Z 57.5 for y < 20. The root at y 28 is unchanged (1.06 MPa). Add a strand-to-arm check computed from the tangent geometry; it can fail. | Avoids a reprinted cage |
| D19 | Minor | **Two new stack rows cannot fail (E18/E24).** The `motor_face` row is built from `MOTOR_GAP`, so "20T hub top below the NEMA pilot" equals `MOTOR_GAP` by construction. `jack_z` is derived from `KNOB_CLR` (motor top 87.85 > plate top 87), so "knobs above the motor top" equals `KNOB_CLR`. Both pin "deck stack fit" at exactly 0.0, so the reported worst margin carries no information. 'Axial float' is the input minus constants and is not measured from GEO. | Make `jack_z` and `motor_face` inputs (E24) and keep these rows as real checks. Compute the float as `pair_z[0] − WASH8.t − lo608_z[1]` at the tolerance corners. | — |
| D20 | Minor | **"Linear shaft … cut 60 mm and 40 mm" reads as if the builder cuts it.** Hardened chrome shaft cannot be hacksawed with hand tools (D47). The shaft ends also need a chamfer to enter the 608 bore. | Order it seller-cut ("8 mm × 60 mm", "8 mm × 40 mm", chamfered); most shaft sellers offer cut lengths. | Avoids a failed cut (≈ 0.5 h + re-order) |
| D21 | Minor | **"Jack chains apart" passes only at nominal spring lengths.** With the knob 8 long and the stops at ±3.75 it is 6.75 mm nominal. With the weighed-spring spread (k +15 %, L0 +0.5 → Lw +1.35 each) it drops to **≈ 4.0 mm** against the 5 mm finger limit. The 5 mm is itself a literal (H8). | Evaluate the check at the Lw corners and state why 5 mm. Cheap fix: knob length 6 (+4 mm), or move the cage lug 2 mm toward J1 (the slot allows it). | — |

### Sourcing and builder pass on the changed parts

| Part | Assessment |
|---|---|
| **150 mm MGN9 rail + 2 × MGN9H pre-mounted** | A seller option on common marketplaces (not verified here). It removes the carriage transfer (B-14). ≈ 15 € is plausible. The row tells the builder exactly what to choose ✓ |
| **Ø8 shaft** | g6 rather than h6 (D16); seller-cut and chamfered (D20) |
| **M4 × 55 + printed knob** | M4 × 55 is a standard but less common length; "fully threaded" narrows the choice (D17). Threaded rod + jam nut is the fall-back that always works. The knob is glued with the project epoxy and carries 0.04 N·m: fine. It needs a printed knob part with a hex socket in the CAD (author item D1) |
| **J2 4 → 2 single MGN9C sets** | Clear note for builders who already ordered 4 ✓ |

## Author response to the re-review

| ID | Status | Change (numbers from `results/j1deck_v1.md`) |
|---|---|---|
| D15 | Closed | Annular shoulders, bore Ø16 between the inner-ring face Ø12.1 (+0.5 each side) and the outer-ring land Ø19: new check 'shoulders on the outer rings'. CAD: section check of the inner-ring face to the stationary parts ≥ 0.5, and a glue-relief groove under the upper inner ring. **CAD (step 3):** check '608 inner-ring faces clear of the cage and foot' (inner-ring annulus Ø8–12.1 vs P05b/P05c): **1.95 mm ≥ 0.5**. No separate groove: squeeze-out from the upper inner-ring bond can only reach the Ø8 washer and the pulley hub, which turn with the shaft; the stationary cage is 1.95 mm away. |
| D16 | Closed | Ø8 **g6** shaft: +3 µm interference to 14 µm clearance. Shopping list, BOM, D58 and `l1drive_v1` updated. |
| D17 | Closed | M4 threaded rod (DIN 976, fully threaded), cut 55, knob Ø14 × 6 with a captive hex nut, glued on. Shopping list: 0.3 m rod + 2 hex nuts. |
| D18 | Closed | `ARM_LOW_Y` 22. New check 'arm step clear of the strand', from the tangent geometry over u ±19.9 (carriage length): strand back at y 19.8 → 2.2 mm (≥ 2). The mutation y 17 fails. |
| D19 | Closed | `ST1_Z0`, `MOTOR_FACE`, `JACK_Z` are inputs. The float is measured from GEO (1.1 nominal, 0.4 short corner); hub/pilot gap 0.8, knob over the motor top 1.8. Three mutations fail (ST1_Z0 16.8, MOTOR_FACE 39.5, JACK_Z 95). |
| D20 | Closed | Shaft seller-cut and chamfered (shopping list). |
| D21 | Closed | Chains checked at the long-spring corner (L0 +0.5, rate +15 %) with knob length 6: 8.0 mm. The 5 mm limit is `FINGER` (a fingertip between the knobs). |
| D8 (text) | Closed | BOM total line: "about 3 € over the 250 € guide, accepted (D47/D49)". |
| (numbers) | Closed | D58 now quotes the current results: Z 97.0, band 17.2–28.7, motor top 88.2, float 1.1 / 0.4. |

No further re-review: the remaining changes are this table's checks, each with a failing mutation, and no new design.
