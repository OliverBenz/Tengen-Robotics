# hardware/2_elbow — module 2: link L1 + elbow J2 + tail drive (CAD v1)

| File | What it is |
|---|---|
| `elbow_parts.py` | The geometry and **source of truth**: one function per printed part, `build()` draws every part, bought part and tool into the document "Elbow"; `hardware()` lists the screws and inserts. Every number from `hardware/lib/params/`, `analysis/j2_v4.py`, `analysis/l1drive_v1.py` or `analysis/j1_v4.py` |
| `elbow_checks.py` | The checks [1]–[16] on that document (print size, interference, spar seating, stack, belt, overhangs, Q01 over the base, J2 rotor and cassette, tail drive sweeps and key paths, J2 stops and sweep, home cam, cable path, masses, screw lengths, bonding fixture and balance, feeler forks) |
| `build_parts.py` | Runs both, then exports: `Elbow.FCStd`, `step/`, `stl/` (print orientation), `check_report.txt`, `mass_props.json`, `parts.json` (BOM, manual), `l1_under_envelope.brep` (for the whole-arm sweep) |
| `build_assembly.py` | The module with every screw and insert drawn: `Elbow_assembly.FCStd`, `check_assembly.txt`, `assembly_hardware.json` |
| `render_assembly_steps.py` | Pictures for the build guide (FreeCAD GUI, after the build) |
| `check_report.txt`, `check_assembly.txt` | Output of the last run (must end in `RESULT: ALL CHECKS PASS`) |
| `*.FCStd`, `step/`, `stl/`, `*.json`, `*.brep` | Generated; never edit by hand |

Run from `arm/` (see `../README.md`):
```sh
freecadcmd -c "import runpy; runpy.run_path('hardware/2_elbow/build_parts.py', run_name='__main__')"
```
In the FreeCAD GUI, use the same `runpy` line in the Python console. Changed modules are reloaded on every run.

What the parts are and what they do: see the docstring of `elbow_parts.py`. How to build them: see
[the build guide](../../docs/guides/2_elbow/). How the code is organised: see [CONTRIBUTING.md](../../CONTRIBUTING.md).
