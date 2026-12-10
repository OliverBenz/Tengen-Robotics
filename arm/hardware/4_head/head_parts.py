"""Module 4 parts: front Z head ("carriage-utility mechanism"), CAD v1 (analysis/zhead_v1.py, D46, D62), with the module-3
L2 spars. Geometry only: build() draws every printed part, bought part and tool into the FreeCAD document "Head".
head_checks.py checks the document; build_parts.py runs both and exports.

What is drawn: head frame H01 (plate, L2 spar block, motor pocket, idler slot, rail inserts), slider + cage H02, belt
clamp plate H03, idler sled H04, fin collar H05, rail end stop H06, cage front plate H07; vendor bodies (rail, carriage,
pancake, pulley, idler, belt, spring plunger + nuts, fitting, cup, opto, bumper pads); the L2 spars (module 3, cut length
from both sockets) and the H08 glue stand (tool).

Layout of this file: inputs and shared positions; helpers; one function per printed part (returns its shape); add_*()
functions for groups of parts; build(), which files everything in the document in a fixed order; hardware(), the
shopping list rows (screw lengths by rule, D63).

Frame: L2 frame of analysis/zhead_v1: x along L2 from the J2 axis, y across, Z above the table. The slider is drawn at
the bottom of its stroke (carriage bottom C0 = GEO["C0"][0], on the bumper pads). Every dimension from zhead_v1.GEO,
j2_v4.GEO or params (single source, E4).
"""
import json
import math
import os
import sys

import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "4_head")
for _p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import params as P  # noqa: E402
import zhead_v1  # noqa: E402
import zhead_v1 as Z  # noqa: E402
from cadlib import box, cyl, ring, rounded_rect, teardrop_tool  # noqa: E402
from partsdoc import PartsDoc  # noqa: E402

DOC = "Head"
GZ, ST = zhead_v1.GEO, zhead_v1.GEO["stack"]
A = P.ARM
RL, BUF, FIT, CUP, OPTO = P.MGN7H, P.ZBUFFER, P.ZFITTING, P.ZCUP, P.ZOPTO
QX = A["cup_axis_x"]                          # plunger axis (y = 0)
C0 = GZ["C0"][0]                              # carriage bottom, slider at the bottom of the stroke
BY = Z.BELT_Y
PX0, PX1 = GZ["plate_x"]                      # plate back / rail face
XS1 = GZ["carriage_top_x"]                    # carriage top = slider mounting face
ZC_SP = sum(GZ["spar_z"]) / 2                 # L2 spar axis height
Y_SP = A["spar2_y"]
CI, CB, CW = ST["cage_in"] / 2, ST["cage_back"], Z.CAGE_WALL
FX0, FX1 = ST["front_x"]
SIDE_W = 6.5                                  # cage side walls: thick enough for the front-plate M3 inserts (physics counts 2.5)
SL_Y = CI + SIDE_W                            # slider / cage half width
BLOCK_HW, BLOCK_R = Y_SP + P.cad("socket_16") / 2 + 1.5 + 4.5, 4.0   # spar block: full glue shell inside the corner fillets
SL_X1 = QX + FX0                              # slider front face = cage front edge (the front plate sits on it)
INS2_D, INS2_DEPTH = P.cad("insert_m2"), P.INSERT["M2"].L + 1.0
INS3_D, INS3_DEPTH = P.cad("insert_m3"), P.INSERT["M3"].L + 1.0
M2C, M3C, M5C, TAP5 = P.cad("m2"), P.cad("m3"), P.cad("m5"), P.cad("tap_m5")
CB2 = 4.4                                     # M2 socket-head counterbore (head Ø3.8)
HEAD2, HEAD3, HEAD5 = (3.8, 2.0), (5.5, 3.0), (8.5, 5.0)   # ISO 4762 head Ø / height
CAR_ZC = C0 + RL.L / 2                        # carriage hole pattern centre
RAIL_E = (A["rail_L"] - RL.pitch * math.floor((A["rail_L"] - 2 * RL.E) / RL.pitch)) / 2
RAIL_HOLES = [GZ["rail_z"][0] + RAIL_E + RL.pitch * k for k in range(int(round((A["rail_L"] - 2 * RAIL_E) / RL.pitch)) + 1)]
Y_BACK = GZ["inner_strand_y"] + 0.65          # inner strand: back face (toward +y, the slider arm)
Y_TIPS = GZ["inner_strand_y"] - 0.75          # inner strand: tooth tips (toward the clamp plate)
SLED_T = 10.0                                 # idler sled thickness (x): the M5 bolt cuts its own thread in it
SLED = (PX0 - 0.2 - SLED_T, PX0 - 0.2)
LEDGE_X = (SLED[0] - 1.0, PX0 + 0.01)
PULL_Y = BY + 6.5                             # pull screw beside the idler bolt
STOP_Z = (GZ["rail_z"][0] - 8.0, GZ["rail_z"][0])   # rail end stop H06 under the rail end; pads on its top
STOP_Y = 15.0
CLAMP_SCREW_X = GZ["belt_x"][1] + 2.5         # clamp screws in front of the belt (they must not pierce it)
CLAMP_SCREW_Z = (C0 + Z.CLAMP[0] + 3.0, C0 + Z.CLAMP[1] - 3.0)
MOTOR_HEAD_X = PX1 + HEAD3[1]                 # motor screw heads on the rail face
ARM_X0 = MOTOR_HEAD_X + 1.0                   # the slider arm stays in front of the motor screw heads (top of stroke)

