"""v1.1 concept sketch (D46-D51): what the redesign will look like, at concept fidelity (no teeth, no fits).

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/integration_v1/build_concept_v11.py', run_name='__main__')"

Three scenes in one document, side by side (X offsets):
  A  J1 v4 half-section (D50/D51): Al tube spindle, 2 x 6807 in one printed housing, wave-washer preload,
     GT2-15 stage-2 120T bonded on the tube, L1 hub Q01 bonded on the tube top. View from the front (cut face).
  B  Z head v1.1 (D46): NEMA 17 pancake on the head plate, open GT2 belt loop beside the MGN7 rail, slider clamped to the
     belt, quill bonded in the slider, spring-buffered cup holder with a fork opto (touch-down), stone.
  C  Table layout (D46): base, 19x19 board 424 x 460 (65 mm), trays forward at the pick (+-290, 120) with the bins
     behind them, the v1.0 tray position as a red ghost, 600 mm reach circle, arm at the right pick.
Numbers come from hardware/lib/params/ and analysis/j1_v4.py (GEO) where they exist.
Saves hardware/integration_v1/GoArm_v1_1_concept.FCStd.
"""
import math
import os
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis")):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
import cadlib
from cadlib import box, cyl, ring, cbox

DOC = "GoArm_v1_1_concept"
if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)
GUI = App.GuiUp
if GUI:
    import FreeCADGui as Gui

COL = dict(printed=(0.25, 0.45, 0.85), rotor=(0.95, 0.55, 0.15), steel=(0.72, 0.72, 0.75), alu=(0.85, 0.87, 0.9),
           belt=(0.1, 0.1, 0.1), new=(0.2, 0.75, 0.3), motor=(0.25, 0.25, 0.28), board=(0.85, 0.65, 0.35),
           tray=(0.55, 0.3, 0.6), bin=(0.7, 0.5, 0.8), ghost=(0.9, 0.15, 0.15), table=(0.92, 0.9, 0.85), stone=(0.95, 0.95, 0.95),
           spring=(0.8, 0.7, 0.1), opto=(0.1, 0.6, 0.9))


def add(name, shape, col, tr=0, group=None):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    if GUI:
        o.ViewObject.ShapeColor = col
        o.ViewObject.Transparency = tr
    if group:
        group.addObject(o)
    return o


def label(text, p, group=None):
    a = doc.addObject("App::Annotation", "L_" + text.split()[0][:12])
    a.LabelText = text if isinstance(text, list) else [text]
    a.Position = p
    if GUI:
        a.ViewObject.FontSize = 14
        a.ViewObject.TextColor = (0.0, 0.0, 0.0)
    if group:
        group.addObject(a)
    return a


def moved(shape, dx, dy=0.0, dz=0.0):
    s = shape.copy()
    s.translate(V(dx, dy, dz))
    return s


# ================================================================ A: J1 v4 half-section
GA = doc.addObject("App::DocumentObjectGroup", "A_J1_v4_section")
XA = -1150.0
HALF = box(-600, 600, -600, 0, -100, 400)          # remove y < 0: look from the front at the cut face


def sec(name, shape, col, tr=0):
    return add(name, moved(shape.cut(HALF), XA), col, tr, GA)


import j1_v4  # noqa: E402
g = j1_v4.GEO
ro_t, ri_t = g["tube_od"] / 2, g["tube_od"] / 2 - g["tube_t"]
sec("A_top_plate", box(-115, 115, -70, 70, g["plate_z"][0], g["plate_z"][1]).cut(cyl(29.5, 0, 200)), COL["printed"], 40)
hs = ring(29.0, 23.5, g["housing_z"][0], g["housing_z"][1]).fuse(ring(45.0, 23.5, g["plate_z"][1], g["plate_z"][1] + 5))
hs = hs.fuse(ring(23.5, 21.8, g["lo_brg_z"][1], g["lo_brg_z"][1] + 2.0))          # shoulder above the lower outer ring
hs = hs.fuse(ring(23.5, 21.8, g["wave_z"][0] - 1.5, g["wave_z"][0]))             # spring seat under the wave washer
sec("A_J1_housing_printed", hs.removeSplitter(), COL["printed"])
for nm, z in (("lower", g["lo_brg_z"]), ("upper", g["up_brg_z"])):
    sec(f"A_6807_{nm}", ring(23.5, 17.5, z[0], z[1]), COL["steel"])
