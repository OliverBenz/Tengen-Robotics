"""Module 2 parts: link L1 + elbow J2 + tail drive, CAD v1 (analysis/j2_v4.py v4.3, analysis/l1drive_v1.py, review m2pre,
D56/D57). Geometry only: build() draws every printed part, bought part and tool into the FreeCAD document "Elbow".
elbow_checks.py checks the document; build_parts.py runs both and exports.

What is drawn:
  - the L1 frame: Q01 hub + tail saddle + tail wall (one print), Q02 J2 floor block, 2 Al 20 x 1.5 spars, the J2 tube
    (Al 25 x 2) in a plain glue bore, the J2 inner sleeve (two bond-rib bands with glue-relief undercuts), the spacer ring;
  - the J2 joint: rotor (100T + L2 root sockets + top flange with the cap inserts, prints inverted) with the home cam,
    pusher, cap, collar, springs, cassette clips (tools);
  - the tail drive (l1drive_v1): sled, bridge, 30T/72T pair (prints inverted), two-part M2 bracket, rails, carriages,
    motor, 608s, shaft, belts, jack screws with washers and springs;
  - the loose J2 stop posts with rubber pads (m2pre L18), the J2 home switch bracket (m2pre L19);
  - the L1 cable path: duct, lid, tie block, hub cover, J2 lower tie, the bundle itself;
  - the J2 bonding fixture (T02, T03, bar) and the feeler forks (T04).

Layout of this file: inputs and shared positions; helpers; one function per printed part (returns its shape); add_*()
functions for groups of parts; build(), which files everything in the document in a fixed order; hardware(), the screw
and insert list (the build draws no screws: build_assembly.py does); l2_pose(), the J2 rotating group at a J2 angle.

Frame: L1 frame of analysis/l1drive_v1: J1 axis = Z axis, x along L1 (J2 at x = L1), Z above the table.
Every dimension from j2_v4.GEO / IN, l1drive_v1.GEO, j1_v4.GEO or params (single source, E26).
"""
import json
import math
import os
import sys

import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
for _p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import cable_v11  # noqa: E402
import j1_v4  # noqa: E402
import j1deck_v1  # noqa: E402
import j2_v4  # noqa: E402
import l1drive_v1  # noqa: E402
import l1drive_v1 as LD  # noqa: E402
import params as P  # noqa: E402
from cadlib import (box, boss_rib_tool, cbox, cyl, gt2_pd as gt2_pulley_pd, gt2_pulley, hull_belt, plain_seat_tool, polar,  # noqa: E402
                    rib_seat_tool, ring, rounded_rect, teardrop_tool, text_solid)
from partsdoc import PartsDoc  # noqa: E402

DOC = "Elbow"
G1, G2, IN2, GL = j1_v4.GEO, j2_v4.GEO, j2_v4.IN, l1drive_v1.GEO
A = P.ARM
L1 = A["L1"]
SP = P.L1_SPAR
R_SP, T_SP, Y_SP, Z_SP = SP["d"] / 2, SP["t"], SP["y"], GL["spar_z"]
X_TAIL, WALL_T = l1drive_v1.X_TAIL, l1drive_v1.WALL_T
SOCK2 = 30.0                                  # blind spar socket depth in Q02 (system model, D57)
SPAR_END = L1 - 45.0 + SOCK2 - 0.5            # spar end 0.5 short of the Q02 socket bottom (l1drive_v1 cut list)
R_HUB = 41.0                                  # Q01 hub: the 20 mm spar bores keep >= 2 mm of wall (checked)
Q01_TOP = G2["band"][0] - 2.0 - 1.5           # under the J2 stage-2 belt (j2_v4 'belt over Q01', Y2)
SADDLE_Z0 = G1["q01_bottom"]                  # tail saddle bottom = hub bottom: one flat bed face (stationary J1 parts end at Z 104, check [7])
R_RECESS = G1["plate_r"] + 2.0                # annular jig-pad recess over the J1 plate roof (prints as a bridge from core to rim)
SADDLE_HW = Y_SP + R_SP + 3.0                 # tail saddle half width: 3 mm outside the spars
Q02_X = (L1 - 76.0, L1 + 70.0)                # rear / front edge: room for the stop-post feet and inserts (step 4a)
Q02_Y = (-64.0, 42.0)
Q02_Z0 = min(G2["tube"][0] - 4.0, Z_SP - R_SP - 2.5)
RELIEF = j2_v4.RELIEF
BT_TIP, BT_BORE, BT_N, BT_R = P.bond_ribs("bond_25")                 # sleeve and Q01 on an Al 25 tube (glue bore, ribs)
BI_BAND, BI_TIP, BI_N, BI_R = P.bond_ribs_boss("bond_6807_id")       # 6807 inner rings on the sleeve bands
SPACER_ID = 35.2                                                     # j2_v4 sec. 1 (m2pre L32)
TUBE_ID = G1["tube_od"] - 2 * G1["tube_t"]
LEDGE = 2.0                                                          # radial ledge under the J2 tube end (axial stop)

BLUE, GREEN, GREY, ALU, RED, ORANGE = (0.25, 0.4, 0.65), (0.3, 0.65, 0.35), (0.72, 0.72, 0.75), (0.85, 0.87, 0.9), (0.8, 0.2, 0.2), (0.95, 0.55, 0.15)
TOOLS_PRE = ("T0", "V_fixture")                                      # tools and fixtures: not on the robot (own checks)


def xcyl(r, x0, x1, y, z):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


# ================================================================= Q01 L1 HUB + TAIL (one print)
MG = P.MGN9C
INS3_D, INS3_DEPTH = P.cad("insert_m3"), P.INSERT["M3"].L + 1.0
RAIL_HOLES_L1 = [GL["rail_x"][0] + MG.pitch / 2 + MG.pitch * k for k in range(int(LD.RAIL_L / MG.pitch))]
MARK_A = P.ARM["q01_mark_ang"]
_mp = polar((P.ARM["q01_mark_r"][0] + P.ARM["q01_mark_r"][1]) / 2, MARK_A)


def q01_hub_tail():
    """Q01: hub on the J1 tube top (blind glue socket with bond ribs, recess over the J1 plate roof for the jig pads),
    tail saddle round both spars, tail end wall. Returns (shape, mark): mark holds the glue alignment groove (HUB_TOP,
    MARK_UP, MARK_EXP, MARK_IN) for the checks."""
    q = cyl(R_HUB, G1["q01_bottom"], Q01_TOP)
    # tail saddle: wraps both spars from the hub to the tail wall, its top is the sled rail seat
    q = q.fuse(box(X_TAIL, 0.0, -SADDLE_HW, SADDLE_HW, SADDLE_Z0, GL["rail_z"][0]))
    q = q.fuse(box(X_TAIL, X_TAIL + WALL_T, -SADDLE_HW, SADDLE_HW, SADDLE_Z0, GL["wall_z"][1]))            # tail end wall
    q = q.cut(ring(R_RECESS, G1["plate_step_r"] - 1.0, G1["q01_bottom"] - 1.0, G1["q01_pad_z"]))              # recess over the plate roof
    q = q.cut(rib_seat_tool(BT_TIP, BT_BORE, BT_N, G1["q01_bottom"] - 0.01, G1["q01_socket_ceiling"], r_rib=BT_R, chamfer=0.4))
    for sy in (-1, 1):                                                                                      # spar bores (glue gap)
        q = q.cut(teardrop_tool(P.cad(SP["fit"]), V(X_TAIL - 1.0, sy * Y_SP, Z_SP), R_HUB - X_TAIL + 2.0, axis="x"))
    q = q.cut(teardrop_tool(P.cad("m4"), V(X_TAIL - 1.0, 0.0, GL["j2_axis_z"]),
                            WALL_T + 2.0, axis="x"))                                                       # stage-2 jack screw / counterweight hole
    for xh in RAIL_HOLES_L1:                                                                 # L1 rail screws into heat-set inserts
        q = q.cut(cyl(INS3_D / 2, GL["rail_z"][0] - INS3_DEPTH, GL["rail_z"][0] + 0.01, xh, 0))
    HUB_TOP = q.common(cyl(1.0, 0, 400, *_mp)).BoundBox.ZMax
    MARK_TOOL = box(P.ARM["q01_mark_r"][0], P.ARM["q01_mark_r"][1] + 1.0, -0.6, 0.6, HUB_TOP - 0.8, HUB_TOP + 1.0)
    MARK_TOOL.rotate(V(0, 0, 0), V(0, 0, 1), MARK_A)
    MARK_UP = box(P.ARM["q01_mark_r"][0], P.ARM["q01_mark_r"][1], -0.6, 0.6, HUB_TOP + 0.01, HUB_TOP + 200.0)
    MARK_UP.rotate(V(0, 0, 0), V(0, 0, 1), MARK_A)
    MARK_EXP = MARK_TOOL.common(cyl(R_HUB, 0, HUB_TOP)).Volume           # the groove inside the hub, below the top face (runs off the rim)
    MARK_IN = MARK_TOOL.common(q).Volume                                 # of it in material before the cut
    q = q.cut(MARK_TOOL)                                                 # J1 glue alignment line (L8), over the P01 arrow at J1 -60
    return q.removeSplitter(), dict(HUB_TOP=HUB_TOP, MARK_UP=MARK_UP, MARK_EXP=MARK_EXP, MARK_IN=MARK_IN)


# ================================================================= Q02 J2 FLOOR BLOCK
SK = P.cad("socket_25_gap")


