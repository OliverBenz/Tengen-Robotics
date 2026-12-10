"""GoArm linked assembly (FreeCAD 1.1 Assembly workbench), user request 2026-11-27 (docs/design/README.md step 2b).

Build for committing: in the FreeCAD GUI, from arm/ in the Python console:
    import runpy; runpy.run_path('hardware/system/build_assembly.py', run_name='__main__')
because a headless save stores no view state and the file then opens with every part hidden.
Checks only:   GOARM_NO_EXPORT=1 freecadcmd -c "import runpy; runpy.run_path('hardware/system/build_assembly.py', run_name='__main__')"
          or:  python3 tools/cadbuild.py hardware/system/build_assembly.py
Open hardware/system/Assembly.FCStd in FreeCAD 1.1 and drag the arm, or double-click a joint. The links load the part
files from disk; if Base is already open in that FreeCAD session with older content, close it first (links resolve
against the open copy, so parts added since show as missing).

2026-12-08: links the hardware-complete documents (every screw, washer, nut, sleeve and insert) of modules 1, 2 and 4, the
real L2 spars (module 3) and the electronics tray (module 5); the old system-model L2/head placeholders are gone. Extra
checks [1b]: L2 spars on both socket axes and clear of the J2 cap screws, no clash between modules in the display pose.

What it is: App::Links to the saved part documents (never copies), grouped into rigid bodies, with joints:
  - Base (grounded): every fixed part of module 1, from hardware/1_base/Base.FCStd
  - J1 rotor (revolute about the J1 axis, limits = the hard stops) + module 2 L1 parts from hardware/2_elbow/Elbow_assembly.FCStd
  - Environment on the base: table, example 19x19 board with stones, trays, bins, clamps (system model)
  - J1 deck slides: cage and motor hanger (slider along the belt line, limits = the slot stops)
  - L2 + Z head (revolute J2, limits = the J2 hard stops): the real J2 rotor + cassette (module 2), the L2 spars
    (module 3) and the Z head (module 4, hardware/4_head/Head_assembly.FCStd)
  - the electronics tray (module 5) with the base
Which part belongs to which body, the axes and the limits come from the J1 build (parts.json "kinematics") and from
params.ARM.

Checks (each can fail; RESULT line like the other CAD scripts):
  every J1 part (tools excepted) is linked exactly once, every link resolves; the solved assembly keeps every body where
  its CAD put it (joint frames consistent with the part files); each joint moves its body and only along its axis; the
  saved pose is the system model's display pose.
"""
import json
import math
import os
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.getcwd(), "parts", "system")
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "lib"))
sys.path.insert(0, os.path.join(App.getHomePath(), "Mod", "Assembly"))     # FreeCAD's Assembly workbench (JointObject)
import params as P  # noqa: E402
import JointObject  # noqa: E402

J1_DOC = os.path.join(ROOT, "hardware", "1_base", "Base_assembly.FCStd")      # with every screw, insert, nut (1_base/build_assembly.py)
SYS_DOC = os.path.join(ROOT, "hardware", "system", "System.FCStd")
M2_DOC = os.path.join(ROOT, "hardware", "2_elbow", "Elbow_assembly.FCStd")        # with every screw and insert (2_elbow/build_assembly.py)
HEAD_DOC = os.path.join(ROOT, "hardware", "4_head", "Head_assembly.FCStd")          # module 4 with its hardware (4_head/build_assembly.py)
HEAD_SRC = os.path.join(ROOT, "hardware", "4_head", "Head.FCStd")                   # module 3: the two L2 spars (cut length from both sockets)
ELEC_DOC = os.path.join(ROOT, "hardware", "5_electronics", "Electronics.FCStd")         # module 5: tray + component layout boxes
EXPORT = not os.environ.get("GOARM_NO_EXPORT")     # tests: check only, never rewrite the committed file
OUT = os.path.join(HERE, "Assembly.FCStd") if EXPORT else os.path.join(__import__("tempfile").mkdtemp(), "Assembly.FCStd")
KIN = json.load(open(os.path.join(ROOT, "hardware", "1_base", "parts.json")))["kinematics"]
A = P.ARM
L1 = A["L1"]
SYS_L2 = "M3_M4_L2_Z_head"                                  # system model group used as the L2 + Z head placeholder (modules 3-4)
SYS_ENV = "Environment"                                     # table, example 19x19 board with stones, trays, bins, clamps
SYS_L2_REPLACED = ("J2_rotor_100T_L2_root", "J2_cap_springs")   # the real module-2 rotor and cassette replace these
M2_J2ROT = ("Q05", "Q06", "Q07", "V_spring_J2", "HW_cap_", "HW_ins_Q05")   # module 2: parts that turn with L2 (J2ROT + their screws)
J1_HW_OWNER = {"slide_cage": ("HW_car_cage_", "HW_foot_", "HW_ins_P05b_"), "slide_hanger": ("HW_car_hanger_", "HW_motor_")}
HEAD_SKIP = ("H08",)                                                   # the glue stand is a tool
M2_SKIP = ("T0", "V_fixture")                                          # module 2 tools (cassette clips)
REPORT = []
fails = 0


