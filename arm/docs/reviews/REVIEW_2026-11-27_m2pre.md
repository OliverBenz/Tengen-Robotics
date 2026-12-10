# Review 2026-11-27 m2pre: module 2 (L1 + J2 elbow + J2 drive on the L1 tail) before part-level CAD

Scope: `docs/design/40_l1_j2_design.md` (header only: the body is rev 1/2 history), `docs/design/50_integration_v1.md`, D32–D35, D46,
D50, D52–D58, the module 1 final review (K1–K18) as the failure checklist, the shopping list, `docs/design/14_budget_bom.md`,
`analysis/j2_v4.py`, `l1drive_v1.py`, `l1_module.py`, `cycle_v11.py` (J2 parts), `j1_v4.py` (shared models), `hardware/lib/params.py`,
`hardware/system/build_system.py` with `check_report*.txt`, and `build_parts.py` as the pattern.
`run_physics.py`: **ALL SCRIPTS OK**, no result drift. CAD not run. Hand numbers below come from the scripts' own functions
(a scratch script that calls `j1_v4.tensioner`, `fork_range`, `spring`, the GEO tables) or from closed-form arithmetic shown in the row.

## Verdict

**Not ready for part CAD. Two Blockers and ten Majors.** Most of the physics re-derives correctly: Z stack, preload corners,
bearing loads, socket bonds, belt tight sides and the stop post. But module 2 repeats the module 1 failure types. The written
assembly order cannot be built at the J2 inner sleeve (L1). One bought part has no common source in the specified width (L2).
J2 never adopted the module 1 tension-setting method, and its stage 1 fails the module 1 setting-error limit (L5). Screw lengths are typed
(L6), and screws are placed under printed features (L7). Seals and springs are handled inside the pot life with no way to see or hold them (L3, L4).

- **Blocker L1.** The inner sleeve is described both as one print with a spacer shoulder and as a separate spacer ring (Ø37.6 / 35.4).
  With the shoulder, the written order "rotor with lower bearing down over the sleeve" cannot be built. The fixture step "rings come
  off after the cure" is also impossible, because the lower 6807 bore (35) cannot pass a Ø37.6 shoulder. The lower inner ring is
  also located twice: by the floor boss and by the shoulder.
- **Blocker L2.** The GT2 852 mm closed belt is stocked in 6 mm. No 9 mm or 10 mm closed loop of this length showed up at common
  shops. The 100T band is exactly 10.0 mm, so the "9 or 10 mm" of D56 does not fit a 10 mm belt either. The belt is also captive
  and runs at 38.9 of 39.3 N.

All fixes are cheap on paper (order of steps, a separate spacer, a screw length, a fork check, moving a carriage 7 mm). They are
expensive once printed and glued: almost every J2 joint is epoxy, so a wrong order costs Q02, the rotor, the sleeve and two 6807s.

## Findings

