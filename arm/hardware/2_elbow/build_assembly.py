"""Module 2 (L1 + J2 + tail drive) as built, with every screw and heat-set insert (2026-12-08).

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/2_elbow/build_assembly.py', run_name='__main__')"
Builds the parts with elbow_parts.build() (no checks, no export). That build draws no screws (it computes their lengths,
check [15]); this script draws them where they really sit:
  - every heat-set insert, found from the insert holes in the printed parts and counted against the build's own list;
  - a screw into each insert, its head on the face of the part it clamps (found by rays through the clamped part,
    beside the clearance hole, so counterbores count), length as the build's hardware list;
  - the screws into vendor threads: 2 carriages (4 each), the motor (4); the KW11 switch's 2 M2 self-tappers;
  - the rail holes (through hole + counterbore) in both MGN9 rails.
Checks: [0] insert count, [1] no fastener overlaps a part (vendor threads and the M2 self-tap are intended), [2] thread
length of every screw, with the lengths that also work, [3] J2 rotor + cap + L2 stubs swept over the range vs every head.
Writes Elbow_assembly.FCStd, assembly_hardware.json (read by tools/docgen/elbow_guide.py) and check_assembly.txt.
"""
import json
import math
import os
import re
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "2_elbow")
EXPORT = not os.environ.get("GOARM_NO_EXPORT")     # tests set it: check only, write nothing into the repository
OUT_DIR = HERE if EXPORT else __import__("tempfile").mkdtemp()
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh  # noqa: E402
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
fresh.forget("elbow_parts")
import elbow_parts as ep  # noqa: E402
M = ep.build()                                     # the parts only: their checks and export are build_parts.py's
_, BOM_HW, INSERTS_M2 = ep.hardware(M.posts)
import hwlib  # noqa: E402
from hwlib import BUTTON, SOCKET, KIT, STD, placed, screw_shape, insert_shape  # noqa: E402

doc, GL, MG, L1 = M.doc, ep.GL, ep.MG, ep.L1
TOOLS = ep.TOOLS_PRE
NOT_SOLID = ("V_bundle", "V_belt", "V_spring_J2", "V_tension_spring") + TOOLS      # envelopes, belts, springs: not a seat or a clash
HWG = doc.addObject("App::DocumentObjectGroup", "Hardware")
HW, PARTS_HW = [], []


def add_hw(name, shape):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    HWG.addObject(o)
    PARTS_HW.append(name)
    return o


# ---------------------------------------------------------------- rails: holes and counterbores (screws from the top)
CB_D, CB_FLOOR, HOLE_D = 6.0, ep.RAIL_CB_FLOOR, 3.5
for rn, ys, xs in (("V_MGN9_rail_L1", 0.0, ep.RAIL_HOLES_L1), ("V_MGN9_rail_M2", ep.MRY, ep.RAIL_HOLES_M2)):
    o = doc.getObject(rn)
    bb = o.Shape.BoundBox
    s_ = o.Shape
    for x_ in xs:
        s_ = s_.cut(Part.makeCylinder(HOLE_D / 2, bb.ZLength + 2, V(x_, ys, bb.ZMin - 1)))
        s_ = s_.cut(Part.makeCylinder(CB_D / 2, bb.ZMax - bb.ZMin - CB_FLOOR + 1, V(x_, ys, bb.ZMin + CB_FLOOR)))
    o.Shape = s_
doc.recompute()
objs = {o.Name: o.Shape for o in doc.Objects if o.TypeId == "Part::Feature" and not o.Shape.isNull() and not o.Name.startswith(NOT_SOLID)}


