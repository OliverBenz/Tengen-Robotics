"""Module 1 v4.2: the simplified J1 joint (D50, D54; v4.2 = D56 after the builder review v42, B-1...B-24).

Concept (D56): ONE printed ROTOR (the 120T pulley, both bearing bands and a threaded collar in one print) is the J1
spindle. A commodity Al tube 25 x 2 is glued into the rotor's pulley band as the stiffening core and cable conduit; its
tolerance does not matter (glue gap). Two 6807 deep-groove bearings in ONE printed housing (both seats in one print).

Ring assignment (lesson B17, reviews Z5/P4): the arm moment turns WITH the rotor. At the upper bearing gravity dominates
(belt 35 N), so the upper INNER ring is point-loaded and may float; the outer rings and the lower inner ring (stationary
belt load ~105 N vs rotating gravity 57-122 N) are fixed:
  - both OUTER rings: epoxy in bond-rib bores against the central housing web (no press, no crush ribs: review B-8);
  - LOWER inner ring: epoxy on the rotor's lower band, seated on the pulley hub;
  - UPPER inner ring: on a printed band that is sanded until the ring just slides (no rock), greased; its friction under
    the radial load is subtracted from the preload (review P3);
  - preload: 10 coil springs stand in up-facing pockets of a keyed pusher ring on the upper inner ring; a keyed spring
    plate above them is pushed down by a printed M34x2 nut on the rotor collar until the nut is flush with the collar
    top. The whole preload loop is on the rotor and on the housing web: rotor -> nut -> plate -> springs -> pusher ->
    upper inner -> balls -> upper outer -> web -> lower outer -> balls -> lower inner -> pulley hub -> rotor. The tube
    and every glue joint stay out of it, the joint can be run and tested before L1 exists (B-23), and Q01 is glued
    afterwards without any spring load or clamp (B-3, B-4, B-5).
  - the soft springs make the force nearly independent of the printed heights in the loop: the full stack is computed at
    its corners and by Monte Carlo (B10, B16), with the design spring and with the substitute a builder can buy (B-7).

Belt tensioners (reviews Z6, P1, P2; v4.2 B-6): every tensioned slide runs on a bought MGN9 rail and is pushed by a jack
screw through a spring. The tension is SET BY SPRING LENGTH (each spring weighed once on a kitchen scale at its target
length; a printed feeler fork per belt), not by pluck. At J1 motor, intermediate and J1 are collinear, so the stage-1
belt pulls on the intermediate block: its spring is sized for the net force.

Writes analysis/results/j1_v4.md (+ .json ledger). Loads reuse the v1.0 CAD masses (arm_v1) with the v1.1 allowance.
"""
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
import params  # noqa: E402
import verify  # noqa: E402

OUT = os.path.join(HERE, "results", "j1_v4.md")
G = 9.81
_B = params.BRG["6807"]
BRG = dict(name="6807-2RS (61807)", d=_B.d, D=_B.D, B=_B.B, C=_B.C, C0=_B.C0, m=_B.m, land_o=_B.land_o,
           land_i=_B.land_i, B_tol=_B.B_tol,
           play=(0.0, 0.08))      # axial play taken up by the preload, per bearing (one-sided; assumption)
SP = params.SPRING
N_SP = SP.n_per_joint["J1"]
SP_SUB = params.SPRING_SUB
TUBE = params.TUBE25
RAIL = params.MGN9C

# ------------------------------------------------------------------ geometry (mm, Z above the table)
W_NOM = 12.0             # mm: nominal spring working length -> 30 N per spring (sec. 2)
PUSHER = (2.0, 6.0)      # foot (gap to the housing top, P9) and body (ring eversion <= 5 MPa, P5)
POCKET = 3.0             # spring pocket depth in the pusher top (springs stand in it during assembly, B-4)
Q_GAP = 1.5              # pusher top -> spring plate underside: must stay open at the shortest working length (sec. 2)
# spring plate: its inner rim (under the nut, inside the spring circle) top -> pocket ceiling (stepped plate)
PLATE_STEP = 5.0
# spring plate inner rim thickness (rim bottom = plate underside, Q_GAP above the pusher); rim bending sec. 2 (S7)
RIM_T = 2.5
PLATE_ROOF = 2.0         # material above the plate's pocket ceilings (outer part; Q01 is recessed over it)
NUT_H = 4.0              # printed M34x2 nut on the rotor collar, sits on the plate rim; set flush with the collar top
FLUSH_NUT = 0.1          # mm: nut flush with the collar top, felt with a fingertip / straightedge
# Q01 underside -> nut top and Q01 recess -> plate roof: rotor <-> rotor; 3 printed jig pads on the plate roof set it
# during the Q01 cure (sec. 3, S10)
J_GAP = 1.0
# spring cassette (S1, R3): 3 temporary M3 screws pre-compress pusher + springs + plate to this on the bench
W_PRE = W_NOM + 0.5
# mm: printed split spacer clips (Q_GAP + W_PRE - W_NOM tall) that stop the cassette screws at W_PRE (R2)
CLIP_TOL = 0.15
SQNUT = (5.5, 1.8)       # mm: M3 square nut DIN 562 (width, thickness), captive in a side slot of the pusher body (R2)
# mm: PETG above the square-nut slot (slot at the top of the pusher body keeps the screw short, E2 >= 1)
SLOT_ROOF = 1.0
SCREW_LENGTHS = (10, 12, 16, 20, 25)   # mm: stock M3 ISO 4762 lengths
# mm: printed length stop (the fork's 0 step) height error when a preload spring is weighed (R4)
LSTOP_TOL = 0.15
W_ST1 = 9                # mm: stage-1 belt width (sec. 1b: 6 mm fails the tight side, 9 mm passes); j1deck_v1 stacks it
RAIL_DRAG = 1.0          # N: MGN9 carriage drag in the tensioner (B-6)
TENS_L0_TOL = 0.5        # mm: free-length tolerance of an unweighed catalogue tensioner spring
TUBE_T_MIN = 1.5         # mm: thinnest accepted tube wall (order spec "25 × 2 or 25 × 1.5", N4/R7)
WALL_MIN = 1.0           # mm: thinnest printed wall beside a pocket or slot (E2)
SOCKET_RELIEF = 1.5      # Q01 socket is blind 1.5 mm deeper than the tube top: the tube never bottoms (E12, S11)
GEO = dict(
    tube_od=TUBE.D, tube_t=TUBE.t,
    # rotor pulley: cam ring 32.5-38.5, flanges 38.5-40 / 56-57.5, hub to 62 (on the lower inner ring)
    pulley_z=(32.5, 62.0),
    band_z=(40.0, 56.0),                    # GT2-15 tooth band (belt 15 + 1)
    # pulley hub face on the lower inner ring: >= 0.5 mm radial margin to land_i (review Z15)
    hub_od=37.6,
    lo_brg_z=(62.0, 69.0), up_brg_z=(97.0, 104.0),
    web_z=(69.0, 97.0),                     # housing web between the seats: both outer rings bonded against it
    web_id=44.6,                            # web bore: clear of the inner rings and seals (land_o 43.4 + 0.6 radial)
    plate_z=(72.0, 87.0),                   # drive-deck top plate (v3.3)
    housing_z=(61.0, 104.0),                # top flush with the upper outer ring
    # rotor bands under both inner rings (lower: bond_6807_id, upper: band_6807_sand)
    rotor_band_od=35.0,
    collar_thread=(34.0, 2.0),              # M34 x 2 on the rotor collar above the upper band (passes both 6807 bores)
    # pusher bore 34.6 slides over the thread; foot on the inner ring only (land_i 19.3)
    pusher_r=(17.3, 31.5), foot_r=(17.6, 19.0),
    # 10 pockets, 36° apart; r 25.5 leaves ≥ 1 mm beside the square-nut slots (2026-11-26: r 24 / 28 had a 0.2 mm outer
    # wall)
    spring_r=25.5, spring_pocket_d=params.cad("pocket_coil"),
    # Q01 socket on the tube top (bond_25); 18 keeps the tube top at v4.1's Z 139 (L1 channel under the J2 belt, j2_v4
    # Y2)
    q01_socket=18.0,
    # the tube is glued only in the pulley band; above it floats in the rotor bore (thermal, sec. 3)
    tube_bond=(32.5, 62.0),
)
GEO["plate_r"] = GEO["pusher_r"][1]                               # spring plate outer radius = pusher
# plate bore above the rim (nut pocket): 1.5 mm wall to the spring pockets
GEO["plate_step_r"] = GEO["spring_r"] - GEO["spring_pocket_d"] / 2 - 1.5
# printed collar nut: 0.5 mm radial clearance in the plate bore
GEO["nut_od"] = 2 * (GEO["plate_step_r"] - 0.5)
# rotor between the bands: passes the lower inner ring when the rotor goes up (sec. 3)
GEO["rotor_mid_od"] = params.cad("bond_6807_id")
# mm: jig-pad centre circle inside the plate-roof edge (pads sit on the solid roof above the pockets)
PAD_EDGE = 2.0
# mm: jig-pad circle on the plate roof (wider = less Q01 tilt)
PAD_D = 2 * (GEO["plate_r"] - PAD_EDGE)
GEO["pusher_foot"] = (GEO["up_brg_z"][1], GEO["up_brg_z"][1] + PUSHER[0])
GEO["pusher_body"] = (GEO["pusher_foot"][1], GEO["pusher_foot"][1] + PUSHER[1])
GEO["pusher_t"] = sum(PUSHER)
GEO["pocket_floor"] = GEO["pusher_body"][1] - POCKET
GEO["pocket_ceiling"] = GEO["pocket_floor"] + W_NOM
GEO["spring_plate"] = (GEO["pusher_body"][1] + Q_GAP, GEO["pocket_ceiling"] + PLATE_ROOF)
GEO["plate_rim"] = (GEO["spring_plate"][0], GEO["spring_plate"][0] + RIM_T)
GEO["nut_z"] = (GEO["plate_rim"][1], GEO["plate_rim"][1] + NUT_H)
GEO["rotor_z"] = (GEO["pulley_z"][0], GEO["nut_z"][1])             # collar top = nut top (flush)
GEO["q01_bottom"] = GEO["nut_z"][1] + J_GAP
GEO["hub_socket_z"] = (GEO["q01_bottom"], GEO["q01_bottom"] + GEO["q01_socket"])
# bottom flush with the rotor; top 1.5 below the blind socket end (S11)
GEO["tube_z"] = (GEO["pulley_z"][0], GEO["hub_socket_z"][1])
GEO["q01_socket_ceiling"] = GEO["tube_z"][1] + SOCKET_RELIEF
# Q01 recess ceiling over the plate roof (jig pads, S10)
GEO["q01_pad_z"] = GEO["spring_plate"][1] + J_GAP
# mm: "slides by hand, no felt rock" at the sanding temperature (a 0.06 rock tilts the ring 8.6 mrad, ±0.2 mm at its
# rim: felt)
CLEAR_SAND = (0.01, 0.06)
# K: the band is test-fitted WARM (2 min in ~35 °C tap water) so it never locks in a warm room (review S9)
DT_SAND = 15.0
# clearance of the upper band at 20 °C: test-fitted DT_SAND warmer, the PETG band (70e-6/K) shrinks more than the
# steel ring (12e-6/K) on Ø35
CLEAR_UP = (CLEAR_SAND[0] + 35.0 * (70e-6 - 12e-6) * DT_SAND, CLEAR_SAND[1] + 35.0 * (70e-6 - 12e-6) * DT_SAND)
SWING = 38.0             # deg: load-direction swing at the point-loaded floating ring with pose (P4)
# tilt of a point-loaded ring in clearance c: c/2 constant + c/2 sin(swing) (S12/B-11)
POINT_K = (1 + math.sin(math.radians(SWING))) / 2
# mm on diameter: bond-rib tips designed this much clear of the ring (S13); single source (K1)
RIB_CLEAR = params.BOND_RIB.tip_clear
# mm radial: worst off-centre of a ring glued on ribs (0 … 0.16 clearance, review R1)
RIB_OFF = (RIB_CLEAR + params.PRINT["hole_scatter"]) / 2
# mm: jig pads (one printed ring cut in 3) and the plate-roof face run-out over PAD_D
PAD_TOL, FACE_RUNOUT = 0.04, 0.05
R_REACH = 600.0          # mm: largest cup radius from J1 (L1 + L2)
L2_REACH = 300.0         # mm: cup radius from J2
END_EMBED = 0.04         # mm per end: unground spring end embedding into PETG until <= 5 MPa (review S14)
# mm: one 0.2 mm print layer per step (0.25 with the stand drag gave 10.1 % > SET_TOL); steps from the spring corners
# (m1final K4)
FORK_STEP = 0.20
# mm: step-to-step error inside one print. Steps are whole 0.2 mm layers (m1final), so every tine rounds the same way in
# the slicer and only the Z positioning remains (~0.01-0.02); the old 0.05 covered 0.25 mm steps that did not line up
# with the layers. The fork's absolute print error cancels (same gauge in stand and robot)
FORK_TOL = 0.02
# Dead-weight weighing (review m1final K5/K14): the hand never presses on the scale, and the weight HANGS. The P29
# bracket is clamped to the table edge; the spring sits on its seat around an M4 rod, washer + nut on top; the rod hangs
# through the seat with the P29b hook and a bucket of water (weighed on the kitchen scale with rod, nut, washer and
# hook). A hanging load centres itself, so the rod barely touches its hole. Preload springs pass if the P26 go-gauge
# (W_NOM) still slips between washer and seat; for a tensioner spring the fork interval "step n slips in, n + 1 does
# not" is read, and the same interval is set on the robot.
# N: hanging rod in a 0.6 mm clearance hole, self-centring (assumption; a standing load was ~7 N, K14)
STAND_DRAG = 0.1
BATCH_VAR = 0.10         # spring-to-spring force scatter inside one batch (2 of a batch are weighed, review S2)
SETTLE = 0.14            # mm: PETG settling in the preload loop (B3, v3.3 value)
TAU_BOND = 2.0           # MPa: design shear stress, 2-part epoxy on sanded Al / PETG (conservative; lap shear 5-15 MPa)
E_PETG = 2000.0          # MPa
K_BRG_R = 30e3           # N/mm: radial stiffness of one preloaded 6807 (assumption, typical 20-60 N/um)
KNOCK = 0.5              # printed housing/plate knock-down on tilt stiffness (D5)
PRINT_H = 0.2            # mm: printed height tolerance of a functional height (G4)
MU_RING = 0.20           # greased steel ring on sanded PETG (dry 0.3): friction of the floating ring (review P3)
MU_THREAD = 0.15         # greased printed PETG thread and nut face (dry 0.3)
SCALE_TOL = 0.03         # kitchen scale + reading: force of one tensioner spring at its target length (review B-6)


