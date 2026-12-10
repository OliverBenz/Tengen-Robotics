"""README picture: the whole arm with every screw, on a real 19 x 19 board with a game in progress, the stone trays and
prisoner bins beside the base, holding a stone over its next point.
Run in the FreeCAD GUI's Python console (working directory arm/): import runpy; runpy.run_path('hardware/system/render_hero.py', run_name='__main__')
Needs hardware/system/Assembly.FCStd (build_assembly.py). Writes docs/img/sente_*.png: the README picture
(sente_hero.png) and five more views of the same scene.

The board, stones, trays and bins are drawn here for the picture only, at the positions of params.LAYOUT. The stone trays
(module 6) are not designed yet: they are shown as plain open boxes of their reserved size.
"""
import math
import os
import sys

import FreeCAD as App
import FreeCADGui as Gui
import Part
from FreeCAD import Vector as V
from pivy import coin

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
sys.path.insert(0, os.path.join(ROOT, "hardware", "lib"))
import params as P  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from renderlib import MODULE_OF_DOC, link_table, real_colour  # noqa: E402

OUT_DIR = os.path.join(ROOT, "docs", "img")
FN = os.path.join(ROOT, "hardware", "system", "Assembly.FCStd")
BG = "#F4F3EF"
LY = P.LAYOUT
WOOD, LINE, BLACK_ST, WHITE_ST = (0.87, 0.70, 0.45), (0.16, 0.12, 0.08), (0.10, 0.10, 0.11), (0.95, 0.95, 0.93)
TRAY_C, TABLE_C = (0.80, 0.80, 0.78), (0.90, 0.89, 0.86)
STONE_D, STONE_H = 22.0, LY["stone_h"]

# a game in progress (column, row from the arm's side), alternating black / white
MOVES = [(3, 15), (15, 3), (15, 15), (3, 3), (2, 13), (16, 5), (13, 16), (5, 2), (9, 9), (13, 3), (16, 13), (2, 5),
         (10, 16), (4, 13), (14, 9), (3, 9), (9, 3), (15, 11), (11, 14), (6, 15), (8, 12), (12, 6)]
HOSHI = [(i, j) for i in (3, 9, 15) for j in (3, 9, 15)]

for d_ in list(App.listDocuments()):
    App.closeDocument(d_)
doc = App.openDocument(FN)
App.setActiveDocument(doc.Name)
gdoc = Gui.getDocument(doc.Name)
Gui.ActiveDocument = gdoc
view = gdoc.activeView()
Gui.SendMsgToActiveView("OrthographicCamera")
LK = link_table(doc)


pngmeta = __import__("runpy").run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "pngmeta.py"))   # FreeCAD writes the local path into every PNG


def paint(o, c, transp=0, shine=0.25):
    mat = App.Material()
    mat.DiffuseColor = c
    mat.AmbientColor = tuple(0.35 * x for x in c)
    mat.SpecularColor = (0.25, 0.25, 0.25)
    mat.Shininess = shine
    o.ViewObject.ShapeAppearance = (mat,)
    o.ViewObject.Transparency = transp
    o.ViewObject.LineColor = (0.22, 0.22, 0.22)


# robot in its real colours
for n, lk in LK.items():
    env = n.startswith("ENV_")
    lk.ViewObject.Visibility = (not env and not n.startswith(("X_", "V_bundle", "V_M1_cable"))) or n.startswith("ENV_clamp")
    if lk.ViewObject.Visibility and not env:
        paint(lk.LinkedObject, real_colour(n, MODULE_OF_DOC.get(lk.LinkedObject.Document.Name, "ENV")))


def add(name, shape, c, transp=0, lines=True, shine=0.25):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    paint(o, c, transp, shine)
    if not lines:
        o.ViewObject.LineColor = c
        o.ViewObject.LineWidth = 0.1
        o.ViewObject.PointColor = c                    # no dark vertex dots (sphere poles)
        o.ViewObject.PointSize = 0.1
    return o


def stone(x, y, z):
    s = Part.makeSphere(1.0)
    m = App.Matrix()
    m.scale(STONE_D / 2, STONE_D / 2, STONE_H / 2)
    s = s.transformGeometry(m)
    s.translate(V(x, y, z + STONE_H / 2))
    return s


def gp(i, j):
    return LY["grid0"][0] + LY["pitch"][0] * i, LY["grid0"][1] + LY["pitch"][1] * j