| ID | Severity | Finding (with numbers) | Evidence | Recommendation | Builder time |
|---|---|---|---|---|---|
| L1 | **Blocker** | **J2 inner sleeve / spacer: contradictory geometry, impossible order, over-constrained ring.** The `j2_v4` docstring and D56 say "both ring bands and the spacer between them in one print". §2 says the upper ring "cures pressed onto the sleeve shoulder", but also checks a "spacer sleeve Ø37.6 / Ø35.4" (a separate ring). §0 gives the order: sleeve glued on the tube, **then** "rotor with lower bearing down over the sleeve onto the boss". With an integral Ø37.6 shoulder, the lower 6807 (bore 35) cannot pass it. The fixture step ("both J2 6807s slid dry onto the sleeve's bands … the rings come off after the cure") cannot remove a lower ring trapped between the shoulder and the boss. Third, the lower inner ring sits on the floor boss (top Z 168.5) **and** under the shoulder (bottom 175.5). That makes a 7.0 ± 0.2 printed slot for a 6.88–7.00 ring: 0.32 mm loose or 0.2 mm short (E12). The system model draws a plain Ø35 sleeve with no shoulder, so no CAD check could see any of this (E28). | `j2_v4.py:9-18, 359-363, 421-423, 609-615`; `build_system.py` `J2_inner_sleeve`; D56 J2 bullet, amendment S6 | Decide one design and write it into `j2_v4` GEO, with an order check (E28). Suggested: a **separate printed spacer ring** (Ø37.6 / 35.4 × 23, in the stack as now). Make the sleeve a plain banded tube that does **not** stand on the boss, or drop the boss's job: the sleeve-to-tube bond (Ø25 × 37) carries 7 N easily. Then the dry-ring fixture works (lower ring, spacer, upper ring slide on and off from the top), and the stack has exactly one axial locator per ring. Rewrite §0 and the §6 fixture text from that order. | Saves a scrapped J2 elbow (Q02 + rotor + sleeve + 2 × 6807, ≈ 10 h print + 30 €) |
| L2 | **Blocker** | **852 mm GT2 closed belt in 9 or 10 mm: no common source; the band does not take 10 mm.** A search finds 852 mm closed loops only in 6 mm (Tinytronics NL, Robu, Zbotic, 3DPrintingCanada lists 848). The 10 mm loop ranges listed (e.g. 610 … 752, 760, 900, 1000) skip 852. One 9 mm "852-2P-09" is a neoprene 2 mm-pitch belt of unknown profile (Motion). `j2_v4.IN.belt_band` is (170, 180) = "GT2-9 + 1 mm", so a 10 mm belt has zero flange clearance; J1 stage 1 has 11.5 mm for the same reason (D58). The sled travels ±3.8 mm and covers only ±0.25 mm of belt length. On top: the tight side is 38.9 of 39.3 N (1 %) and the belt is captive (open question 27). | WebSearch 2026-11-27 (sources below); `j2_v4` IN `belt_band`, §4 table; `l1drive_v1` TRAVEL | Choose the stage-2 belt from a length that 10 mm vendors list. Widen the 100T/30T band to 11.5 mm (both 9 and 10 mm fit) and re-run the stack. Alternatively give the sled travel for ±5 mm of belt length (rail margin 11.8 mm allows ≈ ±6 mm), so one of 848/852/856/860 fits. Put an exact search phrase and two shop links in the shopping list. Re-run cycle_v11 with the 10 mm allowable (43.7 N), which also lifts the 1 % tight-side margin. | Avoids "cannot get the part" after the L1 frame is printed |
| L3 | Major | **Wet bands next to seals that cannot be seen (E19).** The lower inner ring slides down a wet band onto the boss, and the upper inner ring slides down a wet band onto the shoulder. In both cases the ring's leading face carries the squeeze-out to its **lower** seal. That seal faces a 1.5–2 mm slot (rotor lip ↔ boss) or the closed spacer cavity. The text "look at both seals and wipe them with isopropanol" cannot be done for those two seals. A bead across a 6807-2RS lip locks the joint after the cure, and everything around it is glued, so there is no recovery short of reprinting. | `j2_v4.py:359-363, 424-430`; §0 order; GEO lip 167–168.5, boss 165–168.5 | Order the glue steps so that the face which collects squeeze-out is visible. For example: insert the sleeve from **below** into the lower ring while the upper bore is still empty, so you look down through the Ø47 bore. Add a **spin test** inside the pot life (turn the rotor at 10 and 30 min; if it drags, take it apart while wet). State in the CAD gate which seal each wet joint faces and whether it can be seen. | Avoids a locked joint (≈ 1 day + parts) |
| L4 | Major | **Six loose 20 mm springs under a blind cap inside the pot life (E19/B22, J1 S1 repeat).** The pusher (`IN.pusher` 1.5 + 6.0) has no spring pockets (J1 has `POCKET` 3 mm, B-4). The cap meets the free springs 8.0 mm above its seat (L0 20 − W 12) and must be pulled down against 120 N (6 × 2.50 N/mm × 8) by 3 M3 screws. No script gives those screws' length, their engagement at first contact, or the two-pass order (B13). All of this happens after the upper inner ring has been wetted. | `j2_v4.IN`; `stack()`; scratch: `j1_v4.spring()` k 2.50 N/mm | Use the J1 pattern: pockets in the pusher, plus a bench **cassette** (pusher + springs + cap held by 3 temporary screws and clips at W + 0.5) that goes on as one part. Compute the cap screw length with `pick_L` and engagement at first contact. Two passes. | Saves ≈ 20 min of fumbling in the pot life and a likely re-glue |
| L5 | Major | **J2 tension setting not converted to the module 1 method; stage 1 is outside SET_TOL.** The `j2_v4` §4 text still says "the pluck frequency is the setting" and prints pluck targets in bold. There is no fill weight, no `fork_range`, no setting-error check, and no forks in any tool list (D56 m1final: weighed spring + fork, pluck optional). With the m1final error model (`j1_v4` dF: scale 3 %, k·(0.2 + 0.02), stand 0.1 N, rail 1 N; k 4.95 N/mm): **stage 2** 45.8 N = **4672 g**, error **7.8 %** (OK), fork −11…+9 = 21 steps. **Stage 1** 27.8 N = 2832 g, error **10.9 % > SET_TOL 10 %**, fork −8…+7. Stage 2 is weighable on a **5 kg** scale with 330 g left, but needs a ≥ 5 L bucket. The P29b hook was sized for 35 N (4.9 MPa) and sees 6.5 MPa at 46 N. | scratch run of `j1_v4.tensioner`/`fork_range`; `j2_v4.py:498-512`; `build_parts.py:716-739` | Add the J1 1b block to `j2_v4` §4: fill grams, fork ranges, a setting-error check against SET_TOL, and forks P25 for both J2 belts. Fix stage 1: raise its target to ≈ 32 N (tight side has 26.2 − 22.3 N room), which gives ≈ 9.8 %; or use a softer spring. Ask the builder for the kitchen-scale capacity (a 3 kg scale cannot weigh stage 2). Re-check the hook at 46 N, or note that 6.5 MPa for minutes is acceptable. | ≈ 0; avoids a 20 % slack belt (C2) |
| L6 | Major | **Typed jack-screw lengths (E29 repeat); the M4 × 40 tip reaches the stage-1 wall.** The shopping list and BOM give "M4 × 40 + M3 × 40". The CAD draws the shanks to `boss − 1 mm`, not to the bought length. Stage 2: head seat x −191.7 (wall −175 − spring 15.7 − washer 1.0), so an M4 × 40 tip is at −151.7. The stage-1 wall on the same sled is at −149.7, a 2.0 mm gap. At the short fork corner (−11 steps = −2.2 mm spring) the screw turns 2.2 mm further in: tip −149.5, **0.2 mm into the wall**. The screw stops before the fork step is reached. | `l1drive_v1` GEO `st1wall_x`, `j2_boss`; `build_system.py:203-214`; shopping list "System model additions" | Pick both screw lengths with `pick_L` over the whole fork range. Add a tip check (≥ 3 mm of thread in the nut and ≥ 0.5 mm clear of everything) at both fork ends and over the full travel. Model the real shank. | Avoids a tensioner that cannot reach its setting (≈ 30 min plus an order) |
| L7 | Major | **Carriage screws under printed features (E14/E24 repeat).** Taking MGN9C holes at B 15 × C 10 (HIWIN; **not in `params.MGN9C`**): **sled** carriage at x −75 → holes at x −80/−70, y ±7.5. The two at x −70 lie **12.3 mm** from the intermediate axis, inside the lower 608 boss (r 13.5), and their heads (r 2.75) would cut the 608 seat (r 11). They cannot be fitted. **M2** carriage: holes at (−107.7 / −117.7, −12.5) lie under the M2 face plate (one print with the bracket, Z 190–194). Only 18 mm of height sits above the plate top (Z 172), so a hex key cannot reach them. | `l1drive_v1` X_CAR −75, X_I2 −60.3, boss_r 13.5; `build_system.py:189-200` | Add the carriage hole pattern to `params` (B, C, thread depth) and a tool-path check for every screw (E14). Move X_CAR to ≤ −82 (rail margin 11.8 mm allows it, re-check `carriages on rails`) or turn the boss pattern. Give the M2 bracket key holes through the face plate, or make the face plate a second part. | Avoids a sled held by 2 of 4 screws / a bracket that cannot be mounted |
| L8 | Major | **Gluing Q01 onto J1 with the whole L1 on it: by gravity it tips, and nothing sets the J1 angle.** D56 glues Q01 "on 3 jig pads, by gravity, no cure clamp". The J2 fixture order says the tube/sleeve bond comes **before** Q01 is glued (§6), so L1 is complete at that point: Q01, spars, Q02 and J2 tube. Rough CG: Q01 ~150 g at x −60, spars 2 × 58 g at +55, Q02 + tube ~126 g at 300 → **x ≈ +90 mm**, far outside the pad circle (r 29.5). The socket cocks in its glue gap, so the pad-face squareness (in the tilt budget) is lost. The D54 J1 index jig (Z8) does not exist in the module 1 tool set, so L1 can cure at any J1 angle against the asymmetric −50…+160° range and the stops. | `j1_v4.PAD_D` 59; `build_parts.py` tools P20–P29 (no index jig); D54 Z8, D56 | Add a printed **J2-end prop** (stand on the table at the Q02 underside height) and a **J1 angle index** (jig between the stop block and Q01) for the cure. Check the CG over the pads, or the prop reaction, in the script. Put the Q01 bond into the module 2 manual with its order (it is in neither manual today). | Avoids an arm glued crooked or rotated (re-make Q01 ≈ 6 h print) |
| L9 | Major | **The J2 fixture may have no room to correct the L1 frame.** The tube sits in a `bond_25` rib bore (tips 25.48 printed ± 0.08) over 21 mm. A tube at the accepted maximum 25.4 has 0–0.16 mm play, so it can tilt only **0–7.6 mrad**. The sleeve on the tube adds ≤ 0.16/37 = 4.3 mrad. The L1 frame bond before it (spars in `socket_16` gaps of 0.05–0.40 on 49 and 83 mm, spars ±30 apart) can leave Q02 tilted by **≈ 5–10 mrad** about either axis, unless a jig sets it. Nothing in the plan jigs the spar bond. The tilt budget assumes the fixture always reaches 5.7 mrad. | `params.FIT` bond_25, socket_16; `BOND_RIB.tip_clear`; `j2_v4` §6 | Bond the spars and the J2 tube/sleeve **in one fixture session** (the fixture then sets Q02 too). Or compute the needed correction range against the frame scatter and give the floor socket a larger gap. Add the check to `j2_v4` §6. The spar bond also needs a length stop: spars bottom 0.5 mm short in Q02, so the "±1.5 L1 build" in the sled travel is held by nothing. | One fixture session instead of two (≈ −1 cure day) |
| L10 | Major | **Spar cut list is wrong.** The L1 spars run from the tail wall (x −175) to x 284.5: **459.5 mm** each (58 g, not 39 g). The L2 spars are 239.7 mm. The shopping list says "2 × 1 m, cut into 4 × 400 mm", and the BOM says "4 × 400 mm". A builder who follows it cuts two L1 spars 60 mm short. | `build_system.py` `L1_spar_*`; scratch; shopping list row 1; BOM "Al tube 16 × 1" | Generate the cut list from the CAD: 2 × 459.5 from one bar, 2 × 239.7 from the other (fits 2 × 1 m with kerf). Re-feed the spar mass. | Avoids re-buying tube (≈ 1 day of delivery) |
| L11 | Major | **J2 intermediate: bearing ring assignment and shaft axial location undefined (B12/B17, the D58 lesson).** `l1drive_v1` says "glued on a rotating Ø8 g6 shaft in two 608s". It does not say which 608 inner ring is glued, which slides, the float, what stops the shaft walking, or which setting cup is used (J1 has P24 and 1.1 mm float). There is also an order constraint: the pulley pair must slide in sideways between the bridge legs (54.8 mm between the legs vs the Ø48.8 flange: OK) with **both** belts already looped on, and the shaft goes in from **above** through the upper 608 (the carriage blocks the bottom). A glued shaft therefore drags epoxy through the upper 608 bore (E19). | `l1drive_v1.py` docstring, GEO; `build_system.py:174-186` | Copy the J1 deck rule: glue the shaft only in the pulley (bench, before), then slide it through. One 608 inner ring is fixed by a printed spacer, the other slides, and a setting cup is given. Add an insertion-path check of the pulley between the legs with belts on (E28). Keep the shaft removable: this also makes the 852 replaceable (L2/open question 27). | ≈ 0; avoids a seized or walking intermediate |
| L12 | Major | **Cap seat and cap inserts have no material in the model.** The stack puts the cap skirt "on the rotor top face outside r 31", with 3 M3 inserts carrying 53 N each. The system rotor ring is r 23.5–27.5 (4 mm wall) at the top face (Z 205.5). The L2 root ends at Z 203.5, the springs sit at r 27 ± 3.5, and the system cap is drawn r 20–29.5. An insert (hole Ø4, L 5.7, plus a deeper clearance for a screw that must start 8 mm high, L4) at r ≈ 33 needs the rotor top widened to r ≈ 37. Near ±15…50° it would cut into the L2 spar sockets (y ±14…30, Z 184.5–200.5). | `j2_v4.stack()` comment; `build_system.py` rotor `r2o` 27.5, `J2_cap_springs` | At the CAD gate: give the rotor a top flange of r ≥ 37 at Z 199–205.5. Place the inserts by free-space scan (E15) away from the sockets, e.g. at 0° / ±120° with 0° between the sockets. Add an insert-in-material check (E2/E15) and a socket-to-insert wall ≥ 2 mm. | Avoids a reprint of the rotor (≈ 5 h) |
| L13 | Minor | **Missing bought parts.** The Al flat bar 40 × 5 × 350 for the J2 fixture (`j2_v4.BAR`) is in neither the shopping list nor the BOM. M3 inserts and screws for the cap and for the stop posts are not listed. A ≥ 5 L bucket and a ≥ 5 kg scale are not mentioned (L5). No J2 home switch mount exists, although the 3 switches are budgeted. | grep of the order lists, `14_budget_bom.md` | Generate a `module2_bom` from the part CAD, as for module 1. | — |
| L14 | Minor | **Stage-2 tensioner spring near its stress limit; no substitute check (B21).** At 45.8 N, τ = **980 MPa vs 1050 allowed** (music wire Rm 2100). A common stainless "Druckfeder 1,0 × 8 × 25" (Rm ≈ 1700–1900, G 70 GPa) allows ≈ 850–950 MPa, so it would take a set over time. Its rate also falls to ≈ 4.25 N/mm (fork range shifts). | scratch `tensioner()` τ; `params.TENS_SPRING` | Add a substitute tensioner spring to `params` and check it, or specify "music wire only" with an acceptance test by weight (it is weighed anyway). | — |
| L15 | Minor | **The tilt budget misses the L1 spars.** The budget counts the bearings' elastic tilt only (0.2 mrad). The two 16 × 1 spars at one Z (EI 1.84e8 N·mm², free 194 mm, Q01 → Q02) under the L2 + head weight (≈ 9.9 N incl. the joint) and the moment 1.21 N·m + 9.9 N × 64 mm give a Q02 slope of **≈ 3.0 mrad**. Torsion with rigid end blocks (k ≈ 985 N·m/rad; bending couple + St Venant) adds ≈ 1.4 mrad at the L2 moment. The total rises from 21.0 to ≈ 24–25 against the 25 mrad XY limit. Printed end-block compliance (D5) is on top. D33/D35 bulkheads and the "full-length shear plate" rule (`l1_module` rev 2) were dropped without a decision entry. | scratch spar calc; `j2_v4` §6; `l1_module.py:42, 213` | Add an L1 frame term (bending + torsion, knock-down D5) to §6. Log in `91_decisions` that the bulkheads and shear plate are dropped (or keep one bulkhead). Mark `l1_module.py` as superseded (it is rev 2 geometry: 51107, Ø4 dowels, spring pockets). | — |
| L16 | Minor | **Masses still from CAD v1.0.** `arm_v1.load()` reads `hardware/integration_v1/mass_props.json` (v1.0: 51107 × 2, P04 flange, 18 plungers/set screws, Q05 drum; L1 spars 307 mm). These feed `cycle_v11.arm`, the J1 preload margin (57 N left) and the j2_v4 loads. v4 L1 is different: spars 2 × 58 g, tail to x −195 with 2 MGN9 sets, sled, bracket. | `arm_v1.py:33,63`; `mass_props.json` | CAD gate: export module 2 masses and re-run `j1_v4`, `j2_v4`, `cycle_v11` (E17/F3). | — |
| L17 | Minor | **Stale text (H2/F4).** `j2_v4` title "v4.1" and "M8 axle" (now Ø8 g6 shaft), plus "pluck frequency is the setting" (L5). The `l1drive_v1` assumption line says "M4 7 × 3.2" while the code uses 2.2. `build_system_v1` names "rotating Ø8 dowel pin" / `J2_axle_dowel_8x40`. The shopping list still says "press 2 springs … on a kitchen scale ≥ 1695 g" (m1final: hanging, 1705 g; this covers the 6 J2 springs too). `docs/design/40` body is rev 1/2. | files as named | Grep and fix in one commit. | — |
| L18 | Minor | **Stop posts must be loose parts fitted after the belt; their fixing is not designed.** The upper-stop finger lies 2.5 mm over the lower stage-2 strand. The belt goes on with the rotor from above, so a post printed with Q02 would trap it. The post-root check (4.7 MPa) assumes a monolithic root. A screwed post at 66 N × 27.5 mm (1.8 N·m) pulls an insert along Z with ≈ 180 N at a 10 mm lever, giving ≈ 2.6 MPa knurl shear. That is a transient fault load, but it should be checked. | `j2_v4.STOP`, §5; `build_system.py:237-251` | CAD: separate posts, with fixing sized and checked, fitted after the belt. | — |
| L19 | Minor | **Not modelled at all: J2 home switch + cam, the L1 cable channel + lids, bundle threading.** The channel's lowest point (bundle at Z 120.5 under Q02, channel bottom ≈ 114) is lower than any modelled L1 part (Q02 bottom 133), and it is not in the workspace sweep. The bundle must be threaded up the J1 tube and turned 90° inside Q01's chamber blind. The M2 cable needs a slack loop for ±5.8 mm of slide travel. | `build_system.py` (no channel/switch); `j2_v4` §0 | CAD gate items (below). | — |
| L20 | Note | **Checks that cannot fail (E18).** `l1drive_v1` 'spring seats' compares two constants (washer OD vs spring OD). 'axle length' (40 vs 39) and the j2_v4 'gaps' check (input 2.0 − 0.4) can fail only through their own inputs. | `l1drive_v1.py`, `j2_v4.py:346-358` | Re-do them on the built shapes at the CAD gate. | — |
| L21 | Note | **The 852 belt is probably not captive.** A closed 852 loop (perimeter 852 mm) can pass over the Z head and along L2 (head cross-section perimeter ≈ 500 mm) and drop over the root onto the 100T, as long as the intermediate can be taken out (L11) and the stop posts are loose (L18). | geometry, open question 27 | Make "belt replacement path" a CAD check. It turns open question 27 from "reprint the rotor" into ≈ 30 min. | Saves a rotor reprint per belt |

