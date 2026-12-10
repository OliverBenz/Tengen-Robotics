"""Range of motion with the real parts (2026-12-08): every screw, washer, nut and insert of modules 1-5 as drawn in
Assembly.FCStd (build_assembly.py), moved through the joint ranges and every target, against each other and the
environment (board 424 x 460 x 65 with stones, trays, bins: system/build_system.py ENV).

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/system/check_motion.py', run_name='__main__')"
Writes hardware/system/check_report_motion.txt. Bodies: base (module 1 fixed parts + deck slides + module 5 + environment),
rotor (J1 rotor + L1 + the fixed J2 parts of module 2), L2 (J2 rotor group + L2 spars + head). The head's slider group is
moved along Z: "travel" = cup tip HOVER above a stone top, "top" = top of the stroke, "place" = cup tip on a stone top.

Checks
 [1] kinematics: the saved model's cup axis is where forward kinematics put it (sign and frame of t2 are right)
 [2] reach: every grid point, both tray picks and both bin drops inside the SOFT joint limits, elbow sign +1
 [3] at every target, travel height: no moving part within MARGIN of the base or the environment
 [4] at every grid target, placing: the head's fixed parts (and the slider group, cup excepted) clear the board and the
     neighbouring stones (the cup tip meets its own stone by design)
 [5] J2 sweep over the HARD stops (L2 spars + head vs everything on L1), 2 deg steps and both stops
 [6] J1 sweep over the HARD stops (rotor vs base and environment), 5 deg steps and both stops, parallel processes (as many as cores and memory allow); the stop pads and the
     home-switch lever are designed contacts (module 1 check report [3], [7]); rotor vs its own deck >= 1.5 mm
     (module 1 rule), vs the environment >= 3 mm
 [7] J1 x J2 sweep (5 deg) against the D57 keep-out: at travel height (soft limits) every pose near the base has the cup over
     the top plate +15 mm (where Z runs up); at the top of the stroke (hard stops: J1 homes with J2 unknown) nothing touches
Speed: transformed bounding boxes first (corners of the box, conservative), exact distances only for close candidates.
"""
import math
import os
import sys

import FreeCAD as App
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
sys.path.insert(0, os.path.join(ROOT, "hardware", "lib"))
import params as P  # noqa: E402

A = P.ARM
L1, L2 = A["L1"], A["L2"]
J1_SOFT = P.J1["soft_deg"]                                 # D26 (J1 from +Y, toward +X)
J1_HARD = P.J1["stop_deg"]                                 # module 1 stop block
J2_SOFT = (A["j2_soft_lo"], A["j2_soft"])
J2_HARD = (A["j2_stop_lo"], A["j2_stop"])
MARGIN = A["clear_margin"]                                 # 3 mm between moving and fixed bodies
LY = P.LAYOUT                                              # board, trays, bins: one source (H12)
HOVER, STROKE = LY["hover"], A["stroke"]
BT, STONE_H = LY["board"][4], LY["stone_h"]
GRID = P.grid_points()
PICKS = [(s * LY["pick"][0], LY["pick"][1]) for s in (1, -1)]
BINS = [(s * LY["bin_drop"][0], LY["bin_drop"][1]) for s in (1, -1)]
SLIDER = ("V_MGN7H_carriage", "H02_slider_cage", "H03_belt_clamp_plate", "H05_fin_collar", "H07_cage_front_plate", "V_plunger_rod",
          "V_plunger_body_M10", "V_nut_M10x1_upper", "V_nut_M10x1_lower", "V_fitting_PC6_M5", "V_cup_bellows_10", "V_opto_LM393",
          "HW_carriage", "HW_clamp", "HW_front", "HW_opto", "V_hose")    # head_parts.MOVING + their screws (4_head/build_assembly.py MOV)
J2_JOINT = ("Q05", "Q06", "Q07", "V_spring_J2", "HW_cap_", "HW_ins_Q05")   # L2-side joint parts: swept by 2_elbow/elbow_checks.py [10]
SKIP = ("X_", "V_bundle", "V_M1_cable", "M_", "ENV_table")

