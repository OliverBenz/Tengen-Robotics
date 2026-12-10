"""Module 1: the base as built, with every screw, washer, nut, sleeve and heat-set insert (2026-12-08).

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/1_base/build_assembly.py', run_name='__main__')"
Builds the parts (base_parts.build(), no checks, no export), then:
  - replaces the simple screw bodies (shank + head cylinder) by real ones of the same size and place: ISO 7380 button
    heads from the screw kit, ISO 4762 socket heads where a short size is bought (carriage M3 x 5, motor M3 x 6), the
    ISO 7380-2 flanged M4 x 12 on the housing; DIN 125 washers where the build puts them;
  - adds what the build does not draw: 9 plate-to-shell M4 x 20 with DIN 9021 washers and 15 mm brass sleeves, 4 lug
    M4 x 20 with sleeves, a DIN 125 outside, a DIN 9021 inside and DIN 985 nylock nuts, 2 switch-bracket M3 x 20, 2 switch M2 x 12, every heat-set
    insert (found from the insert holes in the printed parts, counted against the build's own list), the rail holes;
  - checks: no fastener overlaps a part (vendor threads and the M2 self-tap are intended), the thread length of every
    screw (in its insert, vendor thread or nut) and the lengths that also work, the rotor going up into plate and housing
    with the deck already mounted (can the deck go on before the Ø25 tube arrives?), the J1 rotor turning past every
    screw head;
  - writes Base_assembly.FCStd, assembly_hardware.json (read by tools/docgen/base_guide.py) and check_assembly.txt.
"""
import json
import math
import os
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "1_base")
EXPORT = not os.environ.get("GOARM_NO_EXPORT")     # tests set it: check only, write nothing into the repository
OUT_DIR = HERE if EXPORT else __import__("tempfile").mkdtemp()
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh  # noqa: E402
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
fresh.forget("base_parts")
import base_parts as bp  # noqa: E402
from base_parts import FIT, JD, JDM, MG_, P, Z, at, dcyl, dpt, polar  # noqa: E402

M = bp.build()                                     # the parts (their checks run in build_parts.py)
doc = M.doc
import hwlib  # noqa: E402
from hwlib import (BUTTON, SOCKET, FLANGED, W125, W9021, NYLOCK, KIT, STD, INS_D, placed, screw_shape,  # noqa: E402
                   washer_shape, nut_shape, insert_shape, sleeve_shape)

HWG = doc.addObject("App::DocumentObjectGroup", "Hardware")
HW, PARTS_HW = [], []


def add_hw(name, shape):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    HWG.addObject(o)
    PARTS_HW.append(name)
    return o


def axis_of(shape, r):
    """(base point, unit axis, t0, t1) of the cylinder faces of radius r in a placeholder body."""
    fs = [f for f in shape.Faces if f.Surface.__class__.__name__ == "Cylinder" and abs(f.Surface.Radius - r) < 0.01]
    a = fs[0].Surface.Axis
    a.normalize()
    c = fs[0].Surface.Center
    ts = [(v.Point - c).dot(a) for f in fs for v in f.Vertexes]
    return c, a, min(ts), max(ts)


