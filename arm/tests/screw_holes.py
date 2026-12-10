"""Runs inside freecadcmd (started by cadrun.py): does every hole fit the screw or insert that sits in it?

For every screw (HW_..._M<d>x<L>), jack screw (V_jack_screw_..._M<d>x<L>) and heat-set insert (..._insert_M<d>) of the
committed module assemblies, the narrowest hole around its axis is measured in every printed part it passes. Rules:
- a screw that clamps a part: the clearance hole of its own size, params.cad("m<d>"), never bigger. (The fastener
  overlap checks of the assemblies catch a hole that is too small, not one that is too big: an M2 in an M3 hole passed.)
- a screw through a coaxial heat-set insert or brass sleeve: that insert's or sleeve's bore;
- a screw that cuts its own thread (its target in the module's assembly_hardware.json says "cuts its own thread"):
  exactly params.cad("tap_m<d>") in that part (a Ø2.2 hole for an M2 also passes as a clearance hole: P07, 2026-12-11);
- an insert: params.cad("insert_m<d>") in its own part, no tighter hole in any other.
Tools (T..) are shown in place in the assemblies but come off before the screws go in: not checked.
Writes a JSON list of problems to $GOARM_SCREWS_OUT (empty: every hole fits).
"""
import json
import os
import re
import sys

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from config import ROOT  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "hardware", "lib"))
import params as P  # noqa: E402

DOCS = ["hardware/1_base/Base_assembly.FCStd", "hardware/2_elbow/Elbow_assembly.FCStd", "hardware/4_head/Head_assembly.FCStd"]
PRINTED = re.compile(r"^[PQHE]\d")
SCREW = re.compile(r"^(HW_|V_jack_screw).*_M(\d+)x(\d+)$")
INSERT = re.compile(r"insert_M(\d+)$")
SLEEVE = re.compile(r"sleeve")
TOL = 0.1          # mm on diameter


def axis_of(sh, rmin, rmax):
    """(centre, axis, t0, t1) of the largest cylinder face with a radius in [rmin, rmax]."""
    cyl = [f for f in sh.Faces if f.Surface.__class__.__name__ == "Cylinder" and rmin <= f.Surface.Radius <= rmax]
    if not cyl:
        return None
    f = max(cyl, key=lambda f: (f.Surface.Radius, f.Area))
    a, c = f.Surface.Axis, f.Surface.Center
    ts = [(v.Point - c).dot(a) for v in f.Vertexes] or [0.0]
    return c, a, min(ts), max(ts)


def tube(c, a, t0, t1, r):
    return Part.makeCylinder(r, t1 - t0, c + a * t0, a)


def narrowest(part, c, a, t0, t1):
    """Diameter of the narrowest hole of a part around the axis over [t0, t1]; None if the part is not there."""
    loc = part.common(tube(c, a, t0, t1, 6.0))
    if loc.Volume < 1e-4:
        return None
    if loc.common(tube(c, a, t0, t1, 0.05)).Volume > 1e-5:
        return 0.0
    lo, hi = 0.0, 6.0
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if loc.common(tube(c, a, t0, t1, m)).Volume > 1e-5 else (m, hi)
    return 2 * hi


def coaxial(items, c, a):
    return [n for n, (c2, a2, _, _) in items if (c2 - c).cross(a).Length < 0.3 and abs(a2.dot(a)) > 0.99]


def main():
    bad, n = [], 0
    for f in DOCS:
        doc = App.openDocument(os.path.join(ROOT, f))
        hw = json.load(open(os.path.join(ROOT, os.path.dirname(f), "assembly_hardware.json"), encoding="utf-8"))
        self_tap = {x["name"]: x["target"].split(" ")[0] for x in hw["screws"] if "cuts its own thread" in x["target"]}
        objs = {o.Name: o.Shape for o in doc.Objects
                if (o.TypeId == "App::Link" or o.isDerivedFrom("Part::Feature")) and not o.Shape.isNull()}
        parts = {k: s for k, s in objs.items() if PRINTED.match(k)}
        ins, slv = {}, {}
        for k, s in objs.items():
            mi = INSERT.search(k)
            if mi:
                ax = axis_of(s, int(mi.group(1)) / 2 + 0.3, 6.0)
                if ax:
                    ins[k] = (int(mi.group(1)), ax)
            elif SLEEVE.search(k):
                ax = axis_of(s, 2.5, 4.0)
                if ax:
                    slv[k] = ax
        for k, s in objs.items():
            ms = SCREW.match(k)
            if ms:
                m = int(ms.group(2))
                ax = axis_of(s, m / 2 * 0.75, m / 2 * 1.05)
            elif k in ins:
                m, ax = ins[k]
            else:
                continue
            if ax is None:
                bad.append(f"{f}: {k}: no axis found")
                continue
            c, a, t0, t1 = ax
            bb = tube(c, a, t0, t1, 3.0).BoundBox
            holes = {pn: narrowest(ps, c, a, t0 + 0.05, t1 - 0.05) for pn, ps in parts.items() if ps.BoundBox.intersect(bb)}
            holes = {pn: h for pn, h in holes.items() if h is not None}
            n += 1
            if k in ins:
                bore = P.cad(f"insert_m{m}")
                if not any(abs(h - bore) <= TOL for h in holes.values()):
                    bad.append(f"{f}: {k}: no part has the insert bore Ø{bore} ({holes})")
                bad += [f"{f}: {k}: hole Ø{h:.2f} in {pn} is tighter than the insert (Ø{bore})" for pn, h in holes.items() if h < bore - TOL]
                continue
            via_ins = [x for x in coaxial([(i, v[1]) for i, v in ins.items() if v[0] == m], c, a)]
            via_slv = coaxial(list(slv.items()), c, a)
            if k in self_tap:                                    # the part it cuts its thread in (target "P07 (cuts ...")
                own = [pn for pn in holes if pn.startswith(self_tap[k])]
                tap = P.cad(f"tap_m{m}") if f"tap_m{m}" in P.FIT else None
                if not own or tap is None or any(abs(holes[pn] - tap) > TOL for pn in own):
                    bad.append(f"{f}: {k} cuts its own thread in {self_tap[k]}: hole "
                               + (", ".join(f"Ø{holes[pn]:.2f}" for pn in own) or "not found") + f", params tap_m{m} Ø{tap}")
                holes = {pn: h for pn, h in holes.items() if pn not in own}
            for pn, h in holes.items():
                ok = [P.cad(f"m{m}")] + ([P.cad(f"insert_m{m}")] if via_ins else []) + ([P.cad("sleeve")] if via_slv else [])
                if h < m - 0.05:
                    tap = f"tap_m{m}"
                    if tap not in P.FIT or abs(h - P.cad(tap)) > TOL:
                        bad.append(f"{f}: {k}: cuts its own thread in a Ø{h:.2f} hole in {pn}; "
                                   + (f"params {tap} is Ø{P.cad(tap)}" if tap in P.FIT else f"params has no {tap}"))
                elif not any(h <= d + TOL for d in ok):
                    bad.append(f"{f}: {k}: hole Ø{h:.2f} in {pn} is too big for M{m} (clearance Ø{P.cad(f'm{m}')}"
                               + (", insert" if via_ins else "") + (", sleeve" if via_slv else "") + ")")
        App.closeDocument(doc.Name)
    if n < 180:
        bad.append(f"only {n} screws and inserts found: the naming (HW_..._M<d>x<L>, ..._insert_M<d>) changed?")
    json.dump(bad, open(os.environ["GOARM_SCREWS_OUT"], "w"), indent=1)


main()