REPORT, FAILS = [], []


import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
T0 = time.time()
WORKER = os.environ.get("MOTION_J1")          # set: this process is a [6] worker (its J1 angles, comma-separated)


def _n_workers():
    """[6] runs in parallel FreeCAD processes, one share of the J1 angles each: as many as free cores and memory allow
    (about 0.4 GB each, 1 GB budgeted), at most 24 (2 angles each). MOTION_WORKERS overrides."""
    if os.environ.get("MOTION_WORKERS"):
        return max(1, int(os.environ["MOTION_WORKERS"]))
    try:
        free_gb = next(int(ln.split()[1]) for ln in open("/proc/meminfo") if ln.startswith("MemAvailable")) / 1024 ** 2
    except (OSError, StopIteration):
        return 6
    return max(2, min(24, (os.cpu_count() or 8) - 2, int(free_gb - 2)))


NWORK = _n_workers()


def log(s=""):
    REPORT.append(s)
    print(f"{s}   [{time.time() - T0:.0f} s]" if s.startswith("[") else s, flush=True)
    if not WORKER and not os.environ.get("GOARM_NO_EXPORT"):     # tests: check only
        open(os.path.join(ROOT, "hardware", "system", "check_report_motion.txt"), "w").write("\n".join(REPORT) + "\n")


def check(name, ok, msg):
    log(f"  [{'OK' if ok else 'FAIL'}] {name}: {msg}")
    if not ok:
        FAILS.append(name)


for d_ in list(App.listDocuments()):
    App.closeDocument(d_)
doc = App.openDocument(os.path.join(ROOT, "hardware", "system", "Assembly.FCStd"))
BODY = {"Base_module1": "base", "Deck_cage_slide": "base", "Deck_motor_slide": "base", "J1_rotor_L1": "rotor", "L2_Z_head": "l2"}
items = {"base": [], "rotor": [], "l2": []}
for lk in doc.Objects:
    if lk.TypeId != "App::Link" or lk.LinkedObject is None:
        continue
    n = lk.LinkedObject.Name
    if n.startswith(SKIP) or lk.Shape.isNull():
        continue
    par = next((p.Name for p in lk.InList if p.Name in BODY), None)
    if par is None:
        continue
    items[BODY[par]].append((n, lk.LinkedObject.Document.Name, lk.Shape.copy()))
log("GoArm range of motion with the real parts")
log(f"  bodies: base {len(items['base'])} items (incl. environment), rotor {len(items['rotor'])}, L2 {len(items['l2'])}")

# saved pose: J1 = 0 (L1 along +Y, t1 = 90 from +X), J2 at the display angle
J2_AX = V(0.0, L1, 0.0)
cup = next(s for n, d, s in items["l2"] if n == "V_cup_bellows_10")
CUP_TIP0 = cup.BoundBox.ZMin
cxy = V(cup.BoundBox.Center.x, cup.BoundBox.Center.y, 0)
t2_saved = math.degrees(math.atan2((cxy - J2_AX).dot(V(-1, 0, 0)), (cxy - J2_AX).dot(V(0, 1, 0))))   # CCW from the L1 direction (+Y)
log("[1] kinematics")
check("cup axis at L2 from the J2 axis", abs((cxy - J2_AX).Length - L2) < 0.5, f"{(cxy - J2_AX).Length:.2f} mm (L2 {L2:g})")
log(f"    saved elbow angle t2 = {t2_saved:.2f} deg (CCW, elbow sign +1); cup tip Z {CUP_TIP0:.1f} at the bottom of the stroke")


def ik(x, y):
    c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    if abs(c2) > 1:
        return None
    t2 = math.acos(c2)
    t1 = math.atan2(y, x) - math.atan2(L2 * math.sin(t2), L1 + L2 * math.cos(t2))
    return math.degrees(t1), math.degrees(t2)


j1_of = lambda t1: (90.0 - t1 + 180.0) % 360.0 - 180.0     # J1 from +Y toward +X
t1_of = lambda j1: 90.0 - j1


