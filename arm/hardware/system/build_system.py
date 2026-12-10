"""Full-system v1 model (item V1 of the system backlog): the whole robot from today's physics numbers.

Run in FreeCAD (GUI for views) or headless:
    Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/system/build_system.py', run_name='__main__')"
    freecadcmd -c "import runpy; runpy.run_path('hardware/system/build_system.py', run_name='__main__')"
GOARM_NO_EXPORT=1 skips saving the .FCStd (tests).

Fidelity: interface level. Real-sized bearings, motors, tubes, belts and pulley pitch circles; printed parts as simple
envelopes. Every height comes from j1_v4.GEO / j2_v4.GEO, belt centres from drivetrain.design(), arm and head from
params.ARM. Part-level detail follows per module (backlog V2 Z head, V3 J2 drive).
Frame: J1 axis = Z, Z = 0 on the table top (base underside), +Y toward the board and the human.
Colours: blue printed, grey steel, silver aluminium, black belts and motors, orange board.
"""
import math
import os
import sys
import importlib

import FreeCAD as App
import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "system")
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis")):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
import cadlib
import params as P
import drivetrain, j1_v4, j2_v4, zhead_v1, l1drive_v1
from cadlib import box, cyl, ring, rounded_rect, hull_belt

G1, G2, A = j1_v4.GEO, j2_v4.GEO, P.ARM
DT = drivetrain.design()
L1, L2 = A["L1"], A["L2"]
BRG = P.BRG["6807"]
NO_EXPORT = os.environ.get("GOARM_NO_EXPORT") == "1"
GUI = App.GuiUp
COL = dict(printed=(0.25, 0.45, 0.85), steel=(0.62, 0.62, 0.66), alu=(0.82, 0.84, 0.88), belt=(0.08, 0.08, 0.08),
           motor=(0.18, 0.18, 0.2), board=(0.86, 0.68, 0.38), tray=(0.55, 0.3, 0.6), bin=(0.7, 0.5, 0.8),
           table=(0.9, 0.9, 0.9), spring=(0.85, 0.75, 0.1), opto=(0.1, 0.6, 0.9), white=(0.97, 0.97, 0.97),
           black=(0.08, 0.08, 0.08), elec=(0.1, 0.5, 0.2))


def pd(n):
    return n * 2.0 / math.pi


def pulley(n, z0, z1, x=0.0, y=0.0, bore=0.0, fl=1.5):
    r = pd(n) / 2 - 0.25
    s = cyl(r, z0, z1, x, y).fuse(cyl(r + 1.5, z0 - fl, z0, x, y)).fuse(cyl(r + 1.5, z1, z1 + fl, x, y))
    return s.cut(cyl(bore / 2, z0 - 5, z1 + 5, x, y)) if bore else s


def belt(xa, ya, na, xb, yb, nb, z0, z1):
    return hull_belt(V(xa, ya, 0), V(xb, yb, 0), pd(na) / 2, pd(nb) / 2, z0, z1, thick=1.2)


def nema(x, y, z_face, length, down=True, w=42.3):
    """NEMA 17 body with its face at z_face; the shaft points down (down=True) or up."""
    z0, z1 = (z_face, z_face + length) if down else (z_face - length, z_face)
    return box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1).fuse(cyl(11.0, z0 - 2, z0, x, y) if down else cyl(11.0, z1, z1 + 2, x, y))


# ================================================================ document and registry
DOC = "System"
if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)
GRP, BODIES = {}, []          # BODIES: (name, shape, moves) moves in {"base", "L1", "L2", "env"}


