# Review 2026-12-01 m2release: module 2 (L1 + J2 elbow + tail drive), MR gate "printable"

Scope: `docs/design/95_release_plan.md` (MR gate), `docs/design/92_lessons_learned.md` (all, incl. E30), D56–D60 and every module-2 amendment,
`REVIEW_2026-11-27_m2pre.md` (L1–L32 with responses), `docs/guides/orders/module2_order.md`, the shopping list, `docs/design/14_budget_bom.md`,
`analysis/j2_v4.py`, `l1drive_v1.py`, `cable_v11.py`, `hardware/lib/params.py`, `hardware/2_elbow/build_parts.py` + `check_report.txt`,
`hardware/system/build_system.py`, `build_assembly.py` + both check reports, `hardware/1_base/build_parts.py` (P01 arrow, J1 stops),
`tools/docgen/module2_bom.py`, `docs/manual/tex/m2_manual.tex` + `generated/m2_macros.tex`. Recent commits `d6ece00..HEAD` read in full.

`run_physics.py`: **ALL SCRIPTS OK**, no result drift. Module-2 CAD not rebuilt; geometry questions answered with `fcq.py` on the
committed `Elbow.FCStd` (probes quoted in the rows). Hand numbers are shown in the rows.

## Verdict

**Not releasable yet: one Blocker and three Majors.** All four are cheap to fix now (two parameter/formula changes, one tool part,
manual text) and expensive after printing and gluing.

- **Blocker M1:** the J1 glue alignment arrow (P01, 30°) and the Q01 line (90°) are computed in a different angle convention from the
  module-1 stops. Following the manual, L1 is glued **210° away from the layout direction**, and the arm cannot reach the right half of
  the board or the right tray. Q01 is then glued onto the J1 tube for good.
- **Major M2:** the system workspace sweep and the linked assembly read "J1 −50…+160" as an angle from +X. The layout and module 1
  measure it from +Y, clockwise. The gate-6 sweep and the "450 mm free behind J1" rule therefore do not cover J1 140…170°.
- **Major M3:** the counterweight bottle cannot hang. The tail-wall hole is 69.5 mm above the table in the Step C fixture and about
  164 mm above it in Step G, but a 0.5 l bottle is about 200 mm tall.
- **Major M4:** the J2 tension forks were never drawn. The manual's Step H needs them, and the J1 forks (17 steps) do not cover
  stage 2 (21 steps).

The rest holds up well. The fixture (check [14]) re-derives correctly, as do the screw lengths, the cassette, the tie height, the bonded
lengths and the mass feed. The manual order is buildable and agrees with D56/L1/L22/L25.

## Findings