def seat(p0, d, exclude, r=2.2, reach=40.0, only=None):
    """Walk out of the target face p0 against the screw direction d, on 4 rays r beside the axis: the head sits where the
    material touching p0 (stacked parts with gaps <= 0.3 count as one) ends. Returns (distance, clamped part names)."""
    d = V(d).normalize()
    u = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0))
    u.normalize()
    w = d.cross(u)
    best, names = 0.0, []
    for off in (u, u * -1, w, w * -1):
        q = p0 + off * r
        e = Part.makeLine(q, q - d * reach)
        iv = []
        for n, s in objs.items():
            if n in exclude or n.startswith("HW_") or (only and n not in only) or not s.BoundBox.intersect(e.BoundBox):
                continue
            for ed in s.common(e).Edges:
                ts = sorted((v.Point - q).dot(d * -1) for v in ed.Vertexes)
                iv.append((ts[0], ts[-1], n))
        t_end, hit = 0.0, []
        for a, b, n in sorted(iv):
            if a > t_end + 0.3:
                break
            t_end = max(t_end, b)
            hit.append(n)
        if t_end > best:
            best, names = t_end, hit
    return best, names


# typed lengths from the build's own hardware list (check [15]): use -> length
LEN = {re.search(r"\((.*)\)", h[2]).group(1): int(re.search(r"× (\d+)", h[2]).group(1)) for h in BOM_HW if "×" in h[2] and "(" in h[2]}
# clamped part -> (group, build's use, guide step, where)
CLAMPED = {
    "Q07": ("cap", "cap to rotor inserts", 13, "cap Q07 onto the J2 rotor"),
    "V_MGN9_rail_L1": ("rail_L1", "L1 rail into Q01", 7, "L1 rail onto the hub tail Q01, head in the rail counterbore"),
    "V_MGN9_rail_M2": ("rail_M2", "M2 rail into the sled", 10, "M2 rail onto the sled Q09, head in the rail counterbore"),
    "Q10": ("bridge", "bridge to the sled legs", 11, "bridge Q10 onto the sled legs"),
    "Q13": ("legs", "upper bracket legs", 10, "upper bracket Q13 onto the M2 base plate, through its legs"),
    "Q14": ("posts", "stop posts into Q02", 14, "stop post Q14 onto the J2 floor block Q02"),
    "Q15": ("swbracket", "switch bracket into Q02", 15, "switch bracket Q15 onto the J2 floor block Q02"),
    "Q16": ("duct", "duct wings into Q02", 16, "cable duct Q16 under Q02, from below through its wings"),
    "Q20": ("tie", "J2 lower tie into Q02", 16, "lower tie Q20 under Q02, from below"),
}
INS_PARTS = [n for n in objs if n.startswith("Q")]
INSERTS, ins_count, MISS = [], {}, []
for pn in INS_PARTS:
    for m, op, into, depth, both in hwlib.find_inserts(objs[pn]):
        ends = [(op, into)] + ([(op + into * depth, into * -1)] if both else [])
        got = None
        for p0, d in ends:
            t, names = seat(p0, d, {pn})
            if names:
                got = (p0, d, t, names)
                break
        INSERTS.append((pn, m, got[0] if got else op, got[1] if got else into, depth))
        k_ = len(INSERTS)
        add_hw(f"HW_ins_{pn.split('_')[0]}_{k_}_insert_M{m}", placed(insert_shape(m), tuple(INSERTS[-1][2]), tuple(INSERTS[-1][3])))
        ins_count.setdefault(pn.split("_")[0], 0)
        ins_count[pn.split("_")[0]] += 1
        if not got:
            MISS.append(f"{pn} insert at {tuple(round(c, 1) for c in op)}: nothing to clamp")
            continue
        p0, d, t, names = got
        if names[0].startswith("V_MGN9_rail"):           # the drawn carriage is a plain block over the rail: seat on the rail alone
            t, names = seat(p0, d, {pn}, only={names[0]})
        key = next((k for k in CLAMPED if names[0].startswith(k)), None)
        if key is None:
            MISS.append(f"{pn} insert: clamps {names[0]} (no group)")
            continue
        grp, use, step, where = CLAMPED[key]
        L = LEN[use]
        kind = "button" if L in KIT[3] else "socket"
        bear = p0 - d * t
        idx = len([h for h in HW if h["grp"] == grp]) + 1
        hn = f"HW_{grp}_{idx}_M{m}x{L}"
        add_hw(hn, placed(screw_shape(kind, m, L), tuple(bear), tuple(d)))
        HW.append(dict(name=hn, grp=grp, kind=kind, m=m, L=float(L), step=step, where=where, target=f"M3 insert in {pn.split('_')[0]}",
                       grip=round(t, 2), lo=3.0, hi=depth - 0.2, washers="", key=(BUTTON if kind == "button" else SOCKET)[m][2],
                       clamps=names))