# ---------------------------------------------------------------- 1 the build's screw bodies -> real screws
# group -> (kind, step, where, target, washer under the head)
GROUPS = {
    "rail": ("button", 10, "MGN9 rail to the plate underside, head in the rail counterbore", "M3 insert in P01", None),
    "car_cage": ("socket", 15, "cage P05b to its MGN9H carriage", "carriage thread (3 mm deep)", None),
    "car_hanger": ("socket", 10, "motor hanger P06 to its MGN9H carriage", "carriage thread (3 mm deep)", None),
    "motor": ("socket", 15, "motor to the hanger P06", "motor thread", None),
    "foot": ("button", 16, "foot P05c to the cage wall", "M3 insert in P05b", None),
    "housing": ("flanged", 2, "housing P10 to the plate, through the brass sleeves in its flange", "M4 insert in P01", "w125"),
    "stopblock": ("button", 9, "stop block P16 under the plate, from the plate top", "M4 insert in P16", "w125"),
    "anchor": ("button", 14, "bundle anchor P18 onto the stop block, from below", "M3 insert in P16", None),
}
DSW = {d_[0]: (d_[4], d_[5]) for d_ in bp.DS}                                  # deck group -> (clamp, engagement window)
for o in [o for o in doc.Objects if o.TypeId == "Part::Feature" and o.Name.startswith(("V_scr_", "V_screw_"))]:
    nm = o.Name
    if "anchor" in nm:
        grp = "anchor"
    elif nm.startswith("V_scr_"):
        grp = nm[len("V_scr_"):].rsplit("_M3x", 1)[0]
    else:
        grp = nm.split("_")[2]
    m = 4 if "_M4x" in nm else 3
    L = float(nm.split(f"_M{m}x")[1].split("_")[0])
    c, a, t0, t1 = axis_of(o.Shape, m / 2)
    others = [f for f in o.Shape.Faces if f.Surface.__class__.__name__ == "Cylinder" and f.Surface.Radius > m / 2 + 0.05]
    th = sum((f.CenterOfMass - c).dot(a) for f in others) / len(others)
    if th < t0:                      # head on the t0 side: the thread runs toward +a
        bear, d = c + a * t0, a
    else:
        bear, d = c + a * t1, a * -1
    kind, step, where, target, wsh = GROUPS[grp]
    idx = len([h for h in HW if h["grp"] == grp]) + 1
    if wsh:                          # the shank face ends at the washer's bottom: washer on top of it, head on the washer
        wod, wid, wt = W125[m]
        bear = bear - d * wt
        add_hw(f"HW_{grp}_{idx}_washer_M{m}", placed(washer_shape(wod, wid, wt), tuple(bear), tuple(d)))
    doc.removeObject(nm)
    hn = f"HW_{grp}_{idx}_M{m}x{L:g}"
    add_hw(hn, placed(screw_shape(kind, m, L), tuple(bear), tuple(d)))
    HW.append(dict(name=hn, grp=grp, kind=kind, m=m, L=L, step=step, where=where, target=target, bear=tuple(bear), d=tuple(d),
                   washers=("DIN 125" if wsh else ""), key=(SOCKET if kind == "socket" else BUTTON if kind == "button" else FLANGED)[m][2]))

# ---------------------------------------------------------------- 2 what the build does not draw
DZ_DOWN, DZ_UP = (0, 0, -1), (0, 0, 1)
zt = Z["plate_top"]
for i, (bx, by) in enumerate(bp.PLATE_BOLTS):                                     # plate -> shell, through 15 mm sleeves
    add_hw(f"HW_plate_{i + 1}_sleeve_6x15", placed(sleeve_shape(Z["plate_t"] - 0.15), (bx, by, zt - 0.15), DZ_DOWN))
    wod, wid, wt = W9021[4]
    add_hw(f"HW_plate_{i + 1}_washer9021_M4", placed(washer_shape(wod, wid, wt), (bx, by, zt + wt), DZ_DOWN))
    hn = f"HW_plate_{i + 1}_M4x20"
    add_hw(hn, placed(screw_shape("button", 4, 20.0), (bx, by, zt + wt), DZ_DOWN))
    HW.append(dict(name=hn, grp="plate", kind="button", m=4, L=20.0, step=18, where="plate onto the shell, through the 15 mm brass sleeves",
                   target="M4 insert in P02", bear=(bx, by, zt + wt), d=DZ_DOWN, washers="DIN 9021", key=BUTTON[4][2]))
y0 = bp.y0
LW, SW = bp.LUG, bp.w
for side, lx in zip(("L", "R"), bp.LUG_X):                                          # clamp lugs through the shell wall
    for j, dx in enumerate(bp.LUG_SCREW_DX):
        x_ = lx + dx
        y_head = y0 - 6.0 - W125[4][2]
        k = f"lug{side}{j + 1}"
        add_hw(f"HW_{k}_sleeve_6x3", placed(sleeve_shape(SW - 0.15), (x_, y0, 18.0), (0, 1, 0)))
        add_hw(f"HW_{k}_washer125_out", placed(washer_shape(*W125[4]), (x_, y_head, 18.0), (0, 1, 0)))
        add_hw(f"HW_{k}_washer9021_in", placed(washer_shape(*W9021[4]), (x_, y0 + SW, 18.0), (0, 1, 0)))
        y_nut = y0 + SW + W9021[4][2]
        add_hw(f"HW_{k}_nylock_M4", placed(nut_shape(4, *NYLOCK[4]), (x_, y_nut, 18.0), (0, 1, 0)))
        hn = f"HW_{k}_M4x20"
        add_hw(hn, placed(screw_shape("button", 4, 20.0), (x_, y_head, 18.0), (0, 1, 0)))
        HW.append(dict(name=hn, grp="lug", kind="button", m=4, L=20.0, step=11, where="clamp lug P08 through the shell wall, nylock inside",
                       target="DIN 985 nylock nut", bear=(x_, y_head, 18.0), d=(0, 1, 0), washers="DIN 125 under the head, DIN 9021 inside",
                       key=BUTTON[4][2], grip=y_nut - y_head, nut_h=NYLOCK[4][1]))
