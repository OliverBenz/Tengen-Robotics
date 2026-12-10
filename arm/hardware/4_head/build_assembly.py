"""Module 4: the head as built, with every screw, washer and heat-set insert (2026-12-06).

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/4_head/build_assembly.py', run_name='__main__')"
Builds the parts with head_parts.build() (no checks, no export), then:
  - motor: the NEMA 17 pancake the robot uses (D46), M3 x 6 without washers (the 40 mm bench motor of 2026-12-06 is gone:
    the build uses the pancake, 2026-12-08);
  - removes the placeholder bolts and adds the real fasteners: ISO 7380 button heads (a common M2-M4 screw kit), DIN 125
    washers, heat-set inserts, each one named by type and length (e.g. HW_rail_1_M2x6);
  - checks: no fastener overlaps a part, every screw's thread length in its insert / thread, the slider's sweep against the
    fixed screw heads; and computes for every screw the range of lengths that also work (for a kit without that size);
  - writes Head_assembly.FCStd, assembly_hardware.json (read by the assembly guide) and check_assembly.txt.
"""
import json
import math
import os
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "4_head")
EXPORT = not os.environ.get("GOARM_NO_EXPORT")     # tests set it: check only, write nothing into the repository
OUT_DIR = HERE if EXPORT else __import__("tempfile").mkdtemp()
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh  # noqa: E402
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
fresh.forget("head_parts")
import head_parts as hp  # noqa: E402
M = hp.build()                                     # the parts only: their checks and export are build_parts.py's
doc, GZ, RL, OPTO, ST = M.doc, hp.GZ, hp.RL, hp.OPTO, hp.ST
PX0, PX1, BY, iz = hp.PX0, hp.PX1, hp.BY, hp.iz
P = hp.P

# ---------------------------------------------------------------- standard hardware (ISO 7380 button head, DIN 125)
BUTTON = {2: (3.5, 1.1, 1.3), 3: (5.7, 1.65, 2.0), 5: (9.5, 2.75, 3.0)}     # head Ø, head height, hex key
WASHER = {3: (7.0, 3.2, 0.5), 5: (10.0, 5.3, 1.0)}                          # OD, ID, thickness
KIT_L = {2: (4, 5, 6, 8, 10, 12, 16, 20), 3: (4, 5, 6, 8, 10, 12, 14, 16, 20, 25, 30), 5: (8, 10, 12, 16, 20, 25, 30, 35, 40)}
INS = {2: (P.cad("insert_m2"), P.INSERT["M2"].L), 3: (P.cad("insert_m3"), P.INSERT["M3"].L)}
BRASS, STEEL, BLACKOX = (0.85, 0.65, 0.25), (0.75, 0.76, 0.8), (0.2, 0.2, 0.22)


def placed(shape, at, d):
    """Shape built along -Z from the origin (tip toward -Z): rotate so -Z points along d, move the origin to `at`."""
    r = App.Rotation(V(0, 0, -1), V(*d))
    shape.Placement = App.Placement(V(*at), r)
    return shape


def button_screw(m, L):
    dk, k, s = BUTTON[m]
    head = Part.makeCone(dk / 2, dk / 2 * 0.55, k, V(0, 0, 0))
    head = head.fuse(Part.makeCylinder(dk / 2, 0.25 * k, V(0, 0, 0)))
    rc = s / math.sqrt(3)
    pts = [V(rc * math.cos(math.radians(a)), rc * math.sin(math.radians(a)), k * 0.35) for a in range(0, 360, 60)]
    head = head.cut(Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, k)))
    shank = Part.makeCylinder(m / 2, L, V(0, 0, -L))
    shank = shank.cut(Part.makeCone(m / 2 + 0.01, m / 2 - 0.3, 0.3, V(0, 0, -L)).common(Part.makeCylinder(m, 0.3, V(0, 0, -L))).cut(
        Part.makeCone(m / 2 - 0.3, m / 2, 0.3, V(0, 0, -L))))                                       # chamfered tip
    return head.fuse(shank).removeSplitter()


def washer(m):
    od, idd, t = WASHER[m]
    return Part.makeCylinder(od / 2, t, V(0, 0, -t)).cut(Part.makeCylinder(idd / 2, t + 2, V(0, 0, -t - 1)))


