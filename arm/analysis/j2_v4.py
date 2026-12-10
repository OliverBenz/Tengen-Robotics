"""Module 2 v4.2: the J2 elbow joint on the J1 parts (tube 25 x 2, 2 x 6807, the same coil springs), D53/D54/D56.

Concept ("inverted J1"): at J2 the Al tube is the STATIONARY axle, bonded upright in a socket in the L1 elbow floor. The
rotating part is ONE printed J2 rotor that holds both 6807 outer rings, carries the 100T GT2 teeth (10 mm loop) and the
L2 spar sockets (teeth and seats in one print: A2; no printed torque joint: A1).

Ring assignment (review Z5, B12): the L2 moment turns with the rotor, so the OUTER rings carry a point load and the
INNER rings (on the stationary tube) a circumferential load. Therefore:
  - inner rings: epoxy on a printed INNER SLEEVE (a plain tube with two bond-rib bands, no shoulder: the rings slide off
    it upward for the dry fixture step; a separate loose printed SPACER RING between the inner rings, review m2pre L1),
    which is glued on the commodity tube 25 x 2 (glue gap, so the tube tolerance does not matter, review B-1); lower
    inner ring on a floor boss. One adhesive for every joint of the robot: structural epoxy (review B-17);
  - lower outer ring: epoxy in a bond-rib bore on a lip at the rotor bottom (dropped in from above, no press: review
    B-8);
  - upper outer ring: sand-to-fit bore (prints undersize, sanded until the ring drops in without rock: review B-10;
    point load: correct ring to be loose), pushed DOWN by 6 coil springs in the L2 cap (screwed on the rotor top)
    through a printed pusher ring. The preload loop is cap -> springs -> upper outer -> balls -> upper inner -> spacer
    -> lower inner -> balls -> lower outer
  -> rotor lip -> rotor -> cap: the stack is rotor height + cap + 2 bearing widths + spacer + pusher. The upper inner
   ring's epoxy cures while the springs press the bearing onto the spacer ring (review N1). One axial locator per ring:
   lower inner on the floor boss, upper inner on the spacer, lower outer on the rotor lip, upper outer under the pusher
   (m2pre L1).

The bundle (D52) comes along L1 below the elbow floor, bends up (R 18) into the tube bottom, is tied there, twists
inside the stationary tube and is tied again in the L2 cap above the collar.

Checks (each can fail): [0] Z stack, bundle, gaps; [1] bearings; [2] preload stack at the corners; [3] bonds;
[4] belts and spring tensioners on MGN9 rails (Y6/Z6/P1); [5] J2 range and hard stops (Y7/Z10); [6] tilt budget,
    fixture, calibration (Z7/Z9); [7] mass. Writes analysis/results/j2_v4.md.
"""
import contextlib
import json
import io
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "hardware", "lib"))
import arm_v1  # noqa: E402
import cycle_v11  # noqa: E402
import drivetrain  # noqa: E402
import j1_v4  # noqa: E402
import params  # noqa: E402
import verify  # noqa: E402
import cable_v11  # noqa: E402

OUT = os.path.join(HERE, "results", "j2_v4.md")
G = 9.81
A_ = params.ARM
BRG, SP = j1_v4.BRG, params.SPRING
N_SP = SP.n_per_joint["J2"]
MU_SLIDE = 0.30          # steel outer ring in the PETG slide bore (review P3)
# K: the bore is test-fitted COLD (rotor 3 min in a zip bag in ice water, R10): a concave PETG bore shrinks onto the
#    ring when cold (S9)
DT_SAND = 15.0
CLEAR_SLIDE = tuple(c + 47.0 * (70e-6 - 12e-6) * DT_SAND for c in j1_v4.CLEAR_SAND)   # mm at 20 °C after cold sanding
V_TOL = 0.04             # mm: the two Vs of the printed fixture V-block (one print) relative to each other (S6)
# mm radial: a dry 6807 on the sleeve's bond ribs vs the same ring glued there later (same contact ribs)
RING_REPEAT = 0.02
SQUARE_TOL = 0.05        # mm over 40: printed square block on the bar, its face on Q01's pad face (S6)
PAPER = 0.10             # mm: printer paper strip, bar acceptance (P13)
BAR = (40.0, 350.0)      # mm: Al flat bar width, length
# mm: height of a pick/place point away from its calibration height (stone/board thickness spread, Z7)
DZ_XY = 6.0
XY_TILT_LIM = 0.15       # mm: XY error budget share for axis tilt (D35 accuracy budget)
LATENCY = 0.002          # s: opto -> step generator stop (firmware loop)
BUFFER = 10.0            # mm: spring-buffered cup holder stroke (shopping list, D44)
# L1 frame (review m2pre L15): two Al 16 x 1 spars at y +-30 between Q01 and Q02
SPAR_FREE = 194.0        # mm: free spar length between the Q01 and Q02 sockets (system CAD)
SPAR_Y = params.L1_SPAR["y"]   # mm: spar half spacing
E_AL, G_AL = 69000.0, 26000.0
# spar sockets (L9): Q01 / Q02 socket lengths and the printed angle error of a bore axis against a printed face
# mm: bonded spar lengths in Q01 / Q02 (system check report 'spars seated'; part CAD re-reads, L28)
SOCK_Q01, SOCK_Q02 = 77.0, 49.0
# rad: 0.1 mm over 40 mm, one printed bore axis vs a printed reference (hole scatter + layer lean)
PRINT_ANGLE = 0.10 / 40.0
# L1 masses while Q01 is glued onto J1 (L8): estimates until the module 2 CAD weighs them (L16)
# kg, mm (hub + tail plate + wall): estimate, replaced by the module-2 CAD below when built
M_Q01, X_Q01 = 0.150, -60.0
M_Q02 = 0.126                   # kg at J2 (floor block + tube + sleeve): estimate, idem
_MP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "2_elbow", "mass_props.json")
if os.path.exists(_MP):         # CAD -> JSON -> physics (as arm_v1 with mass_props.json; review m2pre L16)
    _pm = json.load(open(_MP, encoding="utf-8"))["parts"]
    M_Q01, X_Q01 = _pm["Q01_L1_hub_tail"]["g"] / 1000, _pm["Q01_L1_hub_tail"]["x"]
    M_Q02 = sum(_pm[n]["g"] for n in ("Q02_J2_floor_block", "V_J2_tube_Al25x2", "Q03_J2_inner_sleeve")) / 1000
M_J2_EST = 0.175                # kg: J2 joint (sec. 7 estimate) hanging on the Q02 end
# mm: OVERFILL above the rib tips: the band's valleys are filled flush with the tips with a spatula (that fills the
# actual bond gap 0.20-0.35 radial, m2pre L22) and at most this much stands proud
GLUE_FILM = 0.10
RELIEF = 1.5             # mm: glue-relief groove width = depth under each bore corner (m2pre L22: 1 x 1 held only 1.0x)
# a stage's own setting tolerance may not exceed this (about one fork step of a weak spring, L26)
TOL_MAX = 0.15
# mm: closed rubber GT2 loop length tolerance (assumption: listings give none; 0.1 % of 900, m2pre L2)
BELT_LEN_TOL = 1.0
K_BRG_R, KNOCK, TAU_BOND, PRINT_H = j1_v4.K_BRG_R, j1_v4.KNOCK, j1_v4.TAU_BOND, j1_v4.PRINT_H
DT = drivetrain.design()
ST1 = DT["J2 stage 1 (M2 -> intermediate, on L1 tail)"]
ST2 = DT["J2 stage 2 (intermediate -> J2 hub, along L1)"]

# ------------------------------------------------------------- inputs (mm, Z above the table, L1 frame: J2 axis at x 0)
IN = dict(
    j1_tube_top=j1_v4.GEO["tube_z"][1],   # the bundle leaves J1 here (D52)
    tie_h=4.0,                            # printed tie ring with a Ø6 hose saddle (P18 pattern)
    R_bend=18.0,                          # static bundle bend (cable_v11: hose R_min 15)
    # 11.5 mm: a 10 mm (or 9 mm) GT2 loop + flange clearance, as J1 stage 1 (m2pre L2); Q01's cable chamber + lid pass
    #    under it (Y2 b)
    belt_band=(170.0, 181.5),
    # pulley flanges; stationary <-> stationary clearance (tie ring under the tube)
    flange=1.5, gap=1.5,
    gap_floor=2.0,                        # rotor <-> floor: worst case = 2.0 - boss 0.2 - lip 0.2 >= 1.5 (review P9)
    gap_tie=2.5,                          # cap tie ring <-> collar: worst case >= 1.5 (sec. 0)
    lip=1.5,                              # rotor lip under the lower outer ring (outer-ring face only)
    socket_L=21.0,                        # tube bonded in the L1 floor socket
    # 6807 centre spacing (Z5e; v42b 36 reverted in v42c: the derived XY/height limits pass at 30, R1/R6)
    spacing=30.0,
    pusher=(1.5, 6.0),                    # foot on the upper outer ring face, body 6 mm (ring eversion, review P5)
    cap_gap=1.5,                          # pusher body -> cap underside (must stay open at the shortest working length)
    # collar on the tube top, face on the upper inner ring (light: lift loads only)
    collar_bond=4.0, collar_cap=2.0,
    collar_hole=14.0,                     # >= cable_v11 J2 bore requirement (od + 4)
    boss_od=37.6,                         # floor boss under the lower inner ring: >= 0.5 mm inside land_i (Z15)
    # L2 spars Al 16 x 1 in rotor sockets above the upper flange (3 mm floor wall, S2-11)
    spar2_d=16.0, spar_wall=3.0,
    spring_r=27.0,                        # 6 pockets in the cap, 60 deg apart
    # spring pockets in the pusher top too: the cassette holds the springs at both ends (m2pre L4)
    push_pocket=1.5,
    pusher_r=(22.2, 32.4),                # pusher ring radii: outer wall beside the pockets >= 1 mm (m2pre L23)
    skirt_gap=0.5,                        # pusher outer -> cap skirt inner, radial: the pusher floats axially (B18)
    # cap flange under the M3 heads (seat face -> head), CAD gate realises it (m2pre L12)
    cap_flange=4.0,
)
W_NOM = j1_v4.W_NOM                       # same spring, same working length as J1 -> same force
T100, T30 = ST2[1], ST2[0]


def pd(n):
    return n * 2.0 / math.pi


