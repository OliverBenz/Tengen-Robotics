"""Rough layout model of the Go SCARA (concept C1). SUPERSEDED (review 2026-12-08): its values are the v0 layout (d 95,
picks (+-300, 20), bins in front, J2 5..165) and its scan does not test limits. The live layout is params.LAYOUT, and reach
plus collisions with the real parts are checked by hardware/system/check_motion.py. Kept as the D26 record.

Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/layout/build_layout.py', run_name='__main__')"
It (re)creates the document "GoArm_Layout", draws simplified volumes, prints
layout checks and saves hardware/layout/GoArm_Layout.FCStd.

Frame: origin = J1 axis on the table surface, +Y toward the human, +X robot's
right, +Z up. All dimensions in mm. Values mirror docs/design/12, docs/design/20 (C1).
"""
import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = "GoArm_Layout"

# ---------------------------------------------------------------- parameters
P = dict(
    L1=300.0, L2=300.0,
    d=95.0,                       # J1 -> near grid row
    grid_std=(22.0, 23.7), grid_env=(23.0, 25.0),
    board_std=(424.0, 455.0), board_env=(480.0, 500.0),
    board_th=30.0, board_th_max=60.0,
    stone_d=22.5, stone_h=9.0, stone_h_max=13.0,
    base_x=(-115.0, 115.0), base_y=(-190.0, 50.0), base_h=85.0,
    j1_r=50.0, j1_top=100.0,
    l1_z=(100.0, 140.0), l2_z=(145.0, 180.0),   # link housing heights
    spar_r=8.0, spar_gap=45.0,                  # Al 16x1, spar centre spacing
    l1_housing_r=(48.0, 42.0),                  # J1 end, J2 end
    m2_x=-105.0, inter2_x=-55.0,                # J2 motor + intermediate on L1 tail
    head=dict(w=50.0, t=44.0, z=(105.0, 200.0)),
    tray_x=(255.0, 405.0), tray_y=(-40.0, 110.0), tray_h=60.0,
    bin_y=(115.0, 230.0), bin_h=70.0,
    pick=(300.0, 20.0),                         # supply-tray pick point (|x|, y)
    j1_range=(-50.0, 160.0),                    # asymmetric J1 range (from +Y), elbow sign +1
    elbow_sign=1, j2_max=165.0, j2_min=5.0,
    stow=(150.0, 165.0),                        # stow pose: J1 from +Y, J2
)

COL = dict(table=(0.85, 0.85, 0.85), board=(0.86, 0.68, 0.38), grid=(0.1, 0.1, 0.1),
           black=(0.05, 0.05, 0.05), white=(0.97, 0.97, 0.97), base=(0.25, 0.35, 0.55),
           link=(0.9, 0.5, 0.1), spar=(0.75, 0.75, 0.8), motor=(0.2, 0.2, 0.2),
           head=(0.2, 0.7, 0.3), tray=(0.55, 0.3, 0.6), bin=(0.7, 0.5, 0.8),
           keepout=(0.9, 0.1, 0.1), reach=(0.1, 0.6, 0.9))


# ---------------------------------------------------------------- helpers
def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, z0, z1, x=0.0, y=0.0):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))


def xcyl(r, x0, x1, y, z):
    """Cylinder along X (for spars)."""
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def placed(shape, ang_deg, origin=V(0, 0, 0)):
    """Rotate a link-frame shape (link along +X) by ang about Z, then move to origin."""
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(0, 0, 1), ang_deg)
    s.translate(origin)
    return s


def ik(x, y, sign):
    """Return (t1, t2) in degrees, t1 measured from +X, or None if unreachable."""
    L1, L2 = P["L1"], P["L2"]
    c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    if abs(c2) > 1:
        return None
    t2 = sign * math.acos(c2)
    t1 = math.atan2(y, x) - math.atan2(L2 * math.sin(t2), L1 + L2 * math.cos(t2))
    return math.degrees(t1), math.degrees(t2)


