"""Standard fasteners for the assembly models (hardware/*/build_assembly.py): screws, washers, nuts, inserts, sleeves.

Every shape is built along -Z from the origin (head at the origin, tip toward -Z); placed(shape, at, d) puts it in the
model. Head and washer sizes follow ISO 7380 / 7380-2 / 4762 and DIN 125 / 9021 / 985 / 562; insert sizes come from
params. find_inserts() locates the heat-set insert holes of a printed part, so the assembly can fill each one.
"""
import math

import FreeCAD as App
import Part
from FreeCAD import Vector as V

import params as P

# head diameter, head height, hex key (mm), by thread size M
BUTTON = {2: (3.5, 1.1, 1.3), 3: (5.7, 1.65, 2.0), 4: (7.6, 2.2, 2.5)}  # ISO 7380 button head
SOCKET = {3: (5.5, 3.0, 2.5), 4: (7.0, 4.0, 3.0)}                       # ISO 4762 socket head
FLANGED = {4: (9.4, 2.2, 2.5)}                                          # ISO 7380-2 (flange diameter as head diameter)
# washers: outer diameter, inner diameter, thickness
W125 = {2: (5.0, 2.2, 0.3), 3: (7.0, 3.2, 0.5), 4: (9.0, 4.3, 0.8)}     # DIN 125
W9021 = {4: (12.0, 4.3, 1.0)}                                           # DIN 9021 (large)
# nuts: across flats, height
NYLOCK = {4: (7.0, 5.0)}                                                # DIN 985
HEXNUT = {2: (4.0, 1.6)}                                                # ISO 4032
KIT = {2: (6, 8, 12), 3: (8, 10, 12, 16, 20), 4: (20,)}                 # lengths in a common M2-M4 screw kit
STD = (4, 5, 6, 8, 10, 12, 14, 16, 20, 25, 30)                          # standard screw lengths
INS_D = {3: P.cad("insert_m3"), 4: P.cad("insert_m4")}                  # insert hole diameter in the CAD
INS_L = {3: P.INSERT["M3"].L, 4: P.INSERT["M4"].L}
BRASS, STEEL = (0.85, 0.65, 0.25), (0.75, 0.76, 0.8)                    # display colours


def placed(shape: Part.Shape, at_, d) -> Part.Shape:
    """Place a shape built along -Z (tip toward -Z): turn -Z onto direction d and move the origin to at_."""
    shape.Placement = App.Placement(V(*at_), App.Rotation(V(0, 0, -1), V(*d)))
    return shape


def shank(m: float, L: float) -> Part.Shape:
    """Screw shank of diameter m and length L below the origin, with a 0.3 mm chamfer at the tip."""
    s = Part.makeCylinder(m / 2, L, V(0, 0, -L))
    return s.cut(Part.makeCylinder(m, 0.3, V(0, 0, -L)).cut(Part.makeCone(m / 2 - 0.3, m / 2, 0.3, V(0, 0, -L))))


def hexagon(rc: float, z0: float, h: float) -> Part.Shape:
    """Hexagonal prism with corner radius rc, from z0 to z0 + h."""
    pts = [V(rc * math.cos(math.radians(a)), rc * math.sin(math.radians(a)), z0) for a in range(0, 360, 60)]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, h))


def screw_shape(kind: str, m: int, L: float) -> Part.Shape:
    """Screw of kind "socket", "button" or "flanged", thread M m, length L (under the head)."""
    if kind == "socket":
        dk_, k_, s_ = SOCKET[m]
        head = Part.makeCylinder(dk_ / 2, k_, V(0, 0, 0)).cut(hexagon(s_ / math.sqrt(3), k_ * 0.45, k_))
    else:
        dk_, k_, s_ = (BUTTON if kind == "button" else FLANGED)[m]
        if kind == "flanged":
            head = Part.makeCylinder(dk_ / 2, 0.6, V(0, 0, 0)).fuse(
                Part.makeCone(BUTTON[m][0] / 2, BUTTON[m][0] / 2 * 0.55, k_, V(0, 0, 0)))
        else:
            head = Part.makeCone(dk_ / 2, dk_ / 2 * 0.55, k_, V(0, 0, 0)).fuse(Part.makeCylinder(dk_ / 2, 0.25 * k_, V(0, 0, 0)))
        head = head.cut(hexagon(s_ / math.sqrt(3), k_ * 0.35, k_))
    return head.fuse(shank(m, L)).removeSplitter()


def washer_shape(od: float, idd: float, t: float) -> Part.Shape:
    """Flat washer below the origin."""
    return Part.makeCylinder(od / 2, t, V(0, 0, -t)).cut(Part.makeCylinder(idd / 2, t + 2, V(0, 0, -t - 1)))


def nut_shape(m: float, af: float, h: float) -> Part.Shape:
    """Hex nut (across flats af, height h) below the origin."""
    return hexagon(af / math.sqrt(3), -h, h).cut(Part.makeCylinder(m / 2, h + 2, V(0, 0, -h - 1)))


def insert_shape(m: int) -> Part.Shape:
    """Heat-set insert for thread M m, with its knurl grooves, below the origin."""
    od, L = INS_D[m], INS_L[m]
    sh = Part.makeCylinder(od / 2, L, V(0, 0, -L)).cut(Part.makeCylinder(m / 2, L + 2, V(0, 0, -L - 1)))
    for k_ in range(int(L // 1.2)):
        z_ = -0.6 - 1.2 * k_
        sh = sh.cut(Part.makeCylinder(od / 2 + 1, 0.35, V(0, 0, z_ - 0.175)).cut(
            Part.makeCylinder(od / 2 - 0.18, 1, V(0, 0, z_ - 0.5))))
    return sh


def sleeve_shape(L: float) -> Part.Shape:
    """Brass compression-limiter sleeve (Ø6 / Ø5) of length L below the origin."""
    return Part.makeCylinder(3.0, L, V(0, 0, -L)).cut(Part.makeCylinder(2.5, L + 2, V(0, 0, -L - 1)))


def find_inserts(sh: Part.Shape, mm=(3, 4)) -> list:
    """Heat-set insert holes in a printed part: [(m, open end, unit axis into the part, depth, other end open?)].

    Coaxial cylinder faces of an insert-hole radius are merged; the open end is the one with no material just
    outside it."""
    seen = []
    for f in sh.Faces:
        if f.Surface.__class__.__name__ != "Cylinder":
            continue
        m = next((m_ for m_ in mm if abs(f.Surface.Radius - INS_D[m_] / 2) < 0.005), None)
        if m is None:
            continue
        a = V(f.Surface.Axis)
        a.normalize()
        c = f.Surface.Center
        hit = next((s for s in seen if (c - s["c"]).cross(s["a"]).Length < 0.05 and abs(a.dot(s["a"])) > 0.999), None)
        ref = hit or dict(c=c, a=a, m=m, t0=1e9, t1=-1e9)
        for v in f.Vertexes:
            t = (v.Point - ref["c"]).dot(ref["a"])
            ref["t0"], ref["t1"] = min(ref["t0"], t), max(ref["t1"], t)
        if hit is None:
            seen.append(ref)
    out = []
    for s in seen:
        e0, e1 = s["c"] + s["a"] * s["t0"], s["c"] + s["a"] * s["t1"]
        o0 = not sh.isInside(e0 - s["a"] * 0.5, 0.01, True)
        o1 = not sh.isInside(e1 + s["a"] * 0.5, 0.01, True)
        op, into = (e0, s["a"]) if o0 else (e1, s["a"] * -1)
        out.append((s["m"], op, into, s["t1"] - s["t0"], o0 and o1))
    return out