def add(name, shape, group, col, moves, tr=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    if group not in GRP:
        GRP[group] = doc.addObject("App::DocumentObjectGroup", group)
    GRP[group].addObject(o)
    if GUI:
        o.ViewObject.ShapeColor = col
        o.ViewObject.Transparency = tr
    BODIES.append((name, o, moves))
    return o


# ================================================================ module 1: base, drive deck, J1 v4.2 (fixed + J1 rotor)
BX, BY = (-115.0, 115.0), (-190.0, 50.0)
Zs = dict(shell_top=G1["plate_z"][0], plate_top=G1["plate_z"][1])
ANG_U = math.radians(-110.0)
_, _, _, C1 = DT["J1 stage 1 (motor -> intermediate)"]
_, _, _, C2 = DT["J1 stage 2 (intermediate -> J1 hub)"]
INTER = (C2 * math.cos(ANG_U), C2 * math.sin(ANG_U))
MOT1 = ((C1 + C2) * math.cos(ANG_U), (C1 + C2) * math.sin(ANG_U))
shell = rounded_rect(BX[0], BX[1], BY[0], BY[1], 0, Zs["shell_top"], 8.0)
shell = shell.cut(rounded_rect(BX[0] + 3.2, BX[1] - 3.2, BY[0] + 3.2, BY[1] - 3.2, 4.0, Zs["shell_top"] + 1, 4.8))
add("M1_base_shell", shell, "M1_base", COL["printed"], "base", 60)
plate = rounded_rect(BX[0], BX[1], BY[0], BY[1], Zs["shell_top"], Zs["plate_top"], 8.0).cut(cyl(29.5, 0, 200))
add("M1_drive_deck_plate", plate, "M1_base", COL["printed"], "base", 30)
# the real J1 deck above the plate (lugs, posts, knobs, rods, housing top) from the J1 CAD export (review j1cad G1)
ENV_J1 = os.path.join(ROOT, "hardware", "1_base", "j1_fixed_envelope.brep")
assert os.path.exists(ENV_J1), "run hardware/1_base/build_parts.py first (it writes j1_fixed_envelope.brep)"
import hashlib  # noqa: E402
_rep = open(os.path.join(ROOT, "hardware", "1_base", "check_report.txt")).read()
_sha = hashlib.sha256(open(ENV_J1, "rb").read()).hexdigest()
assert "j1_fixed_envelope.brep sha256 " + _sha in _rep, "j1_fixed_envelope.brep is not the one of the committed J1 build: rebuild J1 (j1cad2 H8)"
_env = Part.Shape()
_env.read(ENV_J1)
_ebb = _env.BoundBox                                                    # frame check: the envelope's plate = this plate outline
ENV_FRAME_OK = abs(_ebb.XMin - BX[0]) < 0.01 and abs(_ebb.XMax - BX[1]) < 0.01 and abs(_ebb.YMin - BY[0]) < 0.01 and abs(_ebb.YMax - BY[1]) < 0.01
add("M1_J1_CAD_envelope", _env, "M1_base", COL["printed"], "base", 30)
# the real module-2 parts under and around L1 (duct, Q02, J2 switch) from the module-2 CAD export (m2pre L19): L1 frame
ENV_L1 = os.path.join(ROOT, "hardware", "2_elbow", "l1_under_envelope.brep")
assert "l1_under_envelope.brep sha256 " + hashlib.sha256(open(ENV_L1, "rb").read()).hexdigest() in \
    open(os.path.join(ROOT, "hardware", "2_elbow", "check_report.txt")).read(), "l1_under_envelope.brep is not the committed module-2 build's"
L1_ENV = Part.Shape()
L1_ENV.read(ENV_L1)
add("M1_J1_housing", ring(29.0, BRG.D / 2 - 0.6, G1["housing_z"][0], G1["housing_z"][1]).fuse(
    ring(45.0, 29.0, Zs["plate_top"], Zs["plate_top"] + 5.0)), "M1_base", COL["printed"], "base")
for nm, z in (("lower", G1["lo_brg_z"]), ("upper", G1["up_brg_z"])):
    add(f"M1_6807_{nm}", ring(BRG.D / 2, BRG.d / 2, z[0], z[1]), "M1_base", COL["steel"], "base")
add("M1_motor_J1", nema(*MOT1, 33.0, 48.0), "M1_base", COL["motor"], "base")
add("M1_20T_J1", pulley(20, 18.0, 25.0, *MOT1), "M1_base", COL["steel"], "base")
add("M1_90T_30T_intermediate", pulley(90, 18.0, 25.0, *INTER).fuse(pulley(30, G1["band_z"][0], G1["band_z"][1], *INTER)),
    "M1_base", COL["printed"], "base")
add("M1_belt_240", belt(*MOT1, 20, *INTER, 90, 18.5, 24.5), "M1_base", COL["belt"], "base")
add("M1_belt_310_GT2-9", belt(*INTER, 30, 0, 0, 120, G1["band_z"][0] + 0.5, G1["band_z"][1] - 0.5), "M1_base", COL["belt"], "base")
add("M1_controller_RP2350_TMC2209", box(20, 90, -170, -120, 4, 24), "M1_base", COL["elec"], "base")
add("M1_pump_valve", box(-95, -40, -175, -130, 4, 40), "M1_base", COL["motor"], "base")
add("M1_ballast", box(-100, 100, 0, 40, 4, 20), "M1_base", COL["steel"], "base")

# J1 rotor group (turns with L1): printed rotor (pulley, bands, collar), tube, pusher, springs, plate, nut
rot = pulley(120, G1["band_z"][0], G1["band_z"][1]).fuse(cyl(G1["rotor_band_od"] / 2, G1["pulley_z"][0], G1["rotor_z"][1]))
rot = rot.fuse(cyl(G1["hub_od"] / 2, G1["band_z"][1], G1["lo_brg_z"][0])).cut(cyl(params_bore := P.cad("bond_25") / 2, 0, 300))
ROTOR1 = [("J1_rotor_printed", rot, COL["printed"]),
          ("J1_tube_Al25", ring(G1["tube_od"] / 2, G1["tube_od"] / 2 - G1["tube_t"], *G1["tube_z"]), COL["alu"]),
          ("J1_pusher", ring(G1["pusher_r"][1], G1["pusher_r"][0], G1["pusher_foot"][0], G1["pusher_body"][1]), COL["printed"]),
          ("J1_spring_plate", ring(G1["pusher_r"][1], 18.0, *G1["spring_plate"]), COL["printed"]),
          ("J1_nut_M34", ring(22.0, 17.0, *G1["nut_z"]), COL["printed"])]
for k in range(j1_v4.N_SP):
    a = 2 * math.pi * k / j1_v4.N_SP
    ROTOR1.append((f"J1_spring_{k}", ring(3.5, 3.1, G1["pocket_floor"], G1["pocket_ceiling"],
                                          G1["spring_r"] * math.cos(a), G1["spring_r"] * math.sin(a)), COL["spring"]))

# ================================================================ module 2: L1 + J2 drive, from analysis/l1drive_v1.GEO (V3, S2-5..S2-7)
# The 30T/72T intermediate is glued on a rotating Ø8 g6 shaft in two 608s that straddle both belts (lower 608 in a boss on
# the sled, upper 608 in a bridge on two legs). Sled and M2 slide each on an MGN9C (100 mm stock rails); each is pulled
# toward the tail by a screw (head outside a wall, tension spring between head and wall) into a captive square nut.
GL = l1drive_v1.GEO
MG = P.MGN9C
TS = P.TENS_SPRING
Z_SP1, SP1_Y = GL["spar_z"], P.L1_SPAR["y"]   # L1 spars (Al 20 x 1.5, m2pre L15): centre Z (under the sled), y
R_SP1, T_SP1 = P.L1_SPAR["d"] / 2, P.L1_SPAR["t"]
SOCK = 30.0                                    # spar sockets in Q02 (blind)
X_TAIL, WALL_T = l1drive_v1.X_TAIL, l1drive_v1.WALL_T
q01_top = G2["band"][0] - 2.0 - 1.5            # Q01 top under the J2 stage-2 belt (j2_v4 "belt over Q01")
X_I2, X_M2 = GL["X_I2"], GL["X_M2"]
TRAVEL = l1drive_v1.TRAVEL
FL = l1drive_v1.FL
z_st1 = GL["st1_z"]
z_sled = GL["sled_z"]
x_rail, x_sled = GL["rail_x"], GL["sled_x"]
X_CAR = l1drive_v1.X_CAR
x_m2rail = GL["m2rail_x"]
MRY = l1drive_v1.M2_RAIL_Y
SW = l1drive_v1.SLED_HALF_W

q01 = ring(42.0, G1["tube_od"] / 2, G1["q01_bottom"], q01_top)
q01 = q01.fuse(rounded_rect(X_TAIL, -30.0, -38, 38, *GL["tailp_z"], 6.0))                    # tail plate (MGN9 rail base)
q01 = q01.fuse(box(X_TAIL, X_TAIL + WALL_T, -38, 38, *GL["wall_z"]))                        # tail end wall (stage-2 jack)
for sy in (-1, 1):
    q01 = q01.cut(Part.makeCylinder(P.cad(P.L1_SPAR["fit"]) / 2, 400, V(X_TAIL - 1, sy * SP1_Y, Z_SP1), V(1, 0, 0)))
q01 = q01.cut(Part.makeCylinder(2.2, 10, V(X_TAIL - 1, 0, GL["j2_axis_z"]), V(1, 0, 0)))     # M4 clearance

nw4, nt4 = l1drive_v1.NUT["M4"]
nw3, nt3 = l1drive_v1.NUT["M3"]
sled = box(*x_sled, -SW, SW, *z_sled)
sled = sled.fuse(cyl(GL["boss_r"], *GL["boss_z"], X_I2, 0))                                  # lower 608 housing
for sy in (-1, 1):                                                                            # bridge legs
    sled = sled.fuse(box(*GL["leg_x"], *sorted((sy * GL["leg_y"][0], sy * GL["leg_y"][1])), z_sled[1] - 0.01, GL["bridge_z"][1]))
sled = sled.fuse(box(*GL["leg_x"], -GL["leg_y"][1], GL["leg_y"][1], *GL["bridge_z"]))       # bridge (upper 608 housing)
bx0, bx1, bz0, bz1 = GL["j2_boss"]
sled = sled.fuse(box(bx0, bx1, -8, 8, z_sled[1] - 0.01, bz1))                                # stage-2 nut boss
sled = sled.fuse(box(*GL["st1wall_x"], -8, 8, z_sled[1] - 0.01, GL["st1wall_z"][1]))         # stage-1 wall
for z_b in (GL["lo608_z"], GL["up608_z"]):                                                   # 608 seats (sand-to-fit, glued)
    sled = sled.cut(cyl(P.BRG["608"].D / 2, *z_b, X_I2, 0))
sled = sled.cut(cyl(5.5, z_sled[0] - 1, GL["bridge_z"][1] + 1, X_I2, 0))                     # rotating-pin clearance
sled = sled.cut(box(bx0 + (bx1 - bx0 - nt4) / 2, bx0 + (bx1 - bx0 + nt4) / 2,
                    -nw4 / 2, nw4 / 2, GL["j2_axis_z"] - nw4 / 2, bz1 + 1))                  # M4 square-nut slot (from the top)
sled = sled.cut(Part.makeCylinder(2.2, bx1 - bx0 + 2, V(bx0 - 1, 0, GL["j2_axis_z"]), V(1, 0, 0)))
sled = sled.cut(Part.makeCylinder(1.7, 20, V(GL["st1wall_x"][0] - 1, 0, GL["j1_axis_z"]), V(1, 0, 0)))

m2_x0, m2_x1 = GL["m2_x"]
mw2 = 21.15
m2brk = box(m2_x0, m2_x1, MRY - 10.0, mw2 + 2, *GL["m2plate_z"])                            # base plate on the M2 carriage
for y0_, y1_ in ((-mw2 - 4.0, -mw2 + 2.0), (mw2 - 2.0, mw2 + 2.0)):                         # rear legs, outside the 202 belt
    m2brk = m2brk.fuse(box(m2_x0, m2_x0 + 8, y0_, y1_, GL["m2plate_z"][1] - 0.01, GL["m2face_z"][1]))
m2brk = m2brk.fuse(box(m2_x0, m2_x1, -mw2 - 4.0, mw2 + 2, *GL["m2face_z"]).cut(cyl(13.0, 0, 400, X_M2, 0)))
jx0, jx1, jz0, jz1 = GL["j1_boss"]
m2brk = m2brk.fuse(box(jx0, jx1, -7, 7, GL["m2plate_z"][1] - 0.01, jz1))                    # stage-1 nut boss
m2brk = m2brk.cut(box(jx0 + (jx1 - jx0 - nt3) / 2, jx0 + (jx1 - jx0 + nt3) / 2, -nw3 / 2, nw3 / 2, GL["j1_axis_z"] - nw3 / 2, jz1 + 1))
m2brk = m2brk.cut(Part.makeCylinder(1.7, jx1 - jx0 + 2, V(jx0 - 1, 0, GL["j1_axis_z"]), V(1, 0, 0)))
m2brk = m2brk.cut(cyl(13.0, GL["m2plate_z"][0] - 1, GL["m2plate_z"][1] + 1, X_M2, 0))

jack = []
for nm, zc, x_wall, Lw, sz in (("st2_sled", GL["j2_axis_z"], X_TAIL, 15.7, "M4"), ("st1_M2", GL["j1_axis_z"], GL["st1wall_x"][0], 19.4, "M3")):
    d_s = l1drive_v1.SCREW_D[sz]
    w_od, w_t = l1drive_v1.WASHER[sz]
    x_w = x_wall - Lw - w_t                                       # washer outer face = screw head seat
    x_end = (bx1 - 1.0) if nm.startswith("st2") else (jx1 - 1.0)
    jack.append((f"J2_jack_screw_{nm}", Part.makeCylinder(d_s / 2, x_end - x_w, V(x_w, 0, zc), V(1, 0, 0))
                 .fuse(Part.makeCylinder(d_s * 0.9, 3, V(x_w - 3, 0, zc), V(1, 0, 0))), COL["steel"]))
    jack.append((f"J2_washer_{nm}", Part.makeCylinder(w_od / 2, w_t, V(x_w, 0, zc), V(1, 0, 0))
                 .cut(Part.makeCylinder(d_s / 2 + 0.2, w_t + 2, V(x_w - 1, 0, zc), V(1, 0, 0))), COL["steel"]))
    jack.append((f"J2_tension_spring_{nm}", Part.makeCylinder(TS.De / 2, Lw, V(x_wall - Lw, 0, zc), V(1, 0, 0))
                 .cut(Part.makeCylinder(TS.De / 2 - TS.d, Lw + 2, V(x_wall - Lw - 1, 0, zc), V(1, 0, 0))), COL["spring"]))
L1_PARTS = [("Q01_L1_hub_tail", q01.removeSplitter(), COL["printed"]),
            ("Q02_J2_floor_block", rounded_rect(L1 - 64, L1 + 64, -64, 42, min(G2["tube"][0] - 4, Z_SP1 - R_SP1 - 2.5), G2["floor_top"], 10.0)
             .cut(cyl(G1["tube_od"] / 2, 0, 300, L1, 0)).fuse(cyl(j2_v4.IN["boss_od"] / 2, *G2["boss"], L1, 0))
             .cut(Part.makeCompound([Part.makeCylinder(P.cad(P.L1_SPAR["fit"]) / 2, SOCK + 1 + 35, V(L1 - 46 - 35, sy * SP1_Y, Z_SP1), V(1, 0, 0))
                                     for sy in (-1, 1)])), COL["printed"]),
            ("J2_tube_Al25", ring(G1["tube_od"] / 2, G1["tube_od"] / 2 - G1["tube_t"], *G2["tube"], L1, 0), COL["alu"]),
            ("J2_inner_sleeve", ring(G1["rotor_band_od"] / 2, P.cad("bond_25") / 2, G2["lo_brg"][0], G2["up_brg"][1], L1, 0), COL["printed"]),
            ("L1_MGN9_rail_sled", box(*x_rail, -MG.rail_w / 2, MG.rail_w / 2, *GL["rail_z"]), COL["steel"]),
            ("L1_MGN9C_carriage_sled", box(*GL["car_x"], -MG.W / 2, MG.W / 2, GL["rail_z"][0] + 1.5, z_sled[0]), COL["steel"]),
            ("J2_sled", sled.removeSplitter(), COL["printed"]),
            ("L1_MGN9_rail_M2", box(*x_m2rail, MRY - MG.rail_w / 2, MRY + MG.rail_w / 2, z_sled[1], z_sled[1] + MG.rail_h), COL["steel"]),
            ("L1_MGN9C_carriage_M2", box(X_M2 - MG.L / 2, X_M2 + MG.L / 2, MRY - MG.W / 2, MRY + MG.W / 2, GL["m2car_z"][0] + 1.5, GL["m2car_z"][1]), COL["steel"]),
            ("M2_bracket", m2brk.removeSplitter(), COL["printed"]),
            ("M2_motor_J2", nema(X_M2, 0, GL["m2face_z"][1], 38.0), COL["motor"]),
            ("M2_20T", pulley(20, *z_st1, X_M2, 0), COL["steel"]),
            ("J2_608_lower", ring(P.BRG["608"].D / 2, P.BRG["608"].d / 2, *GL["lo608_z"], X_I2, 0), COL["steel"]),
            ("J2_608_upper", ring(P.BRG["608"].D / 2, P.BRG["608"].d / 2, *GL["up608_z"], X_I2, 0), COL["steel"]),
            ("J2_shaft_8x40", cyl(4.0, *GL["axle_z"], X_I2, 0), COL["steel"]),
            ("J2_72T_30T_intermediate", pulley(30, *G2["band"], X_I2, 0).fuse(pulley(72, *z_st1, X_I2, 0))
             .fuse(cyl(7.0, G2["band"][1], z_st1[0], X_I2, 0)).cut(cyl(4.0, 0, 400, X_I2, 0)), COL["printed"]),
            ("J2_belt_202", belt(X_M2, 0, 20, X_I2, 0, 72, z_st1[0] + 0.3, z_st1[1] - 0.3), COL["belt"]),
            ("J2_belt_900_GT2-10", belt(X_I2, 0, 30, L1, 0, 100, G2["band"][0] + 0.5, G2["band"][1] - 0.5), COL["belt"])] + jack
ST = j2_v4.STOP
pw, ph, pt = ST["pad"]
pb, ptk = ST["post"]
hwr = ST["root_half_w"]
xc = ST["xc"]
z_top_p = ST["contact_z"] + ph / 2 + 3.0
for nm, th, sg, y_col in (("hi", A["j2_stop"], 1.0, ST["y_col"][0]), ("lo", A["j2_stop_lo"], -1.0, ST["y_col"][1])):
    ys = lambda a, b: sorted((sg * a, sg * b))
    pad = box(xc - pw / 2, xc + pw / 2, *ys(hwr, hwr + pt), ST["contact_z"] - ph / 2, ST["contact_z"] + ph / 2)
    post = box(xc - pb / 2, xc + pb / 2, *ys(y_col, y_col + ptk), G2["floor_top"], z_top_p)                 # column
    if y_col > hwr + pt + 0.01:
        post = post.fuse(box(xc - pb / 2, xc + pb / 2, *ys(hwr + pt - 0.01, y_col + 0.01), ST["finger_z0"], z_top_p))  # finger
    for n_, sh_, c_ in ((f"J2_stop_post_{nm}", post.removeSplitter(), COL["printed"]), (f"J2_stop_pad_{nm}", pad, COL["black"])):
        sh_.rotate(V(0, 0, 0), V(0, 0, 1), th)
        sh_.translate(V(L1, 0, 0))
        L1_PARTS.append((n_, sh_, c_))
for sy in (-1, 1):
    x_end = L1 - 45 + SOCK - 0.5
    tb = Part.makeCylinder(R_SP1, x_end - X_TAIL, V(X_TAIL, sy * SP1_Y, Z_SP1), V(1, 0, 0))
    L1_PARTS.append((f"L1_spar_{'L' if sy < 0 else 'R'}", tb.cut(Part.makeCylinder(R_SP1 - T_SP1, 600, V(X_TAIL - 1, sy * SP1_Y, Z_SP1), V(1, 0, 0))), COL["alu"]))
for nm, z in (("lower", G2["lo_brg"]), ("upper", G2["up_brg"])):
    L1_PARTS.append((f"J2_6807_{nm}", ring(BRG.D / 2, BRG.d / 2, *z, L1, 0), COL["steel"]))

# ================================================================ module 3: J2 rotor + L2 (L2 frame: origin on J2, x along L2)
r2o = BRG.D / 2 + 4.0
# L2 root (one print with the rotor and the 100T): a socket body on top of the upper flange holds both L2 spars
# (j2_v4: "L2 spars in rotor sockets above the upper flange"); its bottom face is the flange top, so it never meets the belt.
SOCK2 = 30.0                                     # blind spar sockets, Al 16 x 1 bonded (socket_16)
z_root = (G2["flange_hi"][1], G2["spar2"][1] + j2_v4.IN["spar_wall"])          # 3 mm walls under and over the sockets (S2-11)
x_sock = (math.sqrt((BRG.D / 2 + 3.0) ** 2 - (A["spar2_y"] - 8.0) ** 2), 0.0)   # socket floor >= 3 mm outside the 6807 seat
x_sock = (x_sock[0], x_sock[0] + SOCK2)
hw2 = j2_v4.STOP["root_half_w"]                  # side faces = J2 stop faces (S2-10)
root = rounded_rect(0.0, x_sock[1], -hw2, hw2, *z_root, 6.0)
rotor = pulley(100, *G2["band"]).fuse(ring(r2o, BRG.D / 2 - 0.6, G2["rotor_bottom"], G2["rotor_top"])).fuse(root)
for sy in (-1, 1):                               # sockets cut after the fuse, so the ring does not refill them
    rotor = rotor.cut(Part.makeCylinder(P.cad("socket_16") / 2, SOCK2 + 1, V(x_sock[0], sy * A["spar2_y"], sum(G2["spar2"]) / 2), V(1, 0, 0)))
L2_PARTS = [("J2_rotor_100T_L2_root", rotor.cut(cyl(BRG.D / 2 - 0.6, 0, 400)).removeSplitter(), COL["printed"]),
            ("J2_cap_springs", ring(r2o + 2, 20.0, G2["pusher_foot"][0], G2["cap_top"]), COL["printed"])]
for sy in (-1, 1):
    zc = sum(G2["spar2"]) / 2
    x_end = zhead_v1.GEO["block_x"][0] + zhead_v1.SOCKET - 0.5               # bottomed 0.5 short in the head-block socket
    tb = Part.makeCylinder(8.0, x_end - x_sock[0] - 0.5, V(x_sock[0] + 0.5, sy * A["spar2_y"], zc), V(1, 0, 0))
    L2_PARTS.append((f"L2_spar_{'L' if sy < 0 else 'R'}", tb.cut(Part.makeCylinder(7.0, L2, V(19, sy * A["spar2_y"], zc), V(1, 0, 0))), COL["alu"]))

# ================================================================ module 4: Z head (L2 frame), from analysis/zhead_v1.GEO (V2)
GZ = zhead_v1.GEO
RL = P.MGN7H
qx = A["cup_axis_x"]
HOVER = 10.0                                     # mm: cup tip above a stone top while travelling (display + ghost poses)
C0 = zhead_v1.STONE_TOP + HOVER + A["cup_drop"]   # carriage bottom in the display pose
tip = C0 - A["cup_drop"]
hw = zhead_v1.PLATE_HALF_W
BY_ = zhead_v1.BELT_Y
xs0, xs1 = GZ["plate_face_x"], GZ["carriage_top_x"]
mw = zhead_v1.MOTOR["w"] / 2
frame = rounded_rect(GZ["block_x"][0], GZ["plate_x"][1], -hw, hw, *GZ["block_z"], 6.0)
frame = frame.fuse(box(*GZ["plate_x"], *GZ["plate_y"], *GZ["plate_z"]))
frame = frame.fuse(box(GZ["plate_x"][0] - 8.0, GZ["plate_x"][0] + 0.01, BY_ - 8, BY_ + 8, GZ["plate_z"][0], GZ["plate_z"][0] + 4.0))  # pull-screw ledge
for sy in (-1, 1):                                # bumper ledges beside the rail, under the carriage end face (S2-4)
    y_a, y_b = sorted((sy * GZ["bumper_y"][0], sy * GZ["bumper_y"][1]))
    frame = frame.fuse(box(xs0 - 0.01, xs0 + 4.5, y_a, y_b, GZ["rail_z"][0] - zhead_v1.LEDGE, GZ["rail_z"][0]))
frame = frame.cut(box(GZ["plate_x"][0] - 1, GZ["motor_face_x"], BY_ - mw - 0.3, BY_ + mw + 0.3, GZ["motor_z"][0] - 0.3, GZ["motor_z"][1] + 0.3))
frame = frame.cut(Part.makeCylinder(11.5, 20, V(GZ["plate_x"][0] - 1, BY_, GZ["pulley_z"]), V(1, 0, 0)))      # motor boss Ø22 + shaft
for y_h, z_h in GZ["holes"]:
    frame = frame.cut(Part.makeCylinder(1.7, 20, V(GZ["plate_x"][0] - 1, y_h, z_h), V(1, 0, 0)))
frame = frame.cut(box(GZ["plate_x"][0] - 1, xs0 + 1, BY_ - 1.7, BY_ + 1.7, GZ["idler_slot"][0] - 1.7, GZ["idler_slot"][1] + 1.7))  # idler slot
for sy in (-1, 1):                                # spar sockets (blind, from the J2 side)
    frame = frame.cut(Part.makeCylinder(8.1, zhead_v1.SOCKET, V(GZ["block_x"][0] - 0.01, sy * A["spar2_y"], sum(G2["spar2"]) / 2), V(1, 0, 0)))
y0b = GZ["inner_strand_y"]
sg_b = 1.0 if y0b > 0 else -1.0
slider = box(xs1, qx + 6, -RL.W / 2, RL.W / 2, C0, C0 + zhead_v1.SLIDER_H)
slider = slider.fuse(box(GZ["belt_x"][0], xs1 + 0.01, y0b - 2.0, y0b + 2.0, C0 + zhead_v1.CLAMP[0], C0 + zhead_v1.CLAMP[1]))
slider = slider.fuse(box(xs1, xs1 + 6, *sorted((sg_b * (RL.W / 2 - 0.01), y0b + sg_b * 2.0)), C0 + zhead_v1.CLAMP[0], C0 + zhead_v1.CLAMP[1]))
ST = GZ["stack"]                                  # cup stack under the slider (D62), heights relative to C0
ci_, cw_ = ST["cage_in"] / 2, zhead_v1.CAGE_WALL
cb_ = ST["cage_back"]
cage = box(qx - cb_ - cw_, qx + ST["front_x"][1], -ci_ - cw_, ci_ + cw_, C0 + ST["floor"][0], C0 + 0.01).cut(
    box(qx - cb_, qx + ST["front_x"][0], -ci_, ci_, C0 + ST["floor"][1], C0 + 1)).cut(
    box(qx - 5.25, qx + ci_ + 1, -5.25, 5.25, C0 + ST["floor"][0] - 1, C0 + 1))
slider = slider.fuse(cage).cut(cyl(zhead_v1.HOSE_HOLE / 2, C0 - 1, C0 + 50, qx, 0))
rp = GZ["pd"] / 2


def xpulley(x0, x1, z, r_fl, hub=0.0):
    """Flanged toothed pulley along x: flange 1 | teeth | flange 1 | hub (pitch-radius teeth)."""
    xt = x1 - hub
    sh = Part.makeCylinder(r_fl, 1.0, V(x0, BY_, z), V(1, 0, 0))
    sh = sh.fuse(Part.makeCylinder(rp, xt - x0 - 2.0, V(x0 + 1.0, BY_, z), V(1, 0, 0)))
    sh = sh.fuse(Part.makeCylinder(r_fl, 1.0, V(xt - 1.0, BY_, z), V(1, 0, 0)))
    if hub:
        sh = sh.fuse(Part.makeCylinder(r_fl, hub, V(xt, BY_, z), V(1, 0, 0)))
    return sh


iz = GZ["idler_z"]
belt_s = Part.makeCompound([box(*GZ["belt_x"], y - 0.6, y + 0.6, iz, GZ["pulley_z"]) for y in GZ["strand_y"]] +
                           [Part.makeCylinder(rp + 1.2, zhead_v1.BELT_W, V(GZ["belt_x"][0], BY_, z), V(1, 0, 0))
                            .cut(Part.makeCylinder(rp, zhead_v1.BELT_W + 1, V(GZ["belt_x"][0] - 0.5, BY_, z), V(1, 0, 0)))
                            .common(box(GZ["belt_x"][0] - 1, GZ["belt_x"][1] + 1, -50, 100, *(sorted((z, z + sg * 20)))))
                            for z, sg in ((GZ["pulley_z"], 1), (iz, -1))])
pads = Part.makeCompound([box(xs0 + 0.5, xs0 + 4.5, *sorted((sy * GZ["bumper_y"][0], sy * GZ["bumper_y"][1])),
                              GZ["rail_z"][0], GZ["rail_z"][0] + zhead_v1.BUMPER) for sy in (-1, 1)])
heads = Part.makeCompound([Part.makeCylinder(zhead_v1.M3_HEAD_R, 3.0, V(xs0, y_h, z_h), V(1, 0, 0)) for y_h, z_h in GZ["holes"]])
L2_PARTS += [("Z_head_frame", frame.removeSplitter(), COL["printed"]),
             ("Z_MGN7_rail", box(xs0, xs0 + RL.rail_h, -RL.rail_w / 2, RL.rail_w / 2, *GZ["rail_z"]), COL["steel"]),
             ("Z_MGN7H_carriage", box(xs0 + 1.5, xs1, -RL.W / 2, RL.W / 2, C0, C0 + RL.L), COL["steel"]),
             ("Z_bumper_pads", pads, COL["black"]),
             ("Z_slider_belt_clamp", slider, COL["printed"]),
             ("Z_spring_plunger_M10", cyl(P.ZBUFFER.rod_d / 2, C0 + ST["plunger_bot"], C0 + ST["plunger_top"], qx, 0)
              .fuse(cyl(P.ZBUFFER.thread / 2, C0 + ST["thread_bot"], C0 + ST["thread_top"], qx, 0)), COL["steel"]),
             ("Z_push_in_fitting", cyl(P.ZFITTING.body_d / 2, C0 + ST["collar"][1], C0 + ST["fit_top"], qx, 0), COL["steel"]),
             ("Z_touchdown_opto", box(qx + ST["opto_pcb_x"] - P.ZOPTO.arm_h, qx + ST["opto_pcb_x"] + P.ZOPTO.pcb_t, -7.0, 7.0,
                                      C0 + ST["beam"] - 3, C0 + ST["beam"] - 3 + P.ZOPTO.pcb_L), COL["opto"]),
             ("Z_vacuum_cup", cyl(P.ZCUP.d / 2, tip, C0 + ST["plunger_bot"], qx, 0), COL["black"]),
             ("Z_NEMA17_pancake", box(*GZ["motor_x"], BY_ - mw, BY_ + mw, *GZ["motor_z"])
              .fuse(Part.makeCylinder(2.5, GZ["pulley_x"][1] - 1.0 - GZ["motor_face_x"], V(GZ["motor_face_x"], BY_, GZ["pulley_z"]), V(1, 0, 0))), COL["motor"]),
             ("Z_motor_screws_M3", heads, COL["steel"]),
             ("Z_20T_pulley", xpulley(*GZ["pulley_x"], GZ["pulley_z"], zhead_v1.PULLEY.flange_od / 2, zhead_v1.PULLEY.hub_L), COL["steel"]),
             ("Z_20T_idler", xpulley(*GZ["idler_x"], iz, zhead_v1.IDLER.flange_od / 2), COL["steel"]),
             ("Z_idler_bolt_M3", Part.makeCylinder(1.5, GZ["idler_x"][1] + 2.0 - (GZ["plate_x"][0] - 6.0), V(GZ["plate_x"][0] - 6.0, BY_, iz), V(1, 0, 0))
              .fuse(Part.makeCylinder(2.75, 2.0, V(GZ["idler_x"][1] + 0.3, BY_, iz), V(1, 0, 0))), COL["steel"]),
             ("Z_idler_sled", box(GZ["plate_x"][0] - 6.0, GZ["plate_x"][0] - 0.2, BY_ - 8, BY_ + 8, iz - 6, iz + 6), COL["printed"]),
             ("Z_tension_screw_M3", cyl(1.5, GZ["plate_z"][0] - 2.0, iz - 2.0, GZ["plate_x"][0] - 3.0, BY_)
              .fuse(cyl(2.75, GZ["plate_z"][0] - 3.0, GZ["plate_z"][0], GZ["plate_x"][0] - 3.0, BY_)), COL["steel"]),
             ("Z_belt_GT2-6_open", belt_s, COL["belt"])]

# ================================================================ environment (world)
LY = P.LAYOUT
BXb, BY0, BY1, BT = LY["board"][1], LY["board"][2], LY["board"][3], LY["board"][4]   # the reference 19x19 board (D44)
ENV = [("ENV_table", box(-650, 650, -260, 760, -25, 0), COL["table"], 70),
       ("ENV_board_19x19", box(-BXb, BXb, BY0, BY1, 0, BT), COL["board"], 20),
       ]
for k, (i, j) in enumerate([(3, 3), (15, 15), (3, 15), (15, 3), (9, 9), (10, 9), (9, 10), (8, 8), (16, 10), (2, 9)]):
    ENV.append((f"ENV_stone_{i}_{j}", cyl(11.0, BT, BT + LY["stone_h"], LY["grid0"][0] + LY["pitch"][0] * i, LY["grid0"][1] + LY["pitch"][1] * j), COL["white"] if k % 2 else COL["black"], 0))
PICK = LY["pick"]
for sx, side in ((1, "R"), (-1, "L")):
    x0, x1 = sorted((sx * LY["tray"][0], sx * LY["tray"][1]))
    b0, b1 = sorted((sx * LY["bin"][0], sx * LY["bin"][1]))
    ENV += [(f"ENV_tray_{side}", box(x0, x1, LY["tray"][2], LY["tray"][3], 0, LY["tray"][4]), COL["tray"], 20),
            (f"ENV_bin_{side}", box(b0, b1, LY["bin"][2], LY["bin"][3], 0, LY["bin"][4]), COL["bin"], 20),
            (f"ENV_clamp_{side}", box(sx * 100 - 15, sx * 100 + 15, -205, -175, -25, 30), COL["steel"], 0)]
for n, s, c, tr in ENV:
    add(n, s, "Environment", c, "env", tr)


# ================================================================ poses
def ik(x, y):
    """Elbow sign +1 (D26). t1 from +X, t2 relative to L1 (degrees)."""
    c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    t2 = math.acos(max(-1.0, min(1.0, c2)))
    t1 = math.atan2(y, x) - math.atan2(L2 * math.sin(t2), L1 + L2 * math.cos(t2))
    return math.degrees(t1), math.degrees(t2)


def place(s, t1, t2=None):
    s = s.copy()
    if t2 is not None:
        s.rotate(V(0, 0, 0), V(0, 0, 1), t2)
        s.translate(V(L1, 0, 0))
    s.rotate(V(0, 0, 0), V(0, 0, 1), t1)
    return s


T1, T2 = ik(-40.0, 330.0)                                 # display pose: cup over the board, slightly left of centre
for n, s, c in ROTOR1:
    add(n, place(s, T1), "J1_rotor", c, "L1")
for n, s, c in L1_PARTS:
    add(n, place(s, T1), "M2_L1_J2", c, "L1")
for n, s, c in L2_PARTS:
    add(n, place(s, T1, T2), "M3_M4_L2_Z_head", c, "L2")

# ghosts: the far board corner and the right tray pick
arm_l1 = [s for _, s, _ in ROTOR1 + L1_PARTS]
arm_l2 = [s for _, s, _ in L2_PARTS]
for tag, (x, y) in (("far_corner", P.grid_points()[18]), ("right_pick", PICK), ("near_row", (0.0, LY["grid0"][1]))):
    t1, t2 = ik(x, y)
    o = doc.addObject("Part::Feature", f"Ghost_{tag}")
    o.Shape = Part.makeCompound([place(s, t1) for s in arm_l1] + [place(s, t1, t2) for s in arm_l2])
    if "Ghosts" not in GRP:
        GRP["Ghosts"] = doc.addObject("App::DocumentObjectGroup", "Ghosts")
    GRP["Ghosts"].addObject(o)
    if GUI:
        o.ViewObject.ShapeColor = (0.6, 0.6, 0.6)
        o.ViewObject.Transparency = 85

# ================================================================ checks (concept level: they can fail)
results = []


def check(cid, ok, msg):
    results.append((cid, ok, msg))
    print(f"[{'OK' if ok else 'FAIL'}] {cid}: {msg}")


def min_dist(a, b):
    return a.distToShape(b)[0]


# 1 moving vs fixed bodies at the three ghost poses + display pose (≥ clear_margin)
fixed = [(n, o.Shape) for n, o, mv in BODIES if mv == "base" or (mv == "env" and not n.startswith("ENV_stone"))]
worst = (1e9, "")
for tag, (x, y) in (("display", (-40.0, 330.0)), ("far_corner", P.grid_points()[18]), ("right_pick", PICK), ("near_row", (0.0, LY["grid0"][1]))):
    t1, t2 = ik(x, y)
    l2 = Part.makeCompound([place(s, t1, t2) for s in arm_l2])
    l1_out = Part.makeCompound([place(s, t1) for n, s, _ in L1_PARTS])        # L1 outside the J1 rotor stack
    for nm, sh in (("L2+head", l2), ("L1", l1_out)):
        for fn, fs in fixed:
            d = min_dist(sh, fs)
            if d < worst[0]:
                worst = (d, f"{nm} vs {fn} at {tag}")
check("J1 envelope frame", ENV_FRAME_OK, f"J1 CAD envelope bbox x {_ebb.XMin:.1f}…{_ebb.XMax:.1f}, y {_ebb.YMin:.1f}…{_ebb.YMax:.1f} "
      f"= plate {BX} × {BY} (hash matches the J1 check report)")
check("arm vs base/env", worst[0] >= A["clear_margin"], f"min clearance {worst[0]:.1f} mm ({worst[1]}), limit {A['clear_margin']}")

# 2 cup reach: the cup tip covers stone top on the board and on the tray within the stroke
tip_lo, tip_hi = zhead_v1.GEO["tip"]
need = (BT + 9.0, 60 + 9.0)
check("Z stroke", tip_lo <= min(need) - 3 and tip_hi >= max(need) + 15,
      f"cup tip {tip_lo:.0f}…{tip_hi:.0f} vs stone tops {need} (+15 lift)")

# 3 J2 stage-2 belt over Q01 (j2_v4 interface)
check("belt over Q01", G2["band"][0] - q01_top >= 1.5, f"{G2['band'][0] - q01_top:.1f} mm")

# 4 L2 spars above the L1 parts at J2 (rotating vs stationary)
check("L2 over J2 floor", G2["spar2"][0] - 4 - G2["floor_top"] >= A["clear_margin"], f"{G2['spar2'][0] - 4 - G2['floor_top']:.1f} mm")

# 5 print size: printed envelopes fit 240 x 240 x 240
big = []
for n, o, mv in BODIES:
    if n.startswith(("M1_base_shell", "M1_drive_deck", "J1_rotor", "Q0", "J2_rotor", "Z_head", "J2_cap", "Z_slider", "J2_sled", "M2_bracket")):
        bb = o.Shape.BoundBox
        dims = sorted((bb.XLength, bb.YLength, bb.ZLength))
        if dims[2] > 240 or dims[1] > 240:
            big.append(f"{n} {dims[2]:.0f}x{dims[1]:.0f}")
check("print size", not big, ", ".join(big) or "all printed envelopes ≤ 240 mm")

# 6 Z stroke sweep: moving head parts vs the fixed head parts and the L2 spars at both stroke ends (in the L2 frame)
MOVING_Z = ("Z_MGN7H_carriage", "Z_slider_belt_clamp", "Z_spring_plunger_M10", "Z_push_in_fitting",
            "Z_touchdown_opto", "Z_vacuum_cup")
assert all(any(n == m for m, _, _ in L2_PARTS) for n in MOVING_Z), "MOVING_Z names a part that is not built"
FIXED_Z = [(n, sh) for n, sh, _ in L2_PARTS if n in ("Z_head_frame", "Z_NEMA17_pancake", "Z_20T_pulley", "Z_20T_idler",
                                                    "Z_bumper_pads", "Z_motor_screws_M3", "Z_idler_bolt_M3", "Z_belt_GT2-6_open")
           or n.startswith("L2_spar")]
worst_z = (1e9, "")
for c_end in GZ["C0"]:
    for n, sh, _ in L2_PARTS:
        if n not in MOVING_Z:
            continue
        m = sh.copy()
        m.translate(V(0, 0, c_end - C0))
        for fn, fs in FIXED_Z:
            if fn == "Z_bumper_pads" and c_end == GZ["C0"][0]:
                continue                                  # carriage + slider rest on the bumper at the bottom (intended stop)
            if fn == "Z_belt_GT2-6_open" and n == "Z_slider_belt_clamp":
                continue                                  # the clamp holds the belt (it moves with it; the belt path is drawn at one pose)
            d = min_dist(m, fs)
            if d < worst_z[0]:
                worst_z = (d, f"{n} vs {fn} at C0 {c_end:.0f}")
car_lo = [sh for n, sh, _ in L2_PARTS if n == "Z_MGN7H_carriage"][0].copy()
car_lo.translate(V(0, 0, GZ["C0"][0] - C0))
pad_gap = min_dist(car_lo, [sh for n, sh, _ in L2_PARTS if n == "Z_bumper_pads"][0])
ledge_gap = min_dist([sh for n, sh, _ in L2_PARTS if n == "Z_bumper_pads"][0], frame)
check("bumper load path", pad_gap <= 0.05 and ledge_gap <= 0.05,
      f"carriage end face on the pads at the stroke bottom {pad_gap:.2f} mm, pads on the frame ledges {ledge_gap:.2f} mm (≤ 0.05)")
check("Z stroke sweep", worst_z[0] >= 1.0, f"min {worst_z[0]:.1f} mm ({worst_z[1]}), limit 1.0")

# 7 J2 drive on L1 (S2-8: measured on the built shapes, not on the constants that made them)
LP = {n: sh for n, sh, _ in L1_PARTS}


def bb(n):
    return LP[n].BoundBox


def on_rail(car, rail, travel):
    c, r = bb(car), bb(rail)
    return min(c.XMin - travel - r.XMin, r.XMax - (c.XMax + travel))


m_rail = min(on_rail("L1_MGN9C_carriage_sled", "L1_MGN9_rail_sled", TRAVEL), on_rail("L1_MGN9C_carriage_M2", "L1_MGN9_rail_M2", l1drive_v1.TRAVEL_M2))
check("carriages on rails", m_rail >= 0.0, f"{m_rail:.1f} mm to the nearest rail end at full travel (shapes)")
belt_bb = bb("J2_belt_900_GT2-10")
pitch = (belt_bb.ZMin + belt_bb.ZMax) / 2 - bb("L1_MGN9C_carriage_sled").ZMax
check("stage-2 pitch height", pitch <= 25.0, f"belt band {pitch:.1f} mm above the sled carriage face (shapes; j2_v4 sec. 4: ≤ 25)")
room = min_dist(LP["J2_sled"], LP["Q01_L1_hub_tail"])
check("sled travel room", room >= TRAVEL, f"sled to Q01 (tail wall) {room:.1f} mm (shapes), travel {TRAVEL}")
# load-path contacts (E18: touching, gap <= 0.05) and every other pair clear by >= 1 mm
CONTACT = [("L1_MGN9_rail_sled", "Q01_L1_hub_tail"), ("L1_MGN9C_carriage_sled", "J2_sled"), ("L1_MGN9_rail_M2", "J2_sled"),
           ("L1_MGN9C_carriage_M2", "M2_bracket"), ("M2_motor_J2", "M2_bracket"), ("J2_608_lower", "J2_sled"),
           ("J2_608_upper", "J2_sled"), ("J2_shaft_8x40", "J2_608_lower"), ("J2_shaft_8x40", "J2_608_upper"),
           ("J2_shaft_8x40", "J2_72T_30T_intermediate"), ("J2_tension_spring_st2_sled", "Q01_L1_hub_tail"),
           ("J2_tension_spring_st1_M2", "J2_sled"), ("J2_jack_screw_st2_sled", "J2_washer_st2_sled"),
           ("J2_washer_st2_sled", "J2_tension_spring_st2_sled"), ("J2_jack_screw_st1_M2", "J2_washer_st1_M2"),
           ("J2_washer_st1_M2", "J2_tension_spring_st1_M2"), ("J2_stop_post_hi", "Q02_J2_floor_block"),
           ("J2_stop_post_lo", "Q02_J2_floor_block"), ("J2_stop_pad_hi", "J2_stop_post_hi"), ("J2_stop_pad_lo", "J2_stop_post_lo")]
INTENDED = set(map(frozenset, CONTACT)) | set(map(frozenset, [
    ("L1_MGN9C_carriage_sled", "L1_MGN9_rail_sled"), ("L1_MGN9C_carriage_M2", "L1_MGN9_rail_M2"),
    ("J2_belt_202", "M2_20T"), ("J2_belt_202", "J2_72T_30T_intermediate"), ("J2_belt_900_GT2-10", "J2_72T_30T_intermediate"),
    ("J2_jack_screw_st2_sled", "J2_sled"), ("J2_jack_screw_st2_sled", "Q01_L1_hub_tail"),      # through holes, nut in the boss
    ("J2_jack_screw_st1_M2", "J2_sled"), ("J2_jack_screw_st1_M2", "M2_bracket"),
    ("J2_jack_screw_st2_sled", "J2_tension_spring_st2_sled"), ("J2_jack_screw_st1_M2", "J2_tension_spring_st1_M2"),   # washer between
    ("M2_20T", "M2_motor_J2"), ("J2_inner_sleeve", "J2_tube_Al25"), ("J2_tube_Al25", "Q02_J2_floor_block"),
    ("J2_inner_sleeve", "Q02_J2_floor_block"), ("J2_6807_lower", "J2_inner_sleeve"), ("J2_6807_upper", "J2_inner_sleeve"),
    ("L1_spar_L", "Q01_L1_hub_tail"), ("L1_spar_R", "Q01_L1_hub_tail"), ("L1_spar_L", "Q02_J2_floor_block"),
    ("L1_spar_R", "Q02_J2_floor_block"), ("J2_6807_lower", "Q02_J2_floor_block"), ("J2_belt_900_GT2-10", "J2_6807_lower")]))
gaps = [(min_dist(LP[a], LP[b_]), a, b_) for a, b_ in CONTACT]
worst_c = max(gaps)
check("L1 drive load paths", worst_c[0] <= 0.05, f"{len(CONTACT)} contacts, worst gap {worst_c[0]:.2f} mm ({worst_c[1]} / {worst_c[2]}), ≤ 0.05")
names = list(LP)
worst_d = (1e9, "")
for ia, a in enumerate(names):
    for b_ in names[ia + 1:]:
        if frozenset((a, b_)) in INTENDED:
            continue
        ba, bb_ = App.BoundBox(LP[a].BoundBox), LP[b_].BoundBox
        ba.enlarge(1.5)
        if not ba.intersect(bb_):
            continue
        d = min_dist(LP[a], LP[b_])
        if d < worst_d[0]:
            worst_d = (d, f"{a} vs {b_}")
check("L1 drive clearances", worst_d[0] >= 1.0, f"all {len(names)} L1 parts pairwise (intended contacts excepted): min {worst_d[0]:.1f} mm ({worst_d[1]}), limit 1.0")

# 8 spar seating (S2-9): at all 8 spar ends, the bonded length = host material in a 1.5 mm shell just outside the socket
# bore, over that end's half of the spar, divided by the shell section; plus zero interference volume
L1P = {n: sh for n, sh, _ in L1_PARTS}
L2P = {n: sh for n, sh, _ in L2_PARTS}
BOND_MIN = 20.0                                  # mm bonded length per spar end, 1.25 x the 16 mm tube (system rule)
r_b = {"L1": P.cad(P.L1_SPAR["fit"]) / 2 + 0.05, "L2": P.cad("socket_16") / 2 + 0.05}
SHELL = 1.5
seat = []
for spar, ends, parts_ in (("L1_spar_L", ("Q01_L1_hub_tail", "Q02_J2_floor_block"), L1P), ("L1_spar_R", ("Q01_L1_hub_tail", "Q02_J2_floor_block"), L1P),
                           ("L2_spar_L", ("J2_rotor_100T_L2_root", "Z_head_frame"), L2P), ("L2_spar_R", ("J2_rotor_100T_L2_root", "Z_head_frame"), L2P)):
    sp_ = parts_[spar]
    b = sp_.BoundBox
    yc, zc = (b.YMin + b.YMax) / 2, (b.ZMin + b.ZMax) / 2
    xm = (b.XMin + b.XMax) / 2
    for host, (x0, x1) in zip(ends, ((b.XMin, xm), (xm, b.XMax))):
        rb_ = r_b[spar[:2]]
        shell = Part.makeCylinder(rb_ + SHELL, x1 - x0, V(x0, yc, zc), V(1, 0, 0)).cut(
            Part.makeCylinder(rb_, x1 - x0 + 2, V(x0 - 1, yc, zc), V(1, 0, 0)))
        bonded = parts_[host].common(shell).Volume / (math.pi * ((rb_ + SHELL) ** 2 - rb_ ** 2))
        vol = sp_.common(parts_[host]).Volume
        seat.append((bonded, vol, f"{spar}→{host.split('_')[0]}"))
w_seat = min(seat)
check("spars seated", all(bd >= BOND_MIN and v < 1.0 for bd, v, _ in seat),
      f"8 ends, bonded length min {w_seat[0]:.1f} mm ({w_seat[2]}), limit {BOND_MIN}; max interference "
      f"{max(v for _, v, _ in seat):.1f} mm³; " + ", ".join(f"{t} {bd:.0f}" for bd, _, t in seat))
gap_root = z_root[0] - (G2["band"][1] + 0.5)
check("L2 root over the J2 belt", gap_root >= 1.0, f"root bottom Z {z_root[0]:.1f} = upper flange top, belt top {G2['band'][1] - 0.5:.1f}: {gap_root:.1f} mm")

# 9 V4 J2 self-collision: L2 + head (moving) vs the L1 parts over the J2 range up to the hard stop + 1 deg (pad squeeze,
# j2_v4 sec. 5); beyond that a post stops L2, so no pose exists there. Intended contacts excluded: the 6807 rings and the
# stage-2 belt (it wraps the 100T). Parts of the joint itself (Q02, sleeve, tube) are running gaps: limit RUN_GAP_J2.
RUN_GAP_J2 = 1.0
JOINT_L1 = ("Q02_J2_floor_block", "J2_inner_sleeve", "J2_tube_Al25")
l1_far = Part.makeCompound([sh for n, sh, _ in L1_PARTS if not n.startswith(("J2_6807", "J2_belt_900", "J2_stop_") + JOINT_L1)])
l1_jnt = Part.makeCompound([sh for n, sh, _ in L1_PARTS if n.startswith(JOINT_L1)])
l2_all = Part.makeCompound([sh for _, sh, _ in L2_PARTS])
t2_lo, t2_hi = A["j2_stop_lo"] - 1.0, A["j2_stop"] + 1.0
w_far, w_jnt = (1e9, 0.0), (1e9, 0.0)
n9 = int(math.ceil((t2_hi - t2_lo) / 4.0))
for k in range(n9 + 1):
    t2 = t2_lo + (t2_hi - t2_lo) * k / n9
    m = l2_all.copy()
    m.rotate(V(0, 0, 0), V(0, 0, 1), t2)
    m.translate(V(L1, 0, 0))
    w_far = min(w_far, (min_dist(m, l1_far), t2))
    w_jnt = min(w_jnt, (min_dist(m, l1_jnt), t2))
check("J2 self-collision sweep", w_far[0] >= A["clear_margin"] and w_jnt[0] >= RUN_GAP_J2,
      f"J2 {t2_lo:.0f}…{t2_hi:.0f}° ({n9 + 1} poses): L2+head vs L1 min {w_far[0]:.1f} mm at {w_far[1]:.0f}° (limit "
      f"{A['clear_margin']}), vs the J2 floor/sleeve {w_jnt[0]:.1f} mm (running gap, limit {RUN_GAP_J2})")

# 9b J2 stops (S2-10): a root side face meets each pad at its stop (gap <= 0.05) and L2 stays clear of posts and pads inside the range
stops_c = Part.makeCompound([sh for n, sh, _ in L1_PARTS if n.startswith("J2_stop_")])


def l2_at(t2):
    m = l2_all.copy()
    m.rotate(V(0, 0, 0), V(0, 0, 1), t2)
    m.translate(V(L1, 0, 0))
    return m


g_hi = min_dist(l2_at(A["j2_stop"]), [sh for n, sh, _ in L1_PARTS if n == "J2_stop_pad_hi"][0])
g_lo = min_dist(l2_at(A["j2_stop_lo"]), [sh for n, sh, _ in L1_PARTS if n == "J2_stop_pad_lo"][0])
inside = min(min_dist(l2_at(t), stops_c) for t in [A["j2_stop_lo"] + 1.0 + k * (A["j2_stop"] - A["j2_stop_lo"] - 2.0) / 30 for k in range(31)])
check("J2 stops", g_hi <= 0.05 and g_lo <= 0.05 and inside >= 0.5,
      f"root face on pad at {A['j2_stop']:.0f}° {g_hi:.2f} mm and {A['j2_stop_lo']:.0f}° {g_lo:.2f} mm (≤ 0.05); 1° inside the stops "
      f"L2 clears posts and pads by {inside:.1f} mm (≥ 0.5)")

# 10 V4 workspace sweep: the whole arm vs base + environment over a J1 x J2 grid. J1 is measured from +Y, clockwise
# (lesson E31); every angle below goes through P.l1_polar (review m2release M2). The interference grid covers the hard stops
# plus the stop overtravel (pads compressed, j1_v4 'stop_overtravel'). Z: hover pose; planner rule (D57): with the cup over
# the base footprint (+ KEEP_OUT) Z runs at the top of the stroke.
import json as _json
KEEP_OUT = 15.0
z_up = GZ["C0"][1] - C0
fixed_c = [(n, sh) for n, sh in fixed]
# the same overtravel as the module-1 rotor sweep: max(pad deflection, stall overtravel) (review m2fix X4)
OT1 = _json.load(open(os.path.join(ROOT, "hardware", "1_base", "parts.json")))["geom"]["stop_overtravel_deg"]
J1_LO, J1_HI = P.J1["stop_deg"][0] - OT1, P.J1["stop_deg"][1] + OT1
J2_GRID = (A["j2_stop_lo"], 60.0, 110.0, 140.0, A["j2_stop"])


def arm_at(j1, t2, lift=True):
    t1 = P.l1_polar(j1)
    a1, a2 = math.radians(t1), math.radians(t1 + t2)
    cx, cy = L1 * math.cos(a1) + qx * math.cos(a2), L1 * math.sin(a1) + qx * math.sin(a2)
    over_base = BX[0] - KEEP_OUT <= cx <= BX[1] + KEEP_OUT and BY[0] - KEEP_OUT <= cy <= BY[1] + KEEP_OUT
    l2s = []
    for n_, s_, _ in L2_PARTS:
        if lift and over_base and n_ in MOVING_Z:
            s_ = s_.copy()
            s_.translate(V(0, 0, z_up))
        l2s.append(place(s_, t1, t2))
    return Part.makeCompound([place(s_, t1) for _, s_, _ in L1_PARTS] + [place(L1_ENV, t1)] + l2s), over_base


worst10, n_up = (1e9, ""), 0
n_j1 = int(math.ceil((J1_HI - J1_LO) / 15.0))
J1_GRID = [J1_LO + k * (J1_HI - J1_LO) / n_j1 for k in range(n_j1 + 1)]
for j1 in J1_GRID:
    for t2 in J2_GRID:
        arm, ob = arm_at(j1, t2)
        n_up += ob
        for fn, fs in fixed_c:
            bb = App.BoundBox(fs.BoundBox)
            bb.enlarge(A["clear_margin"] + 30.0)
            if not arm.BoundBox.intersect(bb):
                continue
            d = min_dist(arm, fs)
            if d < worst10[0]:
                worst10 = (d, f"{fn} at J1 {j1:.1f}°, J2 {t2:.0f}°", j1, t2)
# local refinement around the worst grid node (S2-15): J1 ±7.5° in 2.5° steps, J2 ±9° in 3° steps (within the stops)
if len(worst10) > 2:
    t1c, t2c = worst10[2], worst10[3]
    for dt1 in (-7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5):
        for dt2 in (-9.0, -6.0, -3.0, 0.0, 3.0, 6.0, 9.0):
            j1, t2 = t1c + dt1, min(A["j2_stop"], max(A["j2_stop_lo"], t2c + dt2))
            if not J1_LO <= j1 <= J1_HI:
                continue
            arm, _ = arm_at(j1, t2)
            for fn, fs in fixed_c:
                d = min_dist(arm, fs)
                if d < worst10[0]:
                    worst10 = (d, f"{fn} at J1 {j1:.1f}°, J2 {t2:.0f}° (refined)", j1, t2)

# ---- back reach (review m2pre L29, m2release M2). Exact and cheap: the furthest point behind J1 of a rotated body is a
# vertex of its XY convex hull, so each link is reduced once to its hull (tessellated at 0.3 mm) and turned analytically.
def _hull(pts):
    pts = sorted(set((round(p.x, 3), round(p.y, 3)) for p in pts))
    if len(pts) < 3:
        return pts
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p_ in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p_) <= 0:
            lo.pop()
        lo.append(p_)
    for p_ in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p_) <= 0:
            up.pop()
        up.append(p_)
    return lo[:-1] + up[:-1]


