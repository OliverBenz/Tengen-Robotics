# Review 2026-12-01 — m2fix: response batch to the module-2 release review (M1–M12)

Scope: commits abcc5a8..1062f5a, only the M1–M12 responses (params `l1_polar`, J1 `soft_deg`/`stow`; system sweep section 10,
`back_wall.json`; linked-assembly glue check; module-2 balance model, T04 forks, check [16], typed-screw engagement, jack-screw
tip checks, E2 exception; P01 arrow; j2_v4/l1drive_v1 text; manual Steps A, C, F, G, H and the module-1 placement text).
`run_physics.py`: **ALL SCRIPTS OK** (no result drift). Reviewer: independent agent, nothing edited except this file.

## Verdict

**Yes, with the listed fixes.** M1 (arrow) and M2 (J1 frame, back wall, homing) are right: every number re-derives, and the
glue line and arrow are now checked against each other in the linked assembly. No finding changes a printed part. The fixes
are check/text items. One is a check that cannot fail where the response claims it covers a case (X1), and one is a Step C
counterweight window computed for the wrong hang point (X2). Stale numbers remain in docs/design/physics text (X3). Fix X1–X3 before
the release tag. The rest can be done in the same pass.

## Findings

| ID | Severity | Finding (with numbers) | Evidence | Recommendation | Builder time |
|---|---|---|---|---|---|
| X1 | Minor | **M5 response: the jack-screw tip check probes free air, and its premise is wrong.** "Screw and nut move together, so the tip clearance is the same at every fork step" is false. The screw head is held by the spring against the wall (st2: Q01 tail wall; st1: sled wall), and the nut rides in the slide (sled / M2 plate). The tip *relative to the slide carrying the pocket or the 20T* therefore moves by ΔLw (fork range) + the slide spread. l1drive_v1 computes exactly this two lines earlier (`tip = x_wall − Lw_min − w_t + L + OP_SLIDE`, deepest at the shortest spring). The CAD check probes only the nominal tip + 0.5 mm: st2 nominal tip x −176.0, stage-1 wall face ≈ −173.5 (fcq line at Z 164.5: sled material starts at −171.1 behind a 2.4 mm pocket). So the probe −176.0…−175.5 lies 2.5 mm in front of the wall and **cannot reach the pocket**: delete the pocket and the check still passes (E18). The response text "st2 +0.5 into the Ø5 pocket clear" is untrue. **Geometry is fine by hand:** deepest st2 tip −176.0 + 2.2 (fork −11 × 0.2) + 2.0 (OP_SLIDE) = −171.8, + 0.5 = −171.3 vs pocket bottom −171.1 → 0.2 mm spare. st1: 5.9 mm to the 20T − 1.6 (fork −8) − 1.0 (OP_SLIDE) = 3.3 ≥ 1.0. | `build_parts.py:995–1004`; `l1drive_v1.py:214–216` vs `:228–229`; `check_report.txt` [9] "jack screw st2: … tip x −176.0"; fcq `line Q09_J2_sled 164.5 −180 0 −165 0` | Probe from the nominal tip to tip + need + (Lw − Lw_min) + OP_SLIDE (st2: 4.7 mm, st1: 3.6 mm), read from j2_v4/l1drive_v1 exports. Fix the sentence in l1drive_v1 and the M5 response ("tip moves with the spring length and the slide; checked at the deepest case"). | 0 (no part change); keeps the 0.2 mm st2 margin under a check |
| X2 | Minor | **Step C window is computed for the wrong hang point.** `HANG` = stage-2 jack-screw head (x −216.8) for both glue steps. In Step C the jack screws are not fitted yet (Step D), and the manual hangs the bottle "from the hole in the tail wall": outer wall face ≈ x −199 (Q01 x min −199.3; head seat −216.0 + Lw 15.74 + washer). Re-run of `bal_window` with x −199: **385–500 g** (not 355–460). At the manual's lower bound 360 g the CG margin is **3.0 mm**, not ≥ 5. The fill-until-pinched procedure self-corrects, so this costs margin, not a part. Step G (screws fitted) is right. | `build_parts.py:1335–1341`; `m2_manual.tex:96–98`; fcq `list` (Q01, V_jack_screw_st2) | Use the tail-wall hole (outer face) as the Step C hang point, or tell the builder to put the M4 jack screw loosely in the hole in Step C and loop the string round its head. Regenerate MiiFxLo/Hi. | ~0; avoids a fixture cure at 3 mm margin |
| X3 | Minor | **Stale numbers (F4/H2) contradict the fix.** (a) `results/j2_v4.md` L8 still prints "about **385 g** … window **250–520 g** … → OK" (circle model). M10 showed that 385 g lies *outside* the real 175–380 g window, and the 'counterweight window' check still passes on it. (b) D56 L8 amendment: "bottle with ≈ 390 g of water … 251–523 g". (c) D56 fixture amendment and docs/design/95: "358–503 g water bottle". (d) docs/design/95 cut-down list: "arrow at **30°**". (e) The module-1 manual types "21 cm" / "41 cm" (= 400 − 190, 603 − 190) by hand instead of taking them from `back_wall.json` (the old "26 cm" drifted the same way). | `results/j2_v4.md:124`, `j2_v4.py:777–785`; `docs/design/91_decisions.md:260, 262`; `docs/design/95_release_plan.md:76`; `m1v4_assembly.tex:202–205` | (a) Drop the j2_v4 window and check, or feed it from the CAD numbers (one source, M10). (b–d) Update to 175–380 g bag / 355–460 (after X2: 385–500) g bottle / 240°. (e) Macros from `back_wall.json` (back_free − 190, hard_stop_box − 190). | ~10 min of confusion per reader |
| X4 | Minor | **The system sweep stops at a smaller overtravel than module 1.** The system grid uses j1_v4 `stop_overtravel` 8.2° (J1 −68.2…178.2). Module 1 sweeps its own rotor to max(pad deflection 8.9°, 8.2°) = **8.9°** (J1 −68.9 / +178.9). The new system minimum, **3.9 mm**, sits exactly on the range end (J1 −68.2°, J2 163°), so the clearance is still falling there. 0.7° more at the folded head (≈ 89 mm from J1) moves it ≈ 1.1 mm, which may bring it under the 3.0 mm margin (no contact expected). | `build_system.py:632–633`; `build_parts.py:1077–1081`; `check_report.txt` [7] "−68.9 / +178.9" | Use the same `max(pad deflection, stall overtravel)` as module 1 (export it once from j1_v4) and re-run. If the result is < 3.0, say why 8.9° is a by-hand case only. | — |
| X5 | Minor | **The "fold before switching on" rule and J1 homing are checked only up to J1 160°.** `f(J1)` and the 'never falls' check run from −45 to the soft limit 160. The manual's recovery case ("pushed by hand … fold it before switching on") can leave J1 anywhere up to the pad overtravel (178.2–178.9°), and nothing checks that the folded arm (J2 163) is inside the 397 mm wall there. By hand: elbow at y −299.9 at J1 178.2 plus ≈ 85 mm of J2 hardware (from the 366 mm case) ≈ 385 mm, so probably inside but not checked. The firmware text also does not say that J2 must hold (driver enabled) while J1 homes; the "J2 constant" premise of the argument needs that. | `build_system.py:752–758`; `docs/design/60_firmware.md:57`; `m1v4_assembly.tex:203–205` | Extend `F1` (and a "folded at J2 163" line) to J1_HI. Add "J2 driver enabled, holding, during J1 homing" to docs/design/60 §5. | — |
| X6 | Minor | **Step G wire threading has no hands-on action for "push the wires to the centre".** While Q01 is lowered (L1 ≈ 1.6 kg in both hands), the only access to the wires is the J1 tube's bottom end inside the closed base, where the bundle later ties to P18 under the plate. The manual does not say where the bare ends come out, who keeps them taut, or how much slack to pull through first. The module-2 manual never mentions the P18 tie at all (module 1 defers it to "module 3"), although the M2 motor and switch wires also cross J1. | `m2_manual.tex:146–150`; `m1v4_assembly.tex:136` | Write the concrete action: "before mixing, pull the bare ends out at <exit> until the hub end is snug in the chamber; tape them to the desk under tension; lower Q01; the tape keeps them centred". Name the step that ties them at P18 (or say module 3 does it, for all J1 wires). | Saves a second pair of hands / one glued bundle (E5) |
| X7 | Note | **Tile for the sled inserts: PETG sticks to glass-glazed tiles.** The method is sound (6.0 plate vs 5.7 insert; the tile closes the through hole, so the melt fills the knurl and cannot bulge onto the spar 1.5 mm below). But molten PETG bonds hard to glass/glaze (the reason glass print beds need a release agent), so a pulled-off skin can tear the underside. | `m2_manual.tex:73–75`; `build_parts.py` E2-exception check | "Put a strip of baking paper or masking tape on the tile" (or prefer the steel ruler). Also note G4: the 0.3 mm margin is ±0.1 by layer quantisation, and an insert that bottoms on the tile ends ≤ 0.1 proud (harmless: the rail screws pull it down). | Avoids 1 re-print of Q09 (rare) |
| X8 | Note | **Minor text gaps.** (a) Tools list (manual §Tools) still lists only the bottle; add "small freezer bag + coins or rice" (it is in the BOM). (b) Step C: "give it a push: it swings". Add "let it come to rest before checking the paper strips". (c) The assembly check "J1 limits = the hard stops" compares J1_FC with itself (bookkeeping only). The physical mapping is safe because module 1 [7] puts the dog on the −60 pad at FreeCAD +60 and the new glue-line check uses the same rotation, but the limit line by itself cannot fail. (d) The params comment says the right bin needs J1 159.2°, the code gives 159.3° (left −39.0, not −38.9). | `m2_manual.tex:53, 96–97`; `build_assembly.py` [3]; `params.py` J1 soft_deg comment | Text edits. | ~5 min |