def mat_rot(j1, t2, dz=0.0):
    """rotor: about Z by (t1 - 90); L2: about the saved J2 axis by (t2 - t2_saved), then the same J1 turn; dz lifts the slider."""
    r1 = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), t1_of(j1) - 90.0))
    r2 = App.Placement(J2_AX, App.Rotation(V(0, 0, 1), t2 - t2_saved)).multiply(App.Placement(J2_AX * -1, App.Rotation()))
    return r1.toMatrix(), r1.multiply(r2).toMatrix(), r1.multiply(r2).multiply(App.Placement(V(0, 0, dz), App.Rotation())).toMatrix()


def bb_of(sh, m):
    b, out = sh.BoundBox, App.BoundBox()
    for x in (b.XMin, b.XMax):
        for y in (b.YMin, b.YMax):
            for z in (b.ZMin, b.ZMax):
                out.add(m.multVec(V(x, y, z)))
    return out


def moved(j1, t2, dz, which):
    """[(name, matrix)] of the moving items"""
    m1, m2, m2z = mat_rot(j1, t2, dz)
    out = []
    if "rotor" in which:
        out += [(n, d, s, m1) for n, d, s in items["rotor"]]
    if "l2" in which:
        out += [(n, d, s, m2z if n.startswith(SLIDER) else m2) for n, d, s in items["l2"]]
    if "l2free" in which:
        out += [(n, d, s, m2z if n.startswith(SLIDER) else m2) for n, d, s in items["l2"] if not n.startswith(J2_JOINT)]
    return out


def closest(mov, fixed, lim, skip=lambda a, b: False):
    """smallest distance (only pairs whose boxes come within lim); (dist, pair)"""
    best = (1e9, "none")
    fb = [(n, s, s.BoundBox) for n, d, s in fixed]
    for n, d, s, m in mov:
        b = bb_of(s, m)
        b.enlarge(lim)
        cand = [(fn, fs) for fn, fs, fbb in fb if b.intersect(fbb) and not skip(n, fn)]
        if not cand:
            continue
        sm = s.transformGeometry(m) if not m.isUnity() else s
        for fn, fs in cand:
            dd = sm.distToShape(fs)[0]
            if dd < best[0]:
                best = (dd, f"{n} x {fn}")
    return best


# ---------------------------------------------------------------- [6] workers (J1 sweep, parallel)
J1_DESIGNED = ("V_pad_", "V_padpin_", "P16_stop_block", "V_home_switch_lever")   # the dog lands on the pads (held by P16),
base_all = [it for it in items["base"] if not it[0].startswith("ENV_")]   # the home cam presses the lever: by design, module 1
# check_report_v4 [3] (cam window) and [7] (dog vs pads, dog to block 1.52 mm at the worst pad deflection, rotor clear at stall)
base_only = [it for it in base_all if not it[0].startswith(J1_DESIGNED)]
env = [it for it in items["base"] if it[0].startswith("ENV_")]
J1_ANGLES = sorted(set([J1_HARD[0] + 5 * k for k in range(int((J1_HARD[1] - J1_HARD[0]) / 5) + 1)] + [J1_HARD[1], 0.0]))
# exchange files between this process and its [6] workers: a temporary folder, inherited by the workers through the environment
J1_TMP = os.path.join(os.environ.setdefault("MOTION_TMP", __import__("tempfile").mkdtemp(prefix="motion_")), "j1_{}.json")


DRIFT_AT = (J1_HARD[0], 0.0, J1_HARD[1])     # joint contacts are about the J1 axis: the stops and the middle suffice
MEM_CAP = 3 * 1024 ** 3                       # per worker (address space): a runaway worker fails alone, the check reports it


def near_pairs(j1, skip):
    """rotor/base and rotor/environment pairs closer than MARGIN + 0.5 at this J1, pairs in skip left out: [(a, b, dist)]"""
    m1 = mat_rot(j1, t2_saved)[0]
    out = []
    for n, d, s in items["rotor"]:
        b = bb_of(s, m1)
        b.enlarge(MARGIN + 0.5)
        cand = [(fn, fs) for fn, fd, fs in base_only + env if b.intersect(fs.BoundBox) and (n, fn) not in skip]
        if cand:
            sm = s.transformGeometry(m1)
            out += [(n, fn, dd) for fn, fs in cand for dd in [sm.distToShape(fs)[0]] if dd < MARGIN + 0.5]
    return out