BLUE, GREEN, GREY, ALU, ORANGE, BLACK = ((0.25, 0.4, 0.65), (0.3, 0.65, 0.35), (0.72, 0.72, 0.75), (0.85, 0.87, 0.9),
                                         (0.95, 0.55, 0.15), (0.15, 0.15, 0.15))
mw = Z.MOTOR["w"] / 2
STOP_HOLES = [(sy * (STOP_Y - 4.0), sum(STOP_Z) / 2) for sy in (-1, 1)]
cz0, cz1 = C0 + Z.CLAMP[0], C0 + Z.CLAMP[1]
ztop = C0 + Z.SLIDER_H
Y_UP = BY + Z.PULLEY.flange_od / 2 + 0.5                             # above the clamp: clear of the pulley flange
FOOT_Y1 = Y_BACK + INS3_DEPTH + 0.5
HEAD_Y = min(y_h for y_h, _ in GZ["holes"] if y_h > BY) - HEAD3[0] / 2 - 1.0     # behind ARM_X0 the foot stays below the motor heads
fz0, fz1 = C0 + ST["floor"][0], C0 + ST["floor"][1]
FP_SCREWS = [(1.0, C0 - 5.0), (-1.0, fz0 + 5.0)]                       # front-plate M3: top on +y, bottom on -y (side walls)
FP_Y = CI + SIDE_W / 2
CAR_SCREWS = [(sy * RL.B / 2, CAR_ZC + sz * RL.C / 2) for sy in (-1, 1) for sz in (-1, 1)]
CAR_CLAMP = 6.0                                                                          # slider material under the head
iz = GZ["idler_z"]
col0, col1 = C0 + ST["collar"][0], C0 + ST["collar"][1]
FIN_X0 = BUF.nut_af / math.sqrt(3) + 0.5                             # the blade stays in front of the upper nut's corner
OPTO_Z0 = C0 + ST["beam"] - OPTO.arm_t / 2                          # PCB bottom = fork bottom (fork at the PCB's lower end)
OPTO_HOLE_Z = OPTO_Z0 + OPTO.pcb_L - OPTO.hole_x
X_PCB = QX + ST["opto_pcb_x"]
rp = GZ["pd"] / 2
PULL_L = 20.0
BEAM = box(X_PCB - OPTO.beam - 0.25, X_PCB - OPTO.beam + 0.25, -OPTO.slot / 2, OPTO.slot / 2, C0 + ST["beam"] - 0.25, C0 + ST["beam"] + 0.25)
MOVING = ["V_MGN7H_carriage", "H02_slider_cage", "H03_belt_clamp_plate", "H05_fin_collar", "H07_cage_front_plate",
          "V_plunger_rod", "V_plunger_body_M10", "V_nut_M10x1_upper", "V_nut_M10x1_lower", "V_fitting_PC6_M5", "V_cup_bellows_10", "V_opto_LM393"]