Checked and found right (no finding): the M1 arrow (240°) and the assembly glue check (engraved floors of both CADs; fails if
either formula or either mark moves). Back-reach hull model (`y_min` matches the CAD bounding box at J1 100 / J2 70 to 0.1 mm;
fails if the hull is wrong). Homing argument direction (J1 runs down to −45 and needs f non-decreasing: correct). Joint-linear
paths between all commanded poses stay inside the wall (below). Step G balance robust to pad placement (below). Fork ranges and
check [16] (it found the stage-1 prong clash, so it can fail). M6 E2 check (fails below insert + 0.3). Bottle/bag hang
clearances. Module-1 placement text 21/41 cm = 400/603 − 190.

## Re-derived numbers

**Commanded poses (L1 = L2 = 300, elbow +1; J1 = 90 − t1).** Right bin centre (295, −47.5): r² = 89 281;
cos J2 = (89 281 − 180 000)/180 000 = −0.504 → **J2 120.3°**; t1 = atan2(−47.5, 295) − atan2(300 sin 120.3, 300 + 300 cos 120.3)
= −9.15 − atan2(259.0, 148.7) = −9.15 − 60.1 = −69.3° → **J1 159.3°** (≤ soft 160; 0.7° spare). Left bin: J1 321.0 → −39.0°.
Tray picks (±290, 120): J1 126.0 / −9.1, J2 116.9. Near-right board corner (207, 100): J1 131.7, J2 134.9 (max J1 of all
361 board points = 131.7 < 135, where f starts to rise). Far corners (±207, 550): J2 23.3, J1 32.3 / −9.0.

