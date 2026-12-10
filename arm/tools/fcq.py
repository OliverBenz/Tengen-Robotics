#!/usr/bin/env python3
"""Quick geometry questions to a saved FreeCAD document, headless (module-gate tool, T32).

    python3 tools/fcq.py <doc.FCStd> <command> [args]

Commands (shape names as in the document):
    list                                  all Part::Feature names with bbox
    bbox    NAME                          bounding box
    down    NAME [ROT]                    down-facing faces (nz < -0.72) > 20 mm²: type, area, z above the part bottom, bbox
                                          ROT = X180 | X90 | X-90 | Y90 | Y-90 (print orientation)
    scan    NAME [ROT]                    cadlib.overhang_scan result in that orientation (as the CAD gate counts it)
    slice   NAME Z [X0 X1 Y0 Y1]          section area at height Z (optionally inside a box), mm²
    line    NAME Z X0 Y0 X1 Y1 [N]        solid (#) / air (.) along a line at height Z, N samples (default 60)
    dist    NAME_A NAME_B                 minimum distance
    common  NAME_A NAME_B                 common volume, mm³
    py      "<python>"                    any expression/statement; `doc`, `S(name)` (shape), `V`, `Part` are defined

Example:  fcq.py hardware/1_base/Base.FCStd down P06_motor_hanger
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))   # arm/

BODY = r'''
import sys
sys.path.insert(0, ROOT + "/hardware/lib")
import FreeCAD as App, Part
from FreeCAD import Vector as V
doc = App.openDocument(DOC)
S = lambda n: doc.getObject(n).Shape
ROTS = {"X180": (V(1, 0, 0), 180), "X90": (V(1, 0, 0), 90), "X-90": (V(1, 0, 0), -90), "Y90": (V(0, 1, 0), 90),
        "Y-90": (V(0, 1, 0), -90)}
def out(*a):
    print("FCQ", *a)
def rot(sh, r):
    sh = sh.copy()
    if r:
        sh.rotate(V(0, 0, 0), *ROTS[r])
    return sh
def bb(b):
    return f"x {b.XMin:.1f}..{b.XMax:.1f} y {b.YMin:.1f}..{b.YMax:.1f} z {b.ZMin:.1f}..{b.ZMax:.1f}"
cmd, a = CMD, ARGS
if cmd == "list":
    for o in doc.Objects:
        if o.TypeId == "Part::Feature":
            out(o.Name, bb(o.Shape.BoundBox))
elif cmd == "bbox":
    out(a[0], bb(S(a[0]).BoundBox))
elif cmd == "down":
    sh = rot(S(a[0]), a[1] if len(a) > 1 else None)
    z0 = sh.optimalBoundingBox().ZMin
    for f in sh.Faces:
        u0, u1, v0, v1 = f.ParameterRange
        n = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
        if n.z < -0.72 and f.Area > 20:
            out(f.Surface.__class__.__name__, f"{f.Area:.0f} mm²", f"z+{f.BoundBox.ZMin - z0:.1f}", bb(f.BoundBox),
                f"nz {n.z:.2f}", f"holes {len(f.Wires) - 1}")
elif cmd == "scan":
    import cadlib, params
    r = a[1] if len(a) > 1 else None
    big, tot, rows = cadlib.overhang_scan(S(a[0]), ROTS[r] if r else None, run=params.PRINT["overhang_run"],
                                          bridge_span=params.PRINT["bridge_span"])
    out(f"largest {big:.0f} mm², total {tot:.0f} mm²", [(round(x), round(z, 1)) for x, z in rows[:8]])
elif cmd == "slice":
    sh, z = S(a[0]), float(a[1])
    b = sh.BoundBox
    x0, x1, y0, y1 = (float(v) for v in a[2:6]) if len(a) >= 6 else (b.XMin - 1, b.XMax + 1, b.YMin - 1, b.YMax + 1)
    out(f"{sh.common(Part.makeBox(x1 - x0, y1 - y0, 0.01, V(x0, y0, z))).Volume / 0.01:.1f} mm² at z {z}")
elif cmd == "line":
    sh, z, x0, y0, x1, y1 = S(a[0]), *(float(v) for v in a[1:6])
    n = int(a[6]) if len(a) > 6 else 60
    out("".join("#" if sh.isInside(V(x0 + (x1 - x0) * k / (n - 1), y0 + (y1 - y0) * k / (n - 1), z), 1e-3, True) else "."
                for k in range(n)))
elif cmd == "dist":
    out(f"{S(a[0]).distToShape(S(a[1]))[0]:.3f} mm")
elif cmd == "common":
    out(f"{S(a[0]).common(S(a[1])).Volume:.3f} mm³")
elif cmd == "py":
    try:
        out(eval(a[0]))
    except SyntaxError:
        exec(a[0])
else:
    out("unknown command", cmd)
'''


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    doc = os.path.abspath(os.path.join(ROOT, sys.argv[1]))
    code = f"ROOT = {ROOT!r}\nDOC = {doc!r}\nCMD = {sys.argv[2]!r}\nARGS = {sys.argv[3:]!r}\n" + BODY
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
        path = f.name
    try:
        p = subprocess.run(["freecadcmd", "-c", f"exec(open({path!r}).read())"], capture_output=True, text=True)
    finally:
        os.unlink(path)
    lines = [ln[4:] for ln in (p.stdout + p.stderr).splitlines() if ln.startswith("FCQ ")]
    err = [ln for ln in (p.stdout + p.stderr).splitlines() if "Error" in ln or "Traceback" in ln]
    print("\n".join(lines) if lines else "(no output)")
    if err:
        print("\n".join(err[-5:]))
    return 0 if lines else 1


if __name__ == "__main__":
    sys.exit(main())
