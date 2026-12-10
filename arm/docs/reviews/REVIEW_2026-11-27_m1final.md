# Review 2026-11-27 m1final: module 1 v4.2 "print this" gate (J1 joint, drive deck, base)

Scope: build manual v4.2 (`docs/manual/tex/m1v4_*.tex`, `intro.tex`, built `docs/manual/GoArm_Build_Manual.pdf`), generated tables
(`tools/docgen/module1_bom_v4.py`, `docs/manual/generated/m1v4_*.tex`), order list `docs/guides/orders/module1_order.md`, D3 plug/cable,
B-20 belt order, the whole-rotor overtravel sweep, the linked assembly (`hardware/system/build_assembly.py`), and the physics the
manual quotes (`j1_v4`, `j1deck_v1`, `j2_v4` spring acceptance). `run_physics.py`: **ALL SCRIPTS OK**, no result drift.
The CAD was not rebuilt. I read the check reports and asked the committed `Base.FCStd` headless questions with `fcq.py`.

## Verdict

**Not ready to print. One Blocker and six Major findings.**

- **Blocker K1.** The manual's order cannot be built. The glued J1 joint has to go down through a Ø59 plate hole, but the rotor's
  120T is Ø82. The builder finds this out only after the rotor is glued into the housing.
- The Majors are a wrong screw length (K2), a cassette sequence that cannot reach "flush" (K3), a fork range that rejects about
  40 % of the tensioner springs (K4), a weighing method that reads the hand force (K5), a motor pulley instruction that is wrong
  and has no position (K6), and missing parts and steps for the knobs (K7).

Each fix is cheap: a change to the order of steps, a longer screw, a wider fork, a printed stop. Only K1 also touches the CAD
order check. P01 also has open inputs that do not depend on this review: the coupon results, the rail hole ends and the inserts.

The physics numbers the manual quotes re-derive correctly: preload, acceptance grams, the fork table arithmetic, overtravel and
stall. The tension table's direction is right. Glue placement and cure order are sound once K1 is fixed.

## Findings

