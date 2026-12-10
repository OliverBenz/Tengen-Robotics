"""Module 4: step pictures for the head assembly guide. Run inside the FreeCAD GUI:
    Run in the FreeCAD GUI's Python console (working directory arm/): import runpy; runpy.run_path('hardware/4_head/render_assembly_steps.py', run_name='__main__')
Reads Head_assembly.FCStd (build_assembly.py). Each step shows the parts added so far in light grey and the new
parts in colour (printed green, bought grey-blue, screws / washers / inserts orange), orthographic, Z up.
"""
import os

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector as V
from pivy import coin

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
OUT = os.path.join(ROOT, "docs", "guides", "4_head", "img")
os.makedirs(OUT, exist_ok=True)
FN = os.path.join(ROOT, "hardware", "4_head", "Head_assembly.FCStd")
for d_ in list(App.listDocuments()):
    if d_.startswith("Head"):
        App.closeDocument(d_)
doc = App.openDocument(FN)
App.setActiveDocument(doc.Name)
Gui.ActiveDocument = Gui.getDocument(doc.Name)
view = Gui.getDocument(doc.Name).activeView()
Gui.SendMsgToActiveView("OrthographicCamera")
OBJ = {o.Name: o for o in doc.Objects if o.TypeId == "Part::Feature"}
OLD = (0.80, 0.80, 0.80)
COL = {"H": (0.33, 0.68, 0.40), "V": (0.45, 0.52, 0.62), "HW": (0.96, 0.50, 0.12), "belt": (0.12, 0.12, 0.12), "brass": (0.85, 0.62, 0.2)}
BG = "#F4F3EF"


pngmeta = __import__("runpy").run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "pngmeta.py"))   # FreeCAD writes the local path into every PNG


def colour(n):
    if n.startswith("HW_"):
        return COL["brass"] if "_insert_" in n else COL["HW"]
    if n.startswith("V_belt") or n.startswith("V_cup") or n.startswith("V_bumper"):
        return COL["belt"]
    return COL["H"] if n.startswith("H0") else COL["V"]


def paint(o, c):
    mat = App.Material()
    mat.DiffuseColor = c
    mat.AmbientColor = tuple(0.35 * x for x in c)
    mat.SpecularColor = (0.15, 0.15, 0.15)
    mat.Shininess = 0.2
    o.ViewObject.ShapeAppearance = (mat,)
    o.ViewObject.Transparency = 0


def pick(*prefixes):
    return [n for n in OBJ if n.startswith(prefixes)]


def camera(d):
    d = V(*d).normalize()
    up = V(0, 0, 1)
    right = d.cross(up).normalize()
    up2 = right.cross(d).normalize()
    back = d * -1
    m = App.Matrix(right.x, up2.x, back.x, 0, right.y, up2.y, back.y, 0, right.z, up2.z, back.z, 0, 0, 0, 0, 1)
    q = App.Rotation(m).Q
    view.getCameraNode().orientation.setValue(coin.SbRotation(q[0], q[1], q[2], q[3]))   # setCameraOrientation animates (too late)


def shot(fname, old, new, d, fit=None, zoom=1.15, size=(1400, 1050)):
    for n, o in OBJ.items():
        vis = n in old or n in new
        o.ViewObject.Visibility = vis
        if vis:
            paint(o, colour(n) if n in new else OLD)
            o.ViewObject.LineColor = (0.25, 0.25, 0.25)
    camera(d)
    Gui.Selection.clearSelection()
    for n in (fit or new):
        Gui.Selection.addSelection(doc.Name, n)
    Gui.SendMsgToActiveView("ViewSelection")
    Gui.Selection.clearSelection()
    cam = view.getCameraNode()
    try:
        cam.height.setValue(cam.height.getValue() * zoom)
    except AttributeError:
        pass
    Gui.updateGui()
    view.saveImage(os.path.join(OUT, fname), size[0], size[1], BG)
    pngmeta["clean"](os.path.join(OUT, fname))
    return fname


FR = (-1.0, 0.75, -0.55)      # from the front (rail side, +x), a bit from -y (motor/belt side) and above
FL = (-1.0, -0.75, -0.55)     # from the front, from +y
BK = (1.0, 0.6, -0.45)        # from the back (motor side)
BKLO = (1.0, 0.5, 0.55)       # from the back, below
SIDE = (-0.35, 1.0, -0.35)    # from -y (belt side)