| ID | Severity | Finding (with numbers) | Evidence | Recommendation | Builder time |
|---|---|---|---|---|---|
| M1 | **Blocker** | **J1 glue alignment uses mixed angle conventions.** Module 1 measures J1 from +Y, positive toward +X (clockwise): the rotor is drawn turned by −J1 (`build_parts.py:851`), and the dog at polar 90° meets the −60° stop face at polar 157.5° = 90 + 60 + 7.5 (`stop_faces`). The −60° stop is therefore the rotor's **counter-clockwise** end (ρ = +60° CCW). The layout gives L1 at polar t1 = 90 − J1, so at J1 −60° L1 should point to polar **150°**, and the Q01 line (L1 frame +90°, CCW, `MARK_TOOL.rotate(+90)`) then lies at polar **240°**. The arrow is `ARROW_A = glue_j1 + q01_mark_ang = 30°`, cut CCW from +X. Line over arrow ⇒ L1 at polar 30 − 90 = **−60°** on that stop, which is 210° off. The rotor then moves CW 230° to its other stop, so L1 covers polar −60° → −290° (= 70°). Task poses need polar −42…+99° (right pick (290, 120): t1 −35.9°; right near corner (207, 100): −41.7°; far-left corner: +98.9°). Everything right of −60° going CCW, i.e. the right tray and the right half of the board, is unreachable. Second fault: the manual says "turn J1 onto its −60° stop" without a direction, so the builder has 2 stops to choose from (choosing the other one gives yet another mapping). The CAD checks only that the arrow and the line are cut into material and visible; nothing checks the two together at the glue pose (E18). | `params.ARM` glue_j1/q01_mark_ang; `build_parts.py:24, 234–243, 117–119`; `build_parts.py:120–129`; `build_layout.py:84 j1_from_y`; D56 L8 amendment ("centreline notch over a −60° arrow") | Define one convention in `params` (J1 from +Y, clockwise, as layout and module 1) and draw the arrow at polar `90 − glue_j1 + q01_mark_ang` = **240°** (P01 is not printed yet, L30). Add a check in `build_assembly.py`: module-1 rotor turned to its −60° stop, module 2 placed at polar 90 − J1, mark over arrow within 1°, and L1 at both stops matching the layout's range. Manual Step G: "turn J1 **counter-clockwise seen from above** until it stops". | Saves Q01 (≈ 6 h print), the J1 tube bond and a rebuild of L1 |
| M2 | **Major** | **The whole-arm sweep and the linked assembly use J1 as a polar angle.** `build_system.py:631` sweeps `t1 in range(-50, 161, 15)` and `place()` turns L1 by t1 from +X. The refinement filters −50 ≤ t1 ≤ 160. The real range is polar 90 − J1 = **−70…+140** (hard stops −80…+150). Not swept: polar −70…−50 (back-right, J1 140…160), the stop overtravel, and the layout stow pose (J1 150 = polar −60). Swept instead: polar 140…160, which the arm cannot reach. The "free space behind the robot" result of 427 mm at "J1 −50°" is really polar −50 = J1 140. At J1 160 (polar −70) with J2 15° the arm reaches roughly y ≈ −282 − 300·sin 55° − head ≈ **−550 mm**, past the 450 mm placement rule. `build_assembly.py` also puts "J1 0 = L1 along +X" and sets the joint limits to the hard stops [−60, 170] in FreeCAD's CCW sense, so the limits are mirrored. | `build_system.py:381–393, 624–662, 678–683`; `check_report.txt` "427 mm at J1 −50°"; `check_report_assembly.txt` "J1 0 deg (L1 along +X)", "limits = the hard stops [−60, 170]" | Use t1 = 90 − J1 in the sweep, the refinement, the back-reach rule and the assembly (limits negated or applied in the clockwise sense). Re-run and either raise BACK_FREE or set a firmware J1 soft limit, and write it into docs/design/12 and the manual. Gate item 6 is not met until this is done. | Avoids a wrong placement rule (arm hits a wall/monitor behind the robot) |
| M3 | **Major** | **The counterweight bottle cannot hang (Steps C and G).** Step C: bar top Z 100, table Z 95, tail-wall hole (stage-2 jack-screw axis) at **Z 164.5**, i.e. 69.5 mm above the table. Step G: base on the table at Z 0, hole at about **164 mm**. After the M1 fix the tail points to polar −30° at the glue pose, at (172, −100): over the table, 90 mm inside the clamped back edge (y −190). A 0.5 l PET bottle is about 190–210 mm tall plus string and hook. It rests on the table, gives an unknown part of its weight, and the builder concludes the frame balances. In Step C the frame then cures off one of the three T02 pads, and that is the J2-axis error the fixture exists to remove (permanent). | `fcq list` (V_jack_screw_st2 z 161–168; bar z 95–100); `build_parts.py:672–676`; manual Steps C.3/G; `module2_order.md` "Water bottle 0.5 l" | Step C: "put the bar on the table with its T02 end 2–3 cm from the table edge, so the tail sticks out over the floor". Step G (and as an option in C): a **≤ 120 mm tall weight**, e.g. a freezer bag of rice or coins on a short loop, filled on the kitchen scale (Step G window, see M10). Add to `FX_BOTTLE` a height check: the hang height from the hole to the table ≥ the weight's height + 20 mm. | Avoids a J2 axis glued tilted (Q02 + tube + sleeve reprint, ≈ 8 h) |
| M4 | **Major** | **J2 feeler forks are missing.** Step H says "read the fork step that slides in" for both J2 belts. The module-2 CAD has no fork part (only T01–T03), and the BOM and order list have none. J2 ranges: stage 2 −11…+9 = **21** steps, stage 1 −8…+7 = 16 (`j2_v4` 'J2 fork range'). The module-1 P25 forks are cut per J1 belt from `fork_range` (17 steps), so they cannot cover stage 2. The m2pre L5 response said "J2 forks join the module 2 tool list (CAD)". | `grep -i fork build_parts.py` (none); `build_parts.py:707–727`; `results/j2_v4.md:91`; manual Step H | Generate P25-style forks for both J2 stages from `j1_v4.fork_range` in the module-2 CAD, with a fit check on the real spring seats (the stage-1 spring sits on the sled behind M2), PRINT_ORIENT and BOM rows. | Without them the J2 belts can only be set by feel (C2/C8 margins lost) |
| M5 | Minor | **Typed L6 claim: "the CAD checks the modelled shanks at both fork ends" is false.** `results/l1drive_v1.md` says so, but check [9] prints the jack-screw head/tip positions as info lines only, at the nominal pose. The st1 tip (x −148.9) is 5.9 mm from the spinning 20T hub (probe at y 0, z 176.8: 20T material from x −143). In the M2 sweep the st1 screw counts as part of the sled group, although its nut is in the M2 base plate (it moves with M2). | `check_report.txt` [9]; `build_parts.py:897–902`; fcq line probe | Add the tip checks at both fork ends (st2 into the Ø5 pocket ≥ 0.5 mm, st1 ≥ 1 mm to the 20T). Move `V_jack_screw_st1` into M2_G. Or change the physics text to "physics only". | — |
| M6 | Minor | **Insert in a 6 mm plate with a through hole (E2).** The M2 rail inserts in the sled (5 ×): the sled plate is Z 153–159, the hole is 6.7 deep, and the holes show at the underside (probe z 153.2). 5.7 mm insert vs E2 limit wall − 1 = 5.0. With no hole bottom the insert can be pushed in too far or crooked, and the melt bulges out underneath. (Under the M2 rail at y −20, so not on the L1 carriage face.) | fcq line `Q09_J2_sled` z 153.2…158.5; `INS3_DEPTH` 6.7 | Thicken the sled under the M2 rail to ≥ 6.7 + 1, or use short inserts (M3 × 4) with a blind 5 mm hole; add the E2 check for every insert. | Avoids a crooked rail insert (≈ 20 min re-seat) |
| M7 | Minor | **Checks that cannot fail (E18/E29/H5).** (a) Check [15] reports OK for every "typed" screw length (`L_ is not None` is always true): L1 rail, M2 rail, upper bracket legs, stop posts, duct, tie. Some have their own check elsewhere, but **L1 rail into Q01** and **stop posts into Q02** have no engagement or tip check (numbers are fine by hand: 5.0 / 4.0 mm into a 6.7 hole). (b) The duct fitting path tests `"V_L1_spar_L_Al20x1.5"`, but the object is `..._Al20x1_5` (H5), so `if n_ in objs` skips both spars. The duct (±16.1) passes the spar inner edge (±18.0) by 1.9 mm, so the path is clear today but unchecked. (c) Sled and M2 carriage screws are accepted at 2.0 mm thread (`CAR_ENG` 2.0) against the E29 rule of ≥ 3 mm. That is a deliberate MGN9C limit (thread depth 3), but it is not stated as an exception, and a 3.2 mm printed plate (G4) leaves 1.8 mm. | `build_parts.py:1156–1182, 1039–1041` | (a) Measure engagement in the CAD for all typed screws. (b) Use the real names and assert that every listed blocker exists. (c) Name the exception in lessons E29 with the MGN9C reason, and set clamp 3.0 as a hard print height (the slicer's top-layer count). | — |
| M8 | Minor | **The fixture balance ignores the CG's y.** Check [14] puts the CG at x 16.4 (tip side) or −8.2 (tail side) with y = 0. Q02 (226 g, CG y −12.3) shifts the [G3] CG to y ≈ −3.6 (−2.5 with the bottle). At the light end the margin to the pad-triangle edge is then (−10)(0.5) + (−2.5)(−0.866) = **2.8 mm, not 5**. It is a fill-until-balanced test, so this is only a start value. | fcq CG of Q01/Q02/tube/sleeve/spars; `build_parts.py:1229–1236` | Do the 2D point-in-triangle test (E16) with the CG's x and y. | — |
| M9 | Minor | **Step G misses the bundle and the glue keep-out (E19).** Step F (before G) ties the bundle in Q01's chamber (Q18), so in G the M2 motor cable and switch wires must go down the J1 tube while Q01 is lowered onto it with wet epoxy. The Q01 socket is blind with a Ø12.5 × 14.5 hole to the chamber (probe z 141). Epoxy scraped up by the tube collects at the ceiling 1.5 mm above the tube top, right where the bundle passes the J1 twist anchor (Q18 at Z 139–143). Glue on the bundle shortens the J1 twist length (E5). Connectors at the base end must pass that hole (a JST-XH 4-pin housing, 12.4 × 5.75, does not). | fcq Q01 sections; `cable_v11` "no connector in the joint"; manual Steps F/G | Either do Step F's bundle work after G (the chamber is open from the top), or add to Step G: thread the bare wire ends down the tube first, put glue only on the lower half of the tube, and push the wires aside. Say which end gets its connector crimped after threading. | Avoids a glued bundle in the J1 twist zone |
| M10 | Note | **The Step G counterweight number comes from another configuration.** The macro `MiiCwJ` 385 g is j2_v4's L8 value for the bare frame (Q01 + spars + Q02/tube/sleeve). In Step G L1 is complete: 1.603 kg, CG x +39.9 (mass_props.json, all parts), which gives a window of ≈ 110–590 g with the same circle model. 385 g still lies inside, and the text says "fill until it sits on all three pads". | `j2_v4.py:762–782`; mass_props.json | Feed the Step G number from the full L1 group. | — |
| M11 | Minor | **Manual vs CAD contradictions.** (a) "Every part prints without supports", but `Q14_J2_stop_post_hi` needs supports under its finger (PRINT_ORIENT [6]). (b) Glue-session labels: the manual calls the fixture session [G2] (Step C), while check [14], D56 and j2_v4 call it [G3]. (c) The tool list asks for a 0.5 l bottle and the order list says "Water bottle 0.5 l on a string" (see M3). | manual ch. assembly; `check_report.txt` [6], [14] | Generate the support note and session labels from PRINT_ORIENT / one sequence list (E28). | ≈ 15 min of confusion |
| M12 | Note | **Builder ordering for cure nights.** Bench sessions G3 (intermediate: 608 inner on the shaft, 608 in the bridge) and G4 (lower 6807 outer on the rotor lip) do not depend on the frame and can be glued the same evening as G1. The manual's flow diagram is strictly serial, which costs 2 cure nights. | manual flow, Steps D.3/E.2 | Mark G3/G4 "same evening as G1". | −2 evenings |

## Sourcing (`docs/guides/orders/module2_order.md`)

| Part | Spec | Common source (EU/US)? | Risk / note |
|---|---|---|---|
| GT2 closed 900 × 10 mm | J2 stage 2 | **Few sources:** HomeDIYer lists 900 in 10 mm; eBay/AliExpress "2GT-900-10" generic. Not at Gates/Motion (Motion's 900 × 10 is T10) | Unverified stock. Put the exact phrase "2GT / GT2 closed loop 900 mm 450T 10 mm" and two links in the shopping list. The 11.5 band also takes 9 mm |
| GT2 closed 202 × 6 | stage 1 | Yes (printer standard) | — |
| MGN9 rail 100 + MGN9C (× 2) | sled, M2 | Yes (AliExpress/Amazon clones; 100 mm is a stock cut; AutomationDirect MR09-0100) | Clone tapped depth varies: thread depth 3 (params) is binding for M3 × 5 (M7c). One UK listing was out of stock |
| 6807-2RS (× 2 + 1) | J2 | Yes | — |
| 608-2RS (× 2) | intermediate | Yes (in stock) | — |
| Ø8 g6 shaft, seller-cut 40 | intermediate | Yes, usually sold as h6 | h6 is fine for a glued inner ring; the upper ring slides: sand-check (m2pre) |
| Spring 0.8 × 7 × 20 (× 6 + 2) | J2 preload | Yes (EU "Druckfeder 0,8 × 7 × 20") | Accepted by weight (1712 g) |
| Spring 1.0 × Ø8 × 25 music wire, ground (× 2 + 1) | tensioners | Music wire + ground ends: **unverified** in common shops (assortments are stainless, unground) | Weighed anyway (B23); a wrong spring shows as a fork step outside the range |
| KW11 roller switch | J2 home | Yes | — |
| Al tube 20 × 1.5, 1 m | L1 spars | EU yes (Alfer/DIY). **US: 20 mm metric tube is uncommon**; 3/4" × 0.065 (19.05 × 1.65) is the hardware-store size | Say whether 3/4" fits `socket_20` with the glue gap, or ban it |
| Al tube 25 × 2 offcut | J2 tube | Yes (D56: 24.6–25.4; US 1" = 25.4 accepted) | — |
| Al flat bar 40 × 5 × 350 | fixture | Yes (DIY) | Flatness test in the manual: OK |
| ISO 4762 M3 × 5 (8 + spares) | carriages | Less common in kits than M3 × 6 | M3 × 6 would put 3.0 mm into a 3 mm thread: bottoms on clones. Keep M3 × 5 and list it explicitly as "not in most kits" |
| M3 × 45, M4 × 40 jack screws | tensioners | Yes | — |
| Heat-set inserts M3 × 5.7 (27 + spares) | | Yes | See M6 |
| J2 forks | tools | **Missing** | M4 |

Sources: [HomeDIYer GT2 10 mm loops](https://homediyer.com/products/gt2-closed-loop-timing-belt-2mm-pitch-10mm-wide-cnc-3d-printer),
[HomeDIYer 2GT 10 mm](https://homediyer.com/products/2gt-timing-belt-closed-loop-2mm-pitch-10mm-cnc-3d-printer),
[eBay GT2 10 mm closed loop](https://www.ebay.com/itm/174761123760), [Motion T10 900 (wrong profile)](https://www.motion.com/products/sku/02949096),
[38-3D MGN9C 100 mm](https://38-3d.co.uk/products/rel-linier-mgn9c), [AutomationDirect MR09-0100](https://cdn.automationdirect.com/static/specs/cutsheet/MR09-0100-1_cutsheet.pdf).

## Real-world variation: checks that pass only with assumed values; what the coupon must measure first

- **Sand-to-fit 6807 bore (rotor) and 608 seat (sled):** the J2 float depends on stopping at "slides without rock". Coupon: one Ø47
  sand-to-fit ring and one Ø22 seat, sanded and tried warm and cold (m2pre item, still valid).
- **Bond-rib bands (`bond_6807_id`) at zero rib interference:** the fixture rings must slide on and off dry three times (C.2, C.5).
  Coupon: one band with a real 6807. If the printer prints the ribs fat, the dry fixture rings stick and the fixture step fails.
- **`socket_25_gap` Ø26.2 with the builder's own tube:** room 27 mrad at OD 25.4 vs 18 mrad frame error. An oversize printer bias
  (−0.2 on holes) leaves 18 mrad, i.e. no margin. Coupon: one 21 mm deep gap socket.
- **Sled plate thickness under the carriage screws (3.0 mm clamp) and the motor bracket face (2.0 mm):** M3 × 5 and M3 × 6 are
  picked to 0.5 mm windows. A first-layer squish or +1 layer changes engagement by 10–25 %. Coupon: print the sled's carriage pad
  and screw it to a real MGN9C (clone tapped depth!).
- **NEMA 17 M3 hole depth:** `MOT_ENG` assumes 4.5. Some clones are 3.5, where M3 × 6 bottoms (4.0 mm needed). The builder measures (measuring sheet).
- **Spring batches:** preload springs by weight (OK, B23); tensioner springs by the fork interval (needs M4).
- **Belt length ±1 mm** (sled ±4.0): a cheap 900 loop can be off by more. Measure it with the fork before printing the sled.

## Assembly walk-through (manual A–H against the CAD), risk flags

1. **A Prepare:** 27 inserts (≈ 30 min). ⚠ M6: sled rail inserts in through holes. Spars 2 × 483.8 from one 1 m bar (972 mm with kerfs): OK. Springs weighed: OK.
2. **B [G1] frame:** spars into Q01/Q02 on the flat table. Bonded lengths 142.8 / 52 mm, wall 2.85: OK. No jig needed (L9: 27 vs 18 mrad): OK.
3. **C [G2/G3] fixture:** T02 under the pad annulus (gaps 0.00) and T03 slid in along −y (CAD-checked insertion): OK. Rubber band pulls the rings into the V: OK.
   ⚠ **M3**: the bottle cannot hang 69.5 mm above the table. ⚠ M8: real margin 2.8 mm. Taking the tube out to glue: the rings lift 21 mm out
   of the V (T03 top Z 208 vs ring top 205.5), then return. Doable, but the frame balances on 3 pads meanwhile: tell the builder to hold Q02.
   Irreversible: a tilted cure scraps Q02, tube and sleeve.
4. **D tail drive:** rail, sled, M2 rail and plate, key paths all clear (CAD [9]). G3 bench gluing of the intermediate: OK, with no glue through
   a bearing (L25). Both belts on Q11, slid between the legs (48.8 flange vs 54.8): OK. Jack screws loose: OK.
5. **E J2 joint:** sanding, then G4 lower outer ring (lower ring passes Ø47.6: OK). 900 belt on the 100T before the rotor: lowering the rotor
   over the tube top (rotor bottom 167 must clear 209.5 → lift 42.5 mm) needs 2·(√(384.4² + 42.5²) − 384.4) = **4.7 mm** of belt slack. The sled
   gives up to 8 mm. ⚠ The manual should say "push the sled fully toward J2 first". G5 order (lower band wet → rotor → spacer dry → upper band →
   bearing → collar → cassette → cap screws two passes → clips out): consistent with D56 L1/L4/L22, locators boss/spacer/lip/pusher. Cassette
   screws M3 × 20, cap M3 × 10 (4.0 + 6.0 in 6.7): OK.
6. **F stops, switch, cable path:** posts after the belt (L18): OK. Duct from below between the spars (1.9 mm by bbox; M7b check broken). Q20 from
   below: OK. ⚠ M11a supports.
7. **G [G6] Q01 on J1:** ⚠ **M1 Blocker** (arrow), ⚠ direction of the "−60° stop" not stated, ⚠ M3 (bottle height ≈ 164 mm), ⚠ M9 (bundle down the
   J1 tube through wet glue). Irreversible.
8. **H tension:** ⚠ **M4**: no J2 forks. Spring weights 2864 / 4674 g (5 kg scale, ≥ 5 l bucket): OK. Range, home switch 10–19°, current-limited test: OK.

**Recovery:** Steps C, E (G5) and G cannot be undone. The tail drive (screwed bridge, unglued lower 608 outer), the posts, switch and duct can be serviced.

## Builder time (module 2, hands-on, excl. 38 h of printing)

Inserts 0.5 h; spar and tube cutting 0.3 h; spring acceptance 8 × ≈ 5 min = 0.7 h; G1 0.5 h; fixture session 1.0 h; tail drive incl. bench glue
1.5 h; sanding + G4 + G5 1.5 h; stops, switch, cable 1.0 h; G6 0.5 h; tension + commissioning 1.0 h → **≈ 8.5 h over 6 cure nights.**
Savings: M12 (G3/G4 with G1: −2 nights); M3 fix (no guessing with the bottle: −0.5 h and avoids a scrapped fixture cure); one combined spring-weighing
evening with module 1's springs (−0.3 h). Fiddliest steps: the fixture tube swap while L1 balances (C.4), lowering the rotor with the 900 belt looped (E.3–5).

## Open items from m2pre: claimed vs actual

| L-id | Claimed | Actual in the CAD (2026-12-01) |
|---|---|---|
| L1 sleeve/spacer, one locator per ring | Closed | **Closed**: Q03 plain, Q04 loose (ID 35.2, 0.17 mm play), sleeve on boss [4] |
| L2 belt 900 × 10, band 11.5 | Closed | Closed in CAD (BW centred in 11.5); sourcing still thin (see table) |
| L3/L22 glue relief | Closed | **Closed**: 237 mm³ vs 2 × 77 [4] |
| L4/L27 cassette | Closed | **Closed**: clips 1.85 > gap 1.5, screw length checked [8], [15] |
| L5 forks | Closed | **Open**: forks not drawn (**M4**) |
| L6 jack screws | Closed (calc), CAD check open | **Still open**: info lines only (**M5**) |
| L7/L24 carriage screws, key paths | Closed, CAD open | **Closed**: 8 key paths + bracket/bridge [9], two-part M2 bracket |
| L8 J1 angle + counterweight | Closed, CAD open | **Wrong**: arrow convention (**M1**), bottle cannot hang (**M3**) |
| L9 fixture room | Closed | Closed: 27 mrad [4] |
| L10 spar cut | Closed | Closed: 483.8 |
| L11/L25 intermediate | Closed | Closed: float 1.50, gaps 1.50/1.53 [9] |
| L12 cap inserts, top flange | Open (CAD) | **Closed**: r 39.5, 3.5 mm walls, flange r 34.9–45 [8] |
| L13 module-2 BOM | Open (CAD) | **Closed** except the J2 forks (M4) |
| L14 tensioner springs | Closed | Closed (music wire specified; availability unverified) |
| L15 spars 20 × 1.5 | Closed | Closed (bonded 142.8/52 mm) |
| L16 masses from CAD | Open (CAD) | **Closed**: mass_props.json → j2_v4; +4 % J1 inertia within 15 % [11] |
| L18 loose posts, fixing | Open (CAD) | **Closed**: loose posts, inserts in material [10], j2_v4 'stop post fixing' mutation |
| L19 switch, cable path, tie_lo, M2 slack | Partly | **Closed**: [12], [13], Q20; M2 loop as manual text (no part, accepted) |
| L20 / L21 | Open (CAD) | Moved to "After v1.0" (docs/design/95): accepted |
| L28 typed values / test | Closed | Closed (fill-until-balanced); see M8/M10 for start values |
| L29 back reach | Closed | **Check on the wrong J1 range** (**M2**) |
| L30 arrow on an unprinted P01 | Noted | P01 unprinted: fix M1 there before the coupon release of M1 |
| L32 spacer bore | Closed | Closed: 35.2 |

## Lessons-learned compliance (module 2)

| Item | Status | Ref |
|---|---|---|
| A1/A2 no clearance in torque paths, teeth integral | OK (rotor one print, bonded spars, glued intermediate) | — |
| A3/E2/E15 features vs bores, inserts in material | OK except the sled through-hole inserts | M6 |
| A6 tensioner on a rail | OK (MGN9C × 2) | — |
| B9/B12/B17 one locator per ring, loose ring by load | OK (boss/spacer/lip/pusher; upper outer floats) | — |
| B13 two passes | In manual (cap screws) | — |
| B21/B23 substitute springs, acceptance by force | OK by weighing; tensioner acceptance needs the forks | M4 |
| B22 assembly travel under spring load | OK (cassette, 9 turns at contact) | — |
| C2/C8/C12 belt from the stock list of its width | 900 × 10 sourced at few shops | Sourcing |
| E1/E28 insertion path of the sub-assembly at its step | OK for fixture, duct (spars skipped), rotor; belt slack for the rotor drop not stated | M7b, walk-through 5 |
| E3/E9/E24 sweeps and stops | J2 OK [10]; whole-arm sweep on the wrong J1 range | M2 |
| E13 poka-yoke for angle-critical parts | **Fail**: the alignment mark pair is wrong and the stop direction is not stated | M1 |
| E14/E21 tool paths, adjustments reachable | OK (key paths [9]); jack screws at the tail | — |
| E16 general formulas | Fixture balance 1D only | M8 |
| E18 checks can fail | Partly: [15] typed rows, duct-path names, arrow/line only in isolation | M1, M7 |
| E19 fluids | Bands OK (L22); Q01-on-J1 squeeze-out vs bundle not walked | M9 |
| E29 screw lengths picked | OK except two typed rows without engagement checks and the 2.0 mm carriage exception | M7 |
| E30 fixtures drawn and checked | Fixture drawn and checked; its counterweight height not | M3 |
| F4 stale numbers | j2_v4/l1drive text claims a CAD check that does not exist; MiiCwJ from another configuration | M5, M10 |
| G6 PRINT_ORIENT + overhang scan | OK for all 26 parts; manual contradicts on supports | M11 |
| H5 object names | **Fail** in the duct path check | M7b |
| H6 buyable precision | OK (commodity tube, sand-to-fit) | — |

## MR gate status

1. CAD ALL CHECKS PASS, registered in `tests/config.py`: **yes** (but see M7).
2. Physics OK: **yes**.
3. Full review with no open Blocker/Major: **no** (M1–M4).
4. BOM, order list, budget: **yes**, except the forks (M4).
5. Manual chapter: **yes**, needs the M1/M3/M9/M11/M12 text fixes.
6. Linked into the assembly and the whole-arm sweep: linked, but **the sweep and the assembly use the wrong J1 frame** (M2).

**Printable after the coupon?** Q02–Q20 and the tail parts: yes, nothing in M1–M4 changes them (M6 changes the sled only if fixed).
Q01 can be printed too (the line is fine; the **arrow on P01** has to change). Hold the P01 print and the Step G glue until M1 is fixed.
Missing CAD features: J2 forks (M4); the mark-over-arrow check at the stop pose (M1); jack-screw tip checks at the fork ends (M5).

## Author response

| ID | Severity | Status | What changed |
|---|---|---|---|
| M1 | Blocker | Done | P01 arrow at 90 − J1 + mark = **240° from +X** (was 30°); check text states the convention; manual Step G: "counter-clockwise, seen from above"; D-amendment corrected; lesson E31. The mark-over-arrow check in the linked assembly comes with M2 (same frame fix). |
| M2 | Major | Done | D61. `params.l1_polar` is the one conversion; system sweep over J1 −68.2…178.2° (stops + overtravel): min 3.9 mm. Back reach of all commanded poses **366 mm** (right bin drop) → placement rule **400 mm** (was 450, from the mirrored sweep), firmware back wall J2 ≥ f(J1) (`back_wall.json`), homing Z → J1 → J2 checked to stay inside (f never falls). Hard-stop box 603 mm (pushed by hand): manual says fold before power-on. Assembly: L1 along +Y at J1 0, limits [−170, 60] FreeCAD, and the glue line/arrow check from the engraved floors of both CADs: 240.0° / 240.0°. |
| M3 | Major | Done | Module-2 CAD: one balance model for both glue steps (CG x **and** y of the parts present, weight at the stage-2 jack-screw head, ≥ 5 mm inside the pad triangle, 5 g scan) plus hang checks. **Step C:** bar sticks out 2 cm over the table edge, bottle hangs 177 mm clear of the edge over the floor; window **355–460 g**. **Step G:** a freezer bag of coins/rice ≤ 10 cm on a 3 cm loop, 34 mm above the desk; window **175–380 g** for the complete L1 (1603 g, CG (39.9, −2.7)). Manual Steps C/G, BOM (freezer bag), lesson E32. Also closes **M8** (CG y: Step C window 358–503 → 355–460 g) and **M10** (old 385 g lay outside the real 175–380 g window). |
| M4 | Major | Done | T04 J2 feeler forks in the module-2 CAD from j2_v4's ranges (now exported: `j2_st{1,2}_Lw/fork_lo/fork_hi`; the CAD's typed 15.7 / 19.4 spring lengths read them too, E26): stage 2 21 tines −11…+9 (13.54–17.54 mm, 4 pieces), stage 1 16 tines −8…+7 (17.73–20.73 mm, 3 pieces); 133 g, ≈ 6 h. New check [16]: the nominal tine seats on washer and wall (gaps 0.000) and has a clear way in. **Found:** the stage-1 fork could not get in (prongs 0.25 mm into the sled ledge under the spring, sides blocked by the sled): prongs now reach 2 mm past the spring, from above clear. Manual Step H names the forks and the from-above insertion. *Later (builder time):* one fork set on an absolute mm grid for J1 and J2 would cover all four springs with ≈ 38 tines instead of 71. |
| M5 | Minor | Done | Screw and nut move together, so the tip clearance is the same at every fork step: new check 'jack screw tip clearance' (shank lengthened by the clearance touches nothing): st2 +0.5 into the Ø5 pocket clear, st1 +1.0 clear, 5.6 mm to the 20T. Sweep groups corrected: st2 screw now moves with the sled (was swept with nothing), st1 with the M2 plate; sled sweep 0.20 mm, M2 sweep 1.50 mm. l1drive_v1 text corrected. |
| M6 | Minor | Done | E2 exception, checked: the 6.0 mm plate is ≥ insert + 0.3 at all five M2-rail holes; the manual sets them with the sled on a flat tile (flush on top, no bulge below). Bosses underneath would spoil the sled's flat print face; a thicker plate would lift the belt planes. Lesson E2 amended. |
| M7 | Minor | Done | (a) Typed screws now report the engagement measured on the CAD plus seat contact: L1 rail 5.0, M2 rail 5.0, stop posts 4.0, duct 4.5, tie 5.0, legs 5.0 mm (window 3.0–6.5), seats 0.000. (b) Duct path takes the spar names from the model and asserts 4 blockers. (c) Carriage engagement 2.0–2.5 mm named as an E29 exception (MGN thread depth 3). |
| M9 | Minor | Done | Step F leaves the bundle's hub end loose; Step G feeds the bare wires and the hose down the Q01 socket and the J1 tube before the glue, epoxy on the lower half only, wires centred; next day Q18 tie, lid, cover and the base-end crimps. |
| M11 | Minor | Done | (a) Support exception for Q14 named in the text (the table column already showed it). (b) CAD and manual agree: the fixture session is [G2] (Step C). (c) Bottle/bag see M3. |
| M12 | Note | Done | G3 and G4 marked "the evening of G1" in the overview and in Steps D/E: −2 cure nights. |

Note (2026-12-01, not a review finding): the committed coupon plate-2 files are older than the generator (G1–G3 30T specimens differ, R slightly). Kept unchanged while the builder prints/measures; re-export together with the DELTA update from the coupon results.