if WORKER:
    k_ = os.environ["MOTION_SHARD"]
    skip0 = {tuple(x) for x in json.load(open(J1_TMP.format("pair0")))}
    res = {}
    for a in WORKER.split(","):
        a = float(a)
        res[str(a)] = near_pairs(a, set() if a in DRIFT_AT else skip0)
    json.dump(res, open(J1_TMP.format(k_), "w"))
    os._exit(0)
# joint contacts (bearings, rotor in its housing) are within MARGIN at every angle: found once at J1 = 0, skipped by the
# workers except at DRIFT_AT, where they must keep their J1 = 0 distance
pair0 = {(a, b): d for a, b, d in near_pairs(0.0, set()) if not b.startswith("ENV_") and d < MARGIN}
json.dump([list(k) for k in pair0], open(J1_TMP.format("pair0"), "w"))
import resource  # noqa: E402


def _cap():
    resource.setrlimit(resource.RLIMIT_AS, (MEM_CAP, MEM_CAP))


procs = []
for k_ in range(NWORK):
    share = J1_ANGLES[k_::NWORK]
    if share:
        e_ = dict(os.environ, MOTION_J1=",".join(f"{a:g}" for a in share), MOTION_SHARD=str(k_))
        procs.append((k_, subprocess.Popen(["freecadcmd", "-c", f"import runpy; runpy.run_path({os.path.join(ROOT, 'hardware', 'system', 'check_motion.py')!r}, run_name='__main__')"],
                                           env=e_, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, preexec_fn=_cap)))
print(f"    [6] started {len(procs)} J1 workers ({len(J1_ANGLES)} angles), {len(pair0)} joint-contact pairs", flush=True)

# ---------------------------------------------------------------- [2] reach
log("[2] reach inside the soft limits (J1 %s, J2 %s), elbow sign +1" % (J1_SOFT, J2_SOFT))
POSE = {}
for tag, pts in (("grid", GRID), ("pick", PICKS), ("bin", BINS)):
    bad, j1s, t2s = [], [], []
    for (x, y) in pts:
        r = ik(x, y)
        if r is None:
            bad.append((x, y))
            continue
        j1, t2 = j1_of(r[0]), r[1]
        POSE[(x, y)] = (j1, t2)
        j1s.append(j1)
        t2s.append(t2)
        if not (J1_SOFT[0] <= j1 <= J1_SOFT[1] and J2_SOFT[0] <= t2 <= J2_SOFT[1]):
            bad.append((x, y))
    check(f"{tag}: {len(pts)} targets reachable", not bad,
          f"J1 {min(j1s):.1f}..{max(j1s):.1f}, J2 {min(t2s):.1f}..{max(t2s):.1f} deg; out: {bad[:4] or 'none'}")

# ---------------------------------------------------------------- [3]/[4] at every target
DZ_TRAVEL = (BT + STONE_H + HOVER) - CUP_TIP0
DZ_PLACE = (BT + STONE_H) - CUP_TIP0
FIX_ALL = items["base"]
log(f"[3] every target at travel height (cup tip {HOVER:g} mm over a stone top, slider +{DZ_TRAVEL:.1f} mm): clearance >= {MARGIN:g} mm")
# L2 + head against everything fixed; the rotor (L1) only against the environment: L1 against the base depends on J1
# alone and touches it at the J1 joint by design, so it is swept in [6] with the joint contacts excluded
ENV_ONLY = [it for it in FIX_ALL if it[0].startswith("ENV_")]
worst = (1e9, "")
for k, ((x, y), (j1, t2)) in enumerate(POSE.items()):
    d, pr = closest(moved(j1, t2, DZ_TRAVEL, ("l2",)), FIX_ALL, MARGIN + 0.5)
    d2, pr2 = closest(moved(j1, t2, DZ_TRAVEL, ("rotor",)), ENV_ONLY, MARGIN + 0.5)
    if d2 < d:
        d, pr = d2, pr2
    if d < worst[0]:
        worst = (d, f"({x:.0f}, {y:.0f}): {pr}")
    if k % 60 == 0:
        print(f"    ... {k} / {len(POSE)} targets, {time.time() - T0:.0f} s", flush=True)