def insert(m):
    od, L = INS[m]
    sh = Part.makeCylinder(od / 2, L, V(0, 0, -L)).cut(Part.makeCylinder(m / 2, L + 2, V(0, 0, -L - 1)))
    for k_ in range(int(L // 1.2)):                                                                # knurl rings (looks)
        z_ = -0.6 - 1.2 * k_
        sh = sh.cut(Part.makeCylinder(od / 2 + 1, 0.35, V(0, 0, z_ - 0.175)).cut(Part.makeCylinder(od / 2 - 0.18, 1, V(0, 0, z_ - 0.5))))
    return sh


# ---------------------------------------------------------------- remove the placeholders, bench motor, idler on its washer
for n_ in ("V_motor_screws_M3x6", "V_idler_bolt_M5x30", "V_pull_screw_M3x20", "V_washer_M5_idler", "H08_glue_stand",
           "V_L2_spar_L", "V_L2_spar_R"):
    if doc.getObject(n_):
        doc.removeObject(n_)
mf, pz = GZ["motor_face_x"], GZ["pulley_z"]
MOTOR_L, SHAFT_L = GZ["motor_x"][1] - GZ["motor_x"][0], hp.Z.SHAFT.L          # the pancake the robot uses (D46; user 2026-12-08)
idl = doc.getObject("V_20T_idler")
WASH5_T = WASHER[5][2]
sh_ = idl.Shape.copy()
sh_.translate(V(PX1 + WASH5_T - sh_.BoundBox.XMin, 0, 0))
idl.Shape = sh_
IDLER_FRONT = sh_.BoundBox.XMax

rail_ = doc.getObject("V_MGN7_rail_150")                                                              # rail with its holes
rs_ = rail_.Shape.copy()
for z_h in hp.RAIL_HOLES:
    rs_ = rs_.cut(Part.makeCylinder(RL.hole_d / 2, RL.rail_h + 2, V(PX1 - 1, 0, z_h), V(1, 0, 0)))
    rs_ = rs_.cut(Part.makeCylinder(RL.cb_d / 2, RL.cb_h + 1, V(PX1 + RL.rail_h - RL.cb_h, 0, z_h), V(1, 0, 0)))
rail_.Shape = rs_
HWG = doc.addObject("App::DocumentObjectGroup", "Hardware")
HW = []     # (name, kind, m, L, step, where, grip, target, min_eng, max_tip, note)


def add_hw(name, shape):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    HWG.addObject(o)
    return o


def screw(key, m, L, at, d, step, where, grip, target, min_eng, max_depth, washers=0, note=""):  # noqa: PLR0913
    """at = head bearing point; grip = bearing point to where the thread starts biting; max_depth = thread room."""
    n = f"HW_{key}_M{m}x{L:g}"
    add_hw(n, placed(button_screw(m, L), at, d))
    HW.append(dict(name=n, m=m, L=L, step=step, where=where, grip=grip, eng=L - grip, target=target, min_eng=min_eng,
                   max_depth=max_depth, washers=washers, note=note, key=BUTTON[m][2]))


def ins(key, m, at, d, step, part):
    n = f"HW_{key}_insert_M{m}"
    add_hw(n, placed(insert(m), at, d))
    return n


DX, DY, DZ = (-1, 0, 0), (0, 1, 0), (0, 0, 1)
ins2_d, ins3_d = hp.INS2_DEPTH, hp.INS3_DEPTH
# 1 rail: M2 into the H01 inserts, head in the rail counterbore
for i, z_h in enumerate(hp.RAIL_HOLES):
    ins(f"rail_{i + 1}", 2, (PX1, 0, z_h), DX, 1, "H01")
    bear = PX1 + RL.rail_h - RL.cb_h
    screw(f"rail_{i + 1}", 2, 6, (bear, 0, z_h), DX, 2, "MGN7 rail to H01 (rail face)", bear - PX1, "M2 insert in H01", 2.5, ins2_d - 0.3)
# 2 end stop H06
for i, (y_h, z_h) in enumerate(hp.STOP_HOLES):
    ins(f"stop_{i + 1}", 3, (PX1, y_h, z_h), DX, 1, "H01")
    screw(f"stop_{i + 1}", 3, 10, (PX1 + RL.rail_h, y_h, z_h), DX, 3, "H06 end stop to H01, under the rail", RL.rail_h, "M3 insert in H01", 3.0, ins3_d - 0.3)
# 3 motor: the pancake, M3 x 6 straight into its threads
for i, (y_h, z_h) in enumerate(GZ["holes"]):
    screw(f"motor_{i + 1}", 3, 6, (PX1, y_h, z_h), DX, 4, "pancake motor to H01, from the rail side", PX1 - mf, "motor thread", 3.0, 4.0)
# 4 idler: pull screw from below into the H04 insert, M5 x 30 through the idler + 1 washer, cuts its own thread in H04
sx = sum(hp.SLED) / 2
ins("pull", 3, (sx, hp.PULL_Y, iz - 6.0), (0, 0, 1), 1, "H04")
pz0 = GZ["plate_z"][0]
screw("pull", 3, 20, (sx, hp.PULL_Y, pz0), DZ, 5, "pull screw: up through the H01 ledge into H04", (iz - 6.0) - pz0, "M3 insert in H04",
      3.0, 99.0, note="17–21 mm work over the slot travel (checked in head_checks.py [3])")
add_hw("HW_idler_washer_M5", placed(washer(5), (PX1 + WASH5_T, BY, iz), DX))
screw("idler", 5, 30, (IDLER_FRONT, BY, iz), DX, 5, "idler bolt: through idler + washer + slot into H04", IDLER_FRONT - hp.SLED[1],
      "H04 (cuts its own thread)", 6.0, 99.0, note="M5 × 25 is enough if the idler is under 10 mm wide")
# 5 slider on the carriage: M2 x 8 through the counterbores into the carriage threads
for i, (y_h, z_h) in enumerate(hp.CAR_SCREWS):
    bear = hp.XS1 + hp.CAR_CLAMP
    screw(f"carriage_{i + 1}", 2, 8, (bear, y_h, z_h), DX, 6, "H02 slider to the carriage, from the front", hp.CAR_CLAMP,
          "carriage thread", 1.6, RL.car_thread - 0.2, note="longer than 8 hits the rail")
# 6 belt clamp
for i, z_h in enumerate(hp.CLAMP_SCREW_Z):
    ins(f"clamp_{i + 1}", 3, (hp.CLAMP_SCREW_X, hp.Y_BACK, z_h), DY, 1, "H02")
    y0 = hp.Y_TIPS - 4.0
    screw(f"clamp_{i + 1}", 3, 10, (hp.CLAMP_SCREW_X, y0, z_h), DY, 7, "H03 clamp plate over the belt ends into H02", hp.Y_BACK - y0,
          "M3 insert in H02", 3.0, ins3_d - 0.3)
# 7 front plate + opto (later, with the cup parts)
QX, FX1 = hp.QX, hp.FX1
for i, (sy, z_l) in enumerate(hp.FP_SCREWS):
    ins(f"front_{i + 1}", 3, (hp.SL_X1, sy * hp.FP_Y, z_l), DX, 1, "H02")
    screw(f"front_{i + 1}", 3, 8, (QX + FX1, sy * hp.FP_Y, z_l), DX, 9, "H07 front plate to the H02 cage", QX + FX1 - hp.SL_X1,
          "M3 insert in H02", 3.0, ins3_d - 0.3)
XP = hp.X_PCB
ins("opto", 3, (XP, 0, hp.OPTO_HOLE_Z), DX, 1, "H07")
screw("opto", 3, 6, (XP + OPTO.pcb_t, 0, hp.OPTO_HOLE_Z), DX, 10, "opto board on the H07 standoff", OPTO.pcb_t, "M3 insert in H07", 3.0,
      ins3_d - 0.3, note="M3 × 8 + 2 washers works too")
doc.recompute()

# ---------------------------------------------------------------- CHECKS
REPORT, FAILS = [], []


def log(s=""):
    REPORT.append(s)
    print(s)


def check(name, ok, msg):
    log(f"  [{'OK' if ok else 'FAIL'}] {name}: {msg}")
    if not ok:
        FAILS.append(name)


objs = {o.Name: o.Shape for o in doc.Objects if o.TypeId == "Part::Feature" and not o.Shape.isNull()}
hw_names = [n for n in objs if n.startswith("HW_")]
OK_PAIRS = (("HW_carriage", "V_MGN7H_carriage"), ("HW_motor", "V_NEMA17_pancake"), ("HW_idler_M5", "H04_idler_sled"))
log("[1] Fasteners vs parts (no overlap; a screw in a thread it cuts or a vendor thread is intended):")
worst = (0.0, "")
for h in hw_names:
    for n, s in objs.items():
        if n == h or (n.startswith("HW_") and n < h) or not objs[h].BoundBox.intersect(s.BoundBox):
            continue
        if any(h.startswith(a) and n.startswith(b) for a, b in OK_PAIRS):
            continue
        v = objs[h].common(s).Volume
        if v > worst[0]:
            worst = (v, f"{h} x {n}")
check("no fastener overlaps a part or another fastener", worst[0] <= 0.05, f"largest {worst[0]:.3f} mm3 {worst[1]}")
log("[2] Thread length per screw (grip = head to where the thread starts):")
for h in HW:
    rng = (h["grip"] + h["min_eng"], h["grip"] + h["max_depth"])
    ok_l = [L for L in KIT_L[h["m"]] if rng[0] <= L <= rng[1]]
    if h["name"].startswith("HW_pull"):
        ok_l = [L for L in KIT_L[3] if 17 <= L <= 21]
    if h["name"].startswith("HW_idler"):
        ok_l = [L for L in KIT_L[5] if 25 <= L <= 35]
    h["ok_lengths"] = ok_l
    check(h["name"], rng[0] <= h["L"] <= rng[1], f"{h['eng']:.1f} mm of thread in the {h['target']} (needs {h['min_eng']:.1f}"
          f"{'' if h['max_depth'] > 50 else ', room %.1f' % h['max_depth']}); "
          f"lengths that work: {', '.join(f'{L:g}' for L in ok_l)}")
log("[3] Slider stroke vs the fixed screw heads:")
MOV = list(hp.MOVING) + [n for n in hw_names if n.startswith(("HW_carriage", "HW_clamp", "HW_front", "HW_opto"))]
FIX = [n for n in hw_names if n not in MOV]
STROKE = GZ["C0"][1] - GZ["C0"][0]
ws = (1e9, "")
for dz in [2.0 * k for k in range(int(STROKE / 2) + 1)]:
    for m_ in MOV:
        s_ = objs[m_].copy()
        s_.translate(V(0, 0, dz))
        for f_ in FIX:
            if s_.BoundBox.intersect(objs[f_].BoundBox):
                d_ = s_.distToShape(objs[f_])[0]
                if d_ < ws[0]:
                    ws = (d_, f"{m_} vs {f_} at +{dz:.0f}")
check("stroke sweep vs screw heads and washers", ws[0] >= 0.5, f"closest {ws[0]:.2f} mm ({ws[1]})")
log(f"\nRESULT: {'ALL CHECKS PASS' if not FAILS else 'FAIL: ' + ', '.join(FAILS)}")

open(os.path.join(OUT_DIR, "check_assembly.txt"), "w").write("\n".join(REPORT) + "\n")
inserts = {}
for n in hw_names:
    if "_insert_" in n:
        part = {"rail": "H01", "stop": "H01", "pull": "H04", "clamp": "H02", "front": "H02", "opto": "H07"}[n.split("_")[1]]
        inserts.setdefault(part, {}).setdefault(n.split("_")[-1], 0)
        inserts[part][n.split("_")[-1]] += 1
json.dump(dict(source="hardware/4_head/build_assembly.py", screws=HW, inserts=inserts, motor=dict(body=MOTOR_L, shaft=SHAFT_L),
               belt_mm=round(GZ["belt_len"]), washers=dict(M3=WASHER[3], M5=WASHER[5])),
          open(os.path.join(OUT_DIR, "assembly_hardware.json"), "w"), indent=1)
doc.saveAs(os.path.join(OUT_DIR, "Head_assembly.FCStd"))
print("saved Head_assembly.FCStd, assembly_hardware.json, check_assembly.txt")