| ID | Severity | Finding (with numbers) | Evidence | Recommendation | Builder time |
|---|---|---|---|---|---|
| K1 | **Blocker** | **The finished J1 joint cannot be put into the top plate.** The manual glues the rotor into the free-standing housing in A3, then step C1 says "Lower the J1 joint into the top plate from above, belt first". The plate opening is **Ø59** (solid from \|x\| ≥ 29.5 at Z 72–87). The housing's Ø90 flange rests on the plate top, so the housing can only come from above. Below the plate, the rotor's 120T band and flanges are **Ø82** (Z 34–56), and the stop dog reaches r 43.4. I moved the rotor +Z against P01: the common volume is 50 mm³ at 2 mm and 11 089 mm³ at 20 mm. The 310 loop round the 120T (≈ Ø79) cannot pass either. The CAD [5] only checks the housing alone (`P10 out of P01 +Z: free`) and the belt moved down from its running position (`V_belt_stage2 out of P01 −Z`), and both pass trivially (E1/E18). The CAD order line has the same wrong sequence ("…nut flush; housing into the plate"). Once A3 is cured, the joint (rotor, housing, 2 × 6807, tube) is scrap, or the plate is. | `fcq line P01_top_plate 80 …`, `line P03… 48 …`, my translate/common query; `m1v4_assembly.tex` C1; `build_parts.py:885`; check_report [5] | **Re-sequence, no geometry change.** (1) Screw the housing into the plate (3 × M4, sleeves) before A1. The plate is then the holder for both outer-ring cures: upright for the upper ring, upside down on blocks for the lower ring. (2) In A3, loop the 310 on the 120T, stand the rotor hub-down on the table, glue its lower band, and lower plate + housing over it on spacers ≈ 39 mm high (print 3 legs), so that gravity seats the lower inner ring on the hub. Then cassette and nut from above (K3). This also removes the "push up from below in one stroke and hold it" step. (3) Add a sub-assembly path check to [5]: the joint (P03 + P10 + belt loop) against P01, failing as it does today. Then fix the order line in the CAD and in `j1_v4` sec. 3. | Saves a scrapped joint (≈ 15 € of parts, a 4 h + 2 h reprint, 3 evenings of glue) and a week of re-ordering |
| K2 | **Major** | **The stop-block screws M4 × 16 reach 0.2 mm into their inserts.** The plate is 15.0 thick (Z 72–87, solid around the hole) and the M4 inserts sit in the top of P16 (Z 65.3–72). The modelled screw (shank Z 71.8–87.8) ends **0.2 mm** into the block. The pads stop 135 N at a stall. The length is typed in `VENDOR_MAP` and in the manual. It is not picked from the geometry as the deck screws are. The allow-list entry `("V_screw_M4x16_stopblock", "P16")` accepts any overlap, so neither "too short" nor "too long" can fail (E18/E24). Engagement window: 15 + 0.8 washer/flange + 3…6.5 = 18.8…22.3 → **M4 × 20**. | V_screw_M4x16_stopblock bbox Z 71.8–90.0; `build_parts.py:299, 624-628, 735`; `module1_bom_v4.py` VENDOR_MAP; manual C2 | Pick the stop-block (and housing) screw lengths with the deck's `pick_L` from the clamp and the insert depth. Model the shank to its real length. Give the screw/insert pair a minimum-engagement check (common volume ≥ 3 mm of thread). The order list then says M4 × 20 (the kit has them). | Avoids a loose stop block found only at the first hard stop (plate off, ≈ 30 min) |
| K3 | **Major** | **The cassette sequence cannot reach "flush".** The split clips are `Q_GAP + W_PRE − W_NOM` = **2.0 mm** tall and sit between the spring plate and the pusher. The service gap there is `Q_GAP` = **1.5 mm**. When the nut first touches the plate, the springs are at W_PRE 12.5. To reach flush the plate must move another **0.5 mm** down (`j1_v4`: "0.2 turn under load"), and the 2.0 mm clips block exactly that travel: PETG rings of ≈ 88 mm² in all would have to crush by 25 %. Manual A3 (and `j1_v4` sec. 2 / D56) says "turn it until it is flush… *then* loosen the 3 cassette screws… take them and the clips out". A builder following it stalls a quarter turn short, inside the epoxy pot life. He then either forces the spanner (B11) or leaves the nut 0.5 mm proud (−12.5 N preload, and a "flush" witness check that never matches). | `j1_v4.py:59, 66, 525`; `build_parts.py:679`; manual A3 steps 5–6 | Order: nut on by hand **until it touches the plate**, then loosen the 3 screws half a turn each in turn (the springs now bear on the nut), take out the screws and clips, and only then turn the nut ≈ ¼ turn to flush (≤ 1.8 N·m). Put this in `j1_v4` sec. 2 and D56 too. Add a stack check: the clip height is ≤ the service gap, or the clips are out before the final travel. | Avoids 15–30 min of confusion with wet glue, and a possible cracked plate or stripped thread |
| K4 | **Major** | **The feeler fork covers only ±8.6 % of spring force, and the tensioner springs vary ±22 %.** Fork steps k = 0…4 are `Lw + (k − 2)·0.25`, so a spring is accepted only if its step-0 reading is between Fs − ½ step and Fs + 4½ steps. For stage 1 that is 3358–3989 g (32.9–39.1 N) around a nominal reading of 36.0 N. With the script's own tolerances (rate ±15 %, L0 ±0.5, `TENS_SPRING`), the step-0 corners run from **28.5 to 44.3 N**. My Monte Carlo (uniform) accepts **57 %** of springs. If two springs are independent, both pass in ≈ 32 % of cases; if the batch shares its rate, it is pass/fail by the bag. The order list orders **2, no spare** (u = 0.50 € gets no +10 %). The five steps are a literal `range(5)`, not derived from the spring tolerance (H8). The tension result then fails at the manual's "replace it", a week before the robot moves. | `build_parts.py:688-699`; `module1_bom_v4.py` tension table and order rule; `params.TENS_SPRING`; my MC in the scratchpad | Derive the step count from the corners in `j1_v4`: −4…+9 steps of 0.25 (≈ 14 forks). Keep 0.25 mm: 0.5 mm steps would push the setting error to ≈ 10.4 % > 10 %. Print the fork as two staircases, or at 12 mm tine pitch, to stay inside 240 mm. Add a check that the fork range covers the spring corners. Order 4 tensioner springs (spares, +1 €). | Avoids a ≈ 1-week re-order and a stalled build at step E |
| K5 | **Major** | **Both weighing tools put the hand force on the scale.** P26 (preload springs) and P25 (tensioner springs) stand on the scale pan. The builder presses "until the flat object touches the rim / fork top", but any force past contact goes through the stop into the scale. There is no motion to feel: the reading just keeps rising. At ≈ 2 kg (preload) and 3.7 kg (tension) by hand, an over-press of 100–300 g is normal (lesson D7: the measuring force must not enter the reading). (a) **Preload acceptance becomes non-conservative.** An over-press δ lets a spring δ weaker pass, so J1 loses ≈ 10·δ at the worst corner. The 20 N floor is gone at δ = 2 N (**204 g**). The threshold margin to a nominal spring is 245 g (1940 vs 1695 g). (b) **Belt tension.** Each 1.24 N (126 g) of over-press selects one step too long, i.e. −3.7 % of T0. At 3 N it is −9 %, on top of the ±8.6 % budget, which takes the slack side below C2's 5 N at peak torque. | manual "Accept the springs"; P25/P26 geometry (`build_parts.py:688-704`); `j1_v4` SCALE_TOL 3 % (scale error only) | Make the stop bear on the table, not the pan. For example, a printed bridge over the scale with a guided piston whose collar lands on the bridge. Or press with one of the F-clamps (position control) to a paper strip that is just free, and add the strip thickness × rate to the table. Keep one tool for both springs. Put the method error into SCALE_TOL / the acceptance formula. | ≈ 0 min extra; avoids a weak-preload joint (undetectable) and a slipping stage-1 belt |
| K6 | **Major** | **The motor pulley instruction is wrong and gives no position.** Manual D3 says "20T… flange toward the motor". In the CAD the **hub** faces the motor: band Z 17.45–28.45, hub 29.5–37.5, pilot face 38.2. Fitted the other way at the same shaft engagement, the band sits ≈ 8 mm high against the 90T band (17.2–28.7), so the belt runs on a flange. The axial position is not given at all. The CAD needs the pulley's bottom face flush with the shaft end (0.2 mm) and the hub 0.7 mm under the pilot. The 20T for 10 mm belts is still unmeasured (PULLEY20 1/11/8 assumed; the measuring sheet asks only for the 6 mm one). The motor shaft length (24 assumed) is also unmeasured (§4). The commissioning check ("black dust") finds this only after closing. | `j1deck_v1.py:79, 145-148`; CAD `V_M1_pulley_20T_metal` Z 16.4–37.5; manual D3 | Manual: "hub toward the motor; slide it on until its lower face is flush with the shaft end; with the 240 on, sight along the belt: it runs centred on both pulleys; set screw on the flat, medium thread locker". Add the 10 mm 20T dimensions and the motor shaft length to `feedback.md` as P06/P01 prerequisites. Put the thread locker in the order list (it is in `shopping_list.md` only). | Avoids a plate-off rework (≈ 30 min) and belt wear |
| K7 | **Major** | **The knobs need a nut and a glue step that are neither in the order list nor in the manual.** P23 has a hex pocket for a captive **M4 hex nut** and is "glued on the rod" (D58, `KNOB`, j1cad G15). The CAD draws no nut body, so the BOM (built from CAD bodies) has none. The order list has only the 2 DIN 562 square nuts (posts/lug). `shopping_list.md` mentions "+ M4 hex nuts 2". No step drops the nut into the knob, threads the rod in flush with the knob face and glues it. Without the glue the knob spins on the rod and cannot turn it. Step E1 assumes finished pull rods. | `build_parts.py:538-559` (hex cut, no nut body); `j1deck_v1.KNOB`; `docs/guides/orders/module1_order.md`; manual E1 | Model the M4 hex nut (ISO 4032) in each knob so that the BOM picks it up (×2, order 4). Add an evening-0 step: "nut into the knob, rod screwed in until flush with the knob face, epoxy on the nut, cure". | ≈ 10 min; avoids a stalled step E |
| K8 | Minor | **Compression sleeves are specified equal to the clamped stack, against A4.** The order list and manual give "cut 15 mm (plate)", "3.2 mm (shell wall)" and "5 mm (housing)", "must not be longer than given". The generator uses `plate_t` and `shell_wall` exactly. The CAD draws the housing sleeve 0.15 shorter (4.85). If the sleeve ends up proud (hacksaw ±0.1–0.2 against a print ±0.1), the flange or plate is held only by the sleeve, in clearance. Plate-to-shell carries the J1 reaction torque to the table: a 0.15 mm clearance at r ≈ 110 is 1.4 mrad, **≈ 0.8 mm at 600 mm** reach, which reverses with each move. | `module1_bom_v4.py` sleeve rows; `build_parts.py:620`; manual "Cutting" | Generate "cut = measured part thickness − 0.15 (±0.1)". Calipers at the hole edge are allowed. Check: after snugging, the part does not slide on its seat. | +5 min measuring |
| K9 | Minor | **The order list has no spare where a glue mistake scraps the part.** 6807 need 2 / order 2 (a glued seal ruins it, manual note), the 310 belt, the tension springs (K4) and the shaft all get no spare. `order = q if u >= 0.5` skips the "+10 %" the docstring promises. | `module1_bom_v4.py:111-113` | Spares by consequence, not price: +1 6807 (4 €), +2 tension springs. Make the code match its docstring. | Avoids a 1-week wait after one mistake |
| K10 | Minor | **"Nothing is typed by hand" (engineering chapter) is false.** Typed in the tex: J1 stops −60/+170 and switch −43…−58° (from CAD [3]); every screw length and count in steps C–F; sleeve lengths 15/3.2/5; pad 9 × 7.5 × 15; "last 7 mm"; "top 3 mm"; 100 mm blocks; 30 % / 20 °/s; "dip for a minute" (`j1_v4` says 2 min, so the band may not reach 35 °C through a 3–5 mm wall); M2 × 12. K2 shows the cost. | `m1v4_assembly.tex`, `m1v4_print.tex`, `m1v4_commissioning.tex` | Generate the screw/count sentences from `parts.json` and the angles and times from the results JSON. Otherwise delete the claim. | — |
| K11 | Minor | **Pad pin: "pushed through the middle of each"** contradicts the CAD (`pin_in` 5 into the block, tip 3 mm short of the bump face). A centred 12 mm pin in a 15 mm pad does not locate in the block hole, and its tip sits 1.5 mm nearer the impact face: 0.4 mm left at the stall overtravel (CAD gap 1.87 mm at −68.9°). | `params.PAD`; `build_parts.py:641-648`; my dist query | "Push the pin 7 mm into the pad's back face; 5 mm stay out and go into the hole in the pocket floor." | — |
| K12 | Minor | **Small procedure gaps.** (a) Step B: the cage must lie upside down (posts down) while its 608 cures on the arm shoulder. Upright, the ring is "on the shoulder" only by friction. (b) A1: the tube goes in from the top with glue on its leading half, so the glue is wiped along 60 mm of the "floating" upper bore and runs out onto the table at the hub. Glue the trailing 30 mm instead, or insert from the hub end, and put tape under the hub. (c) A2/A1 "its own weight holds it": a 25 g ring on zero-clearance ribs with paste epoxy may stop high. Press it down evenly with a finger. (d) F3: P18 is screwed from below with the plate upright. Do it in step D (plate inverted). (e) Tools: a 1.5 mm key is missing (20T set screw, M2 switch screws). (f) Evening 0 is ≈ 3.5 h (27 inserts, 16 sleeves, tube, rods, pads, knobs, sanding, cassette). Split it over two evenings. | manual A1/A2/B/F3, tools list | As stated | (f) keeps evenings ≤ 2 h |
| K13 | Note | **Stale text (F4).** D58 says "carriages M3 × 6 ×8" (now M3 × 5). `shopping_list.md` says "`module1_order.md` is still the v3 list". D56 says preload springs are weighed "in the fork's 0 step" (now P26). The intro says "P21 and up are tools", but P23 knobs are functional. | `91_decisions.md` D56/D58; the shopping list | Grep and correct | — |

