"""L2 side (J2 rotating group + L2 spars + head, every screw) vs the cycle model's mass allowance (review 2026-12-08,
finding 8: only the L1 side was checked, in 2_elbow/elbow_checks.py [11]).

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/system/check_mass_l2.py', run_name='__main__')"
Reads the L2_Z_head body of Assembly.FCStd (build_assembly.py) and weighs each item:
  printed parts: their print masses (module 2 mass_props.json, module 4 parts.json: PETG with the slicer factor);
  vendor parts: params.MASS / params bodies / cycle_v11 motor data; screws, washers, nuts: steel by volume; inserts brass;
  L2 spars: aluminium by volume. Unknown small vendor items: volume x 1.2 g/cm3, listed.
Compares mass, first moment and Izz about the J2 axis with cycle_v11.arm() for the chosen Z option (v1.0 CAD masses
+15 % allowance + the pancake's delta at the head). Writes hardware/system/check_report_mass_l2.txt.
"""
import json
import math
import os
import sys

import FreeCAD as App
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
sys.path.insert(0, os.path.join(ROOT, "hardware", "lib"))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import contextlib  # noqa: E402
import io  # noqa: E402

import params as P  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    import cycle_v11 as cy  # noqa: E402

REPORT = []


def log(s=""):
    REPORT.append(s)
    print(s)


L1 = P.ARM["L1"]
PRINTED = {k: v["g"] / 1000 for k, v in json.load(open(os.path.join(ROOT, "hardware", "2_elbow", "mass_props.json")))["parts"].items()}
PRINTED.update({d["name"]: d["g"] / 1000 for d in json.load(open(os.path.join(ROOT, "hardware", "4_head", "parts.json")))["printed"]})
VENDOR = {"V_MGN7_rail_150": P.MASS["MGN7_rail_per_m"] * 0.150, "V_MGN7H_carriage": P.MASS["MGN7H"],
          "V_NEMA17_pancake": cy.MOTORS["NEMA17-20 pancake"]["m"], "V_20T_pulley": P.MASS["pulley20T"], "V_20T_idler": P.MASS["pulley20T"],
          "V_plunger_body_M10": P.ZBUFFER.m, "V_cup_bellows_10": P.ZCUP.m}
RHO = {"steel": 7.85e-3, "brass": 8.5e-3, "alu": 2.70e-3, "rubber": 1.2e-3}     # g/mm3 -> kg below

for d_ in list(App.listDocuments()):
    App.closeDocument(d_)
doc = App.openDocument(os.path.join(ROOT, "hardware", "system", "Assembly.FCStd"))
body = doc.getObject("L2_Z_head")
J2 = V(0.0, L1, 0.0)                         # saved pose: J1 = 0, J2 axis at (0, L1)
cup = next(lk for lk in body.Group if lk.TypeId == "App::Link" and lk.LinkedObject.Name == "V_cup_bellows_10").Shape
u = V(cup.BoundBox.Center.x, cup.BoundBox.Center.y, 0) - J2
u.normalize()                                # L2 direction in the saved pose

m_t, mx_t, I_t, rows, guessed = 0.0, 0.0, 0.0, [], []
for lk in body.Group:
    if lk.TypeId != "App::Link" or lk.LinkedObject is None or lk.Shape.isNull():
        continue
    n, sh = lk.LinkedObject.Name, lk.Shape
    vol = sh.Volume
    if n in PRINTED:
        m = PRINTED[n]
    elif n in VENDOR:
        m = VENDOR[n]
    elif n.startswith("HW_"):
        m = vol * (RHO["brass"] if "_insert_" in n else RHO["steel"]) / 1000
    elif n.startswith("V_L2_spar"):
        m = vol * RHO["alu"] / 1000
    elif n.startswith(("V_nut", "V_plunger_rod")):
        m = 0.0 if n.startswith("V_plunger_rod") else vol * RHO["steel"] / 1000   # the rod is in ZBUFFER.m
    else:
        m = vol * RHO["rubber"] / 1000
        guessed.append(f"{n} {m * 1000:.1f} g")
    c = sh.CenterOfMass if hasattr(sh, "CenterOfMass") else sh.BoundBox.Center
    r = V(c.x, c.y, 0) - J2
    x_along = r.dot(u)
    m_t += m
    mx_t += m * x_along / 1000
    I_t += m * (r.Length / 1000) ** 2
    rows.append((m, n, x_along))

zo = cy.Z_OPTIONS[1]
A = cy.arm(cy.arm_v1.cad_lists(cy.arm_v1.load()), zo[1], zo[2])
I2_model = A["I2"] - 1e-4                         # arm() adds 1e-4 for the J2 pulley; compare the link alone
log("L2 side (J2 rotating group + spars + head, every screw) vs the cycle model")
log(f"  CAD: {m_t * 1000:.0f} g, CG {mx_t / m_t * 1000:.0f} mm from J2, Izz(J2) {I_t:.4f} kg*m2")
log(f"  cycle_v11 ({zo[0]}, v1.0 +15 % + Δm): {A['m2'] * 1000:.0f} g, first moment {A['hc'] / (L1 / 1000):.4f} kg*m, Izz {I2_model:.4f} kg*m2")
log("  heaviest: " + ", ".join(f"{n} {m * 1000:.0f} g" for m, n, _ in sorted(rows, reverse=True)[:8]))
log("  by volume x 1.2 g/cm3 (small, unknown material): " + (", ".join(guessed) or "none"))
ok = m_t <= A["m2"] and mx_t <= A["hc"] / (L1 / 1000) and I_t <= I2_model
for nm, a_, b_ in (("mass", m_t, A["m2"]), ("first moment", mx_t, A["hc"] / (L1 / 1000)), ("Izz(J2)", I_t, I2_model)):
    log(f"  [{'OK' if a_ <= b_ else 'FAIL'}] {nm}: {a_:.4f} vs {b_:.4f} ({(a_ / b_ - 1) * 100:+.0f} %)")
log(f"RESULT: {'ALL CHECKS PASS' if ok else 'FAIL: the L2 side is heavier than the cycle model; rerun cycle_v11 with the CAD masses'}")
if not os.environ.get("GOARM_NO_EXPORT"):     # tests: check only
    open(os.path.join(ROOT, "hardware", "system", "check_report_mass_l2.txt"), "w").write("\n".join(REPORT) + "\n")
