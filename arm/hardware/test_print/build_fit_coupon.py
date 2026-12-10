"""Fit-test coupon v4.2 (D36, D56, reviews B-9 and K1-K12): measures this printer's real fits before any functional part.

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/test_print/build_fit_coupon.py', run_name='__main__')"
Checks only:     GOARM_NO_EXPORT=1 freecadcmd -c "import runpy; runpy.run_path('hardware/test_print/build_fit_coupon.py', run_name='__main__')"

Every value comes from hardware/lib/params/ (single source, lessons E4): the bond ribs from params.bond_ribs /
bond_ribs_boss, the same functions every CAD script calls (K1). After measuring, the corrections go into params.DELTA /
GT2_GROW / GT2_SCALE / THREAD and every CAD script regenerates (the coupon included). Each sheet row names its tuning
class (K2) and the range a printer behaving like params.PRINT gives ("expect as printed", K3).

Plate 1 "bearings" (print first: it gates module 1): A1-A3 6807 OD bond-rib bores, B1-B3 6807 OD sand-to-fit bores,
          C1-C3 Ø35 sand-to-fit bands, D1-D3 Ø35 bond-rib bands, F1-F3 608 seats (press)
Plate 2 "parts": T M34x2 collar stub + N1-N3 nuts, P pusher ring with 3 coil-spring pockets, R 120T ring (scale),
          E1-E3 Ø25 tube bond bores, G1-G3 GT2 30T on Ø8 bond bores, S1/S2 Ø16 spar sockets, I small holes, M sanding mandrel
Slicer: PETG, 0.2 mm layers, 4 walls, 25 % infill, outer wall first, XY hole compensation 0, elephant foot 0.15 mm.
Checks: valid single solids; every bore, band, rib tip, gap between ribs, thread crest and nut minor measured back from
the solid against params; minimum walls; spacing; bed fit. Writes check_report.txt, specimens.csv, the measuring sheet
(measuring_sheet.md: copy it and fill it in), STL/3MF/STEP, Fit_Coupon.FCStd.
"""
import csv
import math
import os
import sys

import FreeCAD as App
import Part
import Mesh
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "test_print")
for p_ in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis")):
    if p_ not in sys.path:
        sys.path.insert(0, p_)
import fresh
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
import cadlib
import params as P
import j1_v4
from cadlib import (box, boss_rib_tool, cyl, gt2_od, gt2_pulley, iso_thread, plain_seat_tool, rib_seat_tool, ring,
                    teardrop_tool, text_solid)
from partsdoc import PartsDoc  # noqa: E402

DOC = "Fit_Coupon"
BED = 240.0                 # A1 working limit (mm), plates centred on (0, 0)
GAP_MIN = 3.0               # min gap between specimens on a plate
TXT_D = 0.6                 # engraving depth
WALL_MIN = 2.0
LOG = []
SPEC = []
EXPORT = os.environ.get("GOARM_NO_EXPORT") is None
SCAT = {"hole_L": P.PRINT["hole_scatter"], "hole_S": P.PRINT["hole_scatter"], "rib": P.PRINT["hole_scatter"], "boss": P.PRINT["boss_scatter"]}


def log(s=""):
    LOG.append(s)
    print(s)


def expect(d_cad, cls):
    """Printed Ø range of a printer that behaves like params.PRINT (after the current DELTA)."""
    if cls is None:
        return ""
    m = d_cad - P.COMP_ASSUMED[cls] - P.DELTA[cls]
    return f"{m - SCAT[cls]:.2f}–{m + SCAT[cls]:.2f}"


def row(feature, d_cad, mating, wanted, how, cls=None):
    return dict(feature=feature, cad=d_cad, mating=mating, wanted=wanted, how=how, cls=cls or "", expect=expect(d_cad, cls))


def spec(sid, plate, shape, rows, wall, note="", probes=()):
    """probes: (kind, x, y, z0, z1, CAD Ø, angle°). kind: 'bore' nearest material from the axis (rib tips in a ribbed
    bore), 'boss' smallest outer radius (band between ribs), 'in' / 'out' the inner / outer radius along one ray
    (gap between bore ribs / boss rib tip), 'crest' largest outer radius over z (thread), 'minor' smallest inner over z."""
    SPEC.append(dict(id=sid, plate=plate, shape=shape, rows=rows, wall=wall, note=note, probes=list(probes)))


def tab(x, y, r_out, label, h=3.0, w=16.0, depth=8.0):
    """Label tab on the -Y side of a round specimen of outer radius r_out."""
    t = box(x - w / 2, x + w / 2, y - r_out - depth, y - r_out + 2.0, 0, h)
    return t.cut(text_solid(label, 4.5, x, y - r_out - depth / 2 + 1.0, h - TXT_D, TXT_D + 0.1))


def marks(sh, x, y, z_top, r, a_rib, a_gap):
    """Measuring marks on the top face (K6): one dot over a rib (measure rib tips here and opposite), two dots over a
    gap between ribs (measure the bore / band here and opposite)."""
    for a, dr in ((a_rib, (0.0,)), (a_gap, (-0.8, 0.8))):
        for d_ in dr:
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            sh = sh.cut(cyl(0.45, z_top - 0.4, z_top + 1.0, x + (r + d_) * c, y + (r + d_) * s_))
    return sh


def want_str(name):
    f = P.FIT[name]
    return f"{f.want[0]:+.2f}…{f.want[1]:+.2f} ({f.note.split(' (')[0]})"