# ---- module 3: L2 spars (Al 16 x 1), cut length from both sockets. Read once, on import: after rebuilding module 2,
# run this module's build_parts.py again (it reloads head_parts) so the spar length follows.
M2J = json.load(open(os.path.join(ROOT, "hardware", "2_elbow", "parts.json")))["geom"]
ROOT_FLOOR, ROOT_MOUTH = M2J["l2_sock_x"]                          # J2 root sockets (module 2): blind floor near the axis
HEAD_FLOOR = GZ["block_x"][0] + Z.SOCKET                          # head sockets: blind floor at the plate side
SPAR_PLAY = 1.0                                                   # total end play: a hacksaw cut need not be exact
SPAR_L = math.floor((HEAD_FLOOR - ROOT_FLOOR - SPAR_PLAY) * 2) / 2
SPAR_X = (HEAD_FLOOR - SPAR_L, HEAD_FLOOR)                        # glued pushed to the head socket bottom
# ---- H08 glue stand (holds the head frame level while the L2 glue cures)
STAND_X = (PX0 - 30.0, PX1)                                       # under the plate and the block side; never in front of the rail
STAND_WALL = 2.5
GLUE_FIXED = ["H01_head_frame", "V_MGN7_rail_150", "V_NEMA17_pancake", "V_motor_screws_M3x6", "V_20T_pulley", "V_idler_bolt_M5x30",
              "V_pull_screw_M3x20", "V_20T_idler", "V_washer_M5_idler", "H04_idler_sled"]   # on the frame while it is glued


def xcyl(r, x0, x1, y, z):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def ycyl(r, y0, y1, x, z):
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))


def td_down(d, x0, y0, z0, length, axis):
    """Horizontal hole with its teardrop apex toward -Z (the part prints inverted, so the apex points up in print)."""
    t = teardrop_tool(d, V(x0, y0, z0), length, axis=axis)
    t.rotate(V(x0, y0, z0), V(1, 0, 0) if axis == "x" else V(0, 1, 0), 180.0)
    return t


def hexprism(af, z0, z1, x=0.0, y=0.0, bore=0.0):
    """Hex prism along Z, flats facing +-y (corners point +-x)."""
    rc = af / math.sqrt(3)
    pts = [V(x + rc * math.cos(math.radians(a)), y + rc * math.sin(math.radians(a)), z0) for a in range(0, 360, 60)]
    sh = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, z1 - z0))
    return sh.cut(cyl(bore / 2, z0 - 1, z1 + 1, x, y)) if bore else sh


def flanged(x0, x1, z, r_fl, hub=0.0, bore=0.0):
    xt = x1 - hub
    sh = xcyl(r_fl, x0, x0 + 1.0, BY, z).fuse(xcyl(rp - 0.4, x0 + 0.99, xt - 0.99, BY, z)).fuse(xcyl(r_fl, xt - 1.0, xt, BY, z))
    if hub:
        sh = sh.fuse(xcyl(r_fl, xt - 0.01, x1, BY, z))
    return sh.cut(xcyl(bore / 2, x0 - 1, x1 + 1, BY, z)) if bore else sh