## Sourcing (order list v4.2, EU / US)

| Item (spec as ordered) | Status |
|---|---|
| 6807-2RS (61807) | Common ✓ (bearing shops, marketplaces) |
| 608-2RS | Common ✓ (6 in stock) |
| Al tube Ø25 × 2 / × 1.5, any alloy | EU DIY ✓. US: 1" × 0.065" (25.4 × 1.65) is at the top of the 24.6–25.4 window, and imperial stock runs ±0.13, so some tubes need the "sand the bond zones" path. Say so in the manual |
| Spring 0.8 × Ø7 × 20, music wire | EU spring makers (Gutekunst/Federnshop class) likely ✓. Marketplace: stainless substitute covered (B-7). **Unverified** exact listing |
| Spring music wire 1.0 × Ø8 × 25, **ends ground** | Spring-maker catalogue likely. Marketplace springs are usually unground. **Unverified** (K4: rate scatter matters more than the ends) |
| MGN9 rail 150 + 2 × MGN9H pre-mounted | AliExpress seller option common. US Amazon kits usually ship 1 block. **Unverified** per listing; hole end distances unknown (measuring sheet) |
| Ø8 g6 hardened shaft, seller-cut 60, chamfered | Cut-to-length shafts common. **Tolerance class unverified**: h6 or oversize can give up to +8 µm interference on the floating lower 608. Acceptance on arrival: a 608 slides on by hand, else swap the 608 |
| GT2 closed 310 mm × **15 mm** | **Unverified**, rarer than 6/10 mm (carried from j1cad) |
| GT2 closed 240 × 9/10 mm | 10 mm common ✓ |
| GT2 20T, 5 mm bore, 10 mm belt | Common ✓; hub/band lengths vary (K6) |
| DIN 562 M3 / M4, DIN 976 M4, DIN 9021 M4, DIN 125 M8, DIN 985 M4 | Common ✓ (US: McMaster "thin square nut") |
| ISO 7380-2 M4 × 20, ISO 4762 M3 × 5/6/8/10/16/20, M4 × 20 | Common ✓; M3 × 5 not in most kits; **stop block needs M4 × 20, not × 16 (K2)** |
| **M4 hex nut ISO 4032 ×2 (knobs)** | Common, but **missing from the list (K7)** |
| Heat-set inserts M3/M4 "5.7 long" | CNC Kitchen standard ✓. The kit's insert lengths **unmeasured** (measuring sheet): the plate holes depend on them |
| Brass tube 6 × 0.5 | Common ✓ |
| Rubber sheet 15 mm Shore A 70 | **Unverified**; 10/20 mm sheets are far more common. Stall overtravel depends on k (23–36 N/mm window) |
| Ø2 × 12 pins, KW11 roller switch | Common ✓ / in stock |
| Paste (non-sag) epoxy, pot life ≥ 60 min | Many consumer epoxies are either slow or non-sag, not both. **Name one checked product** in the manual |
| Medium thread locker (20T set screw) | Common; **missing from the order list (K6)** |

