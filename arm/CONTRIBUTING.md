# Working on the code

How the code of the arm is organised, and how to change it without breaking it. The design rules (budget,
buildability, an independent review per module) are in [AGENTS.md](../AGENTS.md). The decisions behind the design are
in [docs/design/](docs/design/README.md).

## Start here

1. Install Python 3.11+ and [FreeCAD 1.1](https://www.freecad.org/downloads.php). The scripts call its command-line
   program as `freecadcmd`; if yours is named differently (`FreeCADCmd`, or inside an AppImage), put a `freecadcmd` link
   to it on your PATH.
2. From `arm/`, run `python3 tests/run_tests.py`: the fast suite needs no FreeCAD and shows that your checkout is sound.
   Then `python3 tests/run_tests.py --cad` builds every module in FreeCAD.
3. Look at a model: open `hardware/<module>/<Name>.FCStd` in FreeCAD (or the STEP files in `hardware/<module>/step/`).
4. Read one module's code: the docstring of `hardware/2_elbow/elbow_parts.py`, then one part function, then follow a
   `GEO["..."]` key into the calculation in `analysis/` that sets it.

Changes come as pull requests. Please open an issue first for anything larger than a fix. A change to a module's
design or calculations gets an independent review before it is printed (`docs/reviews/`).

## How the pieces fit together

```
hardware/lib/params/  ──►  analysis/*.py  ──►  hardware/<module>/build_parts.py  ──►  STEP, STL, *.FCStd, parts.json
 (every number of a        (calculations:       (geometry + checks, in FreeCAD)        │
  bought part or a fit)     loads, belts,               │                              ▼
         │                  speed; GEO dicts            ▼                       tools/docgen/  ──►  docs/guides/
         │                  for the CAD)        hardware/<module>/build_assembly.py      (BOMs, build guides,
         └─────────────── also read directly    (every screw and insert drawn)            order lists)
                          by the CAD                    │
                                                        ▼
                                                hardware/system/  (the whole arm: links, joints, range of motion)
```

- **One source per number.** Dimensions of bought parts, print fits and the arm layout live in `hardware/lib/params/`.
  A calculation that fixes a geometry publishes it as a `GEO` dictionary (`j1_v4.GEO`, `j2_v4.GEO`, `l1drive_v1.GEO`,
  `zhead_v1.GEO`), and the CAD reads it from there. A number typed into a CAD script is a layout choice, with its reason
  in a comment.
- **Outputs are generated.** `.FCStd`, STEP, STL, `check_report.txt`, `parts.json`, the reports in `analysis/results/`
  and the HTML guides are written by scripts. Never edit them by hand: change the script and run it again.
- **The tests watch the chain.** `tests/` re-runs the calculations, builds every CAD script headless and compares the
  results and the geometry with a committed baseline ([tests/README.md](tests/README.md)).

## Folders

| Folder | What it holds |
|---|---|
| `hardware/lib/params/` | `printer.py` (print behaviour, coupon corrections), `vendor.py` (bought parts), `fits.py` (printed fits, bond ribs), `layout.py` (arm and table), `masses.py` |
| `hardware/lib/cadlib/` | Shared geometry: `shapes.py` (boxes, cylinders, rings), `gt2.py` (pulleys, belts), `features.py` (seats, ribs, teardrops, threads, text), `printcheck.py` (overhang scan, print mass), `parallel.py` (checks spread over FreeCAD worker processes) |
| `hardware/lib/` | `partsdoc.py` (the document of one module), `hwlib.py` (screws, washers, nuts, inserts for the assemblies), `fresh.py` (reload the inputs in a running FreeCAD) |
| `hardware/<module>/` | One folder per module: `1_base`, `2_elbow`, `4_head`, `5_electronics`, plus `test_print` (fit coupon) and `system` (whole arm); `layout/` and `integration_v1/` are history (`integration_v1` still supplies the arm masses to `analysis/arm_v1.py`). Each module folder has a README listing its files |
| `analysis/` | The calculations and their results ([analysis/README.md](analysis/README.md)) |
| `tools/` | `docgen/` (BOMs, guides, order lists), `cadbuild.py` (one CAD build with a short report; full log in `tools/.logs/`), `run_physics.py`, `fcq.py` |
| `tests/` | The test suite and its baseline |

## A module's CAD

Modules 1, 2 and 4 split their parts build into three files (the smaller scripts keep the same parts in one file):

| File | Contents |
|---|---|
| `<name>_parts.py` | Inputs and shared positions at the top; helpers; **one function per printed part** that returns its shape; `add_*()` functions for groups of bought parts and tools; `build()`, which files everything in the document in a fixed order and returns a `PartsDoc` |
| `<name>_checks.py` | The checks on that document. Each check logs a line with its verdict (`OK`, `FAIL`, or a named state such as `BLOCKED`) and its numbers; the report ends `RESULT: ALL CHECKS PASS` |
| `build_parts.py` | The script you run: builds, checks, exports |
| `build_assembly.py` | Imports `<name>_parts`, calls `build()` and adds every screw, washer and insert; its own checks (thread length, clashes) |

The parts file draws the parts and computes the data that the checks and the assembly need (screw plans, hole lists).
It never runs the checks or writes files. That way `build_assembly.py`, the system model and a test can reuse the
geometry without running the checks again.

**Names** of bodies in a module document say what they are: the module letter for printed parts (`P..` module 1,
`Q..` module 2, `H..` module 4, `E..` module 5), `V_..` bought parts, `X_..` interface stubs to another module, `HW_..`
screws and inserts drawn by an assembly script, `C_..` component boxes. Tools (fixtures, gauges) are `T..` in module 2
and carry the module letter elsewhere (`P21_tool_..`, `H08_glue_stand`); what makes a body a tool is the group `Tools`.
Checks find parts by these prefixes.

**Frames.** Module 1 draws in the base frame (J1 axis = Z, origin on the shell underside), module 2 in the L1 frame (J1
axis = Z, x along L1, J2 at x = L1), module 4 in the L2 frame (x along L2 from the J2 axis). Each parts file states its
frame in its docstring.

**Checks must be able to fail.** A check compares a measured value with a limit taken from the design, not a value that
happens to pass. An allowance (an intended contact, a screw in a vendor thread) names both parts and, where it can, caps
the volume, so a part in the wrong place still shows up.

## Running

From `arm/`:

```sh
python3 tools/cadbuild.py hardware/2_elbow/build_parts.py            # checks only, short report
python3 tools/cadbuild.py hardware/2_elbow/build_parts.py --export   # also writes STEP, STL, FCStd, reports
```

The test commands and their run times are in [tests/README.md](tests/README.md#run). A CAD script runs inside FreeCAD
with `runpy`, because it needs `__file__`:

```sh
freecadcmd -c "import runpy; runpy.run_path('hardware/2_elbow/build_parts.py', run_name='__main__')"
```

Put `GOARM_NO_EXPORT=1` in front to run the checks without writing anything. In the Python console of the FreeCAD
GUI, change to `arm/` first (the paths are relative to it):

```python
import os, runpy; os.chdir("/path/to/Tengen-Robotics/arm")
runpy.run_path("hardware/2_elbow/build_parts.py", run_name="__main__")
```

Each run loads `params`, `cadlib` and the calculations again (`fresh.forget_inputs()`), so edits show without restarting
FreeCAD.

Build order: modules 1 → 2 → 4 → 5, then `system/`. Module 2 checks against `1_base/Base.FCStd`, and the head reads
`2_elbow/parts.json`. In each module, run `build_parts.py` with `--export` before `build_assembly.py`, because the
assembly and the docs read what the parts build exported.

## Making a change

1. Change the input where it lives: `params`, a calculation, or the part function.
2. Run the module's `build_parts.py`; every check must pass. If a check fails, fix the design, not the check. A changed
   limit needs a reason in the comment beside it and, for a design decision, an entry in
   [docs/design/91_decisions.md](docs/design/91_decisions.md).
3. If the parts or the hardware changed: export (`--export`), run `build_assembly.py`, then the documents with
   `tools/docgen/module1_bom_v4.py`, `module2_bom.py`, `order_list.py` and `full_guide.py`, in that order (`GENERATORS`
   in `tests/config.py`).
4. Run `python3 tests/run_tests.py --cad`. `python3 tests/baseline.py diff` lists what moved against the baseline; when
   the change is intended, `python3 tests/baseline.py accept` and say why in the commit message.
5. Later modules read the committed files of earlier ones (the system reads every module's assembly), so export each
   module that changed, in build order, and run `--cad` once more: its committed-files check goes red on a missing
   export.

A new part needs:
- a function in `<name>_parts.py` and one `add(...)` line in `build()`, in the group `Printed` (or `Tools`), so the
  print checks and the STL export pick it up;
- its print orientation in the checks: `PRINT_ORIENT` in `base_checks.py` (by name prefix) and `head_checks.py` (by
  name), `print_orient()` in `elbow_checks.py`; a part without one fails the build;
- a step in the module's build guide (`tools/docgen/<module>_guide.py` names the parts it shows);
- the CAD baseline moves: accept it as in step 4.

For a new calculation, see [analysis/README.md](analysis/README.md#how-a-calculation-is-built). Every new check there
needs a mutation test.

## Style

- Python 3.11+, standard library only outside FreeCAD (the old `analysis/arm_v1.py` still uses numpy). New code keeps
  lines to 120 characters.
- Every module and every function that is not obvious has a docstring: what it makes and from which source.
- Units: the CAD and `params` work in millimetres and degrees; the calculations in SI units inside, with the reports in
  mm, MPa and N·m ([analysis/README.md](analysis/README.md)).
- Comments say why. They cite the decision (`D56`), review finding (`m2pre L19`) or lesson (`E30`) behind a
  number.
- Licences: Python, shell and firmware sources (and everything in a `firmware/` or `software/` folder) are
  AGPL-3.0-only, everything else CERN-OHL-S-2.0, by path in
  [REUSE.toml](../REUSE.toml). New files need nothing extra.