# table, board, grid, star points
x0, x1, y0, y1, bt = LY["board"]
add("Hero_table", Part.makeBox(1500, 1100, 2, V(-750, -320, -2)), TABLE_C, lines=False)
board = Part.makeBox(x1 - x0, y1 - y0, bt, V(x0, y0, 0))
board = board.makeFillet(3.0, [e for e in board.Edges if abs(e.BoundBox.ZMax - bt) < 1e-6 and abs(e.BoundBox.ZMin - bt) < 1e-6])
add("Hero_board", board, WOOD, lines=False, shine=0.15)
(gx0, gy0), (gx1, gy1) = gp(0, 0), gp(18, 18)
lines = [Part.makeBox(gx1 - gx0 + 0.8, 0.8, 0.2, V(gx0 - 0.4, gp(0, j)[1] - 0.4, bt)) for j in range(19)]
lines += [Part.makeBox(0.8, gy1 - gy0 + 0.8, 0.2, V(gp(i, 0)[0] - 0.4, gy0 - 0.4, bt)) for i in range(19)]
lines += [Part.makeCylinder(2.2, 0.25, V(*gp(i, j), bt)) for i, j in HOSHI]
add("Hero_grid", Part.makeCompound(lines), LINE, lines=False)

# the game
blk = [stone(*gp(i, j), bt) for k, (i, j) in enumerate(MOVES) if k % 2 == 0]
wht = [stone(*gp(i, j), bt) for k, (i, j) in enumerate(MOVES) if k % 2 == 1]

# stone trays (module 6, reserved space) with a heap of stones, and prisoner bins with a few captures
WALL = 3.0


def open_box(xa, xb, ya, yb, h):
    outer = Part.makeBox(xb - xa, yb - ya, h, V(xa, ya, 0))
    inner = Part.makeBox(xb - xa - 2 * WALL, yb - ya - 2 * WALL, h, V(xa + WALL, ya + WALL, WALL))
    return outer.cut(inner)


def heap(xa, xb, ya, yb, z, layers):
    out = []
    for L_ in range(layers):
        r = 0
        y = ya + WALL + STONE_D / 2 + 1 + L_ * 6
        while y < yb - WALL - STONE_D / 2:
            x = xa + WALL + STONE_D / 2 + 1 + (STONE_D / 2 if r % 2 else 0) + L_ * 5
            while x < xb - WALL - STONE_D / 2:
                out.append(stone(x, y, z + L_ * (STONE_H - 2)))
                x += STONE_D + 0.5
            y += STONE_D * math.sqrt(3) / 2
            r += 1
    return out


for sx, side in ((1, "R"), (-1, "L")):
    tx0, tx1 = sorted((sx * LY["tray"][0], sx * LY["tray"][1]))
    bx0, bx1 = sorted((sx * LY["bin"][0], sx * LY["bin"][1]))
    add(f"Hero_tray_{side}", open_box(tx0, tx1, LY["tray"][2], LY["tray"][3], LY["tray"][4]), TRAY_C)
    add(f"Hero_bin_{side}", open_box(bx0, bx1, LY["bin"][2], LY["bin"][3], LY["bin"][4]), TRAY_C)
    pile = heap(tx0, tx1, LY["tray"][2], LY["tray"][3], LY["tray"][4] - STONE_H - 14, 2)
    caps = [stone((bx0 + bx1) / 2 + dx, (LY["bin"][2] + LY["bin"][3]) / 2 + dy, WALL) for dx, dy in ((-20, -10), (8, 14), (24, -18))]
    (blk if side == "L" else wht).extend(pile)
    (wht if side == "L" else blk).extend(caps)

# the arm places the next stone: cup over an empty point, the stone held HOLD mm above the board
TARGET, HOLD = (10, 7), 12.0
Z_MOVING = {"L_" + n for n in ("V_MGN7H_carriage", "H02_slider_cage", "H03_belt_clamp_plate", "H05_fin_collar",
                               "H07_cage_front_plate", "V_plunger_rod", "V_plunger_body_M10", "V_nut_M10x1_upper",
                               "V_nut_M10x1_lower", "V_fitting_PC6_M5", "V_cup_bellows_10", "V_opto_LM393")}
Z_MOVING |= {o.Name for o in doc.getObject("L2_Z_head").Group if o.Name.startswith(("L_HW_carriage_", "L_HW_clamp_",
                                                                                      "L_HW_front_", "L_HW_opto_"))}


def world_bb(name):
    """Bounding box of a link in world coordinates (a link inside a moving App::Part reports its shape in the part's
    frame)."""
    o = doc.getObject(name)
    sh = o.Shape.copy()
    for p in ("J1_rotor_L1", "L2_Z_head"):
        if o in doc.getObject(p).Group:
            sh.transformShape(doc.getObject(p).Placement.toMatrix())
    return sh.BoundBox