SWA = bp.SWITCH_ANG
sw = V(*polar(62.0, SWA), 0)
for j, dt in enumerate((-8.0, 8.0)):                                                  # switch bracket: from the plate top
    p_ = sw + V(*polar(dt, SWA + 90), 0)
    hn = f"HW_swbracket_{j + 1}_M3x20"
    add_hw(hn, placed(screw_shape("button", 3, 20.0), (p_.x, p_.y, zt), DZ_DOWN))
    HW.append(dict(name=hn, grp="swbracket", kind="button", m=3, L=20.0, step=14, where="home-switch bracket P07 under the plate, from the plate top",
                   target="M3 insert in P07", bear=(p_.x, p_.y, zt), d=DZ_DOWN, washers="", key=BUTTON[3][2]))
zc = Z["cam"][0] + 6.5                                                                # switch: M2 x 12 through the switch into the bracket
for j, dt in enumerate((-4.75, 4.75)):
    loc = V(-12.0, dt, zc)
    loc.x, loc.y = (loc.x * math.cos(math.radians(SWA)) - loc.y * math.sin(math.radians(SWA)),
                    loc.x * math.sin(math.radians(SWA)) + loc.y * math.cos(math.radians(SWA)))
    p_ = loc + sw
    d_ = V(math.cos(math.radians(SWA)), math.sin(math.radians(SWA)), 0)
    hn = f"HW_switch_{j + 1}_M2x12"
    add_hw(hn, placed(screw_shape("button", 2, 12.0), tuple(p_), tuple(d_)))
    HW.append(dict(name=hn, grp="switch", kind="button", m=2, L=12.0, step=14, where="micro switch onto its bracket P07",
                   target=f"P07 (cuts its own thread in the Ø{P.cad('tap_m2')} hole)", bear=tuple(p_), d=tuple(d_), washers="", key=BUTTON[2][2],
                   grip=6.4 + 1.6))
rail_ = doc.getObject("V_MGN9_rail_150")                                              # the rail with its holes (for the fit check)
rs_ = rail_.Shape.copy()
zr0 = Z["shell_top"] - MG_.rail_h
for ru in bp.RAIL_HOLES:
    rs_ = rs_.cut(dcyl(MG_.rail_hole / 2, zr0 - 1, Z["shell_top"] + 1, ru, JDM.RAIL_Y))
    rs_ = rs_.cut(dcyl(MG_.rail_cb[0] / 2, zr0 - 1, zr0 + MG_.rail_cb[1], ru, JDM.RAIL_Y))
rail_.Shape = rs_

# ---------------------------------------------------------------- 3 heat-set inserts, found from the insert holes
INS_PARTS = {"P01_top_plate": None, "P02_base_shell": None, "P16_stop_block": None, "P05b_cage": None, "P07_home_switch_bracket": None}
ins_holes = []        # (part, m, open-end point, unit axis into the part, hole depth)
for pn in INS_PARTS:
    for m, op, into, depth, _ in hwlib.find_inserts(doc.getObject(pn).Shape):
        ins_holes.append((pn, m, op, into, depth))
ins_count = {}
for k_, (pn, m, op, into, depth) in enumerate(ins_holes):
    add_hw(f"HW_ins_{pn.split('_')[0]}_{k_ + 1}_insert_M{m}", placed(insert_shape(m), tuple(op), tuple(into)))
    ins_count.setdefault(pn.split("_")[0], {}).setdefault(f"M{m}", 0)
    ins_count[pn.split("_")[0]][f"M{m}"] += 1
doc.recompute()

# ---------------------------------------------------------------- CHECKS
REPORT, FAILS = [], []


def log(s=""):
    REPORT.append(s)
    print(s)


