"""Printed-fit features (D36, lessons G1/G5): cutting tools for bearing seats, rib bands, horizontal holes and threads.

The *_tool functions return a solid to CUT from the part; boss_rib_tool and iso_thread return material to FUSE onto it.
Diameters come from params (cad(), rib_tip(), bond_ribs() ...), never typed in.
"""
import math

import Part
from FreeCAD import Vector as V

from .shapes import cyl, polar

__all__ = ["rib_seat_tool", "plain_seat_tool", "teardrop_tool", "iso_thread", "boss_rib_tool"]


def rib_seat_tool(d_tip: float, d_bore: float, n_ribs: int, z0: float, z1: float, x: float = 0.0, y: float = 0.0,
                  r_rib: float = 1.0, chamfer: float = 0.6, ang0: float = 0.0) -> Part.Shape:
    """Ribbed bearing seat (vertical axis, mouth at z1).

    The bore d_bore has clearance; n_ribs semicircular ribs (radius r_rib) stand proud of the wall so that their tips
    lie on d_tip. A lead-in cone at the mouth chamfers the bore and the rib tops."""
    tool = cyl(d_bore / 2, z0, z1 + 0.01)
    rc = d_tip / 2 + r_rib  # rib centre radius
    ribs = []
    for i in range(n_ribs):
        px, py = polar(rc, ang0 + 360.0 * i / n_ribs)
        ribs.append(cyl(r_rib, z0 - 1, z1 + 1, px, py))
    tool = tool.cut(Part.makeCompound(ribs))
    h = chamfer + (d_bore - d_tip) / 2  # the cone reaches the rib tips
    cone = Part.makeCone(d_tip / 2 - 0.02, d_bore / 2 + chamfer, h + 0.01, V(0, 0, z1 - h))
    tool = tool.fuse(cone).removeSplitter()
    tool.translate(V(x, y, 0))
    return tool


def plain_seat_tool(d: float, z0: float, z1: float, x: float = 0.0, y: float = 0.0, chamfer: float = 0.6) -> Part.Shape:
    """Plain bore with a lead-in chamfer at the mouth (z1)."""
    tool = cyl(d / 2, z0, z1 + 0.01)
    tool = tool.fuse(Part.makeCone(d / 2, d / 2 + chamfer, chamfer + 0.01, V(0, 0, z1 - chamfer)))
    tool.translate(V(x, y, 0))
    return tool.removeSplitter()


def teardrop_tool(d: float, p0: V, length: float, axis: str = "y", apex: bool = True) -> Part.Shape:
    """Horizontal hole with a 45° teardrop roof (prints without support), apex toward +Z.

    p0: start of the hole axis; axis 'x' or 'y'; length along +axis. apex=False gives a plain round hole."""
    r = d / 2
    circ = Part.Face(Part.Wire(Part.makeCircle(r, V(0, 0, 0), V(0, 0, 1))))
    if apex:
        s = r / math.sqrt(2)
        tri = Part.Face(Part.makePolygon([V(-s, s, 0), V(0, r * math.sqrt(2), 0), V(s, s, 0), V(0, 0, 0), V(-s, s, 0)]))
        circ = circ.fuse(tri).removeSplitter()
        circ = Part.Face(circ.Faces[0].OuterWire) if len(circ.Faces) == 1 else circ
    sol = circ.extrude(V(0, 0, -length))    # profile in local XY, apex at local +Y, along local -Z
    sol.rotate(V(0, 0, 0), V(1, 0, 0), 90)  # (x, y, z) -> (x, -z, y): local -Z -> +Y, apex -> +Z
    if axis == "x":
        sol.rotate(V(0, 0, 0), V(0, 0, 1), -90)  # +Y -> +X
    sol.translate(p0)
    return sol


def iso_thread(d: float, p: float, z0: float, z1: float, x: float = 0.0, y: float = 0.0) -> Part.Shape:
    """Male ISO 60° thread (axis Z), major diameter d, pitch p, from z0 to z1: root core + helical teeth (crest p/8).

    For a nut, cut this shape (with a larger d for the clearance) from the nut blank. The sweep is trimmed BEFORE the
    fuse with the core: trimming the fused solid fails in OCC."""
    r_root = d / 2 - 0.6134 * p
    wc = 0.0625 * p
    wb = 0.4165 * p + 0.2 * math.tan(math.radians(30.0))  # flank half-angle 30° (profile starts 0.2 below the root, K8)
    hel = Part.makeHelix(p, z1 - z0 + 2 * p, r_root - 0.2)
    prof = Part.makePolygon([V(r_root - 0.2, 0, -wb), V(d / 2, 0, -wc), V(d / 2, 0, wc), V(r_root - 0.2, 0, wb),
                             V(r_root - 0.2, 0, -wb)])
    sw = Part.Wire(hel).makePipeShell([prof], True, True)
    sw.translate(V(0, 0, z0 - p))
    teeth = sw.common(Part.makeBox(d + 4, d + 4, z1 - z0, V(-d / 2 - 2, -d / 2 - 2, z0)))
    th = Part.makeCylinder(r_root, z1 - z0, V(0, 0, z0)).fuse(teeth)
    th.translate(V(x, y, 0))
    return th


def boss_rib_tool(d_band: float, d_tip: float, n_ribs: int, z0: float, z1: float, x: float = 0.0, y: float = 0.0,
                  r_rib: float = 1.0, ang0: float = 0.0) -> Part.Shape:
    """Band of diameter d_band with n semicircular ribs whose tips lie on d_tip (bond ribs on a journal)."""
    sh = Part.makeCylinder(d_band / 2, z1 - z0, V(x, y, z0))
    rc = d_tip / 2 - r_rib
    for k in range(n_ribs):
        a = math.radians(ang0 + 360.0 * k / n_ribs)
        sh = sh.fuse(Part.makeCylinder(r_rib, z1 - z0, V(x + rc * math.cos(a), y + rc * math.sin(a), z0)))
    return sh.removeSplitter()