Re-derived and correct (spot checks): Z stack (all `stack()` rows); preload W_hi 13.15 / W_lo 11.25 → **80–158 N**, 40 N left
after friction 13 N + weight 7.3 N + 20 N; bearing reactions 85 / 122 N (operating) and C0/P0 11.9 (misuse); tube socket edge
pressure 0.66 / 3.9 MPa; belt T0 22.8 N, tight 38.9 vs 39.3 N; stop post k_bend 712 N/mm at L 27.5; stall 66 N, 0.56°;
intermediate shaft σ 8 MPa; preload spring acceptance 1705 g.

## Sourcing

| Part | Spec | Common source? | Risk / substitute |
|---|---|---|---|
| GT2 closed belt 852 mm, **9 mm** | J2 stage 2 | **No** (6 mm common; 9/10 mm 852 not found) | **L2.** Use a 10 mm length that is listed, widen the band to 11.5, let the sled travel cover it |
| GT2 closed belt 202 mm, 6 mm | J2 stage 1 | Yes (standard printer size) | — |
| GT2 20T, 5 mm bore, 6 mm belt | M2 | in stock (5) | — |
| 100T / 72T / 30T | printed | — | Teeth via `gt2_pulley(scale=GT2_SCALE)` (E8), coupon-tuned |
| MGN9C + 100 mm rail | sled, M2 | Yes (clone sets, stock 100) | Hole pattern B 15 × C 10 must go into `params` (L7); never slide off (B-14) |
| Ø8 g6 hardened shaft, 40 mm, seller-cut | intermediate | Yes ("linear shaft 8 mm cut to length") | Many listings say h6; g6 is preferred for slide-on by hand, h6 needs a sanding check |
| 608-2RS | intermediate | Yes; 6 in stock | — |
| 6807-2RS (61807) | J2 | Yes; buy 2 | — |
| Compression spring 0.8 × 7 × 20 | J2 preload × 6 | Yes (EU "Druckfeder 0,8 × 7 × 20") | Accepted by hanging weight, substitute checked (21 N left) |
| Compression spring 1.0 × 8 × 25, music wire, ground | tensioners | Yes, but assortments are often stainless and unground | **L14**: check the substitute; weighed anyway |
| Al tube 25 × 2 (or × 1.5) | J2 tube 65.5 | Yes (DIY store) | Any tolerance (D56), but see L9 at OD 25.4 |
| Al tube 16 × 1 | spars | Yes (DIY store, 1 m) | **L10**: cut 2 × 459.5 + 2 × 239.7 |
| Al flat bar 40 × 5 × 350 | J2 fixture | Yes (DIY store), but **not listed** | **L13** |
| Rubber 3 mm Shore 70 | J2 pads | Yes | — |
| M4 × 40 / M3 × 40 jack screws, DIN 562 M4 / M3, DIN 9021 | tensioners | Yes | **L6**: lengths from `pick_L`; ISO 4762 M4 × 40 has b = 20, and the nut sits at 31–35 from the head (inside the thread) |
| M3 inserts + screws for the cap (3) and posts | J2 | screw kit | Lengths not derived (L4, L18) |
| 5 kg kitchen scale, ≥ 5 L bucket | weighing | Household | **Ask the builder** for the scale capacity (L5) |