HOW_RIB = "caliper over the rib tips at the single dot (•) and across the bore at the double dot (••); then the real part by hand"
B7, B8 = P.BRG["6807"], P.BRG["608"]
H_SEAT = B7.B + 1.0                 # bearing 7 + 1: through bore, push the ring out from below
R_A = 28.0                          # ring outer radius (≥ 4 mm wall like the real housings)
X3 = (-66.0, 0.0, 66.0)

# ================================================================== plate 1: bearing fits, each ×3 (scatter)
# A: 6807 outer ring in an epoxy bore with bond ribs (J1 housing, D56)
dt, db, nb, rb = P.bond_ribs("bond_6807_od")
a_r, a_g = 90.0 / nb, 90.0 / nb + 180.0 / nb
for i, x in enumerate(X3):
    y = 82.0
    s = cyl(R_A, 0, H_SEAT, x, y).fuse(tab(x, y, R_A, f"A{i+1}"))
    s = s.cut(rib_seat_tool(dt, db, nb, -1, H_SEAT, x, y, rb, P.RIB.chamfer, ang0=a_r))
    s = marks(s, x, y, H_SEAT, (db / 2 + R_A) / 2, a_r, a_g)
    spec(f"A{i+1}", 1, s.removeSplitter(),
         [row("6807 OD bond bore, rib tips (•)", dt, "6807 outer ring 47.000", "ring drops in by hand, centred, no rock", HOW_RIB + ": easy / firm / won't go; rock yes / no", "rib"),
          row("  bore between the ribs (••)", db, "", want_str("bond_6807_od"), "caliper at ••", "hole_L")],
         wall=R_A - db / 2, note=f"{nb} bond ribs, ×3 for scatter",
         probes=[("bore", x, y, 1.0, H_SEAT - 1.5, dt, 0), ("in", x, y, 1.0, H_SEAT - 1.5, db, a_g)])
# B: 6807 outer ring, sand-to-fit bore (J2 upper, floating): prints undersize, sanded on the mandrel M until drop-in
d = P.cad("seat_6807_sand")
for i, x in enumerate(X3):
    y = 12.0
    s = cyl(R_A, 0, H_SEAT, x, y).fuse(tab(x, y, R_A, f"B{i+1}"))
    s = s.cut(plain_seat_tool(d, -1, H_SEAT, x, y, P.RIB.chamfer))
    spec(f"B{i+1}", 1, s.removeSplitter(),
         [row("6807 OD sand-to-fit bore", d, "6807 outer ring 47.000", want_str("seat_6807_sand"),
              "caliper ID as printed (must be < 47.00); B1: sand COLD (see sanding note) until the ring drops in and does not rock", "hole_L")],
         wall=R_A - d / 2, note="×3 for scatter", probes=[("bore", x, y, 1.0, H_SEAT - 1.5, d, 0)])
# C: Ø35 sand-to-fit band (rotor, floating upper inner ring); D: Ø35 bond-rib band (rotor, lower inner ring)
R_J = 17.5
J_H = B7.B + 3.0
d_c = P.cad("band_6807_sand")
d_band, d_tip, n_bb, r_bb = P.bond_ribs_boss("bond_6807_id")
b_r, b_g = 90.0 / n_bb, 90.0 / n_bb + 180.0 / n_bb
XJ = (-100.0, -60.0, -20.0, 20.0, 60.0, 100.0)
for i, x in enumerate(XJ):
    y = -52.0
    if i < 3:
        s = cyl(d_c / 2, 0, J_H, x, y)
        sid = f"C{i+1}"
        rows = [row("Ø35 sand-to-fit band", d_c, "6807 inner ring 35.000", want_str("band_6807_sand"),
                    "caliper OD as printed (must be > 35.00); C1: sand WARM (see sanding note) until the ring just slides, no rock", "boss")]
        probes = [("boss", x, y, 1.0, J_H - 0.2, d_c, 0)]
        wall = (d_c - 27.0) / 2
    else:
        s = boss_rib_tool(d_band, d_tip, n_bb, 0, J_H, x, y, r_bb, ang0=b_r)
        sid = f"D{i-2}"
        rows = [row("Ø35 bond-rib band, rib tips (•)", d_tip, "6807 inner ring 35.000", "ring slides over the ribs by hand, centred, no rock",
                    "caliper over the rib tips at • ; ring by hand: easy / firm / won't go", "boss"),
                row("  band between the ribs (••)", d_band, "", want_str("bond_6807_id"), "caliper at ••", "boss")]
        probes = [("boss", x, y, 1.0, J_H - 0.2, d_band, 0), ("out", x, y, 1.0, J_H - 0.2, d_tip, b_r)]
        wall = (d_band - 27.0) / 2
    s = s.cut(cyl(27.0 / 2, -1, J_H + 1, x, y))
    if i >= 3:
        s = marks(s, x, y, J_H, (d_band / 2 + 13.5) / 2, b_r, b_g)
    s = s.fuse(tab(x, y, R_J, sid, w=14.0))
    spec(sid, 1, s.removeSplitter(), rows, wall=wall, note="×3 for scatter, hollow Ø27", probes=probes)