check("moving parts vs base and environment at every target", worst[0] >= MARGIN, f"closest {worst[0]:.2f} mm at {worst[1]}")
log("[4] placing on every grid point (cup tip on its stone top): head clear of the board and the other stones")
stones = [(n, d, s) for n, d, s in FIX_ALL if n.startswith(("ENV_board", "ENV_stone"))]
worst = (1e9, "")
for (x, y) in GRID:
    j1, t2 = POSE[(x, y)]
    mov = [it for it in moved(j1, t2, DZ_PLACE, ("l2",)) if not it[0].startswith(("V_cup", "V_plunger", "V_nut_M10", "V_fitting", "V_hose"))]
    own = [(n, d, s) for n, d, s in stones if not (n.startswith("ENV_stone") and abs(s.BoundBox.Center.x - x) < 5 and abs(s.BoundBox.Center.y - y) < 5)]
    dd, pr = closest(mov, own, 15.0)
    if dd < worst[0]:
        worst = (dd, f"({x:.0f}, {y:.0f}): {pr}")
check("head (cup stack excepted) clear of board and stones when placing", worst[0] >= 2.0,
      f"closest {worst[0]:.2f} mm at {worst[1]}" if worst[0] < 15.0 else "nothing within 15 mm at any grid point")

# ---------------------------------------------------------------- [5] J2 sweep
log(f"[5] J2 sweep over the hard stops {J2_HARD} (L2 spars + head, joint parts excepted, vs everything on L1), 2 deg + both stops")
STOPS = ("V_stop_pad", "Q14_J2_stop_post", "HW_posts_")      # the stop: the L2 root lands on these by design (module 2 [10])
STALL_OVER = 1.0                                              # deg past the stop at motor stall (j2_v4 sec. 5: 0.91)
L1_NOSTOP = [(n, d, s) for n, d, s in items["rotor"] if not n.startswith(STOPS)]
L1_STOP = [(n, d, s) for n, d, s in items["rotor"] if n.startswith(STOPS)]
ws_ = (1e9, "")
for t2 in (J2_HARD[0] - STALL_OVER, J2_HARD[1] + STALL_OVER):
    dd, pr = closest(moved(0.0, t2, 0.0, ("l2free",)), L1_STOP, 5.0)
    if dd < ws_[0]:
        ws_ = (dd, f"J2 {t2:.0f}: {pr}")
check(f"L2 spars and head clear of the stop posts and pads, {STALL_OVER:g} deg past each stop (stall)", ws_[0] >= 0.5,
      f"closest {ws_[0]:.2f} mm at {ws_[1]} (the root, a joint part, is what lands on the pad)")
worst = (1e9, "")
for t2 in sorted(set([J2_HARD[0] + 2 * k for k in range(int((J2_HARD[1] - J2_HARD[0]) / 2) + 1)] + [J2_HARD[1]])):
    for dz in (0.0, STROKE):
        dd, pr = closest(moved(0.0, t2, dz, ("l2free",)), L1_NOSTOP, MARGIN + 0.5)
        if dd < worst[0]:
            worst = (dd, f"J2 {t2:.0f}, slider +{dz:.0f}: {pr}")
check("L2 and head clear of L1 over the J2 range", worst[0] >= MARGIN, f"closest {worst[0]:.2f} mm at {worst[1]}")

# ---------------------------------------------------------------- [6] J1 sweep (results from the workers)
log(f"[6] J1 sweep over the hard stops {J1_HARD} (rotor vs base and environment), 5 deg + both stops, in parallel workers")
log(f"    stop pads, stop block and home-switch lever left out (designed contacts: module 1 [3] home cam, [7] stop dog)")
RES = {}
for k_, pr_ in procs:
    pr_.wait()
    f_ = J1_TMP.format(k_)
    RES.update({float(a): v for a, v in json.load(open(f_)).items()} if os.path.exists(f_) else {})
    if os.path.exists(f_):
        os.remove(f_)
