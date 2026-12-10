# Independent review v4.2: the builder's view of J1 v4.1 and J2 v4.1 (D55)

- **Date:** 2026-11-25
- **Reviewer:** independent agent. I worked only from the files in the repo and did a short web check on sourcing.
- **Brief (D55):** the builder's time comes first. A builder must not order, print and assemble and then find that the machine does not work, or that a part cannot be bought. The audience is inexperienced home tinkerers. They buy online and work with hand tools and calipers (D47/D49).
- **Read:**
  - CLAUDE.md;
  - `docs/design/92_lessons_learned.md`, used as the checklist;
  - D50–D55 and `docs/design/20_concepts.md`;
  - the reviews `REVIEW_2026-11-25_v11.md` and `_v41.md` with their author responses;
  - the shopping list (the v4.1 + J2 section), the builder's measuring sheet and `docs/design/14_budget_bom.md`;
  - `hardware/lib/params.py`, `hardware/1_base/build_parts.py` and `hardware/test_print/` (coupon builder, `specimens.csv`, README).
- **Re-runs:** `j1_v4.py`, `j2_v4.py`, `cycle_v11.py` and `cable_v11.py` all run from `analysis/` with exit 0 and give "ALL CHECKS OK".
  - The re-run changes one committed file, `analysis/results/print_tolerances.md`: the file says "6807 (12 ribs)" and the regenerated version says 18. I restored the file with `git checkout`, and the tree is clean. See B-18.
  - My own checks are in a scratch script outside the repo: spring substitution, rib corners, press force and tension setting by spring length.
