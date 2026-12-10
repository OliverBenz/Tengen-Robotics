"""Runs inside freecadcmd (started by cadrun.py): are the committed CAD files what the scripts build today?

1. Every committed .FCStd of config.COMMITTED_CAD has the same shapes (volume, area, bounding box, centre of mass) as its CAD baseline
   in tests/baseline/cad/. test_cad.TestCadBuild proves that a fresh build equals the same baseline, so together:
   committed file == fresh build.
2. Every STL/3MF/STEP in config.COMMITTED_EXPORTS has the volume of its part in that (checked) document: STL within 1 %
   (a mesh), STEP within 1e-5. Volume does not depend on the print orientation of the STL. The coupon plates are the
   sum of their group (Plate1, Plate2).

Writes a JSON list of problems to the path in $GOARM_COMMITTED_OUT; an empty list means all fresh.
"""
import json
import os
import sys

import FreeCAD as App
import Mesh
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cadfp import fingerprint  # noqa: E402
from config import COMMITTED_CAD, COMMITTED_EXPORTS, ROOT  # noqa: E402

ROOT = os.environ.get("GOARM_COMMITTED_ROOT", ROOT)       # a copy to check instead (proof that the check can fail)
BASE = os.path.join(ROOT, "tests", "baseline", "cad")

REL = 1e-6       # same tolerance class as baseline.py for volumes, areas and coordinates


def main():
    bad = []
    docs = {}
    for f, slug, dn in COMMITTED_CAD:
        doc = App.openDocument(os.path.join(ROOT, f))
        docs[doc.Name] = doc                                     # the file name without .FCStd
        base = {k.split("/", 1)[1]: v for k, v in json.load(open(os.path.join(BASE, slug + ".json"))).items()
                if k.split("/", 1)[0] == dn}
        cur = fingerprint(doc)
        bad += [f"{f}: shape {k} is in the baseline but not in the file" for k in sorted(base.keys() - cur.keys())]
        bad += [f"{f}: shape {k} is in the file but not in the baseline" for k in sorted(cur.keys() - base.keys())]
        bad += [f"{f}: shape {k} differs from the baseline" for k in sorted(base.keys() & cur.keys())
                if len(base[k]) != len(cur[k]) or any(abs(a - c) > REL * max(1.0, abs(a)) for a, c in zip(base[k], cur[k]))]
    for folder, dn in COMMITTED_EXPORTS.items():
        doc = docs[dn]
        vol = {}
        for o in doc.Objects:
            if o.isDerivedFrom("Part::Feature") and not o.Shape.isNull():
                vol.setdefault(o.Label, o.Shape.Volume)
                vol.setdefault(o.Name, o.Shape.Volume)
        for g in doc.Objects:                                     # coupon: a plate file holds its group's parts
            if g.TypeId == "App::DocumentObjectGroup" and g.Label.startswith("Plate"):
                vol[f"fit_coupon_plate{g.Label[5:]}"] = sum(o.Shape.Volume for o in g.Group if o.isDerivedFrom("Part::Feature"))
        for ext, sub, tol in (("stl", "stl", 0.01), ("3mf", "stl", 0.01), ("step", "step", 1e-5)):
            d = os.path.join(ROOT, folder, sub)
            for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                if not fn.endswith("." + ext):
                    continue
                stem, path = fn[:-len(ext) - 1], os.path.join(d, fn)
                if stem not in vol:
                    bad.append(f"{folder}/{sub}/{fn}: no part of that name in {dn} (left over from a removed part?)")
                    continue
                v = Part.read(path).Volume if ext == "step" else Mesh.Mesh(path).Volume
                if abs(v - vol[stem]) > tol * abs(vol[stem]):
                    bad.append(f"{folder}/{sub}/{fn}: volume {v:.1f} mm3, the part has {vol[stem]:.1f} mm3 (export it again)")
    json.dump(bad, open(os.environ["GOARM_COMMITTED_OUT"], "w"), indent=1)


main()