# ---------------------------------------------------------------- screws into vendor threads, and the switch's M2 self-tappers
sz0, pz0, fz1 = GL["sled_z"][0], GL["m2plate_z"][0], GL["m2face_z"][1]
VEND = []
for sx in (-1, 1):
    for sy in (-1, 1):
        VEND.append(("car_sled", V(ep.X_CAR + sx * MG.C / 2, sy * MG.B / 2, sz0), V(0, 0, -1), "V_MGN9C_carriage_sled", 5, ep.CAR_ENG, 10,
                     "sled Q09 onto its MGN9C carriage, heads in the counterbores", "carriage thread (3 mm deep)"))
        VEND.append(("car_M2", V(ep.X_M2 + sx * MG.C / 2, ep.MRY + sy * MG.B / 2, pz0), V(0, 0, -1), "V_MGN9C_carriage_M2", 5, ep.CAR_ENG, 10,
                     "M2 base plate Q12 onto its MGN9C carriage", "carriage thread (3 mm deep)"))
        VEND.append(("motor", V(ep.X_M2 + sx * 15.5, sy * 15.5, fz1), V(0, 0, 1), "V_NEMA17_M2", 6, ep.MOT_ENG, 6,
                     "motor onto the upper bracket Q13, from below", "motor thread"))
LEN_KW11 = int(re.search(r"M2 × (\d+)", next(h[2] for h in BOM_HW if "KW11" in h[2])).group(1))
a_ = math.radians(ep.SW2_ANG)
for dt in (-4.75, 4.75):
    x_, y_ = ep.BX0 + 7.4, dt
    VEND.append(("kw11", V(L1 + x_ * math.cos(a_) - y_ * math.sin(a_), x_ * math.sin(a_) + y_ * math.cos(a_), ep.SW2_Z0), V(0, 0, -1),
                 "Q15_J2_home_switch_bracket", LEN_KW11, (3.0, 7.5), 15, "KW11 switch onto its bracket Q15 (self-tapping)",
                 f"Q15 (cuts its own thread in the Ø{ep.P.cad('tap_m2')} hole)"))
for grp, p0, d, tgt, L, eng, step, where, target in VEND:
    m = 2 if grp == "kw11" else 3
    t, names = seat(p0, d, {tgt}, r=1.4 if m == 2 else 2.2)
    kind = "button" if m == 2 else "socket"
    idx = len([h for h in HW if h["grp"] == grp]) + 1
    hn = f"HW_{grp}_{idx}_M{m}x{L}"
    add_hw(hn, placed(screw_shape(kind, m, L), tuple(p0 - d * t), tuple(d)))
    HW.append(dict(name=hn, grp=grp, kind=kind, m=m, L=float(L), step=step, where=where, target=target, grip=round(t, 2),
                   lo=eng[0], hi=eng[1], washers="", key=(BUTTON if kind == "button" else SOCKET)[m][2], clamps=names))
doc.recompute()
objs.update({n: doc.getObject(n).Shape for n in PARTS_HW})

# ---------------------------------------------------------------- CHECKS
REPORT, FAILS = [], []


def log(s=""):
    REPORT.append(s)
    print(s)


def check(name, ok, msg):
    log(f"  [{'OK' if ok else 'FAIL'}] {name}: {msg}")
    if not ok:
        FAILS.append(name)


log("Module 2 (L1 + J2): assembly with every fastener (build_assembly.py)")
want = {"Q05": INSERTS_M2["M3 rotor (cap)"], "Q01": INSERTS_M2["M3 Q01 (L1 rail)"],
        "Q09": INSERTS_M2["M3 sled (bridge legs)"] + INSERTS_M2["M3 sled (M2 rail)"], "Q12": INSERTS_M2["M3 M2 base plate (legs)"],
        "Q02": INSERTS_M2["M3 Q02 (posts, switch, duct, tie)"]}