def _pts(shapes):
    out = []
    for sh in shapes:
        out += sh.tessellate(0.3)[0] if sh.Faces else [v.Point for v in sh.Vertexes]
    return out


H1 = _hull(_pts([s_ for _, s_, _ in L1_PARTS] + [L1_ENV]))
H2 = _hull(_pts([s_ for _, s_, _ in L2_PARTS]))


def y_min(j1, t2):
    t1 = math.radians(P.l1_polar(j1))
    c1, s1 = math.cos(t1), math.sin(t1)
    c12, s12 = math.cos(t1 + math.radians(t2)), math.sin(t1 + math.radians(t2))
    y1 = min(s1 * x + c1 * y for x, y in H1)
    y2 = min(L1 * s1 + s12 * x + c12 * y for x, y in H2)
    return min(y1, y2)


ya, _ = arm_at(100.0, 70.0, lift=False)
check("back-reach hull model = the CAD", abs(y_min(100.0, 70.0) - ya.BoundBox.YMin) <= 0.5,
      f"hull {y_min(100.0, 70.0):.1f} vs CAD bounding box {ya.BoundBox.YMin:.1f} mm at J1 100°, J2 70° (≤ 0.5; E18)")

def ik_j(x, y):
    t1, t2 = ik(x, y)
    return ((90.0 - t1 + 180.0) % 360.0) - 180.0, t2