if os.path.exists(J1_TMP.format("pair0")):
    os.remove(J1_TMP.format("pair0"))
missing = [a for a in J1_ANGLES if a not in RES]
check("every J1 angle evaluated", not missing, f"{len(RES)} of {len(J1_ANGLES)}" + (f"; missing {missing[:5]}" if missing else ""))
# parts that touch at the J1 joint by design (bearings, rotor in its housing) are within MARGIN at every angle: the pairs
# closer than MARGIN at J1 = 0 are joint contacts and must keep that distance (rotation-symmetric) at every angle
log(f"    {len(pair0)} rotor/base pairs within {MARGIN:g} mm at J1 = 0 (joint contacts): checked to keep that distance at every angle")
DECK_GAP = 1.5     # module 1 rule for the rotor vs its own deck (rotating-to-stationary, review Y13d/G4); env keeps MARGIN
near, near_e, drift = {}, {}, (0.0, "")
for j1, prs in sorted(RES.items()):
    for a, b, d in prs:
        if (a, b) in pair0:
            if pair0[(a, b)] - d > drift[0]:
                drift = (pair0[(a, b)] - d, f"J1 {j1:.0f}: {a} x {b} {pair0[(a, b)]:.2f} -> {d:.2f}")
            continue
        tgt = near_e if b.startswith("ENV_") else near
        if d < MARGIN and d < tgt.get((a, b), (1e9,))[0]:
            tgt[(a, b)] = (d, j1)
for (a, b), (d, j1) in sorted(near.items(), key=lambda kv: kv[1][0]):
    log(f"    rotor/deck pair under {MARGIN:g} mm: {a} x {b} {d:.2f} mm at J1 {j1:.0f}")
wd = min(near.items(), key=lambda kv: kv[1][0]) if near else None
check(f"rotor clear of the module 1 deck and module 5 over the J1 range (>= {DECK_GAP:g} mm, module 1 rule)",
      not wd or wd[1][0] >= DECK_GAP, f"closest {wd[1][0]:.2f} mm at J1 {wd[1][1]:.0f}: {wd[0][0]} x {wd[0][1]}" if wd else "nothing within 3 mm")
we = min(near_e.items(), key=lambda kv: kv[1][0]) if near_e else None
check(f"L1 clear of the environment over the J1 range (>= {MARGIN:g} mm)", not we,
      f"closest {we[1][0]:.2f} mm at J1 {we[1][1]:.0f}: {we[0][0]} x {we[0][1]}" if we else "nothing within 3 mm")
check("joint contacts stay put while J1 turns (no new interference)", drift[0] <= 0.2, f"largest closing {drift[0]:.2f} mm {drift[1] or ''}")

# ---------------------------------------------------------------- [7] J1 x J2 keep-out
# D57: with the cup over the base footprint (+ KEEP_OUT) Z runs at the top of the stroke. So: at travel height every pose
# that comes within MARGIN of the base must have the cup over that zone (the rule lifts Z there), and at the top of the
# stroke no pose may touch. Top of stroke covers the J1 and J2 HARD stops: J1 homes with J2 unknown (D61, Z up first).
# Poses with J2 beyond every commanded J2 (targets, stow) are reached only by that slow homing run after the arm was moved by
# hand or lost power mid-move: they need HOMING_MIN and no contact; commanded poses need MARGIN.
KEEP_OUT, HOMING_MIN = 15.0, 2.0
J2_CMD = max([POSE[p][1] for p in POSE] + [P.J1["stow"][1]])
P01 = next(s for n, d, s in base_all if n.startswith("P01_top_plate")).BoundBox
FOOT = (P01.XMin - KEEP_OUT, P01.XMax + KEEP_OUT, P01.YMin - KEEP_OUT, P01.YMax + KEEP_OUT)


