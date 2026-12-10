"""Module 2 (link L1 + elbow J2 + tail drive, CAD v1): build the parts, check them, export them.

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/2_elbow/build_parts.py', run_name='__main__')"
Checks only:     GOARM_NO_EXPORT=1 freecadcmd -c "import runpy; runpy.run_path('hardware/2_elbow/build_parts.py', run_name='__main__')"
In the FreeCAD GUI: the same runpy line in the Python console (the document "Elbow" opens).

  elbow_parts.py    the geometry: one function per part, build() files them all in the document "Elbow"
  elbow_checks.py   the checks [1]..[16]; the build passes when the report ends "RESULT: ALL CHECKS PASS"
  build_parts.py    this script: build, check, export

Exports (skipped with GOARM_NO_EXPORT): STEP + STL per printed part and tool (STL in print orientation), Elbow.FCStd,
check_report.txt, mass_props.json, parts.json (BOM and manual, tools/docgen) and l1_under_envelope.brep (the module-2
parts under and around L1, for the whole-arm sweep in hardware/system).
"""
import hashlib
import json
import os
import sys

import Part

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))                                    # arm/
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh  # noqa: E402
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
fresh.forget("elbow_parts", "elbow_checks")
import elbow_checks  # noqa: E402
import elbow_parts  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402

EXPORT = os.environ.get("GOARM_NO_EXPORT") is None
DOC = elbow_parts.DOC
ENV_PARTS = ["Q02_J2_floor_block", "Q15_J2_home_switch_bracket", "V_J2_home_switch_KW11", "Q16_L1_cable_duct", "Q17_L1_duct_lid",
             "Q19_L1_hub_cover", "Q20_J2_lower_tie"]                                    # L1 frame; the system model's simplified L1 lacks these


def export(m, c):
    """Write every output file of module 2 (see the module docstring) from PartsDoc m and its check results c."""
    PRINTED, PRINT_ORIENT, objs, doc, REPORT = m.printed, c.print_orient, c.objs, m.doc, c.report
    MASS_OUT, PARTS_OUT = c.mass_out, c.parts_out
    import Mesh  # noqa: E402
    for d_ in ("step", "stl"):
        os.makedirs(os.path.join(HERE, d_), exist_ok=True)
    for o in PRINTED:
        o.Shape.exportStep(os.path.join(HERE, "step", o.Name + ".step"))
        sh_ = o.Shape.copy()                                          # STL in its print orientation, resting on Z = 0 (D66)
        r_ = PRINT_ORIENT[o.Name][0]
        if r_:
            sh_.rotate(sh_.BoundBox.Center, r_[0], r_[1])
        bb_ = sh_.optimalBoundingBox()
        sh_.translate(V(-bb_.Center.x, -bb_.Center.y, -bb_.ZMin))
        import MeshPart  # noqa: E402
        MeshPart.meshFromShape(Shape=sh_, LinearDeflection=0.02, AngularDeflection=0.2).write(os.path.join(HERE, "stl", o.Name + ".stl"))
    doc.saveAs(os.path.join(HERE, DOC + ".FCStd"))
    _envp = os.path.join(HERE, "l1_under_envelope.brep")            # real module-2 parts under/around L1 for the whole-arm sweep (parts/system)
    Part.makeCompound([objs[n].Shape for n in ENV_PARTS]).exportBrep(_envp)
    REPORT.append("l1_under_envelope.brep sha256 " + hashlib.sha256(open(_envp, "rb").read()).hexdigest())
    open(os.path.join(HERE, "check_report.txt"), "w").write("\n".join(REPORT) + "\n")
    json.dump(MASS_OUT, open(os.path.join(HERE, "mass_props.json"), "w"), indent=1)
    json.dump(PARTS_OUT, open(os.path.join(HERE, "parts.json"), "w"), indent=1, ensure_ascii=False)
    print(f"saved {DOC}.FCStd, {len(PRINTED)} STEP + STL, check_report.txt")


if __name__ == "__main__":
    m_ = elbow_parts.build()
    c_ = elbow_checks.run_checks(m_)
    if EXPORT:
        export(m_, c_)
