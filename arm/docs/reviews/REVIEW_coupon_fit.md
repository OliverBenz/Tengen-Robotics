# Review: fit-coupon calibration (params.DELTA from plate 1), 2026-12-08

Scope: `hardware/lib/params.py` (DELTA, cad, bond_ribs, bond_ribs_boss, rib_tip), `analysis/coupon_fit.py`, `analysis/results/coupon_fit.txt`,
readings in the builder's measuring sheet plate 1 (A–D). Independent reviewer, scoped (D63 hobby grade).

Re-derivation: all readings match the feedback sheet. Every mean, comp, full DELTA, rib-height loss (0.113 / 0.087 per side) and all
seven prediction values in `coupon_fit.txt` re-computed by hand: no arithmetic or sign error. CAD references are right
(A tips 47+0.08+0.15 = 47.23, D tips 35−0.08−0.05 = 34.87). Downstream FIT windows with the new DELTA (printed = cad − comp_measured):
journal_6808 +0.08 (want 0…0.16), journal_51108 −0.08 (−0.16…0), seat_6808 +0.13 (0…0.20), socket_16/20 +0.18, bond_25 bore +0.88,
bond_608_od bore +0.48, bond_6807_id band −0.53, pusher_bore +0.48, seat_6807_slide +0.03…+0.13: all inside their windows.
`rib_tip()` (crush-rib seats) moves by −0.30 but has no caller any more: no effect.

| ID | Severity | Finding | Suggested fix |
|---|---|---|---|
| C1 | Major | **D band rib tips: centring not shown, and the ✋ hand tests are empty.** D tip readings are bimodal (4 × 34.54–34.67, 2 × 35.02/35.05). The check uses the mean (34.83 predicted → 0.17 loose) and the max (35.14 → 0.14 press, OK). Without the two high readings the next print is ~34.68: **0.32 loose on Ø** on five ribs while one rib sits 0.14 tight, so the ring is pushed ~0.15 off-centre. Same on A: the loosest tip reading (47.59 − 0.30 = 47.29) is 0.29 loose; some A "tip" readings (47.59) exceed gap readings (47.53), i.e. the knife jaws probably slipped into a gap. Caliper readings over 0.2 mm ribs are this noisy; the ✋ rows (6807 pushed into A1 / over D1: easy / firm / won't go, rocks?) are the direct answer and cost the builder two minutes. | Ask the builder for the four ✋ answers (A1–A3, D1–D3) before re-running the CAD. If D "rocks": raise rib_boss toward +0.08 (worst tip then ~0.20 tight: sand one rib, acceptable under D49). Add a loose-side worst-reading check (tips ≤ 0.25 loose) to coupon_fit.py so the script reports it. |
| C2 | Minor | **rib −0.30 is extrapolated to unmeasured rib bores**: bond_8 (4 ribs r 0.6 on an 8 mm hole_S bore), bond_608_od (F rows empty), bond_25, bond_35. bond_8 tips now CAD 7.93: if small ribs print true (as small holes do, comp +0.15) they print ~7.78 = **0.22 press on a steel pin**, which wipes the glue; with A-like loss they print ~8.01 (fine). | Note in params that rib was measured on Ø47 only; trial-fit the pin / 608 dry before mixing epoxy (assembly step), or give bond_8 its own tip_clear until plate 2 / F is measured. |
| C3 | Minor | **Tall-rib risk (A)**: DELTA rib nearly doubles the CAD rib height (0.185 → 0.335 per side). The prediction assumes the same absolute loss (0.113 / side). If taller ribs print true, tips land at 47.58 − 0.67 ≈ 46.91 = 0.09 press, plus scatter ~0.15. Inside the "hand push" limit, so −0.30 is acceptable, but it is the edge. | Keep −0.30; mention "if A won't go by hand, sand one rib" in the assembly step. No further work. |
| C4 | Minor | params comment says rib tips "land ~0.05 over the mating part"; the script predicts +0.135 on Ø (0.07 radial). | Correct the comment to "~0.13 on Ø". |
| C5 | Minor | **Two consumers ignore the new DELTA convention.** `analysis/print_tolerances.py` computes printed = `P.cad()` + PRINT bias, so a non-zero DELTA now shifts its predicted ranges the wrong way (e.g. band_6807_sand shown 35.18 instead of 35.11; rib tips use hole bias instead of rib). `build_fit_coupon.expect()` uses DELTA[cls] for the D tips with cls "boss", ignoring rib_boss (Expect column 0.02 off). `analysis/j1_v3.py` (superseded) has the same pattern. | Printed = cad − COMP_ASSUMED − DELTA everywhere; for D tips include rib_boss. Re-run print_tolerances.py. |
| C6 | Note | boss +0.07: C3's low reading lands at exactly 35.00 (check passes at the −0.02 limit), but per-part means (35.10 / 35.02 / 35.01 printed) are all ≥ 35.08 after DELTA; the bands are oval (≤ 0.16), so sanding is needed anyway. +0.07 is fine; +0.09 would add margin without breaking journal_51108 (−0.06) or the D press check if rib_boss drops to 0. | Optional. |
| C7 | Note | hole_L 0: right choice. B (−0.03) is the feature where the sign matters (sand bore must print under 47: worst 46.95); A's between-rib −0.13 only changes the glue gap (still 0.48 in the 0.30–0.70 window). | — |
| C8 | Note | Prediction checks are not tautologies: A, C, D move with DELTA; B depends only on data (hole_L = 0) but would fail on a different reading. They all assume a constant per-feature offset (linear model) and omit the loose-side worst case (see C1). | See C1. |

## Author response

| ID | Status | What changed |
|---|---|---|
| C1 | Won't (mitigated) | The D readings are bimodal (four at 34.54–34.67, two at 35.02/35.05): no single rib_boss is both centred on the low ribs and free of a press on the high ones. Kept +0.02 (worst rib a 0.14 hand push, mean 0.17 loose). The ring is glued while the joint is assembled on both bearings, so the bearings, not the ribs, centre it while the epoxy cures; a ≤ 0.15 radial offset of the glue band is filled by the glue (D63 hobby grade). More hand tests were declined (2026-12-06): the caliper readings were judged enough. A loose-side check would fail by construction on bimodal data, so none is added. |
| C2 | Done | `BOND_RIB.no_rib_delta = ("bond_8",)`: the 4 small ribs on the steel pin keep the assumed tips (no DELTA rib). The M2 shaft-in-30T rib allowance is removed again. |
| C3 | Won't | Agreed: keep −0.30. |
| C4 | Done | params comment: tips ~0.13 over the ring, ~0.09 press if taller ribs print true. |
| C5 | Done | `print_tolerances.py` models the assumed printer, so it now subtracts DELTA from `cad()` / `rib_tip()` (printed = cad − COMP_ASSUMED − DELTA). `build_fit_coupon.expect()` (rib_boss) and `j1_v3.py`: Later. The coupon is printed and measured; j1_v3 is superseded. |
| C6 | Won't | +0.07 leaves the lowest C reading at 35.00: a band that small is a slide without sanding, which is still the wanted fit. |
| C7, C8 | Noted | — |

CAD: modules 1 and 2 re-exported with the new DELTA. The glue-rib seats (6807 in P10 and Q05, 608 in P05b/P05c and Q10) accept a CAD rib-tip overlap up to `params.RIB_TIP_CAP` = 2 mm³, because the tips print clear. A seat that is 0.1 mm too small overlaps about 100 mm³ and still fails. Both builds: ALL CHECKS PASS. tests: OK, baseline unchanged.