# F: 608 outer ring in an epoxy bond-rib bore (J1 deck cage + foot, J2 sled; review j1cad G4 replaced the press seat)
R_F = 14.0
F_TIP, d_f, F_N, F_R = P.bond_ribs("bond_608_od")
f_r, f_g = 90.0 / F_N, 90.0 / F_N + 180.0 / F_N
for i, x in enumerate((-60.0, 0.0, 60.0)):
    y = -96.0
    s = cyl(R_F, 0, B8.B + 1.0, x, y).fuse(tab(x, y, R_F, f"F{i+1}", w=14.0))
    s = s.cut(rib_seat_tool(F_TIP, d_f, F_N, -1, B8.B + 1.0, x, y, F_R, P.RIB.chamfer, ang0=f_r))
    s = marks(s, x, y, B8.B + 1.0, (d_f / 2 + R_F) / 2, f_r, f_g)
    spec(f"F{i+1}", 1, s.removeSplitter(),
         [row("608 OD bond bore, rib tips (•)", F_TIP, "608 outer ring 22.000", "ring drops in by hand, centred, no rock", HOW_RIB + ": easy / firm / won't go; rock yes / no", "rib"),
          row("  bore between the ribs (••)", d_f, "glue gap", want_str("bond_608_od"), "caliper at ••", "hole_L")],
         wall=R_F - d_f / 2, note=f"{F_N} bond ribs, ×3 for scatter",
         probes=[("bore", x, y, 1.0, B8.B - 0.5, F_TIP, 0), ("in", x, y, 1.0, B8.B - 0.5, d_f, f_g)])

# ================================================================== plate 2: thread, pockets, pulleys, tube, small holes
TH = P.THREAD
xt, yt = -5.0, 92.0
T_H = (3.0, 15.0)
d_m = TH.d - TH.c_male
stub = cyl(24.0, 0, T_H[0], xt, yt).fuse(iso_thread(d_m, TH.p, T_H[0], T_H[1], xt, yt))
stub = stub.cut(ring(d_m / 2 + 2.0, d_m / 2 - 1.0, T_H[1] - 1.0, T_H[1] + 0.01, xt, yt).cut(
    Part.makeCone(d_m / 2 - 1.0, d_m / 2 - 1.0 + 1.0, 1.0, V(xt, yt, T_H[1] - 1.0))))      # 45° lead-in at the top (K8)
KEY_X = TH.d / 2 - P.COLLAR_KEY.dx                                                    # collar key flats as the rotor (K4), across y
for sy in (-1, 1):
    stub = stub.cut(box(xt - 30, xt + 30, yt + min(sy * KEY_X, sy * 30), yt + max(sy * KEY_X, sy * 30), T_H[0], T_H[1] + 1))
stub = stub.cut(cyl(10.0, -1, T_H[1] + 1, xt, yt)).fuse(tab(xt, yt, 24.0, "T"))
spec("T", 2, stub.removeSplitter(),
     [row(f"M34×2 collar thread (male, −{TH.c_male:.1f})", d_m, "nuts N1–N3, pusher ring P", "each nut runs by hand", "caliper over the crests", "boss"),
      row("  key flats (flat to flat)", 2 * KEY_X, "pusher ring P", "P slides on, turns only a few degrees", "caliper across the two flats", "boss")],
     wall=d_m / 2 - 0.6134 * TH.p - 10.0, note="printed upright like the rotor collar",
     probes=[("crest", xt, yt, T_H[0] + 0.5, T_H[1] - 1.5, d_m, 0)])
NUT_OD, NUT_H = 44.0, 4.0
for i, c in enumerate((0.2, 0.4, 0.6)):
    x, y = (-10.0, 40.0, 90.0)[i], 15.0
    d_n = TH.d + c
    r_min = d_n / 2 - 0.6134 * TH.p
    n_ = cyl(NUT_OD / 2, 0, NUT_H, x, y).cut(iso_thread(d_n, TH.p, -1.0, NUT_H + 1.0, x, y))
    for z_, up in ((0.0, True), (NUT_H, False)):                                          # 45° countersink both faces (K8)
        n_ = n_.cut(Part.makeCone(r_min + 0.8, r_min - 0.2, 1.0, V(x, y, z_ - 0.001), V(0, 0, 1)) if up else
                    Part.makeCone(r_min - 0.2, r_min + 0.8, 1.0, V(x, y, z_ - 1.0 + 0.001), V(0, 0, 1)))
    n_ = n_.fuse(tab(x, y, NUT_OD / 2, f"N{i+1}", w=14.0))
    spec(f"N{i+1}", 2, n_.removeSplitter(),
         [row(f"M34×2 nut, +{c:.1f} on Ø (minor Ø)", 2 * r_min, "stub T", f"total clearance {TH.c_male + c:.1f} on Ø",
              "screw on T and off: smooth / tight / won't go; wobble when on: none / a little / a lot")],
         wall=NUT_OD / 2 - d_n / 2, note=f"THREAD.c_nut = the smoothest of N1–N3 without 'a lot' of wobble (now {TH.c_nut})",
         probes=[("minor", x, y, 1.2, NUT_H - 1.2, 2 * r_min, 0)])
# P: pusher ring: bore slides over the thread crests; 3 coil-spring pockets (variants), depth as the real pusher
xp, yp = 75.0, 88.0
R_P = 29.5
POCK = j1_v4.POCKET
d_pb = P.cad("pusher_bore")
R_PK = d_pb / 2 + WALL_MIN + P.cad("pocket_coil", 0.2) / 2 + 0.2      # pocket circle: ≥ 2 mm to the bore
pr_ = cyl(R_P, 0, 8.0, xp, yp).cut(cyl(d_pb / 2, -1, 9.0, xp, yp).common(
    box(xp - 30, xp + 30, yp - KEY_X - P.COLLAR_KEY.clr, yp + KEY_X + P.COLLAR_KEY.clr, -2, 10)))          # keyed bore as the real pusher (K4)