def j1_from_y(t1):
    """J1 angle measured from +Y (robot forward), positive toward +X."""
    a = 90.0 - t1
    return (a + 180.0) % 360.0 - 180.0


# ---------------------------------------------------------------- document
if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)


def grp(name):
    return doc.addObject("App::DocumentObjectGroup", name)


def add(name, shape, color, transp=0, group=None):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    if App.GuiUp:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transp
    if group is not None:
        group.addObject(o)
    return o


G_env, G_board, G_base, G_trays, G_arm, G_ghost = (grp(n) for n in
    ("Environment", "Board", "Base", "Trays", "Arm_pose_far_corner", "Arm_ghost_poses"))

# ---- environment: table, reach rings, human keep-out
add("Table", box(-550, 550, -300, 700, -5, 0), COL["table"], 70, G_env)
rmax = P["L1"] + P["L2"]
rmin = 2 * P["L1"] * math.sin(math.radians((180 - P["j2_max"]) / 2))
ring = cyl(rmax, 0.1, 0.6).cut(cyl(rmax - 3, 0, 1))
ring2 = cyl(rmin + 3, 0.1, 0.6).cut(cyl(rmin, 0, 1))
add("Reach_rmax_rmin", ring.fuse(ring2), COL["reach"], 30, G_env)

# ---- board (std board solid, envelope as ghost)
bw, bl = P["board_std"]
gx, gy = P["grid_std"]
gw, gl = 18 * gx, 18 * gy
near_edge_std = P["d"] - (bl - gl) / 2
add("Board_std_19x19", box(-bw / 2, bw / 2, near_edge_std, near_edge_std + bl, 0, P["board_th"]),
    COL["board"], 0, G_board)
ew, el = P["board_env"]
egx, egy = P["grid_env"]
near_edge_env = P["d"] - (el - 18 * egy) / 2
far_edge_env = near_edge_env + el
add("Board_envelope_ghost", box(-ew / 2, ew / 2, near_edge_env, far_edge_env, 0, P["board_th_max"]),
    COL["board"], 85, G_board)
lines = []
z = P["board_th"]
for i in range(19):
    x = -gw / 2 + i * gx
    lines.append(box(x - 0.4, x + 0.4, P["d"], P["d"] + gl, z, z + 0.3))
    y = P["d"] + i * gy
    lines.append(box(-gw / 2, gw / 2, y - 0.4, y + 0.4, z, z + 0.3))
add("Grid_lines", Part.makeCompound(lines), COL["grid"], 0, G_board)
corners = [(-gw / 2, P["d"]), (gw / 2, P["d"]), (-gw / 2, P["d"] + gl), (gw / 2, P["d"] + gl)]
for i, (x, y) in enumerate(corners):
    add(f"Stone_corner_{i}", cyl(P["stone_d"] / 2, z, z + P["stone_h"], x, y),
        COL["black"] if i % 2 else COL["white"], 0, G_board)
add("Human_keepout", box(-550, 550, far_edge_env + 20, 700, 0, 250), COL["keepout"], 85, G_env)

# ---- base
bx0, bx1 = P["base_x"]
by0, by1 = P["base_y"]
add("Base_shell", box(bx0, bx1, by0, by1, 0, P["base_h"]), COL["base"], 40, G_base)
add("J1_housing", cyl(P["j1_r"], P["base_h"], P["j1_top"]), COL["base"], 0, G_base)
add("M1_J1_motor", box(-76, -34, -131, -89, 12, 60), COL["motor"], 0, G_base)
add("J1_pulley_96T", cyl(31, 55, 63), COL["link"], 0, G_base)
add("J1_inter_pulley", cyl(19, 40, 63, -40, -60), COL["link"], 0, G_base)
add("Pump", box(25, 85, -120, -85, 5, 40), COL["motor"], 0, G_base)
add("Electronics", box(0, 100, -195, -135, 5, 20), (0.1, 0.5, 0.2), 0, G_base)
add("Ballast_zone", box(bx0 + 5, bx1 - 5, by0 + 5, by1 - 60, 0, 5), (0.4, 0.4, 0.4), 50, G_base)