def tube_props(od, t):
    di = od - 2 * t
    A = math.pi / 4 * (od ** 2 - di ** 2)
    I = math.pi / 64 * (od ** 4 - di ** 4)
    return dict(di=di, A=A, I=I, W=I / (od / 2), J=2 * I)


def spring(sp=None, ground=True):
    """EN 13906-1 rate, block length, minimum working length and allowed static stress (0.5 Rm) of a compression spring.
    Unground closed ends: Lc = (nt + 1.5) d (review S14)."""
    sp = SP if sp is None else sp
    D = sp.De - sp.d
    k = sp.G * sp.d ** 4 / (8 * D ** 3 * sp.n)
    w = D / sp.d
    kw = (w + 0.5) / (w - 0.75)                                  # Bergstraesser stress correction
    Lc = (sp.nt if ground else sp.nt + 1.5) * sp.d
    Sa = (0.0015 * D ** 2 / sp.d + 0.1 * sp.d) * sp.n           # EN 13906-1 minimum sum of gaps
    return dict(k=k, D=D, kw=kw, Lc=Lc, Lmin=Lc + Sa, tau_allow=0.5 * sp.Rm,
                tau_per_N=8 * D / (math.pi * sp.d ** 3) * kw)


def pad_k(w, h, t_free, shore, bonded=False):
    """Rubber pad in compression: Gent E from Shore A, shape factor S = loaded / free area, E_c = E (1 + 2 phi S^2);
    one unbonded face (pressed only): x 0.7 (review N2)."""
    E = 0.0981 * (56 + 7.66 * shore) / (0.137505 * (254 - 2.54 * shore))
    S = w * h / (2 * (w + h) * t_free)
    Ec = E * (1 + 2 * 0.6 * S ** 2) * (1.0 if bonded else 0.7)
    return dict(E=E, S=S, Ec=Ec, k=Ec * w * h / t_free)


def ring_eversion(F, r_load, r_foot, ri, ro, t):
    """Printed pusher ring loaded at r_load, supported at r_foot (Timoshenko narrow ring): m = F/(2 pi r_load) e,
    sigma = m R c / I, dishing phi = m R^2 / (E I) (review P5)."""
    e = r_load - r_foot
    m = F / (2 * math.pi * r_load) * e
    b = ro - ri
    I = b * t ** 3 / 12
    R = (ri + ro) / 2
    return dict(sigma=m * R * (t / 2) / I, phi=math.degrees(m * R ** 2 / (E_PETG * I)), e=e)


def set_err(F, k):
    """Force error of a weighed tensioner spring set by its fork interval (D56 m1final): scale, one full fork step (the
    same interval read in the stand and set on the robot) + step error, stand drag, rail drag."""
    return SCALE_TOL * F + k * (FORK_STEP + FORK_TOL) + STAND_DRAG + RAIL_DRAG


def tensioner(F_pull, z1, z2, L_belt, C, width, n_springs=1, L_pet=0.0, L_al=0.0, pitch=0.7, F_spring=None, tol=None):
    """Spring-backed jack screw on an MGN9 slide (reviews Z6, P1). F_pull: effective pull at the planner cap.
    T0: pluck target (cycle_v11.t0_target, setting tolerance included). The spring(s) push the slide with 2 T0
        cos(alpha) unless F_spring (net force, e.g. with a collinear second stage) is given. L_pet / L_al: printed /
        aluminium length in
    the centre distance (thermal drift). tol: setting tolerance on T (default cycle_v11.SET_TOL)."""
    ts = params.TENS_SPRING
    sp = spring(ts)
    tol = cycle_v11.SET_TOL if tol is None else tol
    T0 = cycle_v11.t0_target(F_pull, tol)
    tight = cycle_v11.tight_side(F_pull, tol)
    allow = cycle_v11.belt_allow(width)
    R, r = z2 * 2 / math.pi / 2, z1 * 2 / math.pi / 2
    sin_a = (R - r) / C
    cos_a = math.sqrt(1 - sin_a ** 2)
    Fs_tot = 2 * T0 * cos_a if F_spring is None else F_spring
    Fs = Fs_tot / n_springs
    Lw = ts.L0 - Fs / sp["k"]
    span = math.sqrt(C ** 2 - (R - r) ** 2)                    # C4
    mu = params.MASS["belt6_per_m"] * width / 6
    f = 1 / (2 * span / 1000) * math.sqrt(T0 / mu)
    f_lo, f_hi = (1 / (2 * span / 1000) * math.sqrt(T0 * (1 + s_) / mu) for s_ in (-tol, tol))
    EA = params.GT2_BELT["EA_per_mm"] * width * params.GT2_BELT["narrow_knock"]
    # strand tension per mm of centre distance (loop +2 dC, review P7)
    k_belt = 2 * EA / L_belt
    dC = (L_pet * (70e-6 - params.GT2_BELT["alpha"]) + L_al * (23e-6 - params.GT2_BELT["alpha"])) * 10.0   # mm per 10 K
    dT_rigid = k_belt * dC
    dT_spring = n_springs * sp["k"] * dC / (2 * cos_a)
    per_turn = n_springs * sp["k"] * pitch / (2 * cos_a)         # strand tension per jack-screw turn
    F_lat = F_pull * sin_a                                       # reversing lateral push on the slide (review P1)
    tau = Fs * sp["tau_per_N"]
    ok = tight <= allow and Lw >= sp["Lmin"] and tau <= sp["tau_allow"] and Fs > 0
    return dict(T0=T0, tight=tight, allow=allow, Fs=Fs, Fs_tot=Fs_tot, Lw=Lw, f=f, f_lo=f_lo, f_hi=f_hi, span=span,
                k_belt=k_belt, dT_rigid=dT_rigid, dT_spring=dT_spring, per_turn=per_turn, F_lat=F_lat, sin_a=sin_a,
                cos_a=cos_a, tau=tau, sp=sp, ok=ok, L=L_belt, C=C, tol=tol)