def head_frame():
    """H01, one print, rail face on the bed."""
    fr = box(PX0, PX1, *GZ["plate_y"], *GZ["plate_z"])
    fr = fr.fuse(rounded_rect(GZ["block_x"][0], PX1, -BLOCK_HW, BLOCK_HW, *GZ["block_z"], BLOCK_R))
    fr = fr.fuse(box(*LEDGE_X, BY - 8.0, PULL_Y + 4.0, GZ["plate_z"][0], GZ["plate_z"][0] + 4.0))      # pull-screw ledge
    fr = fr.cut(box(PX0 - 1, GZ["motor_face_x"], BY - mw - 0.3, BY + mw + 0.3, GZ["motor_z"][0] - 0.3, GZ["motor_z"][1] + 0.3))
    fr = fr.cut(xcyl(11.3, PX0 - 1, PX1 + 1, BY, GZ["pulley_z"]))                                   # motor pilot Ø22 + shaft
    for y_h, z_h in GZ["holes"]:
        fr = fr.cut(xcyl(M3C / 2, PX0 - 1, PX1 + 1, y_h, z_h))
    fr = fr.cut(box(PX0 - 1, PX1 + 1, BY - M5C / 2, BY + M5C / 2, GZ["idler_slot"][0] - M5C / 2, GZ["idler_slot"][1] + M5C / 2))
    fr = fr.cut(cyl(M3C / 2, GZ["plate_z"][0] - 1, GZ["plate_z"][0] + 5, (SLED[0] + SLED[1]) / 2, PULL_Y))   # pull screw
    for sy in (-1, 1):                                                                       # L2 spar sockets (glue gap)
        fr = fr.cut(xcyl(P.cad("socket_16") / 2, GZ["block_x"][0] - 0.01, GZ["block_x"][0] + Z.SOCKET, sy * Y_SP, ZC_SP))
    for z_h in RAIL_HOLES:                                                                   # MGN7 rail screws into M2 inserts
        fr = fr.cut(xcyl(INS2_D / 2, PX1 - INS2_DEPTH, PX1 + 0.01, 0.0, z_h))
    for y_h, z_h in STOP_HOLES:                                                              # end stop screws into M3 inserts
        fr = fr.cut(xcyl(INS3_D / 2, PX1 - INS3_DEPTH, PX1 + 0.01, y_h, z_h))
    return fr.removeSplitter()


def slider_cage():
    """H02, one print: slider on the carriage, belt arm, cage under it (U open to the front, floor between the nuts)."""
    sl = box(XS1, SL_X1, -SL_Y, SL_Y, C0, C0 + Z.SLIDER_H)
    # belt arm: a foot behind the belt back face, joined to the slider in front of the motor screw heads (top of the stroke)
    sl = sl.fuse(box(ARM_X0, CLAMP_SCREW_X + 4.0, Y_BACK, FOOT_Y1, cz0, cz1))
    sl = sl.fuse(box(GZ["belt_x"][0], ARM_X0 + 0.01, Y_BACK, HEAD_Y, cz0, cz1))
    sl = sl.fuse(box(ARM_X0, CLAMP_SCREW_X + 4.0, Y_UP, FOOT_Y1, cz1 - 0.01, ztop))
    sl = sl.fuse(box(GZ["belt_x"][0], ARM_X0 + 0.01, Y_UP, HEAD_Y, cz1 - 0.01, ztop))
    sl = sl.fuse(box(ARM_X0, XS1 + 0.01, FOOT_Y1 - 0.01, -SL_Y + 0.01, cz0, ztop))
    sl = sl.fuse(box(GZ["belt_x"][1], CLAMP_SCREW_X + 4.0, FOOT_Y1 - 0.01, -SL_Y + 0.01, cz0, ztop))
    for z_h in CLAMP_SCREW_Z:
        sl = sl.cut(td_down(INS3_D, CLAMP_SCREW_X, Y_BACK - 0.01, z_h, INS3_DEPTH + 0.01, "y"))
    # cage under the slider: U-channel open to the front, floor between the plunger nuts
    cage = box(QX - CB - CW, SL_X1, -SL_Y, SL_Y, fz0, C0 + 0.01)
    cage = cage.cut(box(QX - CB, SL_X1 + 1, -CI, CI, fz1, C0 + 0.01))
    cage = cage.cut(cyl(P.cad("m10") / 2, fz0 - 1, fz1 + 1, QX, 0).fuse(box(QX, SL_X1 + 1, -P.cad("m10") / 2, P.cad("m10") / 2, fz0 - 1, fz1 + 1)))
    for sy, z_l in FP_SCREWS:
        cage = cage.cut(td_down(INS3_D, SL_X1 - INS3_DEPTH, sy * FP_Y, z_l, INS3_DEPTH + 0.01, "x"))
    sl = sl.fuse(cage)
    sl = sl.cut(cyl(Z.HOSE_HOLE / 2, C0 - 1, C0 + Z.SLIDER_H + 1, QX, 0))                      # hose hole
    for y_h, z_h in CAR_SCREWS:
        sl = sl.cut(td_down(M2C, XS1 - 1, y_h, z_h, CAR_CLAMP + 1.01, "x")).cut(td_down(CB2, XS1 + CAR_CLAMP, y_h, z_h, SL_X1 + 1 - XS1 - CAR_CLAMP, "x"))
    return sl.removeSplitter()