# commanded poses: every board point, both tray picks, both bin drop points, the park pose, and the J2 homing sweep at the
# J1 home switch (Z homes up first, then J1 runs to its switch at the -50 end, then J2 to its switch: docs/design/60_firmware.md)
BIN_C = LY["bin_drop"]
J1_HOME = -45.0                                     # J1 home reference (module 1 check report [3]: ~ -44.5)
CMD = {f"board ({k // 19},{k % 19})": ik_j(x_, y_) for k, (x_, y_) in enumerate(P.grid_points())}
for sx_, side in ((1, "right"), (-1, "left")):
    CMD[f"tray pick {side}"] = ik_j(sx_ * PICK[0], PICK[1])
    CMD[f"bin drop {side}"] = ik_j(sx_ * BIN_C[0], BIN_C[1])
CMD["park"] = P.J1["stow"]
out_soft = [k for k, (a_, b_) in CMD.items() if not (P.J1["soft_deg"][0] <= a_ <= P.J1["soft_deg"][1] and A["j2_soft_lo"] <= b_ <= A["j2_soft"])]
check("commanded poses inside the soft limits", not out_soft, f"{len(CMD)} poses (J2 {A['j2_soft_lo']:.0f}..{A['j2_soft']:.0f}); outside: {out_soft[:4] or 'none'}")
for k in range(16):                                  # homing runs J2 to the hard stops (review 2026-12-08: checked apart)
    t2_ = A["j2_stop_lo"] + k * (A["j2_stop"] - A["j2_stop_lo"]) / 15
    CMD[f"J2 homing at J1 {J1_HOME:.0f}°, J2 {t2_:.0f}°"] = (J1_HOME, t2_)