log("[0] Heat-set inserts found from the insert holes vs the build's own count:")
check("insert count per part", ins_count == want, f"found {ins_count}, build {want}")
check("every insert has a part to clamp", not MISS, "; ".join(MISS) or f"{len(INSERTS)} inserts, each with its screw")
OK_PAIRS = (("HW_rail_", "V_MGN9C_carriage"),          # head inside the rail counterbore, under the plain carriage block
            ("HW_car_sled", "V_MGN9C_carriage_sled"), ("HW_car_M2", "V_MGN9C_carriage_M2"), ("HW_motor", "V_NEMA17_M2"),
            ("HW_kw11", "Q15_"), ("HW_kw11", "V_J2_home_switch_KW11"))
log("[1] Fasteners vs parts (no overlap; screws in vendor threads and the M2 self-tap into Q15 are intended):")
worst = (0.0, "")
for h in PARTS_HW:
    for n, s in objs.items():
        if n == h or (n.startswith("HW_") and n < h) or not objs[h].BoundBox.intersect(s.BoundBox):
            continue
        if any((h.startswith(a) and n.startswith(b)) or (n.startswith(a) and h.startswith(b)) for a, b in OK_PAIRS):
            continue
        v = objs[h].common(s).Volume
        if v > worst[0]:
            worst = (v, f"{h} x {n}")
check("no fastener overlaps a part or another fastener", worst[0] <= 0.05, f"largest {worst[0]:.3f} mm3 {worst[1]}")
log("[2] Thread length per screw:")
for h in HW:
    lo, hi, grip = h.pop("lo"), h.pop("hi"), h["grip"]
    h["eng"] = round(h["L"] - grip, 2)
    h["ok_lengths"] = [L_ for L_ in STD if grip + lo <= L_ <= grip + hi]
    h["kit"] = h["L"] in KIT.get(h["m"], ())
    check(h["name"], grip + lo <= h["L"] <= grip + hi, f"clamps {grip:.1f} mm ({', '.join(sorted(set(c.split('_')[0] for c in h.pop('clamps'))))}), "
          f"{h['eng']:.1f} mm into the {h['target']} (window {lo:.1f}–{hi:.1f}); lengths that work: {', '.join(f'{L_:g}' for L_ in h['ok_lengths'])}")
log("[3] J2 rotor + cap + L2 spar stubs over the range (1 deg inside the stops) vs every fixed screw head:")
FIX = Part.makeCompound([objs[n] for n in PARTS_HW if not n.startswith(("HW_cap", "HW_ins_Q05"))])
lo_, hi_ = ep.A["j2_stop_lo"] + 1.0, ep.A["j2_stop"] - 1.0
wr = min((ep.l2_pose(M, lo_ + k * (hi_ - lo_) / 40).distToShape(FIX)[0], lo_ + k * (hi_ - lo_) / 40) for k in range(41))
check("J2 sweep vs screw heads", wr[0] >= 0.5, f"closest {wr[0]:.2f} mm at J2 {wr[1]:.1f} deg (41 poses)")
log(f"\nRESULT: {'ALL CHECKS PASS' if not FAILS else 'FAIL: ' + ', '.join(FAILS)}")

open(os.path.join(OUT_DIR, "check_assembly.txt"), "w").write("\n".join(REPORT) + "\n")
JS = {nm: dict(L=float(nm.split("x")[-1]), m=int(nm.split("_M")[1].split("x")[0])) for nm in objs if nm.startswith("V_jack_screw")}
json.dump(dict(source="hardware/2_elbow/build_assembly.py", screws=HW, inserts=ins_count, jack_screws=JS,
               spar_L=round(ep.SPAR_END - ep.X_TAIL, 1), tube_L=round(ep.G2["tube"][1] - ep.G2["tube"][0], 1)),
          open(os.path.join(OUT_DIR, "assembly_hardware.json"), "w"), indent=1, default=float)
doc.saveAs(os.path.join(OUT_DIR, "Elbow_assembly.FCStd"))
print("saved Elbow_assembly.FCStd, assembly_hardware.json, check_assembly.txt")
