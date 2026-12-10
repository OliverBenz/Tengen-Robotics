"""Module 1: step pictures for the base assembly guide. Run inside the FreeCAD GUI:
    Run in the FreeCAD GUI's Python console (working directory arm/): import runpy; runpy.run_path('hardware/1_base/render_assembly_steps.py', run_name='__main__')
Reads Base_assembly.FCStd (build_assembly.py). Each step shows the parts added so far in light grey and the
new parts in colour (printed green, bought grey-blue, screws / washers / nuts orange, inserts and sleeves brass),
orthographic, Z up. "From below" pictures are the plate upside down on the bench, as in the deck steps.
"""
import os

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector as V
from pivy import coin

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
OUT = os.path.join(ROOT, "docs", "guides", "1_base", "img")
os.makedirs(OUT, exist_ok=True)
FN = os.path.join(ROOT, "hardware", "1_base", "Base_assembly.FCStd")
for d_ in list(App.listDocuments()):
    if d_.startswith("J1_Base"):
        App.closeDocument(d_)
doc = App.openDocument(FN)
App.setActiveDocument(doc.Name)
Gui.ActiveDocument = Gui.getDocument(doc.Name)
view = Gui.getDocument(doc.Name).activeView()
Gui.SendMsgToActiveView("OrthographicCamera")
OBJ = {o.Name: o for o in doc.Objects if o.TypeId == "Part::Feature"}
OLD = (0.80, 0.80, 0.80)
COL = {"P": (0.33, 0.68, 0.40), "V": (0.45, 0.52, 0.62), "HW": (0.96, 0.50, 0.12), "dark": (0.15, 0.15, 0.15), "brass": (0.85, 0.62, 0.2)}
BG = "#F4F3EF"


pngmeta = __import__("runpy").run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "pngmeta.py"))   # FreeCAD writes the local path into every PNG


def colour(n):
    if n.startswith("HW_"):
        return COL["brass"] if ("_insert_" in n or "_sleeve" in n) else COL["HW"]
    if n.startswith("V_sleeve"):
        return COL["brass"]
    if n.startswith(("V_belt", "V_pad")):
        return COL["dark"]
    return COL["P"] if n.startswith("P") else COL["V"]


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
    view.getCameraNode().orientation.setValue(coin.SbRotation(q[0], q[1], q[2], q[3]))


def shot(fname, old, new, d, fit=None, zoom=1.1, size=(1400, 1050)):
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


TOP = (-0.75, 0.85, -0.8)        # from above, rear-right (y0 = rear wall with the ports and lugs)
TOPF = (0.7, -0.9, -0.75)        # from above, front-left
BOT = (-0.7, 0.8, 0.9)           # from below (the plate upside down on the bench)
SIDE = (-1.0, 0.25, -0.25)

INS = lambda part, m="": [n for n in pick(f"HW_ins_{part}_") if n.endswith(m)]
P01, P02 = ["P01_top_plate"], ["P02_base_shell"]
HOUSING = ["P10_J1_housing_v4"] + pick("V_sleeve_6x5", "HW_housing_")
CASSETTE = ["P17_pusher_ring", "P19_spring_plate"] + pick("V_spring_")
CASSETTE = [n for n in CASSETTE if not n.startswith("V_spring_tension")]
KNOBS = pick("P23_knob", "V_nut_M4_knob", "V_rod_M4x55")
ROTOR = ["P03_J1_rotor_120T_GT2_15", "V_Al_tube_25x2x106_5"]
UPPER, LOWER = ["V_6807_upper"], ["V_6807_lower"]
BELT2, BELT1 = ["V_belt_stage2_GT2_15"], ["V_belt_stage1"]
NUT = ["P20_collar_nut_M34"]
STOPS = ["P16_stop_block"] + INS("P16") + pick("HW_stopblock_", "V_pad", "V_padpin")
SWITCH = ["P07_home_switch_bracket", "V_home_switch_KW11", "V_home_switch_lever"] + INS("P07") + pick("HW_swbracket_", "HW_switch_")
ANCHOR = ["P18_bundle_anchor"] + pick("HW_anchor_")
RAIL = ["V_MGN9_rail_150", "V_MGN9H_cage", "V_MGN9H_hanger"] + pick("HW_rail_")
CAGE = ["P05b_cage", "V_608_deck_upper"] + INS("P05b") + pick("HW_car_cage_")
HANGER = ["P06_motor_hanger"] + pick("HW_car_hanger_")
MOTOR = ["V_M1_NEMA17", "V_M1_connector", "V_M1_pulley_20T_metal"] + pick("HW_motor_")
PAIR = ["P05_intermediate_pulley_pair", "V_shaft_8g6x60", "V_washer8_lower"]
FOOT = ["P05c_foot", "V_608_deck_lower"] + pick("HW_foot_")
TENSION = [n for n in pick("V_spring_tension", "V_washer9021", "V_nut_DIN562")]
BASE = P02 + INS("P02") + pick("P08_clamp_lug", "HW_lug")
PLATEB = pick("HW_plate_")
J1 = P01 + INS("P01") + HOUSING + UPPER + LOWER + ROTOR + BELT2 + CASSETTE + NUT
C = J1 + STOPS + SWITCH + ANCHOR
D = C + RAIL + CAGE + HANGER + MOTOR + PAIR + FOOT + BELT1 + KNOBS + TENSION
ALL = D + BASE + PLATEB