def log(s):
    REPORT.append(s)
    print(s)


def check(name, ok):
    global fails
    fails += not ok
    log(f"    {name}: {'OK' if ok else 'FAIL'}")


def open_doc(path):
    for d in App.listDocuments().values():
        if os.path.abspath(d.FileName) == os.path.abspath(path):
            return d
    return App.openDocument(path)


# ------------------------------------------------------------------ source documents
j1 = open_doc(J1_DOC)
sysd = open_doc(SYS_DOC)
m2 = open_doc(M2_DOC)
hd = open_doc(HEAD_DOC)
hs = open_doc(HEAD_SRC)
el = open_doc(ELEC_DOC)
if "Assembly" in App.listDocuments():
    App.closeDocument("Assembly")
doc = App.newDocument("Assembly")
doc.saveAs(OUT)                                    # saved first, so the links store paths relative to this file

asm = doc.addObject("Assembly::AssemblyObject", "Assembly")
joints = asm.newObject("Assembly::JointGroup", "Joints")


def body(name):
    p = doc.addObject("App::Part", name)
    asm.addObject(p)
    return p


def link(part, src, pl=None):
    lk = doc.addObject("App::Link", "L_" + src.Name)
    lk.setLink(src)
    lk.LinkTransform = True                        # link placement x source placement (default: the link's REPLACES it)
    if pl is not None:
        lk.LinkPlacement = pl
    part.addObject(lk)
    return lk


def marker(part, tag, origin, axis):
    """Tiny cylinder on a joint axis: its circular edge defines the joint frame (origin at the centre, Z along the axis)."""
    m = doc.addObject("Part::Feature", f"M_{tag}")
    m.Shape = Part.makeCylinder(1.0, 0.5, V(*origin), V(*axis))
    m.Visibility = False
    part.addObject(m)
    e = next(i for i, ed in enumerate(m.Shape.Edges, 1) if hasattr(ed.Curve, "Center") and
             (ed.Curve.Center - V(*origin)).Length < 1e-6)
    return [f"{m.Name}.Edge{e}", f"{m.Name}.Edge{e}"]   # edge twice: frame at the circle centre (a vertex would put it on the rim)


def joint(name, kind, ref_a, ref_b, lim=None):
    j = joints.newObject("App::FeaturePython", name)
    JointObject.Joint(j, JointObject.JointTypes.index(kind))
    j.Proxy.setJointConnectors(j, [ref_a, ref_b])
    if lim is not None:
        if kind == "Revolute":
            j.EnableAngleMin, j.EnableAngleMax, j.AngleMin, j.AngleMax = True, True, lim[0], lim[1]
        else:
            j.EnableLengthMin, j.EnableLengthMax, j.LengthMin, j.LengthMax = True, True, lim[0], lim[1]
    return j


