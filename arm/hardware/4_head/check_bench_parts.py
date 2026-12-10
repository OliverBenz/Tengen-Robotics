"""Module 4: virtual assembly of the head with common kit parts (2026-12-05), before printing.

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/4_head/check_bench_parts.py', run_name='__main__')"
Reads Head.FCStd (run build_parts.py first), swaps the design's vendor bodies for kit parts and re-checks the
fit. Kit parts are not measured (D63): every one is checked over the spread of typical listings, so the head fits
whichever size actually arrives:
  - spare NEMA 17 (bench motor instead of the pancake): body 34 / 40 / 48 mm, shaft 20 / 24 mm, pilot Ø22 x 2;
  - belt-kit 20T pulley, 5 mm bore, 6 mm belt: 16 mm long (hub 7) or 17.5 (hub 8.5), flange Ø16 or Ø18;
  - belt-kit 20T idler, 5 mm bore: 8.5 or 11 mm wide (flange to flange), flange Ø18 or Ø19; on one M5 washer (1 mm: two push the idler off the belt line);
  - M5 x 30 idler bolt (screw kit), head Ø8.5 x 5, exactly one M5 washer (1 mm); the MGN7 150 + MGN7H rail set (HIWIN size, already in the model).
Checks per combination: no part overlaps (static, slider at the bottom), the Z stroke sweep of every moving part against the
swapped parts, the belt on the idler teeth (between the flanges), the shaft under both pulley set screws, the M5 thread
length in the sled, the motor body clear of the L2 spars. Writes check_bench_parts.txt.
"""
import itertools
import os
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "4_head")
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis")):
    if p not in sys.path:
        sys.path.insert(0, p)
import contextlib
import io
with contextlib.redirect_stdout(io.StringIO()):
    import zhead_v1 as Z
GZ = Z.GEO
BY = Z.BELT_Y
PX0, PX1 = GZ["plate_x"]
iz, pz = GZ["idler_z"], GZ["pulley_z"]
bx0, bx1 = GZ["belt_x"]

doc = App.openDocument(os.path.join(HERE, "Head.FCStd"))
objs = {o.Name: o.Shape.copy() for o in doc.Objects if o.TypeId == "Part::Feature" and not o.Shape.isNull()}
App.closeDocument(doc.Name)
SWAP = ["V_NEMA17_pancake", "V_20T_pulley", "V_20T_idler", "V_washer_M5_idler", "V_idler_bolt_M5x30"]
MOVING = ["V_MGN7H_carriage", "H02_slider_cage", "H03_belt_clamp_plate", "H05_fin_collar", "H07_cage_front_plate",
          "V_plunger_rod", "V_plunger_body_M10", "V_nut_M10x1_upper", "V_nut_M10x1_lower", "V_fitting_PC6_M5", "V_cup_bellows_10", "V_opto_LM393"]
ALLOWED = {("V_NEMA17", "V_motor_screws_M3x6"), ("H04_idler_sled", "V_idler_bolt"), ("V_20T_pulley", "V_belt_GT2_6_open"),
           ("V_20T_idler", "V_belt_GT2_6_open")}
SLED = objs["H04_idler_sled"].BoundBox
STROKE = GZ["C0"][1] - GZ["C0"][0]
BOLT_L = 30.0                                                                 # M5 x 30 idler bolt


def xcyl(r, x0, x1, y, z):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def flanged(x0, x1, z, r_fl, hub, bore):
    """GT2 pulley / idler: flange 1 | teeth | flange 1 | hub (front)."""
    rp = GZ["pd"] / 2
    xt = x1 - hub
    sh = xcyl(r_fl, x0, x0 + 1.0, BY, z).fuse(xcyl(rp - 0.4, x0 + 0.99, xt - 0.99, BY, z)).fuse(xcyl(r_fl, xt - 1.0, xt, BY, z))
    if hub:
        sh = sh.fuse(xcyl(min(r_fl, 6.5), xt - 0.01, x1, BY, z))
    return sh.cut(xcyl(bore / 2, x0 - 1, x1 + 1, BY, z))


def allowed(a, b):
    return any((a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)) for p, q in ALLOWED)


REPORT, FAILS = [], []


def log(s=""):
    REPORT.append(s)
    print(s)