for k, off in enumerate((-0.2, 0.0, 0.2)):
    a = math.radians(90.0 + 120.0 * k)
    pr_ = pr_.cut(cyl(P.cad("pocket_coil", off) / 2, 8.0 - POCK, 9.0, xp + R_PK * math.cos(a), yp + R_PK * math.sin(a)))
    pr_ = pr_.cut(text_solid(str(k + 1), 2.5, xp + R_PK * math.cos(a + 0.45), yp + R_PK * math.sin(a + 0.45), 8.0 - TXT_D, TXT_D + 0.1))
pr_ = pr_.cut(box(xp + R_PK - 3.0, xp + R_PK + 3.0, yp - P.cad("nut_slot_m3") / 2, yp + P.cad("nut_slot_m3") / 2, 8.0 - 2.4, 9.0))   # square-nut slot (K4)
pr_ = pr_.cut(cyl(P.cad("m3") / 2, -1, 8.0, xp + R_PK, yp))
pr_ = pr_.fuse(tab(xp, yp, R_P, "P", w=12.0))
pk = P.cad("pocket_coil", 0.2)
spec("P", 2, pr_.removeSplitter(),
     [row("pusher bore", d_pb, "stub T crests", want_str("pusher_bore"), "slides over the thread without binding (some wobble is expected)", "hole_L"),
      row("  keyed bore (flat to flat)", 2 * (KEY_X + P.COLLAR_KEY.clr), "T flats", "slides over the T flats", "caliper across the flats", "hole_L"),
      row("  spring pocket 1 (−0.2)", P.cad("pocket_coil", -0.2), "preload spring 0.8 × 7 × 20", want_str("pocket_coil"),
          "spring drops in and stands within ~5° of upright; it stays in when the ring is tilted 45°: yes / no", "hole_S"),
      row("  spring pocket 2 (0)", P.cad("pocket_coil"), "same", want_str("pocket_coil"), "same", "hole_S"),
      row("  spring pocket 3 (+0.2)", pk, "same", want_str("pocket_coil"), "same", "hole_S"),
      row("  M3 square-nut slot (width)", P.cad("nut_slot_m3"), "M3 square nut DIN 562", want_str("nut_slot_m3"), "nut slides in by hand, stays in", "hole_S")],
     wall=min(R_P - R_PK - pk / 2, R_PK - pk / 2 - d_pb / 2), note=f"pockets {POCK:.0f} deep (j1_v4.POCKET)",
     probes=[("in", xp, yp, 1.0, 7.0, d_pb, 0), ("in", xp, yp, 1.0, 7.0, 2 * (KEY_X + P.COLLAR_KEY.clr), 90)])   # round side, flats (K4)
# R: 120T ring: GT2_SCALE from a caliper reading of the OD (120 is even: tip to tip) and the bore (K5)
xr, yr = -76.0, 78.0
od120 = gt2_od(120) * P.GT2_SCALE
bore120 = od120 - 2 * 4.5
r120 = gt2_pulley(120, 1.5, 8.5, xr, yr, bore=bore120, flange=1.5, flange_extra=2.0, grow=P.GT2_GROW, scale=P.GT2_SCALE)
r120 = r120.cut(text_solid("R", 3.5, xr, yr + od120 / 2 - 3.0, 10.0 - 0.45, 0.5))
spec("R", 2, r120.removeSplitter(),
     [row("GT2 120T ring, OD over the tooth tips (between the flanges)", od120, "", "", "caliper OD tip to tip at 3 places", "boss"),
      row("  bore", bore120, "", "", "caliper ID at 3 places", "hole_L"),
      row("  belt wrap", od120, "GT2-6 belt", "teeth seat all round", "wrap the belt 180°, hang a 1.5 l water bottle on it, look at both wrap ends")],
     wall=4.5 - 0.76, note="GT2_SCALE_new = GT2_SCALE × (CAD OD + CAD bore) / (measured OD + measured bore)")
# E1-E3: Ø25 tube bond bores (rotor core, Q01), ×3
tip_e, d_e, n_e, r_e = P.bond_ribs("bond_25")
e_r, e_g = 90.0 / n_e, 90.0 / n_e + 180.0 / n_e
R_E = 18.5
for i, x in enumerate((-96.0, -56.0, -16.0)):
    y = -45.0
    s = cyl(R_E, 0, 15.0, x, y).fuse(tab(x, y, R_E, f"E{i+1}", w=14.0))
    s = s.cut(rib_seat_tool(tip_e, d_e, n_e, -1, 15.0, x, y, r_e, 0.6, ang0=e_r))
    s = marks(s, x, y, 15.0, (d_e / 2 + R_E) / 2, e_r, e_g)
    spec(f"E{i+1}", 2, s.removeSplitter(),
         [row("Ø25 tube bond bore, rib tips (•)", tip_e, "Al tube 25 × 2 offcut", "tube slides in by hand, centred",
              HOW_RIB + "; caliper the tube OD too: ____", "rib"),
          row("  bore between ribs (••)", d_e, "", want_str("bond_25"), "caliper at ••", "hole_L")],
         wall=R_E - d_e / 2, note=f"×3, {n_e} ribs", probes=[("bore", x, y, 1.0, 13.5, tip_e, 0), ("in", x, y, 1.0, 13.5, d_e, e_g)])