- **Web check (standard search, 2026-11-25):**
  - 15 mm GT2 closed loops are listed in 50T–175T ([homediyer](https://homediyer.com/products/gt2-closed-loop-timing-belt-15mm-2mm-pitch)), so 155T = 310 mm is in range.
  - A 9 mm × 240 mm GT2 closed loop exists as the industrial Gates 240-2MGT-09 ([Zoro](https://www.zoro.com/gates-timing-belt-240-2mgt-09-240-2mgt-09/i/G216211754/)) and from specialist shops ([hc-maschinentechnik](https://hc-maschinentechnik.de/GT2-Closed-timing-belt-9mm-wide)).
  - MGN9 rails are sold in 100–500 mm stock lengths, and custom lengths only from some sellers ([zyltech](https://www.zyltech.com/zyltech-mgn9-linear-rail-with-single-or-double-carriage-block)).
  - "0.8 × 7 × 20" springs on marketplaces are mostly **stainless 304** ([eBay listing](https://www.ebay.de/itm/267260642258)).
  - I found **no** aluminium 35 × 1.5 tube with a stated OD tolerance. Stainless hydraulic 35 × 1.5 tube is listed at ±0.15 and ±0.08 ([Hansa-Flex V2](https://shop.hansa-flex.de/de_DE/tubes/hydraulic-tubes/pr-35-1-5-v2/p/PR35-1-5V2), [V4](https://shop.hansa-flex.ch/de_CH/tubes/tubes-hydrauliques/pr-35-1-5-v-4/p/PR35-1-5V4)). DIY stores carry 35 × 2 or 35.5 × 2.4 aluminium.
  - Everything else in the sourcing table is **unverified** (reasoned from typical availability).

## Verdict

**The physics arithmetic is right.** I re-derived these numbers by hand:
- spring rate 2.50 N/mm;
- J1 preload 95–227 N and 31 N net;
- friction 24 N;
- τ 1030 MPa;
- rib pressure 4.8 MPa;
- the tensioner balance.

**The v4.1 joint is not yet buildable as written.** The problems are in the build sequence, the sourcing and the fit coupon, not in the load calculations:

1. **The tube cannot be bought as specified (B-1, Blocker for ordering).** "Ø35 × 1.5 drawn, OD −0.05/0" has no common source. A typical ±0.1–0.3 tube is oversize in about half the cases, and an oversize tube cannot be used at all: the 6807 does not go on.
2. **Four irreversible J1 steps can fail silently.** In each case the machine runs, but the preload or the ring fit is wrong, and the only repair is cutting off Q01:
   - grease from the upper seat band contaminates the lower ring's retaining-compound bore (B-2);
   - epoxy from the Q01 socket drips 2 mm onto the pusher and glues it to the tube (B-3);
   - the Q01 bond itself: 8 loose springs, 160 N, the index jig and the epoxy pot life all at once (B-4);
   - the cure-rod washer under the pulley bears on nothing (B-5).
3. **The belts cannot be tensioned as specified without lifting the whole arm.** The spans sit inside a closed drive deck. The base is clamped to the table, and J1 with L1 is captive in the top plate (B-6, B-22).
4. **Marketplace preload springs are stainless and unground, with an unknown coil count.** With stainless wire the J1 net preload falls to 17 N; with L0 ±1 mm it falls to 9 N (criterion 20 N). With 6 active coils instead of 7 the spring takes a set: 1201 vs 1100 MPa (B-7).
5. **The fit coupon is still v3 (B-8, B-9).**
   - It prints r 1 ribs, while the design uses r 2.
   - It asks for dowels, drills, disc springs and M6 inserts that are no longer used.
   - It does not test any v4.1 fit: the bond bore on the real tube, the Ø7.6 spring pockets, the slide bore and the large-pulley shrink.
   - The r 2 × 18 crush-rib seat needs an estimated **1–2 kN** to press in, which is not a hand press.

**Severity count:** 1 Blocker, 10 Major, 10 Minor, 3 Notes.

**Nothing in J1/J2 v4.1 should be printed (F5), and the tube and springs should not be ordered, until B-1 to B-9 are answered.**

**One design change answers B-1, B-3, B-4 and B-23 together. I recommend evaluating it before the CAD rework (B-1 option T2): "J1 like J2".**
- Both inner rings are bonded with a gap-filling compound and carry a printed spacer between them.
- The lower outer ring sits on a lip.
- The springs sit in a screwed housing cap on the upper outer ring, which floats in the slide bore.
- Effects:
  - any tube a 6807 slides onto works (OD 34.75–35.00);
  - no epoxy can reach the preload;
  - Q01 is bonded without spring load;
  - J1 can be run and tested before L1 exists.
- Cost: the floating upper outer ring carries the gravity load, which turns with J1 (B17). This needs a bench test.

## Findings

| ID | Severity | Finding (with numbers) | Evidence | Recommendation | Builder time |
|---|---|---|---|---|---|
| **B-1** | **Blocker** | **The Ø35 × 1.5 "OD −0.05/0, drawn" Al tube is not a common part, and an oversize tube is unusable.**<br>The 6807 bore is 34.988–35.000. Any tube over 35.00 does not take the ring; sanding 0.05–0.2 mm off 40–75 mm of Al by hand gives an oval band (the lower ring passes over the top 77 mm of the tube, the upper ring over the top 42 mm).<br>Sources found: none for Al with a stated tolerance. Steel hydraulic 35 × 1.5 is ±0.15 / ±0.08, so half of those are oversize too. DIY Al is 35 × 2 or 35.5 × 2.4.<br>US: metric 35 mm Al tube is rare. 1-3/8" (34.925 mm) drawn 6061 is common and probably always ≤ 35.00 (ASTM B210 ≈ ±0.08 mm, unverified), but it gives 0–150 µm clearance. The design allows 50 µm on the floating upper ring.<br>The quote requested in `shopping_list.md` (P15) is still open. | `params.TUBE35`, `j1_v4` §0, `shopping_list.md` v4.1 row; web check | Make the design tolerate **"any tube a 6807 slides onto by hand", OD ≥ 34.75**, and keep the functional acceptance test.<br>**T1 (minimum change):** bond the J1 lower ring and both J2 rings with a gap-filling retaining compound (≤ 0.25 mm, Loctite 638/660 class). Accept up to 150 µm on the floating J1 upper inner ring and put it in the budget: tilt 150/35 = 4.3 mrad instead of 1.4, J1 sum 9.0 mrad → cup height ±5.4 mm (≤ 10 mm buffer). The J2 parallelism budget goes 16.1 → 19.0 mrad, which is over the 16.7 limit, so that limit (5 mm over the J2 range) must be re-argued against the 10 mm buffer. Fretting of a 150 µm loose ring on Al remains a risk.<br>**T2 (recommended): "J1 like J2".**<br>• Both inner rings are compounded on the tube with a printed spacer sleeve between them.<br>• The lower outer ring sits in crush ribs on a 1.5 mm lip at the housing bottom (inserted from above).<br>• The upper outer ring floats in the coupon-tuned slide bore; springs in a **housing cap** (3 × M3 or M4 inserts) push on it.<br>• The preload loop is then entirely stationary: cap → springs → upper outer → balls → upper inner → spacer → lower inner → balls → lower outer → lip → housing. The pulley hub only locates.<br>• Tube tolerance becomes irrelevant (compound gap ≤ 0.25).<br>• Cost: the floating upper outer ring carries the gravity part (57–122 N), which turns with J1 over 210°: a circumferential load on a loose ring (B17). Face friction from the springs is 0.3 × 95 N × r 22 mm ≈ 0.6 N·m against creep. Bench test: 10⁴ J1 swings with the arm on, then check the bore by the rock test.<br>Either way, write the order spec as "Al tube 35 × 1.5, any alloy, OD 34.75–35.00 (a 6807 must slide on)". US: 1-3/8" × 0.058" drawn 6061-T6 (T2 only). | Avoids a wrong tube, a return and 1–2 weeks of delay |
| **B-2** | **Major** | **J1 order: greasing the upper band and keeping the lower bond clean cannot both be done as written.**<br>The tube enters from below. Its upper seat band (final Z 97–104) passes **through the lower ring** on the way up. If it is greased before insertion, grease is wiped into the lower ring bore. The retaining compound (anaerobic, needs oil-free surfaces) then does not cure, with no symptom: the lower ring wanders and frets (review P4).<br>Greasing "the upper band" after insertion (`j1_v4` §3 order) is impossible, because the band is inside the ring by then. | `j1_v4.py` §3 order text; GEO lo/up_brg_z | Order:<br>(1) degrease tube and rings (isopropanol);<br>(2) put grease **in the bore of the upper 6807** before it is pressed into the housing;<br>(3) brush compound on the tube's lower band last;<br>(4) insert in one stroke, without turning back.<br>The manual should show this as a picture. With T2 the step disappears. | Avoids a hidden failure: the repair is cutting off Q01 and reprinting (≈ 6–10 h) |
| **B-3** | **Major** | **Epoxy squeeze-out from the Q01 socket glues the pusher to the tube.**<br>The socket mouth is at Z 114, the pusher top at 112 (`Q_GAP` 2 mm), and the pusher bore is r 17.8 on the tube r 17.5: a 0.3 mm gap. Epoxy pushed out of the downward-facing socket mouth runs down the tube into that gap. A pusher bonded to the tube turns the spring preload into an internal force (springs Q01 ↔ pusher, both on the tube). The bearing keeps only the force locked at cure, which PETG creep then removes. No symptom at assembly.<br>Excess epoxy at the socket bottom is also pushed into the tube bore, onto the M8 cure rod. A glued rod blocks the cable bore. | GEO `pusher_r` 17.8, `q01_bottom` 114, `pusher_body` 106–112; `j1_v4` §3 | CAD:<br>• pusher bore ≥ Ø37.5 (1 mm radial);<br>• a 2 mm glue trap groove inside the socket mouth plus a downward drip lip;<br>• socket bottom with an inner rim at Ø32.5 so epoxy cannot reach the bore.<br>Manual:<br>• epoxy as a thin film on the **upper 15 mm of the tube OD** only (not in the socket);<br>• M8 rod inside a drinking straw or wrapped in PTFE tape.<br>T2 removes the risk completely, because the springs are not on the tube. | Avoids a hidden failure (cut off and reprint Q01: 6–10 h) |
| **B-4** | **Major** | **The Q01 bond is the riskiest irreversible step, and it is done blind under the epoxy pot life.**<br>Q01 comes down with its pockets facing down, so 8 loose Ø7 springs in Ø7.6 pockets fall out. The springs stand 20 − 10 = 10 mm out of Q01 (pocket ceiling 124, Q01 bottom 114), so Q01 must travel **8 mm against up to 227 N** before it bottoms. In the same pot life the builder must keep 8 springs aligned on the pusher, set the J1 angle on the index jig, fit the rod, the discs and the wing nut, and run ≈ 6.4 turns of the wing nut.<br>If L1 (300 mm, with the J2 elbow) is already on Q01, the jig also fights the arm's moment (4.3 N·m).<br>The J1 module cannot be run or tested before this step: there is no preload without Q01. | GEO, `j1_v4` §2/§3, D54 Z8 | • Spring retention: one 0.2 mm crush rib per pocket (springs press in and stay), or Ø2 locating pins on the pusher.<br>• **Mandatory dry run** with the cure rod as a temporary clamp, without epoxy. Test J1 (belts, homing, stops) in this state, then take it apart and bond.<br>• Slow epoxy (≥ 60 min pot life).<br>• If module 2 allows it, bond Q01 **before** the L1 spars go into Q01. Q01 alone is light and the jig is simple.<br>T2 removes the spring load from this step entirely. | +0.5 h for the dry run; avoids a failed bond (6–10 h) |
| **B-5** | **Major** | **The cure clamp has no bearing face under the pulley.**<br>The shopping list gives 4 × M8 DIN 9021 washers (Ø24). The tube bore is Ø32, and the pulley's bottom face is an annulus at r ≥ 17.5. A Ø24 washer under the bottom nut slides into the tube and bears on nothing, so the clamp force goes nowhere.<br>At the top, the "printed Ø30 pressure disc" only works if the Q01 top opening is < Ø30, but the bundle leaves through Q01's top.<br>P18 (bundle tie ring, Z 27–31 under the pulley) sits where the bottom nut and disc go. | `shopping_list.md` v4.1 (M8 row); `j1_v4` §3 Cure; `build_parts.py` Z18 | CAD:<br>• printed **bottom pressure disc Ø ≥ 45** bearing on the tube end and the pulley face;<br>• top disc sized to the Q01 opening + 5 mm;<br>• P18 screwed (removable) and fitted after the cure. Check [5] must include the rod and the discs.<br>Shopping list: the discs are printed, so only standard M8 washers are needed. | Avoids a failed bond |
| **B-6** | **Major** | **Belt tension by pluck needs hands and a phone at belt spans that cannot be reached.**<br>The J1 spans run under the plate at Z 18–56, near the base centre (block at ≈ (−25, −70)). The walls are at x ±115 / y −190, with no access opening. The base is clamped to the table (floor closed). J1 + L1 are captive in the plate (B-22). Plucking needs the plate lifted, and with it the whole arm.<br>Pluck accuracy also rests on an unsourced belt mass per metre (`MASS belt6_per_m` × w/6): fibreglass, aramid and steel-cord clones differ by 15–30 %, so T is ±15–30 %. That is worse than the ±10 % assumed in T0 (C8).<br>The springs already define the force. Set by spring length, the stage-2 T0 = (F_s2 + F_s1)/(2 cos α₂):<br>• with unmeasured springs: ±11 % (stage 2) and **±22 %** (stage 1);<br>• with each spring checked once on a kitchen scale at its target length: ≈ ±3 %. | `build_parts.py` (shell, no window); `j1_v4.tensioner`; my calc | **Set tension by spring length:**<br>• each tensioner spring is pressed to its target length on a kitchen scale in a printed length-stop cup; the builder notes the grams and the manual gives the length correction;<br>• a printed feeler fork per belt, engraved with its target length, slips between the spring seats; the spring sits at the jack screw above the plate, where it is visible.<br>Pluck stays as an optional check. CAD: the spring and seats are visible and caliper-reachable from above with L1 on. | −1 h per setting; avoids lifting the arm (−1–2 h) |
| **B-7** | **Major** | **The preload springs pass only with the exact assumed spring.** Marketplace "0.8 × 7 × 20" is mostly stainless 304, with unground closed ends, L0 ±1 mm and no coil count stated. J1, 8 springs, net = F_min − 24 friction − 20.6 weight − 20 push:<br>• music wire, n 7, L0 ±0.4: net **31 N**, τ 1030 / 1100 (design);<br>• stainless (G 70 GPa, Rm ≈ 1900): net **17 N**, τ 884 / 950;<br>• stainless, L0 ±1: net **9 N**;<br>• music wire, n 6: net 47 N but **τ 1201 > 1100** (the spring takes a set);<br>• music wire, n 5: τ 1442;<br>• music wire, n 9: net **10 N**.<br>Unground ends: about half a turn of contact on a narrow edge gives ≈ 2–3× the computed 4.0 MPa end pressure on PETG, which is over B1.<br>The kitchen-scale check "2040 g ± 20 %" at the 12.0 mm working length (calipers' depth rod) is fiddly. It also cannot tell L0 from rate errors and does not catch the coil count. | `params.SPRING`; `j1_v4` §2; my `chk.py` | • **10 pockets** at r 24 (pitch 15 mm vs pocket 7.6). With stainless and L0 ±1: F_min 92 → net 27 N ✓; τ per spring is unchanged (938 / 950).<br>• Acceptance by **caliper and count**: wire 0.75–0.85, OD 6.8–7.2, L0 19.5–20.5, **9 total / 7 active coils**; reject anything else. That takes 2 min instead of the scale jig.<br>• Spring seats: a Ø7.2 × 1 mm counterbore in the pusher and the pocket ceiling, plus a printed or steel washer if the ends are not ground.<br>• Name a source that sells to private buyers with tolerances (EU: Gutekunst-type catalogue springs; US: Lee/Century Spring web shops). Unverified. | −0.3 h; avoids a weak preload with no symptom |
| **B-8** | **Major** | **6807 crush-rib seat (r 2 × 18): the coupon does not test it, the rib pressure passes only at nominal, and the press force is not computed.**<br>(a) `build_fit_coupon.py:90` uses `P.RIB.r` (1.0), not `rib_r("6807")` (2.0). Even when regenerated (D55), A4–A6 print r 1 ribs.<br>(b) The rib pressure uses crush = interf/4 at the nominal 0.20. At the printed low end 0.12 (`print_tolerances`: 0.12–0.28): contact 0.69 mm → **6.2 MPa > 5** (B1).<br>(c) Press-in force (estimate; mean contact pressure 25–50 MPa, μ 0.25): r 2 × 18 at 0.20 → **1.0–2.0 kN**, at 0.28 → 1.2–2.4 kN. A thumb gives ≤ 0.2 kN, so a vise or an M8-rod press with a spanner (≈ 3 N·m) is needed. The force must go into the outer ring only (printed press disc), otherwise the 2RS seal or the balls are damaged. Radial compression of the thin outer ring: ≈ 10 µm on the raceway diameter (smooth-spin check).<br>(d) The "seat creep coupon, 100 N radial for a week, then check the ring offset" puts **7 days on the critical path**. Its readout (an offset of tens of µm) is below what calipers resolve (D7). | `hardware/test_print/build_fit_coupon.py:86–94`; `j1_v4` §1; `params.RIB` | • Fix the coupon to `rib_r()` and generate **r 1.5 and r 2** variants.<br>• Compute the press force in `print_tolerances.py` and print a **press kit**: M8 rod, two printed discs that bear on the outer ring only, a spanner. The manual step becomes "draw it in with the nut".<br>• Rib check at the low printed corner: raise n to 24 or r to 2.5, or argue the 6.2 MPa as a short-term peak.<br>• Replace the week-long creep coupon with a functional test that runs in parallel with the build (hang 10 kg on a seated coupon ring; after 7 days it must not rock or spin loose), or drop it on the B1 margin. | Avoids a stuck bearing or a crushed seal (reprint 6 h); −7 days of waiting |
| **B-9** | **Major** | **The fit coupon is still the v3 coupon.**<br>It needs parts that are on hold: the measuring sheet asks for Ø3/Ø4 dowels with 2.9/3.9 drills, disc springs and M6S inserts (E7–E11, E14). B1–B3 are printed Ø35 journals, which v4.1 does not have.<br>It misses every v4.1 fit:<br>• `bond_35` bore with bond ribs on the **real tube** (Q01, pulley);<br>• Ø7.6 spring pockets with a coil spring (drop-in and retention, B-4);<br>• `seat_6807_slide` (0.02–0.15 window: a drop-in by hand that does not rock);<br>• r 2 ribs (B-8);<br>• M3 inserts for the MGN9 rail screws;<br>• pusher bore;<br>• a **large-pulley shrink test**: the 30T G1–G3 test the groove growth, not `GT2_SCALE`. A 0.1 % scale error on the 120T is 0.24 mm of circumference, ≈ 0.15 mm over the 224° wrap: teeth ride at the wrap ends.<br>It also prints one specimen per variant, so it measures bias but **not scatter**, while every window check uses ±0.08. | `hardware/test_print/specimens.csv`, the builder's measuring sheet | • Regenerate the coupon for v4.1 only: drop A1/A3, B1–B3, E7–E11 and E14.<br>• Add the fits listed, and a 5 mm-tall 120T ring segment (wrap a belt, look for riding).<br>• Print the critical specimens (rib seat, slide bore, bond bore) **×3** to estimate scatter.<br>• The coupon sheet lists only parts the builder buys anyway (one 6807, the tube offcut, one spring, one belt). | −1–2 h of measuring; avoids ordering parts that are not used |
| **B-10** | Minor | **`seat_6807_slide` window 0.13 < printed scatter band 0.16 (E11).** Even after bias tuning (target 0.085), the clearance prints 0.005–0.165, so roughly 5–10 % of J2 rotors land outside. A tight bore can be sanded. A loose one (> 0.15) can only be reprinted (the J2 rotor is a large part, 4–6 h). | `params.FIT`, `PRINT.hole_scatter` | Accept ≤ 0.18 in the J2 tilt budget: 0.09/30 = 3.0 mrad instead of 2.5 → 16.6 ≤ 16.7 (thin). Or take the rock test as the criterion and state that a "loose but not rocking" bore is kept. | Avoids a 4–6 h reprint |
| **B-11** | Minor | **The tilt convention differs between the joints.** J1 uses the full diametral clearance / s (50/35 → 1.4 mrad); J2 uses half (0.15/2/30 → 2.5 mrad). For a pose-dependent shift (load direction swinging) the full c/s is the right peak-to-peak value; J2 is then 5.0 mrad and the J2-vs-J1 sum is 18.6 > 16.7. | `j1_v4` §4, `j2_v4` §6 | Use one convention and re-check the 16.7 limit, or re-derive the limit from the 10 mm touch-down buffer (B-1 T1 needs this anyway). | — |
| **B-12** | **Major** | **Homing commissioning says "home 10 times, the index must not change (else move the switch)".** The index window is 0.4° at J1 (4 full steps / 18:1), so the switch must move by a fraction of a mm by hand, by trial and error, with no measure of which way. | `j1_v4` §5, D54 | Firmware **endstop phase**: over 10 homings, record MSCNT at the switch trigger, choose the electrical index farthest from the trigger scatter, and store the choice. The builder only checks a "phase OK" message. This is the standard printer-firmware method. | −0.5–2 h |
| **B-13** | Minor | **"Stall J1 once on a pad at run current to look for a jumped tooth."** The script itself says 135 N effective against a 66 N allowable makes teeth jump. The test deliberately damages the belt to confirm a known result. | `j1_v4` §5 | Drop it. Check the stops at homing current only (40 N, computed OK). | −0.2 h, protects the belt |
| **B-14** | Minor | **MGN9C: 60 mm is not a stock length** (stock is 100–500 mm; custom only from some sellers). "Z0" is rarely stated for clones, which can have 10–30 µm of play: 6.9 mrad/mm × 0.02 mm → **≈ 0.08 + 0.04 mm p-p at the tip**, against the 0.05 mm calibration margin. Clone carriages lose their balls if slid off the rail without the plastic retainer, a classic beginner mistake (≈ 1 h lost or a dead carriage). | `shopping_list.md`; `params.MGN9C`; web check | • CAD: accept **100 mm** rails (stock); builders do not cut hardened rail.<br>• Manual: never take the carriage off the rail; screw rail + carriage on as one unit.<br>• Acceptance: no felt play when the carriage is twisted by hand.<br>• Add 0.02 mm slide play to the calibration truth model, or B-15. | −0.5 h; avoids a dead carriage |
| **B-15** | Note | **A firmware rule removes every hysteresis term at once:** the final approach to each pick or place point always comes from the same direction (small overshoot and return, a few ms). This covers rail play, upper-ring wander (P4) and belt hysteresis, and restores calibration margin that the rails and the clone parts eat. | — | Add it as a firmware requirement in D54 and to `calib_sim`. | — |
| **B-16** | Minor | **Belt widths 9 mm are a niche on marketplaces.** Closed GT2 loops are mostly 6 and 10 mm. 9 mm × 240 exists only as industrial Gates 240-2MGT-09 (≈ 10–20 €) or from specialists. A "9 mm" 20T pulley is usually sold as "for 10 mm belt". The 852 mm × 9 is unverified. | web check; D54 | Make the 90T, 20T (stage 1) and 100T/30T (J2 stage 2) bands accept **9 or 10 mm** (band 11.5 mm + flanges). Keep the 9 mm allowable in the checks. The order spec becomes "GT2 closed, 9 or 10 mm wide". | Avoids a 2-week shipping wait |
| **B-17** | Minor | **Two compound grades and a budget of 10 € for both.** Loctite 641 + 290 are ≈ 25–35 € (unverified). 290 is a wicking threadlocker: wicked next to a 2RS seal, it can creep under the lip into the balls. | `shopping_list.md`, BOM | Use **one** gap-filling retaining grade (638/660 class, ≤ 0.25 mm; it also serves B-1 T1/T2), brushed on the tube band before the ring goes on, then wiped. Drop the wicking grade (J2 upper ring: compound on the band before sliding the ring on, cap within the open time, N1 unchanged). | −1 item, less confusion |
| **B-18** | Minor | **Stale or contradictory docs that make a builder order or do the wrong thing:**<br>• `results/print_tolerances.md` committed with "12 ribs"; a re-run writes 18;<br>• BOM: "≈ 260 € … Inside the 250 € budget, ≈ −10 € headroom" (contradictory); "Buck converter 12 → 5 V" vs 24 V; heat-set "M6 short … J1/J2 set screws" (v3);<br>• shopping list: four superseded v3 sections still mixed in, with order boxes; `module1_order.md` is v3;<br>• the measuring sheet asks for dowels, drills and disc springs (B-9). | files listed | One **generated** v4.1 order list (from the BOM generator) and one coupon sheet. Move v3 to an archive folder. Re-run and commit `print_tolerances`. | −1–2 h, no wrong orders |
| **B-19** | Minor | **15 mm Shore 70 rubber sheet** is a niche item, often sold only in large or expensive cuts (unverified). The J1 pad also needs a square-cut 9 × 7.5 × 15 block. A stack of 3 mm Shore 70 (the J2 sheet) gives S = 0.68 per layer → E_c ×1.50 → k ≈ 37 N/mm, just above the 23–36 range checked in `j1_v3` §7. | `params.PAD`, `j1_v4` §5 | Allow the 5 × 3 mm stack (one sheet for both joints) and re-run §5 and the `j1_v3` §7 impact at 37 N/mm, or use 4 layers with a deeper recess. | −1 item |
| **B-20** | Note | **The belts are captured.** The J1 310 loop encircles the axial bundle (and P18). The J2 852 loop encircles the J2 tube and bundle, and can only be fitted before the L2 spars close it off, or passed over L2 and the head. A belt swap means disconnecting the bundle. | geometry `build_j1_base_v4`, `j2_v4` §0 | CAD check [5]: belt insertion paths (the 310 loop over the 90T and under the 120T before P18; the 852 placement order). Connectors for the bundle at the base end. | — |
| **B-21** | Minor | **Twist-bundle lay is fiddly.** 12 loose wires laid round the hose with ½ turn of pre-lay, each 1 mm longer than the hose between the ties, the ties set at mid-range. | `cable_v11` | Printed lay comb (12 slots) that clips on the hose at both ties, with marks for ½ turn; ties are printed saddles with a mid-range mark on the base. | −0.3–0.5 h |
| **B-22** | **Major** | **J1 + L1 are captive in the top plate, and the plate is the only access to the drive deck.** The housing flange (r 45) sits above the plate and the 120T (Ø ≈ 77) below it. The housing screws are reachable only "before Q01 is glued" (CAD check [4]). After the bond, motor, belts, rails and switch can be reached only by lifting the plate with the arm (≈ 2 kg, 600 mm long) and the wiring. | `build_parts.py` [4], [5] | Add a **removable floor or side hatch** in the shell under the drive deck (screws from the side, reachable with the base clamped), or make the shell's front wall a removable panel. This also gives the pluck/scale access (B-6) and maintenance access under B-3 rules. | −1–2 h per service |
| **B-23** | Note | **J1 cannot be tested before L1.** Q01 is the preload reaction, and Q01 is the L1 hub (module 2). A builder finishes module 1 without knowing whether J1 works. | `j1_v4` §2 | The dry run of B-4, or T2 (preload in a housing cap). | — |
| **B-24** | Minor | **The serial cure chain is not planned.** In order: 120T on the tube (24 h) → L1 spars and J2 tube in the fixture (24 h) → J1 lower compound + Q01 (24 h) → J2 rings + cap (compound 24 h) → L2 spars (24 h, if not in parallel). That is **≥ 4 evenings bound by cure**. | `j1_v4` §3, `j2_v4` §2–3 | A manual "glue calendar": evening 1 bonds everything without alignment needs (pulley, L1 spars, L2 spars) in parallel; then fixture day; then joints. | Keeps it within a week |

## Re-derived key numbers

| Item | Script | Reviewer | Status |
|---|---|---|---|
| Spring rate | 2.50 N/mm | 81 500·0.8⁴/(8·6.2³·7) = 2.501 | ✅ |
| J1 F_min / F_max (8 springs) | 95 / 227 N | 20·0.85·(19.6 − 13.85 − 0.14) = 95.4; 20·1.15·(20.4 − 10.55) = 226.6 | ✅ |
| Upper-ring friction | 24 N | (4.33/0.035 + 72·17.5/35)·0.15 = (124 + 36)·0.15 = 24 | ✅ |
| Net lower preload | 31 N | 95 − 24 − 20.6 − 20 = 30.6 | ✅ |
| τ at F_max | 1030 MPa | 28.3 N × 36.4 MPa/N | ✅ |
| Same, stainless 304 / + L0 ±1 | — | net 17 / 9 N | ❌ B-7 |
| Same, n 6 / n 9 (music wire) | — | τ 1201 > 1100 / net 10 N | ❌ B-7 |
| 10 springs, stainless, L0 ±1 | — | F_min 92 → net 27 N, τ 938 / 950 | ✅ proposal |
| Rib pressure nominal / low corner | 4.8 MPa | 30 N/(0.89·7) = 4.8; at interf 0.12: 30/(0.69·7) = **6.2** | ⚠️ B-8 |
| Rib press-in force r 2 × 18 | not computed | 1.0–2.0 kN (estimate, 25–50 MPa mean contact, μ 0.25) | ❌ B-8 |
| Pusher eversion (6 mm) | 3.2 MPa | m = 227/(2π·24)·5.7 = 8.6 N·mm/mm; σ = 8.6·22.9·3/183.6 = 3.2 | ✅ |
| Tensioner by spring length, unmeasured springs | — | stage 2 ±11 %, stage 1 ±22 % (k ±15 %, L0 ±0.5) | B-6 |
| Pusher bore gap to the tube | — | 17.8 − 17.5 = **0.3 mm**, 2 mm below the socket mouth | ❌ B-3 |
| Washer vs tube bore | — | DIN 9021 M8 Ø24 < bore Ø32 | ❌ B-5 |
| Slide window vs scatter | 0.02–0.15 | 0.13 < 2 × 0.08 | ⚠️ B-10 |
| Tight sides (+10 %) | J1 65.3 / 65.6, J2 38.9 / 39.3 N | reproduced; margins 0.3 / 0.4 N | ⚠️ (soft limit, see Q3) |

## Sourcing table (bought parts of v4.1)

| Part | Spec in the design | Where a hobbyist gets it (EU / US) | Risk | Substitute / design change |
|---|---|---|---|---|
| Al tube Ø35 × 1.5 | drawn, OD −0.05/0, cut 106.5 / 65 | no source with that tolerance found (EU metal shops: 35 × 1.5 exists, tolerance unstated; DIY: 35 × 2, 35.5 × 2.4); US: metric rare | **High** | B-1: OD 34.75–35.00 accepted; compound ≤ 0.25 on all bonded rings; T2 removes the floating ring from the tube. US 1-3/8" drawn 6061 (T2). Cut service: metal shops cut to length ±0.5 (OK in the stack) |
| Preload springs | music wire 0.8 × 7 × 20, ground ends, n 7 | marketplaces: mostly stainless 304, unground, n unstated; spring makers' web shops sell exact catalogue springs (unverified) | **High** | B-7: 10 pockets, caliper + coil-count acceptance, counterbored seats + washer for unground ends |
| Tensioner springs | music wire 1.0 × 8 × 25, ground | as above | Medium | With spring-length setting (B-6) the actual rate is measured on the kitchen scale, so stainless or unground springs are fine |
| 6807-2RS (61807) | 35 × 47 × 7 | very common (bicycle bottom-bracket / hub size): Amazon, AliExpress, bearing shops | Low | Clone bore tolerance unknown: covered by the functional slide test + compound |
| MGN9C Z0 + 60 mm rail | 4 sets | AliExpress, Amazon, eBay in 100–500 mm; 60 mm only custom; "Z0" seldom stated | Medium | B-14: 100 mm stock rail, no-play hand test, never remove the carriage |
| GT2 15 mm closed 310 (155T) | J1 stage 2 | listed in 15 mm 50T–175T ranges (web), AliExpress (unverified) | Low–Med | 120T / 30T printed (no common bought 120T-15) |
| GT2 9 mm closed 240 | J1 stage 1 | Gates 240-2MGT-09 (industrial), specialist 3D-printer shops; marketplaces mostly 6 / 10 mm | Medium | B-16: bands for 9 or 10 mm |
| GT2 9 mm closed 852 | J2 stage 2 | unverified | Medium | B-16 |
| GT2 6 mm closed 202 | J2 stage 1 | common lengths are 200 / 202 (unverified) | Low | — |
| 20T for 9 mm belt, Ø5 bore | J1 motor | sold as "20T for 10 mm belt, 5 mm bore" (common) | Low | Same |
| 120T, 100T, 90T, 72T, 30T | printed | — | — | 120T shrink test on the coupon (B-9) |
| Retaining compound | 641-class + 290-class | Amazon / hardware stores (Loctite, Permatex 609 in US); ≈ 12–20 € each | Low (cost ×3) | B-17: one 638/660-class gap filler |
| Shore 70 rubber 15 mm | J1 pads | rubber shops (sheet by size; unverified prices) | Medium | B-19: 5 × 3 mm stack |
| Shore 70 rubber 3 mm | J2 pads | common (NBR/EPDM sheet) | Low | — |
| M8 rod, wing nuts, washers | cure clamp | hardware store | Low | B-5: printed discs, not DIN 9021 |
| Structural epoxy 30–60 min | bonds | hardware store | Low | ≥ 60 min pot life for Q01 (B-4) |
| Bearing grease | upper J1 ring | hardware / bike shop | Low | — |
| Ø2 × 12 pins | pad cores | assortments | Low | — |

## Step-by-step assembly walk-through (J1, then J2), as an inexperienced builder would do it

Risk flags: **[I]** irreversible, **[S]** silent failure (no symptom at assembly), **[F]** fiddly or slow, **[T]** tool question.

**Module 1 — base and J1**
1. Print and measure the coupon, set `DELTA`/`RIB`, regenerate. **[F]** Today this needs on-hold parts (B-9), and r 2 ribs are not on it (B-8).
2. Print the base parts (about 1.2 kg, 15–25 h; not counted as builder time).
3. Heat-set inserts in plate, shell, housing and stop block: about 20 inserts, ≈ 1 h.
4. MGN9 rails + carriages under the plate (M3 into inserts). **[S/F]** A carriage slid off the rail loses its balls (B-14).
5. Intermediate block (608 pair, M8 axle, 90T/30T), motor hanger + motor + 20T (set screw + threadlocker). ≈ 1 h.
6. Press both 6807 outer rings into the housing: lower from below, upper from above, each against the web. **[T]** About 1–2 kN: vise or M8-rod press with outer-ring discs (B-8). Grease the **upper ring's bore** now (B-2).
7. Housing into the plate from the top, 3 × M4 (brass sleeves). This is the last time these screws can be reached (B-22).
8. Bond the 120T on the tube, flush on a flat surface (bond ribs). **[I]** 24 h cure (B-24).
9. Stop block P16, pads, home switch, cam. ≈ 0.5 h. **[F]** Cutting the 15 mm rubber pads (B-19).
10. Loop the 310 belt round the 120T **before** the tube goes in and before P18. **[I]** Otherwise the belt is captive (B-20).
11. Degrease the tube; compound on the lower band; push the tube up through both rings in one stroke. **[I][S]** Grease or compound mix-up (B-2). If the tube is tight: it is oversize, so stop (B-1). The compound reaches handling strength in ≈ 1 h and full cure in 24 h (on Al: slower, check the datasheet).
12. Pusher on the upper inner ring; 8 springs in the Q01 pockets; **dry run** with the cure rod, wing nut and printed discs; test J1 (belts, homing, stops) (B-4, B-23).
13. Epoxy on the upper 15 mm of the tube; Q01 down onto the index jig; rod in a straw; discs; wing nut by hand. **[I][S][F]** Epoxy drips onto the pusher (B-3); springs fall out (B-4); the bottom washer bears on nothing (B-5); a spanner crushes Q01 (P10, OK in the manual). 24 h cure.
14. Fit P18; thread the bundle (12 wires + hose) with the lay comb; ties at mid-range. **[F]** ≈ 1 h (B-21).
15. Tension the belts: stage 1, then stage 2, re-check stage 1. **[F]** As specified (pluck) it needs the plate lifted with the arm (B-6, B-22). By spring length it takes 15 min from above.
16. Commissioning: home 10 times (endstop phase, B-12); no deliberate stall (B-13).

**Module 2 — J2 elbow (on the robot)**
1. Bond the spars (L1, L2) and the J2 tube in the L1 floor socket with the parallelism fixture (flat bar paper test). **[I]** 24 h; the fixture references Q01, so do it before step 13 of module 1 or with a Q01 mandrel.
2. Lower 6807 into the J2 rotor from above, through the slide bore, onto the 1.5 mm lip. **[T]** 1–2 kN with the rib press (B-8). The press must bear on the outer ring only; the lip sees ≈ 12 MPa briefly (OK).
3. Check the upper slide bore by hand: the 6807 drops in and does not rock (B-10).
4. Compound on the tube's lower band; rotor + bearing down over the tube onto the boss. **[I]**
5. Spacer; compound on the upper band; upper 6807 slides down; collar; pusher + 6 springs + cap (3 × M3) within the open time (N1). **[I][F]** Same spring-retention need as J1 (B-4).
6. Stage-2 belt (852): it must be on the rotor band before anything closes the loop (B-20); sled, M2, springs; tension by spring length.
7. Stops: pads on the posts; homing at 20 %; endstop phase.
8. Calibration: board pitch over 18 spaces (steel rule, 10 min), 16-point jog with the pointer (realistically 30–45 min with a first-time UI; the "10 min" in `j2_v4` §6 is optimistic), trays jogged separately; repeat-jog test. This is acceptable as a one-time step.

**What cannot be done today:** the cure clamp under the pulley (B-5), greasing the upper band after insertion (B-2), and plucking the J1 belts with the plate on (B-6). I found no captured nut or blocked screw in the v4 CAD. The housing and stop-block screws are free "before Q01 is glued", as CAD check [4] states.

## Answers to the brief

**Q1 Will it work after assembly?** Only if B-2 to B-5 are fixed. Each can produce a joint that turns smoothly at commissioning and has lost its preload or its ring fit. That is the worst case under D55, because the repair is the irreversible Q01 bond.

**Q2 Sourcing.** The tube (B-1) and the preload springs (B-7) are the two parts a broad audience cannot get in the stated spec. The MGN9 rail length, the 9 mm belts, the 15 mm rubber and the two compound grades are easy to fix (B-14, B-16, B-17, B-19). See the table.

**Q3 Tolerance to real-world variation.** These checks pass only with the assumed values:
- the rib pressure (nominal interference);
- the J1 net preload (music wire, L0 ±0.4, n = 7);
- the J2 slide window (scatter ±0.08);
- the tight sides (0.3 / 0.4 N margin at +10 %; acceptable only as a soft "recommended working tension");
- the calibration margin (0.70 / 0.75 without clone rail play, B-14/B-15);
- the J2 parallelism budget (16.1 / 16.7, B-11).

A worse printer (scatter ±0.12) breaks the slide window and the rib low corner. The coupon must therefore measure **scatter (×3 specimens)**, not only bias, and must test every v4.1 fit with the real bought part (B-9).

**Q4 Time budget** (estimate, prints and waiting excluded):

| Block | As specified | With the recommendations |
|---|---|---|
| Coupon measure and tune | 2–3 h | 1.5 h |
| Module 1 mechanics (inserts, rails, block, hanger, bearings, pulley bond, stops, switch) | 5–6 h | 4.5–5 h |
| J1 rotor + Q01 bond | 1.5 h (+ high rework risk 6–10 h) | 2 h incl. dry run (T2: 1.5 h, low risk) |
| Bundle | 1 h | 0.7 h |
| Belt tensioning | 1–3 h (plate lift, pluck app) | 0.3 h |
| Commissioning (homing, stops) | 1–2 h (switch moving) | 0.3 h |
| **Module 1 total** | **≈ 12–16 h** | **≈ 9–10 h** |
| J2 elbow (fixture bonds, rotor, bearings, cap, sled, belts, stops) | 6–8 h | 5–6 h |
| Calibration | 1 h | 1 h |

The calibration steps are acceptable: 18-space pitch, 16 points, repeat-jog test. Pluck setting and "move the switch" are too fiddly (B-6, B-12). The kitchen-scale preload-spring check is fiddly and does not catch the coil count (B-7).

**Q5 Remaining engineering errors in the latest changes:**
- MGN9 rails: clone play is not in the truth model, and 60 mm is not a stock length (B-14).
- 8 springs: substitution sensitivity (B-7).
- Lower ring compound: grease contamination (B-2).
- 6 mm pushers: OK by calculation, but the 0.3 mm bore gap is an epoxy trap (B-3).
- Setting tolerance: pluck accuracy rests on the unsourced belt mass (B-6).
- Index homing: right, but the commissioning step is not doable (B-12).
- Calibration model: B-14/B-15.
- r 2 ribs: not on the coupon, low-corner pressure 6.2 MPa, press force 1–2 kN (B-8).
- Tilt convention (B-11).

## CAD-gate checklist for J1 v4.1 (each check must be able to fail, E18)

1. **Single source:** every Z and diameter from `j1_v4.GEO` / `params` (E4); the stack terms from `j1_v4.stack_terms` re-measured on the solids (housing web, pulley bottom → hub top, Q01 socket bottom → pocket ceiling, pusher), with a FAIL if any differs by > 0.01.
2. **Seats:** lower and upper (or lip, under T2) crush-rib seats with `rib_r("6807")`, n 18; the outer ring touches only the rib tips, measured in a slice (E7); lead-in chamfer; the rib tip circle in the slice equals `rib_tip`.
3. **Web contact:** each outer ring face touches the web: gap ≤ 0.05 by a section, and the web face exists (E18). The web ID clears the inner ring and seal (land_o + 0.6 radial).
4. **Pusher:** foot only on the inner-ring face (r 17.8–18.8 inside land_i), bore ≥ Ø37.5 (B-3); gap to the housing top ≥ 1.5 at the worst stack; gap to Q01 open at W_lo (0.55).
5. **Spring pockets:** n per `params` (10 if B-7 is taken); Ø7.6 with a retention rib; Ø7.2 seat counterbores; wall to the Q01 socket ≥ 2 mm (A3); pockets clear of the glue trap.
6. **Q01 socket:** bond ribs from `bond_ribs`, glue trap groove + drip lip at the mouth, socket-bottom rim stopping epoxy from reaching the bore, a top opening that passes the bundle and seats the top pressure disc (B-5).
7. **Pulley 120T:** teeth with `GT2_SCALE` in the profile (E8); bond ribs; flush bottom face that carries the printed Ø ≥ 45 pressure disc; hub OD 37.6 with ≥ 0.5 mm radial margin to land_i (Z15); hub face contact to the lower inner ring gap ≤ 0.05.
8. **Cure clamp modelled:** M8 rod, both printed discs, wing nut. P18 removable; no interference between the clamp and P18, the stop block or the shell floor (B-5).
9. **Tensioners:** MGN9C + **100 mm** rail per slide at its real envelope; carriage centre Z 66; block axle clamped in the carriage block; spring + seats visible and caliper/feeler-reachable from above with L1 on (B-6); jack screws with a hex-key path (E14); slide travel covers ±belt tolerance + 2 mm to slip the belt over a flange.
10. **Belt insertion paths:** the 310 loop over the 90T and under the 120T before P18 and the tube; the 240 loop over the motor 20T and the 90T (B-20).
11. **Insertion paths (E1):** lower and upper bearing into the housing along the press direction with the press discs; tube up through both rings; housing through the plate hole (r 29.5 vs body 29); Q01 down.
12. **Tool paths:** housing and stop-block screws free before Q01 (already in [4]); rail screws reachable; a vise or press disc can sit on the housing faces.
13. **Access:** a hatch or removable panel gives hand access to motor, belts, rails and switch with the base clamped (B-22); a FAIL if the only access is lifting the plate.
14. **Sweep (E3, E9):** arm, Q01 and the index jig clear base, clamps and tray to J1 −68° / +178°; dog vs pads and block measured on the extracted dog solid at the stop + pad deflection.
15. **Poka-yoke (E13):** housing bolt pattern asymmetric (25/145/250° already); Q01 index jig fits one way; the pulley dog angle is marked against the Q01 index.
16. **Holes in material (E15)** for every insert: plate, housing, rails, stop block, cap (T2).
17. **Inserts (E2, B6):** length ≤ wall − 1; rail-screw inserts get a pull-out check (hanger moment 1.58 N·m → ≈ 40 N per screw → 0.56 MPa knurl shear, sustained, along Z); brass sleeves stand on the inserts.
18. **Bundle:** Ø32 bore clear; R ≥ 18 bends; never in a belt Z band (Y2); tie saddles Ø6.
19. **Print size and orientation:** every part ≤ 240 × 240 × 240; the seat axis vertical (holes in XY); no support under a seat or preload face (B14).
20. **Export:** STEP + STL, `.FCStd` saved and committed; `check_report.txt` lists every check above with a value and limit.

## Lessons-learned compliance (only items with a finding)

- **A6:** met by the rails; clone play is not budgeted (B-14).
- **B1:** violated at the rib low corner (B-8) and probably at unground spring ends (B-7).
- **B9/B12:** at risk from epoxy bridging (B-3), which forms a parallel path by accident.
- **B10:** the corners use the design spring only, not the spring a builder can buy (B-7).
- **C6/H2:** the pluck μ is unsourced (B-6); the tube tolerance is unsourced (B-1).
- **D7/E10:** the creep coupon readout cannot be measured with calipers (B-8d).
- **E1:** missing insertion paths for belts and for the cure clamp (B-5, B-20).
- **E11:** violated by the J2 slide window (B-10).
- **F4:** stale docs and results (B-18).
- **F5:** do not print or order the tube and springs before B-1 to B-9.
- **H4:** bought precision that is not buyable (B-1) fails the rule's intent.
- **D47/D49:** the pluck access, the switch moving and the press force (needs a vise) violate "no fiddly work" (B-6, B-12, B-8).

## Author response

Answered with **v4.2 (D56)**. Numbers are from `analysis/results/j1_v4.json` and `j2_v4.json` (both ALL CHECKS OK). The baseline diff is in the commit message.

The main decision differs from the recommended T2. T2 would float the upper OUTER ring of J1, but at J1 that ring carries the circumferential load (gravity turns with the rotor), which lesson B17 forbids. A floating outer ring would shift with J1 angle, and the calibration cannot absorb that. v4.2 therefore keeps the point-loaded **upper inner ring** as the floating ring and takes away the two things that made that a problem:
- the precise tube, replaced by a printed rotor band that is sanded to fit;
- the spring load on Q01, now carried by a nut on the rotor.

| ID | Status | What changed |
|---|---|---|
| B-1 | Closed (calc) | **No precision tube.** Any Al tube 25 × 2 (accepted OD 24.6–25.4) is glued with a gap into the printed J1 rotor (120T pulley + bearing bands + M34 collar, one print), into Q01 and into the J2 inner sleeve. The glue gap is ≤ 0.65 mm radial. The order spec is "Al tube 25 × 2, any alloy, cut 106.5 / 65". Tube top stays at Z 139, so L1 and J2 do not move (`j1_v4` §0, D56). |
| B-2 | Closed (calc) | No grease and no glue on the tube. The upper ring's grease goes into its bore before it is glued into the housing. The rotor's clean upper band passes the lower ring first, and the glued lower band enters the lower ring only in the last 7 mm (`j1_v4` §3, order steps 1–8). |
| B-3 | Closed (calc), open (CAD) | Q01 carries no springs. A drip from its socket lands on the nut, which is part of the rotor. No stationary part is within drip reach. CAD: glue trap groove and drip lip (gate list). |
| B-4 | Closed (calc) | The springs stand in up-facing pusher pockets and are compressed by the collar nut (flush, ≤ 1.8 N·m by hand or with the printed spanner), so nothing has to be aligned within the epoxy pot life. J1 is tested before Q01 is glued (order step 7). Q01 rests by gravity on 3 jig pads. |
| B-5 | Closed | No cure clamp: no M8 rod, no washers, no wing nut. |
| B-6 | Closed (calc), open (CAD) | Tension is set by spring length: each spring is weighed once at its target length, and a feeler fork serves each belt. The error is ±6.7 % on both stages (≤ 10 %, new check `tension setting`, mutation `SCALE_TOL = 0.08` must fail it). Unweighed springs would give ±25 / ±25 %, so weighing is required. CAD: spring seats at the jack screws above the plate, reachable with L1 on (gate list). |
| B-7 | Closed (calc) | **10 springs at J1.** The stainless substitute with L0 ±1 leaves 29 N, the design spring 59 N (new check `preload substitute`; mutation: 8 springs must fail it, giving 9 N). Acceptance by caliper and coil count (9 total / 7 active). Unground ends sit in Ø7.2 × 1 counterbores. |
| B-8 | Closed (calc) | No crush ribs and no press at J1, and none on the J2 lower seat: all outer rings are glued in bond-rib bores. The stationary belt load now spreads over the whole glued ring: 0.71 MPa (check `seat pressure`). The week-long creep coupon is dropped. |
| B-9 | Closed (CAD) | Fit coupon v4.2 built 2026-11-26 (`hardware/test_print/build_fit_coupon.py`, ALL CHECKS PASS, every bore/band measured back from the solid): A1–A3 6807 OD bond-rib bores, B1–B3 6807 OD sand-to-fit bores, C1–C3 Ø35 sand-to-fit bands, D1–D3 Ø35 bond-rib bands (all ×3 for scatter); T M34×2 stub + N1–N3 nuts (clearance 0.2/0.4/0.6 → `params.THREAD.c_nut`), P pusher bore + 3 coil-spring pockets, R 120T ring (GT2_SCALE), E1–E3 bond_25 bores (×3), G1–G3 30T, S1/S2 spar sockets, I M3 inserts ×3 + M4 insert, bolts, sleeve. v3 specimens dropped; the sheet (the builder's measuring sheet, generated from `specimens.csv`) needs only parts from the module 1 order. |
| B-10 | Closed (calc) | The J2 upper bore is sanded to fit (prints undersize; drop-in without rock 0.01–0.06), so the printed scatter no longer matters (`seat_6807_sand`). |
| B-11 | Closed (calc) | One convention for both joints: full diametral clearance / spacing (`j1_v4.tilt_terms`, used by `j2_v4` §6). J2 vs J1: 13.9 mrad worst (16.1 in v4.1) against the 16.7 limit. |
| B-12 | Closed | Firmware endstop phase: index chosen from the MSCNT scatter of 10 homings. No switch moving (`j1_v4` §5, D56). |
| B-13 | Closed | Deliberate stall test dropped. |
| B-14 | Closed (docs), open (calc) | Stock 100 mm rails; never slide the carriage off; hand twist test on arrival (shopping list). The clone play (0.02 mm) is not yet in the calibration truth model: next calc round together with B-15. |
| B-15 | Noted | Same-direction final approach added as a firmware requirement (D56). The calibration model with rail play goes in the next round. |
| B-16 | Closed (docs), open (CAD) | Order spec "9 or 10 mm". CAD: pulley bands 11.5 mm + flanges. The checks keep the 9 mm allowable. |
| B-17 | Closed | One adhesive: structural epoxy, pot life ≥ 60 min. No retaining compound. |
| B-18 | Partly closed | BOM and shopping list updated (≈ 247 €; v4.2 section). Still open: `print_tolerances.md` regenerated with the coupon; v3 sections and `module1_order.md` to an archive folder; the measuring sheet rewritten with the coupon. |
| B-19 | Open (calc) | 5 × 3 mm Shore 70 stack for the J1 pads: k ≈ 37 N/mm against the 23–36 range. Next calc round (re-run the `j1_v3` §7 impact at 37). |
| B-20 | Open (CAD) | Belt insertion paths are on the CAD gate list. The 310 loop goes on before the rotor enters the housing. |
| B-21 | Open (CAD) | Lay comb + mid-range tie saddles (gate list). |
| B-22 | Open (CAD) | Removable shell panel under the drive deck, reachable with the base clamped (gate list, check 13). |
| B-23 | Closed | J1 is fully preloaded and testable before L1 exists. |
| B-24 | Open (manual) | Glue calendar: evening 1 tube + rotor, outer rings, spars, J2 sleeve; evening 2 J1 rotor in + nut; evening 3 J1 test + Q01; evening 4 J2. |

**CAD gate list (adds to the reviewer's 20 items):**
- Q01 recess over the stepped spring plate, 1 mm rotor gap.
- Key flats on the collar for the pusher and the plate.
- Nut with knurl and a spanner.
- Sand-to-fit band and bore marked.
- Glue trap at the Q01 socket mouth.
- Jig pads (one ring cut in 3).
- Spring seats and feeler-fork access above the plate.
- Shell panel (B-22).
- Belt bands for 9 or 10 mm.

**Lessons:** B21, E19, E20, E21 and H6 added.