for f_ in os.listdir(OUT):
    if f_.endswith(".png"):
        os.remove(os.path.join(OUT, f_))
PLATE = P01 + INS("P01")
J8 = PLATE + HOUSING + UPPER + LOWER                         # both outer rings in, no rotor yet
PRE = J8 + STOPS + RAIL + HANGER                             # everything that goes on before the tube
J13 = PRE + ROTOR + BELT2 + CASSETTE + NUT
shots = []
shots.append(shot("00_overview_top.png", [], ALL, TOP, zoom=1.05))
shots.append(shot("00_overview_below.png", [], [n for n in ALL if n not in BASE + PLATEB], BOT, zoom=1.05))
shots.append(shot("01_inserts_P01_top.png", P01, INS("P01", "M4"), TOPF, fit=INS("P01", "M4"), zoom=1.9))
shots.append(shot("01_inserts_P01_below.png", P01, INS("P01", "M3"), BOT, fit=INS("P01", "M3"), zoom=1.5))
shots.append(shot("01_inserts_P02.png", P02, INS("P02"), TOP, fit=P02, zoom=1.0))
shots.append(shot("01_inserts_small.png", [], ["P16_stop_block", "P05b_cage", "P07_home_switch_bracket"] + INS("P16") + INS("P05b") + INS("P07"),
                  BOT, zoom=1.1))
shots.append(shot("02_housing.png", PLATE, HOUSING, TOPF, fit=HOUSING, zoom=1.5))
shots.append(shot("03_rotor.png", [], ["P03_J1_rotor_120T_GT2_15"], TOPF, zoom=1.2))
shots.append(shot("04_cassette.png", [], CASSETTE, TOPF, zoom=1.3))
shots.append(shot("05_knob.png", [], [n for n in KNOBS if n.endswith("cage")], SIDE, zoom=1.15))
shots.append(shot("06_upper_ring.png", PLATE + HOUSING, UPPER, TOPF, fit=HOUSING, zoom=1.4))
shots.append(shot("07_deck_glue.png", [], ["P05b_cage", "V_608_deck_upper", "P05c_foot", "V_608_deck_lower"] + PAIR, BOT, zoom=1.2))
shots.append(shot("08_lower_ring.png", PLATE + HOUSING + UPPER, LOWER, BOT, fit=HOUSING, zoom=1.4))
shots.append(shot("09_stops.png", J8, STOPS, BOT, fit=STOPS + ["P10_J1_housing_v4"], zoom=1.3))
shots.append(shot("10_rail_hanger.png", J8 + STOPS, RAIL + HANGER, BOT, fit=RAIL + HANGER, zoom=1.2))
shots.append(shot("11_lugs.png", [], BASE, TOP, fit=BASE, zoom=1.05))
shots.append(shot("12_tube_rotor.png", ["P03_J1_rotor_120T_GT2_15"], ["V_Al_tube_25x2x106_5"], TOPF, fit=ROTOR, zoom=1.2))
shots.append(shot("13_rotor_in.png", PRE, ROTOR + BELT2, SIDE, fit=ROTOR + HOUSING + BELT2, zoom=1.2))
shots.append(shot("13_nut.png", PRE + ROTOR + BELT2, CASSETTE + NUT, TOPF, fit=CASSETTE + HOUSING, zoom=1.4))
shots.append(shot("14_switch_anchor.png", J13, SWITCH + ANCHOR, BOT, fit=SWITCH + ANCHOR + ["P03_J1_rotor_120T_GT2_15"], zoom=1.3))
shots.append(shot("15_cage_motor.png", J13 + SWITCH + ANCHOR, CAGE + MOTOR, BOT, fit=RAIL + CAGE + HANGER + MOTOR, zoom=1.2))
D15 = J13 + SWITCH + ANCHOR + CAGE + MOTOR
shots.append(shot("16_shaft_belts_foot.png", D15, PAIR + FOOT + BELT1, BOT, fit=PAIR + FOOT + BELT1 + BELT2 + ["P03_J1_rotor_120T_GT2_15"], zoom=1.2))
D16 = D15 + PAIR + FOOT + BELT1
shots.append(shot("17_tension.png", D16, KNOBS + TENSION, TOP, fit=KNOBS + TENSION, zoom=1.25))
shots.append(shot("18_closed.png", D + BASE, PLATEB, TOP, fit=ALL, zoom=1.05))
for n, o in OBJ.items():
    o.ViewObject.Visibility = not n.startswith(("P21", "P22", "P24", "P25", "P26", "P27", "P28", "P29", "X_", "V_bundle", "V_M1_cable"))
    paint(o, colour(n))
print("rendered", len(shots), "to", OUT)