def tens_rows(pr, rows):
    pr("| Belt | Width / length / C | Pull at the cap | T0 target | Tight side (+10 %) vs allowable | Spring(s) | "
       "**Pluck** (±10 % T) | per jack turn | lateral push | drift per 10 K: clamped / sprung |")
    pr("|---|---|---|---|---|---|---|---|---|---|")
    for nm, F, w, n, t in rows:
        pr(f"| {nm} | {w} mm / {t['L']} mm / {t['C']:.1f} | {F:.0f} N | {t['T0']:.1f} N | {t['tight']:.1f} / "
           f"{t['allow']:.1f} N | {n} × {t['Fs']:.0f} N (L {t['Lw']:.1f}) | **{t['f']:.0f} Hz** "
           f"({t['f_lo']:.0f}–{t['f_hi']:.0f}) | {t['per_turn']:.1f} N | ±{t['F_lat']:.1f} N | {t['dT_rigid']:.1f} "
           f"/ {t['dT_spring']:.2f} N |")


def coil_stack(terms, n, settle=None, n_mc=20000, seed=3, sp=None, ground=True):
    """terms: list of (name, sign, nominal, lo, hi) whose signed sum is the spring working length W.
    Worst corners (W, L0, rate, settling) and a Monte Carlo (uniform terms, one spring batch: correlated rate; review
    P8).
    sp: the spring (default the design spring; params.SPRING_SUB for the marketplace substitute, review B-7)."""
    settle = (SETTLE if settle is None else settle) + (0.0 if ground else 2 * END_EMBED)
    SP_ = SP if sp is None else sp
    s = spring(SP_, ground)
    W = sum(sg * nom for _, sg, nom, _, _ in terms)
    W_lo = sum(sg * (lo if sg > 0 else hi) for _, sg, _, lo, hi in terms)    # shortest W = most compression
    W_hi = sum(sg * (hi if sg > 0 else lo) for _, sg, _, lo, hi in terms)
    kn = n * s["k"]
    F_nom = kn * (SP_.L0 - W)
    F_min = kn * (1 - SP_.k_tol) * (SP_.L0 - SP_.L0_tol - W_hi - settle)
    F_max = kn * (1 + SP_.k_tol) * (SP_.L0 + SP_.L0_tol - W_lo)
    rnd = random.Random(seed)
    Fs = []
    for _ in range(n_mc):
        w = sum(sg * rnd.uniform(lo, hi) for _, sg, _, lo, hi in terms)
        Fs.append(kn * (1 + rnd.uniform(-SP_.k_tol, SP_.k_tol)) * (
            SP_.L0 + rnd.uniform(-SP_.L0_tol, SP_.L0_tol) - w - rnd.uniform(0, settle)))
    Fs.sort()
    F_mc = (Fs[int(0.023 * n_mc)], sum(Fs) / n_mc, Fs[int(0.977 * n_mc)])
    tau = 8 * (F_max / n) * s["D"] / (math.pi * SP_.d ** 3) * s["kw"]
    return dict(W=W, W_lo=W_lo, W_hi=W_hi, F_nom=F_nom, F_min=F_min, F_max=F_max, F_mc=F_mc, tau=tau, spring=s,
                ok_block=W_lo >= s["Lmin"], ok_tau=tau <= s["tau_allow"])


def stack_terms():
    """J1 working length W = spring plate pocket ceiling - pusher pocket floor =
    rotor (hub top -> collar top) + nut flush - nut + plate step (rim top -> pocket ceiling) - 2 B - web - pusher -
    play_lo + play_up.
    Everything in the loop is on the rotor or the housing web; the tube is not in it."""
    g = GEO
    Lr = g["rotor_z"][1] - g["pulley_z"][1]
    web = g["web_z"][1] - g["web_z"][0]
    B, (bl, bh) = BRG["B"], BRG["B_tol"]
    p0, p1 = BRG["play"]
    h_p = g["pocket_floor"] - g["pusher_foot"][0]
    return [("rotor: hub top → collar top (printed)", +1, Lr, Lr - PRINT_H, Lr + PRINT_H),
            ("nut flush with the collar top (felt)", +1, 0.0, -FLUSH_NUT, FLUSH_NUT),
            ("nut height (printed)", -1, NUT_H, NUT_H - 0.15, NUT_H + 0.15),
            ("spring plate step: rim top → pocket ceiling (printed)", +1, PLATE_STEP, PLATE_STEP - 0.15,
             PLATE_STEP + 0.15),
            ("housing web between the seats (printed)", -1, web, web - PRINT_H, web + PRINT_H),
            ("lower 6807 width", -1, B, B + bl, B + bh),
            ("upper 6807 width", -1, B, B + bl, B + bh),
            ("lower bearing axial play (taken up: the rotor rises, review S8)", +1, 0.0, p0, p1),
            ("upper bearing axial play (inner ring pushed down)", +1, 0.0, p0, p1),
            ("pusher: foot → pocket floor (printed)", -1, h_p, h_p - 0.15, h_p + 0.15)]


def arm_loads():
    """Arm gravity moment (stretched) and weight on J1, belt hub load and pulley overhang (shared by main and
    tilt_terms)."""
    js = arm_v1.load()
    c = arm_v1.cad_lists(js)
    allow = 1.15
    dm_z, x_z = 0.105, 0.290                                   # NEMA 17 pancake Z (cycle_v11)
    L1 = 0.300
    M_g = ((c["mL1"] * c["xL1"] + c["mL2"] * (L1 + c["xL2"])) * allow + dm_z * (L1 + x_z)) * G     # N*m
    W_arm = ((c["mL1"] + c["mL2"]) * allow + dm_z) * G
    F_pull = cycle_v11.belt_pull(cycle_v11.J1_CAP_DESIGN, cycle_v11.R120)
    T0 = cycle_v11.t0_target(F_pull)
    s = (sum(GEO["up_brg_z"]) - sum(GEO["lo_brg_z"])) / 2
    a = sum(GEO["lo_brg_z"]) / 2 - sum(GEO["band_z"]) / 2
    return dict(M_g=M_g, W_arm=W_arm, F_pull=F_pull, T0=T0, F_hub=2 * T0, s=s, a=a)


def tilt_terms(c_up=None):
    """J1 axis tilt terms in rad. Floating (point-loaded) ring: POINT_K c / s (S12, B-11); lower inner ring centred on
    bond
    ribs (RIB_CLEAR/2 radial); elastic: bearings + PETG rotor between them + tube cantilever to Q01 (S12b). Used by
    j2_v4 sec. 6."""
    c_up = CLEAR_UP[1] if c_up is None else c_up
    ld = arm_loads()
    s, M = ld["s"], ld["M_g"] * 1000                              # mm, N*mm
    k_t = K_BRG_R * s ** 2 / 2 * KNOCK                            # N*mm/rad
    I_r = math.pi / 64 * (GEO["rotor_band_od"] ** 4 - params.cad("bond_25") ** 4)
    L_t = sum(GEO["hub_socket_z"]) / 2 - sum(GEO["up_brg_z"]) / 2
    el = dict(bearings=M / k_t, rotor=M * s / (3 * E_PETG * I_r),
              tube=M * L_t / (69000.0 * tube_props(GEO["tube_od"], GEO["tube_t"])["I"]))
    return dict(clear=POINT_K * c_up / s, q01=(PAD_TOL + FACE_RUNOUT) / PAD_D, lo_ring=RIB_OFF / s,
                elastic=sum(el.values()), el=el, s=s,
                # both outer rings on ribs, off-centre opposite: J1 axis vs the table (R1)
                outer=2 * RIB_OFF / s,
                # floating ring moving across its clearance: not repeatable per pose
                drift=c_up / s)


def acceptance_force(n, W_hi, fr, W_load, push=20.0, left=20.0):
    """Kitchen-scale acceptance of a spring batch (review S2): force each weighed spring must reach at W_NOM so that the
    worst stack corner keeps `left` N: n (F_acc (1 - SCALE_TOL)(1 - BATCH_VAR) - k_hi (W_hi - W_NOM + settle)) >= left +
    fr + W_load + push.
    k_hi: the stiffer of design and substitute rate +15 % (a stiff spring loses more over the extra length)."""
    k_hi = max(spring()["k"], spring(SP_SUB)["k"]) * (1 + SP.k_tol)
    drop = k_hi * (W_hi - W_NOM + SETTLE + 2 * END_EMBED + LSTOP_TOL)   # + a length stop printed short reads high (R4)
    return ((left + fr + W_load + push) / n + drop) / ((1 - SCALE_TOL) * (1 - BATCH_VAR))


def fill_force(F_acc):
    """Hanging dead-weight acceptance (review m1final K5/K14): scale reading of bucket + water + rod + nut + washer +
    hook.
    A spring passes if the W_NOM go-gauge still slips in, i.e. it pushes >= reading (1 - SCALE_TOL) - STAND_DRAG (the
    drag helps the spring hold); filling F_acc + STAND_DRAG / (1 - SCALE_TOL) keeps the acceptance formula's F_acc (1 -
    SCALE_TOL)."""
    return F_acc + STAND_DRAG / (1 - SCALE_TOL)


def fork_range(t):
    """Fork steps for one tensioner (review m1final K4): spring length at the target force over the free-length and rate
    corners, in FORK_STEP steps around the nominal working length. Returns (first, last) step offsets from nominal."""
    ts, k = params.TENS_SPRING, t["sp"]["k"]
    lo = (ts.L0 - TENS_L0_TOL) - t["Fs"] / (k * (1 - ts.k_tol))
    hi = (ts.L0 + TENS_L0_TOL) - t["Fs"] / (k * (1 + ts.k_tol))
    return math.floor((lo - t["Lw"]) / FORK_STEP), math.ceil((hi - t["Lw"]) / FORK_STEP)