def q02_floor_block():
    """Q02 before the inserts and the cable tunnel (added by the stop posts, the switch and the cable path)."""
    qq = rounded_rect(Q02_X[0], Q02_X[1], Q02_Y[0], Q02_Y[1], Q02_Z0, G2["floor_top"], 10.0)
    qq = qq.fuse(cyl(IN2["boss_od"] / 2, G2["boss"][0] - 0.01, G2["boss"][1], L1, 0))                     # boss under the lower inner ring
    qq = qq.cut(cyl(SK / 2, G2["tube"][0], G2["boss"][1] + 1.0, L1, 0))                                    # plain glue bore (m2pre L9)
    qq = qq.cut(cyl(TUBE_ID / 2 - LEDGE + 2.0, Q02_Z0 - 1.0, G2["tube"][0] + 0.01, L1, 0))                # bundle passage, ledge = tube stop
    for sy in (-1, 1):                                                                                      # blind spar sockets
        qq = qq.cut(teardrop_tool(P.cad(SP["fit"]), V(Q02_X[0] - 1.0, sy * Y_SP, Z_SP), (SPAR_END + 0.5) - Q02_X[0] + 1.0, axis="x"))
    return qq.removeSplitter()


# ================================================================= J2 INNER SLEEVE (one print) and SPACER RING
lo, up = G2["lo_brg"], G2["up_brg"]


def inner_sleeve():
    sl = cyl(34.0 / 2, lo[0], up[1], L1, 0)                                                                # body under the spacer
    for b_ in (lo, up):                                                                                    # bond-rib bands
        sl = sl.fuse(boss_rib_tool(BI_BAND, BI_TIP, BI_N, b_[0], b_[1], L1, 0, r_rib=BI_R, ang0=90.0 / BI_N))
        sl = sl.cut(ring(BI_TIP / 2 + 1.0, BI_BAND / 2 - RELIEF, b_[0] - 0.01, b_[0] + RELIEF, L1, 0))    # glue-relief undercut (L22)
    sl = sl.cut(rib_seat_tool(BT_TIP, BT_BORE, BT_N, lo[0] - 0.01, up[1] + 0.01, L1, 0, r_rib=BT_R, chamfer=0.4))
    return sl.removeSplitter()


def spacer_ring():
    return ring(IN2["boss_od"] / 2, SPACER_ID / 2, G2["spacer"][0], G2["spacer"][1], L1, 0)


# ================================================================= J2 ROTOR (one print, INVERTED: rotor top, top flange and root top on the bed)
BRG = P.BRG["6807"]
J2_SHOW = 90.0                                # display angle of L2 in this file (J2 range 15-163 deg)
B6_TIP, B6_BORE, B6_N, B6_R = P.bond_ribs("bond_6807_od")           # lower outer ring: epoxy bond-rib bore
R_SAND = P.cad("seat_6807_sand") / 2                                 # upper outer ring: sand-to-fit bore (prints undersize)
R_PASS = B6_BORE / 2                                                 # bore between the seats: the lower ring passes down (no shoulder)
R_LIP = BRG.land_o / 2 + 0.6                                         # lip on the outer-ring face only, 0.6 outside its shoulder
PUL = gt2_pulley(100, -G2["band"][1], -G2["band"][0], flange=IN2["flange"], top_cone=True)
PUL = PUL.mirror(V(0, 0, 0), V(0, 0, 1))                             # cone on the LOWER flange: its overhang when printed inverted
R_FL = PUL.BoundBox.XMax                                             # flange rim
R_TOPFL = 45.0                                                       # top flange: cap seat outside the skirt (L12), inserts at R_INS
R_INS = 39.5
TOPFL_Z0 = G2["rotor_top"] - 8.0
Z_ROOT = (G2["flange_hi"][1], G2["rotor_top"])                       # root top = rotor top (flat bed face; system model: 205.0)
HW2 = j2_v4.STOP["root_half_w"]
SOCK_L2 = 30.0
X_SOCK = math.sqrt((R_PASS + 3.0) ** 2 - (A["spar2_y"] - P.cad("socket_16") / 2) ** 2)   # socket floor >= 3 mm outside the ring bore
ZC2 = sum(G2["spar2"]) / 2
ins3 = P.INSERT["M3"]
HOLE_D3 = ins3.L + 1.0


def ins_clear(a0):
    """Smallest wall between a cap-insert hole (3 at 120 deg from a0, r R_INS) and the spar sockets / ring passage / rim."""
    w = 1e9
    for k in range(3):
        a = math.radians(a0 + 120 * k)
        x, y = R_INS * math.cos(a), R_INS * math.sin(a)
        for sy in (-1, 1):
            dx = max(0.0, X_SOCK - x)
            w = min(w, math.hypot(dx, y - sy * A["spar2_y"]) - P.cad("socket_16") / 2 - P.cad("insert_m3") / 2)
    return min(w, R_TOPFL - R_INS - P.cad("insert_m3") / 2, R_INS - P.cad("insert_m3") / 2 - R_PASS)


INS_A0 = max(range(0, 120), key=ins_clear)                           # free-space scan (L12)
INS_ANG = [INS_A0 + 120 * k for k in range(3)]

# ---- J2 home cam (m2pre L19): a lobe on the rotor body under the root presses the switch lever near the LOW stop. The high end
# has 1 deg between soft limit and stop (j2_v4 sec. 5); the low end has 5 deg, so the switch window fits there.
SW2_ANG = -90.0                      # switch on the free front-right side of Q02 (L1 frame, about J2): outside the root's sweep, the lo post, the belt
SW2_Z0 = 182.5                       # switch body (KW11, 20 x 10.3 x 6.4) lying flat: roller band Z 184.1-187.1 on the full-height lobe
ROLL_Y = -7.0                        # roller at the far end of the hinge lever (local tangential offset)
ROLL_R = 2.4
RCX = math.sqrt((R_FL + 0.6 + ROLL_R) ** 2 - ROLL_Y ** 2)              # roller centre radial: 0.6 clear of the body at free position
BX0 = RCX + 4.0                                                      # switch body edge (lever side)
ROLL_ANG = SW2_ANG + math.degrees(math.atan2(ROLL_Y, RCX))           # L1-frame angle of the roller centre
CAM2_Z = (G2["flange_hi"][1], G2["flange_hi"][1] + 7.0)
CAM2_H = 2.5                                                         # lobe over the body: 1.9 mm into the roller (= J1 P03 cam)
CAM2_PLAT = (A["j2_stop_lo"] - 5.0, A["j2_stop_lo"])           # J2 range of the plateau; ramps 3 deg each side


def rotor():
    """Q05 in the L2 frame (J2 axis = Z axis): 100T, lip, bond-rib and sand-to-fit seats, root sockets, cap inserts,
    home cam lobe."""
    rt = PUL.fuse(cyl(R_FL, G2["rotor_bottom"], G2["band"][0] - IN2["flange"] + 0.01))     # lip ring under the lower flange
    rt = rt.fuse(cyl(R_FL, G2["flange_hi"][1] - 0.01, TOPFL_Z0 + 0.01))                    # body above the upper flange (flat walls inverted)
    rt = rt.fuse(cyl(R_TOPFL, TOPFL_Z0, G2["rotor_top"]))
    rt = rt.fuse(rounded_rect(0.0, X_SOCK + SOCK_L2, -HW2, HW2, Z_ROOT[0], Z_ROOT[1], 6.0))
    rt = rt.cut(cyl(R_LIP, G2["rotor_bottom"] - 1, G2["lo_brg"][0] + 0.01))                    # lip bore
    rt = rt.cut(rib_seat_tool(B6_TIP, B6_BORE, B6_N, G2["lo_brg"][0], G2["lo_brg"][1], r_rib=B6_R, chamfer=0.0))
    rt = rt.cut(ring(R_PASS + RELIEF, R_LIP - 0.01, G2["lo_brg"][0], G2["lo_brg"][0] + RELIEF))     # glue-relief groove at the lip corner (L22)
    rt = rt.cut(cyl(R_PASS, G2["lo_brg"][1] - 0.01, G2["up_brg"][0] + 0.01))                   # passage: no shoulder, one locator per ring
    rt = rt.cut(plain_seat_tool(2 * R_SAND, G2["up_brg"][0], G2["rotor_top"] + 0.01, chamfer=0.6))
    for sy in (-1, 1):                                                                         # blind L2 spar sockets, teardrop apex DOWN (inverted print)
        td = teardrop_tool(P.cad("socket_16"), V(X_SOCK, sy * A["spar2_y"], ZC2), SOCK_L2 + 1.0, axis="x")
        rt = rt.cut(td.mirror(V(0, 0, ZC2), V(0, 0, 1)))
    for a in INS_ANG:
        xa, ya = R_INS * math.cos(math.radians(a)), R_INS * math.sin(math.radians(a))
        rt = rt.cut(cyl(P.cad("insert_m3") / 2, G2["rotor_top"] - HOLE_D3, G2["rotor_top"] + 1, xa, ya))
    _pts = []
    for t_, h_ in ((CAM2_PLAT[1] + 3.0, -0.5), (CAM2_PLAT[1] + 3.0, 0.0), (CAM2_PLAT[1], CAM2_H), (CAM2_PLAT[0], CAM2_H),
                   (CAM2_PLAT[0] - 3.0, 0.0), (CAM2_PLAT[0] - 3.0, -0.5)):
        _pts.append(V(*polar(R_FL + h_, ROLL_ANG - t_), CAM2_Z[0]))     # pressed when the lobe angle + J2 = roller angle
    lobe2 = Part.Face(Part.makePolygon(_pts + [_pts[0]])).extrude(V(0, 0, CAM2_Z[1] - CAM2_Z[0]))
    lobe2 = lobe2.common(Part.makeCone(R_FL + 7.0, R_FL, 7.0, V(0, 0, CAM2_Z[0])))   # 45 deg top: no overhang in the inverted print
    rt = rt.fuse(lobe2)
    return rt