def belt_clamp_plate():
    """H03: teeth grooves face the belt."""
    cp = box(GZ["belt_x"][0], CLAMP_SCREW_X + 4.0, Y_TIPS - 4.0, Y_TIPS, cz0, cz1)
    for k in range(int((cz1 - cz0) / 2.0)):                                                  # GT2 grooves (pitch 2, 1.2 x 0.8)
        zg = cz0 + 0.4 + 2.0 * k
        cp = cp.cut(box(GZ["belt_x"][0] - 1, GZ["belt_x"][1] + 0.3, Y_TIPS - 0.8, Y_TIPS + 0.1, zg, zg + 1.2))
    for z_h in CLAMP_SCREW_Z:
        cp = cp.cut(ycyl(M3C / 2, Y_TIPS - 5, Y_TIPS + 1, CLAMP_SCREW_X, z_h))
    return cp.removeSplitter()


def idler_sled():
    """H04 behind the plate: idler bolt + pull screw."""
    sd = box(*SLED, BY - 8.0, PULL_Y + 4.0, iz - 6.0, iz + 6.0)
    sd = sd.cut(xcyl(TAP5 / 2, SLED[0] - 1, SLED[1] + 1, BY, iz))                                  # idler bolt M5: cuts its own thread
    sd = sd.cut(cyl(INS3_D / 2, iz - 6.01, iz - 6.0 + INS3_DEPTH, (SLED[0] + SLED[1]) / 2, PULL_Y))   # pull-screw insert from below
    sd = sd.cut(cyl(M3C / 2, iz - 6.0 + INS3_DEPTH - 0.01, iz + 7.0, (SLED[0] + SLED[1]) / 2, PULL_Y))
    return sd.removeSplitter()


def fin_collar():
    """H05 under the push-in fitting."""
    fc = cyl(6.0, col0, col1, QX, 0).fuse(ring(5.5, BUF.rod_d / 2 + 0.2, col0 - 3.0, col0 + 0.01, QX, 0))
    fc = fc.cut(cyl(2.7, col0 - 1, col1 + 1, QX, 0))                                         # M5 thread passes
    fc = fc.fuse(box(QX + 5.0, QX + FIN_X0 + 0.01, -Z.FIN_T / 2, Z.FIN_T / 2, col0 - 4.0, col1))         # arm to the blade, 5 mm tall (m34 R2)
    fc = fc.fuse(box(QX + FIN_X0, QX + Z.FIN_R, -Z.FIN_T / 2, Z.FIN_T / 2, C0 + ST["fin"][0], C0 + ST["fin"][1]))
    return fc.removeSplitter()


def rail_end_stop():
    """H06: pads on top, under the carriage."""
    es = box(PX1, PX1 + RL.rail_h, -STOP_Y, STOP_Y, *STOP_Z)
    for y_h, z_h in STOP_HOLES:
        es = es.cut(xcyl(M3C / 2, PX1 - 1, PX1 + RL.rail_h + 1, y_h, z_h))
    return es.removeSplitter()


def cage_front_plate():
    """H07: fin guide, opto mount."""
    fp = box(SL_X1, QX + FX1, -SL_Y, SL_Y, fz0, C0)
    fp = fp.cut(box(SL_X1 - 1, QX + FX1 + 1, -Z.FIN_SLOT / 2, Z.FIN_SLOT / 2,
                    fz0 - 1.0, C0 + ST["fin"][1] + BUF.stroke + 0.8))                 # fin guide slot, open at the bottom (m34 R1)
    for sy, z_l in FP_SCREWS:
        fp = fp.cut(xcyl(M3C / 2, SL_X1 - 1, QX + FX1 + 1, sy * FP_Y, z_l))
    fp = fp.fuse(xcyl(3.8, QX + FX1 - 0.01, X_PCB, 0.0, OPTO_HOLE_Z)).cut(xcyl(INS3_D / 2, X_PCB - INS3_DEPTH, X_PCB + 0.01, 0.0, OPTO_HOLE_Z))
    fp = fp.fuse(box(QX + FX1 - 0.01, X_PCB + OPTO.pcb_t, OPTO.pcb_W / 2 + 0.2, OPTO.pcb_W / 2 + 2.2, OPTO_HOLE_Z - 6, OPTO_HOLE_Z + 2))  # edge rib
    return fp.removeSplitter()