def stack():
    """Z stack bottom -> top, every value derived from IN and the bearing data."""
    z = {}
    b0, b1 = IN["belt_band"]
    B = BRG["B"]
    z["band"] = (b0, b1)
    z["flange_lo"] = (b0 - IN["flange"], b0)
    z["flange_hi"] = (b1, b1 + IN["flange"])
    z["lo_brg"] = (z["flange_lo"][0], z["flange_lo"][0] + B)
    z["rotor_bottom"] = z["lo_brg"][0] - IN["lip"]
    z["floor_top"] = z["rotor_bottom"] - IN["gap_floor"]
    z["boss"] = (z["floor_top"], z["lo_brg"][0])
    c_lo = sum(z["lo_brg"]) / 2
    z["up_brg"] = (c_lo + IN["spacing"] - B / 2, c_lo + IN["spacing"] + B / 2)
    z["spacer"] = (z["lo_brg"][1], z["up_brg"][0])
    # flush with the upper outer ring (slide bore over its full width)
    z["rotor_top"] = z["up_brg"][1]
    z["pusher_foot"] = (z["rotor_top"], z["rotor_top"] + IN["pusher"][0])
    z["pusher_body"] = (z["pusher_foot"][1], z["pusher_foot"][1] + IN["pusher"][1])
    # springs stand in pusher pockets (m2pre L4)
    z["pocket_ceiling"] = z["pusher_body"][1] - IN["push_pocket"] + W_NOM
    z["cap_seat"] = z["rotor_top"]                               # cap skirt sits on the rotor top face outside r 31
    z["tube"] = (z["floor_top"] - IN["socket_L"], z["up_brg"][1] + IN["collar_bond"])
    z["collar"] = (z["up_brg"][1], z["tube"][1] + IN["collar_cap"])
    z["spar2"] = (z["flange_hi"][1] + IN["spar_wall"], z["flange_hi"][1] + IN["spar_wall"] + IN["spar2_d"])
    z["tie_lo"] = (z["tube"][0] - IN["gap"] - IN["tie_h"], z["tube"][0] - IN["gap"])
    z["chan_j2"] = z["tie_lo"][0] - IN["R_bend"]
    z["tie_hi"] = (z["collar"][1] + IN["gap_tie"], z["collar"][1] + IN["gap_tie"] + IN["tie_h"])
    z["cap_top"] = max(z["tie_hi"][1], z["pocket_ceiling"]) + 2.0
    z["chan_l2"] = z["tie_hi"][1] + IN["R_bend"]
    z["chan_j1"] = IN["j1_tube_top"] + IN["tie_h"] + IN["R_bend"]
    return z


GEO = stack()

# J2 hard stops (system review S2-10): the L2 root's side faces (the socket body, one print with the rotor) hit a pad on
# one of two posts standing on the Q02 floor. Lower stop: the -y face meets a post on the +x side of L1 (no belt there).
# Upper stop: the +y face meets a pad on a FINGER that reaches over the lower stage-2 strand (finger bottom 2.5 mm over
# the belt) from a column standing outside the belt loop; the stop force runs along the finger, only the column bends.
# Frame: L2 frame at the stop (the CAD rotates it by the stop angle). A lug opposite L2 was rejected: L2 (±18° at r 68)
# and a lug together sweep more than 360° minus two posts.
STOP = dict(xc=40.0,                      # pad centre along the root's side face (x in the L2 frame)
            root_half_w=A_["spar2_y"] + 8.0 + 2.5,   # root side face (spar + 2.5 mm wall)
            pad=(10.0, 8.0, 3.0),         # pad length along the face, height, thickness (Shore 70 rubber)
            post=(12.0, 14.0),            # column width along the face b, depth along the stop force t
            # column inner face |y| in the L2 frame: upper stop (outside the belt loop), lower stop
            y_col=(50.0, 35.5),
            finger_z0=GEO["band"][1] + 2.0,
            contact_z=sum(GEO["spar2"]) / 2,
            # loose post (m2pre L18): foot reaches 6 mm outward, a 9 mm wing each side, 4 mm thick
            foot=(6.0, 9.0, 4.0),
            ins_in=3.5)                   # wing inserts (M3, into Q02) 3.5 mm from the column's inner face
STOP["r"] = math.hypot(STOP["xc"], STOP["root_half_w"])     # contact radius
STOP["post_L"] = STOP["contact_z"] - GEO["floor_top"]       # column cantilever from the Q02 floor to the contact height


def stack_terms():
    """W = cap pocket ceiling - pusher top = H_rotor (lip -> top) + d_cap (seat -> ceiling) - 2 B - spacer + plays -
    pusher."""
    z = GEO
    H = z["rotor_top"] - z["lo_brg"][0]
    d_cap = z["pocket_ceiling"] - z["cap_seat"]
    sp_ = z["spacer"][1] - z["spacer"][0]
    h_p = sum(IN["pusher"]) - IN["push_pocket"]                 # pusher foot -> pocket floor
    B, (bl, bh) = BRG["B"], BRG["B_tol"]
    p0, p1 = BRG["play"]
    return [("rotor: lip top → top face (printed)", +1, H, H - PRINT_H, H + PRINT_H),
            ("cap: seat face → pocket ceiling (printed)", +1, d_cap, d_cap - PRINT_H, d_cap + PRINT_H),
            ("lower 6807 width", -1, BRG["B"], B + bl, B + bh),
            ("upper 6807 width", -1, BRG["B"], B + bl, B + bh),
            ("spacer sleeve (printed)", -1, sp_, sp_ - PRINT_H, sp_ + PRINT_H),
            ("lower bearing axial play (taken up)", +1, 0.0, p0, p1),
            ("upper bearing axial play", +1, 0.0, p0, p1),
            ("pusher ring (printed)", -1, h_p, h_p - 0.15, h_p + 0.15)]


def j2_angle(x, y):
    return math.degrees(cycle_v11.ik(x / 1000, y / 1000)[1])


CAL_POINTS = [i * 19 + k for i in (0, 6, 12, 18) for k in (0, 6, 12, 18)]   # 4 x 4 on lines 1/7/13/19 (index i*19 + j)
CAL_9 = [0, 9, 18, 9 * 19, 180, 9 * 19 + 18, 342, 351, 360]                     # 3 x 3 (sensitivity)
# Homing to the motor's electrical index (D54, review P6): the switch only picks the index; the residual is the
# microstep position scatter at the index, taken as 3 % of a full step (1.8° / ratio). Periodic errors: 120T bonded on
# bond ribs, run-out 0.05-0.1 mm -> 0.03-0.06° at J1 (review P6a): 0.06° once per J1 turn + 0.02° at the 30T (4 per J1
# turn).
ERR = dict(jog=0.3, pitch=0.5 / 18, per_j2=0.05, per_j1=0.06, per_j1b=0.02,
           home_j1=0.03 * 1.8 / 18, home_j2=0.03 * 1.8 / 12)   # mm σ, mm/space, deg amplitudes, deg σ


def calib_sim(n_mc=300, e_len=2.0, e_off=3.0, seed=1, cal_idx=None, err=None):
    """Calibration Monte Carlo with a truth model that differs from the fitted one (review Z7).
    Truth: L1/L2 errors ±e_len, J2 offset ±e_off°, board pose, board pitch error (the builder measures 18 spaces with a
    rule: ±pitch mm/space), a periodic J2 error (100T run-out, amplitude per_j2°), and per-power-up homing scatter (σ
    home_j1, home_j2°). Fit: L1, L2, J2 offset, board pose (6 unknowns) from the cal points jogged with σ jog mm
    (pointer touching the board via touch-down). Scale is set by the entered pitch, so a pitch error is not calibratable
    and shows up.
    Returns the 95th percentile and the max cup error over all 361 points after a NEW power-up (new homing scatter)."""
    err = dict(ERR, **(err or {}))
    rnd = random.Random(seed)
    pts = cycle_v11.board_points()
    cal_idx = CAL_POINTS if cal_idx is None else cal_idx

    def fk(L1, L2, q1, q2):
        return (L1 * math.cos(q1) + L2 * math.cos(q1 + q2), L1 * math.sin(q1) + L2 * math.sin(q1 + q2))

    def ikin(L1, L2, x, y):
        c2 = (x * x + y * y - L1 ** 2 - L2 ** 2) / (2 * L1 * L2)
        q2 = math.acos(max(-1, min(1, c2)))
        return math.atan2(y, x) - math.atan2(L2 * math.sin(q2), L1 + L2 * math.cos(q2)), q2

    def b2w(p, x, y, sx=1.0, sy=1.0):
        c, s = math.cos(p[5]), math.sin(p[5])
        x, y = x * sx, y * sy
        return (p[3] + c * x - s * y, p[4] + s * x + c * y)

    def true_q2(t, q2_read, home2):                              # reading -> true joint angle
        return q2_read + t["off2"] + home2 + math.radians(err["per_j2"]) * math.sin(q2_read + t["ph"])

    def true_q1(t, q1_read, home1):
        return (q1_read + home1 + math.radians(err["per_j1"]) * math.sin(q1_read + t["ph1"])
                + math.radians(err["per_j1b"]) * math.sin(4 * q1_read + t["ph1b"]))

    def resid(p, obs):
        r = []
        for (q1, q2), (bx, by) in obs:
            wx, wy = b2w(p, bx, by)
            fx, fy = fk(300 + p[0], 300 + p[1], q1, q2 + p[2])
            r += [fx - wx, fy - wy]
        return r

    def lsq(A, b):
        n = len(A[0])
        N = [[sum(A[k][i] * A[k][j] for k in range(len(A))) for j in range(n)] for i in range(n)]
        v = [sum(A[k][i] * b[k] for k in range(len(A))) for i in range(n)]
        for i in range(n):
            piv = max(range(i, n), key=lambda r_: abs(N[r_][i]))
            N[i], N[piv], v[i], v[piv] = N[piv], N[i], v[piv], v[i]
            for r_ in range(i + 1, n):
                f = N[r_][i] / N[i][i]
                for c_ in range(i, n):
                    N[r_][c_] -= f * N[i][c_]
                v[r_] -= f * v[i]
        x = [0.0] * n
        for i in reversed(range(n)):
            x[i] = (v[i] - sum(N[i][j] * x[j] for j in range(i + 1, n))) / N[i][i]
        return x

    errs = []
    for _ in range(n_mc):
        t = dict(L1=300 + rnd.uniform(-e_len, e_len), L2=300 + rnd.uniform(-e_len, e_len),
                 off2=math.radians(rnd.uniform(-e_off, e_off)), ph=rnd.uniform(0, 2 * math.pi),
                 ph1=rnd.uniform(0, 2 * math.pi), ph1b=rnd.uniform(0, 2 * math.pi),
                 sx=1 + rnd.uniform(-err["pitch"], err["pitch"]) / cycle_v11.GRID[0],
                 sy=1 + rnd.uniform(-err["pitch"], err["pitch"]) / cycle_v11.GRID[1],
                 pose=[0, 0, 0, rnd.uniform(-3, 3), rnd.uniform(-3, 3), math.radians(rnd.uniform(-1, 1))])
        h1, h2 = math.radians(rnd.gauss(0, err["home_j1"])), math.radians(rnd.gauss(0, err["home_j2"]))
        obs = []
        for i in cal_idx:
            bx, by = pts[i]
            wx, wy = b2w(t["pose"], bx, by, t["sx"], t["sy"])
            wx, wy = wx + rnd.gauss(0, err["jog"]), wy + rnd.gauss(0, err["jog"])
            q1t, q2t = ikin(t["L1"], t["L2"], wx, wy)
            # fixed-point inverse of true_q2 / true_q1 (periodic terms small)
            q2r = q2t - t["off2"] - h2
            q1r = q1t - h1
            for _k in range(4):
                q2r = q2t - (true_q2(t, q2r, h2) - q2r)
                q1r = q1t - (true_q1(t, q1r, h1) - q1r)
            obs.append(((q1r, q2r), (bx, by)))
        p = [0.0] * 6
        for _ in range(8):
            r0 = resid(p, obs)
            J = []
            for k in range(6):
                dp = list(p)
                h = 1e-4 if k in (2, 5) else 1e-3
                dp[k] += h
                J.append([(a - b) / h for a, b in zip(resid(dp, obs), r0)])
            p = [a + b for a, b in zip(p, lsq([list(row) for row in zip(*J)], [-x for x in r0]))]
        # next power-up
        h1n, h2n = math.radians(rnd.gauss(0, err["home_j1"])), math.radians(rnd.gauss(0, err["home_j2"]))
        worst = 0.0
        for (bx, by) in pts:
            wx, wy = b2w(t["pose"], bx, by, t["sx"], t["sy"])     # where the point really is
            ex, ey = b2w(p, bx, by)                              # where the robot thinks it is
            q1c, q2c = ikin(300 + p[0], 300 + p[1], ex, ey)
            q2_read = q2c - p[2]
            fx, fy = fk(t["L1"], t["L2"], true_q1(t, q1c, h1n), true_q2(t, q2_read, h2n))
            worst = max(worst, math.hypot(fx - wx, fy - wy))
        errs.append(worst)
    errs.sort()
    return errs[int(0.95 * len(errs))], errs[-1]