# ---- tray modules (both sides)
for side, sx in (("R", 1), ("L", -1)):
    x0, x1 = sorted((sx * P["tray_x"][0], sx * P["tray_x"][1]))
    add(f"Supply_tray_{side}", box(x0, x1, P["tray_y"][0], P["tray_y"][1], 0, P["tray_h"]),
        COL["tray"], 30, G_trays)
    add(f"Prisoner_bin_{side}", box(x0, x1, P["bin_y"][0], P["bin_y"][1], 0, P["bin_h"]),
        COL["bin"], 30, G_trays)
    add(f"Pick_point_{side}", cyl(P["stone_d"] / 2, P["tray_h"] - 5, P["tray_h"] + 4,
                                  sx * P["pick"][0], P["pick"][1]), COL["white"], 0, G_trays)
    add(f"Connector_arm_{side}", box(min(sx * 115, sx * 255), max(sx * 115, sx * 255), -30, 0, 0, 15),
        COL["base"], 0, G_trays)


# ---- arm geometry in link frames
def l1_shapes():
    za, zb = P["l1_z"]
    zm = (za + zb) / 2
    s = {}
    s["L1_spars"] = Part.makeCompound([xcyl(P["spar_r"], -70, 330, sy * P["spar_gap"] / 2, zm)
                                       for sy in (-1, 1)])
    s["L1_J1_hub"] = cyl(P["l1_housing_r"][0], za, zb)
    s["L1_J2_housing"] = cyl(P["l1_housing_r"][1], za, zb, P["L1"], 0)
    s["L1_tail_block"] = box(-140, -30, -32, 32, za, zb)
    s["M2_J2_motor"] = box(P["m2_x"] - 21, P["m2_x"] + 21, -21, 21, zb, zb + 48)
    s["L1_belt_stage2"] = box(P["inter2_x"], P["L1"], -3, 3, zm + 9, zm + 15)
    return s


def l2_shapes(cup_z):
    za, zb = P["l2_z"]
    zm = (za + zb) / 2
    h = P["head"]
    s = {}
    s["L2_spars"] = Part.makeCompound([xcyl(P["spar_r"], -50, 350, sy * P["spar_gap"] / 2, zm)
                                       for sy in (-1, 1)])
    s["L2_J2_hub"] = cyl(40, za, zb)
    s["Head_body"] = box(P["L2"] - h["w"] / 2, P["L2"] + h["w"] / 2, -h["t"] / 2, h["t"] / 2, *h["z"])
    s["Head_Z_motor"] = cyl(14, h["z"][1], h["z"][1] + 19, P["L2"], 0)
    s["Head_quill"] = cyl(5, cup_z + 8, h["z"][0], P["L2"], 0)
    s["Head_cup"] = cyl(7, cup_z, cup_z + 8, P["L2"], 0)
    return s


def arm_at(t1, t2, cup_z):
    j2 = V(P["L1"] * math.cos(math.radians(t1)), P["L1"] * math.sin(math.radians(t1)), 0)
    out = {k: placed(v, t1) for k, v in l1_shapes().items()}
    out.update({k: placed(v, t1 + t2, j2) for k, v in l2_shapes(cup_z).items()})
    return out


def color_for(name):
    if "spars" in name:
        return COL["spar"]
    if "motor" in name or name.startswith("M2"):
        return COL["motor"]
    if name.startswith("Head"):
        return COL["head"]
    return COL["link"]


