# Build guides

Step-by-step guides for building Sente. Open them in any browser; they work offline.

| Guide | Module | What you build |
|---|---|---|
| [**Whole robot**](full/index.html) | 1–5 | All module guides as chapters, in build order, with pictures of the whole robot (every screw drawn). |
| [Base](1_base/index.html) | 1: base and J1 joint | The base with the J1 joint, its stops and the drive deck under the plate. 18 steps; steps 1–11 need no aluminium tube. |
| [Elbow](2_elbow/index.html) | 2: upper arm L1 and elbow J2 | The upper arm, the elbow joint and the tail drive that turns it. 18 steps; steps 1–7 need no aluminium tube. |
| [Forearm](3_forearm/index.html) | 3: forearm L2 | Two glued Ø16 tubes between the elbow and the head. 3 steps. |
| [Head](4_head/index.html) | 4: Z head (carriage-utility mechanism) | Rail, motor, belt and slider; later the suction cup and the touch-down sensor. |
| [Electronics](5_electronics/index.html) | 5: electronics | The tray for the controller, power boards and vacuum parts. 3 steps. |

Every screw is drawn to scale, and every step has CAD pictures.

## Parts

- **[Shopping list](orders/shopping_list.md)** for the whole robot: search terms, shop links and price estimates.
  Per-module order lists with spares: [module 1](orders/module1_order.md), [module 2](orders/module2_order.md).
- **Print lists** (orientation, supports, grams, print settings): [module 1](orders/module1_print.md),
  [module 2](orders/module2_print.md). The STL files, already in print orientation, are in `hardware/<module>/stl/`.
- **Print the fit coupon first** (`hardware/test_print/`): it tunes the fits to your printer before any real part.

## How the guides are made

The guides are generated from the CAD, so they match the printed parts. Do not edit the HTML by hand. For each
module:

1. `hardware/<module>/build_assembly.py` builds the module with every screw, washer and insert, and checks the fits and
   thread lengths (headless).
2. `hardware/<module>/render_assembly_steps.py` renders the step pictures (FreeCAD GUI).
3. `tools/docgen/<name>_guide.py` writes the guide (`base`, `elbow`, `l2`, `head`, `tray`); `tools/docgen/full_guide.py`
   runs them all and joins them into the whole-robot guide.