def add_vendor(m):
    """Rail, carriage, pads, motor and its screws, pulley, idler and its bolt, pull screw, belt, the cup stack, opto."""
    add = m.add
    rail = box(PX1, PX1 + RL.rail_h, -RL.rail_w / 2, RL.rail_w / 2, *GZ["rail_z"])
    add("V_MGN7_rail_150", rail, GREY)
    add("V_MGN7H_carriage", box(PX1 + 1.5, XS1, -RL.W / 2, RL.W / 2, C0, C0 + RL.L).cut(
        box(PX1, PX1 + RL.rail_h + 0.01, -RL.rail_w / 2, RL.rail_w / 2, C0 - 1, C0 + RL.L + 1)), GREY)
    pads = Part.makeCompound([box(PX1 + 0.5, PX1 + RL.rail_h, *sorted((sy * GZ["bumper_y"][0], sy * GZ["bumper_y"][1])),
                                  GZ["rail_z"][0], GZ["rail_z"][0] + Z.BUMPER) for sy in (-1, 1)])
    add("V_bumper_pads", pads, BLACK)
    mot = box(*GZ["motor_x"], BY - mw, BY + mw, *GZ["motor_z"])
    mot = mot.fuse(xcyl(11.0, GZ["motor_face_x"] - 0.01, GZ["motor_face_x"] + 2.0, BY, GZ["pulley_z"]))
    mot = mot.fuse(xcyl(Z.SHAFT.d / 2, GZ["motor_face_x"], GZ["motor_face_x"] + Z.SHAFT.L, BY, GZ["pulley_z"]))
    add("V_NEMA17_pancake", mot, GREY)
    add("V_motor_screws_M3x6", Part.makeCompound([xcyl(HEAD3[0] / 2, PX1, MOTOR_HEAD_X, y_h, z_h).fuse(xcyl(1.5, GZ["motor_face_x"] - 3.0, PX1, y_h, z_h))
                                                  for y_h, z_h in GZ["holes"]]), GREY)
    add("V_20T_pulley", flanged(*GZ["pulley_x"], GZ["pulley_z"], Z.PULLEY.flange_od / 2, Z.PULLEY.hub_L, Z.SHAFT.d), GREY)
    add("V_20T_idler", flanged(*GZ["idler_x"], iz, Z.IDLER.flange_od / 2, 0.0, Z.IDLER.bore), GREY)
    add("V_washer_M5_idler", xcyl(5.0, PX1, GZ["idler_x"][0], BY, iz).cut(xcyl(2.65, PX1 - 1, GZ["idler_x"][0] + 1, BY, iz)), GREY)
    add("V_idler_bolt_M5x30", xcyl(2.5, GZ["idler_x"][1] + 0.3 - 30.0, GZ["idler_x"][1] + 0.3, BY, iz)
        .fuse(xcyl(HEAD5[0] / 2, GZ["idler_x"][1] + 0.3, GZ["idler_x"][1] + 0.3 + HEAD5[1], BY, iz)), GREY)
    add("V_pull_screw_M3x20", cyl(1.5, GZ["plate_z"][0], GZ["plate_z"][0] + PULL_L, (SLED[0] + SLED[1]) / 2, PULL_Y)
        .fuse(cyl(HEAD3[0] / 2, GZ["plate_z"][0] - HEAD3[1], GZ["plate_z"][0], (SLED[0] + SLED[1]) / 2, PULL_Y)), GREY)
    # open belt: outer strand, wraps, inner strand ends in the clamp (1 mm apart at its middle)
    bx0, bx1 = GZ["belt_x"]
    yo = GZ["strand_y"][0]
    wrap = lambda z, up: xcyl(rp + 0.65, bx0, bx1, BY, z).cut(xcyl(rp - 0.75, bx0 - 1, bx1 + 1, BY, z)).common(
        box(bx0 - 1, bx1 + 1, -60, 0, *(sorted((z, z + (20 if up else -20))))))
    zmid = (cz0 + cz1) / 2
    belt = Part.makeCompound([box(bx0, bx1, yo - 0.65, yo + 0.75, iz, GZ["pulley_z"]),
                              box(bx0, bx1, Y_TIPS, Y_BACK, iz, zmid - 0.5),
                              box(bx0, bx1, Y_TIPS, Y_BACK, zmid + 0.5, GZ["pulley_z"]),
                              wrap(GZ["pulley_z"], True), wrap(iz, False)])
    add("V_belt_GT2_6_open", belt, BLACK)
    # cup stack
    add("V_plunger_body_M10", ring(BUF.thread / 2, BUF.rod_d / 2, C0 + ST["thread_bot"], C0 + ST["thread_top"], QX, 0), GREY)
    add("V_plunger_rod", cyl(BUF.rod_d / 2, C0 + ST["plunger_bot"], C0 + ST["plunger_top"], QX, 0), GREY)
    add("V_nut_M10x1_upper", hexprism(BUF.nut_af, C0 + ST["thread_top"] - BUF.nut_h, C0 + ST["thread_top"], QX, 0, BUF.thread), GREY)
    add("V_nut_M10x1_lower", hexprism(BUF.nut_af, C0 + ST["lower_nut_bot"], C0 + ST["floor"][0], QX, 0, BUF.thread), GREY)
    fit = hexprism(FIT.hex_af, col1, col1 + 4.0, QX, 0).fuse(cyl(FIT.body_d / 2, col1 + 3.99, C0 + ST["fit_top"], QX, 0))
    add("V_fitting_PC6_M5", fit, GREY)
    add("V_cup_bellows_10", cyl(CUP.d / 2, C0 + ST["tip"], C0 + ST["plunger_bot"], QX, 0), BLACK)
    add("V_hose_PU_4_6", cyl(FIT.tube_od / 2, C0 + ST["fit_top"], C0 + Z.SLIDER_H + 15.0, QX, 0)
        .cut(cyl(2.0, C0 + ST["fit_top"] - 1, C0 + Z.SLIDER_H + 16, QX, 0)), (0.6, 0.8, 0.95))
    opto = box(X_PCB, X_PCB + OPTO.pcb_t, -OPTO.pcb_W / 2, OPTO.pcb_W / 2, OPTO_Z0, OPTO_Z0 + OPTO.pcb_L)
    for sy in (-1, 1):
        opto = opto.fuse(box(X_PCB - OPTO.arm_h, X_PCB + 0.01, *sorted((sy * OPTO.slot / 2, sy * (OPTO.slot / 2 + OPTO.arm_w))),
                             OPTO_Z0, OPTO_Z0 + OPTO.arm_t))
    opto = opto.cut(xcyl(OPTO.hole_d / 2, X_PCB - 1, X_PCB + 3, 0.0, OPTO_HOLE_Z))
    add("V_opto_LM393", opto, (0.1, 0.3, 0.7))