# ---------------------------------------------------------------- IK checks
targets = {
    "near-left grid corner": (-gw / 2, P["d"]),
    "near-right grid corner": (gw / 2, P["d"]),
    "far-left grid corner (std)": (-gw / 2, P["d"] + gl),
    "far-right grid corner (std)": (gw / 2, P["d"] + gl),
    "far-right grid corner (env)": (9 * egx, P["d"] + 18 * egy),
    "near-centre row": (0.0, P["d"]),
    "pick R": (P["pick"][0], P["pick"][1]),
    "pick L": (-P["pick"][0], P["pick"][1]),
    "bin R centre": (330.0, 172.0),
    "bin L centre": (-330.0, 172.0),
}
print("=" * 78)
print("GoArm layout checks (C1)")
print(f"r_max = {rmax:.0f} mm, r_min (J2 {P['j2_max']} deg) = {rmin:.0f} mm")
best = None
for sign in (1, -1):
    rows, ok = [], True
    for name, (x, y) in targets.items():
        r = ik(x, y, sign)
        if r is None:
            rows.append((name, x, y, None, None, "UNREACHABLE"))
            ok = False
            continue
        t1, t2 = r
        a1 = j1_from_y(t1)
        flags = []
        if not (P["j1_range"][0] <= a1 <= P["j1_range"][1]):
            flags.append("J1 out of range")
        if abs(t2) > P["j2_max"]:
            flags.append("J2>max")
        if abs(t2) < P["j2_min"]:
            flags.append("J2 near straight")
        ok &= not flags
        rows.append((name, x, y, a1, t2, ",".join(flags) or "ok"))
    print(f"\n-- elbow sign {sign:+d} --")
    for n, x, y, a1, t2, f in rows:
        if a1 is None:
            print(f"  {n:28s} ({x:7.1f},{y:6.1f})  {f}")
        else:
            print(f"  {n:28s} ({x:7.1f},{y:6.1f})  J1 {a1:7.1f}  J2 {t2:7.1f}  {f}")
    if ok and best is None:
        best = sign
print(f"\n=> first sign satisfying all targets: {best} (configured: {P['elbow_sign']:+d})")

# full scan: every intersection of std + envelope grids, tray pick and bin areas
scan = []
for (sx_, sy_) in (P["grid_std"], P["grid_env"]):
    for i in range(19):
        for j in range(19):
            scan.append((-9 * sx_ + i * sx_, P["d"] + j * sy_))
for sgn in (1, -1):
    for x in (P["tray_x"][0], 330.0, P["tray_x"][1]):
        for y in (P["pick"][1], P["bin_y"][0] + 20, 172.0, P["bin_y"][1] - 20):
            scan.append((sgn * x, y))
a1s, a2s, worst_elbow_y, unreach = [], [], -1e9, 0
for (x, y) in scan:
    r = ik(x, y, P["elbow_sign"])
    if r is None:
        unreach += 1
        continue
    t1, t2 = r
    a1s.append(j1_from_y(t1)); a2s.append(t2)
    ey = P["L1"] * math.sin(math.radians(t1))
    worst_elbow_y = max(worst_elbow_y, ey)
elbow_back = min(P["L1"] * math.sin(math.radians(90 - a)) for a in a1s)
print(f"Scan of {len(scan)} targets (elbow {P['elbow_sign']:+d}): unreachable {unreach}; "
      f"J1 {min(a1s):.1f}..{max(a1s):.1f} deg (range {P['j1_range']}); J2 {min(a2s):.1f}..{max(a2s):.1f} deg; "
      f"elbow Y {elbow_back:.0f}..{worst_elbow_y:.0f} mm")

# head vs L1 clearance at max fold (lateral distance from head axis to L1 axis)
lat = P["L2"] * math.sin(math.radians(180 - P["j2_max"]))
half_l1 = max(P["spar_gap"] / 2 + P["spar_r"], 32)
print(f"Head axis lateral offset from L1 at max fold: {lat:.0f} mm; "
      f"L1 half-width {half_l1:.0f} + head half-width {P['head']['t'] / 2:.0f} "
      f"-> clearance {lat - half_l1 - P['head']['t'] / 2:.0f} mm")