sec("A_wave_washer", ring(23.25, 20.0, g["wave_z"][0] + 0.5, g["wave_z"][0] + 1.3), COL["spring"])
sec("A_pusher_ring", ring(23.4, 21.8, g["wave_z"][1] - 1.0, g["wave_z"][1]), COL["printed"])
sec("A_Al_tube_35x1.5", ring(ro_t, ri_t, g["tube_z"][0], g["tube_z"][1]), COL["alu"])
pz = g["pulley_z"]
pul = ring(38.2, ro_t, pz[0] + 1.5, pz[1] - 1.5).fuse(ring(40.0, ro_t, pz[0], pz[0] + 1.5)).fuse(ring(40.0, ro_t, pz[1] - 1.5, pz[1]))
sec("A_120T_GT2-15_bonded", pul.removeSplitter(), COL["rotor"])
hub = ring(28.0, ro_t, g["hub_socket_z"][0], g["hub_socket_z"][1]).fuse(box(-40, 230, -40, 40, 113, 121).cut(cyl(ro_t, 100, 130)))
for sy in (-30, 30):
    hub = hub.fuse(Part.makeCylinder(8, 265, V(-35, sy, 144), V(1, 0, 0)))
sec("A_Q01_L1_hub_bonded", hub.removeSplitter(), COL["rotor"], 20)
ang = math.radians(-110.0)
ux, uy = math.cos(ang), math.sin(ang)
ix, iy = ux * 74.4, uy * 74.4
belt = Part.makeCylinder(39.2, 15, V(0, 0, pz[0] + 0.5)).cut(Part.makeCylinder(38.2, 15, V(0, 0, pz[0] + 0.5)))
sec("A_belt_stage2_15mm", belt, COL["belt"])
add("A_intermediate_30T_90T", moved(cyl(9.55, pz[0] + 0.5, pz[1] - 0.5, ix, iy).fuse(cyl(28.6, 17, 25, ix, iy)), XA), COL["rotor"], 30, GA)
add("A_cable_bundle", moved(cyl(6.0, 20, 121, 0, 0).cut(HALF), XA), (0.9, 0.1, 0.1), 0, GA)
la = [("J1 v4 (D50): Al tube Ø35 × 1.5 = spindle + cable bore Ø32", V(XA - 60, 0, 180)),
      ("L1 hub Q01: glued on the tube (no flange, no bolts)", V(XA + 60, 0, 135)),
      ("upper 6807: slides, pushed up by ONE wave washer (≈ 160 N)", V(XA + 50, 0, 100)),
      ("printed housing: both seats in one print, 3 × M4 to the plate", V(XA + 50, 0, 85)),
      ("lower 6807: crush ribs, under a shoulder", V(XA + 50, 0, 66)),
      ("120T GT2 15 mm pulley: glued on the tube", V(XA + 50, 0, 50)),
      ("cables run inside the tube", V(XA - 160, 0, 30))]
for t, p in la:
    label(t, p, GA)

# ================================================================ B: Z head v1.1
GB = doc.addObject("App::DocumentObjectGroup", "B_Z_head_v1_1")
XB = -650.0
c0 = 160.0                                           # carriage bottom Z in this sketch (mid stroke)
parts_b = [
    ("B_L2_end_block", box(-75, -32, -16, 16, 179, 195), COL["printed"], 30),
    ("B_head_plate", box(-32, -24, -28, 40, 106, 262), COL["printed"], 30),
    ("B_MGN7_rail", box(-24, -19.2, -3.5, 3.5, 108, 258), COL["steel"], 0),
    ("B_MGN7H_carriage", box(-19.2, -11.2, -8.5, 8.5, c0, c0 + 30.8), COL["steel"], 0),
    ("B_slider_printed", box(-11.2, 6, -8, 11, c0, c0 + 40), COL["new"], 0),
    ("B_quill_bonded", cyl(4.0, c0 - 55, c0 + 40), COL["alu"], 0),
    ("B_cup_buffer_M5", cyl(6.0, c0 - 85, c0 - 55), COL["steel"], 0),
    ("B_buffer_spring", ring(6.5, 5.2, c0 - 78, c0 - 60), COL["spring"], 0),
    ("B_opto_fork", box(7, 15, -6, 6, c0 - 75, c0 - 62), COL["opto"], 0),
    ("B_cup", cyl(7.0, c0 - 95, c0 - 85).fuse(cyl(3, c0 - 85, c0 - 83)), (0.2, 0.2, 0.2), 0),
    ("B_stone", cyl(11.0, c0 - 104, c0 - 95), COL["stone"], 0),
    ("B_pancake_NEMA17", box(-52, -32, -5, 37, 229, 271), COL["motor"], 0),
    ("B_20T_pulley", Part.makeCylinder(6.4, 8, V(-24, 16, 250), V(1, 0, 0)), COL["steel"], 0),
    ("B_idler_20T", Part.makeCylinder(6.4, 8, V(-24, 16, 115), V(1, 0, 0)), COL["steel"], 0),
    ("B_belt_strand_a", box(-23, -17, 8.6, 9.6, 115, 250), COL["belt"], 0),
    ("B_belt_strand_b", box(-23, -17, 22.4, 23.4, 115, 250), COL["belt"], 0),
    ("B_belt_clamp", box(-17, 6, 7, 11.5, c0 + 10, c0 + 22), COL["new"], 0),
]
for n, s, col, tr in parts_b:
    add(n, moved(s, XB), col, tr, GB)
