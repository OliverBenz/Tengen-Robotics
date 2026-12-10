"""Module 1 (base + J1 joint, design v4.2): build the parts, check them, export them.

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/1_base/build_parts.py', run_name='__main__')"
Checks only:     GOARM_NO_EXPORT=1 freecadcmd -c "import runpy; runpy.run_path('hardware/1_base/build_parts.py', run_name='__main__')"
In the FreeCAD GUI: the same runpy line in the Python console (the document "Base" opens).

  base_parts.py    the geometry: one function per part, build() files them all in the document "Base"
  base_checks.py   the checks [1]..[8]; the build passes when the report ends "RESULT: ALL CHECKS PASS"
  build_parts.py   this script: build, check, export

Exports (skipped with GOARM_NO_EXPORT): STEP + STL per printed part and tool (STL in print orientation), Base.FCStd,
check_report.txt, parts.json (BOM and manual, tools/docgen/module1_bom_v4.py; rigid bodies for the system assembly) and
j1_fixed_envelope.brep (the stationary parts above the plate, for the whole-arm sweep in hardware/system).
"""
import json
import os
import sys

import Part
from FreeCAD import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))                                    # arm/
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh  # noqa: E402
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
fresh.forget("base_parts", "base_checks")
import base_checks  # noqa: E402
import base_parts  # noqa: E402
from base_parts import (CF, DOC, FORKS, INSERTS, LUG_X, P, PLATE_BOLTS, SCREW_L, SCREW_M4, STOP, STOPS, U, Z, dpt,  # noqa: E402
                        uI, uM, w)
from base_checks import PRINT_ORIENT  # noqa: E402

EXPORT = os.environ.get("GOARM_NO_EXPORT") is None


def export(m, c):
    """Write every output file of module 1 (see the module docstring) from PartsDoc m and its Checks c."""
    PRINTED, ROTOR, TOOLS, objs, doc = m.printed, m.rotor, m.tools, c.objs, m.doc
    OVH_JOBS, OVER, REPORT, log = c.ovh_jobs, c.over, c.report, c.log
    INS = INSERTS
    os.makedirs(os.path.join(HERE, "step"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    import MeshPart  # noqa: E402
    for o in PRINTED:
        o.Shape.exportStep(os.path.join(HERE, "step", o.Name + ".step"))
        sh_, r_ = OVH_JOBS[o.Name]                                    # STL in its print orientation (the shape the overhang
        sh_ = sh_.copy()                                              # scan checked), resting on Z = 0 (D66)
        if r_:
            sh_.rotate(V(0, 0, 0), r_[0], r_[1])
        bb_ = sh_.optimalBoundingBox()                                 # B-spline threads make BoundBox loose
        sh_.translate(V(-bb_.Center.x, -bb_.Center.y, -bb_.ZMin))
        mesh = MeshPart.meshFromShape(Shape=sh_, LinearDeflection=0.02, AngularDeflection=0.12, Relative=False)
        mesh.write(os.path.join(HERE, "stl", o.Name + ".stl"))
    # stationary envelope above the plate for the whole-arm sweep (parts/system, review j1cad G1): single source of the deck height
    env_ = [o.Shape for o in objs if o not in ROTOR and o.Shape.BoundBox.ZMax > Z["plate_top"] - 1.0
            and not o.Name.startswith(("X_", "V_bundle"))]                     # the hose bundle twists with J1 (j1cad2 H8c)
    _envp = os.path.join(HERE, "j1_fixed_envelope.brep")
    Part.makeCompound(env_).exportBrep(_envp)
    import hashlib  # noqa: E402
    REPORT.append("j1_fixed_envelope.brep sha256 " + hashlib.sha256(open(_envp, "rb").read()).hexdigest())   # read by the system build
    # parts list for the BOM / manual (tools/docgen/module1_bom_v4.py): printed parts with mass and print orientation,
    # vendor bodies counted by name (trailing _<n> index dropped)
    import re as _re  # noqa: E402
    _pp = []
    for o in PRINTED:
        k_ = next((k for k in PRINT_ORIENT if o.Name.startswith(k)), None)
        r_, sup_, note_ = PRINT_ORIENT[k_]
        b_ = o.Shape.BoundBox
        _pp.append(dict(name=o.Name, grams=round(o.Shape.Volume / 1000 * 1.27 * 0.55, 1), size=[round(b_.XLength, 1), round(b_.YLength, 1),
                        round(b_.ZLength, 1)], orient=note_, supports=list(sup_) if sup_ else None, tool=o in TOOLS))
    _vv = {}
    for o in objs:
        if o.Name.startswith("V_"):
            k_ = _re.sub(r"_\d+$", "", o.Name)
            _vv[k_] = _vv.get(k_, 0) + 1
    # rigid bodies and joint axes for the linked assembly (hardware/system/build_assembly.py): everything not listed moves with
    # nothing (base); tools are left out of the assembly
    _SL = {"cage": ("P05_", "P05b", "P05c", "V_608_deck", "V_shaft", "V_washer8", "V_MGN9H_cage", "V_scr_car_cage", "V_scr_foot",
                    "V_rod_M4x55_cage", "V_nut_DIN562_M4_cage", "V_washer9021_M4_cage", "P23_knob_cage", "V_nut_M4_knob_cage"),
           "hanger": ("P06", "V_M1_", "V_MGN9H_hanger", "V_scr_car_hanger", "V_scr_motor", "V_rod_M4x55_hanger",
                      "V_nut_DIN562_M4_hanger", "V_washer9021_M4_hanger", "P23_knob_hanger", "V_nut_M4_knob_hanger")}
    KIN = dict(rotor=dict(parts=[o.Name for o in ROTOR], axis=[0, 0, 1], origin=[0, 0, 0], limits=list(STOPS)),
               tools=[o.Name for o in TOOLS])
    for k_, pre_ in _SL.items():
        uc_ = uI if k_ == "cage" else uM
        KIN[f"slide_{k_}"] = dict(parts=[o.Name for o in objs if o.Name.startswith(pre_)], axis=[U.x, U.y, 0.0],
                                  origin=list(dpt(uc_, 0.0, CF)), limits=[-STOP, STOP])
    _all = [n for v in KIN.values() if isinstance(v, dict) for n in v["parts"]]
    assert len(_all) == len(set(_all)), "a part is in two rigid bodies"
    with open(os.path.join(HERE, "parts.json"), "w") as f:
        json.dump(dict(printed=_pp, vendor=_vv, screws=SCREW_L, screws_m4=SCREW_M4, forks=FORKS, inserts=INS, geom=dict(stop_overtravel_deg=round(OVER, 2), plate_t=Z["plate_t"], shell_wall=w, lug_wall=6.0,
                       lug_screws=2 * len(LUG_X), insert_L=P.INSERT["M4"].L, plate_bolts=PLATE_BOLTS), kinematics=KIN), f, indent=1)
    doc.saveAs(os.path.join(HERE, DOC + ".FCStd"))
    with open(os.path.join(HERE, "check_report.txt"), "w") as f:
        f.write("\n".join(REPORT) + "\n")
    log(f"\nsaved {DOC}.FCStd, {len(PRINTED)} STEP + STL, check_report.txt")


if __name__ == "__main__":
    m_ = base_parts.build()
    c_ = base_checks.Checks(m_).run()
    if EXPORT:
        export(m_, c_)
