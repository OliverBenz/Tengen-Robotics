"""Primitives: cylinders, rings, boxes, slots, belt envelopes and engraved text, placed by their extents.

Vertical shapes take their Z range (z0, z1) and a centre (x, y), which reads closer to the drawings than FreeCAD's
base-point-and-height form.
"""
import math
import os

import Part
from FreeCAD import Vector as V

__all__ = ["FONT", "cyl", "ring", "box", "cbox", "polar", "rounded_rect", "slot", "hull_belt", "rotated", "text_solid"]

# engraved labels: DejaVu Sans Bold (the CAD baseline was made with it; another font changes the engraved geometry).
# GOARM_FONT overrides; otherwise the usual places on Linux (Arch, Debian/Ubuntu, Fedora), macOS and Windows.
_FONTS = [os.environ.get("GOARM_FONT", ""), "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
          "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", os.path.expanduser("~/Library/Fonts/DejaVuSans-Bold.ttf"),
          "/Library/Fonts/DejaVuSans-Bold.ttf", os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "DejaVuSans-Bold.ttf"),
          os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts", "DejaVuSans-Bold.ttf")]
FONT = next((f for f in _FONTS if f and os.path.isfile(f)), _FONTS[1])


def cyl(r: float, z0: float, z1: float, x: float = 0.0, y: float = 0.0) -> Part.Shape:
    """Vertical cylinder of radius r from z0 to z1, axis at (x, y)."""
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))


def ring(ro: float, ri: float, z0: float, z1: float, x: float = 0.0, y: float = 0.0) -> Part.Shape:
    """Vertical tube: outer radius ro, inner radius ri, from z0 to z1."""
    return cyl(ro, z0, z1, x, y).cut(cyl(ri, z0 - 1, z1 + 1, x, y))


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Part.Shape:
    """Axis-aligned box from its extents."""
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cbox(cx: float, cy: float, lx: float, ly: float, z0: float, z1: float, ang: float = 0.0) -> Part.Shape:
    """Box centred at (cx, cy), lx (local x) by ly, turned by ang about Z."""
    b = box(-lx / 2, lx / 2, -ly / 2, ly / 2, z0, z1)
    b.rotate(V(0, 0, 0), V(0, 0, 1), ang)
    b.translate(V(cx, cy, 0))
    return b


def polar(r: float, ang: float) -> tuple[float, float]:
    """(x, y) at radius r and angle ang from +X."""
    a = math.radians(ang)
    return r * math.cos(a), r * math.sin(a)


def rounded_rect(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, r: float) -> Part.Shape:
    """Box with its vertical edges rounded to radius r."""
    b = box(x0, x1, y0, y1, z0, z1)
    edges = [e for e in b.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1e-6]
    return b.makeFillet(r, edges)


def slot(cx: float, cy: float, z0: float, z1: float, length: float, width: float, ang: float) -> Part.Shape:
    """Stadium slot centred at (cx, cy), long axis at angle ang; length between the end-circle centres."""
    s = cbox(cx, cy, length, width, z0, z1, ang)
    dx, dy = polar(length / 2, ang)
    s = s.fuse(cyl(width / 2, z0, z1, cx - dx, cy - dy)).fuse(cyl(width / 2, z0, z1, cx + dx, cy + dy))
    return s.removeSplitter()


def hull_belt(ca: V, cb: V, ra: float, rb: float, z0: float, z1: float, thick: float = 1.0) -> Part.Shape:
    """Closed belt (open-belt tangents) around two pulleys at ca and cb with pitch radii ra and rb, `thick` thick."""

    def outline(rA, rB, za, zb):
        d = cb - ca
        L = d.Length
        ux = d * (1.0 / L)
        nx = V(-ux.y, ux.x, 0)
        phi = math.asin((rB - rA) / L)
        pts = []
        for sgn in (1, -1):  # tangent points on both sides
            c, s = math.cos(phi), math.sin(phi)
            nvec = (nx * c - ux * s) if sgn == 1 else (nx * (-c) - ux * s)
            pts.append((ca + nvec * rA, cb + nvec * rB))
        poly = [pts[0][0], pts[0][1], pts[1][1], pts[1][0], pts[0][0]]
        poly = [V(p.x, p.y, za) for p in poly]
        f = Part.Face(Part.makePolygon(poly)).extrude(V(0, 0, zb - za))
        return f.fuse(cyl(rA, za, zb, ca.x, ca.y)).fuse(cyl(rB, za, zb, cb.x, cb.y)).removeSplitter()

    outer = outline(ra + thick, rb + thick, z0, z1)
    inner = outline(ra, rb, z0 - 1, z1 + 1)
    return outer.cut(inner).removeSplitter()


def rotated(shape: Part.Shape, ang: float, axis_pt: V = V(0, 0, 0)) -> Part.Shape:
    """A copy of shape turned by ang about the vertical axis through axis_pt."""
    s = shape.copy()
    s.rotate(axis_pt, V(0, 0, 1), ang)
    return s


def text_solid(text: str, size: float, cx: float, cy: float, z0: float, depth: float, font: str = FONT) -> Part.Shape:
    """Extruded text centred on (cx, cy), from z0 to z0 + depth: cut it to engrave, fuse it to emboss."""
    if not os.path.isfile(font):
        raise FileNotFoundError(f"font {font} not found: install DejaVu Sans (fonts-dejavu) or set GOARM_FONT to "
                                "DejaVuSans-Bold.ttf")
    chars = Part.makeWireString(text, font, size, 0)
    faces = []
    for wires in chars:
        if wires:
            faces.append(Part.makeFace(wires, "Part::FaceMakerBullseye"))
    sh = Part.makeCompound(faces)
    bb = sh.BoundBox
    sh.translate(V(cx - (bb.XMin + bb.XMax) / 2, cy - (bb.YMin + bb.YMax) / 2, z0))
    return Part.makeCompound([f.extrude(V(0, 0, depth)) for f in sh.Faces])