# ------------------------------------------------------------------ bodies
moving = {k: set(v["parts"]) for k, v in KIN.items() if isinstance(v, dict)}
tools = set(KIN["tools"])
j1_parts = [o for o in j1.Objects if o.TypeId == "Part::Feature" and o.Name not in tools]
base = body("Base_module1")
bodies = {k: body({"rotor": "J1_rotor_L1", "slide_cage": "Deck_cage_slide", "slide_hanger": "Deck_motor_slide"}[k]) for k in moving}
for o in j1_parts:
    owner = next((k for k, names in moving.items() if o.Name in names), None) or \
        next((k for k, pre in J1_HW_OWNER.items() if o.Name.startswith(pre)), None)
    link(bodies[owner] if owner else base, o)

# modules 2-4 placeholders: back from the system model's display pose to J1 = 0 (L1) and to J1 = 0 with J2 kept (L2)
x, y = -40.0, 330.0                                # the system model's display pose (system/build_system.py "poses"); check [1] below
if True:
    c2 = (x * x + y * y - L1 * L1 - A["L2"] ** 2) / (2 * L1 * A["L2"])
    T2 = math.degrees(math.acos(max(-1.0, min(1.0, c2))))
    T1 = math.degrees(math.atan2(y, x) - math.atan2(A["L2"] * math.sin(math.radians(T2)), L1 + A["L2"] * math.cos(math.radians(T2))))
R0 = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), P.l1_polar(0.0)))   # J1 = 0: L1 along +Y (E31, m2release M2)
undo_t1 = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), P.l1_polar(0.0) - T1))
l2 = body("L2_Z_head")
# module 2: the real part CAD (L1 frame = J1 frame at J1 = 0; the J2 rotating group is drawn there at J2_SHOW)
J2_SHOW = 90.0                                       # elbow_parts.J2_SHOW (checked below against the system rotor)
to_t2 = R0.multiply(App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), T2 - J2_SHOW), V(L1, 0, 0)))
m2_parts = [o for o in m2.Objects if o.TypeId == "Part::Feature" and not o.Name.startswith(M2_SKIP)]
for o in m2_parts:
    if o.Name.startswith(M2_J2ROT):
        link(l2, o, to_t2)
    else:
        link(bodies["rotor"], o, R0)
# modules 3-4: the head and the L2 spars are drawn in the L2 frame (J2 axis at the origin, L2 along +X, Z above the table);
# module 2 draws its rotor at J2_SHOW about (L1, 0): same turn, then the J2 pose
to_l2 = to_t2.multiply(App.Placement(V(L1, 0, 0), App.Rotation(V(0, 0, 1), J2_SHOW)))
head_parts = [o for o in hd.Objects if o.TypeId == "Part::Feature" and not o.Name.startswith(HEAD_SKIP)]
for o in head_parts:
    link(l2, o, to_l2)
spars = [hs.getObject(n) for n in ("V_L2_spar_L", "V_L2_spar_R")]
for o in spars:
    link(l2, o, to_l2)
# module 5: tray and layout boxes, drawn in the module 1 frame
elec_parts = [o for o in el.Objects if o.TypeId == "Part::Feature"]
for o in elec_parts:
    link(base, o)
# environment (grounded with the base): example board with stones, trays, bins, clamps, table
for o in sysd.getObject(SYS_ENV).Group:
    link(base, o)

# ------------------------------------------------------------------ joints
ground = joints.newObject("App::FeaturePython", "Ground_base")
JointObject.GroundedJoint(ground, base)
r = KIN["rotor"]
J1_FC = (-r["limits"][1], -r["limits"][0])            # J1 turns clockwise, a FreeCAD revolute CCW: limits mirrored (P.l1_polar)
J1 = joint("J1_revolute", "Revolute", [base, marker(base, "J1_base", r["origin"], r["axis"])],
           [bodies["rotor"], marker(bodies["rotor"], "J1_rotor", r["origin"], r["axis"])], J1_FC)
J2_AX = R0.multVec(V(L1, 0, A["if_z"]))
J2 = joint("J2_revolute", "Revolute", [bodies["rotor"], marker(bodies["rotor"], "J2_L1", tuple(J2_AX), (0, 0, 1))],
           [l2, marker(l2, "J2_L2", tuple(J2_AX), (0, 0, 1))], (A["j2_stop_lo"] - T2, A["j2_stop"] - T2))
