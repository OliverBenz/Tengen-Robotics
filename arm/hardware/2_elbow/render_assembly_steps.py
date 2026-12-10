"""Module 2: step pictures for the elbow assembly guide. Run inside the FreeCAD GUI:
    Run in the FreeCAD GUI's Python console (working directory arm/): import runpy; runpy.run_path('hardware/2_elbow/render_assembly_steps.py', run_name='__main__')
Reads Elbow_assembly.FCStd (build_assembly.py). Same look as the base and head guides: parts added so far light
grey, new parts in colour (printed green, bought grey-blue, screws orange, inserts brass), orthographic, Z up.
"""
import os

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector as V
from pivy import coin

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
OUT = os.path.join(ROOT, "docs", "guides", "2_elbow", "img")
os.makedirs(OUT, exist_ok=True)
for f_ in os.listdir(OUT):
    if f_.endswith(".png"):
        os.remove(os.path.join(OUT, f_))
FN = os.path.join(ROOT, "hardware", "2_elbow", "Elbow_assembly.FCStd")
for d_ in list(App.listDocuments()):
    if d_.startswith("L1_J2"):
        App.closeDocument(d_)
doc = App.openDocument(FN)
App.setActiveDocument(doc.Name)
Gui.ActiveDocument = Gui.getDocument(doc.Name)
view = Gui.getDocument(doc.Name).activeView()
Gui.SendMsgToActiveView("OrthographicCamera")
OBJ = {o.Name: o for o in doc.Objects if o.TypeId == "Part::Feature"}
OLD = (0.80, 0.80, 0.80)
COL = {"P": (0.33, 0.68, 0.40), "V": (0.45, 0.52, 0.62), "HW": (0.96, 0.50, 0.12), "dark": (0.15, 0.15, 0.15), "brass": (0.85, 0.62, 0.2),
       "alu": (0.72, 0.76, 0.8), "red": (0.8, 0.2, 0.2)}
BG = "#F4F3EF"


pngmeta = __import__("runpy").run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "pngmeta.py"))   # FreeCAD writes the local path into every PNG


def colour(n):
    if n.startswith("HW_"):
        return COL["brass"] if "_insert_" in n else COL["HW"]
    if n.startswith(("V_belt", "V_stop_pad")):
        return COL["dark"]
    if n.startswith(("V_L1_spar", "V_J2_tube", "V_shaft", "V_fixture")):
        return COL["alu"]
    if n.startswith(("V_jack", "V_washer")):
        return COL["HW"]
    if n.startswith(("V_spring", "V_tension_spring", "V_J2_home")):
        return COL["red"]
    return COL["P"] if n.startswith(("Q", "T")) else COL["V"]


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
    right = d.cross(V(0, 0, 1)).normalize()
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


ISO = (-0.6, 0.75, -0.6)          # from above, front (-y) right
ISO2 = (0.6, 0.75, -0.6)          # from above, front left (tail side nearer)
BOT = (-0.6, 0.75, 0.6)           # from below
INS = lambda part: pick(f"HW_ins_{part}_")
Q01, Q02 = ["Q01_L1_hub_tail"], ["Q02_J2_floor_block"]
SPARS = pick("V_L1_spar")
TUBE = ["V_J2_tube_Al25x2", "Q03_J2_inner_sleeve"]
ROTOR = ["Q05_J2_rotor_100T_L2_root"] + INS("Q05")
RING_LO, RING_UP = ["V_6807_lower"], ["V_6807_upper"]
CASS = ["Q06_J2_pusher"] + pick("V_spring_J2", "T01_J2_cassette_clip")
JOINT = ["Q04_J2_spacer_ring", "Q08_J2_collar", "Q07_J2_cap"] + pick("HW_cap_")
PAIR = ["Q11_J2_pulley_30T_72T", "V_608_lower", "V_shaft_8x40"]
BRIDGE = ["Q10_J2_bridge", "V_608_upper"]
MOTOR = ["Q13_M2_upper_bracket", "V_NEMA17_M2", "V_20T_GT2_M2"] + pick("HW_motor_")
RAIL1 = ["V_MGN9_rail_L1", "V_MGN9C_carriage_sled"] + pick("HW_rail_L1_")
SLED = ["Q09_J2_sled"] + INS("Q09") + pick("HW_car_sled_")
RAIL2 = ["V_MGN9_rail_M2", "V_MGN9C_carriage_M2"] + pick("HW_rail_M2_")
PLATE = ["Q12_M2_base_plate"] + INS("Q12") + pick("HW_car_M2_")
LEGS = pick("HW_legs_")
BELTS = pick("V_belt_")
JACK = pick("V_jack_screw", "V_washer9021", "V_tension_spring")
POSTS = pick("Q14_", "V_stop_pad", "HW_posts_")
SWITCH = ["Q15_J2_home_switch_bracket", "V_J2_home_switch_KW11", "V_J2_home_switch_lever"] + pick("HW_swbracket_", "HW_kw11_")
CABLE = ["Q20_J2_lower_tie", "Q16_L1_cable_duct"] + pick("HW_tie_", "HW_duct_")
LATE = ["Q17_L1_duct_lid", "Q18_L1_tie_block", "Q19_L1_hub_cover"]
FIXT = ["T02_J2_fixture_square_block", "T03_J2_fixture_V_block", "V_fixture_bar_Al40x5x350"]
FRAME = Q01 + INS("Q01") + Q02 + INS("Q02") + SPARS
ALL = FRAME + TUBE + ROTOR + RING_LO + RING_UP + CASS[:1] + pick("V_spring_J2") + JOINT + PAIR + BRIDGE + MOTOR + RAIL1 + SLED + RAIL2 + PLATE \
    + LEGS + BELTS + JACK + POSTS + SWITCH + CABLE + LATE