yc = {k: y_min(*v) for k, v in CMD.items()}
k_c = min(yc, key=yc.get)
BACK_FREE = 400.0      # mm behind the J1 axis = 210 mm behind the base back edge (y -190): docs/design/12 placement rule, manual
                       # (m2release M2: the commanded poses reach 366; was 450 from the mirrored J1 sweep)
WALL = BACK_FREE - A["clear_margin"]                # the firmware's virtual back wall, mm behind J1
check("free space behind the robot (commanded poses)", -yc[k_c] <= WALL,
      f"furthest reach behind J1 {-yc[k_c]:.0f} mm at {k_c} (J1 {CMD[k_c][0]:.1f}°, J2 {CMD[k_c][1]:.1f}°) + {A['clear_margin']} margin "
      f"vs the placement rule {BACK_FREE:.0f} mm")
# J1 homing with J2 unknown: the allowed set is {J2 >= f(J1)}. If f never falls as J1 grows, a pose inside the wall stays
# inside while J1 runs down to its switch at any (unknown, constant) J2: the firmware wall holds during homing.
def f_j2(j1_):
    ok_ = [t2_ for t2_ in [A["j2_stop_lo"] + 0.5 * k for k in range(int((A["j2_stop"] - A["j2_stop_lo"]) / 0.5) + 1)] if y_min(j1_, t2_) >= -WALL]
    return min(ok_) if ok_ else None
