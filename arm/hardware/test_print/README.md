# hardware/test_print — fit-test coupon

Print this **before any functional part** (D36, D37). It measures how your printer really prints bearing seats,
journals, sockets and holes. The results tune every part through `hardware/lib/params/`.

- `build_fit_coupon.py` builds the coupon. Run it inside FreeCAD. Every value comes from `hardware/lib/params/` (the
  fits, and the coupon corrections in `params/printer.py`).
  - Checks: valid solids, diameters measured back from the geometry, minimum walls, specimen spacing, bed fit.
  - Writes `check_report.txt`, `specimens.csv`, `stl/*.3mf|stl` and `step/`.
- **v4.2** (reviews B-9, K1–K12): the coupon holds only the fits that the v4.2 robot uses, mated with parts from the
  module 1 order. Joint-critical fits are printed ×3 to show the scatter. Bond ribs come from `params.bond_ribs` /
  `bond_ribs_boss`, the same functions the real CAD calls.
- Plate 1 (print it first; it gates module 1): A1–A3 6807 OD bond-rib bores, B1–B3 6807 OD sand-to-fit bores, C1–C3
  Ø35 sand-to-fit bands, D1–D3 Ø35 bond-rib bands, F1–F3 608 press seats.
- Plate 2: T M34×2 collar stub + N1–N3 nuts (0.2/0.4/0.6), P pusher ring (bore, 3 coil-spring pockets, M3 square-nut
  slot), R 120T ring (scale), E1–E3 Ø25 tube bond bores, G1–G3 GT2 30T on Ø8 bond bores (groove growth), S1/S2 Ø16
  spar sockets, I small holes, M sanding mandrel (a build tool: keep it).
- The measuring sheet is [`measuring_sheet.md`](measuring_sheet.md) (copy it and fill it in). The builder writes it themselves, with "expect as printed" and
  the tuning class on each row.
- Slicer: PETG, 0.2 mm layers, 4 walls, 25 % infill, outer wall first, XY hole compensation 0, elephant-foot
  compensation 0.15 mm, no supports. Use the same settings for all real parts.

## Tuning after measurement

Every `specimens.csv` row names its class (`tune_class`). For each class:

1. compensation = CAD Ø − measured Ø (the mean of all rows of that class, each the average of its ×3);
2. `DELTA[class] = compensation − COMP_ASSUMED[class]`.

All classes use one sign (CAD − measured). `FIT.want` is always printed − mating part.

| Class | Rows | Used by |
|---|---|---|
| `hole_L` | A and E between ribs (••), B, F, P bore, S1, R bore | bearing/tube bores ≥ 20 mm |
| `hole_S` | I, P pockets and nut slot | small holes |
| `rib` | A and E rib tips (•), G Ø8 rib tips | ribs inside bores (`bond_ribs`) |
| `boss` | C, D band (••) and D rib tips (•), T crest, R OD | outer diameters, ribs on bosses (`bond_ribs_boss`) |

- The fit with the real part decides first. If a rib bore "won't go", raise the tip (DELTA_rib +0.05), even if the
  numbers say otherwise.
- The scatter (max − min of the ×3) is compared with `PRINT[*_scatter]`. If it is larger, widen the windows before any
  part prints.
- `THREAD.c_nut` = the smoothest of N1–N3 without "a lot" of wobble. `GT2_GROW` = the best of G1–G3.
- `GT2_SCALE_new = GT2_SCALE × (CAD OD + CAD bore) / (measured OD + measured bore)` from R (the wall biases cancel).
  The belt wrap is a sanity check.
- Re-run `analysis/print_tolerances.py` and every CAD build script (the coupon too).
