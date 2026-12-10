"""GT2 (2 mm pitch) pulleys: pitch and outer diameter, and a printable toothed pulley body.

The groove is our own parametric approximation of the published GT2 2 mm dimensions: a circular bottom of radius
GT2_RG (+ grow) at depth GT2_DEPTH below the outer diameter, opening with straight flanks to the outer diameter.
"""
from __future__ import annotations   # type hints like float | None on Python < 3.10 (older FreeCAD)

import math

import Part
from FreeCAD import Vector as V

__all__ = ["GT2_PITCH", "GT2_PLD", "GT2_DEPTH", "GT2_RG", "GT2_FLANK", "gt2_pd", "gt2_od", "gt2_profile_face",
           "gt2_pulley"]

GT2_PITCH = 2.0
GT2_PLD = 0.254   # pitch line differential (OD = PD - 2 * PLD)
GT2_DEPTH = 0.76  # groove depth below the OD
GT2_RG = 0.555    # groove bottom radius
GT2_FLANK = 20.0  # deg, groove flank opening angle (each side) toward the OD


def gt2_pd(z: int) -> float:
    """Pitch diameter of a z-tooth pulley."""
    return z * GT2_PITCH / math.pi


def gt2_od(z: int) -> float:
    """Outer diameter of a z-tooth pulley."""
    return gt2_pd(z) - 2 * GT2_PLD


def gt2_profile_face(z: int, grow: float = 0.05, scale: float = 1.0) -> Part.Shape:
    """Toothed disc (XY plane, z = 0) of a z-tooth pulley.

    grow: extra groove radius, compensating printed grooves that come out small (params.GT2_GROW).
    scale: pitch (OD) scale for PETG shrink (params.GT2_SCALE); the groove shape stays nominal (lesson E8: never scale
    in the slicer)."""
    od = gt2_od(z) * scale
    ro = od / 2
    rg = GT2_RG + grow
    rc = ro - GT2_DEPTH + rg  # groove circle centre radius
    disc = Part.Face(Part.Wire(Part.makeCircle(ro)))
    # one groove at angle 0: circle + flank trapezoid out past the OD
    circ = Part.Face(Part.Wire(Part.makeCircle(rg, V(rc, 0, 0))))
    t = math.tan(math.radians(GT2_FLANK))
    r_out = ro + 0.3
    w_in = rg
    w_out = rg + (r_out - rc) * t
    trap = Part.Face(Part.makePolygon([V(rc, -w_in, 0), V(r_out, -w_out, 0), V(r_out, w_out, 0), V(rc, w_in, 0),
                                       V(rc, -w_in, 0)]))
    groove = circ.fuse(trap).removeSplitter()
    grooves = []
    for i in range(z):
        g = groove.copy()
        g.rotate(V(0, 0, 0), V(0, 0, 1), 360.0 * i / z)
        grooves.append(g)
    return disc.cut(Part.makeCompound(grooves)).removeSplitter()


def gt2_pulley(z: int, zt0: float, zt1: float, x: float = 0.0, y: float = 0.0, bore: float | None = None,
               flange: float = 1.5, flange_extra: float = 2.0, grow: float = 0.05, toothed: bool = True,
               scale: float = 1.0, top_cone: bool = True) -> Part.Shape:
    """Pulley body: the toothed band from zt0 to zt1 plus a flange of thickness `flange` on each side.

    toothed=False: the band is a plain cylinder at the OD (fast preview, bought pulleys).
    top_cone: the top flange (an overhang when printed upright) is flat from the band out to OD/2 + max(0, flange_extra
    - flange), where the belt edge bears, then a 45 deg cone to the rim (review K12, j1cad G8). False for bought parts.
    scale: shrink compensation of the tooth profile only (pitch); never scale a whole part in the slicer, which would
    also scale bores and journals (lesson E8)."""
    od = gt2_od(z) * scale
    if toothed:
        band = gt2_profile_face(z, grow, scale).extrude(V(0, 0, zt1 - zt0))
        band.translate(V(0, 0, zt0))
    else:
        band = Part.makeCylinder(od / 2, zt1 - zt0, V(0, 0, zt0))
    fr = od / 2 + flange_extra
    body = band
    if flange > 0:
        body = body.fuse(Part.makeCylinder(fr, flange, V(0, 0, zt0 - flange)))
        if top_cone:
            r_flat = max(od / 2, fr - flange)
            prof = Part.makePolygon([V(0, 0, zt1), V(r_flat, 0, zt1), V(fr, 0, zt1 + fr - r_flat), V(fr, 0, zt1 + flange),
                                     V(0, 0, zt1 + flange), V(0, 0, zt1)])
            body = body.fuse(Part.Face(prof).revolve(V(0, 0, 0), V(0, 0, 1), 360))
        else:
            body = body.fuse(Part.makeCylinder(fr, flange, V(0, 0, zt1)))
    if bore:
        body = body.cut(Part.makeCylinder(bore / 2, zt1 - zt0 + 2 * flange + 2, V(0, 0, zt0 - flange - 1)))
    body = body.removeSplitter()
    body.translate(V(x, y, 0))
    return body