# up to the hard stop + overtravel (review m2fix X5): the arm can be left there by hand; "fold it before switching on"
F1 = [(j1_, f_j2(j1_)) for j1_ in [J1_HOME + k for k in range(int(J1_HI - J1_HOME) + 1)] + [J1_HI]]
fall = [(F1[k][0], F1[k][1], F1[k + 1][1]) for k in range(len(F1) - 1)
        if F1[k][1] is None or F1[k + 1][1] is None or F1[k + 1][1] < F1[k][1]]
check("J1 homing stays inside the back wall", not fall,
      f"J2 min f(J1) never falls on a 1° grid from the switch ({J1_HOME:.0f}°) to the hard stop + overtravel {J1_HI:.1f}° "
      f"(f = {F1[0][1]:.1f}° … {F1[-1][1]:.1f}°); falls: {fall[:3] or 'none'}")
y_fold = min(y_min(j1_, A["j2_stop"]) for j1_ in [J1_LO + k * (J1_HI - J1_LO) / 120 for k in range(121)])
check("folded arm inside the back wall at any J1", -y_fold <= WALL,
      f"elbow on its J2 stop ({A['j2_stop']:.0f}°), J1 {J1_LO:.1f}…{J1_HI:.1f}°: {-y_fold:.0f} mm behind J1 vs the wall {WALL:.0f} "
      f"(manual: fold the arm before switching on)")
