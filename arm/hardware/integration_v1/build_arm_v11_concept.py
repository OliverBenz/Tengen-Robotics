"""v1.1 whole-machine concept (D44-D51), derived from the checked v1.0 model GoArm_v1.FCStd.

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/integration_v1/build_arm_v11_concept.py', run_name='__main__')"

Copies GoArm_v1 (display pose J1 30 deg from +X, elbow 70 deg, Z at the top), removes what v1.1 replaces and adds the
v1.1 parts in the same pose. New or changed parts are lime green, so the change is visible at a glance:
  - module 1: J1 v4 core (D50/D51): Al tube spindle, 2 x 6807 in one printed housing, wave washer, 120T GT2-15 pulley
    glued on the tube, 15 mm stage-2 belt. Removed: 51108 pair, 6808, preload pockets, flange, stations, tools.
  - module 2: Q01 glued on the tube (no flange interface).
  - module 4: Z head v1.1 (D46): NEMA 17 pancake + GT2 belt loop, slider on the belt, quill glued in the slider,
    spring-buffered cup holder + fork opto (touch-down). Removed: 28BYJ-48, pinion, rack, quill guide, Z switch.
  - environment: the reference 19x19 board (424 x 460 x 65), trays forward at the pick (+-290, 120), bins behind,
    desk 51 mm (D44, D46). Ghosts at the far corner and the right pick.
Concept fidelity, no checks: the checked v1.1 model follows in build_arm_v1 after the v4 module-1 CAD.
Saves hardware/integration_v1/GoArm_v1_1.FCStd.
"""
import math
import os
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "integration_v1")
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis")):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
import cadlib
import params as P
import j1_v4
from cadlib import box, cyl, ring

A = P.ARM
L1 = L2 = 300.0
T1, T2 = 30.0, 70.0                           # the GoArm_v1 display pose
C0 = A["rail_z0"] + A["stroke"]               # carriage bottom at the top of the stroke
NEW = (0.55, 0.9, 0.1)
COL = dict(steel=(0.6, 0.6, 0.65), alu=(0.82, 0.84, 0.88), belt=(0.1, 0.1, 0.1), motor=(0.2, 0.2, 0.2),
           board=(0.86, 0.68, 0.38), tray=(0.55, 0.3, 0.6), bin=(0.7, 0.5, 0.8), table=(0.85, 0.85, 0.85),
           spring=(0.85, 0.75, 0.1), opto=(0.1, 0.6, 0.9), white=(0.97, 0.97, 0.97), black=(0.08, 0.08, 0.08))

REMOVE_M1 = ("P03_", "P04_", "P10_", "P13_", "P14_", "V_51108", "V_6808", "V_plunger", "V_springs", "V_setscrew",
             "V_dowel4x10", "V_M4x20", "V_stud", "V_pad", "V_belt_stage2", "V_jack", "V_padpin")
REMOVE_M4 = ("V_head_28BYJ48", "Q11_head_pinion", "V_head_Z_switch", "Q12_head_slider_rack", "Q13_head_quill_holder",
             "V_head_quill_tube", "V_head_bellows_cup", "V_head_MGN7H_carriage")
REMOVE_ENV = ("ENV_", "Ghost_")


def place_l1(s):
    s = s.copy()
    s.rotate(V(0, 0, 0), V(0, 0, 1), T1)
    return s


def place_l2(s):
    s = s.copy()
    s.rotate(V(0, 0, 0), V(0, 0, 1), T2)
    s.translate(V(L1, 0, 0))
    s.rotate(V(0, 0, 0), V(0, 0, 1), T1)
    return s


src_path = os.path.join(HERE, "GoArm_v1.FCStd")
opened_here = "GoArm_v1" not in App.listDocuments()
src = App.openDocument(src_path) if opened_here else App.getDocument("GoArm_v1")
DOC = "GoArm_v1_1"
if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)
GUI = App.GuiUp
G = {}


def grp(name):
    if name not in G:
        G[name] = doc.addObject("App::DocumentObjectGroup", name)
    return G[name]