SL = {}
for k in ("slide_cage", "slide_hanger"):
    s = KIN[k]
    SL[k] = joint(f"{k}_slider", "Slider", [base, marker(base, f"{k}_base", s["origin"], s["axis"])],
                  [bodies[k], marker(bodies[k], f"{k}_body", s["origin"], s["axis"])], s["limits"])
for o in doc.Objects:                              # headless saves leave everything hidden; markers stay hidden
    if o.TypeId in ("App::Link", "App::Part", "Assembly::AssemblyObject"):
        o.Visibility = True
rc = asm.solve()
doc.recompute()

# ------------------------------------------------------------------ checks
log("GoArm linked assembly checks")
log(f"[1] links: {len(j1_parts)} J1 parts (tools left out), module 2 from {os.path.basename(M2_DOC)}, modules 3-4 placeholders and the environment from {os.path.basename(SYS_DOC)}")
names = [lk.LinkedObject.Name for lk in doc.Objects if lk.TypeId == "App::Link" and lk.LinkedObject.Document == j1]
check("every J1 part linked exactly once", sorted(names) == sorted(o.Name for o in j1_parts))
check("every link resolves to a valid shape", all(lk.LinkedObject is not None and lk.LinkedObject.Shape.isValid()
                                                   for lk in doc.Objects if lk.TypeId == "App::Link"))
same_bb = lambda a, b: all(abs(x - y) < 1e-6 for x, y in zip((a.XMin, a.YMin, a.ZMin, a.XMax, a.YMax, a.ZMax),
                                                             (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)))
off = [lk.Name for lk in doc.Objects if lk.TypeId == "App::Link" and lk.LinkedObject.Document == j1
       and not same_bb(lk.Shape.BoundBox, lk.LinkedObject.Shape.BoundBox)]
check(f"every J1 link sits exactly where its part is in the J1 CAD ({len(off)} off: {off[:3]})", not off)
_gone = ("V_scr_", "V_screw_")                   # the build's simple screw bodies, replaced by real screws in the assembly document
check("rigid-body lists name only existing J1 parts", all(n in {o.Name for o in j1_parts} for s in moving.values() for n in s if not n.startswith(_gone)))
m2_names = [lk.LinkedObject.Name for lk in doc.Objects if lk.TypeId == "App::Link" and lk.LinkedObject.Document == m2]
check(f"every module-2 part linked exactly once ({len(m2_parts)}, tools left out)", sorted(m2_names) == sorted(o.Name for o in m2_parts))
check("no module-2 placeholder of the system model is linked", not any(lk.LinkedObject.Document == sysd and
      lk.LinkedObject.Name in [o.Name for o in sysd.getObject("M2_L1_J2").Group] + list(SYS_L2_REPLACED) for lk in doc.Objects if lk.TypeId == "App::Link"))
tc = doc.getObject("L_V_J2_tube_Al25x2").Shape.BoundBox.Center
check(f"module-2 CAD at J1 = 0: J2 tube at ({tc.x:.2f}, {tc.y:.2f}) vs (0, {L1:.0f}) (L1 along +Y)", abs(tc.x) < 0.5 and abs(tc.y - L1) < 0.5)
# glue index (review m2release M1/M2): with the rotor turned to the glue pose (J1 = glue_j1), the line on the Q01 hub top must
# point at the arrow engraved in the P01 top plate. Both are found in the solids as their engraved floors: the up-facing
# planar faces lying wholly inside the mark's ring (exactly one each, else the check fails).
def _floor_dir(sh, r0, r1):
    fl = []
    for f_ in sh.Faces:
        if f_.Surface.__class__.__name__ != "Plane" or f_.normalAt(0, 0).z < 0.999:
            continue
        rs = [math.hypot(v.X, v.Y) for v in f_.Vertexes]
        if rs and r0 - 0.5 <= min(rs) and max(rs) <= r1 + 1.5:
            fl.append(f_)
    c_ = fl[0].CenterOfMass if len(fl) == 1 else V(0, 0, 0)
    return math.degrees(math.atan2(c_.y, c_.x)) % 360.0, len(fl)