MOTORS = [(34.0, 20.0), (34.0, 24.0), (40.0, 24.0), (48.0, 24.0)]            # body length, shaft length
PULLEYS = [(16.0, 7.0, 16.0), (17.5, 8.5, 18.0)]                               # length, hub, flange Ø
IDLERS = [(8.5, 18.0), (11.0, 19.0)]                                           # width, flange Ø
WASHERS = [1]                                                                  # exactly one (two push the idler off the belt line)
log("Head (module 4) with kit parts: every listed size combination")
log(f"motor (body, shaft) {MOTORS}; pulley (L, hub, flange) {PULLEYS}; idler (W, flange) {IDLERS}; M5 washers {WASHERS}")
log("")
summary = {}
for (ml, sl), (pl, ph, pf), (iw, ifl), nw in itertools.product(MOTORS, PULLEYS, IDLERS, WASHERS):
    tag = f"motor {ml:.0f}/{sl:.0f}, pulley {pl}/{ph}/Ø{pf:.0f}, idler {iw}/Ø{ifl:.0f}, {nw} washer"
    errs, notes = [], []
    mf = GZ["motor_face_x"]
    mot = box(mf - ml, mf, BY - 21.15, BY + 21.15, *GZ["motor_z"])           # square body where the drawn one sits
    mot = mot.fuse(xcyl(11.0, mf - 0.01, mf + 2.0, BY, pz)).fuse(xcyl(2.5, mf, mf + sl, BY, pz))
    # pulley: teeth centred on the belt (the set screws hold it anywhere on the shaft)
    teeth_mid = (bx0 + bx1) / 2
    p0 = teeth_mid - (pl - ph) / 2
    pul = flanged(p0, p0 + pl, pz, pf / 2, ph, 5.0)
    shaft_tip = mf + sl
    screw_x = p0 + pl - ph / 2                                                 # set screws in the middle of the hub
    if shaft_tip < screw_x + 2.5:
        errs.append(f"shaft ends {screw_x + 2.5 - shaft_tip:.1f} mm short of the set screws")
    # idler on the washers against the plate face; belt must run between its flanges
    i0 = PX1 + nw * 1.0
    idl = flanged(i0, i0 + iw, iz, ifl / 2, 0.0, 5.0)
    if not (i0 + 1.0 <= bx0 + 0.3 and bx1 - 0.3 <= i0 + iw - 1.0):
        errs.append(f"belt {bx0:.1f}–{bx1:.1f} not between the idler flanges {i0 + 1:.1f}–{i0 + iw - 1:.1f}")
    was = xcyl(5.0, PX1, i0, BY, iz).cut(xcyl(2.65, PX1 - 1, i0 + 1, BY, iz))
    head_x = i0 + iw + 0.3
    blt = xcyl(2.5, head_x - BOLT_L, head_x, BY, iz).fuse(xcyl(4.25, head_x, head_x + 5.0, BY, iz))
    eng = SLED.XMax - max(head_x - BOLT_L, SLED.XMin)
    if eng < 5.0:
        errs.append(f"M5 only {eng:.1f} mm in the sled (>= 5)")
    new = dict(zip(SWAP, (mot, pul, idl, was, blt)))
    world = {**{k: v for k, v in objs.items() if k not in SWAP}, **new}
    # static interference of the swapped parts against everything
    for a, sa in new.items():
        for b, sb in world.items():
            if a == b or allowed(a, b) or (b in new and b < a) or not sa.BoundBox.intersect(sb.BoundBox):
                continue
            v = sa.common(sb).Volume
            if v > 0.01:
                errs.append(f"{a} x {b} {v:.1f} mm3")
    # stroke sweep: moving parts vs the swapped parts
    worst = (1e9, "")
    for dz in [5.0 * k for k in range(int(STROKE / 5) + 1)]:
        for m_ in MOVING:
            sh = objs[m_].copy()
            sh.translate(V(0, 0, dz))
            for f_, sf in new.items():
                if not sh.BoundBox.intersect(sf.BoundBox):
                    continue
                d_ = sh.distToShape(sf)[0]
                if d_ < worst[0]:
                    worst = (d_, f"{m_} vs {f_} at +{dz:.0f}")
    if worst[0] < 0.2:
        errs.append(f"sweep: {worst[0]:.2f} mm ({worst[1]})")
    elif worst[0] < 0.5:
        notes.append(f"top of the stroke {worst[0]:.1f} mm from the pulley: firmware stops 1 mm short")
    notes.append(f"M5 {eng:.1f} mm in the sled, shaft {shaft_tip - screw_x:+.1f} mm past the set screws, "
                 f"sweep closest {'—' if worst[0] > 1e8 else f'{worst[0]:.1f} mm'}")
    log(f"  [{'OK' if not errs else 'FAIL'}] {tag}: " + ("; ".join(errs) if errs else "; ".join(notes)))
    if errs:
        FAILS.append(tag)
    summary[tag] = errs

n = len(summary)
log(f"\nRESULT: ALL CHECKS PASS ({n} of {n} combinations fit)" if not FAILS else f"\nRESULT: FAIL: {n - len(FAILS)} of {n} combinations fit: " + " | ".join(FAILS))
if not os.environ.get("GOARM_NO_EXPORT"):     # tests: check only
    open(os.path.join(HERE, "check_bench_parts.txt"), "w").write("\n".join(REPORT) + "\n")