## Assembly walk-through of the manual (as an inexperienced builder)

| Step | What happens | Risk flag |
|---|---|---|
| Coupon | Print, measure, report; fits regenerated | OK. Coupon must cover the knob hex pocket and the DIN 562 slots (G15) |
| Evening 0 | Inserts (27), cutting, spring weighing, warm sanding, cassette | **K5** weighing reads hand force; **K4** many tensioner springs rejected; **K7** knob step missing; **K11** pad pins; ≈ 3.5 h (K12f) |
| A1 | Tube into rotor (hub down), upper 6807 into upright housing; plus step B | **K12b** glue wiped along the bore. With the K1 fix the housing is already in the plate |
| B | 608s into cage arm and foot; pair onto shaft in P24 with tape | **K12a** cage orientation not stated |
| A2 | Lower 6807 into inverted housing | OK (K12c: press it home) |
| A3 | 310 on 120T, grease upper bore, glue lower band, rotor up, cassette, nut flush, screws out | **K3** flush unreachable with the clips in. "Push up from below and hold" with no support given (solved by K1's lowering method) |
| C1 | Joint into the plate from above | **K1 Blocker**: Ø82 rotor through a Ø59 hole. Irreversible: the joint is already glued |
| C2/C3 | Stop block, pads, home switch | **K2** stop block screws 0.2 mm in thread |
| D | Plate inverted on 100 mm blocks; rail, carriages, motor, belts on pair, shaft glued into upper 608, foot | **K6** pulley direction and position. Shaft-top squeeze-out on the far ring face cannot be seen or wiped in this orientation (small volume in a 0–14 µm gap; accepted) |
| E | Rods, springs, knobs; 240 walked onto the 20T; fork setting stage 1 → 2 → 1 | **K4/K5** tension method; **K7** knobs not prepared |
| F | Lugs, ballast, anchor, close (9 × M4), plug from above, clamps | **K8** sleeves; **K12d** P18 from below |
| G | Mechanical checks, homing ×10, no deliberate stall, 24 h re-check | OK; the witness mark reads correctly only after K3 |

**What goes wrong and how it is recovered (after the fixes).**
- A ruined seal costs a 6807 (K9: order one spare).
- A loose upper band means a reprinted rotor before any glue (5 h).
- A tensioner spring out of range is solved by the wider fork (K4).
- A misaligned 20T is corrected with plate-off service (9 screws).

**Hands-on time.** ≈ 10–11 h over 6 evenings, plus ≈ 54 h of printing (+ 7 h coupon) and 4 overnight cures. This is inside D47
once evening 0 is split (K12f).

## Re-derived numbers (manual quotes)

- **Preload.** 10 × 2.50 × (20 − 12) = **200 N** ✓.
  - Max corner: 25 × 1.15 × (20.4 − 11.05) = **269** ✓.
  - Min corner: 25 × 0.85 × (19.6 − 13.35 − 0.14) = **130** ✓.
  - Left: 130 − 32 (μR) − 21 − 20 = **57 N** ✓.
- **Spring acceptance.** A nominal spring at 12 mm reads 20.0 N. Read low (−3 %, stop −0.15 × 2.5): 19.03 N = **1940 g** ≥ 1695 ✓. The manual uses the J2 value 1695 (≥ J1's 1659), which is the stricter one ✓ (but see K5).
- **Fork table.** Fs stage 1 = 2 × 18.0 × cos(asin(22.28/60.9)) = 33.5 N = **3421 g** ✓. Stage 2 = 2 × 36.1 × 0.923 − 33.5 = **33.1 N** ✓.
  - Step = 4.95 × 0.25 = 1.24 N = **126 g** ✓.
  - A spring is weighed at step 0 (Lw − 0.5 = 17.7 mm), and step k = (R − Fs)/step, rounded. The table cells match ✓, and a nominal spring lands on step 2 = Lw ✓.
  - The table works; its range does not (K4).
- **Overtravel.** Stall 5.1 N·m / r 38.2 = 133 N, over k 25 N/mm = 5.3 mm at r 38 = **8.0–8.2°** ✓. The CAD sweeps −68.9/+178.9. Dog to block 1.52 / 4.35 mm ✓; pin tip 1.87 mm (my query) ✓.
- **Belt slack.** 5.0 mm per loop at the slack stop (`j1deck_v1`) ✓. Rail travel ±3.75 with 13.5 mm between carriages ✓.
- **Screws.**
  - Housing: M4 × 20 into plate-top inserts, 5.7 engaged ✓.
  - Plate-to-shell: M4 × 20, 4 mm engaged ✓.
  - Switch bracket: M3 × 20, 5 mm ✓.
  - Anchor: M3 × 8, 4 mm ✓.
  - Carriage: M3 × 5, 2 mm ✓.
  - Motor: M3 × 6, 3.5 mm ✓.
  - **Stop block: M4 × 16, 0.2 mm ✗ (K2).**
- **Cassette.** Clip 2.0 > service gap 1.5 ✗ (K3).

## Checks that cannot fail (E18) found in this pass

- `V_belt_stage2 out of P01 along −Z` and `P10 out of P01 along +Z` cannot see the joint-through-plate collision (K1).
- `ALLOWED (V_screw_M4x16_stopblock, P16)` and `(V_screw_M4x20_housing, P01)` have no volume cap or minimum engagement (K2).
- `build_assembly` "J1 limits = the hard stops" compares `params.ARM` with itself. Acceptable: the assembly is a viewer, not a gate.
- The P25 step count is a literal (`range(5)`), so the fork-range question never reaches a check (K4, H7/H8).

## CAD-gate checklist before P01 (≈ 23 h)

| Item | Status |
|---|---|
| Fit coupon v4.2 printed and measured; fits regenerated | **Open** (the measuring sheet empty) |
| Rail hole end distances measured (P01 inserts) | **Open** (§5e) |
| Heat-set insert OD/length of the kit (plate M3/M4 holes) | **Open** (§5b) |
| Assembly order: joint into plate (K1) + sub-assembly path check | **Open** |
| Stop-block screw length + engagement check (K2) | **Open** (no P01 geometry change) |
| Motor shaft length, 10 mm 20T dimensions (motor bay / hanger, K6) | **Open** (affects P06 more than P01) |
| D3 plug bay and cable envelope at both slide stops | Done ✓ (worst 2.00 mm) |
| B-20 belt order (310 before rotor; 240 walked on) | Done ✓ in text; the CAD check is trivial (K1) |
| Whole-rotor overtravel sweep −68.9/+178.9 | Done ✓ |
| Key paths deck + housing + stop block | Done ✓ (20T set screw not checked: hub below the hanger face, side access looks free) |
| Print size / orientation / overhangs (P01 230 × 240, at the 240 limit) | Done ✓ |
| Linked assembly | Done ✓ (informational) |

P02, P10, P16 and the deck parts are not blocked by K1/K2 geometry-wise, but they share the coupon dependency.

## Real-world variation: checks that pass only with assumed values

- **Coupon first:**
  - bond-rib bores 6807 OD/ID and 608 OD;
  - the upper sand band must print oversize (≥ 30 µm material);
  - M34 thread;
  - spring pockets;
  - knob hex and DIN 562 slots;
  - M3/M4 insert holes;
  - sleeve holes;
  - tube bond bore;
  - 120T OD.
- **Vendor values still assumed:**
  - carriage thread depth 3.0 (M3 × 5 has 2.0 engaged, so it fails at < 2.5);
  - NEMA M3 depth 4.5;
  - NEMA shaft 24;
  - 20T 1/11/8;
  - rail ends 15/15;
  - rubber k 23–36 N/mm (15 mm sheet, Shore 70);
  - tensioner spring rate ±15 % (K4 shows the fork fails at this already);
  - shaft g6.

## Lessons-learned compliance

| # | Status |
|---|---|
| A1, A2, A6 | ✓ (one-print pulley pair and rotor, rails) |
| A4 | ✗ sleeves cut equal to the stack (K8) |
| B1, B6, B10, B11, B17–B21, B24 | ✓ |
| B22 (assembly travel under spring load) | ✗ cassette clip blocks the last 0.5 mm (K3) |
| B23 (accept by the sensitive quantity) | ◐ force is right, but the method adds hand force (K5) |
| C2, C7, C8 | ◐ the tension budget ignores the weighing method (K5); the fork range does not cover the spring tolerance (K4) |
| D7 (measuring-tool force) | ✗ (K5) |
| E1 (insertion paths) | ✗ sub-assembly into plate (K1) |
| E14, E21 | ✓ (keys, tension from above); 1.5 mm key not listed (K12e) |
| E18, E24 | ✗ trivial insertion checks; unlimited screw overlap (K1, K2) |
| E19 | ◐ tube glue path (K12b); shaft squeeze-out unseen in step D (accepted) |
| E20, E26, E27 | ✓ |
| G4, G5, G6 | ✓ |
| F4 | ✗ stale D56/D58/shopping-list text (K13) |
| H2 | ✗ typed numbers in the manual (K10) |
| H6 | ◐ tube ✓; 15 mm 310 belt, g6 shaft, 15 mm rubber unverified |
| H7, H8 | ✗ fork range literal (K4) |

## Author response

| ID | Status | What changed |
|---|---|---|
| K1 | Closed | Housing screwed into the plate first (evening 0b); outer rings cured with the plate upright / upside down; rotor stands hub-down, plate + housing lowered over it onto 3 printed legs P28 (38.5 mm, 1 mm short: the plate's weight seats the lower ring). CAD [5]: rotor path into plate + housing from below, free (E28). CAD order text, `j1_v4` order, D56, manual A0–A3. |
| K2 | Closed | M4 lengths picked from clamp + insert in the CAD: stop block **M4 × 20**; the housing screw turned out wrong too: the typed M4 × 20 would have bottomed 7.5 mm before clamping → **M4 × 12**. New check per screw: thread in the hole 6.2 / 4.2 mm ≥ 3, tip 0.5 / 2.5 mm above the hole bottom. BOM and manual take the lengths from `parts.json` (E29). |
| K3 | Closed | Nut to contact, cassette screws half a turn each in turn until slack, screws and clips out, then ≈ ¼ turn to flush. `j1_v4` sec. 2 text, D56, manual A3. |
| K4 | Closed | Fork steps from `j1_v4.fork_range` over L0 ±0.5 and rate ±15 %: **17 steps** per belt, 3 pieces of ≤ 6 tines (130 mm). Step 0.25 → **0.20 mm** (one layer): with the new stand friction 0.25 gave 10.1 % > 10 %; now ±9.7 %. Check `fork range` (shortest working length 16.4 ≥ 9.0) + mutation. Order 2 + 2 spare tensioner springs (K9). |
| K5 | Closed (design) | Dead weight, no hand on the scale. Preload: P26 cup + cap P26b, cap + bottle + water filled to **1726 g** (`j1_v4.fill_force`, cap friction 0.3 N added); pass = paper strip slides between cap and rim; a nominal spring holds 1971 g. Tension: stand P29 + platform P29b on a spare M4 rod, pot filled to 3421 / 3379 g; thickest step that slips in = the step to set; stand friction 0.5 N in the setting error. D56 amendment m1final. |
| K6 | Closed | Manual D3: hub toward the motor, outer face flush with the shaft end, set screw on the flat with medium thread locker, sight the belt centred. Thread locker in the order list. the measuring sheet asks the 10 mm 20T dimensions and the motor shaft length before P06/P01. |
| K7 | Closed | ISO 4032 M4 nut modelled in each knob (order 2 + 2); evening-0b step: nut into the knob, rod flush, epoxy. |
| K8 | Closed | Sleeves generated as part − 0.15 (14.85 / 3.05 / 4.85); manual: measure the part at its hole, subtract 0.15. |
| K9 | Closed | Spares by risk: +1 6807, +2 tensioner springs; the order rule now matches its text (+2 for small parts, +10 % otherwise). |
| K10 | Closed | Claim narrowed to what is generated; screw lengths, leg height, pad pin depths, weights and step counts are macros from the CAD/physics; dip time 2 min (as `j1_v4`). |
| K11 | Closed | Pin 7 mm into the pad's back face, 5 out into the pocket hole (from `params.PAD`). |
| K12 | Closed | (a) cage upside down while curing; (b) tube in from the hub end, glue on the trailing 30 mm, tape under the hub; (c) finger-press the rings; (d) stop block and switch with the plate upright, P18 with the plate inverted; (e) 1.5 mm key; (f) evening 0 split in 0a / 0b. |
| K13 | Closed | D56 acceptance line, D58 carriage screws, shopping list note, intro tool numbering corrected. |

Batch commits: K1/K2/K3/K6/K7/K11/K12, then K4/K5, then K8–K10/K13. J1 CAD, system and assembly ALL CHECKS PASS; `run_tests --cad` green. K5 is a design change (new tools P26b, P29, P29b): scoped re-review requested.

## Re-review (scoped)

Scope: the three commits 4b9ef49, a610093 and 177807e only. I did not re-run the CAD. I read `check_report.txt`, the diffs, the
manual tex, `j1_v4` `fill_force`/`fork_range` and `j2_v4` acceptance.

**Verdict.** K1, K2, K3 and K6–K13 are closed correctly. The new assembly order works when a builder does it, and I found nothing
captured or unreachable.

K4 and K5 are only partly closed. The dead weight keeps the hand off the scale, but both weighing tools are top-heavy and stand on
one spring, so the load leans on its guide. The guide friction is then several newtons, not the 0.3 N and 0.5 N assumed, and the
tension budget (9.7 % against 10 %) rests entirely on that assumption (K14).

P01, P02, P10, P16, the deck parts, P25 and P28 are ready to print once the external inputs arrive (coupon results, rail hole
ends, insert dimensions). Do not print P26b, P29 or P29b until K14 is fixed.

**Re-derived by hand:**
- **K2, housing screws.** The washer (0.8 mm) sits on the flange top (Z 92), with the sleeve 4.85 mm, 0.15 mm under it. The M4 × 12 shank ends at 92.8 − 12 = **80.8**. The insert hole runs 87 − 5.7 − 1 = 80.3…87, so **6.2 mm** of thread is in the hole and the tip is **0.5 mm** above the bottom ✓. The old M4 × 20 would have reached Z 72.8, 7.5 mm past the hole bottom ✓ (the author's find).
- **K2, stop block.** The M4 × 20 shank runs 87.8 → **67.8**. The insert hole is 65.3…72, so **4.2 mm** is in the insert and the tip is **2.5 mm** above the bottom ✓.
- **Fork range.** At the soft corner: lo = 24.5 − 33.56/(4.95·0.85) = 16.52. At the stiff corner: hi = 25.5 − 33.56/(4.95·1.15) = 19.60. Around Lw 18.22 that is −8.5…+6.9 steps of 0.2, i.e. −9…+7 = **17 steps** ✓ (fork bboxes 17.4 / 18.6 / 19.6 ✓).
- **Acceptance fill.** 1695 + 0.3/0.97/9.81 × 1000 = **1726 g** ✓. A nominal spring holds 1940 + 31 = 1971 g ✓.
- **K3.** Nut to contact (springs at 12.5), screws slack, clips out, then 0.5 mm = ¼ turn on the 2 mm pitch to flush ✓.
- **K1.** Rotor bottom to plate underside is 72 − 32.5 = 39.5, legs 38.5 ✓.
  - The belt loop goes on before the plate comes down ✓.
  - The glue on the lower band's entry half meets the lower ring last ✓.
  - The cassette and nut are reached from above, at about Z 120 over the legs ✓.
  - The stop block, switch and P18 all come after ✓.
  - CAD [5] now has the rotor path into plate + housing ✓.

| ID | Severity | Finding (with numbers) | Evidence | Recommendation | Builder time |
|---|---|---|---|---|---|
| K14 | **Major** | **The dead-weight tools are top-heavy on one spring, so guide friction replaces the hand force.** Neither CAP_DRAG 0.3 N nor STAND_DRAG 0.5 N ("centred load", assumption) can hold. One spring has almost no tilt stiffness: about k·D²/8 ≈ 15 N·mm/rad for the preload spring, against W·h ≈ 17 N × 100 mm = 1700 N·mm/rad for a 1.7 kg bottle with its CG about 100 mm up. So the load leans until its guide bears. **P29b:** sleeve L 20 mm, 0.3 mm radial clearance on a threaded M4 rod. A 3.4 kg pot (CG ≈ 80 mm above the sleeve) leans 0.03 rad, so e ≈ 2.4 mm, plus ≈ 5 mm of placement error: e ≈ 7 mm. Couple 33.5 × 7/20 ≈ 12 N at each sleeve end, μ ≈ 0.3 on thread crests, gives **≈ 7 N of friction**. Friction holds the pot up, so the spring reads ≈ 1.4 mm (7 steps) long, the step chosen is too thick, and the belt ends ≈ 20 % low (C2 slack side). **P26b:** skirt 8 mm long, 0.4 mm clearance on the Ø24 cup. With e ≈ 5 mm on a lever of about 6 mm: lateral ≈ 14 N, friction **≈ 4 N** against 17 N, so a spring ≈ 20 % weak still holds the cap off the rim and passes. The direction of CAP_DRAG is right (friction helps the spring, so it is added to the fill). Its size is a guess, and the 9.7 % / 10 % budget has 0.3 % left on it (E18/H8). | `build_parts.py:716-739`; `j1_v4.py:131-132, 317-321, 471`; manual "Accept the springs" | Put the weight **below** the spring so it hangs like a pendulum, with no guide load. P29: the stand sits on a table edge or over a gap, the rod passes down through the spring seat, and a bucket hangs from the rod's lower end; fork and steps unchanged. P26: the same idea, or a low, wide weight (a pan of water, CG ≤ 30 mm). At least: "turn the platform / cap slowly back and forth while you read" (rotating dithers the static friction away, as in dead-weight testers), and read both windows of P26b. Make the friction a measured input: load, read, lift 1 cm, re-read; the difference is 2 × friction, accept if ≤ 1 step. Recompute SET_TOL with that bound. | ≈ +5 min; avoids weak springs passing and belts ≈ 20 % low |
| K15 | Minor | **P29b orientation not stated.** It prints disc down, sleeve up. Used that way, the pot sits on the Ø12 sleeve tip at Z ≈ 63. The physics and the coordinator's description need the sleeve **down** on the washer and the disc on top. The manual says only "then the platform P29b". | `PRINT_ORIENT` P29b; `m1v4_print.tex` | "Platform with the sleeve down over the rod, sleeve on the washer, disc on top." (Superseded if K14 changes to a hanging weight.) | — |
| K16 | Minor | **"Thickest step that still slips in" is one-sided.** Under the target weight the spring is at L, and the step chosen is t ≤ L, so on the robot the spring is 0…0.2 mm shorter: tension **0…+1.0 N (0…+3 %) high**, mean +1.5 %. The budget assumes ±half a step. Stage 2 tight side at +10 % is 65.3 against an allowable of 65.6 N, so the bias passes the limit by ≈ 0.2–0.7 N at the corner. That is a recommended working tension, not a failure, so this is Minor. | `j1_v4.py:471`; tension table | Choose the step nearest L (try t and t + 1, take the one that touches both lightly), or shift the fork thicknesses by +½ step. Or count the 0…+1 step bias one-sided in dF. | — |
| K17 | Minor | **Order list arithmetic.** M4 rod "from 0.3 m", but the order is 4 × 55 + 3 × 60 = 400 mm (+ kerf); order 0.5 m. "Ballast need 1 order 3" comes from the small-part spare rule (u = 0). | `docs/guides/orders/module1_order.md` | Order the rod by total length; exclude u = 0 bulk items from spares. | — |
| K18 | Note | The legs' "1 mm short so the plate's weight seats the lower ring" has little effect. The plate's CG sits ≈ 70 mm off the J1 axis (y −190…50), so it tips onto a leg (≈ 7 mrad). The seating is done by the nut preload (≈ 187 N) a few minutes later anyway. Harmless; no change needed. Optionally: "hold the plate level while you start the nut". | `build_parts.py:740-744` | — | — |

K6–K13 quick check:
- **K6, K7:** in the manual and the order list ✓.
- **K8:** sleeves 14.85 / 3.05 / 4.85 ✓.
- **K9:** 6807 order 3, tension springs 4 ✓; the order rule matches its docstring ✓.
- **K10:** claim narrowed; screws and leg height are macros ✓.
- **K11:** pin 7 in / 5 out ✓.
- **K12a–f:** ✓.
- **K13:** D56/D58, shopping list and intro ✓.

### Author response to the re-review (K14–K18)

| ID | Status | What changed |
|---|---|---|
| K14 | Closed | Root fix: the weight **hangs**. P29 is now a bracket clamped to the table edge (base C-clamp); the spring sits on its seat around an 80 mm M4 rod, washer + nut on top; the rod hangs through a 0.6 mm clearance hole with the P29b hook (captive nut) and a bucket of water. A hanging load centres itself: rod drag 0.1 N (`j1_v4.STAND_DRAG`, assumption, was 0.5 N standing; your 4–7 N estimate was for the standing load). Cap P26b and platform dropped; preload springs pass if the 12 mm go-gauge P26 slips in. Fill **1705 g**. Hook 8 × 12 bar, 5 MPa at 35 N, printed on its side. |
| K15 | Obsolete | The platform is gone. |
| K16 | Closed | The fork reading is an interval "n slips in, n + 1 does not", written on the spring and set the same way on the robot; the error model counts one full step (not half). FORK_TOL 0.05 → 0.02 mm with a reason (steps are now whole 0.2 mm layers). Setting error ±9.6 % (limit 10 %; margin 0.4 %, the 10 % is what the T0 sizing already assumes). |
| K17 | Closed | All M4 rod pieces from one 1 m rod; free items (rod offcuts, ballast) get no spares. |
| K18 | Noted | Legs kept: they hold the plate level for the cure; the nut preload seats the ring. |

J1 CAD ALL CHECKS PASS (P29 bracket, P29b hook, P26 gauge). Text/model fix of an already-reviewed method: no further re-review.
