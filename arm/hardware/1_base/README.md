# hardware/1_base — module 1: base + J1 joint (design v4.2)

| File | What it is |
|---|---|
| `base_parts.py` | The geometry and **source of truth**: one function per printed part, `build()` draws every part, bought part and tool into the document "Base". Every number from `hardware/lib/params/`, `analysis/j1_v4.py` or `analysis/j1deck_v1.py` |
| `base_checks.py` | The checks [1]–[8] on that document (interference, J1 sweep, home cam, gaps and key paths, insertion paths, print size and overhangs, hard stops, single source) |
| `build_parts.py` | Runs both, then exports: `Base.FCStd`, `step/`, `stl/` (print orientation), `check_report.txt`, `parts.json` (BOM, manual), `j1_fixed_envelope.brep` (for the whole-arm sweep) |
| `build_assembly.py` | The module with every screw and insert drawn: `Base_assembly.FCStd`, `check_assembly.txt`, `assembly_hardware.json` |
| `render_assembly_steps.py`, `render_exploded.py` | Pictures for the build guide (FreeCAD GUI, after the build) |
| `check_report.txt`, `check_assembly.txt` | Output of the last run (must end in `RESULT: ALL CHECKS PASS`) |
| `*.FCStd`, `step/`, `stl/`, `*.json`, `*.brep` | Generated; never edit by hand |

Run from `arm/` (see `../README.md`):
```sh
freecadcmd -c "import runpy; runpy.run_path('hardware/1_base/build_parts.py', run_name='__main__')"
```
In the FreeCAD GUI, use the same `runpy` line in the Python console. Changed modules are reloaded on every run.

What the parts are and what they do: see the docstring of `base_parts.py`. How to build them: see
[the build guide](../../docs/guides/1_base/). How the code is organised: see [CONTRIBUTING.md](../../CONTRIBUTING.md).
