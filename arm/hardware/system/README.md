# hardware/system — the whole robot (system backlog V1–V4)

| File | What it is |
|---|---|
| `build_system.py` | The whole machine from today's physics (`j1_v4.GEO`, `j2_v4.GEO`, `drivetrain.design()`, `params.ARM`): base + drive deck + J1 v4.2, L1 with the J2 motor on its tail, J2 v4.2, L2, the D46 Z head, board, trays, bins. Interface fidelity. Ghosts at the far corner, the right tray pick and the near row. Concept checks: arm vs base/environment, Z stroke, J2 belt over Q01, L2 over the J2 floor, print size. Headless or GUI; `GOARM_NO_EXPORT=1` skips the save |
| `render_system.py` | Standard views into `docs/guides/full/img/system/system_v1_*.png` (GUI) |
| `build_assembly.py` | The linked whole-robot assembly `Assembly.FCStd`: every module's parts and fasteners, joints, the environment (see below) |
| `check_motion.py` | Range of motion with every part of `Assembly.FCStd`: reach, every target, J1/J2 sweeps, top of stroke (slow: `--slow` in the tests) |
| `check_mass_l2.py` | The L2 side mass and inertia from the CAD against the cycle model |
| `render_assembly.py`, `render_hero.py`, `renderlib.py` | Whole-robot pictures for the guides, and the README scene (`docs/img/sente_*.png`) (GUI) |
| `System.FCStd`, `check_report.txt` | Generated |

State of the system backlog:

- **V2 done:** the Z head at part level (`analysis/zhead_v1.GEO`, Z stroke sweep check).
- **V3 done:** the J2 drive on L1 (sled + M2 on MGN9C rails, jack screws and springs at the tail wall). Checks:
  carriages on rails, pitch height, travel room, drive clearances.
- **L2/J2 connection done:** the L2 root socket body sits on the J2 rotor (above the upper flange), and the L1 spars sit
  in the Q02 sockets; check `spars seated`.
- **V4 done:** J2 self-collision sweep and J1 × J2 workspace sweep (planner keep-out D57).
- **Backlog from V1:** none open.

## Linked assembly (`build_assembly.py` → `Assembly.FCStd`)

A FreeCAD 1.1 Assembly workbench file with App::Links to the part files (J1: `hardware/1_base/Base.FCStd`; modules 2–4:
this folder's system model as placeholders).

- Bodies and joints: base (grounded), J1 rotor + L1 (revolute, −60…+170°), cage and motor slides (sliders, ±3.75 mm),
  L2 + Z head (revolute J2, 15…163°).
- The rigid-body lists and axes come from the J1 build (`parts.json` "kinematics").
- The checks are in `check_report_assembly.txt`.

Open it in FreeCAD and drag the arm. Close any older open copy of `Base` first, or the parts added since then show as
missing.
