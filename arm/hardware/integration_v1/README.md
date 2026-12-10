# hardware/integration_v1 — v1.0 integration model of the whole machine (D42)

This folder is history: the current whole-robot model is in `hardware/system/`. Only `mass_props.json` is still read,
by `analysis/arm_v1.py`.

| File | What it is |
|---|---|
| `build_arm_v1.py` | Source of truth. Imports module 1 (v3.3) as built from the module 1 document of that time (now `../1_base/`), adds L1 + J2 (module 2), L2 (module 3), the front Z head (module 4), base interior (electronics, pump, valve, ballast) and the environment (board, stones, trays, table); runs the integration checks and exports the mass properties |
| `GoArm_v1.FCStd` | Generated model (display pose J1 60°, J2 70°, cup up; ghosts at the far corner and the right tray pick) |
| `check_report.txt` | Check results, incl. the module-1 changes the integration requires (v3.4 backlog) |
| `mass_props.json` | Mass, CG and Izz per moving group (base / L1 incl. J1 rotor / L2 / Z slider), read by `analysis/arm_v1.py` |

The model shows the interfaces only: real-sized solids, bearings, motors and belts, but no teeth, ribs or fit tuning.
The part names Q01–Q13 are provisional; they become module 2–4 part numbers in the detailed design.

Run inside FreeCAD (module 1 must have been built):
```python
import runpy; runpy.run_path('hardware/integration_v1/build_arm_v1.py', run_name='__main__')
```
Then `cd analysis && python3 arm_v1.py`.

## v1.1 whole-machine concept (D44–D51)

`build_arm_v11_concept.py` → `GoArm_v1_1.FCStd`: the checked v1.0 model with the v1.1 changes swapped in (lime green =
new or changed). The changes: J1 v4 core, Q01 glued on the tube, Z head v1.1, the user's 65 mm board, trays forward
with bins behind, 51 mm desk, ghosts at the far corner and the right pick. Concept fidelity, no checks yet.

## v1.1 detail sketch (D46–D51)

`build_concept_v11.py` → `GoArm_v1_1_concept.FCStd`: three scenes.

- Group A: J1 v4 half-section (view Front).
- Group B: the Z head v1.1 (view Front/Right).
- Group C: the table layout with trays forward (view Top).

Concept fidelity only; the checked models follow in the v4/v1.1 build scripts.
