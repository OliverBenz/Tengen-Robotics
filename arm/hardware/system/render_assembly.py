"""Whole-robot pictures from Assembly.FCStd (build_assembly.py): hero shots for the assembly guide and the module 3
(L2 spars) and module 5 (electronics tray) step pictures. Run inside the FreeCAD GUI:
    Run in the FreeCAD GUI's Python console (working directory arm/): import runpy; runpy.run_path('hardware/system/render_assembly.py', run_name='__main__')
Hero shots: each module printed in its own PETG colour, aluminium silver, steel screws dark, brass inserts, motors and belts
black. Step pictures: the guide style (done parts light grey, new parts in colour). The camera is fitted to a bounding box
of the chosen links (no selection needed inside the assembly's parts).
"""
import os
import sys

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector as V
from pivy import coin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from renderlib import link_table, MODULE_OF_DOC, OLD, NEW_P, NEW_V, NEW_HW, BRASS, real_colour  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
FN = os.path.join(ROOT, "hardware", "system", "Assembly.FCStd")
OUT_SYS = os.path.join(ROOT, "docs", "guides", "full", "img", "system")
OUT_L2 = os.path.join(ROOT, "docs", "guides", "3_forearm", "img")
OUT_TR = os.path.join(ROOT, "docs", "guides", "5_electronics", "img")
for d_ in (OUT_SYS, OUT_L2, OUT_TR):
    os.makedirs(d_, exist_ok=True)
    for f_ in os.listdir(d_):
        if f_.endswith(".png"):
            os.remove(os.path.join(d_, f_))
for d_ in list(App.listDocuments()):
    if d_.startswith(("Assembly", "J1_Base", "L1_J2", "Head", "Base_Elec", "GoArm_System")):
        App.closeDocument(d_)
doc = App.openDocument(FN)
App.setActiveDocument(doc.Name)
Gui.ActiveDocument = Gui.getDocument(doc.Name)
view = Gui.getDocument(doc.Name).activeView()
Gui.SendMsgToActiveView("OrthographicCamera")
BG = "#F4F3EF"
LK = link_table(doc)
MOD = {}
for n, lk in LK.items():
    dn = lk.LinkedObject.Document.Name
    MOD[n] = {"Base_assembly": "M1", "Elbow_assembly": "M2", "Head_assembly": "M4", "Head": "M3",
              "Electronics": "M5"}.get(dn, "ENV")
pngmeta = __import__("runpy").run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "pngmeta.py"))   # FreeCAD writes the local path into every PNG


def guide_colour(n):
    if n.startswith("HW_"):
        return BRASS if "_insert_" in n else NEW_HW
    return NEW_P if n[:1] in "PQHE" else NEW_V


def paint(o, c, transp=0):
    mat = App.Material()
    mat.DiffuseColor = c
    mat.AmbientColor = tuple(0.35 * x for x in c)
    mat.SpecularColor = (0.2, 0.2, 0.2)
    mat.Shininess = 0.25
    o.ViewObject.ShapeAppearance = (mat,)
    o.ViewObject.Transparency = transp


def show(names_real=(), names_old=(), names_new=(), transp=None):
    """Colour the SOURCE objects (links show them); hide every link not named."""
    transp = transp or {}
    vis = set(names_real) | set(names_old) | set(names_new)
    for n, lk in LK.items():
        lk.ViewObject.Visibility = n in vis
        if n not in vis:
            continue
        src = lk.LinkedObject
        if n in names_new:
            paint(src, guide_colour(n))
        elif n in names_old:
            paint(src, OLD)
        elif MOD[n] == "ENV":
            src.ViewObject.Transparency = 60
            continue
        else:
            paint(src, real_colour(n, MOD[n]), transp.get(n, 0))
        src.ViewObject.LineColor = (0.22, 0.22, 0.22)


def shot(path, names_fit, d, zoom=1.08, size=(1600, 1200)):
    d = V(*d).normalize()
    right = d.cross(V(0, 0, 1)).normalize()
    up = right.cross(d).normalize()
    back = d * -1
    m = App.Matrix(right.x, up.x, back.x, 0, right.y, up.y, back.y, 0, right.z, up.z, back.z, 0, 0, 0, 0, 1)
    q = App.Rotation(m).Q
    cam = view.getCameraNode()
    cam.orientation.setValue(coin.SbRotation(q[0], q[1], q[2], q[3]))
    bb = App.BoundBox()
    for n in names_fit:
        bb.add(LK[n].Shape.BoundBox)
    c = bb.Center
    xs, ys = [], []
    for x in (bb.XMin, bb.XMax):
        for y in (bb.YMin, bb.YMax):
            for z in (bb.ZMin, bb.ZMax):
                p = V(x, y, z) - c
                xs.append(p.dot(right))
                ys.append(p.dot(up))
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    cen = c + right * ((max(xs) + min(xs)) / 2) + up * ((max(ys) + min(ys)) / 2)
    cam.position.setValue(*(cen - d * 3000))
    cam.focalDistance.setValue(3000)
    cam.height.setValue(max(h, w * size[1] / size[0]) * zoom)
    Gui.updateGui()
    view.saveImage(path, size[0], size[1], BG)
    pngmeta["clean"](path)
    return os.path.basename(path)