def pose(target, hold):
    """Turn J1 and J2 (elbow sign +1, as the firmware does) so the cup axis is over the grid point, and lift the Z
    slider so the held stone's underside is hold mm above the board."""
    a2 = P.ARM["L1"], P.ARM["L2"]
    rot, l2 = doc.getObject("J1_rotor_L1"), doc.getObject("L2_Z_head")
    j2 = world_bb("L_V_J2_tube_Al25x2").Center
    cup_ = world_bb("L_V_cup_bellows_10")
    a1_now = math.degrees(math.atan2(j2.y, j2.x))
    t2_now = math.degrees(math.atan2(cup_.Center.y - j2.y, cup_.Center.x - j2.x)) - a1_now
    x, y = gp(*target)
    c2 = (x * x + y * y - a2[0] ** 2 - a2[1] ** 2) / (2 * a2[0] * a2[1])
    t2 = math.degrees(math.acos(c2))
    s2, c2_ = math.sin(math.radians(t2)), math.cos(math.radians(t2))
    a1 = math.degrees(math.atan2(y, x) - math.atan2(a2[1] * s2, a2[0] + a2[1] * c2_))
    turn = lambda ang, at: App.Placement(V(), App.Rotation(V(0, 0, 1), ang), at)
    rot.Placement = turn(a1 - a1_now, V()).multiply(rot.Placement)
    l2.Placement = turn(a1 - a1_now, V()).multiply(l2.Placement)
    doc.recompute()
    j2 = world_bb("L_V_J2_tube_Al25x2").Center
    l2.Placement = turn((t2 - t2_now + 180) % 360 - 180, V(j2.x, j2.y, 0)).multiply(l2.Placement)
    lift = bt + STONE_H + hold - 1.0 - cup_.ZMin                     # the stone hangs 1 mm into the cup lip
    for o in doc.getObject("L2_Z_head").Group:
        if o.Name in Z_MOVING:
            o.Placement = App.Placement(V(0, 0, lift), App.Rotation()).multiply(o.Placement)
    doc.recompute()


pose(TARGET, HOLD)
# the stone on the cup, over its point
cb = world_bb("L_V_cup_bellows_10")
x_t, y_t = gp(*TARGET)
assert abs(cb.Center.x - x_t) < 0.5 and abs(cb.Center.y - y_t) < 0.5, (cb.Center, x_t, y_t)   # the pose reached it
l2_root, j2_tube = world_bb("L_Q05_J2_rotor_100T_L2_root").Center, world_bb("L_V_J2_tube_Al25x2").Center
assert l2_root.distanceToPoint(j2_tube) < 15, "L2 is off the J2 axis"
blk.append(stone(cb.Center.x, cb.Center.y, cb.ZMin - STONE_H + 1.0))
add("Hero_black", Part.makeCompound(blk), BLACK_ST, lines=False, shine=0.6)
add("Hero_white", Part.makeCompound(wht), WHITE_ST, lines=False, shine=0.6)
doc.recompute()

# cameras: the README picture and the other views of the same scene (all in docs/img/)
VIEWS = [("sente_hero.png", (-0.55, -0.62, -0.56)),         # the player's side, over the board's left-hand corner
         ("sente_human_view.png", (-0.25, -0.85, -0.47)),   # what the player sees across the board
         ("sente_right.png", (0.75, -0.25, -0.55)),         # from the player's right (the player faces -y: right is -x)
         ("sente_left.png", (-0.75, -0.25, -0.55)),         # from the player's left
         ("sente_behind.png", (0.45, 0.75, -0.5)),          # from behind the robot
         ("sente_top.png", (0.0, 0.001, -1.0))]             # plan view: board, reach, trays and bins
bb = App.BoundBox()
for o in doc.Objects:
    if o.Name.startswith("Hero_") and o.Name != "Hero_table":
        bb.add(o.Shape.BoundBox)
for n, lk in LK.items():
    if lk.ViewObject.Visibility and not n.startswith("ENV_"):
        bb.add(world_bb(lk.Name))
W, H = 2000, 1250
cam = view.getCameraNode()


def shot(fname, d):
    d = V(*d).normalize()
    right = d.cross(V(0, 0, 1)).normalize()
    up = right.cross(d).normalize()
    back = d * -1
    m = App.Matrix(right.x, up.x, back.x, 0, right.y, up.y, back.y, 0, right.z, up.z, back.z, 0, 0, 0, 0, 1)
    q = App.Rotation(m).Q
    cam.orientation.setValue(coin.SbRotation(q[0], q[1], q[2], q[3]))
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
    cam.position.setValue(*(cen - d * 4000))
    cam.focalDistance.setValue(4000)
    cam.height.setValue(max(h, w * H / W) * 1.04)
    Gui.updateGui()
    path = os.path.join(OUT_DIR, fname)
    view.saveImage(path, W, H, BG)
    pngmeta["clean"](path)
    print("written", path)


os.makedirs(OUT_DIR, exist_ok=True)
for fname_, d_ in VIEWS:
    shot(fname_, d_)