# G1-G3: GT2 30T on the real Ø8 bond bore (J2 intermediate on the dowel pin; also the Z quill bond), groove growth
tip_8, d_8, n_8, r_8 = P.bond_ribs("bond_8")
for i, g in enumerate((0.0, 0.05, 0.10)):
    x, y = (-106.0, -79.0, -52.0)[i], 8.0
    pul = gt2_pulley(30, 1.5, 8.5, x, y, bore=None, flange=1.5, flange_extra=2.0, grow=g, scale=P.GT2_SCALE)
    pul = pul.cut(rib_seat_tool(tip_8, d_8, n_8, -1.0, 11.0, x, y, r_8, 0.3, ang0=45.0))
    pul = pul.cut(text_solid(str(i + 1), 3.0, x, y + 8.9, 10.0 - 0.45, 0.5))
    od = gt2_od(30) * P.GT2_SCALE
    spec(f"G{i+1}", 2, pul.removeSplitter(),
         [row(f"GT2 30T, groove grow {g:.2f}", od, "GT2-6 belt", "belt teeth seat fully, no riding",
              "wrap the belt 180°, hang the 1.5 l bottle on it, look for teeth riding on the lands"),
          row("  Ø8 bond bore, rib tips", tip_8, "Ø8 dowel pin / Ø8 quill tube", "pin slides in by hand, centred", "pin in: easy / firm / won't go", "rib")],
         wall=(od - 2 * 0.76 - d_8) / 2, note="engraved 1/2/3 on the top flange", probes=[("bore", x, y, 2.0, 8.0, tip_8, 0)])
# S1/S2: Ø16 spar sockets: vertical, and horizontal teardrop (how the L2 root and head block print)
d_s = P.cad("socket_16")
xs, ys = 30.0, -45.0
s1 = cyl(12.5, 0, 20.0, xs, ys).cut(plain_seat_tool(d_s, -1, 20.0, xs, ys, 0.5)).fuse(tab(xs, ys, 12.5, "S1", w=14.0))
spec("S1", 2, s1.removeSplitter(), [row("Ø16 spar socket, vertical", d_s, "Al tube 16 × 1", want_str("socket_16"), "caliper ID; tube slides in 20 mm, wobble?", "hole_L")],
     wall=12.5 - d_s / 2, probes=[("bore", xs, ys, 1.0, 19.0, d_s, 0)])
x2, y2, zc = 65.0, -45.0, 12.0
s2 = box(x2 - 12, x2 + 12, y2 - 12, y2 + 12, 0, 28.0).cut(teardrop_tool(d_s, V(x2 - 13, y2, zc), 26.0, axis="x"))
s2 = s2.cut(text_solid("S2", 4.5, x2, y2, 28.0 - TXT_D, TXT_D + 0.1))
spec("S2", 2, s2.removeSplitter(),
     [row("Ø16 spar socket, horizontal teardrop", d_s, "Al tube 16 × 1", want_str("socket_16"), "caliper width; tube slides in")],
     wall=min(zc - d_s / 2, 28.0 - (zc + d_s / 2 * math.sqrt(2)), 12 - d_s / 2), note="axis along X, apex up")
# I: small-hole bar
I_ROWS = [("insert_m3", 0.0), ("insert_m3", 0.0), ("insert_m3", 0.0), ("insert_m4", 0.0), ("m3", 0.0), ("m4", 0.0), ("sleeve", 0.0)]
MATE = {"insert_m3": "M3 heat-set insert (MGN9 rail screws)", "insert_m4": "M4 heat-set insert", "m3": "M3 bolt", "m4": "M4 bolt",
        "sleeve": "brass sleeve Ø6"}
HOW = {"insert_m3": "set with the iron: straight, flush, no bulge; M3 screw holds", "insert_m4": "set: straight, flush, no bulge",
       "m3": "bolt passes freely", "m4": "bolt passes freely", "sleeve": "push the sleeve in by hand / vice"}
PITCH = 11.5
I_L, I_W, I_H = PITCH * len(I_ROWS) + 6.0, 22.0, 10.0
ix0, iy0 = -36.0, -111.0
bar = box(ix0, ix0 + I_L, iy0, iy0 + I_W, 0, I_H)
i_rows, i_wall, prev_r = [], 99.0, None
for k, (name, off) in enumerate(I_ROWS):
    hx, hy = ix0 + 3.0 + PITCH * (k + 0.5), iy0 + I_W - 7.5
    d = P.cad(name, off)
    bar = bar.cut(cyl(d / 2, -1, I_H + 1, hx, hy))
    bar = bar.cut(text_solid(str(k + 1), 3.5, hx, iy0 + 4.5, I_H - TXT_D, TXT_D + 0.1))
    if prev_r is not None:
        i_wall = min(i_wall, PITCH - prev_r - d / 2)
    prev_r = d / 2
    i_wall = min(i_wall, (I_W - 7.5) - d / 2 - 7.0)
    i_rows.append(row(f"I{k+1}: {name.replace('_', ' ')}", d, MATE[name], want_str(name), HOW[name], "hole_S"))
spec("I", 2, bar.removeSplitter(), i_rows, wall=i_wall, note=f"{len(I_ROWS)} holes, pitch {PITCH}; I1–I3 ×3 for scatter")
# M: sanding mandrel (build tool for B and the real J2 bore, K10): Ø so that 240-grit paper wrapped once fits a fresh bore
PAPER = 0.30                        # mm: 240-grit paper thickness (typical)
d_md = round(P.cad("seat_6807_sand") - P.COMP_ASSUMED["hole_L"] - P.PRINT["hole_scatter"] - 2 * PAPER - 0.3, 2)
xm, ym = 92.0, -90.0
M_H = H_SEAT + 2.0                  # taller than the B bore
md = cyl(d_md / 2, 0, M_H, xm, ym).cut(cyl(P.cad("m8_slot") / 2, -1, M_H + 1, xm, ym))
md = md.cut(text_solid("M", 4.0, xm, ym + d_md / 4, M_H - TXT_D, TXT_D + 0.1))
spec("M", 2, md.removeSplitter(),
     [row("sanding mandrel", d_md, "240 paper, M8 bolt + 2 nuts in the drill", "", "keep it: it sands the real J2 bore too")],
     wall=(d_md - P.cad("m8_slot")) / 2, note="a build tool, not a specimen")