def add_spars(m):
    """The two L2 spars, pushed to the head socket bottoms."""
    add = m.add
    for sy in (-1, 1):
        add(f"V_L2_spar_{'L' if sy > 0 else 'R'}", xcyl(8.0, *SPAR_X, sy * Y_SP, ZC_SP).cut(xcyl(7.0, SPAR_X[0] - 1, SPAR_X[1] + 1, sy * Y_SP, ZC_SP)), ALU)


def glue_stand(m):
    """H08 under the plate and the block side, cut clear of the parts already on the frame while it is glued."""
    gs = box(*STAND_X, -Z.PLATE_HALF_W + 4.0, Z.PLATE_HALF_W - 4.0, 0.0, GZ["plate_z"][0])
    gs = gs.cut(box(STAND_X[0] + STAND_WALL, STAND_X[1] - STAND_WALL, -Z.PLATE_HALF_W + 4.0 + STAND_WALL, Z.PLATE_HALF_W - 4.0 - STAND_WALL,
                    -1.0, GZ["plate_z"][0] - STAND_WALL))
    STAND = gs
    for n_ in GLUE_FIXED[1:]:
        bb_ = m.shape(n_).BoundBox
        if bb_.ZMin < GZ["plate_z"][0] + 0.01 and bb_.XMax > STAND_X[0] and bb_.XMin < STAND_X[1]:
            STAND = STAND.cut(box(bb_.XMin - 1.5, bb_.XMax + 1.5, bb_.YMin - 1.5, bb_.YMax + 1.5, -1.0, GZ["plate_z"][0] + 1.0))
    return STAND.removeSplitter()