**366 mm back reach.** At the right bin drop L1 points at polar −69.3°: elbow (106.0, −280.6). L2 points at −69.3 + 120.3 =
51° (forward), so the reach comes from the J2 end of L1 and the L2 root: −280.6 − ≈ 85 mm of hardware ≈ −366. Consistent with
the hull model, which the CAD checks. Wall = 400 − 3 = **397**; margin 31 mm. Placement 400 − 190 (base back edge) = **210 mm**.

**603 mm hard-stop box.** J1 178.2 (170 + 8.2), J2 15: L1 polar −88.2 → elbow (9.4, −299.9); L2 polar −73.2 → head centre
(9.4 + 86.7, −299.9 − 287.2) = (96, −587); + head radius ≈ 16 → **−603**. Manual: 603 − 190 = 413 → "41 cm" ✓.

**Back-wall table / paths.** `back_wall.json`: f = 15 up to J1 135, then 23.5, 32.5, 41.0, 49.0, 56.5 at 140…160 (5 of 43 steps
restrict, non-decreasing ✓). Joint-linear interpolation between every pair of the 361 board points, 4 tray/bin poses and park
(50 samples each, f taken at the next 5° step up): minimum J2 − f = **+8.3°** (at the far-left corner end, f = 15). The only
commanded poses with J1 > 135 are the right bin drop (J2 120.3) and park (J2 160), both ≥ 63° above f there. So the paths stay
inside the wall. The firmware's per-sample check is a backstop, not the only guard.