# ================================================================== document, checks
COL = {1: (0.95, 0.55, 0.15), 2: (0.25, 0.4, 0.65)}
PD = PartsDoc(DOC, ("Plate1", "Plate2"))
doc = PD.doc
OBJ = {sp["id"]: PD.add(sp["id"], sp["shape"], COL[sp["plate"]], f"Plate{sp['plate']}") for sp in SPEC}
doc.recompute()

log("Fit-test coupon v4.2: check report")
log("=" * 60)
fails = 0

log("[1] Solids valid, single body")
vol = {1: 0.0, 2: 0.0}
for sp in SPEC:
    sh = sp["shape"]
    ok = sh.isValid() and len(sh.Solids) == 1 and sh.Volume > 100
    vol[sp["plate"]] += sh.Volume
    fails += not ok
    log(f"  {sp['id']:3s} plate {sp['plate']}  solids {len(sh.Solids)}  V {sh.Volume / 1000:6.2f} cm³  {'OK' if ok else 'FAIL'}")


def slice_at(sh, x, y, z, t=0.02):
    return sh.common(cyl(60.0, z - t, z + t, x, y))


def ray(sh, x, y, z, ang, r_max=45.0):
    """(inner, outer) radius of the material on one radial line at height z."""
    a = math.radians(ang)
    e = Part.makeLine(V(x, y, z), V(x + r_max * math.cos(a), y + r_max * math.sin(a), z))
    pts = [v.Point for v in sh.common(e).Vertexes]
    rs = [math.hypot(p.x - x, p.y - y) for p in pts]
    return (min(rs), max(rs)) if rs else (float("nan"), float("nan"))


def bore_r(sh, x, y, z):
    return slice_at(sh, x, y, z).distToShape(Part.Vertex(V(x, y, z)))[0]


def boss_r(sh, x, y, z, r_probe=40.0):
    sl = slice_at(sh, x, y, z)
    return min(r_probe - sl.distToShape(Part.Vertex(V(x + r_probe * math.cos(a), y + r_probe * math.sin(a), z)))[0]
               for a in [math.radians(15.0 + 30.0 * k) for k in range(12)])


log("[2] Measured back from the solids: bores, bands, rib tips, gaps between ribs, thread crest, nut minor")
for sp in SPEC:
    for kind, x, y, z0, z1, d_cad, ang in sp["probes"]:
        zs = (z0, (z0 + z1) / 2, z1)
        if kind == "bore":
            r = min(bore_r(sp["shape"], x, y, z) for z in zs)
        elif kind == "boss":
            r = min(boss_r(sp["shape"], x, y, z) for z in zs)
        elif kind in ("in", "out"):
            r = min(ray(sp["shape"], x, y, z, ang)[0 if kind == "in" else 1] for z in zs)
        else:                       # crest / minor: sweep one pitch in 0.05 mm steps
            zz = [z0 + k * 0.05 for k in range(int((z1 - z0) / 0.05) + 1)]
            r = (max(ray(sp["shape"], x, y, z, ang)[1] for z in zz) if kind == "crest"
                 else min(ray(sp["shape"], x, y, z, ang)[0] for z in zz))
        tol = 0.03 if kind in ("crest", "minor") else 0.01
        ok = abs(2 * r - d_cad) < tol
        fails += not ok
        log(f"  {sp['id']:3s} {kind:5s}: Ø{2 * r:.3f} vs CAD Ø{d_cad:.3f}  {'OK' if ok else 'FAIL'}")

log(f"[3] Minimum walls (≥ {WALL_MIN} mm, from the parameters; ribs and thread teeth excluded)")
for sp in SPEC:
    ok = sp["wall"] >= WALL_MIN
    fails += not ok
    log(f"  {sp['id']:3s} min wall {sp['wall']:5.2f} mm  {'OK' if ok else 'FAIL'}   {sp['note']}")

log(f"[4] Specimen spacing on each plate (≥ {GAP_MIN} mm) and bed fit ({BED:.0f} × {BED:.0f}, centred)")
EST = {}
for pl in (1, 2):
    sps = [sp for sp in SPEC if sp["plate"] == pl]
    gmin, pair = 1e9, ("", "")
    for a in range(len(sps)):
        for b in range(a + 1, len(sps)):
            bba, bbb = sps[a]["shape"].BoundBox, sps[b]["shape"].BoundBox
            if bba.XMin - bbb.XMax > 20 or bbb.XMin - bba.XMax > 20 or bba.YMin - bbb.YMax > 20 or bbb.YMin - bba.YMax > 20:
                continue
            g = sps[a]["shape"].distToShape(sps[b]["shape"])[0]
            if g < gmin:
                gmin, pair = g, (sps[a]["id"], sps[b]["id"])
    bb = Part.makeCompound([sp["shape"] for sp in sps]).BoundBox
    inside = max(abs(bb.XMin), abs(bb.XMax), abs(bb.YMin), abs(bb.YMax)) <= BED / 2 and bb.ZMax <= 240
    ok = gmin >= GAP_MIN and inside
    fails += not ok
    # print estimate (K11): thin-walled specimens print ≈ 85 % solid; ≈ 6.5 mm³/s average for wall-heavy PETG
    EST[pl] = (vol[pl] * 0.85 / 1000 * 1.27, vol[pl] * 0.85 / 6.5 / 3600)
    log(f"  plate {pl}: {len(sps)} specimens, min gap {gmin:.1f} mm ({pair[0]}–{pair[1]}), extent X {bb.XMin:.0f}..{bb.XMax:.0f}, "
        f"Y {bb.YMin:.0f}..{bb.YMax:.0f}, Z {bb.ZMax:.0f}  {'OK' if ok else 'FAIL'}; solid {vol[pl] / 1000:.0f} cm³ → "
        f"≈ {EST[pl][0]:.0f} g, ≈ {EST[pl][1]:.1f} h")

