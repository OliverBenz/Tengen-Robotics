"""v1.1 cycle-time model (D48: target <= 2 s per stone mean; D51/D53 belt caps).

Answers three questions with numbers instead of typed leg times (review Y4, lesson D4):
  1. How fast can the arm move tray -> board point -> tray with the motors on hand (NEMA 17 0.42 N*m, 38 mm)?
     Full 2-link inverse dynamics (inertia, coupling, Coriolis/centrifugal), a jerk-limited modified-trapezoid
     profile, and each motor's torque-speed curve from its datasheet R, L, K at 12 V and 24 V.
  2. Which Z drive replaces the 28BYJ-48? Z only needs short dips when it moves during the XY legs, so the real
     cost of a Z motor is its mass at the arm tip, which slows every XY leg. Each option is run through (1).
  3. What does that load do to the stage-2 belts (GT2 allowable tension from params.GT2_BELT, sourced)?

Inputs: hardware/integration_v1/mass_props.json (CAD v1.0) via arm_v1.cad_lists, plus a +15 % mass/inertia allowance on
the arm (review Y9/Y10). Writes analysis/results/cycle_v11.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arm_v1  # noqa: E402

OUT = os.path.join(HERE, "results", "cycle_v11.md")
L1 = L2 = 0.300
G = 9.81

# ------------------------------------------------------------------ sourced motor data
# R, L per phase; T_h holding torque at rated current; J rotor inertia.  K = T_h / (sqrt2 * I_rated) [N*m/A peak]
MOTORS = {
    # reference motors: StepperOnline 17HS15-1504S / 17HE15-1504S class, 42 N*cm, 1.5 A, 2.0-2.3 ohm, 3.9-4.4 mH
    "NEMA17-38": dict(T_h=0.42, I_r=1.5, R=2.3, L=4.4e-3, J=54e-7, m=0.280),
    # pancake NEMA 17, 17HS08-1004S: 13 N*cm, 1.0 A, 3.5 ohm, 4.5 mH, 140 g (vendor listings)
    "NEMA17-20 pancake": dict(T_h=0.13, I_r=1.0, R=3.5, L=4.5e-3, J=8e-7, m=0.140),
    # round NEMA 14, 14HR08-0654S: 8 N*cm, 0.65 A, 6.0 mH, 100-130 g (vendor listings), 7 ohm (4.6 V / 0.65 A)
    "NEMA14-36 round": dict(T_h=0.08, I_r=0.65, R=7.1, L=6.0e-3, J=5e-7, m=0.130),
}
PULLOUT = 0.85        # dynamic (pull-out) torque / holding torque at low speed, microstepping
SF = 1.5              # open-loop stepper: required torque <= available / 1.5 at every instant
V_EFF = 0.90          # bridge + wiring drop: fraction of the supply that reaches the winding
I_RUN = 1.2           # A rms per phase for J1/J2 on a TMC2209 (thermal limit without a big heatsink)


def torque_avail(mot, w, V, I_set):
    """Torque [N*m] at mechanical speed w [rad/s]: phasor model |I(R + j w_e L) + E| <= V, E = K w (in phase with I)."""
    K = mot["T_h"] / (math.sqrt(2) * mot["I_r"])
    Ipk = math.sqrt(2) * I_set
    we = 50 * w                       # 50 pole pairs (1.8 deg)
    Vp = V * V_EFF
    E = K * w
    if E >= Vp:
        return 0.0
    a = mot["R"] ** 2 + (we * mot["L"]) ** 2
    b = 2 * mot["R"] * E
    c = E * E - Vp * Vp
    I = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    return PULLOUT * K * min(Ipk, I)


# ------------------------------------------------------------------ arm
def arm(c, head_dm=0.0, head_x=0.290, allow=1.15):
    """Mass terms with an allowance; head_dm = Z-drive mass change at head_x from J2 (vs the 28BYJ in the CAD)."""
    m2 = c["mL2"] * allow + head_dm
    mx2 = c["mL2"] * allow * c["xL2"] + head_dm * head_x
    I2 = c["IL2"] * allow + head_dm * head_x ** 2
    I1 = (c["IL1"] + c["m_rot"] * 0.035 ** 2 / 2) * allow + 3e-4      # + J1 intermediate pulleys reflected
    return dict(m2=m2, hc=L1 * mx2, I2=I2 + 1e-4, I1=I1)


N1, N2 = 18.0, 12.0
ETA = 0.85            # two belt stages
T_FRIC = 0.15         # N*m per joint: bearings + seals (0.10) + cable/hose (0.05)


def ik(x, y):
    c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    t2 = math.acos(max(-1.0, min(1.0, c2)))
    t1 = math.atan2(y, x) - math.atan2(L2 * math.sin(t2), L1 + L2 * math.cos(t2))
    return t1, t2


# modified-trapezoid acceleration shape on tau in [0,1] (jerk-limited, the cam-design standard)
def _mt_shape(n=400):
    acc = []
    for i in range(n):
        t = (i + 0.5) / n
        u = t if t < 0.5 else 1 - t
        sgn = 1 if t < 0.5 else -1
        if u < 0.125:
            a = math.sin(math.pi * u / 0.25)
        elif u < 0.375:
            a = 1.0
        else:
            a = math.cos(math.pi * (u - 0.375) / 0.25)
        acc.append(sgn * max(0.0, a))
    v, s, vs, ss = 0.0, 0.0, [], []
    for a in acc:
        v += a / n
        vs.append(v)
    for vv in vs:
        s += vv / n
        ss.append(s)
    k = 1 / ss[-1]
    return [a * k for a in acc], [vv * k for vv in vs], [x * k for x in ss]


MT_A, MT_V, MT_S = _mt_shape()
STRIDE = 8


TAU1_CAP = None      # optional J1 joint-torque cap (belt protection), N*m
TAU2_CAP = None      # optional J2 joint-torque cap (belt protection, module 2 v4), N*m
sys.path.insert(0, os.path.join(HERE, "..", "hardware", "lib"))
import params  # noqa: E402
import verify  # noqa: E402
# N: slack side >= 5 N (C2) + MGN9 carriage drag of the spring tensioner (review Z6/P1)
SLACK_MIN, FRICTION_ALLOW = 5.0, 2.0
SET_TOL = 0.10        # pluck setting accuracy on T (vendor belt mass, span, app; review P11): aim T0 so both ends pass
# N*m: J1 stage 2 GT2-15 on the 120T: tight side at +10 % setting <= 66 N (SDP 2M GT2, params.GT2_BELT; review P11)
J1_CAP_DESIGN = 1.8
J2_CAP_DESIGN = 0.72  # N*m: J2 stage 2 on the 100T: tight side at +10 % setting within the belt allowance
BELT_J1 = 15          # mm: J1 stage 2 GT2 width (D51)
BELT_J2 = 10          # mm: J2 stage 2 closed GT2 loop width (900 x 10 mm is the commonly stocked loop, review m2pre L2)
R120 = 120 * 2 / (2 * 3.141592653589793) / 1000
R100 = 100 * 2 / (2 * 3.141592653589793) / 1000


def belt_allow(width):
    """Allowable tight-side tension [N] of a GT2 belt of this width (params.GT2_BELT, sourced)."""
    return params.GT2_BELT["T_work_per_mm"] * width


def belt_pull(cap=J1_CAP_DESIGN, r=R120):
    return (cap + T_FRIC) / r


def t0_target(F, tol=SET_TOL):
    """Target T0: at the low end of the setting tolerance the slack side keeps SLACK_MIN + friction."""
    return (F / 2 + SLACK_MIN + FRICTION_ALLOW) / (1 - tol)


def tight_side(F, tol=SET_TOL):
    """Tight-side tension at the high end of the setting tolerance."""
    return t0_target(F, tol) * (1 + tol) + F / 2


def leg_ok(A, q0, q1, T, V, mot):
    d1, d2 = q1[0] - q0[0], q1[1] - q0[1]
    for i in range(0, len(MT_A), STRIDE):
        a, v, s = MT_A[i] / T ** 2, MT_V[i] / T, MT_S[i]
        q2 = q0[1] + d2 * s
        a1, a2, w1, w2 = d1 * a, d2 * a, d1 * v, d2 * v
        cq, sq = math.cos(q2), math.sin(q2)
        M11 = A["I1"] + A["I2"] + A["m2"] * L1 ** 2 + 2 * A["hc"] * cq + mot["J"] * N1 ** 2
        M12 = A["I2"] + A["hc"] * cq
        M22 = A["I2"] + mot["J"] * N2 ** 2
        h = A["hc"] * sq
        tau1 = M11 * a1 + M12 * a2 - h * (2 * w1 * w2 + w2 * w2)
        tau2 = M12 * a1 + M22 * a2 + h * w1 * w1
        if TAU1_CAP is not None and abs(tau1) > TAU1_CAP:
            return False
        if TAU2_CAP is not None and abs(tau2) > TAU2_CAP:
            return False
        for tau, w, N in ((tau1, w1, N1), (tau2, w2, N2)):
            need = (abs(tau) + T_FRIC) / (N * ETA)
            if need * SF > torque_avail(mot, abs(w) * N, V, I_RUN):
                return False
    return True


def peak_tau2(A, q0, q1, T, mot):
    """Peak J2 joint torque over a leg (same dynamics as leg_ok)."""
    d1, d2 = q1[0] - q0[0], q1[1] - q0[1]
    pk = 0.0
    for i in range(0, len(MT_A), STRIDE):
        a, v, s = MT_A[i] / T ** 2, MT_V[i] / T, MT_S[i]
        q2 = q0[1] + d2 * s
        cq, sq = math.cos(q2), math.sin(q2)
        M12 = A["I2"] + A["hc"] * cq
        M22 = A["I2"] + mot["J"] * N2 ** 2
        pk = max(pk, abs(M12 * d1 * a + M22 * d2 * a + A["hc"] * sq * (d1 * v) ** 2))
    return pk


def leg_time(A, q0, q1, V, mot, lo=0.15, hi=4.0):
    if not leg_ok(A, q0, q1, hi, V, mot):
        return float("inf")
    for _ in range(22):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if leg_ok(A, q0, q1, m, V, mot) else (m, hi)
    return hi


def peak_tau1(A, q0, q1, T, mot):
    d1, d2 = q1[0] - q0[0], q1[1] - q0[1]
    pk = 0.0
    for i in range(0, len(MT_A), STRIDE):
        a, v, s = MT_A[i] / T ** 2, MT_V[i] / T, MT_S[i]
        q2 = q0[1] + d2 * s
        cq, sq = math.cos(q2), math.sin(q2)
        M11 = A["I1"] + A["I2"] + A["m2"] * L1 ** 2 + 2 * A["hc"] * cq + mot["J"] * N1 ** 2
        M12 = A["I2"] + A["hc"] * cq
        pk = max(pk, abs(M11 * d1 * a + M12 * d2 * a - A["hc"] * sq * (2 * d1 * v * d2 * v + (d2 * v) ** 2)))
    return pk


# ------------------------------------------------------------------ board + trays
GRID = (23.0, 25.0)           # reference 19x19 (D44)
D_NEAR = 100.0                # nearest row from J1 (review Y7: 95 -> 100 for 5 mm placement tolerance)


def board_points(dy=D_NEAR):
    return [(-9 * GRID[0] + i * GRID[0], dy + j * GRID[1]) for i in range(19) for j in range(19)]


# ------------------------------------------------------------------ Z and vacuum (per site, the part not hidden in XY)
Z = dict(dip=0.015,           # cup travels 15 mm between "stone clear of neighbours/pocket" and contact
         clear=0.008,         # XY may start/stop once the hanging stone is 8 mm clear (blending)
         a=20.0, v=0.30,      # Z accel / speed limits (suction holds 3 N vs 0.06 N stone weight)
         touch=0.003, v_touch=0.05)   # slow final approach for touch-down detection (warped board, D44)
VAC = dict(Q=1.6e-6 * 1000 / 60 * 1.0,   # m^3/s effective: half of DEWIN 3.2 L/min free flow (retailer data)
           V_hose_id=0.0025, L_hose=1.6, V_cup=1.0e-6,
           # Pa: grip confirmed when a bellows cup (eff. 8 mm) holds SF 2 x (g + Z accel + the 22 m/s2 XY tip accel / mu
           # 0.4) on a 6 g Yunzi: vacuum_v1 'hold at threshold' (R2; was 6.5 kPa)
           dp_hold=21e3,
           t_sensor=0.03,                 # vacuum-sensor confirm
           t_release=0.08)                # vent valve near the pump, -40 kPa -> < hold (orifice estimate); BENCH TEST
Z_SHAPER = 0.5 / 8.0                      # ZV input shaper delay at the ~8 Hz arm mode (arm_v1 sec. 4)


def z_move(d, a, v):
    """Time for a jerk-limited-ish (trapezoid) move of length d."""
    if d <= 0:
        return 0.0
    if v * v / a >= d:
        return 2 * math.sqrt(d / a)
    return d / v + v / a


def site_times():
    vh = math.pi / 4 * VAC["V_hose_id"] ** 2 * VAC["L_hose"] + VAC["V_cup"]
    t_grip = vh / VAC["Q"] * math.log(101.3e3 / (101.3e3 - VAC["dp_hold"])) + VAC["t_sensor"]
    blocked = Z["dip"] - Z["clear"]                      # part of the dip that cannot overlap XY
    t_down = z_move(blocked - Z["touch"], Z["a"], Z["v"]) + Z["touch"] / Z["v_touch"]
    t_up = z_move(blocked, Z["a"], Z["v"])
    pick = t_down + t_grip + t_up
    place = t_down + VAC["t_release"] + t_up
    return dict(vh=vh, t_grip=t_grip, t_down=t_down, t_up=t_up, pick=pick, place=place)


def z_drive_check(mot, V, m_moving=0.065):
    """Z motor on a GT2 20T pulley (pitch radius 20 x 2 mm / 2 pi = 6.37 mm): speed and force margin at the Z limits."""
    r = 20 * 0.002 / (2 * math.pi)
    w = Z["v"] / r
    F = m_moving * (Z["a"] + G) + 0.3                   # + rail/hose drag
    need = F * r * SF
    return dict(rpm=w * 60 / (2 * math.pi), need=need, avail=torque_avail(mot, w, V, mot["I_r"] * 0.8), F=F, r=r)


# ------------------------------------------------------------------ Z options (mass at the head vs the 28BYJ in CAD)
Z_OPTIONS = [
    # name, head mass change [kg], x from J2 [m], motor key or None, note
    ("28BYJ-48 + rack (v1.0)", 0.000, 0.29, None, "too slow: 15-28 rpm, Z alone 3-6 s/stone (review Y4)"),
    ("NEMA 17 pancake 20 mm + GT2 belt on the head", 0.140 + 0.012 - 0.037 - 0.010, 0.29, "NEMA17-20 pancake",
     "uses the reference 20T pulley, idler, open belt and clamps"),
    ("NEMA 14 round 36 mm + GT2 belt on the head", 0.130 + 0.012 - 0.037 - 0.010, 0.29, "NEMA14-36 round", ""),
    ("Spare NEMA 17 (38 mm) on the head", 0.280 + 0.012 - 0.037 - 0.010, 0.29, "NEMA17-38", "the reference 3rd motor"),
    ("Spare NEMA 17 at the elbow (J2), belt/line to the head", 0.280 + 0.030 - 0.037 - 0.010, 0.00, "NEMA17-38",
     "light head, but a belt or line has to run along L2 and turn down at the head: more parts"),
]


def main():
    out = []
    pr = out.append
    js = arm_v1.load()
    c = arm_v1.cad_lists(js)
    pts = board_points()
    trays = {"right": (0.300, 0.020), "left": (-0.300, 0.020)}
    st = site_times()
    j_mot = MOTORS["NEMA17-38"]

    pr("# v1.1 cycle-time model — ≤ 2 s per stone (D48)\n")
    pr(f"Generated by `analysis/cycle_v11.py`. Arm masses from `hardware/integration_v1/mass_props.json` (CAD v1.0) "
       f"**+15 % allowance** (review Y9/Y10). Every leg time is the shortest modified-trapezoid (jerk-limited) move "
       f"for which both joints keep **SF {SF}** on the motor's torque–speed curve at every instant (full 2-link "
       f"inverse dynamics). Board: the reference 19×19 ({GRID[0]:.0f} × {GRID[1]:.0f}), nearest row at {D_NEAR:.0f} "
       f"mm. Per stone = tray → point → tray.\n")

    # ---- 1 motor curves
    pr("## 1. Motor torque–speed curves (phasor model from the datasheet R, L, K)\n")
    pr("| Motor | V | 0 rpm | 300 | 600 | 900 | 1200 rpm |")
    pr("|---|---|---|---|---|---|---|")
    for key in ("NEMA17-38",):
        for V in (12, 24):
            row = [f"{torque_avail(MOTORS[key], r * 2 * math.pi / 60, V,
                                   I_RUN) * 1000:.0f}" for r in (1, 300, 600, 900, 1200)]
            pr(f"| {key}, {I_RUN} A rms | {V} | " + " | ".join(row) + " mN·m |")
    for key in ("NEMA17-20 pancake", "NEMA14-36 round"):
        V = 24
        row = [f"{torque_avail(MOTORS[key], r * 2 * math.pi / 60, V,
                               MOTORS[key]['I_r'] * 0.8) * 1000:.0f}" for r in (1, 300, 600, 900, 1200)]
        pr(f"| {key}, 80 % I_r | {V} | " + " | ".join(row) + " mN·m |")
    pr(f"\nPull-out = {PULLOUT} × holding at low speed; {V_EFF * 100:.0f} % of the supply reaches the winding. The "
       f"model has no mid-band resonance: the first commissioning test is a speed ramp on the real arm.\n")

    # ---- 2 site times
    pr("## 2. Z and vacuum per site (the part that cannot hide inside the XY move)\n")
    pr(f"- Z blends with XY: XY starts once the hanging stone is {Z['clear'] * 1000:.0f} mm clear and stops before "
       f"the last {(Z['dip'] - Z['clear']) * 1000:.0f} mm of descent. Height changes between tray level and board "
       f"level (20 or 65 mm boards) happen **during** the XY leg.")
    pr(f"- Z limits {Z['a']:.0f} m/s², {Z['v'] * 1000:.0f} mm/s; final {Z['touch'] * 1000:.0f} mm at "
       f"{Z['v_touch'] * 1000:.0f} mm/s for touch-down detection (warped board, D44).")
    pr(f"- Vacuum: pump runs before contact; hose PU 4/2.5 × {VAC['L_hose']} m + cup = {st['vh'] * 1e6:.1f} cm³; "
       f"holding needs {VAC['dp_hold'] / 1000:.1f} kPa → grip {st['t_grip'] * 1000:.0f} ms incl. sensor; release "
       f"{VAC['t_release'] * 1000:.0f} ms (vent valve, estimate to bench-test).")
    pr(f"- **Pick {st['pick']:.2f} s, place {st['place']:.2f} s** (down {st['t_down']:.2f}, up {st['t_up']:.2f}); "
       f"shaper delay {Z_SHAPER * 1000:.0f} ms per leg.\n")
    site = st["pick"] + st["place"] + 2 * Z_SHAPER

    # ---- 3 Z options x supply
    pr("## 3. Per-stone time by Z drive and supply (J1 18:1, J2 12:1, both trays)\n")
    pr("| Z drive | Head Δm | V | XY leg mean / worst | **Per stone mean** | worst point | Z drive check |")
    pr("|---|---|---|---|---|---|---|")
    res = {}
    for name, dm, hx, zk, note in Z_OPTIONS:
        A = arm(c, dm, hx)
        for V in (12, 24):
            legs = []
            for tn, tp in trays.items():
                q0 = ik(*tp)
                for (x, y) in pts:
                    legs.append(leg_time(A, q0, ik(x / 1000, y / 1000), V, j_mot))
            mean = sum(legs) / len(legs)
            worst = max(legs)
            cyc, cyc_w = 2 * mean + site, 2 * worst + site
            if zk is None:
                zc = "fails speed (Y4)"
            else:
                zd = z_drive_check(MOTORS[zk], V)
                zc = f"{zd['rpm']:.0f} rpm, {zd['need'] * 1000:.0f} of {zd['avail'] * 1000:.0f} mN·m"
            res[(name, V)] = dict(mean=mean, worst=worst, cyc=cyc, cyc_w=cyc_w, dm=dm)
            z_note = "" if zk else " (Z not counted)"
            pr(f"| {name} | {dm * 1000:+.0f} g | {V} | {mean:.2f} / {worst:.2f} s | **{cyc:.2f} s**{z_note} | "
               f"{cyc_w:.2f} s | {zc} |")
    pr("")

    # ---- 4 levers at 24 V with the chosen Z
    chosen = Z_OPTIONS[1]
    A = arm(c, chosen[1], chosen[2])
    pr(f"## 4. Levers on the arm, 24 V, Z = {chosen[0]}\n")
    pr("| Change | Per stone mean | worst point |")
    pr("|---|---|---|")

    def run(A_, n1=18.0, n2=12.0, tray=(0.300, 0.020), d=D_NEAR, both=True, cap=None, V=24, I=None, cap2=None):
        global N1, N2, TAU1_CAP, TAU2_CAP, I_RUN
        o1, o2, oc, oc2, oi = N1, N2, TAU1_CAP, TAU2_CAP, I_RUN
        N1, N2, TAU1_CAP, TAU2_CAP = n1, n2, cap, cap2
        I_RUN = I or I_RUN
        try:
            legs = []
            tl = [tray, (-tray[0], tray[1])] if both else [tray]
            for tp in tl:
                q0 = ik(*tp)
                for (x, y) in board_points(d):
                    legs.append(leg_time(A_, q0, ik(x / 1000, y / 1000), V, j_mot))
        finally:
            N1, N2, TAU1_CAP, TAU2_CAP, I_RUN = o1, o2, oc, oc2, oi
        return 2 * sum(legs) / len(legs) + site, 2 * max(legs) + site

    base = run(A)
    pr(f"| v1.0 trays (J1 18:1, J2 12:1, pick (±300, 20); the design moved the trays, next rows) | {base[0]:.2f} s "
       f"| {base[1]:.2f} s |")
    lev = {}
    for lbl, kw in (("J1 15:1", dict(n1=15.0)), ("J1 12:1", dict(n1=12.0)), ("J2 9:1", dict(n2=9.0)),
                    ("J1 15:1 + J2 9:1", dict(n1=15.0, n2=9.0)),
                    ("pick moved to (±290, 120) (trays slide forward, bins behind)",
                     dict(tray=(params.LAYOUT["pick"][0] / 1000, params.LAYOUT["pick"][1] / 1000))),
                    ("J1 15:1 + pick (±290, 120)", dict(n1=15.0, tray=(
                        params.LAYOUT["pick"][0] / 1000, params.LAYOUT["pick"][1] / 1000)))):
        r = run(A, **kw)
        lev[lbl] = r
        pr(f"| {lbl} | {r[0]:.2f} s | {r[1]:.2f} s |")
    pr("")

    # ---- 5 belt load
    pr("## 5. J1 stage-2 belt (30T → 120T) at the chosen profile\n")
    q0 = ik(0.300, 0.020)
    pk = 0.0
    for (x, y) in board_points():
        q1 = ik(x / 1000, y / 1000)
        T = leg_time(A, q0, q1, 24, j_mot)
        pk = max(pk, peak_tau1(A, q0, q1, T, j_mot))
    r120 = 120 * 2 / (2 * math.pi) / 1000
    F_eff = (pk + T_FRIC) / r120
    pr(f"- Peak J1 joint torque {pk:.2f} N·m → effective belt pull **{F_eff:.0f} N** on the 120T (r "
       f"{r120 * 1000:.1f} mm). GT2-6 allowable tension {belt_allow(6):.0f} N (SDP/Gates 2M GT2): "
       f"**{F_eff / belt_allow(6):.1f}× over**. The v3.3 stage 2 is overloaded at full speed.\n")
    pr("| J1 torque cap | belt pull | per stone mean / worst (pick ±290, 120) |")
    pr("|---|---|---|")
    caps = {}
    for cap in (None, 2.0, 1.5, 1.0):
        r = run(A, tray=(params.LAYOUT["pick"][0] / 1000, params.LAYOUT["pick"][1] / 1000), cap=cap)
        tcap = pk if cap is None else cap
        caps[cap] = (r, (tcap + T_FRIC) / r120)
        pr(f"| {'none' if cap is None else f'{cap:.1f} N·m'} | {(tcap + T_FRIC) / r120:.0f} N | {r[0]:.2f} / "
           f"{r[1]:.2f} s |")
    pr(f"\nBelt capacity (recommended working tension, 2M PowerGrip GT2, SDP-SI Synchronous Belt Data Summary, "
       f"width-proportional; taken as the allowable tight side): 6 mm {belt_allow(6):.0f} N, 9 mm "
       f"{belt_allow(9):.0f} N, 15 mm {belt_allow(15):.0f} N. With a spring tensioner on an MGN9 slide the pluck "
       f"target is T0 = (F/2 + {SLACK_MIN:.0f} N slack + {FRICTION_ALLOW:.0f} N drag) / (1 − {SET_TOL:.2f}), so the "
       f"slack side holds at −{SET_TOL * 100:.0f} % setting error and the tight side T0·(1 + {SET_TOL:.2f}) + F/2 "
       f"is checked at +{SET_TOL * 100:.0f} % (review P11).\n")

    # ---- 5b supply voltage and belt (user: "2 s per stone or below", D48)
    pr("## 5b. Supply and J1 belt for ≤ 2 s per stone (pick ±290, 120)\n")
    pr("| Supply / driver | J1 cap (belt pull) | per stone mean / worst |")
    pr("|---|---|---|")
    sweep = {}
    for V, I, cap, drv in ((24, 1.2, 1.5, "TMC2209"), (24, 1.2, J1_CAP_DESIGN, "TMC2209"),
                           (24, 1.2, None, "TMC2209"), (36, 1.2, None, "TMC2240 (36 V)"),
                           (36, 1.5, None, "TMC2240 (36 V)"), (48, 1.5, None, "TMC5160 (48 V)")):
        r = run(A, tray=(params.LAYOUT["pick"][0] / 1000, params.LAYOUT["pick"][1] / 1000), cap=cap, V=V, I=I)
        sweep[(V, I, cap)] = r
        cp = "none" if cap is None else f"{cap:.1f} N·m"
        pull = (pk if cap is None else cap) + T_FRIC
        pr(f"| {V} V, {I} A, {drv} | {cp} ({pull / r120:.0f} N) | {r[0]:.2f} / {r[1]:.2f} s |")
    pr("\nAbove 24 V the gain is small (the J1 motor is then limited by its current rating and the belt, not the "
       "supply). The step that matters is **removing the belt cap** with a J1 stage 2 rated ≥ 80 N working.\n")

    # ---- 6 verdict
    best24 = res[(chosen[0], 24)]
    pr("## 6. Conclusions (computed above)\n")
    pr(f"- **24 V vs 12 V** with the chosen Z: {res[(chosen[0], 12)]['cyc']:.2f} → {best24['cyc']:.2f} s per stone.")
    pr(f"- **Z drive:** the 28BYJ-48 is replaced by a **{chosen[0]}**. Its extra {chosen[1] * 1000:.0f} g at the "
       f"head costs {best24['cyc'] - res[(Z_OPTIONS[0][0], 24)]['cyc']:+.2f} s per stone against a massless-Z "
       f"reference, and its torque margin at the Z limits is large (§3).")
    lvl = min(lev.items(), key=lambda kv: kv[1][0])
    pr(f"- Best lever combination in §4: {lvl[0]} → **{lvl[1][0]:.2f} s mean, {lvl[1][1]:.2f} s worst**.")
    pr(f"- Site time (Z dips + vacuum + shaper) {site:.2f} s per stone of the total.")
    dM = chosen[1] * (L1 + chosen[2]) * G
    rd = run(A, tray=(params.LAYOUT["pick"][0] / 1000, params.LAYOUT["pick"][1] / 1000), cap=J1_CAP_DESIGN,
             cap2=J2_CAP_DESIGN)
    F1, F2 = belt_pull(J1_CAP_DESIGN, R120), belt_pull(J2_CAP_DESIGN, R100)
    ok1, ok2 = tight_side(F1) <= belt_allow(BELT_J1), tight_side(F2) <= belt_allow(BELT_J2)
    pr(f"- **Design operating point (D54 after reviews Z6/P11):** 24 V, TMC2209, pick (±290, 120), planner caps J1 "
       f"{J1_CAP_DESIGN} N·m (GT2-{BELT_J1}: pull {F1:.0f} N, tight side {tight_side(F1):.0f} of "
       f"{belt_allow(BELT_J1):.0f} N → {'OK' if ok1 else 'FAIL'}) and J2 {J2_CAP_DESIGN} N·m (GT2-{BELT_J2}: "
       f"{F2:.0f} N, tight side {tight_side(F2):.0f} of {belt_allow(BELT_J2):.0f} N → {'OK' if ok2 else 'FAIL'}): "
       f"**{rd[0]:.2f} s mean, {rd[1]:.2f} s worst per stone** (target ≤ 2 s mean: "
       f"{'OK' if rd[0] <= 2.0 else 'FAIL'}), SF {SF} on torque, +15 % mass. Upgrade path 36 V + TMC2240: "
       f"{sweep[(36, 1.2, None)][0]:.2f} s mean (belt caps not applied).")
    pr(f"- The Z motor adds {dM:.2f} N·m to the J1 static moment (stretched).\n")

    pr("## Assumptions\n")
    for a in (f"Arm masses CAD v1.0 × 1.15 (allowance for unmodelled items, review Y9/Y10); J1/J2 belt efficiency "
              f"{ETA}; friction {T_FRIC} N·m per joint",
              f"J1/J2 motors {I_RUN} A rms on TMC2209; pull-out {PULLOUT} × holding; SF {SF} at every instant",
              "Motor R/L: 17HS15-1504S listings 2.0–2.3 Ω, 3.9–4.4 mH (worst taken); pancake 17HS08-1004S 3.5 Ω 4.5 "
              "mH; NEMA 14 14HR08-0654S 6 mH",
              "Rotor inertia 54 g·cm² (conservative for a 38 mm NEMA 17)",
              "No mid-band resonance or missed-step model: verify with a speed ramp on the arm",
              "Vacuum: half of the DEWIN 3.2 L/min free flow; release time 80 ms is an estimate (bench test)",
              f"ZV shaper at 8 Hz → {Z_SHAPER * 1000:.0f} ms per leg"):
        pr(f"- {a}")
    LG = verify.Ledger("cycle_v11")
    LG.check("J1 belt tight side", value=tight_side(F1), limit=belt_allow(BELT_J1), unit="N", ref="D54/P11")
    LG.check("J2 belt tight side", value=tight_side(F2), limit=belt_allow(BELT_J2), unit="N", ref="D54/P11")
    LG.check("speed target", value=rd[0], limit=2.0, unit="s", ref="D48/D55")
    for key, val, unit in (("mean_per_stone", rd[0], "s"), ("worst_per_stone", rd[1], "s"),
                           ("J1_cap", J1_CAP_DESIGN, "N*m"),
                           ("J2_cap", J2_CAP_DESIGN, "N*m"), ("J1_belt_pull", F1, "N"), ("J2_belt_pull", F2, "N"),
                           ("upgrade_36V_mean", sweep[(36, 1.2, None)][0], "s")):
        LG.value(key, val, unit)
    pr(f"\n## Verdict\n\n**{LG.verdict()}**")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(out) + "\n")
    ok = LG.write(os.path.splitext(OUT)[0] + ".json")
    print("\n".join(out))
    return dict(res=res, lev=lev, site=site, F_eff=F_eff, caps=caps, sweep=sweep, design=rd, ok=ok)


if __name__ == "__main__":
    sys.exit(0 if main()["ok"] else 1)