z_obst = P["board_th_max"] + P["stone_h_max"]
print(f"Arm underside {P['l1_z'][0]:.0f} mm vs thick board+stone {z_obst:.0f} mm -> margin {P['l1_z'][0] - z_obst:.0f} mm")
print(f"Base front edge Y={by1:.0f} vs envelope board near edge Y={near_edge_env:.0f} -> gap {near_edge_env - by1:.0f} mm")
print(f"Tray inner edge X={P['tray_x'][0]:.0f} vs envelope board half-width {ew / 2:.0f} -> gap {P['tray_x'][0] - ew / 2:.0f} mm")
tail_r = math.hypot(140, 32)
print(f"L1 tail sweep radius {tail_r:.0f} mm (must clear the trays at r>={math.hypot(P['tray_x'][0], 0):.0f} "
      f"and anything on the base above Z={P['l1_z'][0]:.0f})")
print(f"Base footprint {bx1 - bx0:.0f} x {by1 - by0:.0f} mm (A1 limit 240 -> {'split base' if max(bx1 - bx0, by1 - by0) > 240 else 'one piece ok'})")
print(f"Far board edge (env) Y={far_edge_env:.0f}; max tip Y={rmax:.0f}: keep-out enforced in software (Y <= {far_edge_env + 20:.0f})")

# ---------------------------------------------------------------- arm poses
sign = P["elbow_sign"]
cup_on_board = P["board_th"] + P["stone_h"]
t1, t2 = ik(*targets["far-right grid corner (std)"], sign)
for name, shp in arm_at(t1, t2, cup_on_board).items():
    add(name, shp, color_for(name), 0, G_arm)
ghosts = {"pick R": targets["pick R"], "near-left": targets["near-left grid corner"]}
for gname, (x, y) in ghosts.items():
    g1, g2 = ik(x, y, sign)
    cup = P["tray_h"] if gname.startswith("pick") else cup_on_board
    shapes = list(arm_at(g1, g2, cup).values())
    add("Ghost_" + gname.replace(" ", "_"), Part.makeCompound(shapes), COL["link"], 75, G_ghost)
# stow pose: folded, L1 pointing back over the base
st1 = 90.0 - P["stow"][0]
shapes = list(arm_at(st1, sign * P["stow"][1], P["head"]["z"][0] - 20).values())
sx = P["L1"] * math.cos(math.radians(st1)) + P["L2"] * math.cos(math.radians(st1 + sign * P["stow"][1]))
sy = P["L1"] * math.sin(math.radians(st1)) + P["L2"] * math.sin(math.radians(st1 + sign * P["stow"][1]))
ex = P["L1"] * math.cos(math.radians(st1)); ey = P["L1"] * math.sin(math.radians(st1))
print(f"Stow: elbow at ({ex:.0f},{ey:.0f}), head at ({sx:.0f},{sy:.0f})")
add("Ghost_stow", Part.makeCompound(shapes), COL["link"], 75, G_ghost)

# ---------------------------------------------------------------- collisions (pose far corner)
arm_objs = [o for o in G_arm.Group]
static = [doc.getObject(n) for n in ("Base_shell", "J1_housing", "Board_std_19x19",
                                     "Supply_tray_R", "Supply_tray_L", "Prisoner_bin_R", "Prisoner_bin_L")]
print("\nCollision check, pose far-right corner (arm part vs static):")
hits = 0
for a in arm_objs:
    for s in static:
        if a.Name in ("Head_cup", "Head_quill") and s.Name.startswith("Board"):
            continue
        if a.Name == "L1_J1_hub" and s.Name in ("J1_housing",):
            continue
        v = a.Shape.common(s.Shape).Volume
        if v > 1:
            hits += 1
            print(f"  ! {a.Name} x {s.Name}: {v:.0f} mm3")
print("  none" if hits == 0 else f"  {hits} overlaps")

doc.recompute()
os.makedirs(HERE, exist_ok=True)
doc.saveAs(os.path.join(HERE, DOC + ".FCStd"))
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
print("saved", os.path.join(HERE, DOC + ".FCStd"))