**Homing.** Running J1 down from J1₀ at constant J2 ≥ f(J1₀) stays inside iff f(J1) ≤ f(J1₀) for J1 < J1₀, i.e. f
non-decreasing (checked on a 1° grid from −45 to 160). Correct and sufficient for starts inside [−45, 160] with J2 held. Not
covered: starts above 160 (X5).

**240° arrow.** L1 at J1 −60: polar 90 − (−60) = 150; Q01 line at +90 in the L1 frame → **240°** from +X. "Counter-clockwise
from above" = J1 negative (J1 positive is +Y → +X, clockwise) ✓. Module 1 [7] puts the dog on the −60 pad at FreeCAD +60
(rotation −J1) ✓. The arrow at r 48–63 lies outside Q01's ±41 hub at x 0, so it is visible at the glue pose.

**Balance windows** (pad triangle r, pads at 0/120/240 in the L1 frame; margin 5 mm; hang y 0). Triangle x band: CG x ≥ −r/2 + 5
and ≤ r − 5/sin 30 (= r − 10).
- Step C: m 0.769 kg, CG (116.8, −3.6), r 26.35 → x band −8.2…16.4. w_lo = 0.769 (116.8 − 16.35)/(16.35 + 216.8) = **331 g** (x only);
  y-limited to 355. w_hi = 0.769 (116.8 + 8.18)/(216.8 − 8.18) = **461 g** → 460. Scan reproduces **355–460** ✓ (hang −216.8).
  With the Step C hang at the wall hole (x −199): **385–500 g** (X2).
- Step G: m 1.603, CG (39.9, −2.7), r 29.5 → x band −9.75…19.5. w_lo = 1.603 (39.9 − 19.5)/(19.5 + 216.8) = **138 g** (x
  only), y-limited to 175; w_hi = 1.603 (39.9 + 9.75)/(216.8 − 9.75) = **384 g** → 380. Scan **175–380** ✓. Pad set
  rotated ±10…60° from the "one pad under the centre line" instruction: windows 150–440 g, never under 160 g wide, so a
  sloppy pad placement does not matter.
- Hang heights: Step G 164.5 − 30 − 100 = **34 mm** ≥ 20 ✓. Step C 212 mm beyond the edge − 35 = 177 ✓ (wall hole: 159 ✓).
  Step G hang point in the base frame: 217 mm at polar 330° = (188, −108), 73 mm outside the base side (x 115), clear of the
  clamps (x 85…115, y −205…−175); over the desk (y > −190) ✓.
- Step C tipping over the table edge (x −5): at w = 460 the L1+bottle CG is at x −8.2 (3.2 mm past the edge). The bar
  (≈ 189 g, CG x ≈ 150) gives a restoring 29 kg·mm vs 3.9 → stable without clamping the bar ✓.