log("[5] Parameters used (hardware/lib/params/)")
log(f"  DELTA {P.DELTA}; BOND_RIB {dict(P.BOND_RIB)}; GT2_GROW {P.GT2_GROW}, GT2_SCALE {P.GT2_SCALE}; THREAD {dict(TH)}")
log("")
log(f"RESULT: {'ALL CHECKS PASS' if fails == 0 else f'{fails} FAIL(S)'}")


# ================================================================== measuring sheet (measuring_sheet.md)
def sheet():
    """The builder's measuring sheet: one short how-to, then one table per part group. Calipers rows (where + expect + two
    blank columns) and real-part rows (the question + the answer words) are kept apart; the engineering targets
    ("wanted", CAD sizes) stay in specimens.csv."""
    exp = {}
    for sp in SPEC:
        for k, r in enumerate([r for r in sp["rows"]]):
            rid = r["feature"].split(":")[0] if sp["id"] == "I" else sp["id"]
            exp[(rid, sum(1 for q in exp if q[0] == rid))] = r["expect"]
    RIB, GAP = "at **•**: over the rib tips; 2nd: next rib (1/6 turn)", "at **••**: between the ribs; 2nd: next gap (1/6 turn)"
    Y67 = "6807 pushed in by hand: *easy / firm / won't go*; rocks? *yes / no*"
    GROUPS = [
        (1, "A1–A3: 6807 glue bores (★ most important)", "one 6807 bearing",
         [r for n in (1, 2, 3) for r in ((f"A{n}", 0, RIB, Y67), (f"A{n}", 1, GAP, None))]),
        (1, "B1–B3: 6807 sand-to-fit bores (★ 2nd)", "one 6807 bearing; B1 is sanded (box below)",
         [(f"B{n}", 0, "inside Ø as printed (must be under 47.00)", "see the sanding box" if n == 1 else None) for n in (1, 2, 3)]),
        (1, "C1–C3: Ø35 sand-to-fit bands (★ 2nd)", "one 6807 bearing; C1 is sanded (box below)",
         [(f"C{n}", 0, "outside Ø as printed (must be over 35.00)", "see the sanding box" if n == 1 else None) for n in (1, 2, 3)]),
        (1, "D1–D3: Ø35 glue bands (★ most important)", "one 6807 bearing",
         [r for n in (1, 2, 3) for r in ((f"D{n}", 0, RIB, "6807 pushed over the band by hand: *easy / firm / won't go*; rocks? *yes / no*"),
                                         (f"D{n}", 1, GAP, None))]),
        (1, "F1–F3: 608 glue bores", "one 608 bearing",
         [r for n in (1, 2, 3) for r in ((f"F{n}", 0, RIB, "608 pushed in by hand: *easy / firm / won't go*; rocks? *yes / no*"),
                                         (f"F{n}", 1, GAP, None))]),
        (2, "T and N1–N3: M34 thread and nuts (★ 3rd)", "only the coupon parts",
         [("T", 0, "over the thread crests", None), ("T", 1, "across the two flats", None)] +
         [(f"N{n}", 0, None, "screw onto T and off: *smooth / tight / won't go*; wobble: *none / a little / a lot*") for n in (1, 2, 3)]),
        (2, "P: pusher ring", "one J1 preload spring, one M3 square nut",
         [("P", 0, "inside Ø of the round bore", "slides over the T thread: *freely / binds*"),
          ("P", 1, "across the two flats of the bore", "slides onto T's flats: *yes / no*; turns on them: *a few degrees / a lot*")] +
         [("P", 1 + k, None, f"spring in pocket {k}: stands upright and stays in at a 45° tilt? *yes / no*") for k in (1, 2, 3)] +
         [("P", 5, "width of the nut slot", "square nut slides in and stays: *yes / no*")]),
        (2, "R: 120T pulley ring", "a piece of GT2 belt, a 1.5 l water bottle",
         [("R", 0, "outside Ø over the tooth tips (3 places, write 2)", None), ("R", 1, "inside Ø", None),
          ("R", 2, None, "belt wrapped half round, full bottle hanging on it: all teeth seated? *yes / no*")]),
        (2, "E1–E3: Ø25 tube glue bores (★ 4th)", "an offcut of the Ø25 aluminium tube. **Tube outside Ø: ____ / ____**",
         [r for n in (1, 2, 3) for r in ((f"E{n}", 0, RIB, "tube pushed in by hand: *easy / firm / won't go*"), (f"E{n}", 1, GAP, None))]),
        (2, "G1–G3: 30T pulleys (★ 5th)", "the GT2 belt piece, the bottle, the Ø8 shaft",
         [r for n in (1, 2, 3) for r in ((f"G{n}", 0, None, "belt half round, bottle hanging: teeth *all seated / some ride on top*"),
                                         (f"G{n}", 1, None, "Ø8 shaft pushed into the hole: *easy / firm / won't go*"))]),
        (2, "S1, S2: Ø16 tube sockets", "an offcut of the 16 × 1 aluminium tube",
         [("S1", 0, "inside Ø", "tube slides 20 mm in: *yes / no*; wobbles: *yes / no*"),
          ("S2", 0, "width of the pointed hole, side to side", "tube slides in: *yes / no*")]),
        (2, "I1–I7: insert and screw holes (on the long bar)", "M3 and M4 heat-set inserts and screws, one brass sleeve",
         [(f"I{n}", 0, None, "M3 insert set with the iron: straight and flush? *yes / no*; M3 screw holds? *yes / no*") for n in (1, 2, 3)] +
         [("I4", 0, None, "M4 insert set: straight and flush? *yes / no*"), ("I5", 0, None, "M3 screw passes freely? *yes / no*"),
          ("I6", 0, None, "M4 screw passes freely? *yes / no*"), ("I7", 0, None, "brass sleeve goes in: *by hand / with a vice / won't go*")]),
    ]
    L = ["# Fit coupon: measuring sheet (generated by build_fit_coupon.py)",
         "Print plate 1 (`stl/fit_coupon_plate1.3mf`; plate 2 is optional), let it cool, then copy this file and write your "
         "readings into the empty cells. `analysis/coupon_fit.py` turns them into the fit corrections in `hardware/lib/params/`.\n",
         "**How to fill it in**",
         "- Find each piece by the ID engraved on its tab (on the long bar **I**, the ID is next to each hole).",
         "- **📏 rows (calipers):** measure where the row says, then turn the calipers and measure again: a quarter turn on plain "
         "holes and bands, **one sixth of a turn on parts with ribs** (A, D, E, F: 6 ribs, so the next rib or the next gap). "
         "Write both numbers in **1st** and **2nd**, like `47.08`. *Expect* is what a typical printer gives; far outside it? "
         "Measure once more, then just write what you get.",
         "- **Dots on the top face:** **•** = measure over the tiny ribs there; **••** = measure between the ribs there. "
         "**No dots to see** (they are tiny on the small parts)? Measure 6 times round the hole, turning the part about "
         "1/12 of a turn (30°) between readings: write the **two smallest** in the • row and the **two largest** in the •• row.",
         "- **✋ rows (real part):** do what the row says and write one of the *italic* words in **Answer**, like `firm, no`.",
         "- A part hasn't arrived yet: leave its rows empty. Short on time: do the ★ groups in their order.\n",
         "Slicer settings you actually used, if different from the task sheet: ____\n"]
    for pl in (1, 2):
        L.append(f"### Plate {pl}\n")
        for gpl, title, need, rows in GROUPS:
            if gpl != pl:
                continue
            L += [f"#### {title}", f"You need: {need}.\n",
                  "| ID | 📏 Measure (calipers) | Expect | 1st | 2nd | ✋ Try the real part | Answer |", "|---|---|---|---|---|---|---|"]
            for rid, k, where, test in rows:
                e = exp.get((rid, k), "") if where else ""
                L.append(f"| **{rid}** | {where or '—'} | {e or ('—' if not where else '')} | {'' if where else '—'} | "
                         f"{'' if where else '—'} | {test or '—'} | {'' if test else '—'} |")
            L.append("")
            if title.startswith("C1"):
                L += ["**Sanding box (B1 and C1 only, about 15 min each).** Wrap one turn of 240 paper round the mandrel **M** "
                      "(tape the end), put the M8 bolt with 2 nuts through it, clamp it in the drill.",
                      "- **B1, cold:** 2 min on an ice bag, sand at low speed, try the 6807 within 20 s. Stop as soon as the ring "
                      "drops in and does not rock.",
                      "- **C1, warm:** pull a paper strip round the band by hand; 2 min in about 35 °C tap water, try the ring within "
                      "20 s. Stop as soon as it just slides and does not rock.",
                      "- Back at room temperature: **B1** ring slides, no rock? ____ minutes: ____ · **C1** ring slides, no rock? ____ "
                      "minutes: ____\n"]
    L.append("Keep the coupon and the mandrel **M**: the mandrel sands the real J2 bore later.\n")
    return "\n".join(L) + "\n"


