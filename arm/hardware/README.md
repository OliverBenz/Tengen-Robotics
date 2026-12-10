# Hardware

The CAD of Sente, written as Python build scripts for FreeCAD 1.1. Every script builds its parts from
`lib/params/` and the calculation results in `../analysis/`. It runs its checks (interference, range of motion,
insertion paths, tool access, print size) and writes the model files below. The model files are outputs: to change
them, change a script or a parameter and rebuild. The next build overwrites any edits made by hand in FreeCAD.

## Model files

| Folder | Module | FreeCAD | Exports |
|---|---|---|---|
| `1_base/` | 1: base, J1 joint, drive deck | `Base.FCStd` (parts), `Base_assembly.FCStd` (with every screw) | `stl/`, `step/`: 38 printed parts and tools |
| `2_elbow/` | 2: upper arm L1, elbow J2, tail drive | `Elbow.FCStd`, `Elbow_assembly.FCStd` | `stl/`, `step/`: 33 printed parts and tools |
| `4_head/` | 4: Z head (carriage-utility mechanism) | `Head.FCStd`, `Head_assembly.FCStd` | `stl/`, `step/`: 8 printed parts and tools |
| `5_electronics/` | 5: electronics tray | `Electronics.FCStd` | `stl/`, `step/`: the tray |
| `system/` | the whole robot | `Assembly.FCStd` (links the module files, with joints you can move), `System.FCStd` (concept-level model) | `step/Sente_robot.step`: the whole robot in one file |
| `test_print/` | fit coupon (print first) | `Fit_Coupon.FCStd` | `stl/` (STL and 3MF), `step/` |

Module 3 (forearm L2) is two bought aluminium tubes; it is drawn in the whole-robot assembly. The STL files are
already in print orientation, so put them on the plate as they are. Print settings and supports are in the print lists
(`../docs/guides/orders/`).

## Scripts

| Folder | Scripts |
|---|---|
| `lib/` | `params/` (every number the design uses), `cadlib/` (shared geometry), `partsdoc.py`, `hwlib.py`, `fresh.py`: see [CONTRIBUTING.md](../CONTRIBUTING.md#folders) |
| `<module>/` | `build_parts.py`: builds the printed parts, checks them, exports them (in `1_base/`, `2_elbow/` and `4_head/` it runs `<name>_parts.py`, the geometry, and `<name>_checks.py`, the checks); `build_assembly.py`: the module with every fastener; `render_assembly_steps.py`: the pictures of the build guide (GUI) |
| `system/` | `build_assembly.py`: the whole robot, cross-module checks; `check_motion.py`: range of motion with every part; `check_mass_l2.py`: forearm mass against the cycle model; `render_assembly.py`, `render_hero.py`: pictures (GUI); `build_system.py`: concept-level system checks |
| `layout/` | first layout and reach check (history, D26) |
| `integration_v1/` | first whole-machine model; still the source of the arm masses for `analysis/arm_v1.py` |

## Run

From `arm/`:

```sh
python3 tools/cadbuild.py hardware/1_base/build_parts.py --export   # build, check, export; short report
GOARM_NO_EXPORT=1 freecadcmd -c "import runpy; runpy.run_path('hardware/1_base/build_parts.py', run_name='__main__')"   # checks only
```

Build order: modules 1 → 2 → 4 → 5, then `system/`. In each module, run `build_parts.py` (with export) before
`build_assembly.py`. Before committing `Assembly.FCStd`, rebuild `system/build_assembly.py` in the FreeCAD GUI (the same
`runpy` call in the Python console). A headless save stores no view state, so the file would open with everything
hidden.