a_arrow, n_arrow = _floor_dir(j1.getObject("P01_top_plate").Shape, *P.ARM["p01_arrow_r"])
q01 = doc.getObject("L_Q01_L1_hub_tail").Shape.copy()
q01.rotate(V(0, 0, 0), V(0, 0, 1), -P.ARM["glue_j1"])          # the rotor at J1 = glue_j1 (FreeCAD angle -J1)
a_mark, n_mark = _floor_dir(q01, *P.ARM["q01_mark_r"])
d_gl = abs((a_mark - a_arrow + 180.0) % 360.0 - 180.0)
check(f"glue line over the P01 arrow at J1 = {P.ARM['glue_j1']:.0f}°: line {a_mark:.1f}°, arrow {a_arrow:.1f}° from +X "
      f"(engraved floors found: {n_mark} / {n_arrow}, need 1 each; limit 2°)", d_gl <= 2.0 and n_mark == 1 and n_arrow == 1)
rt_real = doc.getObject("L_Q05_J2_rotor_100T_L2_root").Shape
rt_sys = sysd.getObject("J2_rotor_100T_L2_root").Shape.copy()
rt_sys.transformShape(undo_t1.toMatrix())
ang_ = lambda sh: math.degrees(math.atan2(sh.Solids[0].CenterOfMass.y - L1, sh.Solids[0].CenterOfMass.x))   # root direction about J2 (at (0, L1))
d_ang = abs((ang_(rt_real) - ang_(rt_sys) + 180.0) % 360.0 - 180.0)
check(f"real J2 rotor turned to the L2 placeholder's angle (root directions {ang_(rt_real):.1f} vs {ang_(rt_sys):.1f} deg, limit 3)", d_ang < 3.0)
env_n = len([lk for lk in doc.Objects if lk.TypeId == "App::Link" and lk.LinkedObject.Document == sysd and lk.LinkedObject.Name.startswith("ENV_")])
check(f"environment linked on the base: {env_n} objects (board, stones, trays, bins, clamps, table)", env_n == len(sysd.getObject(SYS_ENV).Group))
log("[1b] modules 3-5 linked, the L2 spars in both sockets, no clash across modules (every screw, washer, nut and insert drawn)")
src_of = lambda lk: lk.LinkedObject.Document
lks = [lk for lk in doc.Objects if lk.TypeId == "App::Link"]
for d_, parts_, nm_ in ((hd, head_parts, "module 4 head"), (el, elec_parts, "module 5 tray"), (hs, spars, "module 3 L2 spars")):
    got_ = sorted(lk.LinkedObject.Name for lk in lks if src_of(lk) == d_)
    check(f"every {nm_} part linked exactly once ({len(parts_)})", got_ == sorted(o.Name for o in parts_))
n_hw = {d_.Name: len([lk for lk in lks if src_of(lk) == d_ and lk.LinkedObject.Name.startswith("HW_")]) for d_ in (j1, m2, hd)}
log(f"    hardware linked: {n_hw} (screws, washers, nuts, sleeves, inserts)")


def _axes(sh, r):
    out = []
    for f_ in sh.Faces:
        if f_.Surface.__class__.__name__ == "Cylinder" and abs(f_.Surface.Radius - r) < 0.01:
            a_ = V(f_.Surface.Axis)
            a_.normalize()
            ts = [(v.Point - f_.Surface.Center).dot(a_) for v in f_.Vertexes]
            out.append((f_.Surface.Center, a_, min(ts), max(ts)))
    return out