# ================================================================= PUSHER, CAP, COLLAR (the J2 spring cassette, j2_v4 sec. 2)
N_SP = P.SPRING.n_per_joint["J2"]
SP_ANG = [60.0 * k for k in range(N_SP)]
TMP_ANG = [30.0 + 120.0 * k for k in range(3)]                       # temporary cassette screws, between springs
CLIP_ANG = [90.0 + 120.0 * k for k in range(3)]
RP_IN, RP_OUT = IN2["pusher_r"]
R_POCK = P.cad("pocket_coil") / 2
SKIRT_IN = RP_OUT + IN2["skirt_gap"]
SKIRT_OUT = SKIRT_IN + 2.0
CAP_UNDER = G2["pusher_body"][1] + IN2["cap_gap"]
W_PRE, W_NOM = j1_v4.W_PRE, j1_v4.W_NOM
SQN = j1_v4.SQNUT
HEAD_D = 5.5 + 1.0
CLIP_H = IN2["cap_gap"] + W_PRE - W_NOM


def pol(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def pusher():
    pu = ring(RP_IN + 1.1, RP_IN, *G2["pusher_foot"]).fuse(ring(RP_OUT, RP_IN, G2["pusher_body"][0] - 0.01, G2["pusher_body"][1]))
    for a in SP_ANG:
        pu = pu.cut(cyl(R_POCK, G2["pusher_body"][1] - IN2["push_pocket"], G2["pusher_body"][1] + 1, *pol(IN2["spring_r"], a)))
    nut_z1 = G2["pusher_body"][1] - j1_v4.SLOT_ROOF
    for a in TMP_ANG:
        x_, y_ = pol(IN2["spring_r"], a)
        pu = pu.cut(cyl(P.cad("m3") / 2, G2["pusher_foot"][0] - 1, G2["pusher_body"][1] + 1, x_, y_))
        slot_ = box(IN2["spring_r"] - SQN[0] / 2 - 0.3, RP_OUT + 1.0, -P.cad("nut_slot_m3") / 2, P.cad("nut_slot_m3") / 2,
                    nut_z1 - SQN[1] - 0.3, nut_z1)                       # DIN 562 square-nut slot, open to the outside
        slot_.rotate(V(0, 0, 0), V(0, 0, 1), a)
        pu = pu.cut(slot_)
    return pu


def j2_cap():
    cap = cyl(R_TOPFL, G2["rotor_top"], G2["rotor_top"] + IN2["cap_flange"])                 # flange on the rotor top flange
    cone = Part.makeCone(R_TOPFL, SKIRT_OUT, R_TOPFL - SKIRT_OUT, V(0, 0, G2["rotor_top"] + IN2["cap_flange"] - 0.01))
    cap = cap.fuse(cone).fuse(cyl(SKIRT_OUT, G2["rotor_top"], G2["cap_top"]))                 # 45 deg flange top: prints inverted
    cap = cap.cut(cyl(SKIRT_IN, G2["rotor_top"] - 1, CAP_UNDER))                               # pusher space inside the skirt
    cap = cap.cut(cyl(RP_IN, G2["rotor_top"] - 1, G2["tie_hi"][0]))                            # collar space (tie ring bottom)
    cap = cap.cut(cyl(IN2["collar_hole"] / 2, G2["rotor_top"] - 1, G2["cap_top"] + 1))         # bundle passage (L19 routes it)
    for a in SP_ANG:
        cap = cap.cut(cyl(R_POCK, CAP_UNDER - 0.01, G2["pocket_ceiling"], *pol(IN2["spring_r"], a)))
    for a in TMP_ANG:
        cap = cap.cut(cyl(P.cad("m3") / 2, CAP_UNDER - 1, G2["cap_top"] + 1, *pol(IN2["spring_r"], a)))
    for a in INS_ANG:                                                                         # cap screws: clearance + head counterbore
        cap = cap.cut(cyl(P.cad("m3") / 2, G2["rotor_top"] - 1, G2["cap_top"], *pol(R_INS, a)))
        cap = cap.cut(cyl(HEAD_D / 2, G2["rotor_top"] + IN2["cap_flange"], G2["cap_top"] + 1, *pol(R_INS, a)))
    for a in CLIP_ANG:                                                                        # clip windows in the skirt (L27)
        w_ = box(SKIRT_IN - 1, SKIRT_OUT + 1, -6.0, 6.0, G2["pusher_body"][1] - 0.5, G2["pusher_body"][1] + CLIP_H + 1.0)
        w_.rotate(V(0, 0, 0), V(0, 0, 1), a)
        cap = cap.cut(w_)
    return cap


def collar():
    co = ring(IN2["boss_od"] / 2, BT_BORE / 2, G2["collar"][0], G2["tube"][1])
    co = co.cut(rib_seat_tool(BT_TIP, BT_BORE, BT_N, G2["collar"][0] - 0.01, G2["tube"][1] + 0.01, r_rib=BT_R, chamfer=0.4))
    co = co.fuse(ring(IN2["boss_od"] / 2, IN2["collar_hole"] / 2, G2["tube"][1], G2["collar"][1]))
    return co


def cassette_clip():
    # cassette clips (tools, j2_v4 L27): CLIP_H thick, between the pusher top and the cap, pull tab out through the skirt window
    clip = Part.makeCylinder(RP_OUT - 0.5, CLIP_H - j1_v4.CLIP_TOL, V(0, 0, 0)).cut(Part.makeCylinder(RP_IN + 2.0, 5, V(0, 0, -1)))
    clip = clip.common(box(0, 60, -5.5, 5.5, -1, 5)).fuse(box(RP_OUT - 1.0, SKIRT_OUT + 8.0, -4.0, 4.0, 0, CLIP_H - j1_v4.CLIP_TOL))
    return clip


# ================================================================= TAIL DRIVE (analysis/l1drive_v1.GEO)
X_I2, X_M2, X_CAR = GL["X_I2"], GL["X_M2"], LD.X_CAR
SW = LD.SLED_HALF_W
MRY = LD.M2_RAIL_Y
B608 = P.BRG["608"]
NW4, NT4 = LD.NUT["M4"]
NW3, NT3 = LD.NUT["M3"]
M3C, M4C = P.cad("m3"), P.cad("m4")
HEAD3 = (5.5, 3.0)                                                   # ISO 4762 M3 head Ø, height
CB3 = HEAD3[0] + 1.0                                                 # counterbore Ø (2.5 mm key)
R_SHAFT_CLR = 7.0                                                    # floor hole under the 608 inner rings (inner shoulder ~Ø12)
RAIL_SCREW_L = 8                                                     # MGN9 rail screws M3 x 8 (rail counterbore floor 3.0 above the rail base)
RAIL_CB_FLOOR = 3.0
sz0, sz1 = GL["sled_z"]
LEG_YC = sum(GL["leg_y"]) / 2
wx0, wx1 = GL["st1wall_x"]
TIP_PK = 2.4                                                                               # l1drive_v1 'jack screw tips' (Ø5 pocket)
RAIL_HOLES_M2 = [GL["m2rail_x"][0] + MG.pitch / 2 + MG.pitch * k for k in range(int(LD.RAIL_L / MG.pitch))]
R_BR = GL["boss_r"] + 0.3
bz0_, bz1_ = GL["bridge_z"]
st1 = GL["st1_z"]
m0, m1 = GL["m2_x"]
pz0, pz1 = GL["m2plate_z"]
fz0, fz1 = GL["m2face_z"]
MW = 42.3 / 2
LEG_X = X_M2 - MW - HEAD3[0] / 2 - 0.75                              # leg screws: heads beside the motor body (key straight down)
LEG_Y = MW + 1.0
PAD_Z0 = pz0                                                         # pads grow UP from the plate: flat underside (prints upright)
PAD_Z1 = pz0 + INS3_DEPTH + 0.8
L_LEG = 16                                                           # M3 x 16 from above, 5 mm into the leg-pad insert
LEG_CB_Z = PAD_Z1 + L_LEG - 5.0
TS = P.TENS_SPRING
RES2 = {k: v["value"] for k, v in json.load(open(os.path.join(ROOT, "analysis", "results", "j2_v4.json"), encoding="utf-8"))["values"].items()}


def xhole(d, x0, x1, y, z):
    return Part.makeCylinder(d / 2, x1 - x0, V(x0, y, z), V(1, 0, 0))


def sled():
    """Q09: plate on the L1 carriage, lower 608 boss, bridge legs, stage-2 nut boss, stage-1 wall, M2 rail seat."""
    sl9 = box(*GL["sled_x"], -SW, SW, sz0, sz1)
    sl9 = sl9.fuse(cyl(GL["boss_r"], sz1 - 0.01, GL["boss_z"][1], X_I2, 0))
    for sy in (-1, 1):
        sl9 = sl9.fuse(box(*GL["leg_x"], *sorted((sy * GL["leg_y"][0], sy * GL["leg_y"][1])), sz1 - 0.01, GL["bridge_z"][0]))
        sl9 = sl9.cut(cyl(INS3_D / 2, GL["bridge_z"][0] - INS3_DEPTH, GL["bridge_z"][0] + 1, X_I2, sy * LEG_YC))
    bx0, bx1, bz0, bz1 = GL["j2_boss"]
    sl9 = sl9.fuse(box(bx0, bx1, -8.0, 8.0, sz1 - 0.01, bz1))
    sl9 = sl9.cut(box((bx0 + bx1) / 2 - NT4 / 2 - 0.15, (bx0 + bx1) / 2 + NT4 / 2 + 0.15, -NW4 / 2 - 0.2, NW4 / 2 + 0.2,
                      GL["j2_axis_z"] - NW4 / 2 - 0.2, bz1 + 1))                                # M4 DIN 562 nut, dropped in from the top
    sl9 = sl9.cut(xhole(M4C, bx0 - 1, bx1 + 1, 0, GL["j2_axis_z"]))
    sl9 = sl9.fuse(box(wx0, wx1, -8.0, 8.0, sz1 - 0.01, GL["st1wall_z"][1]))
    sl9 = sl9.cut(xhole(M3C, wx0 - 1, wx1 + 1, 0, GL["j1_axis_z"]))
    sl9 = sl9.cut(xhole(5.0, wx0 - 0.01, wx0 + TIP_PK, 0, GL["j2_axis_z"]))
    sl9 = sl9.cut(cyl(P.cad("seat_608_sand") / 2, *GL["lo608_z"], X_I2, 0).fuse(cyl(P.cad("seat_608_sand") / 2 + 0.6, GL["lo608_z"][1] - 0.6,
                                                                                      GL["lo608_z"][1] + 1, X_I2, 0)))   # sand-to-fit seat + lead-in
    sl9 = sl9.cut(cyl(R_SHAFT_CLR, sz0 - 1, GL["lo608_z"][0] + 0.01, X_I2, 0))
    for sx in (-1, 1):                                                                         # MGN9C carriage screws, heads in counterbores
        for sy in (-1, 1):
            xh, yh = X_CAR + sx * MG.C / 2, sy * MG.B / 2
            sl9 = sl9.cut(cyl(M3C / 2, sz0 - 1, sz1 + 1, xh, yh)).cut(cyl(CB3 / 2, sz0 + 3.0, sz1 + 1, xh, yh))
    for xh in RAIL_HOLES_M2:
        sl9 = sl9.cut(cyl(INS3_D / 2, sz0 - 1, sz1 + 0.01, xh, MRY))                           # through insert holes (6 mm plate)
    return sl9


def bridge():
    """Q10 over the 72T: upper 608 glued in a bond-rib seat, 2 M3 into the leg inserts."""
    br = box(*GL["leg_x"], -GL["leg_y"][1], GL["leg_y"][1], bz0_, bz1_).fuse(cyl(R_BR, bz0_, bz1_, X_I2, 0))
    B8_TIP, B8_BORE, B8_N, B8_R = P.bond_ribs("bond_608_od")
    br = br.cut(rib_seat_tool(B8_TIP, B8_BORE, B8_N, bz0_ - 0.01, GL["up608_z"][1], X_I2, 0, r_rib=B8_R, chamfer=0.4))
    br = br.cut(cyl(3.0, bz0_, bz1_ + 1, X_I2, 0))                                                # look-through: shaft top visible
    for sy in (-1, 1):
        br = br.cut(cyl(M3C / 2, bz0_ - 1, bz1_ + 1, X_I2, sy * LEG_YC))
    return br


def pulley_inv(n, z0, z1):
    s_ = gt2_pulley(n, -z1, -z0, flange=LD.FL, top_cone=True)
    return s_.mirror(V(0, 0, 0), V(0, 0, 1))


def pulley_pair():
    """Q11 30T/72T pair on the Ø8 shaft (prints INVERTED: 72T top face on the bed = float stop of the upper 608)."""
    ip = pulley_inv(30, *G2["band"]).fuse(pulley_inv(72, *st1))
    ip = ip.fuse(cyl(7.0, G2["band"][1] + LD.FL - 0.01, st1[0] - LD.FL + 0.01))                    # hub between the pulleys
    ip = ip.fuse(cyl(5.9, GL["lo608_z"][1], G2["band"][0] - LD.FL + 0.01))                         # spacer on the lower inner ring
    B08_TIP, B08_BORE, B08_N, B08_R = P.bond_ribs("bond_8")
    ip = ip.cut(rib_seat_tool(B08_TIP, B08_BORE, B08_N, GL["lo608_z"][1] - 0.01, st1[1] + LD.FL + 0.01, r_rib=B08_R, chamfer=0.3))
    ip.translate(V(X_I2, 0, 0))
    return ip


def m2_base_plate():
    """Q12 M2 base plate on the M2 carriage (4 screws open from above)."""
    bp = box(m0, m1, MRY - 10.0, LEG_Y + 4.5, pz0, pz1)
    jx0, jx1, jz0, jz1 = GL["j1_boss"]
    bp = bp.fuse(box(jx0, jx1, -7.0, 7.0, pz1 - 0.01, jz1))
    bp = bp.cut(box((jx0 + jx1) / 2 - NT3 / 2 - 0.15, (jx0 + jx1) / 2 + NT3 / 2 + 0.15, -NW3 / 2 - 0.2, NW3 / 2 + 0.2,
                    GL["j1_axis_z"] - NW3 / 2 - 0.2, jz1 + 1))
    bp = bp.cut(xhole(M3C, jx0 - 1, jx1 + 1, 0, GL["j1_axis_z"]))
    bp = bp.cut(cyl(13.0, pz0 - 1, pz1 + 1, X_M2, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            bp = bp.cut(cyl(M3C / 2, pz0 - 1, pz1 + 1, X_M2 + sx * MG.C / 2, MRY + sy * MG.B / 2))
    for sy in (-1, 1):                                                   # insert pads under the legs (over the M2 rail, behind the carriage)
        bp = bp.fuse(box(LEG_X - 4.5, LEG_X + 4.5, sy * LEG_Y - 4.5, sy * LEG_Y + 4.5, PAD_Z0, PAD_Z1))
        bp = bp.cut(cyl(INS3_D / 2, PAD_Z1 - INS3_DEPTH, PAD_Z1 + 1, LEG_X, sy * LEG_Y))
    return bp


def m2_upper_bracket():
    """Q13 upper bracket: face plate, legs, motor."""
    ub = box(LEG_X - 4.5, m1, -LEG_Y - 4.5, LEG_Y + 4.5, fz0, fz1)
    ub = ub.cut(cyl(gt2_pulley(72, 0, 1).BoundBox.XMax + 3.5, fz0 - 1, fz1 + 1, X_I2, 0))          # clear of the 72T flange
    ub = ub.cut(cyl(11.25, fz0 - 1, fz1 + 1, X_M2, 0))                                              # motor boss Ø22 locates here
    for sx in (-1, 1):
        for sy in (-1, 1):
            xm, ym = X_M2 + sx * 15.5, sy * 15.5
            ub = ub.cut(cyl(M3C / 2, fz0 - 1, fz1 + 1, xm, ym)).cut(cyl(CB3 / 2, fz0 - 1, fz1 - 2.0, xm, ym))
    for sy in (-1, 1):
        ub = ub.fuse(box(LEG_X - 4.0, LEG_X + 4.0, sy * LEG_Y - 3.5, sy * LEG_Y + 3.5, PAD_Z1, fz0 + 0.01))
        ub = ub.cut(cyl(M3C / 2, PAD_Z1 - 1, fz1 + 1, LEG_X, sy * LEG_Y)).cut(cyl(CB3 / 2, LEG_CB_Z, fz1 + 1, LEG_X, sy * LEG_Y))
    return ub


def add_tail_vendor(m):
    """Rails, carriages, motor, 20T, 608s, shaft, belts, jack screws with washers and springs. Returns JACK:
    per stage (head seat x, tip x, z, screw Ø, wall x, spring length, washer Ø)."""
    add = m.add
    add("V_MGN9_rail_L1", box(*GL["rail_x"], -MG.rail_w / 2, MG.rail_w / 2, *GL["rail_z"]), GREY)
    add("V_MGN9C_carriage_sled", box(*GL["car_x"], -MG.W / 2, MG.W / 2, GL["rail_z"][0] + 1.5, sz0), GREY)
    add("V_MGN9_rail_M2", box(*GL["m2rail_x"], MRY - MG.rail_w / 2, MRY + MG.rail_w / 2, sz1, sz1 + MG.rail_h), GREY)
    add("V_MGN9C_carriage_M2", box(X_M2 - MG.L / 2, X_M2 + MG.L / 2, MRY - MG.W / 2, MRY + MG.W / 2, sz1 + 1.5, pz0), GREY)
    add("V_NEMA17_M2", box(X_M2 - MW, X_M2 + MW, -MW, MW, fz1, fz1 + 38.0).fuse(cyl(11.0, fz1 - 2.0, fz1, X_M2, 0))
        .fuse(cyl(2.5, st1[0] - 4.0, fz1, X_M2, 0)), (0.2, 0.2, 0.2))
    add("V_20T_GT2_M2", gt2_pulley(20, *st1, X_M2, 0, flange=1.0, top_cone=False, toothed=False).fuse(cyl(6.5, st1[0] - 1.0 - 7.0, st1[0] - 1.0, X_M2, 0))
        .cut(cyl(2.5, 0, 400, X_M2, 0)), GREY)
    add("V_608_lower", ring(B608.D / 2, B608.d / 2, *GL["lo608_z"], X_I2, 0), GREY)
    add("V_608_upper", ring(B608.D / 2, B608.d / 2, *GL["up608_z"], X_I2, 0), GREY)
    add("V_shaft_8x40", cyl(4.0, *GL["axle_z"], X_I2, 0), ALU)
    BW = (G2["band"][0] + 0.75, G2["band"][1] - 0.75)                    # 10 mm belt centred in the 11.5 band
    add("V_belt_900x10_stage2", hull_belt(V(X_I2, 0, 0), V(L1, 0, 0), gt2_pulley_pd(30) / 2, gt2_pulley_pd(100) / 2, *BW), (0.1, 0.1, 0.1))
    add("V_belt_202x6_stage1", hull_belt(V(X_M2, 0, 0), V(X_I2, 0, 0), gt2_pulley_pd(20) / 2, gt2_pulley_pd(72) / 2, st1[0] + 0.25, st1[1] - 0.25),
        (0.1, 0.1, 0.1))
    JACK = {}
    for nm, zc, x_wall, Lw, sz, L_, x_tip_host in (("st2", GL["j2_axis_z"], X_TAIL, RES2["j2_st2_Lw"], "M4", 40, None),
                                                  ("st1", GL["j1_axis_z"], wx0, RES2["j2_st1_Lw"], "M3", 45, None)):
        d_s = LD.SCREW_D[sz]
        w_od, w_t = LD.WASHER[sz]
        x_w = x_wall - Lw - w_t
        JACK[nm] = (x_w, x_w + L_, zc, d_s, x_wall, Lw, w_od)
        add(f"V_jack_screw_{nm}_{sz}x{L_}", xhole(d_s, x_w, x_w + L_, 0, zc).fuse(xhole(d_s * 1.75, x_w - 0.7 * d_s, x_w, 0, zc)), GREY)
        add(f"V_washer9021_{nm}", xhole(w_od, x_w, x_w + w_t, 0, zc).cut(xhole(d_s + 0.4, x_w - 1, x_w + w_t + 1, 0, zc)), GREY)
        add(f"V_tension_spring_{nm}", xhole(TS.De, x_wall - Lw, x_wall, 0, zc).cut(xhole(TS.De - 2 * TS.d, x_wall - Lw - 1, x_wall + 1, 0, zc)), RED)
    return JACK


# ================================================================= LOOSE J2 STOP POSTS (j2_v4 STOP, m2pre L18)
ST = j2_v4.STOP
pw, ph, pt = ST["pad"]
pb, ptk = ST["post"]
hwr, xc = ST["root_half_w"], ST["xc"]
f_ext, f_wing, f_t = ST["foot"]
z_top_p = ST["contact_z"] + ph / 2 + 3.0
POST_SCREW_L = 8                                                      # M3 x 8: 4 mm foot + 4 mm into the insert


def add_stop_posts(m):
    """Q14 posts with their pads, and their inserts in Q02. Returns POSTS: per post its angle, foot and insert points."""
    add, doc = m.add, m.doc
    POSTS = {}
    for nm, th, sg, y_col in (("hi", A["j2_stop"], 1.0, ST["y_col"][0]), ("lo", A["j2_stop_lo"], -1.0, ST["y_col"][1])):
        ys = lambda a, b: sorted((sg * a, sg * b))
        post = box(xc - pb / 2, xc + pb / 2, *ys(y_col, y_col + ptk), G2["floor_top"], z_top_p)
        if y_col > hwr + pt + 0.01:                                       # finger over the lower stage-2 strand
            post = post.fuse(box(xc - pb / 2, xc + pb / 2, *ys(hwr + pt, y_col + 0.01), ST["finger_z0"], z_top_p))
        foot = box(xc - pb / 2 - f_wing, xc + pb / 2 + f_wing, *ys(y_col, y_col + ptk + f_ext), G2["floor_top"], G2["floor_top"] + f_t)
        post = post.fuse(foot)
        ins_xy = [(xc + sx * (pb / 2 + f_wing / 2), sg * (y_col + ST["ins_in"])) for sx in (-1, 1)]
        for x_, y_ in ins_xy:
            post = post.cut(cyl(M3C / 2, G2["floor_top"] - 1, G2["floor_top"] + f_t + 1, x_, y_))
        pad = box(xc - pw / 2, xc + pw / 2, *ys(hwr, hwr + pt), ST["contact_z"] - ph / 2, ST["contact_z"] + ph / 2)
        for sh_ in (post, pad, foot):
            sh_.rotate(V(0, 0, 0), V(0, 0, 1), th)
            sh_.translate(V(L1, 0, 0))
        ins_w = []
        for x_, y_ in ins_xy:
            a_ = math.radians(th)
            ins_w.append((L1 + x_ * math.cos(a_) - y_ * math.sin(a_), x_ * math.sin(a_) + y_ * math.cos(a_)))
        POSTS[nm] = dict(th=th, foot=foot, ins=ins_w)
        add(f"Q14_J2_stop_post_{nm}", post.removeSplitter(), BLUE, "Printed")
        add(f"V_stop_pad_{nm}_3mm_shore70", pad, (0.1, 0.1, 0.1))
    q02 = doc.getObject("Q02_J2_floor_block")
    q02s = q02.Shape
    for nm, d_ in POSTS.items():                                           # post inserts in the J2 floor block
        for x_, y_ in d_["ins"]:
            q02s = q02s.cut(cyl(INS3_D / 2, G2["floor_top"] - INS3_DEPTH, G2["floor_top"] + 0.01, x_, y_))
    q02.Shape = q02s
    return POSTS


# ================================================================= J2 HOME SWITCH (m2pre L19): loose bracket, 2 M3 into Q02 inserts
# Local frame: x radial from the J2 axis along SW2_ANG, y tangential. Switch flat on the column top, 2 M2 self-tapping from above.
COL_X = (BX0 - 1.0, BX0 + 11.3)
FOOT_X1 = BX0 + 20.0
SW_INS = [(BX0 + 15.5, sy * 6.5) for sy in (-1, 1)]
_a = math.radians(SW2_ANG)
SW_INS_W = [(L1 + x_ * math.cos(_a) - y_ * math.sin(_a), x_ * math.sin(_a) + y_ * math.cos(_a)) for x_, y_ in SW_INS]


def add_home_switch(m):
    """Q15 bracket, the KW11 switch and its lever, the bracket inserts in Q02."""
    add, doc = m.add, m.doc
    sb2 = box(COL_X[0], COL_X[1], -11.0, 11.0, G2["floor_top"], SW2_Z0)
    sb2 = sb2.fuse(box(COL_X[0], FOOT_X1, -11.0, 11.0, G2["floor_top"], G2["floor_top"] + 4.0))
    for x_, y_ in SW_INS:
        sb2 = sb2.cut(cyl(M3C / 2, G2["floor_top"] - 1, G2["floor_top"] + 5, x_, y_))
    for dt in (-4.75, 4.75):                                             # KW11 mounting holes (9.5 pitch), M2 self-tapping
        sb2 = sb2.cut(cyl(P.cad("tap_m2") / 2, SW2_Z0 - 8.0, SW2_Z0 + 1, BX0 + 7.4, dt))
    swb2 = box(BX0, BX0 + 10.3, -10.0, 10.0, SW2_Z0, SW2_Z0 + 6.4)
    lev2 = cyl(ROLL_R, SW2_Z0 + 1.7, SW2_Z0 + 4.7, RCX, ROLL_Y).fuse(box(BX0 - 2.0, BX0 - 0.5, ROLL_Y - 0.5, 8.0, SW2_Z0 + 2.7, SW2_Z0 + 3.7))
    for sh_ in (sb2, swb2, lev2):
        sh_.rotate(V(0, 0, 0), V(0, 0, 1), SW2_ANG)
        sh_.translate(V(L1, 0, 0))
    add("Q15_J2_home_switch_bracket", sb2.removeSplitter(), BLUE, "Printed")
    add("V_J2_home_switch_KW11", swb2, (0.8, 0.1, 0.1))
    add("V_J2_home_switch_lever", lev2.removeSplitter(), (0.8, 0.1, 0.1))
    q02 = doc.getObject("Q02_J2_floor_block")
    q02s = q02.Shape
    for x_, y_ in SW_INS_W:
        q02s = q02s.cut(cyl(INS3_D / 2, G2["floor_top"] - INS3_DEPTH, G2["floor_top"] + 0.01, x_, y_))
    q02.Shape = q02s


# ================================================================= L1 CABLE PATH (j2_v4 sec. 0, cable_v11; m2pre L19)
# Bundle (J1 OD, the larger) on the J1 axis out of the J1 tube top into a chamber in Q01 (tie block Q18 keyed in the slot at the
# j2_v4 tie height, R_bend up and over), a straight fall along L1 in the duct Q16 between the spars, R_bend up under Q02 into the
# J2 tube. The two bends are joined by their common tangent, so the duct has one straight part (straight lid Q17).
OD_B = cable_v11.RES["J1"]["od"]
RB = IN2["R_bend"]
TIE1 = (G1["tube_z"][1], G1["tube_z"][1] + IN2["tie_h"])            # j2_v4: chan_j1 = tube top + tie + R_bend
CA = (RB, TIE1[1])                                                  # bend A centre (x, z): vertical on the J1 axis -> down the slope
CB = (L1 - RB, G2["tie_lo"][0])                                     # bend B centre: up into the J2 tube on its axis
_dx, _dz = CB[0] - CA[0], CB[1] - CA[1]
ALPHA = 0.0
for _ in range(60):                                                 # common (crossed) tangent: dx sin(a) + dz cos(a) = 2 R
    ALPHA -= (_dx * math.sin(ALPHA) + _dz * math.cos(ALPHA) - 2 * RB) / (_dx * math.cos(ALPHA) - _dz * math.sin(ALPHA))
PA = lambda th: V(CA[0] - RB * math.cos(th), 0, CA[1] + RB * math.sin(th))   # noqa: E731
PB = lambda ph: V(CB[0] + RB * math.sin(ph), 0, CB[1] - RB * math.cos(ph))   # noqa: E731
T1, T2 = PA(math.pi / 2 + ALPHA), PB(-ALPHA)
DIR = (T2 - T1).normalize()
SLOPE_DEG = math.degrees(ALPHA)


def arc(f, a0, a1):
    return Part.Arc(f(a0), f((a0 + a1) / 2), f(a1)).toShape()


def zline(x):                                                       # bundle centre Z on the straight part
    return T1.z + (x - T1.x) * DIR.z / DIR.x


def sweep_prof(edges, pts2d, solid=True):
    """Sweep a profile given as (y, h) points (h along the in-plane normal, up = +h) along XZ-plane edges."""
    w_ = Part.Wire(edges)
    e0 = w_.OrderedEdges[0]
    p0 = e0.valueAt(e0.FirstParameter)
    t_ = e0.tangentAt(e0.FirstParameter)
    n_ = V(-t_.z, 0, t_.x)
    pr_ = Part.makePolygon([p0 + V(0, y_, 0) + n_ * h_ for y_, h_ in pts2d + [pts2d[0]]])
    return w_.makePipeShell([pr_], solid, True)


def rect(w, lo, hi):
    return [(-w, lo), (w, lo), (w, hi), (-w, hi)]


WI = OD_B / 2 + 0.5                                                 # duct inner half width / floor under the bundle
WALL = 2.0
WO = WI + WALL
LO_I, LO_O, HI_D = -WI, -WI - WALL, WI                              # duct floor (inner / outer), wall tops (bundle top + 0.5)
LID_T = 1.6
CLR = 0.2
DUCT_SCREW_L = 12
X_D0 = R_HUB - 8.0                                                  # duct tongue 8 mm into the Q01 chamber (slides in along the slope)
X_D1 = L1 - 2.0                                                     # straight duct to under the J2 axis: the bundle rises out of
p_d0 = T1 + DIR * ((X_D0 - T1.x) / DIR.x)                           # its open top on bend B into the Q02 tunnel (prints flat)
p_d1 = T1 + DIR * ((X_D1 - T1.x) / DIR.x)
X_WING = (L1 - 60.0, L1 - 30.0)                                     # two wings under Q02, one M3 each (opposite sides)
WING_Y = WO + 4.5
DUCT_INS = [(X_WING[0], WING_Y), (X_WING[1], -WING_Y)]
WC = WO + CLR
TB = (6.0, WI + 1.5)                                                # tie block half length (x), half width (y)
TIE2 = G2["tie_lo"]
R_PASSAGE = TUBE_ID / 2 - LEDGE + 2.0                               # Q02 bundle passage radius (Q02 section)
RI2 = OD_B / 2 + 0.2
RO2 = RI2 + 1.6
STEM_X = (RO2 - 1.0, math.sqrt((R_PASSAGE - 0.3) ** 2 - 3.5 ** 2))  # stem inside the passage, 0.3 clear of its wall
FL2_X = (STEM_X[0], 30.0)
TIE2_INS = [(24.0, sy * 11.0) for sy in (-1, 1)]
TIE2_SCREW_L = 8


def add_cable_path(m):
    """Q16 duct, Q17 lid, the Q01 chamber, Q18 tie block, Q19 hub cover, the Q02 tunnel and duct inserts, the bundle,
    Q20 J2 lower tie and its inserts."""
    add, doc = m.add, m.doc
    E_LINE = Part.LineSegment(p_d0, p_d1).toShape()
    E_B_FULL = arc(PB, -ALPHA, math.pi / 2)
    duct = sweep_prof([E_LINE], [(-WO, LO_O), (WO, LO_O), (WO, HI_D), (WI, HI_D), (WI, LO_I), (-WI, LO_I), (-WI, HI_D), (-WO, HI_D)])
    for x_, y_ in DUCT_INS:
        pa_, pb_ = (T1 + DIR * ((x_ + d_ - T1.x) / DIR.x) for d_ in (-5.0, 5.0))
        wing = sweep_prof([Part.LineSegment(pa_, pb_).toShape()], [(min(0.0, y_ - 4.5), LO_O), (max(0.0, y_ + 4.5), LO_O),
                                                                  (max(0.0, y_ + 4.5), 40.0), (min(0.0, y_ - 4.5), 40.0)])
        wing = wing.common(box(0, 600, -100, 100, 0, Q02_Z0))          # flat top on the Q02 underside, bottom = duct floor plane
        zb = wing.BoundBox.ZMin
        wing = wing.cut(cyl(M3C / 2, zb - 1, Q02_Z0 + 1, x_, y_)).cut(cyl(3.3, zb - 1, Q02_Z0 - (DUCT_SCREW_L - 4.5), x_, y_))
        duct = duct.fuse(wing)
    duct = duct.cut(sweep_prof([E_LINE.copy()], rect(WI, LO_I, HI_D + 40.0)))   # keep the channel clear of the wings
    for xt in (X_D0 + 14.0, L1 - 90.0):                                  # cable-tie slot pairs in the floor
        for sy in (-1, 1):
            sl_ = cbox(xt, sy * (WI - 0.4), 2.0, 4.5, zline(xt) - 20, zline(xt) + LO_I + 0.01)
            duct = duct.cut(sl_)
    add("Q16_L1_cable_duct", duct.removeSplitter(), (0.85, 0.85, 0.9), "Printed")
    # straight lid from the Q01 hub face to the Q02 rear face: top plate + two skirts outside the walls (prints flat, top down)
    x_l0, x_l1 = R_HUB + 1.5, Q02_X[0] - 2.0
    p_l0, p_l1 = T1 + DIR * ((x_l0 - T1.x) / DIR.x), T1 + DIR * ((x_l1 - T1.x) / DIR.x)
    lid = sweep_prof([Part.LineSegment(p_l0, p_l1).toShape()], rect(WO + 1.35, HI_D, HI_D + LID_T))
    for sy in (-1, 1):
        lid = lid.fuse(sweep_prof([Part.LineSegment(p_l0 + V(0, sy * (WO + 0.75), 0), p_l1 + V(0, sy * (WO + 0.75), 0)).toShape()],
                                  rect(0.6, HI_D - 3.0, HI_D + LID_T)))   # skirts outside the walls (snap fit)
    add("Q17_L1_duct_lid", lid.removeSplitter(), (0.85, 0.85, 0.9), "Printed")
    # Q01 chamber: bend bed (duct envelope round bend A and along the slope), tie-block pocket on the axis, open to the top
    E_A = arc(PA, 0.0, math.pi / 2 + ALPHA)
    cham = sweep_prof([E_A, Part.LineSegment(T1, T1 + DIR * ((R_HUB + 2.0 - T1.x) / DIR.x)).toShape()], rect(WC, LO_O - CLR, HI_D + 5.0))
    cham = cham.fuse(box(-TB[0] - CLR, TB[0] + CLR, -WC, WC, TIE1[0], 200.0))
    cham = cham.fuse(box(TB[0], R_HUB + 2.0, -WC, WC, zline(R_HUB) + 2.0, 200.0))
    q01 = doc.getObject("Q01_L1_hub_tail")
    q01.Shape = q01.Shape.cut(cham).removeSplitter()
    # Q18 tie block: keyed in the chamber (no twist), C-shaped round the bundle (clips on sideways past the connectors), one cable tie
    tb = box(-TB[0], TB[0], -min(TB[1], WC - CLR), min(TB[1], WC - CLR), TIE1[0] + 0.01, TIE1[1])
    tb = tb.cut(cyl(OD_B / 2 + 0.2, TIE1[0] - 1, TIE1[1] + 1)).cut(box(0.0, TB[0] + 1, -OD_B * 0.4, OD_B * 0.4, TIE1[0] - 1, TIE1[1] + 1))
    _w = min(TB[1], WC - CLR)
    tb = tb.cut(box(-TB[0] - 1, TB[0] + 1, -_w - 1, _w + 1, TIE1[0] + 1.0, TIE1[0] + 3.0)
                .cut(box(-TB[0] + 0.8, TB[0] + 2, -_w + 0.8, _w - 0.8, TIE1[0], TIE1[1])))           # 0.8 deep tie groove, back and sides
    add("Q18_L1_tie_block", tb.removeSplitter(), (0.85, 0.85, 0.9), "Printed")
    # Q19 hub cover over the chamber (flat plate on the hub top, one friction tongue in the tie pocket)
    hc = box(-TB[0] - 2.0, R_HUB - 1.0, -WC - 2.0, WC + 2.0, Q01_TOP, Q01_TOP + LID_T)
    hc = hc.fuse(box(-TB[0] - CLR + 0.15, -TB[0] + 2.0, -WC + 0.15, WC - 0.15, Q01_TOP - 3.0, Q01_TOP + 0.01))
    add("Q19_L1_hub_cover", hc.removeSplitter(), (0.85, 0.85, 0.9), "Printed")
    q02 = doc.getObject("Q02_J2_floor_block")
    # Q02: groove in the underside for the duct end, a tunnel along bend B to the bundle passage, duct inserts from below
    env_ = sweep_prof([Part.LineSegment(T1 + DIR * ((Q02_X[0] - 20.0 - T1.x) / DIR.x), p_d1).toShape()], rect(WC, LO_O - CLR, HI_D + CLR))
    env_ = env_.fuse(sweep_prof([E_B_FULL.copy()], rect(WC, -OD_B / 2 - 0.7, OD_B / 2 + 0.7)))
    grv = None
    x_ = Q02_X[0] - 1.0
    while x_ < L1 + 12.0:                                               # staircase roof: each step a flat 2 x WC bridge (upright print)
        sl_ = env_.common(box(x_, x_ + 3.0, -50, 50, 0, 300))
        if sl_.Volume > 0:
            b_ = box(x_, x_ + 3.0, -WC, WC, Q02_Z0 - 1.0, max(sl_.BoundBox.ZMax, Q02_Z0 + 0.5))
            grv = b_ if grv is None else grv.fuse(b_)
        x_ += 3.0
    q02s = q02.Shape.cut(grv)
    for x_, y_ in DUCT_INS:
        q02s = q02s.cut(cyl(INS3_D / 2, Q02_Z0 - 0.01, Q02_Z0 + INS3_DEPTH, x_, y_))
    q02.Shape = q02s.removeSplitter()
    # the bundle itself (vendor): J1 tube top -> bend A -> slope -> bend B -> up the J2 tube to the tube top
    E_UP = Part.LineSegment(PB(math.pi / 2), V(L1, 0, G2["tube"][1])).toShape()
    bpath = Part.Wire([Part.LineSegment(V(0, 0, G1["tube_z"][1] - 20.0), PA(0.0)).toShape(), arc(PA, 0.0, math.pi / 2 + ALPHA),
                       Part.LineSegment(T1, T2).toShape(), E_B_FULL.copy(), E_UP])
    bundle = bpath.makePipeShell([Part.Wire(Part.makeCircle(OD_B / 2, V(0, 0, G1["tube_z"][1] - 20.0), V(0, 0, 1)))], True, True)
    add("V_bundle_L1", bundle, (0.9, 0.9, 0.6))
    # Q20 J2 lower tie (j2_v4 tie_lo: the J2 twist anchor): U-ring at the tie height in the Q02 bundle passage, on a stem along
    # the passage wall (+x, away from bend B), from a flange under Q02 (2 M3 x 8 into inserts from below). The cable tie goes
    # round bundle + ring + stem below Q02, then the block is pushed up and screwed (no reaching into the passage).
    q20 = ring(RO2, RI2, TIE2[0], TIE2[1]).cut(box(-RO2 - 1, 0.0, -RI2, RI2, TIE2[0] - 1, TIE2[1] + 1))   # U open toward -x
    q20 = q20.fuse(box(*STEM_X, -3.5, 3.5, Q02_Z0 - 0.01, TIE2[1]))
    q20 = q20.fuse(box(*FL2_X, -14.0, 14.0, Q02_Z0 - 3.0, Q02_Z0))
    for x_, y_ in TIE2_INS:
        q20 = q20.cut(cyl(M3C / 2, Q02_Z0 - 4, Q02_Z0 + 1, x_, y_))
    q20 = q20.cut(box(STEM_X[1] - 0.8, STEM_X[1] + 1, -4.5, 4.5, TIE2[0] + 1.0, TIE2[0] + 3.0))   # tie groove on the stem's back
    q20.translate(V(L1, 0, 0))
    add("Q20_J2_lower_tie", q20.removeSplitter(), (0.85, 0.85, 0.9), "Printed")
    q02s = q02.Shape
    for x_, y_ in TIE2_INS:
        q02s = q02s.cut(cyl(INS3_D / 2, Q02_Z0 - 0.01, Q02_Z0 + INS3_DEPTH, L1 + x_, y_))
    q02.Shape = q02s


def add_vendor(m):
    """J2 tube, L1 spars, the two 6807."""
    add = m.add
    add("V_J2_tube_Al25x2", ring(G1["tube_od"] / 2, TUBE_ID / 2, G2["tube"][0], G2["tube"][1], L1, 0), ALU)
    for sy, nm in ((-1, "L"), (1, "R")):
        add(f"V_L1_spar_{nm}_Al{SP['d']:.0f}x{SP['t']}", xcyl(R_SP, X_TAIL, SPAR_END, sy * Y_SP, Z_SP)
            .cut(xcyl(R_SP - T_SP, X_TAIL - 1, SPAR_END + 1, sy * Y_SP, Z_SP)), ALU)
    for nm, b_ in (("lower", lo), ("upper", up)):
        add(f"V_6807_{nm}", ring(P.BRG["6807"].D / 2, P.BRG["6807"].d / 2, b_[0], b_[1], L1, 0), GREY)


# ================================================================= J2 bonding fixture (j2_v4 sec. 6, lesson E30)
# Step C [G2]: frame (Q01 + spars + Q02) + J2 tube in its Q02 glue socket + sleeve + spacer + the two 6807 slid DRY on the
# sleeve bands. L1 stands upright on a bought Al flat bar 40 x 5 x 350 lying on the table:
#  - T02 square block under the hub: three pads touch Q01's jig-pad annulus (the face squared to the J1 rotor) from below;
#    L1's own weight (plus a water bottle on the tail, check) seats it. Printed upright: pads = top layer, bar face = bed.
#  - T03 V-block at J2: a C round Q02's +y edge (foot under Q02 on the bar, column outside Q02, arm over Q02's top). One
#    continuous 100 deg V touches both ring ODs, its faces square to the foot. A rubber band pulls the rings into the V.
#    Printed lying on its side (a C prism along x): foot face is a wall, the V line lies in the bed plane (XY accuracy for
#    both rings), V faces at 40 deg. One F-clamp holds the foot on the bar.
FX_BAR = (40.0, 5.0, 350.0)
FX_Z = 100.0                                                         # bar top: below everything of module 2 (duct bottom 110.8)
FX_ANN = (G1["plate_step_r"] - 1.0, R_RECESS)                        # the pad annulus (recess ceiling) radii
FX_PAD_R, FX_PAD_A, FX_PAD_W = (FX_ANN[0] + FX_ANN[1]) / 2, (0.0, 120.0, 240.0), 6.0
FX_BLK = (-19.0, 33.0, -30.0, 30.0)                                  # block body under the hub, 1 mm below its Z 121 underside
R_67 = P.BRG["6807"].D / 2
V_HALF = 50.0                                                        # V half angle: 100 deg V, so its faces print at 40 deg (lying, < 44)
V_APEX = R_67 / math.sin(math.radians(V_HALF))                       # V tangent to the ring OD
FX_X = (L1 - 20.0, L1 + 20.0)
FX_COL_Y = (Q02_Y[1] + 4.0, Q02_Y[1] + 20.0)


def add_fixture(m):
    """T02 square block, T03 V-block, the bought Al bar."""
    add, doc = m.add, m.doc
    t02 = box(*FX_BLK, FX_Z, G1["q01_bottom"] - 1.0)
    for a_ in FX_PAD_A:
        px_, py_ = polar(FX_PAD_R, a_)
        t02 = t02.fuse(box(px_ - FX_PAD_W / 2, px_ + FX_PAD_W / 2, py_ - FX_PAD_W / 2, py_ + FX_PAD_W / 2,
                           G1["q01_bottom"] - 1.01, G1["q01_pad_z"]))
    add("T02_J2_fixture_square_block", t02.removeSplitter(), RED, "Tools")
    FX_ARM_Z = (doc.getObject("Q02_J2_floor_block").Shape.BoundBox.ZMax + 1.5, max(lo[1], up[1]) + 2.5)
    t03 = box(*FX_X, -20.0, FX_COL_Y[1], FX_Z, FX_Z + 6.0)                                  # foot (bar contact over y -20..20)
    t03 = t03.fuse(box(*FX_X, *FX_COL_Y, FX_Z, FX_ARM_Z[1]))                                # column outside Q02
    t03 = t03.fuse(box(*FX_X, 0.0, FX_COL_Y[1], *FX_ARM_Z))                                # arm over Q02's top
    _vd = 60.0 / math.tan(math.radians(V_HALF))
    vcut = Part.Face(Part.makePolygon([V(L1 - 60, V_APEX - _vd, 0), V(L1, V_APEX, 0), V(L1 + 60, V_APEX - _vd, 0), V(L1 - 60, V_APEX - _vd, 0)]))
    vcut = vcut.extrude(V(0, 0, FX_ARM_Z[1] - FX_ARM_Z[0] + 20.0))
    vcut.translate(V(0, 0, FX_ARM_Z[0] - 10.0))
    t03 = t03.cut(vcut)                                                  # the apex is never touched (rings meet the faces)
    add("T03_J2_fixture_V_block", t03.removeSplitter(), RED, "Tools")
    add("V_fixture_bar_Al40x5x350", box(-25.0, -25.0 + FX_BAR[2], -FX_BAR[0] / 2, FX_BAR[0] / 2, FX_Z - FX_BAR[1], FX_Z), ALU)   # bought: Vendor group (not a print)


# T04 J2 feeler forks (review m2release M4; as the module-1 P25, review m1final K4): one tine per step of j1_v4.FORK_STEP
# over j2_v4's spring-corner range, numbered by the step offset; <= 6 tines per piece (bed). Tine thickness = the spring
# length it gauges (washer face to wall face); the slot straddles the spring.
FORK_STEP, FORK_PIECE = j1_v4.FORK_STEP, 6
F_SLOT, F_PRONG, F_BRIDGE = TS.De + 1.0, 4.0, 3.0
F_TAIL = 2.0                     # prongs reach this far past the spring (stage 1: 2.75 mm free above the sled ledge, check [16])
F_DEPTH = TS.De + F_BRIDGE + F_TAIL                                       # tine depth: bridge + spring + tail
FORKS2 = {nm_: (int(RES2[f"j2_{nm_}_fork_lo"]), int(RES2[f"j2_{nm_}_fork_hi"]) - int(RES2[f"j2_{nm_}_fork_lo"]) + 1)
          for nm_ in ("st2", "st1")}                                  # per stage: lowest step, number of tines


def add_forks(m):
    """T04 feeler forks, <= FORK_PIECE tines per piece."""
    add = m.add
    for bi_, nm_ in enumerate(("st2", "st1")):
        lo_, hi_ = int(RES2[f"j2_{nm_}_fork_lo"]), int(RES2[f"j2_{nm_}_fork_hi"])
        ks_all = list(range(lo_, hi_ + 1))
        pitch_ = F_SLOT + 2 * F_PRONG + 3.0
        for pc_, k0_ in enumerate(range(0, len(ks_all), FORK_PIECE)):
            ks_ = ks_all[k0_:k0_ + FORK_PIECE]
            fx0, fy0 = -160.0, -260.0 - 45.0 * (4 * bi_ + pc_)
            fk_ = box(fx0 - 17.0, fx0 + len(ks_) * pitch_ + 5.0, fy0 - 12.0, fy0, 0, 3.0)                        # handle (stage label left)
            for m_, k_ in enumerate(ks_):
                tk_ = RES2[f"j2_{nm_}_Lw"] + k_ * FORK_STEP
                x0_ = fx0 + m_ * pitch_
                t_ = box(x0_, x0_ + F_SLOT + 2 * F_PRONG, fy0, fy0 + F_DEPTH, 0, tk_).cut(
                    box(x0_ + F_PRONG, x0_ + F_PRONG + F_SLOT, fy0 + F_BRIDGE, fy0 + F_DEPTH + 1, -1, tk_ + 1))
                fk_ = fk_.fuse(t_).cut(text_solid(f"{k_:+d}" if k_ else "0", 4.0, x0_ + F_PRONG + F_SLOT / 2, fy0 - 6.0, 3.0 - 0.6, 1.0))
            fk_ = fk_.cut(text_solid("S" + nm_[-1], 4.0, fx0 - 8.0, fy0 - 6.0, 3.0 - 0.6, 1.0))              # stage on the handle
            add(f"T04_J2_feeler_fork_{nm_}_{pc_}", fk_.removeSplitter(), RED, "Tools")


def l2_local(rt, cap, pu):
    """The J2 rotating group in the L2 frame: rotor + cap + pusher + L2 spar stubs (for the J2 sweeps)."""
    SPAR_STUB = [Part.makeCylinder(P.cad("socket_16") / 2 - 0.15, 120.0 - X_SOCK, V(X_SOCK, sy * A["spar2_y"], ZC2), V(1, 0, 0)) for sy in (-1, 1)]
    L2_LOCAL = Part.makeCompound([rt, cap, pu] + SPAR_STUB)
    return L2_LOCAL


def l2_pose(m, t2):
    """The J2 rotating group at J2 = t2 deg, in the L1 frame."""
    m_ = m.l2_local.copy()
    m_.rotate(V(0, 0, 0), V(0, 0, 1), t2)
    m_.translate(V(L1, 0, 0))
    return m_


# ================================================================= HARDWARE THE CAD DOES NOT DRAW (screws, inserts, nuts)
STD_L = (4, 5, 6, 8, 10, 12, 16, 20, 25)
INS_ENG = (3.0, P.INSERT["M3"].L + 0.8)                             # into an insert: >= 3 mm, <= the hole depth
CAR_ENG = (2.0, MG.car_thread - 0.5)                                 # into an MGN9C carriage thread (j1cad2 H4)
MOT_ENG = (2.4, j1deck_v1.NEMA_M3_DEPTH)                             # into the NEMA 17 face (user confirms the depth, feedback §4)


def pick_L(clamp, eng):
    ok_ = [L_ for L_ in STD_L if clamp + eng[0] <= L_ <= clamp + eng[1]]
    return ok_[-1] if ok_ else None


def hardware(posts):
    """(HW_SCREWS, HW, INSERTS_M2): screw rows (sub-assembly, use, size, clamp, engagement, count; typed lengths as
    (L, None)), the hardware list (sub-assembly, kind, spec, count) and the inserts per part. posts: build()'s m.posts."""
    POSTS = posts
    HW_SCREWS = [
        ("A J2 joint", "cap to rotor inserts", "M3", IN2["cap_flange"], INS_ENG, len(INS_ANG)),
        ("C Tail drive", "sled to the L1 carriage", "M3", 3.0, CAR_ENG, 4),
        ("C Tail drive", "bridge to the sled legs", "M3", bz1_ - bz0_, INS_ENG, 2),
        ("C Tail drive", "M2 base plate to its carriage", "M3", pz1 - pz0, CAR_ENG, 4),
        ("C Tail drive", "motor to the upper bracket", "M3", 2.0, MOT_ENG, 4),
        ("C Tail drive", "upper bracket legs", "M3", (L_LEG, None), None, 2),
        ("C Tail drive", "L1 rail into Q01", "M3", (RAIL_SCREW_L, None), None, len(RAIL_HOLES_L1)),
        ("C Tail drive", "M2 rail into the sled", "M3", (RAIL_SCREW_L, None), None, len(RAIL_HOLES_M2)),
        ("B Stops + home", "stop posts into Q02", "M3", (POST_SCREW_L, None), None, sum(len(d_["ins"]) for d_ in POSTS.values())),
        ("B Stops + home", "switch bracket into Q02", "M3", 4.0, INS_ENG, len(SW_INS)),
        ("D Cable path", "duct wings into Q02", "M3", (DUCT_SCREW_L, None), None, len(DUCT_INS)),
        ("D Cable path", "J2 lower tie into Q02", "M3", (TIE2_SCREW_L, None), None, len(TIE2_INS)),
    ]
    HW = []
    for sa, use, size, clamp, eng, n in HW_SCREWS:
        L_ = clamp[0] if isinstance(clamp, tuple) else pick_L(clamp, eng)
        HW.append((sa, "Socket head screw", f"ISO 4762 {size} × {L_} ({use})", n))
    # KW11 screws M2 x 12: an M2 x 8 bit only 1.6 mm into Q15 (2_elbow/build_assembly.py, 2026-12-08)
    HW += [("B Stops + home", "Button head screw", "M2 × 12 (KW11 switch, through its 6.4 mm body; cuts its own thread in Q15)", 2),
           ("C Tail drive", "Square nut", "DIN 562 M4 (sled, stage-2 jack screw)", 1),
           ("C Tail drive", "Square nut", "DIN 562 M3 (M2 base plate, stage-1 jack screw)", 1)]
    INSERTS_M2 = {"M3 rotor (cap)": len(INS_ANG), "M3 Q01 (L1 rail)": len(RAIL_HOLES_L1), "M3 sled (bridge legs)": 2,
                  "M3 sled (M2 rail)": len(RAIL_HOLES_M2), "M3 M2 base plate (legs)": 2,
                  "M3 Q02 (posts, switch, duct, tie)": sum(len(d_["ins"]) for d_ in POSTS.values()) + len(SW_INS) + len(DUCT_INS) + len(TIE2_INS)}
    return HW_SCREWS, HW, INSERTS_M2


def build() -> PartsDoc:
    """All of module 2 in the document "Elbow" (an open one is replaced). Returns the PartsDoc with .mark (Q01 glue
    groove), .jack, .posts, .l2_local (see the functions that make them)."""
    m = PartsDoc(DOC, ("Printed", "Vendor", "Tools"))
    add = m.add
    q, m.mark = q01_hub_tail()
    add("Q01_L1_hub_tail", q, BLUE, "Printed")
    add("Q02_J2_floor_block", q02_floor_block(), BLUE, "Printed")
    add("Q03_J2_inner_sleeve", inner_sleeve(), GREEN, "Printed")
    add("Q04_J2_spacer_ring", spacer_ring(), GREEN, "Printed")
    rt, pu, cap, co, clip = rotor(), pusher(), j2_cap(), collar(), cassette_clip()
    # place the rotating group at J2 (display angle J2_SHOW, L2 frame -> L1 frame)
    for nm, sh, col in (("Q05_J2_rotor_100T_L2_root", rt, ORANGE), ("Q06_J2_pusher", pu, GREEN), ("Q07_J2_cap", cap, ORANGE)):
        sh = sh.removeSplitter()
        sh.rotate(V(0, 0, 0), V(0, 0, 1), J2_SHOW)
        sh.translate(V(L1, 0, 0))
        add(nm, sh, col, "Printed")
    co.translate(V(L1, 0, 0))
    add("Q08_J2_collar", co.removeSplitter(), GREEN, "Printed")
    for k in range(3):
        c_ = clip.copy()
        c_.translate(V(L1 + 120.0, -60.0 + 30.0 * k, 0))
        add(f"T01_J2_cassette_clip_{k}", c_, RED, "Tools")
    for a in SP_ANG:
        x_, y_ = pol(IN2["spring_r"], a + J2_SHOW)
        add(f"V_spring_J2_{int(a)}", ring(P.SPRING.De / 2, P.SPRING.De / 2 - P.SPRING.d, G2["pusher_body"][1] - IN2["push_pocket"],
                                          G2["pocket_ceiling"], L1 + x_, y_), GREY)
    for nm, sh, col in (("Q09_J2_sled", sled(), BLUE), ("Q10_J2_bridge", bridge(), BLUE),
                        ("Q11_J2_pulley_30T_72T", pulley_pair(), ORANGE), ("Q12_M2_base_plate", m2_base_plate(), GREEN),
                        ("Q13_M2_upper_bracket", m2_upper_bracket(), GREEN)):
        add(nm, sh.removeSplitter(), col, "Printed")
    m.jack = add_tail_vendor(m)
    m.posts = add_stop_posts(m)
    add_home_switch(m)
    add_cable_path(m)
    add_vendor(m)
    add_fixture(m)
    add_forks(m)
    m.doc.recompute()
    m.l2_local = l2_local(rt, cap, pu)
    return m