def check(name, ok, msg):
    log(f"  [{'OK' if ok else 'FAIL'}] {name}: {msg}")
    if not ok:
        FAILS.append(name)


objs = {o.Name: o.Shape for o in doc.Objects if o.TypeId == "Part::Feature" and not o.Shape.isNull()
        and not o.Name.startswith(("X_", "V_bundle", "V_M1_cable")) and o not in M.tools}
log("Module 1 base: assembly with every fastener (build_assembly.py)")
want = {"P01": {"M4": bp.INSERTS["M4 housing"], "M3": bp.INSERTS["M3 rail"]}, "P02": {"M4": bp.INSERTS["M4 shell"]},
        "P16": {"M3": bp.INSERTS["M3 anchor"], "M4": bp.INSERTS["M4 stop block"]}, "P05b": {"M3": bp.INSERTS["M3 foot"]},
        "P07": {"M3": bp.INSERTS["M3 switch bracket"]}}
log("[0] Heat-set inserts found from the insert holes vs the build's own count:")
check("insert count per part", ins_count == want, f"found {ins_count}, build {want}")
OK_PAIRS = (("HW_car_", "V_MGN9H"), ("HW_motor_", "V_M1_NEMA17"), ("HW_switch_", "P07_"), ("HW_switch_", "V_home_switch_KW11"))
log("[1] Fasteners vs parts (no overlap; screws in vendor threads and the M2 self-tap into P07 are intended):")
worst = (0.0, "")
for h in PARTS_HW:
    for n, s in objs.items():
        if n == h or (n.startswith("HW_") and n < h) or not objs[h].BoundBox.intersect(s.BoundBox):
            continue
        if any(h.startswith(a_) and n.startswith(b_) for a_, b_ in OK_PAIRS) or any(n.startswith(a_) and h.startswith(b_) for a_, b_ in OK_PAIRS):
            continue
        v = objs[h].common(s).Volume
        if v > worst[0]:
            worst = (v, f"{h} x {n}")
check("no fastener overlaps a part or another fastener", worst[0] <= 0.05, f"largest {worst[0]:.3f} mm3 {worst[1]}")

log("[2] Thread length per screw:")
for h in HW:
    B, d = V(*h["bear"]), V(*h["d"])
    if h["target"].startswith(("M3 insert", "M4 insert")):
        ins_ = [x for x in ins_holes if x[1] == h["m"] and (B - x[2]).cross(x[3]).Length < 0.3 and d.dot(x[3]) > 0.99]
        if not ins_:
            check(h["name"], False, "no insert on its axis")
            continue
        pn, m, op, into, depth = ins_[0]
        grip = (op - B).dot(d)
        lo, hi = grip + 3.0, grip + depth - 0.2
    elif h["grp"] in DSW:
        clamp, eng = DSW[h["grp"]]
        grip, lo, hi = clamp, clamp + eng[0], clamp + eng[1]
    elif h["grp"] == "lug":
        grip = h["grip"]
        lo, hi = grip + h["nut_h"] + 0.5, grip + h["nut_h"] + 8.0                  # at least one thread through the nylon, not proud past 8 mm
    else:                                                                            # M2 self-tap into P07
        grip = h["grip"]
        lo, hi = grip + 3.0, grip + 8.0
    h["grip"], h["eng"] = round(grip, 2), round(h["L"] - grip, 2)
    h["ok_lengths"] = [L_ for L_ in STD if lo <= L_ <= hi]
    h["kit"] = h["L"] in KIT.get(h["m"], ())
    check(h["name"], lo <= h["L"] <= hi, f"{h['L'] - grip:.1f} mm past the clamp into the {h['target']} (window {lo - grip:.1f}–{hi - grip:.1f}); "
          f"lengths that work: {', '.join(f'{L_:g}' for L_ in h['ok_lengths'])}")

log("[3] Deck before the rotor? (the rotor goes up into plate and housing from below, 80 mm, with the deck already on):")
PUL = "P03_J1_rotor_120T_GT2_15"
DECK = [n for n in objs if n.startswith(("P05b", "P06", "V_MGN9", "V_M1_NEMA17", "V_M1_pulley", "HW_rail", "HW_car", "HW_motor", "HW_ins_P05b"))]
wv = (0.0, "")
for k_ in range(0, 81, 2):
    s_ = objs[PUL].copy()
    s_.translate(V(0, 0, -k_))
    for n in DECK:
        if s_.BoundBox.intersect(objs[n].BoundBox):
            v = s_.common(objs[n]).Volume
            if v > wv[0]:
                wv = (v, f"{n} at {k_} mm")