rot_l = doc.getObject("L_Q05_J2_rotor_100T_L2_root").Shape
socks = _axes(rot_l, P.cad("socket_16") / 2)
cap_heads = [lk.Shape for lk in lks if src_of(lk) == m2 and lk.LinkedObject.Name.startswith("HW_cap_")]
for o in spars:
    sp_ = doc.getObject("L_" + o.Name).Shape
    c_, a_, t0_, t1_ = _axes(sp_, P.TUBE.D / 2)[0]
    best_ = min(socks, key=lambda q: ((q[0] - c_) - a_ * (q[0] - c_).dot(a_)).Length)
    off_ = ((best_[0] - c_) - a_ * (best_[0] - c_).dot(a_)).Length
    r_s = P.cad("socket_16") / 2
    probe_ = Part.makeCylinder(r_s + 1.0, t1_ - t0_, c_ + a_ * t0_, a_).cut(Part.makeCylinder(r_s + 0.2, t1_ - t0_ + 2, c_ + a_ * (t0_ - 1), a_))
    ts_ = [(v.Point - c_).dot(a_) for v in probe_.common(rot_l).Vertexes]
    eng_ = (max(ts_) - min(ts_)) if ts_ else 0.0
    check(f"{o.Name} on its J2 root socket axis ({off_:.3f} mm, parallel {abs(a_.dot(best_[1])):.6f}) and {eng_:.1f} mm in it (>= 25)",
          off_ < 0.2 and abs(a_.dot(best_[1])) > 0.99999 and eng_ >= 25.0)
    ov_ = sp_.common(rot_l).Volume
    dh_ = min(sp_.distToShape(h_)[0] for h_ in cap_heads)
    check(f"{o.Name} clear of the rotor ({ov_:.3f} mm3) and of the J2 cap screw heads ({dh_:.1f} mm, >= 1)", ov_ < 0.01 and dh_ >= 1.0)
NO_CLASH = ("X_", "V_bundle", "V_M1_cable_envelope", "M_")          # envelopes and interface stubs, not parts
mods = {j1.Name: "M1", m2.Name: "M2", hd.Name: "M4", hs.Name: "M3", el.Name: "M5"}
items = [(mods[src_of(lk).Name], lk.Name, lk.Shape) for lk in lks if src_of(lk).Name in mods
         and not lk.LinkedObject.Name.startswith(NO_CLASH) and not lk.Shape.isNull()]
worst_, npair, CL = (0.0, "none"), 0, []
for i_, (ma, na, sa) in enumerate(items):
    for mb, nb, sb_ in items[i_ + 1:]:
        if ma == mb or not sa.BoundBox.intersect(sb_.BoundBox):
            continue
        npair += 1
        v_ = sa.common(sb_).Volume
        if v_ > 0.1:
            CL.append(f"{na} x {nb} {v_:.1f}")
        if v_ > worst_[0]:
            worst_ = (v_, f"{na} x {nb}")
check(f"no clash between modules in the display pose: {npair} touching pairs checked, largest overlap {worst_[0]:.3f} mm3 ({worst_[1]})",
      worst_[0] <= 0.1)
for c_ in CL:
    log(f"      clash: {c_}")
log(f"[2] solve (return code {rc})")
check("solver converged", rc == 0)
ident = lambda pl, tol=1e-4: pl.Base.Length < tol and abs(pl.Rotation.Angle) < 1e-6
for nm, b in [("base", base)] + [(k, v) for k, v in bodies.items()] + [("L2", l2)]:
    check(f"{nm} stays where its CAD put it ({b.Placement.Base.Length:.2e} mm, {math.degrees(b.Placement.Rotation.Angle):.2e} deg)",
          ident(b.Placement))


TOL_MM, TOL_DEG = 0.05, 0.1     # solver convergence on a display model (it settles ~0.05 deg); geometry checks are in the CAD scripts


def move_test(name, b, pl_try, expect, carry=()):
    b.Placement = pl_try
    for c in carry:                                # bodies hanging on this one move with it (L2 on the J1 rotor)
        c.Placement = pl_try
    asm.solve()
    got = b.Placement
    ok = (got.Base - expect.Base).Length < TOL_MM and math.degrees(abs((got.Rotation.multiply(expect.Rotation.inverted())).Angle)) < TOL_DEG
    check(f"{name}: body follows its joint ({got.Base.x:.2f}, {got.Base.y:.2f}, {got.Base.z:.2f}; "
          f"{math.degrees(got.Rotation.Angle):.2f} deg)", ok)


log("[3] joints move their bodies along their axes only")
rot = lambda deg, c=V(0, 0, 0): App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), deg), c)
import UtilsAssembly  # noqa: E402


