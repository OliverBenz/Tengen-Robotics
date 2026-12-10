# CAD gate checklist (a module's printable gate)

The gate passes when the CAD script runs headless-free in FreeCAD with **RESULT: ALL CHECKS PASS**, the review of the
calculations behind it is answered, and the outputs below are committed. Every check must be able to fail (E18): for
each one, write down which wrong geometry would trip it.

## Script structure (keep it, it saves time)
- All dimensions from `arm/hardware/lib/params/` and the physics script's `GEO` (E4); the CAD derives, never re-types.
  Asserts at the top that CAD stack = physics stack (fail fast).
- One `add()` per body with a name in [A-Za-z0-9_] (H5); groups Printed / Vendor / Belts / Interface; rotor list.
- Checks at the end, numbered, each logging value, need and OK/FAIL; `RESULT` line; report file next to the script.
- Exports: STEP + STL per printed part, `.FCStd` saved in the repo, check report. Renders: `render_exploded.py`.

## Checks every module needs
1. **Static interference** between all bodies, with an explicit allow-list of intended contacts (press fits, glue joints,
   screws in holes). Allow-list entries are pairs, never wildcards that hide a whole part.
2. **Motion sweep** of every rotor over its full range incl. the hard-stop overtravel from physics (E9), against all
   stationary bodies and the environment (table edge, clamps, trays).
3. **Load-path contacts** (E18): every face that carries preload or torque is checked as **gap ≤ 0.05 mm** to its
   partner, and the seat face exists (section or face-area check), not a distance ≥ 0.
4. **Clearances:** rotating ↔ stationary ≥ 1.5 mm **at the worst tolerance corner** from physics, not nominal (P9/Z13);
   belts ≥ 2 mm to everything; cable bundle bend radius ≥ the hose minimum.
5. **Insertion paths** (E1): every part slides in along its assembly direction without collision, in the manual's order;
   bearings tested with the rib-tip envelope; nothing captured.
6. **Tool access:** a hex-key or screwdriver cylinder for every screw the builder turns, at the assembly step where it is
   turned (later parts may block it only if the manual says so).
7. **Print checks:** each printed part one valid solid, fits 240 × 240 × 240, has a stated print orientation; walls around
   inserts ≥ 2 mm (E15); insert length ≤ boss depth − 1 (E2); bonded socket walls ≥ 3 mm (Y14); no unsupported precision
   face (B14).
8. **Poka-yoke** (E13): parts that can go on wrong (rotated, flipped) cannot, or the check says why it does not matter.
9. **Single source**: a few asserts that the CAD's key Z values equal the physics `GEO` (these are allowed to be simple
   equalities because they guard against drift; they do not count as functional checks).

## Before "print this" goes to the user
- Full review answered (review_full.md), fit coupon regenerated with the current `params`, coupon results back and
  `params/printer.py` (DELTA) tuned from them.
- Shopping list and budget current; manual chapter steps match the CAD insertion order.
