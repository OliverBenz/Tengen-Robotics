"""Print checks: down-facing area that would need support (the overhang scan) and the printed mass of a part.

The CAD gate of every printed part runs overhang_scan in the part's print orientation and accepts at most
params.PRINT["overhang_max"] mm² of unsupported face (review j1cad G8, j1cad2 H1). overhang_selftest() proves the scan
on synthetic parts with known answers.
"""
import math
import os

import Part
from FreeCAD import Vector as V

from .parallel import par_map

__all__ = ["overhang_scan", "overhang_scan_many", "overhang_selftest", "print_mass"]

_LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # hardware/lib, for the worker processes


def _supported_edge_pts(s: Part.Shape, f: Part.Face, step: float = 1.0) -> list:
    """Points on the edges of face f with material directly below, just outside the face (a wall continues under the
    edge: the overhang starts there)."""
    out = []
    for e in f.Edges:
        k = max(3, min(60, int(e.Length / step) + 1))
        for b in e.discretize(Number=k):
            try:
                uv = f.Surface.parameter(b)
                nrm = f.normalAt(*uv)
                t = e.tangentAt(e.Curve.parameter(b))
            except Exception:
                continue
            d = nrm.cross(t)
            if d.Length < 1e-6:
                continue
            d.normalize()
            if f.isInside(b + d * 0.2, 1e-3, True):
                d = d * -1  # outward, away from the face
            if s.isInside(b + d * 0.3 + V(0, 0, -0.3), 1e-3, True):
                out.append(b)
    return out


def overhang_scan(shape: Part.Shape, rot=None, nz_lim: float = -0.72, z_tol: float = 0.3, n: int = 8,
                  run: float = 1.5, bridge_span: float = 10.0):
    """Down-facing area of a part in its print orientation.

    rot: (axis Vector, angle deg) applied about the origin before the scan (None = as modelled).
    A surface point counts when its outward normal has z < nz_lim (more than ~44° from vertical) and it lies more than
    z_tol above the bed, unless
      - it lies within `run` of a supported edge (an edge with material directly below just outside the face: the
        point overhangs a wall by at most `run`, which prints), or
      - it lies on a flat ceiling (normal z < -0.99) with supported edge points on two opposite sides (angle > 154°),
        each within bridge_span: a bridge.
    Helical B-spline faces (printed threads: 60° flanks about 1 mm deep, proven on coupon T) are skipped.

    Returns (largest face area, total area, [(area, z above the bed), ...]); an area is the face area times the share of
    its sampled points that count."""
    s = shape.copy()
    if rot:
        s.rotate(V(0, 0, 0), rot[0], rot[1])
    z0 = s.optimalBoundingBox().ZMin  # B-spline control points make BoundBox loose
    rows = []
    for f in s.Faces:
        if f.Surface.__class__.__name__ == "BSplineSurface" and f.BoundBox.ZLength > 1.0:
            continue  # thread flank
        u0, u1, v0, v1 = f.ParameterRange
        tot = 0
        cand = []
        for i in range(n):
            for j in range(n):
                u = u0 + (u1 - u0) * (i + 0.5) / n
                v = v0 + (v1 - v0) * (j + 0.5) / n
                p = f.valueAt(u, v)
                if not f.isInside(p, 1e-4, True):
                    continue
                tot += 1
                nrm = f.normalAt(u, v)  # outward (the face orientation is already applied)
                if nrm.z < nz_lim and p.z > z0 + z_tol:
                    cand.append((p, nrm.z < -0.99))
        if not cand:
            continue
        sup = _supported_edge_pts(s, f)
        hit, zs = 0, []
        for p, flat in cand:
            near = [(b - p) for b in sup if (b - p).Length <= bridge_span]
            if any(w.Length <= run for w in near):
                continue  # a short overhang off a wall
            if flat and any(a.dot(b) < -0.9 * a.Length * b.Length for k_, a in enumerate(near) for b in near[k_ + 1:]):
                continue  # a bridge between two supports
            hit += 1
            zs.append(p.z)
        if tot and hit:
            rows.append((f.Area * hit / tot, sum(zs) / len(zs) - z0))
    rows.sort(reverse=True)
    return (rows[0][0] if rows else 0.0), sum(a for a, _ in rows), rows


def overhang_scan_many(jobs: list, **kw) -> list:
    """overhang_scan for many parts at once, in parallel workers (par_map); same results.

    jobs: [(shape, rot)]; keyword arguments go to overhang_scan."""
    src = ("import sys\nsys.path.insert(0, %r)\nimport cadlib\n" % _LIB
           + "def fn(S, C, it):\n"
           + "    k, rot = it\n"
           + "    r = cadlib.overhang_scan(S['s%d' % k], (V(*rot[0]), rot[1]) if rot else None, **C)\n"
           + "    return [r[0], r[1], [list(x) for x in r[2]]]\n")
    shapes = {f"s{k}": sh for k, (sh, _) in enumerate(jobs)}
    items = [(k, ((rot[0].x, rot[0].y, rot[0].z), rot[1]) if rot else None) for k, (_, rot) in enumerate(jobs)]
    return [(r[0], r[1], [tuple(x) for x in r[2]]) for r in par_map(src, shapes, items, ctx=kw)]


def overhang_selftest() -> list:
    """Synthetic parts with a known answer (review j1cad2 H1): [(name, largest area, overhang expected, ok)]."""
    res = []
    post = Part.makeBox(10, 100, 30)
    # flat cantilevers 9 and 30 mm wide off a post top: must count
    for w in (9.0, 30.0):
        sh = post.fuse(Part.makeBox(w, 100, 3, V(10, 0, 27)))
        res.append((f"cantilever {w:.0f} x 100", sh, True))
    # slopes 20 mm deep off a wall: 30° from horizontal must count; 46° and 50° (≤ 44° from vertical) print
    for a in (30.0, 46.0, 50.0):
        dx = 20.0 * math.cos(math.radians(a))
        dz = 20.0 * math.sin(math.radians(a))
        pr_ = Part.Face(Part.makePolygon([V(10, 0, 10), V(10, 0, 10 + dz + 3), V(10 + dx, 0, 10 + dz + 3),
                                          V(10 + dx, 0, 10 + dz), V(10, 0, 10)])).extrude(V(0, 100, 0))
        res.append((f"slope {a:.0f}° from horizontal", post.fuse(pr_), a < 46.0))
    # an 8 mm bridge between two posts, a 1 mm ledge, a box with a vertical hole: must not count
    res.append(("bridge 8 mm", post.fuse(Part.makeBox(10, 100, 30, V(18, 0, 0))).fuse(Part.makeBox(28, 100, 3, V(0, 0, 30))),
                False))
    res.append(("ledge 1 mm", post.fuse(Part.makeBox(11, 100, 10, V(0, 0, 30))), False))
    res.append(("box with hole", Part.makeBox(20, 20, 20).cut(Part.makeCylinder(4, 30, V(10, 10, -5))), False))
    out = []
    for nm, sh, want in res:
        big, _, _ = overhang_scan(sh.removeSplitter())
        out.append((nm, big, want, (big > 20.0) == want))
    return out


def print_mass(shape: Part.Shape, rho: float = 1.27e-6, shell: float = 1.2, infill: float = 0.25) -> float:
    """Printed mass (kg): a shell of `shell` mm over the surface (perimeters, top and bottom skins) plus `infill` of
    the core. A slicer-like estimate; a flat 55 % of solid overstates large blocks."""
    v_sh = min(shape.Area * shell, shape.Volume)
    return rho * (v_sh + infill * (shape.Volume - v_sh))