def add(name, shape, group, col, tr=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    grp(group).addObject(o)
    if GUI:
        o.ViewObject.ShapeColor = col
        o.ViewObject.Transparency = tr
    return o


TUBE_CUT = cyl(j1_v4.GEO["tube_od"] / 2, 100.0, 135.0)
removed = []
for g in src.Objects:
    if g.TypeId != "App::DocumentObjectGroup":
        continue
    for o in g.Group:
        if not hasattr(o, "Shape") or o.Name.startswith(REMOVE_ENV) or o.Name.startswith(REMOVE_M1 + REMOVE_M4):
            removed.append(o.Name)
            continue
        s = o.Shape.copy()
        col = o.ViewObject.ShapeColor if GUI else (0.8, 0.8, 0.8)
        if o.Name.startswith("Q01_"):
            s = s.cut(TUBE_CUT)                       # Q01 now glued on the Ø35 tube
            col = NEW
        add(o.Name, s, g.Name, col[:3], o.ViewObject.Transparency if GUI else 0)
if opened_here:
    App.closeDocument("GoArm_v1")
App.setActiveDocument(DOC)

# ================================================================ module 1: J1 v4 core (world frame, J1 axis = Z)
g = j1_v4.GEO
ro_t, ri_t = g["tube_od"] / 2, g["tube_od"] / 2 - g["tube_t"]
hs = ring(29.0, 23.5, g["housing_z"][0], g["housing_z"][1]).fuse(ring(45.0, 23.5, g["plate_z"][1], g["plate_z"][1] + 5))
hs = hs.fuse(ring(23.5, 21.8, g["lo_brg_z"][1], g["lo_brg_z"][1] + 2.0)).fuse(ring(23.5, 21.8, g["wave_z"][0] - 1.5, g["wave_z"][0]))
add("N1_J1_housing_v4", hs.removeSplitter(), "Module1_base", NEW)
for nm, z in (("lower", g["lo_brg_z"]), ("upper", g["up_brg_z"])):
    add(f"N1_6807_{nm}", ring(23.5, 17.5, z[0], z[1]), "Module1_base", COL["steel"])
add("N1_wave_washer", ring(23.25, 20.0, g["wave_z"][0] + 0.5, g["wave_z"][0] + 1.3), "Module1_base", COL["spring"])
add("N1_Al_tube_35x1.5", ring(ro_t, ri_t, g["tube_z"][0], g["tube_z"][1]), "Module1_base", COL["alu"])
pz = g["pulley_z"]
pul = ring(38.2, ro_t, pz[0] + 1.5, pz[1] - 1.5).fuse(ring(40.0, ro_t, pz[0], pz[0] + 1.5)).fuse(ring(40.0, ro_t, pz[1] - 1.5, pz[1]))
add("N1_120T_GT2-15_glued", place_l1(pul.removeSplitter()), "Module1_base", NEW)
ang = math.radians(-110.0)
ix, iy = math.cos(ang) * 74.4, math.sin(ang) * 74.4
blt = cadlib.hull_belt(V(0, 0, 0), V(ix, iy, 0), 38.2, 9.55, pz[0] + 0.5, pz[1] - 0.5, thick=1.2)
add("N1_belt_stage2_GT2-15_310", blt, "Module1_base", COL["belt"])
add("N1_30T_15mm_band", cyl(10.5, pz[0] + 0.5, pz[1] - 0.5, ix, iy).cut(cyl(4.5, 0, 100, ix, iy)), "Module1_base", NEW, 20)

# ================================================================ module 4: Z head v1.1 (L2 frame, then placed)
hp = A["head_plate"]
rx = A["rail_x"]
car_h = 8.0
qx = A["cup_axis_x"]
tip = C0 - A["cup_drop"]
HEAD = [
    ("N4_MGN7H_carriage", box(rx, rx + car_h, -8.5, 8.5, C0, C0 + 30.8), COL["steel"]),
    ("N4_slider", box(rx + car_h, qx + 6.0, -8.0, 11.0, C0, C0 + 40.0).cut(cyl(4.0, C0 - 1, C0 + 41, qx, 0)), NEW),
    ("N4_quill_glued", cyl(4.0, tip + 40.0, C0 + 40.0, qx, 0), COL["alu"]),
    ("N4_cup_buffer_M5", cyl(6.0, tip + 10.0, tip + 40.0, qx, 0), COL["steel"]),
    ("N4_buffer_spring", ring(6.6, 5.4, tip + 16.0, tip + 34.0, qx, 0), COL["spring"]),
    ("N4_fork_opto", box(qx + 6.5, qx + 14.5, -6.0, 6.0, tip + 18.0, tip + 31.0), COL["opto"]),
    ("N4_cup", cyl(7.0, tip, tip + 10.0, qx, 0), COL["motor"]),
    ("N4_NEMA17_pancake_20mm", box(hp[0] - 20.0, hp[0], -5.0, 37.0, 229.0, 271.0), COL["motor"]),
    ("N4_20T_pulley", Part.makeCylinder(6.4, 8.0, V(rx + 0.5, 16.0, 250.0), V(1, 0, 0)), COL["steel"]),
    ("N4_20T_idler", Part.makeCylinder(6.4, 8.0, V(rx + 0.5, 16.0, A["rail_z0"] + 4.0), V(1, 0, 0)), COL["steel"]),
    ("N4_belt_strand_slider", box(rx + 1.5, rx + 7.5, 9.0, 10.0, A["rail_z0"] + 4.0, 250.0), COL["belt"]),
    ("N4_belt_strand_return", box(rx + 1.5, rx + 7.5, 22.0, 23.0, A["rail_z0"] + 4.0, 250.0), COL["belt"]),
    ("N4_belt_clamp", box(rx + car_h, rx + car_h + 6.0, 8.0, 11.5, C0 + 10.0, C0 + 22.0), NEW),
]
for n, s, col in HEAD:
    add(n, place_l2(s), "Module4_Z_head", col)

# ================================================================ environment v1.1 (world)
BX, BY0, BY1, BT = 212.0, 95.0, 555.0, 65.0
add("ENV_desk_51mm", box(-650, 650, -215, 760, -51, 0), "Environment", COL["table"], 75)
add("ENV_board_19x19_65mm", box(-BX, BX, BY0, BY1, 0, BT), "Environment", COL["board"], 30)
pts = [(3, 3), (15, 15), (3, 15), (15, 3), (9, 9), (10, 9), (9, 10), (8, 8), (16, 10), (2, 9)]
for k, (i, j) in enumerate(pts):
    add(f"ENV_stone_{i}_{j}", cyl(11.0, BT, BT + 9.0, -207 + 23 * i, 100 + 25 * j), "Environment", COL["white"] if k % 2 else COL["black"])
pick = (290.0, 120.0)
for sx, side in ((1, "R"), (-1, "L")):
    x0, x1 = sorted((sx * 225.0, sx * 365.0))
    add(f"ENV_tray_{side}", box(x0, x1, 50, 190, 0, 60), "Environment", COL["tray"], 20)
    add(f"ENV_bin_{side}", box(x0, x1, -130, 35, 0, 45), "Environment", COL["bin"], 20)
    a0, a1 = sorted((sx * 115.0, sx * 225.0))
    add(f"ENV_tray_arm_{side}", box(a0, a1, 20, 45, 0, 12), "Environment", COL["tray"], 20)
    add(f"ENV_pick_stone_{side}", cyl(11.0, 60, 69, sx * pick[0], pick[1]), "Environment", COL["white"] if sx > 0 else COL["black"])

# ================================================================ ghosts (arm + head at two targets, cup at 70)
moving = [o for o in doc.Objects if hasattr(o, "Shape") and any(o.Name.startswith(p) for p in ("Q0", "Q1", "V_L", "V_J2", "V_M2", "N4_", "V_head"))]


def ik(x, y):
    c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    t2 = math.acos(c2)
    t1 = math.atan2(y, x) - math.atan2(L2 * math.sin(t2), L1 + L2 * math.cos(t2))
    return math.degrees(t1), math.degrees(t2)


def repose(s, l2, t1n, t2n):
    """Move a shape placed at (T1, T2) to (t1n, t2n)."""
    s = s.copy()
    s.rotate(V(0, 0, 0), V(0, 0, 1), -T1)
    if l2:
        s.translate(V(-L1, 0, 0))
        s.rotate(V(0, 0, 0), V(0, 0, 1), t2n - T2)
        s.translate(V(L1, 0, 0))
    s.rotate(V(0, 0, 0), V(0, 0, 1), t1n)
    return s


L2_PREFIX = ("Q07", "Q08", "Q09", "Q10", "V_L2", "V_head", "N4_")
for tag, (x, y) in (("far_corner", (-207.0, 550.0)), ("right_pick", pick)):
    t1n, t2n = ik(x, y)
    shapes = [repose(o.Shape, o.Name.startswith(L2_PREFIX), t1n, t2n) for o in moving]
    add(f"Ghost_{tag}", Part.makeCompound(shapes), "Ghost_poses", (0.7, 0.7, 0.7), 80)

# ================================================================ legend
leg = doc.addObject("App::Annotation", "Legend")
leg.LabelText = ["GoArm v1.1 concept (D44-D51)", "lime green = new or changed in v1.1",
                 "J1 v4: Al tube + 2 x 6807 + wave washer, pulley and L1 glued on",
                 "Z head: NEMA 17 pancake + GT2 belt, buffered cup + opto",
                 "trays forward, bins behind, 19x19 board 65 mm, 51 mm desk",
                 "1.78 s per stone (mean), 2.76 s worst, 24 V"]
leg.Position = V(-600, 700, 300)
if GUI:
    leg.ViewObject.FontSize = 16
grp("Environment").addObject(leg)
doc.recompute()
doc.saveAs(os.path.join(HERE, DOC + ".FCStd"))
if GUI:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
print("removed", len(removed), "objects; total", len(doc.Objects))
print("removed:", sorted(set(n.split("_")[0] + "_" + n.split("_")[1] if "_" in n else n for n in removed))[:60])
