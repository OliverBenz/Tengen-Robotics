"""Module 4 (front Z head, with the module-3 L2 spars): build the parts, check them, export them.

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/4_head/build_parts.py', run_name='__main__')"
Checks only:     GOARM_NO_EXPORT=1 freecadcmd -c "import runpy; runpy.run_path('hardware/4_head/build_parts.py', run_name='__main__')"
In the FreeCAD GUI: the same runpy line in the Python console (the document "Head" opens).

  head_parts.py    the geometry: one function per part, build() files them all in the document "Head"
  head_checks.py   the checks [1]..[8]; the build passes when the report ends "RESULT: ALL CHECKS PASS"
  build_parts.py   this script: build, check, export

Exports (skipped with GOARM_NO_EXPORT): STEP + STL per printed part and tool (STL in print orientation), Head.FCStd,
check_report.txt, parts.json and the shopping list docs/guides/orders/module4_shopping.csv.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))                                    # arm/
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh  # noqa: E402
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
fresh.forget("head_parts", "head_checks")
import head_checks  # noqa: E402
import head_parts  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402
from head_checks import PRINT_ORIENT  # noqa: E402
from head_parts import DOC, SPAR_L  # noqa: E402

EXPORT = os.environ.get("GOARM_NO_EXPORT") is None


def export(m, c):
    """Write every output file of module 4 (see the module docstring) from PartsDoc m and its check results c."""
    PRINTED, doc, REPORT = m.printed, m.doc, c.report
    import Mesh  # noqa: E402
    import MeshPart  # noqa: E402
    for d_ in ("step", "stl"):
        os.makedirs(os.path.join(HERE, d_), exist_ok=True)
    for o in PRINTED:
        o.Shape.exportStep(os.path.join(HERE, "step", o.Name + ".step"))
        sh_ = o.Shape.copy()                                          # STL in its print orientation, resting on Z = 0
        (ax_, an_), _ = PRINT_ORIENT[o.Name]
        sh_.rotate(V(0, 0, 0), ax_, an_)
        sh_.translate(V(-sh_.BoundBox.Center.x, -sh_.BoundBox.Center.y, -sh_.BoundBox.ZMin))
        MeshPart.meshFromShape(Shape=sh_, LinearDeflection=0.02, AngularDeflection=0.2).write(os.path.join(HERE, "stl", o.Name + ".stl"))
    doc.saveAs(os.path.join(HERE, DOC + ".FCStd"))
    open(os.path.join(HERE, "check_report.txt"), "w").write("\n".join(REPORT) + "\n")
    print(f"saved {DOC}.FCStd, {len(PRINTED)} STEP + STL, check_report.txt")
    HW = head_parts.hardware()
    with open(os.path.join(ROOT, "docs", "guides", "orders", "module4_shopping.csv"), "w", newline="") as f_:
        w_ = csv.writer(f_)
        w_.writerow(["sub-assembly", "item", "spec", "qty", "unit_eur", "total_eur"])
        for row_ in HW:
            w_.writerow(list(row_) + ["", ""])
    json.dump(dict(source="hardware/4_head/build_parts.py", spar_L=SPAR_L,
                   printed=[dict(name=o.Name, g=round(o.Shape.Volume / 1000 * 1.27 * 0.55), orient=PRINT_ORIENT[o.Name][1]) for o in PRINTED]),
              open(os.path.join(HERE, "parts.json"), "w"), indent=1)


if __name__ == "__main__":
    m_ = head_parts.build()
    c_ = head_checks.run_checks(m_)
    if EXPORT:
        export(m_, c_)
