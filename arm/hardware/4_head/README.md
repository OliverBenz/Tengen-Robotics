# hardware/4_head — module 4: front Z head, with the module-3 L2 spars (CAD v1)

| File | What it is |
|---|---|
| `head_parts.py` | The geometry and **source of truth**: one function per printed part, `build()` draws every part, bought part and tool into the document "Head"; `hardware()` gives the shopping-list rows. Every number from `hardware/lib/params/` or `analysis/zhead_v1.py`; the L2 spar length from both sockets (module 2's `parts.json`) |
| `head_checks.py` | The checks [1]–[8] on that document (print size, interference, seats, spars and glue stand, Z stroke sweep, touch-down sensor, plunger insertion, hose and key paths, overhangs) |
| `build_parts.py` | Runs both, then exports: `Head.FCStd`, `step/`, `stl/` (print orientation), `check_report.txt`, `parts.json`, `docs/guides/orders/module4_shopping.csv` |
| `build_assembly.py` | The head with every screw, washer and insert drawn: `Head_assembly.FCStd`, `check_assembly.txt`, `assembly_hardware.json` |
| `check_bench_parts.py` | Re-checks the head with the kit parts of the bench test in place of the design's vendor bodies (reads `Head.FCStd`) |
| `render_assembly_steps.py` | Pictures for the build guide (FreeCAD GUI, after the build) |
| `*.FCStd`, `step/`, `stl/`, `*.json`, `*.txt` | Generated; never edit by hand |

Run from `arm/` (see `../README.md`):
```sh
freecadcmd -c "import runpy; runpy.run_path('hardware/4_head/build_parts.py', run_name='__main__')"
```
In the FreeCAD GUI, use the same `runpy` line in the Python console. Changed modules are reloaded on every run.

What the parts are and what they do: see the docstring of `head_parts.py`. How to build them: see
[the build guide](../../docs/guides/4_head/). How the code is organised: see [CONTRIBUTING.md](../../CONTRIBUTING.md).
