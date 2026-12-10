"""Standard views of the system model (run in the FreeCAD GUI after build_system.py).
    Run in the FreeCAD GUI's Python console (working directory arm/): import runpy; runpy.run_path('hardware/system/render_system.py', run_name='__main__')
Writes docs/guides/full/img/system/system_v1_<view>.png."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
import FreeCAD as App
import FreeCADGui as Gui

OUT = os.path.join(ROOT, "docs", "guides", "full", "img", "system")
doc = App.getDocument("System")
App.setActiveDocument(doc.Name)
Gui.ActiveDocument = Gui.getDocument(doc.Name)
v = Gui.ActiveDocument.ActiveView
try:
    v.setAnimationEnabled(False)                  # view changes animate: a shot taken mid-animation shows the old camera
except Exception:
    pass


pngmeta = __import__("runpy").run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "pngmeta.py"))   # FreeCAD writes the local path into every PNG


def shot(name, setup, ghosts=True, w=1600, h=1100):
    for o in doc.Objects:
        if o.Name.startswith("Ghost_"):
            o.ViewObject.Visibility = ghosts
        if o.Name == "ENV_table":
            o.ViewObject.Visibility = False          # the table dwarfs the robot in a fit
    setup()
    for _ in range(3):
        Gui.updateGui()
    v.saveImage(os.path.join(OUT, f"system_v1_{name}.png"), w, h, "White")
    pngmeta["clean"](os.path.join(OUT, f'system_v1_{name}.png'))


def fit_iso():
    v.viewIsometric()
    v.fitAll()


def human_side():
    """Elevated view from the human's side of the board (+Y), looking at the robot."""
    v.viewIsometric()
    v.setCameraOrientation(App.Rotation(App.Vector(0, 0, 1), 180).multiply(v.getCameraOrientation()))
    v.fitAll()


def top():
    v.viewTop()
    v.fitAll()


def front():
    v.viewFront()
    v.fitAll()


def closeup():
    """J2 elbow and Z head, from front-right."""
    import FreeCAD
    v.viewIsometric()
    sel = [o for o in doc.Objects if o.Name.startswith(("J2_", "Z_", "Q02", "Q04", "L2_"))]
    Gui.Selection.clearSelection()
    for o in sel:
        Gui.Selection.addSelection(o)
    Gui.SendMsgToActiveView("ViewSelection")
    Gui.Selection.clearSelection()


def zoom_on(prefixes, rot=None):
    def f():
        v.viewIsometric()
        if rot is not None:
            v.setCameraOrientation(App.Rotation(App.Vector(0, 0, 1), rot).multiply(v.getCameraOrientation()))
        Gui.Selection.clearSelection()
        for o in doc.Objects:
            if o.Name.startswith(prefixes):
                Gui.Selection.addSelection(o)
        Gui.SendMsgToActiveView("ViewSelection")
        Gui.Selection.clearSelection()
    return f


shot("iso", fit_iso, ghosts=False)
shot("closeup_z_head", zoom_on(("Z_",), 180), ghosts=False)
shot("closeup_l1_tail_drive", zoom_on(("J2_sled", "M2_", "J2_72T", "J2_belt_202", "J2_jack", "J2_tension", "L1_MGN9", "J2_M8"), 90), ghosts=False)
shot("closeup_z_head_back", zoom_on(("Z_",), 0), ghosts=False)
shot("iso_ghosts", fit_iso, ghosts=True)
shot("human_side", human_side, ghosts=False)
shot("top", top, ghosts=True)
shot("front", front, ghosts=False)
shot("closeup_j2_head", closeup, ghosts=False)
shot("closeup_elbow", zoom_on(("J2_rotor", "J2_cap", "Q02", "J2_6807", "J2_tube", "J2_inner", "J2_belt_852"), 200), ghosts=False)
for o in doc.Objects:
    if o.Name.startswith("Ghost_") or o.Name == "ENV_table":
        o.ViewObject.Visibility = True
print("rendered")