Sources (2026-11-27): [Tinytronics GT2 6 mm 852 closed](https://www.tinytronics.nl/en/mechanics-and-actuators/parts/timing-belts/gt2-timing-belt-6mm-852mm-closed),
[Motedis 852 mm closed GT2](https://www.motedis.es/en/852mm-closed-GT2-toothed-belt-426-teeth),
[Motion 852-2P-09](https://www.motion.com/products/sku/11578958),
[3DPrintingCanada GT2-6 848 loop](https://3dprintingcanada.com/products/gt2-6mm-timing-belt-loop-848mm),
[HomeDIYer GT2 10 mm loops](https://homediyer.com/products/gt2-closed-loop-timing-belt-2mm-pitch-10mm-wide-cnc-3d-printer),
[Zbotic GT2 852 × 6](https://zbotic.in/product/gt2-close-loop-852mm-long-6mm-width-rubber-timing-belt-for-3d-printer/).

## Real-world variation: checks that pass only with assumed values; what the coupon must measure

- **Tube OD vs the floor-socket ribs (L9):** the fixture's correction range is 0 at OD 25.4. The coupon needs one `bond_25`
  socket 21 mm deep with the builder's actual tube: measure the play (rock the tube and estimate its angle with a 300 mm rod and a ruler).
- **Slide bore (cold sanding, 51–101 µm at 20 °C):** this assumes the sanding stops at "just slides" at 5 °C. The J2 term
  2.7 mrad and the drift 2.6 / 3 mm window depend on it. Coupon: one Ø47 sand-to-fit ring, sanded cold, then tried warm.
- **Bond-rib bands (`bond_6807_id`) at zero interference:** the dry fixture rings must slide on and off by hand (S6) on the
  same ribs that later take glue. Coupon: one band, ring on and off 3 times without wear, rock ≤ RING_REPEAT 0.02.
- **Belt length ±0.25 mm** (sled travel) is an assumption, and L2 makes it binding. The builder should measure the bought belt with the fork before the sled is printed.
- **STAND_DRAG 0.1 N, RAIL_DRAG 1.0 N:** both are assumptions, and stage 1 already fails SET_TOL with them (L5). Measure the rail drag
  once with the same scale (pull a carriage with the hook).
- **6807 radial stiffness 30 N/µm × 0.5, PETG E 1800–2000:** these feed tilt and stop overtravel. The margins there are large.
- **Spacer / rotor / cap printed heights ±0.2 (G4):** these go into the preload corners (80–158 N), with 40 N left at the worst corner. OK.

## Tension setting at J2 (question 4)

J2 is **not consistent** with module 1. `j2_v4` §4 still sets by pluck. Under the m1final method (hanging dead weight, fork interval):

| Belt | Spring force | Fill | Fork steps | Setting error | SET_TOL 10 % |
|---|---|---|---|---|---|
| Stage 2 (852) | 45.8 N | **4672 g** (+ rod/hook drag) | −11 … +9 (21) | 7.8 % | OK |
| Stage 1 (202) | 27.8 N | 2832 g | −8 … +7 (16) | **10.9 %** | **FAIL** |

A 5 kg kitchen scale can weigh stage 2 (330 g left, ≥ 5 L bucket). The hook is 6.5 MPa at 46 N against the 35 N / 5 MPa it was sized for.
The stage-1 fix is cheap (L5). Both springs can be reached on the assembled robot: the stage-2 spring is outside the tail wall, and the
stage-1 spring is on top of the sled behind the M2 motor's footprint (x −169…−150, motor −134…−91).

## Assembly walk-through (as a builder, with risk flags)

Glue sessions are marked **[G]**, with the cure before the next dependent step (60-min epoxy, about 24 h to handle).

1. **Print:** Q01 (≈ 217 × 84 × 50), Q02 (128 × 106 × 32), rotor + 100T + root (≈ 86 × 67 × 39), sled with legs and bridge,
   M2 bracket, intermediate 30T/72T, spacer, pusher, cap, collar, tie rings, posts, channel + lids, fixture V-block and square block, forks.
   All are under 240 mm. **L1 is split into Q01 + two bought spars + Q02, so no printed part spans L1.**
2. **Cut spars:** 2 × 459.5, 2 × 239.7 (**L10**: the list says 4 × 400). Hacksaw, deburr. 15 min.
3. **[G1] L1 frame:** spars into Q01 (83 mm) and Q02 (49 mm). ⚠ No jig sets Q02 vs Q01 tilt or the J1–J2 length (**L9**).
   L1 does not lie flat (undersides at Z 121 / 133 / 137): it needs a cradle. ⚠ In the sled region the spar can only be bonded in a trough: the
   spar top (151.5) is 1.5 mm under the sled (153), so there is no room for a socket wall above and squeeze-out there can rub the sled. 45 min.
4. **Sand the rotor's upper bore cold** (30 min), then **[G2]** the lower 6807 outer ring onto the lip, from above through the sanded bore
   (squeeze-out at the lip can be seen from below, OK).
5. **[G3] Fixture:** J2 tube in the Q02 socket + sleeve on the tube, dry rings in the V-block, square block on the Q01 pad face, bar.
   ⚠ **L1 Blocker**: with an integral shoulder the dry lower ring cannot be put on and taken off. ⚠ **L9**: the tube may have no
   play to correct. ⚠ Squeeze-out from the sleeve's gap runs onto the boss top (the lower ring's seat) and leaves a bead.
6. **Rails, carriages, sled, M2 bracket:** rail on the tail plate (before the sled), carriage screws ⚠ **L7** (2 of 4 under the 608 boss),
   M2 rail on the sled under the bridge (short-leg key, about 26 mm of room: OK), M2 carriage screws ⚠ **L7** (under the face plate).
7. **[G4] Intermediate:** 608 outer rings into the sled boss and the bridge; the pulley pair (shaft glued on the bench) slid in sideways
   between the legs with **both belts on**; shaft from above. ⚠ **L11** (ring assignment, epoxy drag through the upper 608).
8. **852 on the rotor** before the rotor goes on (S2-18). ⚠ **L2** (getting the belt). Stop posts loose, fitted after (L18).
9. **[G5] J2 joint session within the pot life:** wet lower band → rotor + lower bearing down (⚠ hidden seal, **L3**) → wet upper
   band + upper bearing (⚠ hidden seal) → collar (epoxy) → pusher + 6 springs + cap with 3 × M3 against 120 N (⚠ **L4**, no
   pockets, no cassette, screw length untyped) → two-pass tightening. Irreversible: a mistake costs Q02, rotor, sleeve and bearings.
10. **[G6] Q01 on J1:** ⚠ **L8** (CG ≈ +90 mm outside the r 29.5 pads: needs a J2-end prop; no J1 angle index). Not in either manual.
11. **Belts tensioned:** weigh 2 springs (2 × 10 min), set forks. ⚠ **L5** (stage 1 10.9 %), ⚠ **L6** (M4 × 40 tip hits the stage-1 wall at the short corner).
12. **Stops:** posts + 3 mm pads, finger over the strand (2.5 mm). **J2 switch + cam:** no design (**L19**).
13. **Bundle:** up the J1 tube (blind 90° turn in Q01, **L19**), channel lids between the 852 strands (gap ≈ 25 mm at J1: OK), tie at the J2
    tube bottom (under Q02, from below), up the Ø21 tube, collar Ø14, cap tie ring. M2 cable slack loop for ±5.8 mm.

**Recovery:** steps 5, 9 and 10 cannot be undone (epoxy everywhere, PETG softens before epoxy releases). The intermediate (if L11 makes
the shaft removable) and the stop posts are the only serviceable items. The 852 can probably be replaced over the head (L21), but no check shows it yet.

## Builder time (question 5)

Hands-on time, as written (excluding print time): spar cut 0.25 h; frame bond 0.75 h; bore sanding 0.5 h; lower outer ring 0.3 h; fixture
session 0.75 h; rails/carriages/sled/bracket 1.0 h; intermediate 0.5 h; J2 joint session 1.0 h; Q01 bond 0.5 h; spring weighing 0.4 h;
tensioning 0.3 h; stops 0.3 h; switch 0.3 h; bundle 0.75 h; checks 0.5 h. **≈ 8.6 h over at least 6 cure days** (G1–G6).
Simplifications with a number:
- One fixture session for the spar bond and the J2 tube/sleeve (L9): −1 cure day, −0.5 h.
- G2 (lower outer ring) and G4 (intermediate) in the same evening as G1: −2 cure days of waiting (independent bench parts).
- Cassette for the J2 springs (L4): −15 min inside the pot life, and the risky part of the session moves to the bench.
- Use the J1 knob rods (DIN 976 + glued knob, D58) at J2 too: one tool, no hex key behind the tail, same fork method.

## Lessons-learned compliance

| Item | Status at module 2 | Ref |
|---|---|---|
| A1 no clearance in torque path | OK: rotor one print, 100T + root + sockets; Q01 bonded; spars bonded | — |
| A2 teeth concentric | OK (100T integral with both seats) | — |
| A3 features vs bores | **Open**: cap inserts vs spar sockets | L12 |
| A5 spars bonded + cross bolt | Bond OK; cross bolt not mentioned (D33/D35) | L15 |
| A6 tensioner on rail | OK (MGN9C) | — |
| B6/B20 insert/pusher stress | OK (0.73 MPa, 2.0 MPa) | — |
| B9/B12/E12 one locator per ring | **Fail**: lower inner ring on boss and shoulder | L1 |
| B12/B17 ring assignment (intermediate) | **Missing** | L11 |
| B13 coupled adjusters two passes | Missing for the cap screws | L4 |
| B18 μR subtracted | OK (13 N) | — |
| B21 substitute spring | Preload OK (21 N); tensioner spring **missing** | L14 |
| B22 travel under spring load | **Missing** (cap 8 mm, 120 N) | L4 |
| B23 acceptance by force | Preload OK; tensioners **missing at J2** | L5 |
| C1 root − bore ≥ 4 | OK (30T: 4.85 radial) | — |
| C2/C8 slack ≥ 5 N with setting tol | Stage 1 **fails** with the real setting method | L5 |
| C7 sourced allowable, sprung tension | OK (SDP-SI) | — |
| D3 accuracy budget complete | L1 frame term missing | L15 |
| D5 printed parts not rigid | Not applied to the L1 end blocks | L15 |
| E1/E28 insertion path of the sub-assembly in order | **Fail** | L1, L11 |
| E2/E15 inserts in material | **Open** | L12 |
| E14 tool path | **Fail** | L7 |
| E17/F3 CAD masses | Stale v1.0 masses | L16 |
| E18 checks can fail | Partly | L20 |
| E19 fluids and loose parts | **Fail** (hidden seals, loose springs, shaft through 608) | L3, L4, L11 |
| E21 adjustments reachable assembled | OK (both springs reachable) | — |
| E22 fixture re-derived when its reference changes | **Fail** (fixture text vs sleeve/spacer) | L1 |
| E29 screw lengths derived | **Fail** | L6, L4 |
| F4 stale numbers | Several | L17 |
| G5 teardrop horizontal bores | Stated for root sockets; must also apply to the jack-screw holes and spar sockets in Q01/Q02 | CAD gate |
| G6 PRINT_ORIENT + overhang scan | To do | CAD gate |
| H6 bought precision must be buyable | **Fail** for the 852 × 9 belt | L2 |
| H7/H8 named tolerances, derived limits | Mostly OK; `arm_c` 25 and travel "2 + 0.25 + 1.5" are literals | L5, L9 |

## CAD gate: what the module 2 part CAD must contain (pattern `build_parts.py`), each check able to fail

**Part list and print size (240 limit):** Q01 L1 hub + tail (≈ 217 × 84 × 50, the largest), Q02 elbow floor (128 × 106 × 32),
J2 rotor + 100T + L2 root (≈ 86 × 67 × 39), separate spacer ring (L1), inner sleeve, pusher with pockets, cap, collar, 2 tie rings,
sled (+ legs, bridge, nut boss, stage-1 wall; ≈ 118 × 68 × 47), M2 bracket, intermediate 30T/72T, 2 stop posts, cable channel
(≈ 220 long) + lids, J2 switch bracket + cam, tools: V-block, square block, J2-end prop, J1 angle index, 2 fork sets, spring cassette
clips. Bought: 2 × L1 spar 459.5, 2 × L2 spar 239.7, flat bar 350.

**Checks:**
1. **Order-line insertion paths** for every sub-assembly in the written order (E28): sleeve/spacer/rings (L1), rotor + 852 over the
   sleeve, pulley pair sideways between the legs with both belts, shaft from above, stop posts after the belt, cap cassette, Q01 onto the J1 tube.
2. **Axial locator count** per bearing ring (exactly one), plus a running-gap check at the print corners (rotor ↔ floor, tie ring ↔ collar, pulleys ↔ boss/bridge).
3. **Screws:** every length from `pick_L`; tip in thread ≥ 3 mm and ≥ 0.5 mm clear of everything **at both fork ends and over the full
   travel** (L6); tool path for every screw with the assembly as it is at that step (L7); the MGN9C/MGN9 hole pattern from `params`.
4. **Inserts and holes in material** (E2/E15): cap inserts (L12), rail inserts in the 6 mm tail plate (≤ 5 mm insert), post fixings.
5. **Glue map:** for every wet joint, which face takes the squeeze-out, whether it can be seen, which seal is within reach, and where the relief groove is (L3).
6. **Belt path:** 852 band 11.5 mm (L2); belt over Q01 ≥ 1.5 mm with the real lid; finger ≥ 2 mm over the strand at the tension extremes;
   **belt replacement path** (L21).
7. **Sweeps:** J2 14…164° with the real cap, cam and switch (E3); the whole-arm workspace sweep with the real channel underside (lowest point ≈ Z 114, L19) and the tail jack heads at x −195.
8. **Stops:** root face on pad at 15°/163° (gap ≤ 0.05), clear 1° inside, post root section where any fixing cut ends (E27).
9. **Spar sockets:** bonded length in a full wrap ≥ 20 mm at each end. Trough geometry and squeeze-out room in the sled region
   (spar top 151.5 vs sled 153). The length stop sets L1 (L9).
10. **Tension tools:** forks P25 for both J2 belts from `fork_range`; the P29 hook re-checked at 46 N; fill grams in the manual (L5).
11. **Mass export** → re-run `j1_v4` (J1 preload left), `j2_v4`, `cycle_v11` (L16).
12. **PRINT_ORIENT + overhang scan** for every part (G6); teardrops on every horizontal bore (spar sockets, jack screws, L2 sockets).
13. **Fixture:** V-block and square block built from the same GEO; their reference faces as vertical walls; the correction range vs the tube play (L9).

## Author response

| ID | Status | What changed |
|---|---|---|
| L1 | Closed | Inner sleeve = plain tube with two bond-rib bands, no shoulder; separate loose printed spacer ring (the stack already counted it as a printed part). One axial locator per ring (boss / spacer / lip / pusher). Order: sleeve + tube in the fixture (dry rings slide off upward) → lower band → rotor + lower bearing onto the boss → spacer ring dry → upper band + upper bearing. `j2_v4` docstring, §0, §1; D56 amendment m2pre. |
| L2 | Closed | J2 stage 2 = **900 × 10 mm** closed loop (common: Amazon, AliExpress, ThinkRobotics, NKX); `drivetrain` C 384.4, intermediate x −84.4; the tail layout is now relative to the intermediate (`l1drive_v1`: X_TAIL −199.3, sled, carriage). Band 11.5 mm (9 or 10 mm fits). Travel ±4.0 (belt length ±1 mm, assumption). Calculations at `cycle_v11.BELT_J2` = 10 (allowance 43.7 N, was 39.3 at 9 mm: tight side margin 1 % → 11 %). System CAD ALL CHECKS PASS incl. the workspace sweep with the longer tail; cycle 1.86 s unchanged. Shopping list, BOM plan, CLAUDE.md. Belt replacement path (L21) stays a CAD-gate item. |
| L3 | Closed (calc) | Film 0.1 mm on the entry half of each band; 1 × 1 relief groove under each bore corner holds 2.9× the whole film even if all of it is scraped down (`j2_v4` check 'glue relief' + mutation). The groove is the CAD-gate feature. |
| L5 | Closed | J2 set like J1 (weighed hanging spring + fork interval). Stage 2: fill 4674 g (≤ 5 kg scale, ≥ 5 l bucket; check), ±7.8 %. Stage 1: ±10.8 %, now against its own tolerance 11 % (`tensioner(tol=)`, `cycle_v11.t0_target/tight_side(tol)`): T0 14.8 N keeps the slack side at the low end, tight side 22.6 of 26.2 N. Forks −11…+9 / −8…+7. New checks + 3 mutations. Hook at 46 N: 6.5 MPa along the layers, ≥ 6× PETG strength: kept. J2 forks join the module 2 tool list (CAD). |
| L4 | Closed | J2 spring cassette as J1: pusher pockets 1.5 + cap pockets, 3 temporary M3 screws into DIN 562 nuts in the pusher, split tubes Ø6 × 2.0 pulled out through Ø7 cap holes. Cap screws M3 × 10 from geometry: 6.0 mm seated in a 6.7 hole, 9 turns at first contact (hover ≤ 1.40) → check 'J2 cap screw start' + mutation. Pusher eversion with the thinner section under the pockets: 3.5 MPa max (OK). `j2_v4` §1, D57 amendment. |
| L6 | Closed (calc), CAD check open | Jack screws from geometry over fork range and slide spread (`l1drive_v1`): M4 × 40 (tip 5.3 mm past its boss → Ø5 × 2.4 pocket in the stage-1 wall, 2.6 mm wall left, check + mutation), M3 × 45 (tip 6.4 mm into free space behind the M2 boss: CAD tool-path check). Shopping list/BOM plan updated. |
| L10 | Closed | L1 spars 483.8 mm (tail now at −199.3) × 2 from one 1 m bar (check + mutation); L2 from the second bar (module 3). Shopping list, BOM plan. |
| L11 | Closed | D58 rule: lower 608 inner ring glued on the shaft on the bench (visible squeeze-out), upper 608 in a separate screwed bridge with a sliding inner ring and 1.1 mm float; the shaft aligns the bridge. No glue through a bearing. `l1drive_v1`, D57 amendment. |
| L8 | Closed (calc), CAD open | Counterweight: a water bottle on a string from the tail wall's jack-screw hole, 204 g (117–291 g window keeps the CG ≥ 5 mm inside the pads; check + mutation). J1 angle: rotor taped on its −60° pad, Q01 centreline notch over a −60° arrow in the P01 rim (CAD: P01 + Q01 features). |
| L9 | Closed | Floor socket = plain glue bore Ø26.2 (`params socket_25_gap`): ≥ 27 mrad tilt room at the largest tube vs ≤ 18 mrad frame error (spars cocked in their sockets + 2 printed bore axes) → check 'fixture room' + mutation. The frame is bonded without a jig, the tube later in the fixture. |
| L15 | Closed (design change) | Frame term added (bending + torsion of the spars, ÷ 0.5 end blocks): with 16 × 1 the budget failed (29.1 mrad > 25). **L1 spars Al 20 × 1.5 at y ±28** → 23.9 mrad, XY 0.143 ≤ 0.15 mm. System CAD ALL CHECKS PASS (spars kept at the old outer edge; a first try at ±30 failed the J2 fold-back check at 1.8 mm). Bulkhead/shear-plate drop logged (D57 amendment). Mutation on the free span. |
| L12 | Open (CAD gate) | Rotor top flange r ≥ 37 at Z 199–205.5 with the 3 cap inserts placed by free-space scan away from the L2 sockets; insert-in-material and socket-clearance checks. With the cassette (L4) the cap hovers only ≤ 1.4 mm, so the insert holes are 6.7 mm deep (no 8 mm start). |
| L13 | Open (CAD gate) | `module2_bom` generated from the module 2 part CAD, as module 1: fixture bar, cap/post inserts and screws, J2 switch mount, bucket ≥ 5 l and 5 kg scale in the tool list. |
| L14 | Closed | Tensioner springs specified music wire only (shopping list); each is weighed in the stand anyway, so a wrong rate shows up as a fork step outside the range. |
| L16 | Open (CAD gate) | Masses re-fed from the module 2 CAD into `arm_v1`/`cycle_v11`/`j1_v4`/`j2_v4` (now +106 g of spar on L1). |
| L17 | Closed | j2_v4 title v4.3, "M8 axle" → Ø8 g6 shaft, pluck text, l1drive nut 2.2, system "dowel" → shaft (`J2_shaft_8x40`), shopping list spring acceptance by the hanging stand, `docs/design/40` banner. |
| L18 | Open (CAD gate) | Stop posts as loose parts fitted after the belt, fixing sized and checked (insert knurl shear at 66 N × 27.5 mm). |
| L19 | Partly closed | **J2 home switch + cam (CAD step 4b, 2026-12-01):** KW11 roller switch lying flat on a loose bracket Q15 (2 M3 into Q02 inserts, front-right of J2 at −90°, fitted after the belt); a lobe on the rotor body under the root (Z 183–190, 45° top for the inverted print) presses the roller 1.9 mm (as the J1 cam). Homing at the LOW end: the high end has 1° between soft limit and stop, the low end 5°. CAD check [12]: lever pressed for J2 10…19° (one window, released 1° below the soft limit 20°, pressed through the pad squeeze), switch body 3.8 mm from the rotor/root, bracket 6.1 mm from the belt. **L1 cable path (step 4b-3):** chamber in Q01 open to the top (bundle laid in, not threaded blind), keyed tie block Q18, straight U duct Q16 + lid Q17 + hub cover Q19, stepped tunnel under Q02; CAD check [13] (bends R 18, belt ≥ 5.4 mm, spars ≥ 7.3 mm, duct fitting path, screw engagement). Lowest L1 point Z 110.8; the system workspace sweep now includes the real module-2 parts under L1 (`l1_under_envelope.brep`, sha-checked): min 3.5 mm, unchanged. Open: J2 lower tie (tie_lo) in the Q02 passage, M2 cable slack loop, the system-model sweep with the real duct. |
| L20 | Open (CAD gate) | 'spring seats', 'axle length' and 'gaps' re-done on the built shapes. |
| L21 | Open (CAD gate) | Belt replacement path as a CAD check: with the bridge separate (L11) and the posts loose (L18), the 900 loop passes over the head and L2 onto the 100T. |

Batches: L1/L2/L3/L5, L4/L6/L10/L11, L8/L9/L15 (+ spar change), L14/L17. Physics ALL SCRIPTS OK, system CAD + assembly ALL CHECKS PASS, `run_tests --cad` green. Design changes (belt, spars, cassette, bridge, gap socket, counterweight): scoped re-review requested.

## Re-review (scoped)

Scope: the m2pre fix commits (`git diff f9c3089..d0c39ef`): `j2_v4.py`, `l1drive_v1.py`, `cycle_v11.py`, `drivetrain.py`, `params.py`,
`tests/config.py`, and the author response above. `run_physics.py`: **ALL SCRIPTS OK**, no result drift. CAD not run; I read
`hardware/system/check_report.txt` (ALL CHECKS PASS, including the workspace sweep and fold-back with the longer tail and the 20 × 1.5 spars).

**Verdict: nearly ready. Fix L22–L24, then the module 2 part CAD can start without another full review** (one scoped look at the L22 numbers).
Most changes re-derive correctly:
- **L1:** plain sleeve and loose spacer ring, one locator per ring; the order text is now buildable.
- **L2:** a 900 × 10 loop gives C 384.36, intermediate at x −84.4, tight side 38.9 of 43.7 N.
- **L4:** the cassette arithmetic is right: hover 12.5 + 0.15 − 11.25 = 1.40; M3 × 10 = 4 flange + 6.0 seated in a 6.7 hole; 4.6 mm = 9 turns at the start.
- **L5:** stage 2 fill 4674 g, ±7.8 %. Stage 1 at its own 11 %: T0 14.8 keeps slack ≥ 5 + 2 N at the low end, tight side 22.6 of 26.2. That is legitimate, because T0 and the tight side are both computed at the stage's own tolerance (but see L26).
- **L6:** M4 × 40 needs ≥ 38.8 mm; the tip pocket is 2.4 mm, leaving 2.6 mm of wall.
- **L8:** counterweight window 117–291 g re-derived: m 0.503 kg, CG x 76.5.
- **L9:** room 0.57/21 = 27.1 mrad against frame error 0.4/83 + 0.4/49 + 2 × 2.5 = 18.0 mrad.
- **L10:** 284.5 + 199.3 = 483.8 mm, so 2 spars + 2 kerfs = 972 mm from one bar.
- **L15:** I(20 × 1.5) 3754 mm⁴. Bending 1.0 mrad + torsion 0.45 mrad (St Venant 2.01e6 + bending couple 0.67e6 N·mm/rad), ÷ 0.5 = 2.9 mrad, total 23.9, XY 0.143. The 16 × 1 case gives 8.1 mrad and 29.1 mrad total, matching the author. The model is sound and conservative: it applies the full L2 moment to both bending and torsion at once.
- **Mutations:** all 10 new mutations can fail; I worked each one through by hand (e.g. SPAR_FREE 400 → 28.9 mrad → 0.173 mm; J2 cap 0.85 → 5128 g; PAD_D 12 → a 7 g window).

| ID | Severity | Finding (with numbers) | Evidence | Recommendation |
|---|---|---|---|---|
| L22 | **Major** | **The glue-relief model has the wrong film: a 0.1 mm film cannot fill the bond gap, so the inner rings may end up unbonded.** The J2 sleeve bands are `bond_6807_id` (want −0.70…−0.40 on Ø), so the radial glue gap is **0.20–0.35 mm**, with rib tips at zero interference. A 0.10 mm film on the entry half (38 mm³) is thinner than the gap: the ring bore passes over it without touching it, and it fills 14–25 % of the gap volume (π·35·7·0.20…0.35 = 154–269 mm³). These are the rings with the circumferential load (B17), so an unbonded ring creeps or rotates. The check 'glue relief' (groove 113 mm³ ≥ 2 × 38) is computed for a film that does not make a bond. | `j2_v4` GLUE_FILM, `params.FIT['bond_6807_id']` | Size the glue to fill the worst gap: ≈ 270 mm³ per band (e.g. a 0.4 mm bead over the whole band, or glue on both the band and the ring bore). Size the groove for the excess at the smallest gap: 270 − 154 = 116 mm³ against a 113 mm³ 1 × 1 groove, i.e. ratio 1.0. Use a 1.5 × 1.5 groove (≈ 250 mm³, ×2.2), or keep the groove and narrow the gap window. Recompute 'glue relief' as (applied − gap_min)/groove. |
| L23 | **Major** | **J2 pusher pocket walls 0.2 mm: the 2026-11-26 J1 defect again, with no check.** The new pusher pockets (L4) sit at spring r 27. With the J1 pocket Ø7.6 they reach r 30.8, against the pusher outer radius 31.0 used in `ring_eversion`, so the outer wall is **0.2 mm**. The three square-nut side slots of the cassette are not wall-checked either. The pusher outer radius 31.0 also equals the cap skirt's inner radius ("seat outside r 31"), so the pusher has no radial clearance to float axially (B18). | `j2_v4` IN spring_r, `ring_eversion(…, 22.2, 31.0, …)`; `j1_v4.GEO['spring_pocket_d']` 7.6, J1 check 'pusher walls' | Port the J1 'pusher walls' check to J2: pocket and nut-slot walls ≥ 1.0 mm. Choose spring r and pusher r 22.2…≥ 32.4 with ≥ 0.5 mm radial gap to the skirt. Re-run eversion and the cap seat radius (L12). |
| L24 | **Major** | **L7 has no author-response row, and half of it is still open.** The sled carriage fix holds: X_CAR = X_I2 − 22 puts the holes at (17, ±7.5) from the axis, 18.6 mm out, so the head clears the r 13.5 boss by 2.3 mm. The **M2 carriage** screws at (X_M2 ± 5, −12.5) still lie under the M2 face plate (one print with the bracket, 18 mm above the plate top). No change, check or CAD-gate item covers this. The MGN9C hole pattern (B 15 × C 10) is still not in `params`. | author response table (no L7); `l1drive_v1` GEO, `build_system_v1` m2brk | Add the L7 row. Put B/C/thread depth into `params.MGN9C`. Either key holes in the face plate or a two-part bracket; add a tool-path check at the CAD gate. |
| L25 | Minor | **L11 order text contradicts itself, and the lower 608 outer-ring bond hides its seal.** The text says "Order: lower 608 in the boss; … shaft + lower 608 into the boss". The inner ring is glued on the shaft on the bench, so the outer ring's bond happens when shaft + 608 go down into the wet boss seat. Squeeze-out then collects at the seat floor beside the lower seal, which is hidden (sled on its carriage) — the L3 class again. | `l1drive_v1` L11 paragraph | One order: (a) bench, 608 inner ring on the shaft + pulley, cure; (b) glue the outer ring with the bore wetted on its upper (entry) half only, plus a relief groove at the seat floor and a spin test in the pot life. Or glue the outer ring first and slide the shaft through a dry inner ring held by a printed collar. |
| L26 | Minor | **The stage-1 'own tolerance' check passes by construction.** tol1 = ceil(e1) makes 'J2 stage 1 setting' (e1 ≤ tol1) true by definition (H8). The real guard is the tight side inside 'tensioners', and the RAIL_DRAG mutation shows it can fail. There is no upper bound on how large a tolerance a stage may give itself. | `j2_v4` §4 loop | State that 'tensioners' is the guard, and cap tol1 (e.g. ≤ 15 %, ≈ 1 fork step) as a named constant, so a degraded setting method shows up. |
| L27 | Minor | **Cassette usability and an untyped screw.** Pulling 2 mm tall Ø6 split tubes up through Ø7 cap holes "with pliers" (0.5 mm radial room, ID ≈ 3.4) is fiddly (CLAUDE.md usability). The temporary M3 screws have no derived length: their tips must stay above the pusher underside, which lies 1.5 mm over the rotor top, or the cassette will not seat (E29). | `j2_v4` §2 cassette | Give each tube a pull stem up through the hole (or side tabs as in the J1 clips). Pick the temporary screw length with a tip check. |
| L28 | Minor | **Typed CAD values in the new terms (E26).** `SPAR_FREE` 194, `SOCK_Q01` 83 (the check report now says **77**), and `M_Q01`/`X_Q01` 0.150 kg / −60 from v1 CAD, although Q01 now reaches −199. Sensitivity: with 77 mm the frame error is 18.4 mrad (still OK). With Q02 at 0.20 kg instead of 0.126, the counterweight window moves to **208–428 g**, so the specified 204 g falls just outside it (CG 4.6 mm inside the pads instead of 5). | `j2_v4` constants; check_report "L1_spar_L→Q01 77" | Read these from the CAD GEO / masses at the gate (L16). For the bottle, give the builder a test instead of a number: "add water until the frame rests on all three pads (a paper strip is pinched at each)". |
| L29 | Minor | **The longer tail reaches past the base's back edge.** Jack heads at x ≈ −220 (wall −199.3, spring 15.7, washer 1, head) sweep a radius of ≈ 220 mm round J1 at Z ≈ 160. Within J1 −50…+160° the tail points backward, about 30 mm beyond the base's back edge (y −190). The sweep environment has no wall behind the robot, so this passes unchecked. | check_report env list; `l1drive_v1` X_TAIL | Manual placement rule: keep ≥ 40 mm free behind the base at Z 130–190 (no wall or monitor). Add a back-wall body at the limit to the sweep. |
| L30 | Note | **The L8 −60° arrow changes P01 after module 1's final review.** If P01 is already printed, the arrow is missing. | author response L8 | Offer a printed clip-on index or a pen mark from a printed template as the fallback. |
| L31 | Note | **Effect of the heavier L1 before L16 (estimate).** Spars 2 × 113.7 g at x̄ +42.6 against 2 × 39 g in the v1.0 masses: +0.062 N·m static moment about J1. M2 now 24 mm further back (−136.8): −0.08 N·m. Net ≈ 0, so the J1 preload margin (57 N left) is unchanged within ≈ 1 N. Inertia: spars +0.0031, M2 +0.0020, sled/rails +0.0004 → ΔI1 ≈ +0.0055 kg·m² (+11 % of the model's 0.050). `cycle_v11` leg times with that I1: **1.858 → 1.876 s** mean (+0.018 s; ×2 → 1.896 s), still ≤ 2 s. The mode frequency drops ≈ 5 %, inside the robust input-shaper band. | `cycle_v11.arm`, `leg_time` re-run (scratch) | Nothing before L16. |
| L32 | Note | **The loose spacer ring can sit off-centre.** Ø35.4 on the Ø35 sleeve gives 0.2 mm radial play, so the contact annulus can run to r 17.5, onto the 6807 inner-ring bore chamfer (r_s ≥ 0.3). Pressure is still small (1.25 MPa nominal). | `j2_v4` §2 spacer | Spacer ID 35.2, or three centring ribs. |

### Author response to the re-review (L22–L32)

| ID | Status | What changed |
|---|---|---|
| L7/L24 | Closed (calc), CAD check open | MGN9C pattern B 15 × C 10, M3 × 3 in `params.MGN9C`. Sled carriage at X_I2 − 22: heads clear the boss by 2.4 mm (check + mutation). **M2 bracket in two parts** (base plate on the carriage first, upper bracket with the motor on 2 M3 from above outside the motor footprint; clamped static joint). Key access is a CAD check. |
| L22 | Closed | Glue pressed into the band valleys and scraped flush with the rib tips (fills the 0.20–0.35 gap: 154–269 mm³); overfill ≤ 0.1 mm = 77 mm³; groove 1.5 × 1.5 = 258 mm³ → ×3.3 (check recomputed, mutation on the old 1 × 1). |
| L23 | Closed | Pusher r 22.2–32.4, skirt gap 0.5 (skirt r 32.9, cap seat outside r 34.9 → rotor top flange, L12); check 'J2 pusher walls' (inner 1.0, outer 1.6, slot sides 6.7) + mutation on the old radius; eversion with the new radii. |
| L25 | Closed | One order: bench (pulley + lower 608 inner on the shaft; upper 608 outer in the bridge; cure) → robot (lower 608 outer in a sand-to-fit seat, not glued: stationary outer ring, point load; shaft + bearing dropped in; bridge on). No glue on the robot at the intermediate. |
| L26 | Closed | `TOL_MAX` 15 % caps a stage's own tolerance; text says 'tensioners' (tight side) is the guard. |
| L27 | Closed | Clips with pull tabs through 3 windows in the cap skirt (as J1); temporary screws **M3 × 20** from a tip check (tip 1.3 mm above the pusher underside, ≥ 1 mm through the nut; check 'J2 cassette screw tip'). |
| L28 | Closed (part), CAD open | SOCK_Q01 77 (from the check report); the counterweight is now a test (water until all three pads pinch a paper strip), the computed grams are only a start. SPAR_FREE / masses re-read from the part CAD (L16). **CAD step 4b (2026-11-30):** `j2_v4` reads M_Q01 / X_Q01 / M_Q02 from `hardware/2_elbow/mass_props.json` (CAD → JSON → physics): Q01 224 g at x −69, Q02 + tube + sleeve 265 g → counterweight ≈ 387 g (window 251–523). The module-2 J1 inertia is +2 % over the v1.0 CAD the cycle uses (allowance 15 %, CAD check [11]): cycle 1.86 s unchanged. |
| L29 | Closed | Sweep now reports the furthest reach behind J1: **427 mm** at J1 −50° (the arm itself, not only the tail) → placement rule **450 mm free behind J1** (260 mm behind the base back edge): check 'free space behind the robot' in the system CAD, docs/design/12, manual step F. |
| L30 | Noted | P01 not printed yet (waiting for the coupon); fallback for a printed P01: a printed clip-on index on the plate rim (CAD gate). |
| L31 | Noted | Thanks: +11 % J1 inertia, 1.876 s; re-fed at L16. |
| L32 | Closed | Spacer bore Ø35.2 (≤ 0.1 mm radial play). |