DECK_FIRST = wv[0] < 0.05
PRE = {"stop block": ("P16", "V_pad", "HW_stopblock", "HW_ins_P16"), "bundle anchor": ("P18", "HW_anchor"),
       "home switch": ("P07", "V_home_switch", "HW_swbracket", "HW_switch"), "rail + carriages": ("V_MGN9_rail", "V_MGN9H", "HW_rail"),
       "motor hanger": ("P06", "HW_car_hanger"), "motor": ("V_M1_NEMA17", "V_M1_connector", "V_M1_pulley", "HW_motor"),
       "cage": ("P05b", "V_608_deck_upper", "HW_car_cage", "HW_ins_P05b"), "knobs and rods": ("P23", "V_rod", "V_nut_M4", "V_nut_DIN562")}
zr_ = objs[PUL].BoundBox.ZMin
BEFORE_TUBE = []
for gname, pre in PRE.items():
    ns_ = [n for n in objs if n.startswith(pre)]
    v_ = 0.0
    for k_ in range(0, 81, 2):
        s_ = objs[PUL].copy()
        s_.translate(V(0, 0, -k_))
        v_ = max([v_] + [s_.common(objs[n]).Volume for n in ns_ if s_.BoundBox.intersect(objs[n].BoundBox)])
    low = min(objs[n].BoundBox.ZMin for n in ns_)
    ok_ = v_ < 0.05 and low > zr_ + 2.0
    if ok_:
        BEFORE_TUBE.append(gname)
    log(f"  [INFO] {gname}: rotor path {'free' if v_ < 0.05 else 'blocked'}, lowest point {low - zr_:+.1f} mm vs the rotor bottom "
        f"(the table, plate on the legs) -> {'before' if ok_ else 'after'} the rotor")
log(f"  [INFO] rotor path vs rail, cage, hanger and motor: {'free' if DECK_FIRST else 'BLOCKED (%.1f mm3, %s)' % wv}"
    f" (insertion path only; the lines below also check what hangs below the rotor while the plate sits on the legs)")

log("[4] J1 rotor turning past the fixed screw heads (rotor parts at -50..+160 deg in 5 deg steps):")
ROT = [o.Name for o in M.rotor if o.Name in objs]
FIXED_HW = [n for n in PARTS_HW if not n.startswith("HW_ins_")]
wr = (1e9, "")
for a_ in range(-50, 161, 5):
    for n in ROT:
        s_ = objs[n].copy()
        s_.rotate(V(0, 0, 0), V(0, 0, 1), -a_)
        for f_ in FIXED_HW:
            if s_.BoundBox.intersect(objs[f_].BoundBox):
                d_ = s_.distToShape(objs[f_])[0]
                if d_ < wr[0]:
                    wr = (d_, f"{n} vs {f_} at J1 {a_}")
check("rotor sweep vs screw heads, washers, nuts", wr[0] >= 0.5, f"closest {wr[0]:.2f} mm ({wr[1]})" if wr[0] < 1e8 else "no head near the rotor")
log(f"\nRESULT: {'ALL CHECKS PASS' if not FAILS else 'FAIL: ' + ', '.join(FAILS)}")

open(os.path.join(OUT_DIR, "check_assembly.txt"), "w").write("\n".join(REPORT) + "\n")
for h in HW:
    h.pop("bear"), h.pop("d")
    h.pop("nut_h", None)
json.dump(dict(source="hardware/1_base/build_assembly.py", screws=HW, inserts=ins_count, deck_before_rotor=DECK_FIRST, before_tube=BEFORE_TUBE,
               plate_bolts=len(bp.PLATE_BOLTS), sleeves=dict(housing=3, plate=len(bp.PLATE_BOLTS), lug=4),
               rod_L=bp.ROD_L, tube_L=round(bp.G4["tube_z"][1] - bp.G4["tube_z"][0], 1), leg_h=M.leg_h),
          open(os.path.join(OUT_DIR, "assembly_hardware.json"), "w"), indent=1, default=float)
doc.saveAs(os.path.join(OUT_DIR, "Base_assembly.FCStd"))
print("saved Base_assembly.FCStd, assembly_hardware.json, check_assembly.txt")