# hard-stop box (arm pushed by hand, or a lost-step crash): information for the manual, not the placement rule
box_y = min((y_min(j1_, t2_), j1_, t2_) for j1_ in [J1_LO + k * (J1_HI - J1_LO) / 60 for k in range(61)]
            for t2_ in [A["j2_stop_lo"] + k * (A["j2_stop"] - A["j2_stop_lo"]) / 30 for k in range(31)])
log_box = f"{-box_y[0]:.0f} mm behind J1 at J1 {box_y[1]:.1f}°, J2 {box_y[2]:.0f}° (on the pads)"
# firmware back wall: per J1 (5° steps over the soft range), the smallest J2 that keeps the arm within WALL behind J1
WALL_TAB = []
for j1_ in [P.J1["soft_deg"][0] + 5.0 * k for k in range(int((P.J1["soft_deg"][1] - P.J1["soft_deg"][0]) / 5) + 1)]:
    ok_t2 = [t2_ for t2_ in [A["j2_stop_lo"] + 0.5 * k for k in range(int((A["j2_stop"] - A["j2_stop_lo"]) / 0.5) + 1)]
             if y_min(j1_, t2_) >= -WALL]
    WALL_TAB.append((j1_, min(ok_t2) if ok_t2 else None))
bad_tab = [(k, v) for k, v in CMD.items() if v[1] < next(t for j, t in WALL_TAB if j >= v[0] - 1e-9 or j == WALL_TAB[-1][0]) - 1e-9
           if next(t for j, t in WALL_TAB if j >= v[0] - 1e-9 or j == WALL_TAB[-1][0]) is not None]