shots = []
shots.append(shot("00_overview.png", [], ALL, ISO, zoom=1.05))
shots.append(shot("00_tail.png", [], [n for n in ALL if n not in SPARS], ISO2, fit=SLED + PLATE + MOTOR + JACK, zoom=1.15))
shots.append(shot("01_inserts_Q01.png", Q01, INS("Q01"), ISO, fit=Q01, zoom=1.1))
shots.append(shot("01_inserts_Q02.png", Q02, INS("Q02"), ISO, fit=Q02, zoom=1.1))
shots.append(shot("01_inserts_Q09_Q12.png", ["Q09_J2_sled", "Q12_M2_base_plate"], INS("Q09") + INS("Q12"), ISO2,
                  fit=["Q09_J2_sled", "Q12_M2_base_plate"], zoom=1.1))
shots.append(shot("01_inserts_Q05.png", ["Q05_J2_rotor_100T_L2_root"], INS("Q05"), ISO, fit=["Q05_J2_rotor_100T_L2_root"], zoom=1.1))
shots.append(shot("03_rotor_ring.png", ["Q05_J2_rotor_100T_L2_root"], RING_LO, BOT, fit=["Q05_J2_rotor_100T_L2_root"], zoom=1.1))
shots.append(shot("04_pair_bench.png", [], PAIR + BRIDGE, ISO, zoom=1.3))
shots.append(shot("05_cassette.png", [], CASS[:1] + pick("V_spring_J2"), ISO, zoom=1.3))
shots.append(shot("06_motor.png", [], MOTOR, BOT, zoom=1.2))
shots.append(shot("07_rail_L1.png", Q01 + INS("Q01"), RAIL1, ISO2, fit=Q01, zoom=1.05))
shots.append(shot("08_frame.png", Q01 + INS("Q01") + Q02 + INS("Q02") + RAIL1, SPARS, ISO, fit=FRAME, zoom=1.05))
shots.append(shot("09_fixture.png", FRAME + RAIL1, TUBE + RING_LO + RING_UP + ["Q04_J2_spacer_ring"] + FIXT, ISO, fit=TUBE + FIXT + Q02, zoom=1.15))
J9 = FRAME + RAIL1 + TUBE
shots.append(shot("10_sled_plate.png", J9, SLED + RAIL2 + PLATE + MOTOR + LEGS, ISO2, fit=SLED + RAIL2 + PLATE + MOTOR, zoom=1.15))
J10 = J9 + SLED + RAIL2 + PLATE + MOTOR + LEGS
shots.append(shot("11_pair_belts.png", J10, PAIR + BRIDGE + BELTS + pick("HW_bridge_"), ISO2, fit=PAIR + BRIDGE + SLED + PLATE, zoom=1.15))
J11 = J10 + PAIR + BRIDGE + BELTS + pick("HW_bridge_")
shots.append(shot("12_jack.png", J11, JACK, ISO2, fit=JACK + SLED, zoom=1.15))
J12 = J11 + JACK
shots.append(shot("13_joint.png", J12, ROTOR + RING_LO + RING_UP + CASS[:1] + pick("V_spring_J2") + JOINT, ISO, fit=ROTOR + JOINT + Q02, zoom=1.15))
J13 = J12 + ROTOR + RING_LO + RING_UP + CASS[:1] + pick("V_spring_J2") + JOINT
shots.append(shot("14_posts.png", J13, POSTS, ISO, fit=POSTS + Q02, zoom=1.15))
shots.append(shot("15_switch.png", J13 + POSTS, SWITCH, ISO2, fit=SWITCH + ["Q05_J2_rotor_100T_L2_root"], zoom=1.3))
J15 = J13 + POSTS + SWITCH
shots.append(shot("16_cable.png", J15, CABLE, BOT, fit=CABLE + Q02, zoom=1.05))
shots.append(shot("17_hub.png", J15 + CABLE, LATE, ISO, fit=LATE, zoom=1.5))
for n, o in OBJ.items():
    o.ViewObject.Visibility = not n.startswith(("T0", "V_fixture", "V_bundle"))
    paint(o, colour(n))
print("rendered", len(shots), "to", OUT)