**Forks.** st2: Lw 15.74, steps −11…+9 → 21 tines, 15.74 − 2.2 = **13.54** … 15.74 + 1.8 = **17.54** ✓ (≥ block margin 9.0).
st1: Lw 19.33, −8…+7 → 16 tines, **17.73 … 20.73** ✓. Fill weights 4674 / 2864 g = macros ✓.

**Tip clearances** (X1): st2 deepest tip −171.8, + 0.5 = −171.3 vs pocket bottom −171.1 → 0.2 mm spare. st1: 5.9 − 1.6 − 1.0
= 3.3 mm ≥ 1.0.

**E2 exception.** Plate 6.00 − insert 5.70 = 0.30 ≥ 0.3 (exactly at the limit; ±0.1 by G4).

## Builder-time and sourcing pass

- Freezer bag: free, any kitchen; a 10 cm roll holds 380 g of coins or ≈ 450 ml of rice ✓. Add it to the Tools list (X8a).
- Forks from above: one direction, the same motion for both stages ✓. 7 printed pieces ≈ 6 h of machine time, not builder time.
  The author's later idea (one mm-grid fork set for J1 + J2, ≈ 38 tines instead of 71) is worth keeping for after v1.0.
- Step G wire threading: it is the one step that needs a third hand while the epoxy pot life runs, and the text has no
  concrete action for it (X6). Irreversible if glue gets on the bundle.
- Tile for the inserts: about 1 min, no new tool. Add the release layer (X7).
- No new purchases beyond the bag; nothing hard to source.

## Author response

All eight answered in one cleanup item (no printed part changed; the J1 build exports one more value). Release gate: no Blocker or Major open in m2release or m2fix.

| ID | Status | What changed |
|---|---|---|
| X1 | Closed | Premise corrected (head held by the spring, nut in the slide). The check now moves the shank to the deepest tip, `-fork_lo × step + OP_SLIDE` (st2 +4.2 → tip x −171.8, st1 +2.6 → −146.2), lengthened by 0.5/1.0 mm: touches nothing. Without the st2 pocket it would hit the stage-1 wall (face x −173.5), so it can fail. l1drive_v1 text corrected. |
| X2 | Closed | Step C hang point = Q01 tail-wall hole (x −197): window 385–505 g, manual 390–500 g. Window edges for the manual now rounded inward to 10 g (Step G 180–380 g), so a printed number is never outside. Manual: string through the jack-screw hole, the screws come in Step D. |
| X3 | Closed | (a) j2_v4 circle-model window check and its value removed (baseline: 1 check, 1 value removed); its mutation in tests/config.py replaced by a note: the CAD check 'Step G' is the one source and fails for pads too close. (b, c) D56 texts say bag/bottle with the window from the CAD checks. (d) docs/design/95: arrow at 240°. (e) Module-1 manual: `\MvBackFree` 21 cm, `\MvBackStop` 42 cm from back_wall.json (`base_back_mm` 190 added). |
| X4 | Closed | J1 build exports `geom.stop_overtravel_deg` (8.9°, max of pad deflection and stall overtravel); the system sweep reads it: J1 −68.9…178.9°, minimum 3.6 mm (limit 3.0) at J1 −68.9°, J2 163°. Hard-stop reach 604 mm. |
| X5 | Closed | Homing check runs to J1_HI 178.9° (f 15.0…79.0°, never falls). New check 'folded arm inside the back wall at any J1': 374 mm vs 397. docs/design/60 §5: J2 driver enabled and holding while J1 homes. |
| X6 | Closed | Step G: tape the bare ends and the hose end into one slim bundle, push it down until the hub end is snug; the rest hangs inside the base. The glue is on the outside of the tube, so the only risk is glue over the top edge: lower-half rule. P18 tie named: module 3 (wiring), with all J1 wires. |
| X7 | Closed | Baking paper on the tile, or a steel ruler; added to the tools list. |
| X8 | Closed | (a) Bag, loop and baking paper in the tools list. (b) "let it come to rest before you check". (c) Noted: the J1 limit line is bookkeeping; the glue-line check carries the mapping. (d) Fixed by the J1 sweep numbers in the report (159.3°). |

