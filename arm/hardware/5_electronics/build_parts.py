"""Module 5: base electronics tray (D63: simple, zip-tied, any board size fits).

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/5_electronics/build_parts.py', run_name='__main__')"
Checks only:     GOARM_NO_EXPORT=1 freecadcmd -c "import runpy; runpy.run_path('hardware/5_electronics/build_parts.py', run_name='__main__')"  (checks only, writes nothing)

One printed tray E01 drops into the free right-hand bay of the base shell (P02, module 1): between the partition and the
side wall, against the rear wall, notched round the top-plate bolt boss. Every board, the pump and the valve are held by
cable ties through a 10 mm grid of slots, so no board or pump size has to be known; the tray stands on feet so the ties pass
under it. Two strips of double-sided tape hold it down (the top plate closes the bay above it).
The components are drawn as typical-size boxes (layout guide for the manual, not exact): perfboard 50 x 70 with the
Pico 2 and the three TMC2209, two LM2596, two MOSFET modules, the vacuum sensor, the pump and the vent valve.
Checks: printable, inside the bay without touching any module 1 part, the boxes inside the tray and under the top plate,
the Pico USB end at the rear port, the cable/hose bundle notch left free, overhangs.
"""
import json
import os
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(ROOT, "hardware", "lib"),):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh  # noqa: E402
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
import hwlib  # noqa: E402
import params as P  # noqa: E402
from cadlib import box, cyl, overhang_scan  # noqa: E402
from partsdoc import PartsDoc  # noqa: E402

EXPORT = os.environ.get("GOARM_NO_EXPORT") is None
DOC = "Electronics"

# ---- module 1 base (read from its saved document: single source)
J1DOC = os.path.join(ROOT, "hardware", "1_base", "Base_assembly.FCStd")   # with every screw, nut and insert (1_base/build_assembly.py):
# the lug nuts inside the rear wall are hardware, not parts; checked against the plain J1 document they were invisible (D69)
j1 = App.openDocument(J1DOC)
J1 = {o.Name: o.Shape.copy() for o in j1.Objects if o.TypeId == "Part::Feature" and not o.Shape.isNull()}
App.closeDocument(j1.Name)
SHELL = J1["P02_base_shell"]
sb = SHELL.BoundBox
FLOOR = 4.0                                    # shell floor top (module 1, JDM.FLOOR_TOP)
TOP = 72.0                                     # top-plate underside (module 1 Z["shell_top"])
WALL = 3.2
PARTITION_X1 = 17.4                            # right face of the partition
CLR = 0.6                                      # side play: drops in by hand
# top-plate bolt bosses in the bay (x, y, r), read from the shell's M4 insert holes: single source (the typed list missed the
# move of the rear boss to y -168, D67, 2026-12-08)
BOSSES = sorted((round(op.x, 1), round(op.y, 1), 6.0) for m_, op, *_ in hwlib.find_inserts(SHELL, (4,)) if op.x > PARTITION_X1 and op.y < -40.0)
BUNDLE = (PARTITION_X1, 42.0, -84.0)           # keep free: x from the partition to 42, y from -84 forward (bundle exit)

TX = (PARTITION_X1 + CLR, sb.XMax - WALL - CLR)
TY = (sb.YMin + WALL + CLR, -52.0)
T_PLATE, FOOT_H, FOOT_R = 2.5, 4.0, 4.0
Z0 = FLOOR + FOOT_H                            # tray underside (feet below it)
SLOT = (2.6, 5.0)                                                                                      # zip tie 2.5 x 100
ZT = Z0 + T_PLATE
COMP = [  # name, x0, y0, size x, size y, height
    ("C_perfboard_Pico2_3xTMC2209", TX[0] + 3.0, TY[0] + 1.0, 50.0, 70.0, 22.0),       # along the partition, USB at the rear port
    ("C_LM2596_24V_to_12V", 73.5, TY[0] + 11.0, 21.0, 43.0, 14.0),                     # in front of the right lug screw tips (D69)
    ("C_LM2596_24V_to_5V", 73.5, TY[0] + 56.0, 21.0, 43.0, 14.0),
    ("C_MOSFET_pump", 96.0, TY[0] + 26.0, 14.0, 34.0, 12.0),          # in front of the rear boss (y -168, D67)
    ("C_MOSFET_valve", 96.0, TY[0] + 62.0, 14.0, 34.0, 12.0),
    ("C_vacuum_sensor", TX[0] + 3.0, TY[0] + 73.0, 20.0, 20.0, 12.0),
    ("C_vent_valve", 42.0, TY[0] + 73.0, 30.0, 15.0, 18.0),
    ("C_pump", 43.0, -84.0, 54.0, 30.0, 40.0),
]