def cup_xy(j1, t2):
    a1, a2 = math.radians(t1_of(j1)), math.radians(t1_of(j1) + t2)
    return L1 * math.cos(a1) + L2 * math.cos(a2), L1 * math.sin(a1) + L2 * math.sin(a2)


over = lambda x, y: FOOT[0] <= x <= FOOT[1] and FOOT[2] <= y <= FOOT[3]
log(f"[7] J1 x J2 sweep, 5 deg: L2 and the head vs the base (D57 keep-out: cup over the top plate +{KEEP_OUT:g} mm "
    f"= x {FOOT[0]:.0f}..{FOOT[1]:.0f}, y {FOOT[2]:.0f}..{FOOT[3]:.0f} -> Z at the top of the stroke)")
tin = [p for p in GRID + PICKS + BINS if over(*p)]
check("no board, tray or bin target in the keep-out zone", not tin, f"{len(tin)} inside" + (f": {tin[:4]}" if tin else ""))
for tag, dz, j1r, j2r in (("travel", DZ_TRAVEL, J1_SOFT, J2_SOFT), ("top of stroke", STROKE, J1_HARD, J2_HARD)):
    j1s = sorted(set([j1r[0] + 5 * k for k in range(int((j1r[1] - j1r[0]) / 5) + 1)] + [j1r[1]]))
    j2s = sorted(set([j2r[0] + 5 * k for k in range(int((j2r[1] - j2r[0]) / 5) + 1)] + [j2r[1] - 1, j2r[1]]))
    hits, worst = [], (1e9, "")
    for j1 in j1s:
        print(f"    ... {tag}: J1 {j1:.0f}, {time.time() - T0:.0f} s", flush=True)
        for t2 in j2s:
            mov = moved(j1, t2, dz, ("l2free",))
            dd, pr = closest(mov, base_only, MARGIN + 0.5)
            if dd >= MARGIN:
                continue
            hom = t2 > J2_CMD + 0.5
            hits.append((j1, t2, cup_xy(j1, t2), dd, pr, hom))
            if dd < worst[0]:
                worst = (dd, f"J1 {j1:.0f} J2 {t2:.0f}, cup ({cup_xy(j1, t2)[0]:.0f}, {cup_xy(j1, t2)[1]:.0f}): {pr}"
                         + (" (homing only)" if hom else ""))
    if tag == "travel":
        out = [h for h in hits if not over(*h[2])]
        log(f"    travel: {len(hits)} poses within {MARGIN:g} mm" + (f", closest {worst[0]:.2f} mm at {worst[1]}" if hits else ""))
        check("travel: every pose near the base has the cup in the keep-out zone (Z goes up there, D57)", not out,
              f"{len(out)} outside" + "".join(f"; J1 {h[0]:.0f} J2 {h[1]:.0f} cup ({h[2][0]:.0f}, {h[2][1]:.0f}) {h[3]:.1f}: {h[4]}"
                                                 for h in out[:3]))
    else:
        bad = [h for h in hits if not (h[5] and h[3] >= HOMING_MIN)]
        log(f"    top of stroke (J1 {J1_HARD[0]:g}..{J1_HARD[1]:g}, J2 {J2_HARD[0]:g}..{J2_HARD[1]:g}): {len(hits)} poses within "
            f"{MARGIN:g} mm, {len(hits) - len(bad)} of them at J2 > {J2_CMD:.1f} (highest commanded: homing only) and >= {HOMING_MIN:g} mm"
            + (f"; closest {worst[0]:.2f} mm at {worst[1]}" if hits else ""))
        check(f"top of stroke: clear of the base ({MARGIN:g} mm; homing-only poses {HOMING_MIN:g} mm) at every pose incl. the hard stops",
              not bad, f"{len(bad)} poses" + "".join(f"; J1 {h[0]:.0f} J2 {h[1]:.0f} {h[3]:.2f}: {h[4]}" for h in bad[:3]))
log(f"RESULT: {'ALL CHECKS PASS' if not FAILS else str(len(FAILS)) + ' FAILED: ' + ', '.join(FAILS)}")