pick = lambda *pre: [n for n in LK if n.startswith(pre)]
ROBOT = [n for n in LK if MOD[n] != "ENV" and not n.startswith(("X_", "V_bundle", "V_M1_cable"))]
ENV = [n for n in LK if MOD[n] == "ENV" and n != "ENV_table"]
ISO = (-0.62, 0.72, -0.55)
done = []
# ---- hero shots
show(ROBOT + ENV)
done.append(shot(os.path.join(OUT_SYS, "hero_iso.png"), ROBOT + ENV, ISO, zoom=1.04))
show(ROBOT)
done.append(shot(os.path.join(OUT_SYS, "hero_robot.png"), ROBOT, (0.55, 0.75, -0.45), zoom=1.06))
done.append(shot(os.path.join(OUT_SYS, "hero_top.png"), ROBOT, (0.0, 0.001, -1.0), zoom=1.06))
done.append(shot(os.path.join(OUT_SYS, "hero_side.png"), ROBOT, (1.0, 0.0, -0.08), zoom=1.06))
J2Z = [n for n in ROBOT if MOD[n] == "M2" and n.startswith(("Q02", "Q05", "Q07", "Q14", "Q15", "HW_cap", "HW_posts", "HW_swb", "HW_kw"))]
done.append(shot(os.path.join(OUT_SYS, "detail_elbow.png"), J2Z, (-0.55, 0.65, -0.6), zoom=1.35))
TAIL = [n for n in ROBOT if MOD[n] == "M2" and n.startswith(("Q09", "Q10", "Q11", "Q12", "Q13", "V_NEMA17_M2", "V_jack", "HW_car", "HW_legs", "HW_bridge"))]
done.append(shot(os.path.join(OUT_SYS, "detail_tail.png"), TAIL, (0.6, 0.6, -0.6), zoom=1.3))
HEAD = [n for n in ROBOT if MOD[n] == "M4"]
done.append(shot(os.path.join(OUT_SYS, "detail_head.png"), HEAD, (-0.7, 0.6, -0.3), zoom=1.15))
xray = {n: 75 for n in ("P01_top_plate", "P02_base_shell")}
BASE = [n for n in ROBOT if MOD[n] in ("M1", "M5")]
show(BASE, transp=xray)
done.append(shot(os.path.join(OUT_SYS, "detail_base_xray.png"), BASE, (-0.6, 0.75, -0.7), zoom=1.08))
# ---- module 3: L2 spars
SP = ["V_L2_spar_L", "V_L2_spar_R"]
GREYS = [n for n in ROBOT if n not in SP]
show(names_old=GREYS, names_new=SP)
done.append(shot(os.path.join(OUT_L2, "00_l2_overview.png"), ROBOT, ISO, zoom=1.06))
ROOTP = SP + [n for n in ROBOT if MOD[n] == "M2" and n.startswith(("Q05", "Q07", "HW_cap"))]
show(names_old=[n for n in ROOTP if n not in SP], names_new=SP)
done.append(shot(os.path.join(OUT_L2, "02_root_sockets.png"), [n for n in ROOTP if n not in SP], (-0.5, 0.6, -0.65), zoom=1.5))
HEADP = SP + ["H01_head_frame"]
show(names_old=["H01_head_frame"], names_new=SP)
done.append(shot(os.path.join(OUT_L2, "03_head_sockets.png"), ["H01_head_frame"], (-0.75, 0.5, -0.45), zoom=1.3))
show(names_old=[n for n in ROBOT if n not in SP and MOD[n] in ("M2", "M4")], names_new=SP)
done.append(shot(os.path.join(OUT_L2, "04_glued.png"), [n for n in ROBOT if MOD[n] in ("M2", "M3", "M4")], (0.6, 0.6, -0.5), zoom=1.05))
# ---- module 5: electronics tray in the right-hand bay (plate off)
SHELL = ["P02_base_shell"] + pick("HW_ins_P02", "HW_lug", "P08_")
TRAY = ["E01_electronics_tray"]
COMP = pick("C_")
show(names_old=SHELL, names_new=TRAY)
done.append(shot(os.path.join(OUT_TR, "01_tray_in_bay.png"), SHELL, (-0.45, 0.6, -0.85), zoom=1.05))
show(names_old=SHELL + TRAY, names_new=COMP)
done.append(shot(os.path.join(OUT_TR, "02_layout.png"), TRAY + COMP, (-0.4, 0.55, -0.9), zoom=1.2))
done.append(shot(os.path.join(OUT_TR, "03_layout_top.png"), TRAY + COMP, (0.0, 0.001, -1.0), zoom=1.15))
show(ROBOT)
print("rendered", len(done), done)