def acceptance_j1():
    """J1 kitchen-scale acceptance force per weighed spring (N), from the J1 stack and ring friction (used by j2_v4
    too)."""
    ld = arm_loads()
    st = coil_stack(stack_terms(), N_SP)
    fr = MU_RING * (ld["M_g"] / ld["s"] * 1000 + ld["F_hub"] * ld["a"] / ld["s"])
    return acceptance_force(N_SP, st["W_hi"], fr, ld["W_arm"])


def record_values(L, v):
    """Key numbers of this script for the baseline diff (tests/baseline/j1_v4.json)."""
    st, t1, t2 = v["st"], v["t1"], v["t2"]
    for key, val, unit in (("tube_length", GEO["tube_z"][1] - GEO["tube_z"][0], "mm"), (
        "gravity_moment", v["M_g"], "N*m"),
                           ("static_safety_min", BRG["C0"] / v["worst"], "-"), (
                               "seat_pressure_sustained", v["p_static"], "MPa"),
                           ("preload_nominal", st["F_nom"], "N"), ("preload_F_min", st["F_min"], "N"),
                           ("preload_F_max", st["F_max"], "N"),
                           ("preload_left_worst", v["F_net_min"], "N"), ("spring_tau_max", st["tau"], "MPa"),
                           ("pusher_sigma_max", v["ev"]["sigma"], "MPa"), ("st2_T0", t2["T0"], "N"),
                           ("st2_tight", t2["tight"], "N"),
                           ("st2_pluck", t2["f"], "Hz"), ("st1_T0", t1["T0"], "N"), ("st1_tight", t1["tight"], "N"),
                           ("st1_pluck", t1["f"], "Hz"),
                           ("st2_spring_force", t2["Fs"], "N"), ("tilt_total", v["th_tot"] * 1000, "mrad"),
                           ("stop_overtravel", v["th_p"], "deg"),
                           ("bond_margin_min", min(v["T_p"], v["T_h"]) / v["stall"], "x stall"),
                           ("preload_sub_F_min", v["st_sub"]["F_min"], "N"),
                           ("preload_left_sub", v["F_net_sub"], "N"), ("nut_torque", v["T_nut"], "N*m"),
                           ("tension_set_err_st2", v["e2"] * 100, "%"), ("tension_set_err_st1", v["e1"] * 100, "%")):
        L.value(key, val, unit)

