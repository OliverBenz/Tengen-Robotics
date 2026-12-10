"""Exploded-view "hero" renders of module 1 (v4.2; run in the FreeCAD GUI after build_parts.py).

Run in the FreeCAD GUI's Python console (working directory arm/): import runpy; runpy.run_path('hardware/1_base/render_exploded.py', run_name='__main__')
Writes docs/guides/1_base/img/hero/m1_hero_*.png (2400 x 1800).
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector as V

FIG = os.path.join(ROOT, "docs", "guides", "1_base", "img", "hero")
W, H = 2400, 1800
DOCNAME = "Base"
src = App.getDocument(DOCNAME) if DOCNAME in App.listDocuments() else \
    App.openDocument(os.path.join(ROOT, "hardware", "1_base", "Base.FCStd"))

# explode offsets (dx, dy, dz) per name prefix; first match wins. v4.2 (D56/D58) stack from the shell up: the drive deck
# hangs under the plate (foot, lower 608, shaft, pulley pair, upper 608, cage, carriages, rail), the rotor with its belt,
# the stop block, the plate with the pull rods and knobs, then the J1 housing and the preload stack on the rotor.
EXPLODE = [
    ("P08_clamp_lug", (0, -45, 0)), ("P02", (0, 0, 0)),
    ("V_scr_foot", (0, 0, 25)), ("P05c", (0, 0, 40)), ("V_608_deck_lower", (0, 0, 55)), ("V_washer8", (0, 0, 62)),
    ("V_shaft", (0, 0, 70)), ("P05_", (0, 0, 85)), ("V_belt_stage1", (0, 0, 85)), ("V_608_deck_upper", (0, 0, 100)),
    ("P05b", (0, 0, 115)), ("V_scr_car_cage", (0, 0, 95)),
    ("V_scr_motor", (0, 0, 30)), ("V_M1", (0, 0, 50)), ("P06", (0, 0, 80)), ("V_scr_car_hanger", (0, 0, 60)),
    ("V_MGN9H", (0, 0, 135)), ("V_scr_rail", (0, 0, 135)), ("V_MGN9_rail", (0, 0, 150)),
    ("P18", (0, 0, 30)), ("P03", (0, 0, 60)), ("V_belt_stage2", (0, 0, 60)),
    ("V_screw_M3x8_anchor", (0, 0, 15)), ("V_pad", (0, 0, 150)), ("V_padpin", (0, 0, 150)), ("P16", (0, 0, 150)),
    ("V_screw_M4x16", (0, 0, 135)), ("V_home_switch", (0, 0, 160)), ("P07", (0, 0, 165)),
    ("P01", (0, 0, 180)), ("V_rod", (0, 0, 200)), ("V_nut_DIN562", (0, 0, 200)), ("V_spring_tension", (0, 0, 200)),
    ("V_washer9021", (0, 0, 200)), ("P23", (0, 0, 200)),
    ("V_6807_lower", (0, 0, 215)), ("V_sleeve", (0, 0, 240)), ("V_screw_M4x20", (0, 0, 265)), ("P10", (0, 0, 240)),
    ("V_6807_upper", (0, 0, 265)), ("V_Al_tube", (0, 0, 90)), ("P17", (0, 0, 280)), ("V_spring_", (0, 0, 290)),
    ("P19", (0, 0, 300)), ("P20", (0, 0, 315)),
]
TOOLS_ETC = ("P21", "P22", "P24", "P25", "P26", "P27", "X_", "V_bundle")


pngmeta = __import__("runpy").run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "pngmeta.py"))   # FreeCAD writes the local path into every PNG


def offset(name):
    for pre, d in EXPLODE:
        if name.startswith(pre):
            return V(*d)
    return V(0, 0, 0)


def make_doc(name, exploded=True, flip=False, skip=(), transp=None):
    for n in list(App.listDocuments()):
        if n.startswith("Hero_"):
            App.closeDocument(n)
    d = App.newDocument(name)
    App.setActiveDocument(name)
    for o in src.Objects:
        if o.TypeId != "Part::Feature" or o.Name.startswith(tuple(skip) + TOOLS_ETC):   # tools and the bundle, not drawn
            continue
        s = o.Shape.copy()
        if exploded:
            s.translate(offset(o.Name))
        if flip:
            s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        n = d.addObject("Part::Feature", o.Name)
        n.Shape = s
        n.ViewObject.ShapeColor = o.ViewObject.ShapeColor
        n.ViewObject.Transparency = (transp or {}).get(o.Name[:3], 0)
        n.ViewObject.LineWidth = 1.0
        n.ViewObject.DisplayMode = "Flat Lines"
    d.recompute()
    Gui.updateGui()
    v = Gui.getDocument(name).mdiViewsOfType("Gui::View3DInventor")[0]
    v.setAnimationEnabled(False)
    return d, v


def shot(v, fname, view, zoom=1.0):
    getattr(v, view)()
    v.fitAll()
    if zoom != 1.0:
        cam = v.getCameraNode()
        try:
            cam.height.setValue(cam.height.getValue() / zoom)
        except Exception:
            pass
    Gui.updateGui()
    v.saveImage(os.path.join(FIG, fname), W, H, "Current")    # keeps the gradient background
    pngmeta["clean"](os.path.join(FIG, fname))


d, v = make_doc("Hero_1")
shot(v, "m1_hero_exploded_iso.png", "viewIsometric")
d, v = make_doc("Hero_2", flip=True, skip=("P02", "P08"))                      # deck from below, no shell
shot(v, "m1_hero_exploded_below.png", "viewIsometric")
d, v = make_doc("Hero_4", skip=("P02", "P08"), transp={"P01": 70})            # drivetrain close-up, plate see-through
shot(v, "m1_hero_drivetrain.png", "viewIsometric")
d, v = make_doc("Hero_3", exploded=False)
shot(v, "m1_hero_assembled.png", "viewIsometric")
for n in list(App.listDocuments()):
    if n.startswith("Hero_"):
        App.closeDocument(n)
App.setActiveDocument(DOCNAME)
print(sorted(f for f in os.listdir(FIG) if f.startswith("m1_hero")))
