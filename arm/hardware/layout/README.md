# hardware/layout — rough layout model

This folder is history: the first layout and reach check (D26). The current layout values live in `params.ARM` and
`params.LAYOUT`.

| File | What it is |
|---|---|
| `build_layout.py` | Parametric script and **source of truth**: it builds the model, prints the layout checks and saves the .FCStd |
| `GoArm_Layout.FCStd` | Generated model. Don't edit it by hand: change the script and run it again |

Run it in the Python console of FreeCAD (or through the MCP `execute_code` tool):
```python
import runpy; runpy.run_path('hardware/layout/build_layout.py', run_name='__main__')
```
Results and their interpretation are in `docs/design/21_layout.md`.