def main():
    out = []
    pr = out.append
    L = verify.Ledger("j1_v4")
    check = L.check

    ld = arm_loads()
    M_g, W_arm = ld["M_g"], ld["W_arm"]
    tp = tube_props(GEO["tube_od"], GEO["tube_t"])
    s = (sum(GEO["up_brg_z"]) - sum(GEO["lo_brg_z"])) / 2       # bearing spacing (centres)
    z_lo = sum(GEO["lo_brg_z"]) / 2
    z_p = sum(GEO["band_z"]) / 2
    a = z_lo - z_p                                              # pulley overhang below the lower bearing

    F_pull = cycle_v11.belt_pull(cycle_v11.J1_CAP_DESIGN, cycle_v11.R120)
    T0 = cycle_v11.t0_target(F_pull)
    F_hub = 2 * T0
    mot = cycle_v11.MOTORS["NEMA17-38"]
    # joint torque at stall, run current
    stall = mot["T_h"] * cycle_v11.I_RUN / mot["I_r"] * cycle_v11.N1 * cycle_v11.ETA
    M_mis = 20.0 * 0.600                                        # 20 N vertical push on the head at full reach

    cases = [("operating: 2 × gravity + belt", 2 * M_g, F_hub), (
        "misuse: gravity + 20 N push at the head + belt", M_g + M_mis, F_hub)]

    pr("# Module 1 v4.2 — simplified J1 joint (D50, D54, D56)\n")
    pr("Generated by `analysis/j1_v4.py`. Arm masses: CAD v1.0 × 1.15 + the NEMA 17 pancake Z (D46). Geometry in "
       "`GEO`; revised after the independent reviews `REVIEW_2026-11-25_v11.md` (Z1–Z20), `_v41.md` (P1–P15) and "
       "the builder review `_v42_builder.md` (B-1…B-24, D56).\n")
    pr("## Concept\n")
    pr(f"- Spindle: **one printed rotor** Z {GEO['rotor_z'][0]:.1f}–{GEO['rotor_z'][1]:.1f}: the 120T pulley "
       f"(GT2-15), the bearing bands Ø{GEO['rotor_band_od']:.0f} and an "
       f"M{GEO['collar_thread'][0]:.0f}×{GEO['collar_thread'][1]:.0f} collar. Core: **any Al tube "
       f"Ø{GEO['tube_od']:.0f} × {GEO['tube_t']:.0f}** (accepted OD {TUBE.od_accept[0]}–{TUBE.od_accept[1]}), Z "
       f"{GEO['tube_z'][0]:.1f}–{GEO['tube_z'][1]:.1f} (**{GEO['tube_z'][1] - GEO['tube_z'][0]:.1f} mm**), glued "
       f"only in the pulley band.")
    pr(f"- Bearings: **2 × {BRG['name']}**, centres Z {z_lo:.1f} / {z_lo + s:.1f} (spacing **{s:.0f} mm**). **Outer "
       f"rings and the lower inner ring glued** (epoxy, bond ribs, no press); **upper inner ring floats** on a "
       f"sanded, greased band.")
    pr(f"- Preload: **{N_SP} coil springs** (d {SP.d} × De {SP.De} × L0 {SP.L0:.0f}, {SP.n} active / {SP.nt} total "
       f"coils) standing in a keyed pusher ring (foot {PUSHER[0]:.0f} + body {PUSHER[1]:.0f} mm, pockets "
       f"{POCKET:.0f} deep) on the upper inner ring, under a keyed, stepped spring plate; the collar nut sits on "
       f"the plate's inner rim inside the spring circle (set flush). Q01 is glued on the tube top **afterwards**, "
       f"{J_GAP:.0f} mm above the nut.")
    pr("- Housing flange screwed to the top plate (3 × M4, brass sleeves). Belt slides on MGN9 rails.\n")

    # ---- 0 fits
    pr("## 0. Fits: nothing depends on the tube's tolerance (review B-1, lesson E11)\n")
    d_lo, d_hi = BRG["d"] + _B.d_tol[0], BRG["d"] + _B.d_tol[1]
    tb, tb_hi = params.cad("bond_25"), params.bond_ribs("bond_25")[0]
    gap_t = (tb - TUBE.od_accept[0]) / 2
    pr(f"- Tube in the rotor pulley band and in Q01: glue bore Ø{tb:.2f}, bond-rib tips at the top of the accepted "
       f"OD window; a {TUBE.od_accept[0]} tube leaves {gap_t:.2f} mm radial glue gap (structural epoxy fills ≤ 1 "
       f"mm). A tube above {TUBE.od_accept[1]} (very rare for 25 mm stock) is sanded at the two bond zones only. "
       f"Order spec: **'Al tube 25 × 2 or 25 × 1.5, any alloy'**, cut to {GEO['tube_z'][1] - GEO['tube_z'][0]:.1f} "
       f"mm (J1) and the J2 length from `j2_v4`; no tolerance asked.")
    f_s = params.FIT["band_6807_sand"]
    band_lo = f_s.cad + params.PRINT["boss_bias"] - params.PRINT["boss_scatter"]      # printed band, low end
    pr(f"- Upper band (floating inner ring): CAD Ø{f_s.cad} prints "
       f"{band_lo:.2f}…{band_lo + 2 * params.PRINT['boss_scatter']:.2f} on the {d_lo:.3f}–{d_hi:.3f} bore: always "
       f"material to sand ({(band_lo - d_hi) * 1000:.0f} µm at least) → "
       f"**{check('sand band', value=band_lo - d_hi, limit=0.0, op='>=', unit='mm', ref='E11/S13')}**. Sanded "
       f"**warm** (band 2 min in ≈ 35 °C tap water, review S9) until the 6807 just slides and does not rock "
       f"({CLEAR_SAND[0] * 1000:.0f}–{CLEAR_SAND[1] * 1000:.0f} µm warm). The PETG band loses "
       f"{35 * (70e-6 - 12e-6) * 1000:.1f} µm/K against the steel bore, so at 20 °C the clearance is "
       f"{CLEAR_UP[0] * 1000:.0f}–{CLEAR_UP[1] * 1000:.0f} µm and the ring never locks below the sanding "
       f"temperature. Try the ring within 20 s of each dip; ≈ 25 min in all (R10). Too loose (sanded through): "
       f"reprint the rotor (5 h printer time, before anything is glued).")
    tips = []
    for nm, D_, sign in (("outer seats (bond_6807_od)", BRG["D"], +1), (
        "lower inner band (bond_6807_id)", BRG["d"], -1)):
        # rib tips designed RIB_CLEAR clear of the ring; printed scatter ±PRINT scatter on diameter
        tips.append((nm, params.PRINT["hole_scatter"] - RIB_CLEAR))           # worst interference on diameter
    interf = max(t for _, t in tips)
    pr(f"- Lower band and both outer seats: **epoxy in bond-rib bores**: rib tips designed {RIB_CLEAR} mm clear of "
       f"the ring on diameter, so the ±{params.PRINT['hole_scatter']} print scatter gives at most {interf:+.2f} mm "
       f"interference (no press force) and ≤ {RIB_OFF:.2f} mm radial off-centre (tilt sec. 4) → "
       f"**{check('rib interference', value=interf, limit=0.0, unit='mm', ref='E20/S13')}**. Outer rings glued "
       f"against the web faces (two cures, S16), the lower inner ring against the pulley hub.")
    pr(f"- **{check('tube gap', value=gap_t, limit=1.0, unit='mm', ref='B-1')}:** tube glue gap ≤ 1 mm at the "
       f"smallest accepted tube.\n")

    # ---- 1 loads and bearings
    pr("## 1. Loads on the bearing pair (B5: every tilting moment listed)\n")
    pr(f"- Gravity moment (arm stretched) **{M_g:.2f} N·m**; arm weight {W_arm:.1f} N (axial, down).")
    pr(f"- Stage-2 belt: planner cap {cycle_v11.J1_CAP_DESIGN} N·m → {F_pull:.0f} N pull, T0 {T0:.0f} N, hub load "
       f"{F_hub:.0f} N (fixed in the base), {a:.1f} mm below the lower bearing.")
    pr(f"- Misuse: 20 N pushed down on the head at 600 mm → {M_mis:.1f} N·m; stall torque about J1 at run current "
       f"{stall:.1f} N·m.\n")
    pr("| Case | Moment | R upper | R lower | Static safety C0/P0 (worst bearing) | PETG seat pressure (projected) |")
    pr("|---|---|---|---|---|---|")
    worst = 0
    for name, M, F in cases:
        R_up = M / s * 1000 + F * a / s
        R_lo = M / s * 1000 + F * (1 + a / s)
        P0 = max(R_up, R_lo)
        worst = max(worst, P0)
        pr(f"| {name} | {M:.2f} N·m | {R_up:.0f} N | {R_lo:.0f} N | **{BRG['C0'] / P0:.1f}** | "
           f"{P0 / (BRG['D'] * BRG['B']):.2f} MPa |")
    p_static = (M_g / s * 1000 + F_hub * (1 + a / s)) / (BRG["D"] * BRG["B"])
    P_mean = M_g / s * 1000 + F_hub * (1 + a / s)
    L10h = (BRG["C"] / P_mean) ** 3 * 1e6 / (60 * 10.0)
    pr(f"\n- Sustained projected seat pressure (gravity + belt) {p_static:.2f} MPa ≤ 5 MPa (B1). L10 at "
       f"{P_mean:.0f} N and 10 rpm mean: **{L10h:.1e} h**.")
    pr(f"- The stationary belt load on the lower outer seat ({F_hub * (1 + a / s):.0f} N, always the same side) is "
       f"carried by the glued ring over its whole circumference: {p_static:.2f} MPa projected → "
       f"**{check('seat pressure', value=p_static, limit=5.0, unit='MPa', ref='B1/P12/B-8')}** (no crush ribs, no "
       f"week-long creep coupon).")
    M_sus = M_g + F_hub * (sum(GEO["plate_z"]) / 2 - z_p) / 1000      # B6: housing flange inserts (review N2)
    F_ins = 2 * M_sus / (3 * 0.038)
    ins = params.INSERT["M4"]
    tau_ins = F_ins / (math.pi * ins.hole * ins.L)
    pr(f"- Housing flange (B6): sustained moment {M_sus:.2f} N·m on 3 × M4 at r 38 → ≤ {F_ins:.0f} N per insert, "
       f"knurl shear {tau_ins:.2f} MPa (≤ 1.8; the brass sleeve stands on the insert, CAD check).")
    pr(f"- **{check('bearings', BRG['C0'] / worst >= 2.0 and p_static <= 5 and tau_ins <= 1.8)}:** static safety ≥ "
       f"2, sustained ≤ 5 MPa, insert ≤ 1.8 MPa.\n")

    # ---- 1b belts and tensioners
    pr("## 1b. Belts and spring tensioners on MGN9 rails (reviews Z6, P1, P2, P7, P11)\n")
    DT = drivetrain.design()
    z1a, z1b, L1b, C1b = DT["J1 stage 1 (motor -> intermediate)"]
    z2a, z2b, L2b, C2b = DT["J1 stage 2 (intermediate -> J1 hub)"]
    T_int = (cycle_v11.J1_CAP_DESIGN + cycle_v11.T_FRIC) / (z2b / z2a) / math.sqrt(cycle_v11.ETA)
    F1 = T_int / (z1b / math.pi / 1000)
    W1 = W_ST1
    t1 = tensioner(F1, z1a, z1b, L1b, C1b, W1, n_springs=1, L_pet=C1b)
    # stage 1 pulls the intermediate block away from J1 (P2)
    pull1 = 2 * t1["T0"] * t1["cos_a"]
    t2_free = tensioner(F_pull, z2a, z2b, L2b, C2b, 15, n_springs=1, L_pet=C2b)
    t2 = tensioner(F_pull, z2a, z2b, L2b, C2b, 15, n_springs=1, L_pet=C2b, F_spring=t2_free["Fs_tot"] - pull1)
    t1_6 = tensioner(F1, z1a, z1b, L1b, C1b, 6)
    tens_rows(pr, [("J1 stage 2 (intermediate → 120T)", F_pull, 15, 1, t2), (
        "J1 stage 1 (motor → 90T)", F1, W1, 1, t1)])
    # setting by spring length (review B-6): each spring weighed once at its target length; feeler fork per belt
    k_ts = t1["sp"]["k"]
    dF = lambda F: set_err(F, k_ts)
    e1 = dF(t1["Fs"]) / t1["Fs"]
    e2 = (dF(t2["Fs"]) + dF(t1["Fs"])) / (t2["Fs"] + pull1)        # collinear: T0_2 = (F_s2 + pull1) / (2 cos)
    u = lambda F: params.TENS_SPRING.k_tol * F + k_ts * TENS_L0_TOL + RAIL_DRAG   # unmeasured catalogue spring
    u1, u2 = u(t1["Fs"]) / t1["Fs"], (u(t2["Fs"]) + u(t1["Fs"])) / (t2["Fs"] + pull1)
    fr1, fr2 = fork_range(t1), fork_range(t2)
    n_steps = max(fr1[1] - fr1[0], fr2[1] - fr2[0]) + 1
    lw_short = min(t_["Lw"] + f_[0] * FORK_STEP for t_, f_ in ((t1, fr1), (t2, fr2)))
    pr(f"\n- **Tension set by spring length (review B-6, m1final K4/K5):** the springs define the force. Each "
       f"tensioner spring is loaded once in the P29 stand by a **hanging dead weight** (a bucket of water weighed "
       f"on the kitchen scale to the target, {t1['Fs'] / G * 1000:.0f} g stage 1, {t2['Fs'] / G * 1000:.0f} g stage "
       f"2); the fork interval read under that weight (step n slips in, n + 1 does not) is the interval set on the "
       f"robot. The hand never presses on the scale, and the same fork measures and sets, so its print error "
       f"cancels. Steps of {FORK_STEP} mm over the spring corners (L0 ±{TENS_L0_TOL}, rate "
       f"±{params.TENS_SPRING.k_tol * 100:.0f} %): stage 1 {fr1[0]:+d}…{fr1[1]:+d}, stage 2 {fr2[0]:+d}…{fr2[1]:+d} "
       f"from nominal, **{n_steps} steps** per fork. Shortest working length {lw_short:.1f} mm vs the block margin "
       f"{t1['sp']['Lmin']:.1f} → "
       f"**{check('fork range', value=lw_short, limit=t1['sp']['Lmin'], op='>=', unit='mm', ref='m1final K4')}**. "
       f"The seats sit at the jack screw **above the plate** (visible with L1 on). Setting error (scale "
       f"±{SCALE_TOL * 100:.0f} %, fork step ±{FORK_STEP / 2} + {FORK_TOL} mm, stand {STAND_DRAG} N, rail drag "
       f"{RAIL_DRAG:.0f} N): stage 1 ±{e1 * 100:.1f} %, stage 2 ±{e2 * 100:.1f} % (with the stage-1 error, "
       f"collinear) → "
       f"**{check('tension setting', value=max(e1, e2), limit=cycle_v11.SET_TOL, unit='-', ref='B-6/C8')}** (T0 "
       f"assumes ±{cycle_v11.SET_TOL * 100:.0f} %). Unweighed catalogue springs would give ±{u1 * 100:.0f} / "
       f"±{u2 * 100:.0f} %: the weighing is required. Pluck stays an optional check (its belt mass per metre is "
       f"unsourced, C8).")
    L.value("fork_steps", n_steps, "-")
    pr(f"\n- **Collinear stages (P2):** motor, intermediate and J1 lie on one line, so the stage-1 belt pulls the "
       f"intermediate block away from J1 with {pull1:.0f} N. The block balance is 2·T0₂·cos α₂ = spring₂ + "
       f"{pull1:.0f} N: **one** stage-2 spring of {t2['Fs']:.0f} N, not {t2_free['Fs_tot']:.0f} N. With both "
       f"springs live the order of setting does not matter for the end state; the manual sets stage 1 first, then "
       f"stage 2, and re-checks stage 1 (each pluck within its window).")
    pr(f"- Stage 1 on a 6 mm belt would run its tight side at {t1_6['tight']:.0f} N against {t1_6['allow']:.0f} N: "
       f"**stage 1 is 9 mm** ({L1b} mm closed loop, 20T and 90T for 9 mm).")
    # rails (P1)
    Fl_blk = t2["F_lat"] - t1["F_lat"]
    pr(f"- **Rails (P1):** the strand-tension difference pushes each slide sideways (F⊥ = F·sin α), reversing with "
       f"every accel/decel change: cage ±{abs(Fl_blk):.1f} N, motor hanger ±{t1['F_lat']:.1f} N. A printed slot "
       f"would turn its clearance into lost motion (≈ 0.4 + 0.2 mm at the tip per 0.1 mm, review P1), so **each "
       f"slide runs on an MGN9C carriage (Z0, zero clearance)** under the plate; the spring stays live (drag ≈ 1 N, "
       f"in FRICTION_ALLOW). Where the slides, pin, 608s and carriages sit, and their moments: `j1deck_v1.py` (E26; "
       f"the typed carriage height Z 66 is gone).")
    pr(f"- **{check('belts', t1['ok'] and t2['ok'])}:** tight side at +10 % setting ≤ allowable (SDP 2M GT2), "
       f"springs below block and 0.5 Rm.\n")

    # ---- 2 preload
    pr("## 2. Spring preload: the full stack at its corners (reviews Z3/Z4, P3, P8; B10, B16)\n")
    terms = stack_terms()
    st = coil_stack(terms, N_SP)
    sp = st["spring"]
    pr(f"- Spring (EN 13906-1): rate **{sp['k']:.2f} N/mm** each (±{SP.k_tol * 100:.0f} %), {N_SP} in parallel = "
       f"{N_SP * sp['k']:.1f} N/mm; block length {sp['Lc']:.1f} mm, minimum working length {sp['Lmin']:.1f} mm.")
    pr("\n| Term in the working length | sign | nominal | range |")
    pr("|---|---|---|---|")
    for nm, sg, nom, lo, hi in terms:
        pr(f"| {nm} | {'+' if sg > 0 else '−'} | {nom:.2f} | {lo:.2f} … {hi:.2f} |")
    pr(f"\n- Working length nominal **{st['W']:.2f} mm** (worst {st['W_lo']:.2f} … {st['W_hi']:.2f}); spring L0 "
       f"{SP.L0} ± {SP.L0_tol}.")
    pr(f"- Preload: nominal **{st['F_nom']:.0f} N**; worst corners (heights, L0, rate ±{SP.k_tol * 100:.0f} %, "
       f"−{SETTLE} settling) **{st['F_min']:.0f}–{st['F_max']:.0f} N**; Monte Carlo (one spring batch) 2.3–97.7 %: "
       f"{st['F_mc'][0]:.0f}–{st['F_mc'][2]:.0f} N, mean {st['F_mc'][1]:.0f} N.")
    R_up_sus = M_g / s * 1000 + F_hub * a / s
    fr = MU_RING * R_up_sus
    F_net_min = st["F_min"] - fr - W_arm - 20.0
    st_sub = coil_stack(terms, N_SP, sp=SP_SUB, ground=False)
    F_net_sub = st_sub["F_min"] - fr - W_arm - 20.0
    pr(f"- **Friction of the floating upper inner ring (P3):** sustained radial load {R_up_sus:.0f} N × μ {MU_RING} "
       f"(greased; dry 0.3) = {fr:.0f} N; the ring sticks after each thermal or settling change, so the bearing "
       f"preload sits anywhere in F ± {fr:.0f} N.")
    pr(f"- Lower bearing at the worst corner: F_min − friction − arm weight ({W_arm:.0f} N) − 20 N push = "
       f"**{F_net_min:.0f} N**. (Dry ring: {st['F_min'] - 0.25 * R_up_sus - W_arm - 20:.0f} N; this is why the seat "
       f"band is greased in the manual.)")
    pr(f"- Spring stress at the highest corner {st['tau']:.0f} MPa ≤ {sp['tau_allow']:.0f} MPa (0.5 Rm, no set); "
       f"shortest working length {st['W_lo']:.1f} ≥ {sp['Lmin']:.1f} mm (no block).")
    pr(f"- **Substitute spring (review B-7):** marketplace stainless 1.4310 (G {SP_SUB.G / 1000:.0f} GPa, Rm "
       f"{SP_SUB.Rm:.0f}), unground, L0 ±{SP_SUB.L0_tol:.0f}: preload {st_sub['F_min']:.0f}–{st_sub['F_max']:.0f} "
       f"N, left at the worst corner **{F_net_sub:.0f} N**, τ {st_sub['tau']:.0f} / "
       f"{st_sub['spring']['tau_allow']:.0f} MPa → "
       f"**{check('preload substitute', st_sub['ok_block'] and st_sub['ok_tau'], value=F_net_sub, limit=20.0,
                  op='>=', unit='N', ref='B-7/B10')}**. "
       f"Unground ends: block length (n_t + 1.5) d, +{2 * END_EMBED} mm end embedding in the settling (S14); they "
       f"sit in Ø7.2 × 1 counterbores.")
    F_acc = acceptance_j1()
    F_good = sp["k"] * (1 - SP.k_tol) * (SP.L0 - SP.L0_tol - W_NOM)
    # nominal spring, scale and stop both reading low
    F_nom_read = sp["k"] * (SP.L0 - W_NOM) * (1 - SCALE_TOL) - sp["k"] * LSTOP_TOL
    k_thin = SP.d - 0.05
    k_r = (k_thin / SP.d) ** 4 * ((SP.De - SP.d) / (SP.De - k_thin)) ** 3 - 1
    pr(f"- **Spring acceptance by force (review S2):** calipers cannot see a 0.05 mm thinner wire ({k_r * 100:+.0f} "
       f"% rate). Weigh **2 springs of the batch** pressed to {W_NOM:.1f} mm in the printed length stop: each must "
       f"read **≥ {F_acc / G * 1000:.0f} g** (scale −{SCALE_TOL * 100:.0f} %, length stop ±{LSTOP_TOL}, batch "
       f"scatter −{BATCH_VAR * 100:.0f} %, stiff-spring loss to the worst corner included); that keeps ≥ 20 N left "
       f"at the worst corner for any spring that passes. A nominal design spring read low by scale and stop shows "
       f"{F_nom_read / G * 1000:.0f} g → "
       f"**{check('spring acceptance', value=F_nom_read, limit=F_acc, op='>=', unit='N', ref='S2/R4')}**; a spring "
       f"at its weak catalogue corner ({F_good / G * 1000:.0f} g true) can be rejected: that costs a return, never "
       f"a joint.")
    gap_q = Q_GAP - (st["W"] - st["W_lo"])
    eng = NUT_H - (W_PRE + CLIP_TOL - st["W_lo"])                 # first thread contact at the worst corner (R3)
    F_pre = N_SP * sp["k"] * (1 + SP.k_tol) * (SP.L0 + SP.L0_tol - (W_PRE - CLIP_TOL))
    clip_h = Q_GAP + W_PRE - W_NOM
    plate_top = GEO["spring_plate"][1] + (W_PRE - W_NOM)
    nut_bot = GEO["pusher_body"][1] - SLOT_ROOF - SQNUT[1]
    L_need = plate_top - nut_bot + 1.0                               # 1 mm (2 threads) through the square nut
    L_scr = min(l for l in SCREW_LENGTHS if l >= L_need)
    tip = plate_top - L_scr - GEO["housing_z"][1]                    # screw tip above the housing top
    v_tip = check('cassette screw tip', value=tip, limit=0.5, op='>=', unit='mm', ref='R2')
    v_start = check('nut start', value=eng / GEO['collar_thread'][1], limit=1.0, op='>=', unit='turns', ref='S1/R3')
    pr(f"- **Spring cassette (S1, R2):** on the bench, before any glue: 3 temporary **M3 × {L_scr}** screws through "
       f"the plate into M3 square nuts (DIN 562, captive in side slots of the pusher body, between the spring "
       f"pockets) pull pusher + springs + plate down onto 3 printed split clips {clip_h:.1f} mm tall (W = "
       f"{W_PRE:.1f} mm, {F_pre:.0f} N max, {F_pre / 3:.0f} N per screw). Screw tip {tip:.1f} mm above the housing "
       f"top → **{v_tip}**. The cassette drops over the collar; the nut starts with ≥ {eng:.1f} mm = "
       f"{eng / GEO['collar_thread'][1]:.2f} turns engaged at the worst corner → **{v_start}**. Turn the nut on "
       f"**until it touches the plate**, then loosen the 3 screws **half a turn each in turn** until slack (the "
       f"springs now bear on the nut), take them and the clips out, and only then turn the nut the last ≈ ¼ turn to "
       f"flush: the {Q_GAP + W_PRE - W_NOM:.1f} mm clips would block that last {W_PRE - W_NOM:.1f} mm (review "
       f"m1final K3).")
    a_nut = SQNUT[0] ** 2 - math.pi / 4 * 3.4 ** 2
    # worst: the last screw still tight carries all of it
    p_nut = F_pre / a_nut
    pr(f"- Square nut on PETG: {F_pre / 3 / a_nut:.1f} MPa per screw, {p_nut:.1f} MPa if one screw briefly carries "
       f"all (minutes, short-term class) → "
       f"**{check('cassette nuts', value=p_nut, limit=20.0, unit='MPa', ref='B1/R2')}**; slot walls {SLOT_ROOF:.1f} "
       f"mm above, {nut_bot - GEO['pusher_body'][0]:.1f} mm below (≥ 1, E2).")
    r_p, r_in, r_out = GEO["spring_pocket_d"] / 2, GEO["pusher_r"][0], GEO["pusher_r"][1]
    w_slot = params.cad("nut_slot_m3")
    gap_t = 2 * GEO["spring_r"] * math.sin(math.pi / N_SP) - 2 * r_p      # chord between neighbouring pockets
    walls = dict(inner=GEO["spring_r"] - r_p - r_in, outer=r_out - GEO["spring_r"] - r_p,
                 slot_side=(gap_t - w_slot) / 2)
    pr(f"- Pusher and plate walls beside the {N_SP} Ø{2 * r_p:.1f} pockets at r {GEO['spring_r']:.1f} (ring r "
       f"{r_in}–{r_out}): inner {walls['inner']:.1f}, outer {walls['outer']:.1f}, beside the {w_slot:.1f} mm "
       f"square-nut slots {walls['slot_side']:.2f} mm → "
       f"**{check('pusher walls', value=min(walls.values()), limit=WALL_MIN, op='>=', unit='mm', ref='E2')}**.")
    pr(f"- Pusher ↔ spring plate: nominal {Q_GAP} mm, at the shortest working length **{gap_q:.2f} mm** → "
       f"**{check('plate gap', value=gap_q, limit=0.3, op='>=', unit='mm', ref='P9')}** (if it closed, the preload "
       f"would become rigid).")
    gap_h = PUSHER[0] - (0.15 + PRINT_H + BRG["play"][1])
    pr(f"- Pusher body ↔ housing top (rotating ↔ stationary, P9): foot {PUSHER[0]} mm − foot ±0.15 − housing top "
       f"±{PRINT_H} − ring face offset {BRG['play'][1]} = **{gap_h:.2f} mm** worst → "
       f"**{check('pusher gap', value=gap_h, limit=1.5, op='>=', unit='mm', ref='P9/Z13')}**.")
    ev = ring_eversion(st["F_max"], GEO["spring_r"], sum(GEO["foot_r"]) / 2, GEO["pusher_r"][0], GEO["pusher_r"][1],
                       PUSHER[1])
    ev_nom = ring_eversion(st["F_nom"], GEO["spring_r"], sum(GEO["foot_r"]) / 2, GEO["pusher_r"][0],
                           GEO["pusher_r"][1], PUSHER[1])
    pr(f"- **Pusher ring (P5):** springs {ev['e']:.1f} mm outside the foot; body {PUSHER[1]:.0f} mm → ring eversion "
       f"{ev_nom['sigma']:.1f} MPa nominal, {ev['sigma']:.1f} MPa at the highest corner, dishing {ev['phi']:.2f}° → "
       f"**{check('pusher ring', ev_nom['sigma'] <= 5.0 and ev['sigma'] <= 6.0)}** (B1: ≤ 5 sustained).")
    ring_p = st["F_max"] / (math.pi * (GEO["foot_r"][1] ** 2 - GEO["foot_r"][0] ** 2))
    end_p = (st["F_max"] / N_SP) / (0.75 * math.pi * (SP.De - SP.d) * 0.6 * SP.d)
    pr(f"- Pusher foot on the inner ring only (r {GEO['foot_r'][0]}–{GEO['foot_r'][1]}): {ring_p:.2f} MPa. Ground "
       f"spring end (≈ ¾ turn × 0.6 d bearing) on PETG: {end_p:.1f} MPa (B4).")
    L_petg = sum(sg * nom for nm, sg, nom, lo, hi in stack_terms() if "(printed)" in nm)
    L_steel = sum(sg * nom for nm, sg, nom, lo, hi in stack_terms() if "6807" in nm)
    th_mm = abs(L_petg * 70e-6 + L_steel * 12e-6) * 15
    pr(f"- Settling sensitivity: {SETTLE} mm costs {N_SP * sp['k'] * SETTLE:.0f} N: **no re-set**. Thermal (loop: "
       f"PETG rotor vs PETG web + small parts, net {L_petg:+.0f} mm PETG {L_steel:+.0f} mm steel; the tube is not "
       f"in it, ±15 K): {th_mm * 1000:.0f} µm → {N_SP * sp['k'] * th_mm:.1f} N.")
    r_t = GEO["collar_thread"][0] / 2 - 0.65 * GEO["collar_thread"][1] / 2
    lead, flank = GEO["collar_thread"][1] / 1000 / (2 * math.pi), MU_THREAD * r_t / 1000 / math.cos(math.radians(30))
    T_nut = st["F_max"] * (lead + flank) + MU_THREAD * st["F_max"] * 0.023
    pr(f"- **Nut (M{GEO['collar_thread'][0]:.0f}×{GEO['collar_thread'][1]:.0f}, greased):** "
       f"{(W_PRE - W_NOM) / GEO['collar_thread'][1]:.1f} turn under load (from the cassette), at most {T_nut:.1f} "
       f"N·m at the end (thread + face on the keyed plate, μ {MU_THREAD}): by hand on the knurled nut or with the "
       f"printed spanner (100 mm, ≤ {T_nut / 0.1:.0f} N) → "
       f"**{check('nut torque', value=T_nut, limit=4.0, unit='N*m', ref='B-4')}**. The plate and pusher are keyed "
       f"to collar flats, so the springs are not dragged round; the nut carries no torque in service. Set flush "
       f"with the collar top: the position, not the torque, sets the preload. A paint-pen witness mark across nut "
       f"and collar is checked at the J1 test (N2).")
    r_rim = GEO["plate_step_r"]                                      # rim root = plate bore step (S7)
    e_rim = r_rim - (GEO["collar_thread"][0] / 2 + GEO["nut_od"] / 2) / 2   # nut face centroid inside the root
    sig_rim = lambda F: 6 * (F / (2 * math.pi * r_rim) * e_rim) / RIM_T ** 2
    d_root, d2 = (GEO["collar_thread"][0] - 1.08 * GEO["collar_thread"][1], GEO["collar_thread"][0] - 0.65
                  * GEO["collar_thread"][1])
    tau_th = st["F_max"] / (math.pi * d_root * NUT_H * 0.75)
    # key flats +20 %
    p_fl = st["F_max"] / (math.pi * d2 * 0.54 * GEO["collar_thread"][1] * (NUT_H / GEO["collar_thread"][1])) * 1.2
    pr(f"- **Printed parts in the loop (B20, S7):** plate rim {RIM_T} mm, nut load {e_rim} mm outside its root at r "
       f"{r_rim:.0f}: {sig_rim(st['F_nom']):.1f} MPa nominal, {sig_rim(st['F_max']):.1f} at the highest corner → "
       f"**{check('plate rim', sig_rim(st['F_max']) <= 6.0, value=sig_rim(st['F_nom']), limit=5.0, unit='MPa',
                  ref='B1/B20/S7')}**; "
       f"M{GEO['collar_thread'][0]:.0f} thread over {NUT_H:.0f} mm: shear {tau_th:.1f} MPa, flank {p_fl:.1f} MPa → "
       f"**{check('thread', value=max(tau_th, p_fl), limit=5.0, unit='MPa', ref='B1/S7')}**.")
    ok_pre = F_net_min >= 20.0 and st["ok_block"] and st["ok_tau"]
    v_pre = check('preload', st['ok_block'] and st['ok_tau'], value=F_net_min, limit=20.0, op='>=', unit='N',
                  ref='B18/P3')
    pr(f"- **{v_pre}:** ≥ 20 N left at the worst corner with ring friction under the worst load, no block, no set.\n")

    # ---- 3 bonds
    pr("## 3. Bonded joints and the tube\n")
    L_p = GEO["tube_bond"][1] - GEO["tube_bond"][0]
    L_h = GEO["hub_socket_z"][1] - GEO["hub_socket_z"][0]
    r = GEO["tube_od"] / 2
    T_p = TAU_BOND * math.pi * GEO["tube_od"] * L_p * r / 1000
    T_h = TAU_BOND * math.pi * GEO["tube_od"] * L_h * r / 1000
    p_edge_g = 6 * M_g * 1000 / (GEO["tube_od"] * L_h ** 2)
    p_edge_m = 6 * (M_g + M_mis) * 1000 / (GEO["tube_od"] * L_h ** 2)
    sig = (M_g + M_mis) * 1000 / tube_props(GEO["tube_od"], TUBE_T_MIN)["W"]   # thinnest accepted wall (R7)
    pr(f"| Joint | Bond length | Torque capacity at {TAU_BOND} MPa | vs stall {stall:.1f} N·m (A1: ≥ 3×) |")
    pr("|---|---|---|---|")
    pr(f"| tube in the rotor pulley band | {L_p:.0f} mm | {T_p:.0f} N·m | **{T_p / stall:.1f}×** |")
    pr(f"| Q01 (L1 hub) on the tube top | {L_h:.0f} mm | {T_h:.0f} N·m | **{T_h / stall:.1f}×** |")
    pr(f"\n- Q01 socket edge pressure from the arm moment: {p_edge_g:.1f} MPa sustained (≤ 5, B1), {p_edge_m:.1f} "
       f"MPa in misuse.")
    pr("- Neither bond carries the preload: the springs, pusher, plate and nut close their loop on the rotor (sec. 2).")
    pr(f"- Tube (thinnest accepted wall {TUBE_T_MIN} mm): {sig:.1f} MPa in misuse bending → "
       f"**{check('tube stress', value=sig, limit=150.0 / 3, unit='MPa', ref='R7, 6060-T6 yield ≈ 150 / 3')}**. It "
       f"is glued only in the pulley band (Z {GEO['tube_bond'][0]}–{GEO['tube_bond'][1]}); above, it floats in the "
       f"rotor bore, so Al/PETG expansion over the rotor ({(70e-6 - 23e-6) * 90 * 15 * 1000:.0f} µm per 15 K over "
       f"90 mm) loads no glue line.")
    W_r = math.pi / 32 * (GEO["rotor_mid_od"] ** 4 - params.cad("bond_25") ** 4) / GEO["rotor_mid_od"]
    M_r = M_g * 1000 + F_hub * a                                  # N*mm: gravity + belt overhang moment (S12c)
    pr(f"- Rotor between the bearings (the arm moment goes tube → pulley band → rotor, plus the belt overhang): W "
       f"{W_r:.0f} mm³ → {M_r / W_r:.1f} MPa sustained, {(M_r + M_mis * 1000) / W_r:.1f} MPa in misuse (B1: ≤ 5 "
       f"sustained).")
    pr(f"- **No cure clamp (B-5):** Q01 is glued on the tube top resting on 3 printed jig pads (one printed ring "
       f"cut in three, {J_GAP:.0f} mm) **on the spring plate roof** (held against the nut by the preload; no pull "
       f"tabs, the pads stay in: D56, review j1cad2 H10), and on the index jig (J1 stop angle, Z8); gravity holds "
       f"it. The socket is blind {SOCKET_RELIEF} mm deeper than the tube top, so the tube never bottoms and the "
       f"pads set the height (E12, S11). Epoxy as a thin film on the upper 15 mm of the tube; glue trap groove + "
       f"drip lip at the socket mouth, and a ring of tape closes the tube/collar gap at the collar top during the "
       f"cure: a drip lands on the nut (rotor), never on a stationary part (B-3).")
    pr("- **Order (B-2, S16, review m1final K1/K3):** (0) screw the housing into the top plate first: the rotor's "
       "120T (Ø82) cannot pass the plate opening, so the plate is the holder from here on; (1) sand the upper band "
       "warm with the upper 6807 in hand; build the spring cassette; (2) degrease rings and bores; (3) evening 1: "
       "glue the tube into the rotor and the **upper** outer ring into the housing, plate upright (gravity and a "
       "finger press it on the web); evening 2: the **lower** outer ring with the plate upside down on blocks; (4) "
       "grease the upper ring's bore; loop the 310 belt on the 120T; (5) rotor hub-down on the table, epoxy on its "
       "lower band, plate + housing lowered over it onto three printed legs 1 mm shorter than the rotor, so the "
       "plate's weight seats the lower inner ring on the hub (the clean upper band passes the lower ring first; the "
       "glued band enters it only in the last 7 mm); (6) cassette over the collar, nut on to contact, cassette "
       "screws and clips out, nut ¼ turn to flush, within the pot life; (7) test J1 (belts, homing, stops) the next "
       "evening; (8) Q01 on the jig pads.")
    pr("- **Glue paths (E19, S5):** every glued band and bore has a 1 × 1 mm glue-relief groove at its face corner; "
       "epoxy goes only on the **entry half** of a band or bore, never near a face; a **non-sag (paste) epoxy**; "
       "after each joint, look at both seals and wipe them with isopropanol before the cure. A glued seal ruins the "
       "bearing and, with glued rings, the part.")
    p_sus = max(M_r / W_r, p_edge_g)
    ok_bond = min(T_p, T_h) / stall >= 3 and p_sus <= 5
    pr(f"- **{check('bonds', ok_bond)}:** bonds ≥ 3× stall, sustained pressures ≤ 5 MPa.\n")

    # ---- 4 stiffness / accuracy
    pr("## 4. Tilt of the J1 axis and what it does at the cup (reviews Z9, P4)\n")
    tt = tilt_terms()
    th_g, th_c, th_q, th_l = tt["elastic"], tt["clear"], tt["q01"], tt["lo_ring"]
    pr(f"- Elastic under gravity (S12b): bearings {tt['el']['bearings'] * 1000:.2f} + PETG rotor between them "
       f"{tt['el']['rotor'] * 1000:.2f} + tube cantilever to Q01 {tt['el']['tube'] * 1000:.2f} = "
       f"**{th_g * 1000:.2f} mrad**.")
    pr(f"- Upper inner ring (point load) in ≤ {CLEAR_UP[1] * 1000:.0f} µm at 20 °C: it sits on one side (c/2) and "
       f"the load direction swings ±{SWING:.0f}° with pose (P4), so the tilt is c/(2s)·(1 + sin {SWING:.0f}°) = "
       f"{POINT_K:.2f} c/s → **{th_c * 1000:.1f} mrad**.")
    pr(f"- Lower inner ring on bond ribs (≤ {RIB_OFF:.2f} mm radial off-centre: design clearance + print scatter, "
       f"R1): **{th_l * 1000:.1f} mrad** (rotor frame). Both outer rings on ribs tilt the J1 axis against the table "
       f"by ≤ **{tt['outer'] * 1000:.1f} mrad** (base frame).")
    pr(f"- Q01 squared on the plate roof by the jig pads (pads ±{PAD_TOL}, roof run-out {FACE_RUNOUT} over "
       f"Ø{PAD_D:.0f}): ≤ **{th_q * 1000:.1f} mrad** between L1 and J1; the tube's own tilt in its glue gap does "
       f"not enter (Q01 references the rotor, not the tube).")
    th_tot = th_g + th_c + th_q + th_l
    pr(f"- Sum (rotor frame) {th_tot * 1000:.1f} mrad, + {tt['outer'] * 1000:.1f} mrad against the table → cup "
       f"height ±{(th_tot + tt['outer']) * R_REACH:.1f} mm over the workspace before the height map is learned. It "
       f"is constant per pose, so the learned per-point height map absorbs it (j2_v4 §6 derives the limits).")
    pr("- **No levelling, no tram arm, no dial gauge.** Constant offsets are calibrated in software (D47 B-4).\n")

    # ---- 5 stall, stops and homing
    pr("## 5. Stall, hard stops and homing (reviews Z10d, P12)\n")
    F_stall = stall / cycle_v11.R120
    pr(f"- Motor stall at run current gives {stall:.1f} N·m at J1 → {F_stall:.0f} N effective on the GT2-15 "
       f"(allowable tight side {cycle_v11.belt_allow(cycle_v11.BELT_J1):.0f} N): the slack side goes slack and "
       f"**teeth can jump** in a collision. Fault mode, not a design load: StallGuard collision detection stops the "
       f"move, then the arm re-homes.")
    pad = params.PAD
    r_st = params.J1["r_stop"]
    free = pad.t - pad.recess
    pk = pad_k(pad.w, pad.h, free, pad.shore)
    F_p = stall / (r_st / 1000)
    d_p = F_p / pk["k"]
    th_p = math.degrees(d_p / r_st)
    pr(f"- J1 stops ({params.J1['stop_deg'][0]:.0f}° / {params.J1['stop_deg'][1]:.0f}°): {pad.w} × {pad.h} × "
       f"{pad.t:.0f} mm Shore {pad.shore:.0f} pads ({free:.0f} mm free) at r {r_st:.0f}: E {pk['E']:.1f} MPa, S "
       f"{pk['S']:.2f}, k ≈ {pk['k']:.0f} N/mm (one face pressed, ×0.7). Static stall at run current: {F_p:.0f} N, "
       f"{d_p:.1f} mm ({d_p / free * 100:.0f} % of the free length), overtravel **{th_p:.1f}°**.")
    ok_stop = d_p < free * 0.6 and 23.0 <= pk["k"] <= 36.0
    pr(f"- **{check('J1 stop', ok_stop)}:** the dog never reaches the block (≤ 60 % strain, a fault case); k inside "
       f"the 23–36 N/mm range for which `j1_v3` §7 checked the full-speed and hand-swing impacts. **CAD "
       f"requirement:** the arm sweeps clear of the base, clamps and tray to J1 = "
       f"{params.J1['stop_deg'][0] - th_p:.0f}° / {params.J1['stop_deg'][1] + th_p:.0f}° (E9). The impact energy "
       f"check stays as in `j1_v3` §7 (same pads).")
    I_home = 0.3
    F_home = stall * I_home / cycle_v11.R120
    ok_home = T0 * (1 + cycle_v11.SET_TOL) + F_home / 2 <= cycle_v11.belt_allow(cycle_v11.BELT_J1)
    pr(f"- **Homing (firmware requirement, P6):** approach the J1 switch at {I_home * 100:.0f} % current and ≤ "
       f"20°/s; the switch only selects the motor's **electrical index** (TMC2209 MSCNT = 0, every 4 full steps = "
       f"0.4° at J1); the home position is that index. A stall on a pad pulls ≤ {F_home:.0f} N (tight side "
       f"{T0 * (1 + cycle_v11.SET_TOL) + F_home / 2:.0f} N) → "
       f"**{check('homing current', value=T0 * (1 + cycle_v11.SET_TOL) + F_home / 2,
                  limit=cycle_v11.belt_allow(cycle_v11.BELT_J1), unit='N', ref='P11')}**. "
       "**Endstop phase in firmware (review B-12):** the first 10 homings record MSCNT at the switch trigger; the "
       "firmware picks the electrical index farthest from that scatter and stores it; the builder only reads 'phase "
       "OK'. No switch moving, and no deliberate stall at run current (review B-13: it would only confirm that "
       "teeth jump).\n")

    # ---- 6 what it removes
    pr("## 6. What it removes (v3.3 → v4.2)\n")
    m_tube = tp["A"] * (GEO["tube_z"][1] - GEO["tube_z"][0]) * 2.7e-6
    rows = [("Bought precision parts", "2 × 51108, 6808, 54 disc springs, 9 M6 set screws + inserts, Ø4 dowels",
             f"2 × 6807, {N_SP} coil springs, a commodity Al tube 25 × 2, 2 MGN9 rails"),
            ("Fitting / adjustment", "lapped preload face, sanded journal band, 2-pass pocket setting, 48 h re-set, "
                                     "3-point levelling + tram arm + dial gauge",
             "sand one printed band until the upper ring slides; belts set by spring length"),
            ("Printed tools/jigs", "P11 tram arm, P12 press/lapping disc, P15 gauge clamp",
             "Q01 index jig (J1 angle, Z8), 3 jig pads, nut spanner, spring length-stop cup, feeler forks"),
            ("Interface L1 ↔ J1", "6 × M4 + 3 dowels, blocked by Q01 (review Y1)", "bonded socket, no fasteners")]
    pr(f"- Rotor: printed rotor + tube {m_tube * 1000:.0f} g + 2 inner rings.\n")
    pr("| | v3.3 | v4.2 |")
    pr("|---|---|---|")
    for a_, b_, c_ in rows:
        pr(f"| {a_} | {b_} | {c_} |")
    pr("\n- Trade-off: L1 is **permanently bonded** to J1. A broken Q01 is cut off the tube and reprinted (the tube "
       "and bearings are reused).\n")

    record_values(L, locals())
    pr(f"## Verdict\n\n**{L.verdict()}**\n")
    pr("## Assumptions\n")
    for a_ in (f"Bearing data SKF 61807: C {BRG['C'] / 1000} kN, C0 {BRG['C0'] / 1000} kN; axial play taken up "
               f"0–{BRG['play'][1]} mm per bearing",
               f"Radial stiffness of a preloaded 6807 {K_BRG_R / 1000:.0f} N/µm; printed knock-down {KNOCK}",
               f"Epoxy design shear {TAU_BOND} MPa on sanded aluminium and PETG; ring friction μ {MU_RING} greased; "
               f"thread μ {MU_THREAD}",
               f"Spring rate from EN 13906-1 (G {SP.G / 1000:.1f} GPa), tolerance ±{SP.k_tol * 100:.0f} %, L0 "
               f"±{SP.L0_tol}; music wire Rm {SP.Rm:.0f} MPa",
               f"Printed functional heights ±{PRINT_H}, small printed parts ±0.15, nut flush ±{FLUSH_NUT}; "
               f"floating-ring clearance {CLEAR_UP[0]:.3f}–{CLEAR_UP[1]:.3f} mm at 20 °C after warm sanding "
               f"(functional acceptance)",
               f"Rail ratings {RAIL.source}, × {RAIL.knock} for clones; rubber Gent E, φ 0.6",
               "Arm masses CAD v1.0 × 1.15 plus the Z motor; belt pull from the cycle_v11 planner cap (D54)"):
        pr(f"- {a_}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    return L.write(os.path.splitext(OUT)[0] + ".json")


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