def record_values(L, v):
    """Key numbers of this script for the baseline diff (tests/baseline/j2_v4.json)."""
    st, t1, t2, z = v["st"], v["t1"], v["t2"], v["z"]
    for key, val, unit in (("tube_length", z["tube"][1] - z["tube"][0], "mm"), ("twist_length", v["L_tw"], "mm"),
                           ("gravity_moment", v["M_g"], "N*m"), ("static_safety_min", BRG["C0"] / v["worst"], "-"),
                           ("preload_nominal", st["F_nom"], "N"), ("preload_F_min", st["F_min"], "N"),
                           ("preload_F_max", st["F_max"], "N"),
                           ("preload_left_worst", v["left"], "N"), ("pusher_sigma_max", v["ev"]["sigma"], "MPa"),
                           ("st2_T0", t2["T0"], "N"), ("st2_tight", t2["tight"], "N"), ("st2_pluck", t2["f"], "Hz"),
                           ("st1_T0", t1["T0"], "N"), ("st1_tight", t1["tight"], "N"), ("st1_pluck", t1["f"], "Hz"),
                           ("stop_overtravel", v["th_st"], "deg"), ("tilt_total", v["tot"] * 1000, "mrad"),
                           ("calibration_p95", v["p95"], "mm"), ("calibration_max", v["pmax"], "mm"),
                           ("mass_j2", v["m_j2"] * 1000, "g"),
                           ("cycle_mean_capped", v["st_res"][v["cap2"]][0], "s")):
        L.value(key, val, unit)

