"""The CAD geometry fingerprint of one shape (runs inside FreeCAD; used by cadrun.py and committed_cad.py).

[volume, area, xmin, ymin, zmin, xmax, ymax, zmax, comx, comy, comz]. The centre of mass catches a feature moved inside
a part (a bolt hole 2 mm along a plate keeps the volume, the area and the bounding box; gap review 2026-12-11).
"""
NAMES = ("volume", "area", "xmin", "ymin", "zmin", "xmax", "ymax", "zmax", "comx", "comy", "comz")


def values(s):
    b = s.BoundBox
    solids = [x for x in s.Solids if x.Volume > 1e-9]
    if solids:                                           # volume-weighted over the solids (compounds, links)
        v = sum(x.Volume for x in solids)
        com = [sum(x.Volume * getattr(x.CenterOfMass, a) for x in solids) / v for a in "xyz"]
    else:                                                # shells, wires: the bounding-box centre
        com = [b.Center.x, b.Center.y, b.Center.z]
    return [s.Volume, s.Area, b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax] + com


def fingerprint(doc):
    """{object name: values} for every shape-carrying object of a document."""
    out = {}
    for o in doc.Objects:
        if o.TypeId != "App::Link" and not o.isDerivedFrom("Part::Feature"):
            continue
        try:
            s = o.Shape
        except Exception:
            continue
        if s.isNull():
            continue
        out[o.Name] = values(s)
    return out