check("firmware back-wall table covers every commanded pose", not bad_tab and all(t is not None for _, t in WALL_TAB),
      f"J2 min per J1 (5° steps, next step up used): {sum(1 for _, t in WALL_TAB if t > A['j2_stop_lo'])} of {len(WALL_TAB)} "
      f"J1 steps restrict J2; violations: {bad_tab[:3] or 'none'}")
with open(os.path.join(HERE, "back_wall.json"), "w") as f:
    _json.dump(dict(wall_mm=WALL, back_free_mm=BACK_FREE, base_back_mm=-BY[0], commanded_max_mm=round(-yc[k_c], 1), commanded_worst=k_c,
                    hard_stop_box_mm=round(-box_y[0], 1), hard_stop_box_pose=[round(box_y[1], 1), round(box_y[2], 1)],
                    j2_min_by_j1=[[j, t] for j, t in WALL_TAB]), f, indent=1)
check("workspace sweep", worst10[0] >= A["clear_margin"],
      f"min {worst10[0]:.1f} mm ({worst10[1]}), limit {A['clear_margin']}; J1 {J1_LO:.1f}…{J1_HI:.1f}° (stops ± {OT1:.1f}° overtravel), "
      f"{n_up} poses with the cup over the base ran Z up (D57); incl. the module-2 CAD under L1 (lowest Z {L1_ENV.BoundBox.ZMin:.1f})")
results.append(("info: reach behind J1 on the hard stops (arm moved by hand)", True, log_box))

doc.recompute()
ok_all = all(r[1] for r in results)
with open(os.path.join(HERE, "check_report.txt"), "w") as f:
    f.write("GoArm system v1 (interface fidelity) - concept checks\n")
    f.write(f"display pose t1 {T1:.1f} deg, t2 {T2:.1f} deg\n")
    for cid, ok, msg in results:
        f.write(f"[{'OK' if ok else 'FAIL'}] {cid}: {msg}\n")
    f.write("RESULT: ALL CHECKS PASS\n" if ok_all else "RESULT: FAIL\n")
if not NO_EXPORT:
    doc.saveAs(os.path.join(HERE, DOC + ".FCStd"))
if GUI:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
print("RESULT: ALL CHECKS PASS" if ok_all else "RESULT: FAIL")