def hardware():
    """Shopping-list rows (sub-assembly, item, spec, qty)."""
    HW = [  # (sub-assembly, item, spec, qty): screw lengths by rule (clamped thickness + insert), D63
        ("M3 L2", "Aluminium round tube", f"Ø16 × 1, cut 2 × {SPAR_L:.1f} mm (from the 1 m bar)", 2),
        ("M4 head", "Linear rail MGN7", "MGN7, 150 mm, with 1 × MGN7H carriage", 1),
        ("M4 head", "Stepper motor pancake", "NEMA 17 pancake, body 20–25 mm, 5 mm shaft", 1),
        ("M4 head", "GT2 idler", "20 teeth, 5 mm bore, 6 mm belt (from your belt kit)", 1),
        ("M4 head", "GT2 pulley", "20 teeth, 5 mm bore, 6 mm belt", 1),
        ("M4 head", "GT2 open belt", f"6 mm wide, {GZ['belt_len']:.0f} mm used (1 m roll)", 1),
        ("M4 head", "Spring plunger for vacuum cups", "M10×1 thread ≥ 15 mm, M5 female both ends, 10 mm stroke, 2 nuts", 1),
        ("M4 head", "Push-in fitting", "PC6-M5 straight", 1),
        ("M4 head", "Bellows suction cup", "Ø10, M5 male thread", 1),
        ("M4 head", "Slotted opto module", "LM393, 5 mm slot", 1),
        ("M4 head", "Rubber sheet 3 mm sheet", "2 bumper pads ≈ 8 × 5 mm", 1),
        ("M4 head", "Heat-set insert", "M2", len(RAIL_HOLES)),
        ("M4 head", "Heat-set insert", "M3", len(STOP_HOLES) + len(CLAMP_SCREW_Z) + len(FP_SCREWS) + 2 + 1),
        ("M4 head", "Socket head screw", "ISO 4762 M2 × 6 (rail)", len(RAIL_HOLES)),
        ("M4 head", "Socket head screw", "ISO 4762 M2 × 8 (carriage)", 4),
        ("M4 head", "Socket head screw", "ISO 4762 M3 × 6 (motor, opto)", 5),
        ("M4 head", "Socket head screw", "ISO 4762 M3 × 8 (front plate)", len(FP_SCREWS)),
        ("M4 head", "Socket head screw", "ISO 4762 M3 × 10 (belt clamp, end stop)", len(CLAMP_SCREW_Z) + len(STOP_HOLES)),
        ("M4 head", "Socket head screw", "ISO 4762 M3 × 20 (idler pull screw)", 1),
        ("M4 head", "Socket head screw", "ISO 4762 M5 × 30 (idler bolt) + exactly 1 washer", 1),
    ]
    return HW


def build() -> PartsDoc:
    """All of module 4 (and the module-3 spars) in the document "Head" (an open one is replaced)."""
    m = PartsDoc(DOC, ("Printed", "Vendor", "Tools"))
    add = m.add
    add("H01_head_frame", head_frame(), BLUE, "Printed")
    add("H02_slider_cage", slider_cage(), GREEN, "Printed")
    add("H03_belt_clamp_plate", belt_clamp_plate(), GREEN, "Printed")
    add("H04_idler_sled", idler_sled(), GREEN, "Printed")
    add("H05_fin_collar", fin_collar(), ORANGE, "Printed")
    add("H06_rail_end_stop", rail_end_stop(), GREEN, "Printed")
    add("H07_cage_front_plate", cage_front_plate(), GREEN, "Printed")
    add_vendor(m)
    add_spars(m)
    m.doc.recompute()
    add("H08_glue_stand", glue_stand(m), ORANGE, "Tools", transp=50)
    return m