lb = [("Z head v1.1 (D46)", V(XB - 40, 0, 330)),
      ("NEMA 17 pancake 20 mm (replaces the 28BYJ-48)", V(XB - 150, 0, 285)),
      ("your GT2 kit: 20T pulley, idler, open belt + clamp", V(XB + 30, 0, 250)),
      ("MGN7 rail + carriage, slider glued to the quill", V(XB + 30, 0, c0 + 30)),
      ("spring-buffered cup holder (10 mm) + fork opto = touch-down", V(XB + 30, 0, c0 - 70)),
      ("stone (Yunzi 6.2 g)", V(XB + 30, 0, c0 - 100))]
for t, p in lb:
    label(t, p, GB)

# ================================================================ C: table layout
GC = doc.addObject("App::DocumentObjectGroup", "C_layout_v1_1")
XC = 0.0
pick = (290.0, 120.0)
add("C_desk_top", box(-520, 520, -330, 620, -51, 0), COL["table"], 60, GC)
add("C_base", box(-115, 115, -190, 50, 0, 72), COL["printed"], 0, GC)
add("C_board_19x19_65mm", box(-212, 212, 95, 555, 0, 65), COL["board"], 0, GC)
for sx, side in ((1, "R"), (-1, "L")):
    x0, x1 = sorted((sx * 225.0, sx * 365.0))
    add(f"C_tray_{side}", box(x0, x1, 50, 190, 0, 60), COL["tray"], 0, GC)
    add(f"C_bin_{side}", box(x0, x1, -130, 35, 0, 45), COL["bin"], 0, GC)
    gx0, gx1 = sorted((sx * 255.0, sx * 405.0))
    add(f"C_old_tray_ghost_{side}", box(gx0, gx1, -40, 110, 0, 60), COL["ghost"], 80, GC)
    add(f"C_pick_{side}", cyl(11, 60, 69, sx * pick[0], pick[1]), COL["stone"], 0, GC)
add("C_reach_600", ring(601, 598, 140, 141), (0.3, 0.3, 0.3), 0, GC)
L = 300.0
x, y = pick
c2 = (x * x + y * y - 2 * L * L) / (2 * L * L)
t2 = math.acos(c2)
t1 = math.atan2(y, x) - math.atan2(L * math.sin(t2), L + L * math.cos(t2))
ex, ey = L * math.cos(t1), L * math.sin(t1)
add("C_L1_at_right_pick", cbox(ex / 2, ey / 2, L, 40, 110, 150, math.degrees(t1)), COL["rotor"], 30, GC)
add("C_L2_at_right_pick", cbox((ex + x) / 2, (ey + y) / 2, L, 32, 170, 195, math.degrees(math.atan2(y - ey, x - ex))), COL["rotor"], 30, GC)
for i in range(19):
    for j in range(19):
        if (i - 9) ** 2 + (j - 9) ** 2 < 3 or (i, j) in ((3, 3), (15, 15), (3, 15), (15, 3)):
            add(f"C_stone_{i}_{j}", cyl(11, 65, 74, -207 + 23 * i, 100 + 25 * j), COL["stone"] if (i + j) % 2 else (0.1, 0.1, 0.1), 0, GC)
lc = [("layout v1.1 (D46): trays forward next to the board", V(-300, 640, 100)),
      ("tray: pick at (±290, 120)", V(300, 200, 120)),
      ("prisoner bins move behind the trays", V(300, -150, 80)),
      ("red ghost: v1.0 tray position", V(420, 0, 80)),
      ("19×19 board 424 × 460 × 65 mm", V(-200, 580, 90)),
      ("1.78 s per stone (mean), 2.76 s worst — 24 V", V(-450, -300, 100))]
for t, p in lc:
    label(t, p, GC)

doc.recompute()
out = os.path.join(ROOT, "hardware", "integration_v1", DOC + ".FCStd")
doc.saveAs(out)
if GUI:
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
print("saved", out, len(doc.Objects), "objects")