def main():
    out = []
    pr = out.append
    L = verify.Ledger("j2_v4")
    check = L.check

    js = arm_v1.load()
    c = arm_v1.cad_lists(js)
    ch = cycle_v11.Z_OPTIONS[1]                                  # the chosen Z head (D46)
    arm = cycle_v11.arm(c, ch[1], ch[2])
    m2 = arm["m2"]
    mx2 = arm["hc"] / (A_["L1"] / 1000)                          # kg*m about J2 (incl. the +15 % allowance)
    z = GEO
    mot = cycle_v11.MOTORS["NEMA17-38"]
    stall = mot["T_h"] * cycle_v11.I_RUN / mot["I_r"] * cycle_v11.N2 * cycle_v11.ETA

    pr("# Module 2 v4.3 — J2 elbow joint on the J1 v4 parts (D53, D54)\n")
    pr("Generated by `analysis/j2_v4.py`. L2 + head: CAD v1.0 × 1.15 + the NEMA 17 pancake Z (cycle_v11). Bearings, "
       "tube stock and preload springs as module 1 v4.1. Revised after the independent review "
       "`REVIEW_2026-11-25_v11.md`.\n")

    # ---- 0 stack
    pr("## 0. Z stack (L1 frame, Z above the table; every value derived in `stack()`)\n")
    pr("| Item | Z | Moves with |")
    pr("|---|---|---|")
    rows = [("L1 cable channel (open-top duct, snap lids), bundle centre at the Q01 exit", f"{z['chan_j1']:.1f}", "L1"),
            ("L1 cable channel, bundle centre at the J2 end", f"{z['chan_j2']:.1f}", "L1"),
            ("lower tie ring (bundle on the J2 axis, Ø6 hose saddle)", "%.1f–%.1f" % z["tie_lo"], "L1"),
            ("tube Ø25 × 2, any tolerance (glued in the floor socket and in the inner sleeve)",
             "%.1f–%.1f" % z["tube"], "L1"),
            ("L1 elbow floor top / boss (Ø%.1f) under the lower inner ring" % IN["boss_od"],
             "%.1f / %.1f–%.1f" % (z["floor_top"], *z["boss"]), "L1"),
            ("J2 rotor bottom (lip under the lower outer ring)", f"{z['rotor_bottom']:.1f}", "L2"),
            ("100T flanges / GT2-9 band", "%.1f / %.1f–%.1f / %.1f" % (
                z["flange_lo"][0], *z["band"], z["flange_hi"][1]), "L2"),
            ("lower 6807: outer ring glued on the lip, inner ring on the boss (epoxy on the inner sleeve)",
             "%.1f–%.1f" % z["lo_brg"], "outer L2, inner L1"),
            ("inner sleeve: spacer between the ring bands", "%.1f–%.1f" % z["spacer"], "L1"),
            ("upper 6807: outer ring in the sanded bore, inner ring epoxy on the sleeve", "%.1f–%.1f" % z["up_brg"],
             "outer L2, inner L1"),
            ("rotor top face = cap seat", f"{z['rotor_top']:.1f}", "L2"),
            ("pusher ring foot + body", "%.1f–%.1f" % (z["pusher_foot"][0], z["pusher_body"][1]), "L2"),
            ("spring pocket ceiling in the cap (r %.0f)" % IN["spring_r"], f"{z['pocket_ceiling']:.1f}", "L2"),
            ("collar on the tube top (Ø%.0f bundle hole), face on the upper inner ring" % IN["collar_hole"],
             "%.1f–%.1f" % z["collar"], "L1"),
            ("L2 spars Ø16 in rotor sockets above the upper flange", "%.1f–%.1f" % z["spar2"], "L2"),
            ("upper tie ring in the cap", "%.1f–%.1f" % z["tie_hi"], "L2"),
            ("cap top", f"{z['cap_top']:.1f}", "L2"),
            ("L2 cable channel, bundle centre", f"{z['chan_l2']:.1f}", "L2")]
    for r_ in rows:
        pr(f"| {r_[0]} | {r_[1]} | {r_[2]} |")
    L_tw = z["tie_hi"][0] - z["tie_lo"][1]                       # between the tie FACES (review Z12a)
    need = cable_v11.RES["J2"]["L"]
    od = cable_v11.RES["J2"]["od"]
    bore = j1_v4.GEO["tube_od"] - 2 * j1_v4.GEO["tube_t"]
    slope = math.degrees(math.atan((z["chan_j1"] - z["chan_j2"]) / (A_["L1"] - 2 * IN["R_bend"])))
    belt_clear = z["band"][0] - (z["chan_j1"] + od / 2 + 1.0 + 1.6)
    Bt = -BRG["B_tol"][0]
    gaps = [("rotor ↔ floor (boss ±0.2, lip ±0.2)", z["rotor_bottom"] - z["floor_top"], 2 * PRINT_H),
            ("cap tie ring ↔ collar (rotor H, cap, spacer ±0.2, 2 B, collar ±0.15)",
             z["tie_hi"][0] - z["collar"][1], 3 * PRINT_H + 2 * Bt + 0.15)]
    pr("")
    pr(f"- Free twist length between the tie faces **{L_tw:.1f} mm** vs ≥ {need:.0f} mm (cable_v11, "
       f"±{math.degrees(cable_v11.RES['J2']['phi']):.0f}°) → "
       f"**{check('twist length', value=L_tw, limit=need, op='>=', unit='mm', ref='Z12')}**. Bundle Ø{od:.1f} in "
       f"the tube bore Ø{bore:.0f} and the collar hole Ø{IN['collar_hole']:.0f} (chamfered, smooth) → "
       f"**{check('collar hole', IN['collar_hole'] >= od + 4 - 0.01)}**.")
    pr(f"- The L1 channel falls {z['chan_j1'] - z['chan_j2']:.0f} mm from the Q01 exit to the J2 end ({slope:.1f}°).")
    pr(f"- Belt vs bundle (Y2 b–d): at Q01 the bundle top + 1 mm + a 1.6 mm lid stays **{belt_clear:.1f} mm** under "
       f"the belt band → **{check('belt over Q01', value=belt_clear, limit=1.5, op='>=', unit='mm', ref='Y2')}**; "
       f"at J2 the bundle is inside the stationary tube.")
    pr("- Rotating ↔ stationary axial gaps, **worst case** (nominal − stack, ≥ 1.5 mm, reviews Z13/P9): " +
       ", ".join(f"{n}: {g:.1f} − {t:.2f} = **{g - t:.2f} mm**" for n, g, t in gaps) +
       f" → **{check('gaps', value=min(g - t for _, g, t in gaps), limit=1.5, op='>=', unit='mm', ref='P9/Z13')}**. "
       f"(The tie ring under the tube and the tube are both on L1.)")
    pr("- Insertion (review Z18): the rotor's lower seat is a bond-rib bore over a 1.5 mm **lip at the bottom**; "
       "the lower bearing goes in **from above**, through the sanded upper bore, and is glued down onto the lip "
       "(epoxy, no press). Spacer, upper bearing, pusher, springs and cap follow from above. Order on the robot: "
       "tube and inner sleeve glued in L1 (fixture; the dry fixture rings slide off upward, the sleeve has no "
       "shoulder) → epoxy on the entry half of the lower band → rotor with lower bearing down over the sleeve onto "
       "the boss → spacer ring dry over the sleeve onto the lower inner ring → epoxy on the entry half of the upper "
       "band + upper bearing → collar → pusher + springs + cap (3 × M3) within the pot life (m2pre L1).\n")

    # ---- 1 loads
    pr("## 1. Loads on the J2 bearing pair (B5)\n")
    M_g = mx2 * G
    W2 = m2 * G
    s = IN["spacing"]
    cap2 = cycle_v11.J2_CAP_DESIGN
    F_pull2 = cycle_v11.belt_pull(cap2, cycle_v11.R100)
    T0_2 = cycle_v11.t0_target(F_pull2)
    F_hub = 2 * T0_2
    z_lo_c, z_up_c = sum(z["lo_brg"]) / 2, sum(z["up_brg"]) / 2
    a_b = sum(z["band"]) / 2 - z_lo_c
    M_mis = 20.0 * A_["L2"] / 1000
    pr(f"- L2 + head {m2:.3f} kg, {mx2 * 1000:.0f} kg·mm → gravity **{M_g:.2f} N·m**; weight {W2:.1f} N (reduces "
       f"the lower-bearing preload, sec. 2).")
    pr(f"- Stage-2 hub load {F_hub:.0f} N (2 × {T0_2:.0f} N) at Z {sum(z['band']) / 2:.0f}, between the bearing "
       f"centres ({z_lo_c:.1f} / {z_up_c:.1f}).")
    pr(f"- Misuse: 20 N at the head (300 mm) → {M_mis:.1f} N·m; stall at run current {stall:.1f} N·m.\n")
    pr("| Case | Moment | R upper | R lower | Static safety C0/P0 | Seat pressure |")
    pr("|---|---|---|---|---|---|")
    worst = 0.0
    for nm, M in (("operating: 2 × gravity + belt", 2 * M_g), (
        "misuse: gravity + 20 N at the head + belt", M_g + M_mis)):
        Rm = M / s * 1000
        R_up = Rm + F_hub * a_b / s
        R_lo = Rm + F_hub * (1 - a_b / s)
        P0 = max(R_up, R_lo)
        worst = max(worst, P0)
        pr(f"| {nm} | {M:.2f} N·m | {R_up:.0f} N | {R_lo:.0f} N | **{BRG['C0'] / P0:.1f}** | "
           f"{P0 / (BRG['D'] * BRG['B']):.2f} MPa |")
    P_mean = M_g / s * 1000 + F_hub
    p_sus = P_mean / (BRG["D"] * BRG["B"])
    pr(f"\n- Sustained seat pressure {p_sus:.2f} MPa (≤ 5, B1). "
       f"**{check('bearings', BRG['C0'] / worst >= 2.0 and p_sus <= 5.0)}**\n")

    # ---- 2 preload
    pr("## 2. Spring preload: the stack at its corners (review Z3, B10)\n")
    terms = stack_terms()
    st = j1_v4.coil_stack(terms, N_SP)
    pr("| Term in the working length | sign | nominal | range |")
    pr("|---|---|---|---|")
    for nm, sg, nom, lo, hi in terms:
        pr(f"| {nm} | {'+' if sg > 0 else '−'} | {nom:.2f} | {lo:.2f} … {hi:.2f} |")
    lift = 20.0
    R_up_sus = M_g / s * 1000 + F_hub * a_b / s
    fr = MU_SLIDE * R_up_sus
    left = st["F_min"] - fr - W2 - lift
    pr(f"\n- {N_SP} springs, working length {st['W']:.2f} mm (worst {st['W_lo']:.2f} … {st['W_hi']:.2f}): preload "
       f"nominal **{st['F_nom']:.0f} N**, worst corners **{st['F_min']:.0f}–{st['F_max']:.0f} N**, Monte Carlo (one "
       f"batch) {st['F_mc'][0]:.0f}–{st['F_mc'][2]:.0f} N.")
    pr(f"- Friction of the floating upper outer ring in the PETG slide bore (P3): {R_up_sus:.0f} N sustained × μ "
       f"{MU_SLIDE} = {fr:.0f} N.")
    pr(f"- Against the springs: friction, the L2 weight ({W2:.1f} N) and a 20 N push or lift at the head → the "
       f"lower bearing keeps ≥ **{left:.0f} N**.")
    gap_c = IN["cap_gap"] - (st["W"] - st["W_lo"])
    pr(f"- Pusher ↔ cap underside: nominal {IN['cap_gap']} mm, at the shortest working length **{gap_c:.2f} mm** → "
       f"**{check('cap gap', value=gap_c, limit=0.3, op='>=', unit='mm', ref='P9')}**.")
    # section under the spring pockets (conservative, m2pre L4)
    t_ev = IN["pusher"][1] - IN["push_pocket"]
    pr_in, pr_out = IN["pusher_r"]
    ev = j1_v4.ring_eversion(st["F_max"], IN["spring_r"], 22.75, pr_in, pr_out, t_ev)
    ev_n = j1_v4.ring_eversion(st["F_nom"], IN["spring_r"], 22.75, pr_in, pr_out, t_ev)
    r_p = j1_v4.GEO["spring_pocket_d"] / 2
    w_slot = params.cad("nut_slot_m3")
    gap_t = 2 * IN["spring_r"] * math.sin(math.pi / N_SP) - 2 * r_p
    walls = dict(inner=IN["spring_r"] - r_p - pr_in, outer=pr_out - IN["spring_r"] - r_p,
                 slot_side=(gap_t - w_slot) / 2)
    pr(f"- Pusher walls beside the {N_SP} Ø{2 * r_p:.1f} pockets at r {IN['spring_r']:.0f} (ring r "
       f"{pr_in}–{pr_out}, m2pre L23): inner {walls['inner']:.1f}, outer {walls['outer']:.1f}, beside the "
       f"{w_slot:.1f} mm cassette nut slots {walls['slot_side']:.1f} mm → "
       f"**{check('J2 pusher walls', value=min(walls.values()), limit=1.0, op='>=', unit='mm', ref='E2/L23')}**; "
       f"radial gap to the cap skirt {IN['skirt_gap']} mm (skirt inner r {pr_out + IN['skirt_gap']:.1f}, so the cap "
       f"seat on the rotor top is outside r {pr_out + IN['skirt_gap'] + 2.0:.1f}: rotor top flange, L12).")
    pr(f"- Pusher ring (P5): body {IN['pusher'][1]:.0f} mm ({t_ev:.1f} under the pockets), r {pr_in}–{pr_out}, "
       f"springs {ev['e']:.1f} mm outside the foot → {ev_n['sigma']:.1f} MPa nominal, {ev['sigma']:.1f} MPa max, "
       f"dishing {ev['phi']:.2f}° → **{check('pusher ring', ev_n['sigma'] <= 5.0 and ev['sigma'] <= 6.0)}**.")
    ins3 = params.INSERT["M3"]
    t_ins3 = st["F_max"] / 3 / (math.pi * ins3.hole * ins3.L)
    pr(f"- Cap on 3 × M3 inserts carries the spring reaction: {st['F_max'] / 3:.0f} N each, knurl shear "
       f"{t_ins3:.2f} MPa (≤ 1.8, B6) → **{check('cap inserts', value=t_ins3, limit=1.8, unit='MPa', ref='B6')}**.")
    # spring cassette (review m2pre L4, the J1 pattern S1/R2/K3): pusher + springs + cap pre-compressed on the bench
    W_PRE, CLIP_TOL = j1_v4.W_PRE, j1_v4.CLIP_TOL
    clip_h = IN["cap_gap"] + W_PRE - W_NOM
    F_pre = N_SP * j1_v4.spring()["k"] * (1 + SP.k_tol) * (SP.L0 + SP.L0_tol - (W_PRE - CLIP_TOL))
    hover = W_PRE + CLIP_TOL - st["W_lo"]                        # cap skirt above the rotor top at first contact, worst
    hole_d = ins3.L + 1.0                                        # insert hole depth in the rotor top (E29)
    L_cap = max(l for l in j1_v4.SCREW_LENGTHS if 3.0 <= l - IN["cap_flange"] <= hole_d - 0.2)
    e_seat = L_cap - IN["cap_flange"]
    e_first = e_seat - hover
    # temporary screw head on a DIN 9021 M3 washer, cassette at W_PRE
    head_z = GEO["cap_top"] + (W_PRE - W_NOM) + 0.8
    nut_bot = GEO["pusher_body"][1] - j1_v4.SLOT_ROOF - j1_v4.SQNUT[1]
    L_tmp_ok = [l for l in j1_v4.SCREW_LENGTHS if head_z - l <= nut_bot - 1.0 and head_z
                - l >= GEO["pusher_foot"][0] + 0.5]
    L_tmp = L_tmp_ok[0] if L_tmp_ok else 0
    tip_tmp = head_z - L_tmp - GEO["pusher_foot"][0] if L_tmp else -1.0
    pr(f"- **Spring cassette (review m2pre L4/L27, as J1 S1/K3):** on the bench, before any glue: springs in the "
       f"pusher and cap pockets, 3 temporary **M3 × {L_tmp}** screws with DIN 9021 washers through the cap into DIN "
       f"562 nuts in side slots of the pusher pull the cap down onto 3 printed clips {clip_h:.1f} mm thick with a "
       f"pull tab (W = {W_PRE:.1f} mm, {F_pre:.0f} N max, {F_pre / 3:.0f} N per screw). Temporary screw tip "
       f"{tip_tmp:.1f} mm above the pusher underside, ≥ 1 mm through the nut → "
       f"**{check('J2 cassette screw tip', value=tip_tmp, limit=0.5, op='>=', unit='mm', ref='L27/E29')}**. The "
       f"clips sit in 3 windows of the cap skirt and are pulled out sideways by their tabs, as the J1 clips. The "
       f"cassette goes on as one part. Cap screws **M3 × {L_cap}** (flange {IN['cap_flange']:.0f}): seated "
       f"{e_seat:.1f} mm in the {hole_d:.1f} mm insert hole (tip {hole_d - e_seat:.1f} mm above its bottom); at "
       f"first contact the cap hovers ≤ {hover:.2f} mm, so the screws start with {e_first:.1f} mm = "
       f"{e_first / 0.5:.0f} turns → "
       f"**{check('J2 cap screw start', value=e_first / 0.5, limit=2.0, op='>=', unit='turns', ref='L4/E29')}**. "
       f"Order: cap screws in two passes to contact, then the temporary screws half a turn each in turn until "
       f"slack, out, the clips out by their tabs, then the cap screws home in two passes (the clips would block the "
       f"last {W_PRE - W_NOM:.1f} mm).")
    pr(f"- Spring stress {st['tau']:.0f} MPa ≤ {st['spring']['tau_allow']:.0f}; shortest length {st['W_lo']:.1f} ≥ "
       f"{st['spring']['Lmin']:.1f} mm.")
    sp_A = math.pi / 4 * (IN["boss_od"] ** 2 - 35.2 ** 2)
    pr(f"- Spacer ring Ø{IN['boss_od']} / Ø35.2 (loose, printed, m2pre L1/L32: ≤ 0.1 mm radial play keeps it off "
       f"the ring chamfers): {st['F_max'] / sp_A:.2f} MPa sustained (≤ 5; its creep is absorbed by the springs). "
       f"Pusher foot on the outer-ring face only (r 22.2–23.3).")
    pr("- Assembly (N1): epoxy film on the upper band, then the upper bearing, collar, pusher, springs and cap "
       "follow **within the epoxy pot life (≥ 60 min grade)**, so the ring cures pressed onto the spacer ring.")
    pr(f"- **Slide bore (S9, R10):** sanded **cold**: rotor 3 min in a zip bag in ice water, try the ring within 20 "
       f"s, until it just slides without rock. At 20 °C the clearance is "
       f"{CLEAR_SLIDE[0] * 1000:.0f}–{CLEAR_SLIDE[1] * 1000:.0f} µm (the bore grows "
       f"{47.0 * (70e-6 - 12e-6) * 1000:.1f} µm/K against the ring), so it never locks in a cool room. ≈ 30 min.")
    # squeeze-out (m2pre L3): a ring pushed down a wet band scrapes the film to its leading face, at the boss / spacer,
    # next to a seal that cannot be seen. The relief groove under the bore corner must hold all the glue on the band.
    # radial bond gap 0.20-0.35 (L22)
    bw = -params.FIT["bond_6807_id"].want[1] / 2, -params.FIT["bond_6807_id"].want[0] / 2
    gap_v = [math.pi * 35.0 * BRG["B"] * g_ for g_ in bw]       # valley volume to fill: smallest / largest gap
    film_v = math.pi * 35.0 * BRG["B"] * GLUE_FILM              # overfill above the tips, all scraped down (worst case)
    # RELIEF x RELIEF undercut at the band's lower end, inside Ø35
    groove_v = math.pi * (35.0 - RELIEF) * RELIEF * RELIEF
    pr(f"- **Glue paths (E19, S5, m2pre L3/L22):** the bond gap on the bands is {bw[0]:.2f}–{bw[1]:.2f} mm radial "
       f"({gap_v[0]:.0f}–{gap_v[1]:.0f} mm³ per band), so a thin film would not bond: non-sag epoxy is pressed into "
       f"the band's valleys with a spatula and scraped **flush with the rib tips** (that fills the actual gap of "
       f"this print); at most {GLUE_FILM} mm stands proud ({film_v:.0f} mm³). A {RELIEF} × {RELIEF} mm glue-relief "
       f"undercut at the lower end of each sleeve band (the boss and the spacer keep their full ring faces) and at "
       f"the rotor lip holds {groove_v:.0f} mm³ → "
       f"**{check('glue relief', value=groove_v / film_v, limit=2.0, op='>=', unit='-', ref='E19/L3/L22')}** (×2 "
       f"margin): the bead stays in the groove at the bore, inside the seal lip. The visible seals are wiped with "
       f"isopropanol.")
    pr(f"- **{check('preload', st['ok_block'] and st['ok_tau'], value=left, limit=20.0, op='>=', unit='N',
                    ref='B18/P3')}**")
    st_sub = j1_v4.coil_stack(terms, N_SP, sp=j1_v4.SP_SUB, ground=False)
    left_sub = st_sub["F_min"] - fr - W2 - lift
    pr(f"- **Substitute spring (review S3, B21):** stainless, unground (block (n_t + 1.5) d, end embedding in the "
       f"settling): preload {st_sub['F_min']:.0f}–{st_sub['F_max']:.0f} N, left **{left_sub:.0f} N** → "
       f"**{check('preload substitute', st_sub['ok_block'] and st_sub['ok_tau'], value=left_sub, limit=20.0,
                  op='>=', unit='N', ref='S3/B21')}**.")
    F_acc2 = j1_v4.acceptance_force(N_SP, st["W_hi"], fr, W2 + lift - 20.0)
    F_acc = max(j1_v4.acceptance_j1(), F_acc2)
    k1 = j1_v4.spring()["k"]
    # nominal spring read low (R4)
    F_good = k1 * (j1_v4.SP.L0 - j1_v4.W_NOM) * (1 - j1_v4.SCALE_TOL) - k1 * j1_v4.LSTOP_TOL
    F_fill = j1_v4.fill_force(F_acc)
    # what a nominal spring holds with the rod drag helping
    F_hold = F_good + j1_v4.STAND_DRAG
    # manual: dead-weight fill for the P26 cap (m1final K5)
    L.value("spring_accept_g", F_fill / G * 1000, "g")
    pr(f"- **Spring acceptance (S2, hanging dead weight, review m1final K5/K14):** J2 needs ≥ "
       f"{F_acc2 / G * 1000:.0f} g per spring at {j1_v4.W_NOM:.0f} mm; one number for all 16 springs: ≥ "
       f"{F_acc / G * 1000:.0f} g (the larger of J1 and J2). The spring sits on the P29 seat around the hanging "
       f"rod; bucket + water + rod + nut + washer + hook are filled on the kitchen scale to "
       f"**{F_fill / G * 1000:.0f} g** (incl. the rod drag {j1_v4.STAND_DRAG} N) and hung on: the spring passes if "
       f"the P26 go-gauge ({j1_v4.W_NOM:.0f} mm) still slips between washer and seat. No hand force reaches the "
       f"scale. A nominal design spring, scale and gauge at their bad ends, holds {F_hold / G * 1000:.0f} g → "
       f"**{check('spring acceptance', value=F_hold, limit=F_fill, op='>=', unit='N', ref='S2/R4/K5')}**.\n")

    # ---- 3 bonds
    pr("## 3. Bonds\n")
    d = j1_v4.GEO["tube_od"]
    Ls = IN["socket_L"]
    p_s = 6 * M_g * 1000 / (d * Ls ** 2)
    p_m = 6 * (M_g + M_mis) * 1000 / (d * Ls ** 2)
    # the robot lifted by L2 (review N3) - the collar's only load
    F_lift = 60.0
    tau_col = F_lift / (math.pi * d * IN["collar_bond"])
    pr(f"- Tube in the L1 floor socket, {Ls:.0f} mm: edge pressure {p_s:.1f} MPa sustained, {p_m:.1f} MPa misuse → "
       f"**{check('socket', p_s <= 5 and p_m <= 20)}**. The preload does not pull on it.")
    pr(f"- Collar: carries only lift loads ({F_lift:.0f} N if the robot is lifted by the arm) → {tau_col:.2f} MPa → "
       f"**{check('collar', value=tau_col, limit=TAU_BOND / 2, unit='MPa')}**. It is pushed onto the inner ring by "
       f"hand and bonded; it does not bottom on the tube end (E12).")
    pr("- Inner rings: **epoxy on the printed inner sleeve** (circumferential load on the stationary axle, review "
       "Z5c; bond-rib bands at zero interference centre the rings), the sleeve glued on the tube with a gap (any 25 "
       "× 2 tube, D56). No retaining compound anywhere (review B-17).\n")

    # ---- 4 belts and tensioners
    pr("## 4. Belts and spring tensioners on MGN9 rails (reviews Y6/Z6/P1/P11)\n")
    st_res = {}
    mot_ = cycle_v11.MOTORS["NEMA17-38"]
    old = (cycle_v11.TAU1_CAP, cycle_v11.TAU2_CAP)
    for cp in (None, cap2):
        cycle_v11.TAU1_CAP, cycle_v11.TAU2_CAP = cycle_v11.J1_CAP_DESIGN, cp
        legs, pk = [], 0.0
        for tp in ((params.LAYOUT['pick'][0] / 1000, params.LAYOUT['pick'][1] / 1000),
                   (-params.LAYOUT['pick'][0] / 1000, params.LAYOUT['pick'][1] / 1000)):
            q0 = cycle_v11.ik(*tp)
            for (x, y) in cycle_v11.board_points():
                q1 = cycle_v11.ik(x / 1000, y / 1000)
                T = cycle_v11.leg_time(arm, q0, q1, 24, mot_)
                legs.append(T)
                pk = max(pk, cycle_v11.peak_tau2(arm, q0, q1, T, mot_))
        st_res[cp] = (2 * sum(legs) / len(legs) + cycle_v11.site_times()["pick"] + cycle_v11.site_times()["place"]
                      + 2 * cycle_v11.Z_SHAPER, pk)
    cycle_v11.TAU1_CAP, cycle_v11.TAU2_CAP = old
    pr(f"- Peak J2 torque without a cap {st_res[None][1]:.2f} N·m; **planner cap {cap2} N·m** "
       f"(`cycle_v11.J2_CAP_DESIGN`): {st_res[None][0]:.3f} → {st_res[cap2][0]:.3f} s mean per stone.")
    T_int = (cap2 + cycle_v11.T_FRIC) / (T100 / T30) / math.sqrt(cycle_v11.ETA)
    F_pull1 = T_int / (pd(ST1[1]) / 2000)
    W2B = cycle_v11.BELT_J2
    t2 = j1_v4.tensioner(F_pull2, ST2[0], ST2[1], ST2[2], ST2[3], W2B, n_springs=1, L_pet=100.0, L_al=ST2[3] - 100.0)
    # stage 1 (m2pre L5): its spring force is small, so the fork quantum and the rail drag weigh more than SET_TOL
    # allows; its tight side has margin, so the stage gets its own tolerance: the smallest whole % that covers its
    # setting error
    tol1 = cycle_v11.SET_TOL
    for _ in range(5):
        t1 = j1_v4.tensioner(F_pull1, ST1[0], ST1[1], ST1[2], ST1[3], 6, n_springs=1, L_pet=ST1[3], tol=tol1)
        e1_ = j1_v4.set_err(t1["Fs"], t1["sp"]["k"]) / t1["Fs"]
        if e1_ <= tol1:
            break
        tol1 = min(math.ceil(e1_ * 100) / 100, TOL_MAX)
    j1_v4.tens_rows(pr, [("J2 stage 2 (30T → 100T)", F_pull2, W2B, 1, t2), (
        "J2 stage 1 (20T → 72T)", F_pull1, 6, 1, t1)])
    k_ts = t2["sp"]["k"]
    e2 = j1_v4.set_err(t2["Fs"], k_ts) / t2["Fs"]
    e1 = j1_v4.set_err(t1["Fs"], k_ts) / t1["Fs"]
    fr2, fr1 = j1_v4.fork_range(t2), j1_v4.fork_range(t1)
    lw_short = min(t_["Lw"] + f_[0] * j1_v4.FORK_STEP for t_, f_ in ((t1, fr1), (t2, fr2)))
    fill2 = t2["Fs"] / G * 1000
    pr(f"\n- **Tension set by weighed spring + fork (D56 m1final, review m2pre L5):** as J1. Each tensioner spring "
       f"hangs once in the P29 stand under a bucket of water filled to its target (stage 2 **{fill2:.0f} g**, stage "
       f"1 **{t1['Fs'] / G * 1000:.0f} g**); the fork interval \"n slips in, n + 1 does not\" is written on the "
       f"spring and set on the robot. Forks: stage 2 {fr2[0]:+d}…{fr2[1]:+d}, stage 1 {fr1[0]:+d}…{fr1[1]:+d} steps "
       f"of {j1_v4.FORK_STEP} mm; shortest working length {lw_short:.1f} mm vs block margin {t2['sp']['Lmin']:.1f} "
       f"→ **{check('J2 fork range', value=lw_short, limit=t2['sp']['Lmin'], op='>=', unit='mm', ref='L5')}**. "
       f"Setting error stage 2 ±{e2 * 100:.1f} % → "
       f"**{check('J2 stage 2 setting', value=e2, limit=t2['tol'], unit='-', ref='L5')}** (tolerance "
       f"{t2['tol'] * 100:.0f} %); stage 1 ±{e1 * 100:.1f} % → "
       f"**{check('J2 stage 1 setting', value=e1, limit=t1['tol'], unit='-', ref='L5/L26')}** against its own "
       f"tolerance (≤ {TOL_MAX * 100:.0f} %; the real guard is the tight side in 'tensioners') "
       f"{t1['tol'] * 100:.0f} % (T0 aimed {t1['T0']:.1f} N so the low end still keeps the slack side; tight side "
       f"{t1['tight']:.1f} of {t1['allow']:.1f} N). The scale reading is the total (bucket, rod, nuts, washer and "
       f"hook are on the scale with the water), so the stage-2 target needs a kitchen scale up to 5 kg: "
       f"**{check('J2 fill on a 5 kg scale', value=fill2, limit=5000.0, unit='g', ref='L5')}** and a ≥ 5 l bucket. "
       f"Pluck stays an optional check.")
    L.value("j2_fill_st2_g", fill2, "g")
    L.value("j2_fill_st1_g", t1["Fs"] / G * 1000, "g")
    L.value("j2_fork_steps", max(fr2[1] - fr2[0], fr1[1] - fr1[0]) + 1, "-")
    # read by the module-2 CAD (jack springs, T04 forks)
    for nm_, t_, f_ in (("st2", t2, fr2), ("st1", t1, fr1)):
        L.value(f"j2_{nm_}_Lw", t_["Lw"], "mm")
        L.value(f"j2_{nm_}_fork_lo", f_[0], "-")
        L.value(f"j2_{nm_}_fork_hi", f_[1], "-")
    tau_int = F_pull2 * pd(T30) / 2000
    # mm: belt band above the sled carriage face (CAD requirement)
    arm_c = 25.0
    M_sled = 2 * T0_2 * t2["cos_a"] * arm_c / 1000
    cap_p, cap_y = params.MGN9C.MP * params.MGN9C.knock, params.MGN9C.MY * params.MGN9C.knock
    ok_rail = M_sled <= cap_p / 1.5 and tau_int <= cap_y / 1.5
    pr("\n- **Sled on an MGN9 rail (P1):** M2 and the intermediate (Ø8 g6 shaft, 2 × 608) sit on one printed sled "
       "on an MGN9C carriage (Z0, no clearance) along L1 in the tail; a jack screw through the tail end wall pulls "
       "it toward the tail through the tensioner spring (stage 2). M2 sits on its own MGN9C on the sled with its "
       "own spring and jack screw (stage 1). Stage-1 forces stay inside the sled, so the two settings do not "
       "interact. Neither slide is clamped; the weighed spring at its fork interval is the setting.")
    pr(f"- Carriage loads: stage-2 yaw couple on the sled {tau_int:.2f} N·m (was lost motion on a printed slot, "
       f"P1), pitch {M_sled:.2f} N·m with the belt band ≤ {arm_c:.0f} mm above the carriage face (CAD requirement); "
       f"MGN9C ×{params.MGN9C.knock}: M_P/M_Y {cap_p:.1f} N·m → **{check('sled rail', ok_rail)}**.")
    pr(f"- Travel: sled ±{2 + BELT_LEN_TOL / 2 + 1.5:.1f} mm (2 mm to slip the belt over a flange, "
       f"±{BELT_LEN_TOL / 2} for the belt length ±{BELT_LEN_TOL} mm, ±1.5 L1 build; `l1drive_v1.TRAVEL`). All "
       f"screws face the tail end or the top.")
    # 30 % fails the 9 mm tight side (review P11); 0.2 still gives
    I_home = 0.2
    F_home2 = stall * I_home / cycle_v11.R100                     # stall*0.2 ≈ 0.7 N·m vs 0.15 N·m friction at ≤ 20°/s
    tight_h = T0_2 * (1 + cycle_v11.SET_TOL) + F_home2 / 2
    pr(f"- Homing J2 at {I_home * 100:.0f} % current: a stall on a pad pulls {F_home2:.0f} N, tight side "
       f"{tight_h:.1f} / {cycle_v11.belt_allow(W2B):.1f} N → "
       f"**{check('J2 homing current', value=tight_h, limit=cycle_v11.belt_allow(W2B), unit='N', ref='P11')}** (P11).")
    pr(f"- **{check('tensioners', t1['ok'] and t2['ok'])}**\n")

    # ---- 5 J2 range and stops
    pr("## 5. J2 range and hard stops (review Y7/Z10/Z19)\n")
    pts = cycle_v11.board_points()
    j2s = [j2_angle(x, y) for x, y in pts]
    tray = j2_angle(*params.LAYOUT['pick'])
    need_hi = max(j2s)
    soft_hi, stop_hi, soft_lo, stop_lo = A_["j2_soft"], A_["j2_stop"], A_["j2_soft_lo"], A_["j2_stop_lo"]
    dr = A_["L2"] * math.sin(math.radians(need_hi) / 2) * math.pi / 180
    tol_mm = (soft_hi - need_hi) * dr
    pr(f"- Nearest row at d = {cycle_v11.D_NEAR:.0f} mm needs J2 **{need_hi:.2f}°**; far corner {min(j2s):.1f}°, "
       f"tray pick {tray:.1f}°.")
    pr(f"- Soft limits {soft_lo:.0f}…{soft_hi:.0f}°: {tol_mm:.1f} mm of board placement tolerance at the near row → "
       f"**{check('near-row margin', value=tol_mm, limit=4.0, op='>=', unit='mm', ref='Y7')}**. The soft limits are "
       f"defined from the J2 **home switch** reference (not the stop); until the first calibration the firmware "
       f"runs J2 in 30…150° only (Z19).")
    # far side (review 2026-12-08): the far corner vs the low soft limit
    need_lo = min(j2s)
    tol_far = (need_lo - soft_lo) * A_["L2"] * math.sin(math.radians(need_lo) / 2) * math.pi / 180
    pr(f"- Far side: the far corner needs {need_lo:.1f}° vs the soft limit {soft_lo:.0f}°: {tol_far:.1f} mm of "
       f"placement tolerance away from the robot → "
       f"**{check('far-corner margin', value=tol_far, limit=3.0, op='>=', unit='mm', ref='review 2026-12-08')}**. "
       f"The low soft limit cannot move down: the home-cam lever must release ≥ 1° below it (module 2 check). Board "
       f"placement window about d = {cycle_v11.D_NEAR:.0f}: −{tol_mm:.1f} / +{tol_far:.1f} mm (setup rule, "
       f"docs/design/90).")
    r_s, shore = STOP["r"], 70.0
    pad_w, pad_h, pad_t = STOP["pad"]
    pk = j1_v4.pad_k(pad_w, pad_h, pad_t, shore)                  # one face pressed only (×0.7, review N2)
    E_r, S_f, E_c, k_pad = pk["E"], pk["S"], pk["Ec"], pk["k"]
    # stop post from the floor to the contact height
    post_L, (post_b, post_t), E_pr = STOP["post_L"], STOP["post"], 1800.0
    k_bend = 3 * E_pr * (post_b * post_t ** 3 / 12) / post_L ** 3
    k_shear = (5 / 6) * (E_pr / 2.7) * post_b * post_t / post_L   # Timoshenko shear term (N2)
    k_post = 1 / (1 / k_bend + 1 / k_shear)
    k_s = 1 / (1 / k_pad + 1 / k_post)
    F_st = stall / (r_s / 1000)
    th_st = math.degrees(F_st / k_s / r_s)
    strain = F_st / k_pad / pad_t
    sig_root = 6 * F_st * post_L / (post_b * post_t ** 2)
    head_mm = A_["L2"] * math.pi / 180 * 0.9
    contact_need = stop_hi + th_st + 3.0 / head_mm
    pr(f"- Stops {stop_lo:.0f}° / {stop_hi:.0f}°: a side face of the L2 root (socket body) hits a **{pad_t:.0f} mm "
       f"Shore {shore:.0f} pad** on one of **two posts** on the elbow floor (contact r {r_s:.0f}). Lower stop: post "
       f"on the +x side of L1, where no belt runs. Upper stop: the pad sits on a finger over the lower stage-2 "
       f"strand (2.5 mm above the belt) from a column outside the belt loop; the force runs along the finger (S2-10).")
    pr(f"- Pad E {E_r:.1f} MPa, shape factor {S_f:.2f} → E_c {E_c:.1f} MPa (one face pressed, ×0.7), k {k_pad:.0f} "
       f"N/mm; post {post_b:.0f} × {post_t:.0f} × {post_L:.0f} mm cantilever, bending {k_bend:.0f} + shear "
       f"{k_shear:.0f} → k {k_post:.0f} N/mm (computed; reviews Z10a, N2) → series {k_s:.0f} N/mm.")
    pr(f"- At motor stall ({stall:.2f} N·m, run current): {F_st:.0f} N, pad strain {strain * 100:.0f} %, post root "
       f"{sig_root:.1f} MPa across the layers (≤ 10), overtravel **{th_st:.2f}°** ≈ {th_st * head_mm:.1f} mm at the "
       f"head → **{check('stop', th_st <= 1.0 and strain <= 0.30 and sig_root <= 10)}**.")
    # loose posts (review m2pre L18): fitted after the stage-2 belt; the stop moment tips a post about the outer edge of
    # its foot, so the two wing inserts on the inner side carry it in tension (knurl shear, as the cap inserts)
    f_ext, _, _ = STOP["foot"]
    lever = post_t + f_ext - STOP["ins_in"]
    T_ins = F_st * post_L / lever / 2
    ins3_ = params.INSERT["M3"]
    tau_p = T_ins / (math.pi * ins3_.hole * ins3_.L)
    pr(f"- **Loose stop posts (review m2pre L18):** printed apart and screwed onto the Q02 floor after the stage-2 "
       f"belt, 2 × M3 in inserts in wings beside the column's inner face. At stall the post tips about the outer "
       f"foot edge: {F_st:.0f} N × {post_L:.1f} mm / {lever:.1f} mm lever / 2 = {T_ins:.0f} N per insert → knurl "
       f"shear {tau_p:.2f} MPa → **{check('stop post fixing', value=tau_p, limit=1.8, unit='MPa', ref='L18/B6')}** "
       f"(a transient fault load).")
    # L2 root sockets (S2-11): each of the two spar sockets takes half the J2 stall torque (bending about Z) and half
    # the gravity moment of L2 + head (about the horizontal), as edge pressure on the 30 mm socket and as wall stress
    # around it
    Ls, d_sp, w_sp = 30.0, IN["spar2_d"], IN["spar_wall"]
    mx2 = arm["hc"] / cycle_v11.L1                                  # kg*m: L2 + head first moment about J2
    # N*mm per socket, gravity x1.5 for the dynamic bounce
    M_s = math.hypot(stall / 2, mx2 * 9.81 * 1.5 / 2) * 1000
    p_edge = 6 * M_s / (d_sp * Ls ** 2)
    sig_wall = p_edge * (d_sp / 2) / w_sp
    pr(f"- **L2 root sockets (S2-11):** stall {stall:.2f} N·m and L2 + head gravity {mx2 * 9.81:.2f} N·m (×1.5) "
       f"shared by two {Ls:.0f} mm sockets: {M_s / 1000:.2f} N·m each → edge pressure {p_edge:.2f} MPa, wall stress "
       f"{sig_wall:.1f} MPa with {w_sp:.0f} mm walls → "
       f"**{check('root sockets', value=max(p_edge, sig_wall), limit=5.0, unit='MPa', ref='B1, S2-11')}**. The "
       f"socket floors stay ≥ 3 mm outside the upper 6807 seat; the bores print as teardrops (G5, CAD gate).")
    J22 = arm["I2"] + mot["J"] * cycle_v11.N2 ** 2
    E_full = 0.5 * J22 * 6.45 ** 2
    E_home = 0.5 * J22 * math.radians(20.0) ** 2
    pr(f"- Homing is on the **J2 switch** (electrical index) at 20 % current and ≤ 20°/s ({E_home * 1000:.1f} mJ if "
       f"it reaches a stop). A full-speed hit (lost position) carries {E_full:.2f} J, far beyond what a small pad "
       f"stores: it is a **fault mode** (StallGuard collision detection, soft limits; the pad is a cheap "
       f"sacrificial part), not a design case.")
    pr(f"- **Requirement for the module 2 CAD:** head and L2 clear Q01, the L1 spars and the tail by ≥ 3 mm at J2 = "
       f"**{stop_hi + th_st:.2f}°** (first contact ≥ {contact_need:.1f}°, E9).\n")

    # ---- 6 tilt, fixture, calibration
    pr("## 6. J1/J2 parallelism, the bonding fixture and calibration (review Z7/Z9)\n")
    k_t = K_BRG_R * (s / 1000) ** 2 / 2 * 1000 * KNOCK
    th_g = M_g / k_t
    c_slide = CLEAR_SLIDE[1]                                      # sanded cold (S9): clearance at 20 °C
    # point-loaded floating ring, load swing (S12, same model as J1)
    th_slide = j1_v4.POINT_K * c_slide / s
    tt1 = j1_v4.tilt_terms()
    th_j1 = tt1["clear"] + tt1["q01"] + tt1["lo_ring"] + tt1["elastic"]
    # both J2 inner rings on rib bands, glued anywhere in ±RIB_OFF (R1)
    th_rib2 = 2 * j1_v4.RIB_OFF / s
    span = j1_v4.L2_REACH                                          # J1-J2 distance = L1 (bar span between the blocks)
    th_twist = PAPER / BAR[0] * (span / BAR[1])                   # paper test: no rock > PAPER across the bar width
    # paper test: no gap > PAPER under the bar lying flat (sag -> slope difference)
    th_bow = 8 * PAPER / BAR[1]
    # V-block + square block + bar (bow along, twist across: perpendicular)
    th_fix = V_TOL / s + SQUARE_TOL / 40 + math.hypot(th_twist, th_bow)
    # L1 frame bending + torsion under L2 + head + joint (L15), knock-down for the printed end blocks (D5)
    d_s, t_s = params.L1_SPAR["d"], params.L1_SPAR["t"]
    I_sp = math.pi / 64 * (d_s ** 4 - (d_s - 2 * t_s) ** 4)
    EI2 = 2 * E_AL * I_sp
    F_l2 = W2 + M_J2_EST * G                                     # L2 + head + the J2 joint on the Q02 end
    # N*mm at the Q02 socket end (64 = socket end -> J2 axis)
    M_l2 = M_g * 1000 + F_l2 * 64.0
    th_bend = F_l2 * SPAR_FREE ** 2 / (2 * EI2) + M_l2 * SPAR_FREE / EI2
    # St Venant + bending couple
    k_tor = 2 * G_AL * (2 * I_sp) / SPAR_FREE + 2 * 12 * E_AL * I_sp / SPAR_FREE ** 3 * SPAR_Y ** 2
    th_tor = M_g * 1000 / k_tor
    th_frame = (th_bend + th_tor) / KNOCK
    parts_ = [("J2 elastic (gravity)", th_g),
              (f"L1 frame (Al {d_s:.0f} × {t_s} spars): bending {th_bend * 1000:.1f} + torsion {th_tor * 1000:.1f} "
               f"mrad, ÷ {KNOCK} for the printed end blocks (D5, m2pre L15)", th_frame),
              (f"J2 upper ring in the sanded bore (≤ {c_slide:.3f} mm at 20 °C, point load {j1_v4.POINT_K:.2f} c/s)",
               th_slide),
              (f"both J2 inner rings on bond ribs (± {j1_v4.RIB_OFF:.2f} mm each)", th_rib2),
              ("J1 axis: floating ring, lower ring ribs, elastic, Q01 on the plate roof (j1_v4 §4)", th_j1),
              ("fixture: V-block on the sleeve's two 6807s, square block on Q01's pad face, Al flat bar", th_fix)]
    tot = sum(v for _, v in parts_)
    rss = math.sqrt(sum(v ** 2 for _, v in parts_))
    for nm, v in parts_:
        pr(f"- {nm}: {v * 1000:.1f} mrad")
    pr(f"- **Total J2 axis vs J1 axis: {tot * 1000:.1f} mrad worst, {rss * 1000:.1f} mrad RSS.**")
    L.value("tilt_total_mrad", tot * 1000, "mrad")
    xy = tot * DZ_XY
    pr(f"- **XY (binding):** a point {DZ_XY:.0f} mm away from its calibration height moves {xy:.3f} mm → "
       f"**{check('parallelism', value=xy, limit=XY_TILT_LIM, unit='mm', ref='D35/Z7')}** (tilt ≤ "
       f"{XY_TILT_LIM / DZ_XY * 1000:.0f} mrad).")
    h_un = (tot + tt1["outer"]) * span + (th_j1 + tt1["outer"]) * j1_v4.R_REACH
    drift = tt1["drift"] * j1_v4.R_REACH + c_slide / s * span
    z_touch = cycle_v11.Z["touch"] * 1000
    STOP_Z = (cycle_v11.Z["v"] ** 2 / (2 * cycle_v11.Z["a"]) + cycle_v11.Z["v"] * LATENCY) * 1000
    pr(f"- **Height (derived, review R1):** every board point and tray pocket is always reached in the same pose "
       f"(fixed elbow, same-direction approach, B-15), so every tilt, sag and board warp above is a constant per "
       f"point. The firmware learns a **per-point height map** from the touch-downs (each touch-down updates its "
       f"point). (1) First visit of a point: slow approach over ±{h_un:.1f} mm (all terms worst, J1 against the "
       f"table included) at {cycle_v11.Z['v_touch'] * 1000:.0f} mm/s, "
       f"+{2 * h_un / (cycle_v11.Z['v_touch'] * 1000):.2f} s once per point. (2) In service the map is off only by "
       f"what is not repeatable: both floating rings shifting across their full clearance = {drift:.1f} mm, which "
       f"must stay inside the slow touch window {z_touch:.0f} mm → "
       f"**{check('height drift', value=drift, limit=z_touch, unit='mm', ref='D44/R1')}**. (3) A surface surprise "
       f"beyond the window is caught by the opto at full speed; Z stops in {STOP_Z:.1f} mm → "
       f"**{check('z stop', value=STOP_Z, limit=BUFFER, unit='mm', ref='D44')}**. The former literal ±5 mm "
       f"cup-height limit had no derivation (lesson H8).")
    pr(f"- **Fixture (review S6; drawn in the module-2 CAD as T02/T03, check [14], lesson E30):** a bought Al flat "
       f"bar 40 × 5 × 350 on the table, L1 standing upright on it. At the J1 end a printed **square block** (T02) "
       f"touches Q01's pad face (the annulus squared to the J1 rotor in j1_v4 §3) from below with three pads; L1's "
       f"weight and a water bottle on the tail wall seat it. At the J2 end a printed **V-block** (T03, one "
       f"continuous 100° V) is a C round Q02's +y edge: foot on the bar under Q02, arm over Q02's top; it holds the "
       f"two J2 6807s, slid **dry** onto the inner sleeve's bands, so the sleeve's own bearing axis is referenced "
       f"(the sleeve is glued on the tube with a gap). A rubber band pulls both rings into the V the same way (R9). "
       f"**Order:** this bond comes before Q01 is glued onto J1 (the pad face is covered afterwards). The square "
       f"block prints upright (pads = top layer, parallel to the bed face by the Z axis); the V-block prints on its "
       f"side (foot face a wall, the V line in the bed plane). It sets parallelism only; the lengths are "
       f"calibrated. The rings come off after the cure and are glued in the normal order. **Bar acceptance (P13), "
       f"no gauges:** laid on the flat board, the bar must not rock when pressed at its corners, and a strip of "
       f"printer paper (0.1 mm) must not slide under its middle or ends; that bounds twist {th_twist * 1000:.1f} "
       f"mrad and bow {th_bow * 1000:.1f} mrad (in the budget). Else flip or exchange it.")
    # L9: the fixture can only set the J2 axis if the tube can tilt in its floor socket by more than the frame leaves it
    #     off
    sk = params.FIT["socket_25_gap"]
    # diametral, largest accepted tube
    c_min = sk.cad + params.PRINT["hole_bias"] - params.PRINT["hole_scatter"] - sk.mate
    room = c_min / IN["socket_L"]
    g16 = params.FIT[params.L1_SPAR["fit"]].want[1]
    frame_off = g16 / SOCK_Q01 + g16 / SOCK_Q02 + 2 * PRINT_ANGLE   # spars cocked in both sockets + 2 printed bore axes
    pr(f"- **Fixture room (review m2pre L9):** the tube sits in a plain glue bore Ø{sk.cad} in the floor (no ribs, "
       f"`socket_25_gap`): at the largest accepted tube it can still tilt {room * 1000:.0f} mrad; the un-jigged L1 "
       f"frame (spars cocked in their sockets, {g16} mm over {SOCK_Q01:.0f} + {SOCK_Q02:.0f} mm, plus two printed "
       f"bore axes) leaves Q02 off by ≤ {frame_off * 1000:.1f} mrad → "
       f"**{check('fixture room', value=room, limit=frame_off, op='>=', unit='rad', ref='L9')}**. So the frame is "
       f"bonded first without a jig, and the tube later in the fixture; the epoxy gap is 0.3–0.8 mm radial (non-sag "
       f"grade).")
    # L8: Q01 is glued onto J1 with the L1 frame on it; a counterweight on the tail keeps the CG over the jig pads
    with contextlib.redirect_stdout(io.StringIO()):
        import l1drive_v1                                           # noqa: E402 (lazy: it imports this module)
    l1_tail_x = l1drive_v1.X_TAIL
    l1_spar_len = (A_["L1"] - 45 + 30 - 0.5) - l1_tail_x
    m_sp = params.MASS[params.L1_SPAR["mass"]] * l1_spar_len / 1000
    x_sp = (l1_tail_x + (A_["L1"] - 45 + 30 - 0.5)) / 2
    m_fr = M_Q01 + 2 * m_sp + M_Q02
    x_cg = (M_Q01 * X_Q01 + 2 * m_sp * x_sp + M_Q02 * A_["L1"]) / m_fr
    # the counterweight window itself is computed only in the module-2 CAD (real masses, CG x and y, pad triangle, hang
    # point): one source (review m2fix X3a; the circle model here passed 385 g, outside the real window)
    pr(f"- **Gluing Q01 onto J1 (review m2pre L8):** the L1 frame ({m_fr * 1000:.0f} g estimated, CG at x "
       f"{x_cg:.0f} mm) would tip off the jig pads (pad circle r {j1_v4.PAD_D / 2:.1f}). A small bag of coins hangs "
       f"from the tail (a bottle is too tall, m2release M3); coins go in until the frame rests on **all three "
       f"pads** (a paper strip is pinched at each, m2pre L28). The window in grams (real masses, CG x and y, pad "
       f"triangle) is the module-2 CAD check 'Step G' (m2release M10, m2fix X3a). **Angle:** the J1 rotor is held "
       f"on its −60° pad with tape, and Q01's centreline line sits over the −60° arrow on the top plate (CAD), so "
       f"L1 cures at the right J1 angle (the firmware calibrates the rest).")
    cal_lim = 0.75
    runs = [calib_sim(n_mc=1000, seed=sd) for sd in (1, 2, 3)]
    p95, pmax = max(r_[0] for r_ in runs), max(r_[1] for r_ in runs)
    p95_9, _ = calib_sim(cal_idx=CAL_9)
    p95_5, _ = calib_sim(cal_idx=[0, 18, 342, 360, 180])
    p95_nj, _ = calib_sim(err=dict(jog=0.0))
    p95_j5, _ = calib_sim(err=dict(jog=0.5))
    p95_p1, _ = calib_sim(err=dict(pitch=0.1))
    p95_h, _ = calib_sim(err=dict(home_j1=0.03, home_j2=0.03))
    pr(f"- **Calibration** (D6 extended): the builder measures the board over **all 18 spaces** in both directions "
       f"with a steel rule (±0.5 mm → ±{ERR['pitch']:.3f} mm/space) and enters the pitch; then jogs a printed "
       f"pointer tip (in the cup holder, touching the board through touch-down) over **16 points** (4 × 4 on lines "
       f"1, 7, 13, 19; about 10 min, once). Fit: L1, L2, J2 offset, board pose.")
    pr(f"- Monte Carlo with a truth model that differs from the fit (pitch error, J2 periodic error "
       f"{ERR['per_j2']}°, homing scatter J1 {ERR['home_j1']:.4f}° / J2 {ERR['home_j2']:.4f}° σ per power-up, jog "
       f"{ERR['jog']} mm σ): worst cup error over all 361 points "
       f"**{p95:.2f} mm (95 %, worst of 3 seeds × 1000 builds: " + ", ".join(f"{r_[0]:.2f}" for r_ in runs)
       + f")**, {pmax:.2f} max vs ≤ {cal_lim} → "
         f"**{check('calibration', value=p95, limit=cal_lim, unit='mm', ref='Z7/P6')}**.")
    pr(f"- Truth model also has the J1 run-out {ERR['per_j1']}° (120T on bond ribs, once per turn) + "
       f"{ERR['per_j1b']}° (30T, 4 per turn) (P6a). Homing: the switch only selects the motor's electrical index "
       f"(j1_v4 §5); the residual is 3 % of a full step (P6b).")
    pr(f"- Sensitivity (95 %): 3 × 3 points {p95_9:.2f} mm; 4 corners + tengen {p95_5:.2f} mm; a perfect jog "
       f"{p95_nj:.2f} mm (the floor set by pitch, homing and run-out); jog 0.5 mm σ {p95_j5:.2f} mm; pitch from one "
       f"measured cell (±0.1 mm/space) {p95_p1:.2f} mm; switch-only homing (J1 0.03° σ) {p95_h:.2f} mm. Hence the "
       f"manual: 16 points, pointer touching, pitch over 18 spaces, and a commissioning test (jog one point 5 "
       f"times; the scatter must be ≤ 0.3 mm).\n")

    # ---- 7 mass
    pr("## 7. Mass of the J2 joint (estimate until the CAD weighs it)\n")
    tp = j1_v4.tube_props(j1_v4.GEO["tube_od"], j1_v4.GEO["tube_t"])
    m_tube = tp["A"] * (z["tube"][1] - z["tube"][0]) * 2.7e-6
    h_rot = z["rotor_top"] - z["rotor_bottom"]
    v_rot = math.pi / 4 * ((pd(T100) - 1.5) ** 2 - BRG["D"] ** 2) * h_rot * 0.7 + 2 * 30 * 24 * 20 * 0.5
    m_rot = v_rot * params.MASS["rho_petg"]
    m_brg = 2 * BRG["m"] + N_SP * 0.002
    m_j2 = m_tube + m_rot + m_brg + 0.025                        # + cap, collar, spacer, pusher, ties
    pr(f"- Tube {m_tube * 1000:.0f} g, rotor ≈ {m_rot * 1000:.0f} g, bearings + springs {m_brg * 1000:.0f} g, "
       f"cap/collar/spacer/pusher/ties ≈ 25 g → **≈ {m_j2 * 1000:.0f} g** (v1.0 J2 bearings alone: "
       f"{(2 * params.MASS['51107'] + params.MASS['6807']) * 1000:.0f} g).\n")

    record_values(L, locals())
    pr(f"## Verdict\n\n**{L.verdict()}**\n")
    pr("## Assumptions\n")
    for a in ("L2 + head: CAD v1.0 × 1.15 + the pancake Z; 20 N misuse at the head; 60 N lift on the collar",
              f"6807 radial stiffness {K_BRG_R / 1000:.0f} N/µm, knock-down {KNOCK}; epoxy design shear {TAU_BOND} MPa",
              "GT2 allowable tension and modulus: SDP-SI Synchronous Belt Data Summary (2M PowerGrip GT2), "
              "params.GT2_BELT",
              f"Rubber pad: Gent E at Shore {shore:.0f} A, compression modulus with φ ≈ 0.6; PETG E {E_pr:.0f} MPa "
              f"in the stop post",
              "Belt length tolerance ±0.5 mm; L1 build ±1.5 mm; slide-bore clearance from the coupon-tuned window "
              "(params.FIT)",
              f"Calibration: errors {ERR}; 3 × 1000 Monte Carlo builds (sensitivities 300)",
              f"MGN9C ratings {params.MGN9C.source} × {params.MGN9C.knock}; slide friction μ {MU_SLIDE}"):
        pr(f"- {a}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    return L.write(os.path.splitext(OUT)[0] + ".json")


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