def tray():
    """E01: plate with the zip-tie slot grid, notched round the bundle corner and the bolt bosses, on feet."""
    tr = box(TX[0], TX[1], TY[0], TY[1], Z0, Z0 + T_PLATE)
    tr = tr.cut(box(BUNDLE[0] - 1, BUNDLE[1], BUNDLE[2], TY[1] + 1, Z0 - 1, Z0 + T_PLATE + 1))          # bundle corner
    for bx_, by_, br_ in BOSSES:                                                                          # boss notches (they locate it)
        tr = tr.cut(cyl(br_ + 1.0, Z0 - 1, Z0 + T_PLATE + 1, bx_, by_))
        tr = tr.cut(box(bx_ - br_ - 1.0, TX[1] + 1, by_ - br_ - 1.0 if by_ > -100 else TY[0] - 1, by_ if by_ < -100 else by_ + br_ + 1.0,
                        Z0 - 1, Z0 + T_PLATE + 1))
    FEET = []
    for i in range(int((TX[1] - TX[0] - 10) // 10) + 1):
        for j in range(int((TY[1] - TY[0] - 10) // 10) + 1):
            x, y = TX[0] + 5 + 10 * i + 5, TY[0] + 5 + 10 * j + 5
            if (i % 3 == 1) and (j % 3 == 1):
                FEET.append((x, y))                                                                        # feet every 30 mm
                continue
            tr = tr.cut(box(x - SLOT[0] / 2, x + SLOT[0] / 2, y - SLOT[1] / 2, y + SLOT[1] / 2, Z0 - 1, Z0 + T_PLATE + 1))
    for x, y in FEET:
        pad_ = cyl(FOOT_R, Z0, Z0 + T_PLATE, x, y)
        if tr.common(pad_).Volume >= 0.98 * pad_.Volume:                                                  # only under solid tray
            tr = tr.fuse(cyl(FOOT_R, FLOOR, Z0 + 0.01, x, y))
    return tr.removeSplitter()


def build() -> PartsDoc:
    """The tray and the component boxes in the document "Electronics" (an open one is replaced)."""
    m = PartsDoc(DOC, ("Printed", "Components"))
    m.add("E01_electronics_tray", tray(), (0.95, 0.55, 0.15), "Printed")
    for n_, x0, y0, sx, sy, h in COMP:
        m.add(n_, box(x0, x0 + sx, y0, y0 + sy, ZT, ZT + h), (0.2, 0.5, 0.25) if "perf" in n_ or "LM" in n_ or "MOS" in n_
              else (0.4, 0.4, 0.45), "Components", 30)
    m.doc.recompute()
    return m


def run_checks(m):
    """[1] printable  [2] in the base bay  [3] components  [4] overhangs. Returns the report lines."""
    OBJ = {o.Name: o for o in m.doc.Objects}
    REPORT, FAILS = [], []


    def log(s=""):
        REPORT.append(s)
        print(s)


    def check(name, ok, msg):
        log(f"  [{'OK' if ok else 'FAIL'}] {name}: {msg}")
        if not ok:
            FAILS.append(name)


    E = OBJ["E01_electronics_tray"].Shape
    log("[1] Printable:")
    bb = E.BoundBox
    check("E01 printable", E.isValid() and len(E.Solids) == 1 and max(bb.XLength, bb.YLength) <= 240 and bb.ZLength <= 240,
          f"solids {len(E.Solids)}, box {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f}, ~{E.Volume / 1000 * 1.27 * 0.55:.0f} g")
    log("[2] In the base bay (module 1 parts, from Base.FCStd):")
    hits = [n for n, s in J1.items() if s.BoundBox.intersect(E.BoundBox) and s.common(E).Volume > 0.01]
    check("tray notches at the shell's plate-bolt bosses", len(BOSSES) == 2, f"{BOSSES} (from the P02 M4 inserts right of the partition)")
    check("tray clear of every module 1 part", not hits, f"{hits or 'clear'}")
    gap_ = E.common(box(-200, 200, -300, 100, Z0, TOP)).distToShape(SHELL)[0]                       # the plate, feet on the floor
    check("tray drops in by hand", 0.3 <= gap_ <= 1.5, f"closest side gap of the plate to the shell {gap_:.2f} mm (0.3–1.5); feet on the floor")
    log("[3] Components (typical sizes):")
    allc = Part.makeCompound([OBJ[c[0]].Shape for c in COMP])
    hits_c = [n for n, s in J1.items() if s.BoundBox.intersect(allc.BoundBox) and s.common(allc).Volume > 0.01]
    check("component boxes clear of module 1 parts", not hits_c, f"{hits_c or 'clear'}")
    ov = [(a[0], b[0]) for i, a in enumerate(COMP) for b in COMP[i + 1:] if OBJ[a[0]].Shape.common(OBJ[b[0]].Shape).Volume > 0.01]
    check("components do not overlap", not ov, f"{ov or 'none'}")
    top_ = max(ZT + c[5] for c in COMP)
    check("components under the top plate", top_ <= TOP - 3.0, f"tallest top {top_:.1f} vs plate underside {TOP:.1f} (3 mm room)")
    pb = OBJ["C_perfboard_Pico2_3xTMC2209"].Shape.BoundBox
    check("Pico USB end at the rear port", pb.YMin - sb.YMin <= WALL + 2.0 and pb.XMin <= 70.0 <= pb.XMax,
          f"board rear edge {pb.YMin - sb.YMin - WALL:.1f} mm from the rear wall, x {pb.XMin:.0f}–{pb.XMax:.0f} over the port centre 70")
    bund = box(BUNDLE[0], BUNDLE[1], BUNDLE[2], -40.0, FLOOR, TOP)
    check("bundle corner free", bund.common(Part.makeCompound([E, allc])).Volume <= 0.01, "hose + cables reach the floor at the partition notch")
    log("[4] Overhangs (print: top face on the bed, feet up):")
    big_, tot_, rows_ = overhang_scan(E.copy(), (V(1, 0, 0), 180.0), run=P.PRINT["overhang_run"], bridge_span=P.PRINT["bridge_span"])
    check("E01 overhangs", big_ <= P.PRINT["overhang_max"], f"largest {big_:.1f} mm2")
    log(f"\nRESULT: {'ALL CHECKS PASS' if not FAILS else 'FAIL: ' + ', '.join(FAILS)}")
    return REPORT


def export(m, REPORT):
    """STEP + STL (print orientation) of E01, Electronics.FCStd, check_report.txt, parts.json."""
    doc, OBJ = m.doc, {o.Name: o for o in m.doc.Objects}
    import Mesh  # noqa: E402
    for d_ in ("step", "stl"):
        os.makedirs(os.path.join(HERE, d_), exist_ok=True)
    o = OBJ["E01_electronics_tray"]
    o.Shape.exportStep(os.path.join(HERE, "step", o.Name + ".step"))
    import MeshPart  # noqa: E402
    sh_ = o.Shape.copy()                                              # STL in its print orientation (top face down), on Z = 0
    sh_.rotate(V(0, 0, 0), V(1, 0, 0), 180.0)
    sh_.translate(V(-sh_.BoundBox.Center.x, -sh_.BoundBox.Center.y, -sh_.BoundBox.ZMin))
    MeshPart.meshFromShape(Shape=sh_, LinearDeflection=0.02, AngularDeflection=0.2).write(os.path.join(HERE, "stl", o.Name + ".stl"))
    doc.saveAs(os.path.join(HERE, DOC + ".FCStd"))
    open(os.path.join(HERE, "check_report.txt"), "w").write("\n".join(REPORT) + "\n")
    json.dump(dict(source="hardware/5_electronics/build_parts.py",
                   printed=[dict(name=o.Name, g=round(o.Shape.Volume / 1000 * 1.27 * 0.55), orient="top face on the bed, feet up")]),
              open(os.path.join(HERE, "parts.json"), "w"), indent=1)
    print(f"saved {DOC}.FCStd, E01 STEP + STL, check_report.txt")


if __name__ == "__main__":
    m_ = build()
    report_ = run_checks(m_)
    if EXPORT:
        export(m_, report_)