# ================================================================== exports
if EXPORT:
    for sub in ("stl", "step"):
        os.makedirs(os.path.join(HERE, sub), exist_ok=True)
    for pl in (1, 2):
        objs = [OBJ[sp["id"]] for sp in SPEC if sp["plate"] == pl]
        Mesh.export(objs, os.path.join(HERE, "stl", f"fit_coupon_plate{pl}.3mf"))
        m = Mesh.Mesh()
        for o in objs:
            m.addMesh(Mesh.Mesh(o.Shape.tessellate(0.02)))
        m.write(os.path.join(HERE, "stl", f"fit_coupon_plate{pl}.stl"))
        Part.makeCompound([o.Shape for o in objs]).exportStep(os.path.join(HERE, "step", f"fit_coupon_plate{pl}.step"))
    with open(os.path.join(HERE, "specimens.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "plate", "feature", "CAD_mm", "tune_class", "expect_printed", "mating", "wanted", "how_to_measure", "note"])
        for sp in SPEC:
            for r in sp["rows"]:
                rid = r["feature"].split(":")[0] if sp["id"] == "I" else sp["id"]
                w.writerow([rid, sp["plate"], r["feature"].split(": ")[-1].strip(), f"{r['cad']:.3f}", r["cls"], r["expect"],
                            r["mating"], r["wanted"], r["how"], sp["note"]])
    with open(os.path.join(HERE, "measuring_sheet.md"), "w", encoding="utf-8") as f:
        f.write(sheet())
    doc.saveAs(os.path.join(HERE, "Fit_Coupon.FCStd"))
    with open(os.path.join(HERE, "check_report.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