INS = lambda *k: [n for n in pick("HW_") if "_insert_" in n and n.split("_")[1] in k]
H01 = ["H01_head_frame"]
RAIL = ["V_MGN7_rail_150", "V_MGN7H_carriage"] + [n for n in pick("HW_rail_") if "_insert_" not in n]
STOP = ["H06_rail_end_stop", "V_bumper_pads"] + [n for n in pick("HW_stop_") if "_insert_" not in n]
MOTOR = ["V_NEMA17_pancake", "V_20T_pulley"] + pick("HW_motor_")
IDLER = ["H04_idler_sled", "V_20T_idler", "HW_idler_washer_M5", "HW_idler_M5x30", "HW_pull_M3x20"] + INS("pull")
SLIDER = ["H02_slider_cage"] + INS("clamp", "front") + pick("HW_carriage_")
BELT = ["V_belt_GT2_6_open", "H03_belt_clamp_plate"] + [n for n in pick("HW_clamp_") if "_insert_" not in n]
CUP = ["H05_fin_collar", "V_plunger_rod", "V_plunger_body_M10", "V_nut_M10x1_upper", "V_nut_M10x1_lower", "V_fitting_PC6_M5", "V_cup_bellows_10"]
FRONT = ["H07_cage_front_plate", "V_opto_LM393"] + INS("opto") + [n for n in pick("HW_front_", "HW_opto_") if "_insert_" not in n]
HOSE = ["V_hose_PU_4_6"]
BENCH = H01 + INS("rail", "stop") + RAIL + STOP + MOTOR + IDLER + SLIDER + BELT
ALL = BENCH + CUP + FRONT + HOSE

shots = []
shots.append(shot("00_overview_front.png", [], ALL, FR, zoom=1.08))
shots.append(shot("00_overview_back.png", [], ALL, BK, zoom=1.08))
shots.append(shot("01_inserts_H01.png", H01, INS("rail", "stop"), FR, fit=H01, zoom=1.05))
shots.append(shot("01_inserts_H02.png", ["H02_slider_cage"], INS("clamp", "front"), (-0.8, 1.0, -0.4), fit=["H02_slider_cage"], zoom=1.1))
shots.append(shot("01_inserts_H04.png", ["H04_idler_sled"], INS("pull"), (0.5, 0.6, 1.0), fit=["H04_idler_sled"], zoom=1.4))
shots.append(shot("01_inserts_H07.png", ["H07_cage_front_plate"], INS("opto"), FR, fit=["H07_cage_front_plate"], zoom=1.2))
shots.append(shot("02_rail.png", H01 + INS("rail", "stop"), RAIL, FR, fit=H01, zoom=1.05))
shots.append(shot("03_end_stop.png", H01 + INS("rail", "stop") + RAIL, STOP, FR, fit=STOP + ["V_MGN7H_carriage"], zoom=1.6))
B4 = H01 + INS("rail", "stop") + RAIL + STOP
shots.append(shot("04_motor_back.png", B4, MOTOR, BK, fit=["V_NEMA17_pancake"], zoom=2.0))
shots.append(shot("04_motor_front.png", B4, MOTOR, FR, fit=["V_NEMA17_pancake", "V_20T_pulley"], zoom=1.5))
B5 = B4 + MOTOR
shots.append(shot("05_idler_back.png", B5, IDLER, BKLO, fit=IDLER, zoom=2.2))
shots.append(shot("05_idler_front.png", B5, IDLER, FR, fit=IDLER, zoom=2.4))
B6 = B5 + IDLER
shots.append(shot("06_slider.png", B6, SLIDER, FR, fit=SLIDER + ["V_MGN7H_carriage"], zoom=1.5))
B7 = B6 + SLIDER
shots.append(shot("07_belt.png", B7, BELT, SIDE, fit=["V_belt_GT2_6_open"], zoom=1.15))
shots.append(shot("07_clamp.png", B7, BELT, SIDE, fit=["H03_belt_clamp_plate", "H02_slider_cage"], zoom=1.3))
shots.append(shot("08_bench_done.png", [], BENCH, FR, zoom=1.08))
shots.append(shot("09_cup_later.png", BENCH, CUP + FRONT + HOSE, FR, fit=CUP + FRONT + ["H02_slider_cage"], zoom=1.25))
for n, o in OBJ.items():
    o.ViewObject.Visibility = True
    paint(o, colour(n))
print("rendered", len(shots), "to", OUT)