def frames(name, jnt, origin, axis):
    """Headless MbD cannot drive a revolute (limits and offsets act while dragging in the GUI), so the revolutes are checked
    by their joint frames: both on the model axis, Z along it. Rotation itself is what the GUI drag shows."""
    ax, o = V(*axis), V(*origin)
    for k_, (pl_, ref_) in enumerate(((jnt.Placement1, jnt.Reference1), (jnt.Placement2, jnt.Reference2)), 1):
        g = UtilsAssembly.getJcsGlobalPlc(pl_, ref_)
        z = g.Rotation.multVec(V(0, 0, 1))
        d = (g.Base - o) - ax * ((g.Base - o).dot(ax))                  # distance of the frame origin from the axis line
        check(f"{name} frame {k_}: on the axis ({d.Length:.1e} mm), Z along it (|cos| {abs(z.dot(ax)):.6f})",
              d.Length < 1e-4 and abs(z.dot(ax)) > 1 - 1e-9)


frames("J1 revolute", J1, KIN["rotor"]["origin"], KIN["rotor"]["axis"])
_stop = P.J1["stop_deg"]                           # review 2026-12-08: compare with the source, not with J1_FC itself
check(f"J1 limits = the hard stops {list(_stop)} (P.J1, J1 clockwise) = [{float(J1.AngleMin):.1f}, {float(J1.AngleMax):.1f}] (FreeCAD, CCW)",
      abs(float(J1.AngleMin) + _stop[1]) < 1e-6 and abs(float(J1.AngleMax) + _stop[0]) < 1e-6 and J1.EnableAngleMin and J1.EnableAngleMax)
for k in ("slide_cage", "slide_hanger"):
    ax, d = V(*KIN[k]["axis"]), 0.5 * KIN[k]["limits"][1]
    move_test(f"{k} by {d:.2f} mm", bodies[k], App.Placement(ax * d, App.Rotation()), App.Placement(ax * d, App.Rotation()))
    move_test(f"{k} back", bodies[k], App.Placement(), App.Placement())
frames("J2 revolute", J2, tuple(J2_AX), (0, 0, 1))
for k in ("slide_cage", "slide_hanger"):
    frames(f"{k} slider", SL[k], KIN[k]["origin"], KIN[k]["axis"])
log(f"    saved pose: J1 0 deg (L1 along +Y), J2 {T2:.1f} deg (the system model's display elbow angle)")
log(f"RESULT: {'ALL CHECKS PASS' if fails == 0 else f'{fails} FAILED'}")
doc.recompute()
if App.GuiUp:                                      # a headless save stores no view state: the file then opens with everything
    for o in doc.Objects:                          # hidden. Save the committed file from the GUI (MCP) so it opens visible.
        vo = o.ViewObject
        if vo is None:
            continue
        if o.TypeId in ("Assembly::AssemblyObject", "App::Part", "App::Link"):
            vo.Visibility = not (o.TypeId == "App::Link" and o.LinkedObject.Name == "ENV_table")   # table hidden: the arm is the subject
        elif o.TypeId in ("App::Origin", "App::Line", "App::Plane", "App::Point") or o.Name.startswith("M_"):
            vo.Visibility = False
elif EXPORT:
    print("NOTE: headless export opens with all parts hidden; rebuild in the FreeCAD GUI (MCP execute_code) before committing")
doc.save()
if EXPORT:
    open(os.path.join(HERE, "check_report_assembly.txt"), "w").write("\n".join(REPORT) + "\n")
    # the whole robot as one STEP (every part and fastener, display pose; no table, board or trays) for any CAD program
    sys.path.insert(0, HERE)
    from renderlib import link_table  # noqa: E402
    robot = [lk.Shape.copy() for n, lk in link_table(doc).items()
             if not n.startswith(("ENV_", "X_", "V_bundle", "V_M1_cable")) and not lk.Shape.isNull()]
    os.makedirs(os.path.join(HERE, "step"), exist_ok=True)
    Part.makeCompound(robot).exportStep(os.path.join(HERE, "step", "Sente_robot.step"))
print(f"saved {os.path.basename(OUT)}, check_report_assembly.txt, step/Sente_robot.step")
