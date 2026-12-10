"""Geometry helpers for the CAD build scripts (run inside FreeCAD).

    import sys; sys.path.insert(0, "hardware/lib")   # from arm/
    from cadlib import box, cyl, gt2_pulley, overhang_scan

Contents, one file per topic:

    shapes.py     primitives: cylinders, rings, boxes, slots, belt envelopes, engraved text
    gt2.py        GT2 (2 mm pitch) pulleys: pitch and outer diameter, the toothed profile
    features.py   printed-fit features: crush-rib and plain bearing seats, bond-rib bands, teardrop holes, ISO threads
    printcheck.py print checks: the overhang scan (and its self-test), print mass
    parallel.py   par_map: run a check over many items in parallel FreeCAD worker processes

The shape builders return a new Part.Shape and leave their arguments unchanged; gt2_pd/gt2_od return a diameter,
polar a point, the print checks and par_map their results. Lengths in mm, angles in degrees.
"""
from .shapes import *  # noqa: F401,F403
from .gt2 import *  # noqa: F401,F403
from .features import *  # noqa: F401,F403
from .printcheck import *  # noqa: F401,F403
from .parallel import *  # noqa: F401,F403
