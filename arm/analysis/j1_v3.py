"""Module 1 v3.3 (J1 rigid rotor, separate J1 bearing housing, hard stops, stiffer motor hanger).

Run:  python3 analysis/j1_v3.py   -> results/j1_v3.md

Builds on l1_module rev 2 (preload requirement, D35) and print_tolerances (D36).
v3.1 answered the review docs/reviews/REVIEW_2026-11-24_m1v3.md (R1-R20); v3.2 answers the verification review
docs/reviews/REVIEW_2026-11-24_m1v31.md (V1-V26); v3.3 answers the second verification review
docs/reviews/REVIEW_2026-11-25_m1v32.md (W1-W19):
  1. Rotor joint (flange <-> spigot) under the permanent spring preload -> journal / insert choice
  2. Rotor joint: dowels (Ø4), bolt heads (2 stacked washers), tightening torque
  3. Preload pockets: plunger + 6-spring stack + M6 flat-point set screw; contact geometry, spring tolerance, insert
     pull-out, setting in two passes, error tolerance of a wrong stack (W7, W15)
  4. Settling sum of the whole preload loop (lessons B3), split into bedding and creep; before / after the 48 h re-set
     (W5)
  5. Housing span in the preload loop, 6808 floating axially, sand-to-fit journal + epoxy bond, pulley run-out and its
     transmission error (V1, V2, V5, W5, W6, W10, W11)
  6. J1 bearing housing on 3 studs (asymmetric) with thumb-wheel lower nuts, two torque keys, squaring with a dial gauge
     on the Go board, tilt variation (W2, W3, W8, W12, W13, W16)
  7. Hard end stops: rubber pad on its free length with a core pin against buckling (W14)
  8. Motor hanger + jack screws; stage-2 pull jack from outside (W1)
  9. Cable twist length below J1
Every verdict is computed (lessons D4). SI inside; the report uses mm, N, MPa, N*m. Assumptions are marked
**assumption**.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hardware", "lib"))
import params as P                                   # single source (lessons E4)
from l1_module import GEO, MOTION, N1, PRETENSION, j1_preload, peak_torques
from arm_model import L1, L2, l1_masses, l2_masses, resultant, spar_props
from drivetrain import design, pd
from j1_module import disc_spring_force
from materials import NEMA17_HOLD, PETG, G

OUT = os.path.join(os.path.dirname(__file__), "results", "j1_v3.md")

# ------------------------------------------------------------------ allowables (PETG, printed)
# MPa, sustained shear on layer planes (**assumption**: 0.6 x tension)
TAU_Z_SUST = 0.6 * PETG["allow_sustained_z"] / 1e6
TAU_Z_SHORT = 0.6 * PETG["allow_short_z"] / 1e6      # MPa, short-term shear on layer planes
P_SUST = PETG["allow_sustained"] / 1e6               # MPa, sustained bearing / compression
P_SHORT = PETG["allow_short"] / 1e6                  # MPa, short-term bearing
E_P = PETG["E"] / 1e6                                # MPa
J1 = P.J1
DS, CS = P.DISC_SPRING, P.CLAMP_SPRING
NS = J1["n_series"]
NP = J1["n_pocket"]
PITCH = {"M3": 0.5, "M4": 0.7, "M6": 1.0}
TIP_TARGET = 0.5                                     # mm, placement accuracy target at the tip (D35)
A_P, A_S = 60e-6, 12e-6                              # 1/K, PETG / steel (**assumption**)
# J1 housing stud station heights (Z, mm), shared with hardware/1_base/build_j1_base.py
# v3.3: the rod bottoms at Z 72 on a 2 mm skin (boss under the plate, W13); rod 28 mm
STATION_Z = dict(recess_floor=79.0, hole_floor=72.0, rod_L=31.0, lobe=(85.0, 95.5), nut_h=3.2, washer_t=1.0,
                 din125_t=0.8, boss_bot=70.0)
STATION_Z["rod"] = (STATION_Z["hole_floor"], STATION_Z["hole_floor"] + STATION_Z["rod_L"])
# preload loop Z (shared with the CAD)
Z_LOOP = dict(shoulder=62.0, lo_face=75.0, rad=(76.0, 83.0), up_face=84.0, washer_top=97.0, flange=(98.0, 113.0))


def ok(c):
    return "OK" if c else "**FAIL**"


def insert_tau(F, ins):
    """Mean shear stress (MPa) on the cylindrical knurl surface of a heat-set insert."""
    i = P.INSERT[ins]
    return F / (math.pi * i.hole * i.L)


def pocket_force(x, t=None, h0=None):
    """Force (N) of one J1 pocket: NS springs 6 x 3.2 x t in series, compressed by x (mm)."""
    return disc_spring_force(max(x, 0) / NS, DS.De, DS.Di, DS.t if t is None else t, DS.h0 if h0 is None else h0)


def spring_cases():
    """Spring tolerance cases (**assumption**: h0 ±20 %, force at 0.75 h0 -7.5 % per DIN 2093 group 1; t adjusted to
    match)."""
    F75 = disc_spring_force(0.75 * DS.h0, DS.De, DS.Di, DS.t, DS.h0)
    out = []
    for name, h0, fac in (("nominal", DS.h0, 1.0), ("h0 −20 %, force −7.5 %", 0.8 * DS.h0, 0.925),
                          ("h0 +20 %, force −7.5 %", 1.2 * DS.h0, 0.925)):
        lo, hi = 0.15, 0.5
        for _ in range(60):
            m = (lo + hi) / 2
            if disc_spring_force(0.75 * h0, DS.De, DS.Di, m, h0) < fac * F75:
                lo = m
            else:
                hi = m
        out.append((name, h0, (lo + hi) / 2))
    return out


def housing_face_area():
    """Printed washer faces of the J1 housing (annulus between the 6808 rib bore and the washer recess), mm^2."""
    return math.pi * ((60.3 / 2) ** 2 - (P.cad("seat_6808") / 2) ** 2)


def thermal_loss(dT=20.0):
    """Preload-loop length change (mm) on warming by dT: PETG grows more than the steel stack -> preload is lost (review
    V10)."""
    # spigot + flange to the inserts - housing span
    L_pet = (Z_LOOP["flange"][0] - Z_LOOP["shoulder"]) + 11.5 - (Z_LOOP["up_face"] - Z_LOOP["lo_face"])
    L_st = 2 * P.BRG["51108"].H + J1["plunger"][1] + NS * DS.l0
    return dT * (A_P * L_pet - A_S * L_st), L_pet, L_st


# mm, upper washer face printed on support, LAPPED flat (<= 0.05 by the depth rod, 6 points) (**assumption**, review W5)
BED_SUPPORT = 0.050
# mm, the same face as printed (support interface 0.05-0.15, review W5): not allowed, lapping is a step
BED_SUPPORT_RAW = 0.100
# share of the creep strain still to come after 48 h (log-time creep, **assumption**); bedding is complete by then
CREEP_LATE = 0.5


def settle_table(F, bed_support=BED_SUPPORT):
    """Settling / creep of every element of the J1 preload loop (lessons B3).
    Returns rows (name, stress, length, creep mm, bedding mm), the total (mm) and the share still to come after the 48 h
    re-set (mm)."""
    # rigid Ø9.4 flange head on a full DIN 125 Ø9 (v3.2, review V19)
    A_head = math.pi / 4 * (9.0 ** 2 - 4.5 ** 2)
    A_spig = math.pi / 4 * (P.cad("journal_51108") ** 2 - J1["bore"] ** 2) - J1["n_bolt"] * math.pi / 4 * 5.6 ** 2
    A_wash = math.pi * (30.0 ** 2 - 20.0 ** 2)
    Lc, bw, te = J1["r_pocket"] - J1["r_joint"], 2 * math.pi * 20.0, 10.0
    d_fl = F * Lc ** 3 / (3 * E_P * bw * te ** 3 / 12)
    # creep strain = elastic strain over the life (**assumption**)
    phi = 1.0
    span = Z_LOOP["up_face"] - Z_LOOP["lo_face"]
    rows = [
        ("bolt heads on the flange (flanged button head on DIN 125 Ø9)", F / J1["n_bolt"] / A_head, 3.0, 0.010),
        ("rotor-joint inserts, 6 × M4L knurl (slip + bedding)", insert_tau(F / J1["n_bolt"], "M4L"), 1.0, 0.010),
        ("spigot in tension (Z 62 → 98)", F / A_spig, 36.0, 0.0),
        (f"set-screw inserts, {NP} × M6 short knurl (pull-out)", insert_tau(F / NP, J1["setscrew_insert"]), 1.0, 0.010),
        ("flange ring bending, pockets → bolt circle", None, d_fl, 0.0),
        ("lower shaft washer on the printed rotor shoulder", F / A_wash, 2.0, 0.010),
        ("housing span between the washer faces (printed, carries the preload)", F / housing_face_area(), span, 0.010),
        ("upper washer face: printed on support, lapped (interface roughness, flatness)", None, 0.0, bed_support),
    ]
    out, tot, late = [], 0.0, 0.0
    for name, s_, L, bed in rows:
        if s_ is None:
            cr = L * phi
            out.append((name, "—", f"elastic {L*1000:.0f} µm" if L else "bedding", cr, bed))
        else:
            cr = s_ / E_P * L * phi
            out.append((name, f"{s_:.2f} MPa", f"{L:.0f} mm", cr, bed))
        tot += cr + bed
        late += CREEP_LATE * cr
    therm, L_pet, L_st = thermal_loss()
    out.append(("steel: thrust raceways, plunger, flat contacts", "—", "—", 0.0, 0.010))
    out.append((f"thermal, warming +20 K (PETG {L_pet:.0f} mm vs steel {L_st:.0f} mm; reversible, conservative: "
                f"review W5 gets 25 µm)", "—", "—", therm, 0.0))
    tot += 0.010 + therm
    late += therm
    return out, tot, late


def sequential(F_target_pp, x_set, n=9, c_loop=0.075e-3, passes=2):
    """Setting the pockets one after another (review W15). Each pocket is set to x_set against the flange position at
    that
    moment; the loop then stretches by c_loop (mm/N, **assumption** from the review: spigot, flange, inserts, bearings,
    housing, heads ~ 75 µm/kN) and unloads the pockets set before. Pass 2 repeats 'flat, back off φ/4' with the φ from
    pass 1.
    Returns the total force after each pass and the per-pocket range after pass 1."""
    x = [0.0] * n
    res = []
    for _ in range(passes):
        for j in range(n):
            before, d = list(x), 0.0
            for _it in range(100):                      # fixed point: d = c_loop * (force added by setting pocket j)
                xf = [v - d for v in before]
                xf[j] = x_set - d
                d_new = c_loop * (sum(pocket_force(v) for v in xf) - sum(pocket_force(v) for v in before))
                if abs(d_new - d) < 1e-9:
                    break
                d = d_new
            x = xf
        res.append((sum(pocket_force(v) for v in x), min(pocket_force(v) for v in x), max(pocket_force(v) for v in x)))
    return res


def wrong_stack(settle, t=None, h0=None):
    """One pocket built wrong (review W7): n series units instead of 6 (5 = missing or a nested end spring, 7 = extra).
    The φ/4 rule still sets 0.75 of *that* pocket's measured travel, so the set force is unchanged; it loses force
    faster on
    settling. Returns [(n, total preload after the settling sum)]."""
    h0 = DS.h0 if h0 is None else h0
    out = []
    for n_u in (5, 7):
        good = (NP - 1) * pocket_force(0.75 * NS * h0 - settle, t, h0)
        bad = disc_spring_force(max(0.75 * n_u * h0 - settle, 0) / n_u, DS.De, DS.Di, DS.t if t is None else t, h0)
        out.append((n_u, good + bad))
    return out


def pad_model():
    """Stop pad on its free length (review V8). Returns (t_free, S, [k per E], E list)."""
    PAD = P.PAD
    tf = PAD.t - PAD.recess
    A = PAD.w * PAD.h
    S = A / (2 * (PAD.w + PAD.h) * tf)
    E_r = (3.5, 4.5, 5.5)                              # MPa, Shore A 60 (**assumption**; checked by a press test)
    return tf, S, [e * (1 + 2 * S ** 2) * A / tf for e in E_r], E_r


def arm_inertia():
    SP = spar_props("Al tube 16x1 (design, D21)")
    m2, mx2 = resultant(l2_masses("Al tube 16x1 (design, D21)"))
    I_L1 = (sum(m * x * x for _, m, x in l1_masses("Al tube 16x1 (design, D21)")) + 2 * SP["m"] * 0.4 ** 2 / 12
            + 0.34 * 0.042 ** 2 / 6)
    I2 = sum(m * x * x for _, m, x in l2_masses("Al tube 16x1 (design, D21)")) + 2 * SP["m"] * 0.4 ** 2 / 12
    return I_L1 + I2 + m2 * L1 ** 2 + 2 * mx2 * L1 + 54e-7 * N1 ** 2


def stop_worst_deflection():
    """Worst rubber-pad deflection (mm) over the stop cases of section 7 (used by the CAD stop check)."""
    _, _, ks, _ = pad_model()
    E = 0.5 * arm_inertia() * max(MOTION["w1"], 2.0) ** 2
    return max(math.sqrt(2 * E * k * 1000) / k for k in ks)


def _u(j1):
    """Unit vector (x, y) of a tip at J1 = j1 (arm along +Y at J1 = 0, J1 positive toward +X)."""
    return (math.cos(math.radians(90 - j1)), math.sin(math.radians(90 - j1)))


def tram_solve(A, B, j1s=None, rt=None):
    """Axis tilt g = (gx, gy) (rad) from the dial readings. Dial readings m_i = m0 + rt * g.u_i (the gauge reads MORE
    where the
    rotor plane is LOWER over the board). A = m1 - m3, B = 2 m2 - m1 - m3 (review W2: general stations / angles)."""
    j1s = J1["tram_j1"] if j1s is None else j1s
    rt = J1["tram_r"] if rt is None else rt
    u1, u2, u3 = (_u(j) for j in j1s)
    a = (u1[0] - u3[0], u1[1] - u3[1])
    b = (2 * u2[0] - u1[0] - u3[0], 2 * u2[1] - u1[1] - u3[1])
    det = a[0] * b[1] - a[1] * b[0]
    gx = (A / rt * b[1] - B / rt * a[1]) / det
    gy = (a[0] * B / rt - b[0] * A / rt) / det
    return gx, gy


def station_lowering(gx, gy, stations=None, rs=None):
    """mm by which each station is LOWERED to make the axis vertical (no net height change). A rotor plane with normal
    (gx, gy, 1) is low where g.p > 0... with z = -g.p, so station k must rise by g.s_k: lowering = -(g.s_k - mean)."""
    stations = J1["station_ang"] if stations is None else stations
    rs = J1["r_station"] if rs is None else rs
    gs = [rs * (gx * math.cos(math.radians(a)) + gy * math.sin(math.radians(a))) for a in stations]
    m = sum(gs) / len(gs)
    return [-(v - m) for v in gs]


def tram_coeffs():
    """Squaring table (review V3, V26, W2, W3): per station, mm lowered per 1 mm of A and of B, as nut angle and as
    thumb-wheel
    ribs (clockwise seen from above = lower)."""
    out = []
    pA = station_lowering(*tram_solve(1.0, 0.0))
    pB = station_lowering(*tram_solve(0.0, 1.0))
    deg_rib = 360.0 / J1["wheel_ribs"]
    for a, p_mm, q_mm in zip(J1["station_ang"], pA, pB):
        out.append((a, p_mm, q_mm, p_mm / PITCH["M4"] * 360, q_mm / PITCH["M4"] * 360,
                    p_mm / PITCH["M4"] * 360 / deg_rib * 0.1, q_mm / PITCH["M4"] * 360 / deg_rib * 0.1))
    return out


def tram_selftest(g=(4.0e-3, -3.0e-3), ang_err=3.0):
    """Synthetic check (lessons D4): tilt the axis by g, simulate the dial readings (with each J1 position off by up to
    ±ang_err deg, worst sign pattern), apply the table, return the residual tilt (rad)."""
    worst = 0.0
    rt, rs = J1["tram_r"], J1["r_station"]
    for sgn in [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]:
        js = [j + e * ang_err for j, e in zip(J1["tram_j1"], sgn)]
        m = [rt * (g[0] * _u(j)[0] + g[1] * _u(j)[1]) for j in js]
        A, B = m[0] - m[2], 2 * m[1] - m[0] - m[2]
        low = station_lowering(*tram_solve(A, B))
        # new station heights z_k = -g.s_k - low_k -> fit the plane through the 3 stations
        pts = [(rs * math.cos(math.radians(a)), rs * math.sin(math.radians(a))) for a in J1["station_ang"]]
        z = [-(g[0] * x + g[1] * y) - l for (x, y), l in zip(pts, low)]
        (x1, y1), (x2, y2), (x3, y3) = pts
        det = (x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)
        gx_n = -((z[1] - z[0]) * (y3 - y1) - (z[2] - z[0]) * (y2 - y1)) / det
        gy_n = -((x2 - x1) * (z[2] - z[0]) - (x3 - x1) * (z[1] - z[0])) / det
        worst = max(worst, math.hypot(gx_n, gy_n))
    return worst


def station_loads(W, M, stations=None, rs=None):
    """Vertical station forces (N, + = down on the plate) of a 3-point support with arbitrary station angles, for weight
    W and a
    horizontal moment M (N*m) in any direction. Returns (max down, max lift) over all stations and directions."""
    stations = J1["station_ang"] if stations is None else stations
    rs = (J1["r_station"] if rs is None else rs) / 1000
    pts = [(rs * math.cos(math.radians(a)), rs * math.sin(math.radians(a))) for a in stations]
    dn, up = -1e9, -1e9
    for k in range(72):
        th = math.radians(5 * k)
        Mx, My = M * math.cos(th), M * math.sin(th)              # require sum F = W, sum F*y = Mx, sum F*x = -My
        mat = [[1, 1, 1], [p[1] for p in pts], [p[0] for p in pts]]
        rhs = [W, Mx, -My]
        d = (mat[0][0] * (mat[1][1] * mat[2][2] - mat[1][2] * mat[2][1]) - mat[0][1] * (
            mat[1][0] * mat[2][2] - mat[1][2] * mat[2][0])
             + mat[0][2] * (mat[1][0] * mat[2][1] - mat[1][1] * mat[2][0]))
        F = []
        for c in range(3):
            mm = [row[:] for row in mat]
            for r_ in range(3):
                mm[r_][c] = rhs[r_]
            F.append((mm[0][0] * (mm[1][1] * mm[2][2] - mm[1][2] * mm[2][1]) - mm[0][1] * (
                mm[1][0] * mm[2][2] - mm[1][2] * mm[2][0])
                      + mm[0][2] * (mm[1][0] * mm[2][1] - mm[1][1] * mm[2][0])) / d)
        dn, up = max(dn, max(F)), max(up, -min(F))
    return dn, up


def pulley_te(e):
    """Stage-2 transmission error at the arm tip (mm) for a 120T eccentricity e (mm): two-strand (at rest) and
    single-strand
    (under drive torque) bounds from belt_te (lessons C3)."""
    from belt_te import transmission_error
    z1, z2, _, C = design()["J1 stage 2 (intermediate -> J1 hub)"]
    m, sgl = transmission_error(pd(z1) / 2, pd(z2) / 2, C, e, "driven")
    return m * (L1 + L2) * 1000, sgl * (L1 + L2) * 1000


def pocket_slack(l0_dev=0.0, plunger_dev=0.0, flange_dev=0.0, proud=1.0):
    """Free pocket length minus plunger + free stack (mm) with the set screw started `proud` mm above the flange top
    (W7c)."""
    fz0, fz1 = Z_LOOP["flange"]
    room = (fz1 + flange_dev + proud - J1["setscrew_L"]) - fz0
    return room - (J1["plunger"][1] + plunger_dev + NS * (DS.l0 + l0_dev))


def preload():
    """J1 v3.3 preload numbers (used by the BOM / manual macros and the CAD checks)."""
    x_flat = NS * DS.h0
    x_set = 0.75 * x_flat
    F_set = NP * pocket_force(x_set)
    rows, settle, late = settle_table(F_set)
    _, settle_raw, _ = settle_table(F_set, BED_SUPPORT_RAW)
    sc = []
    for name, h0, t in spring_cases():
        xs = 0.75 * NS * h0
        sc.append((name, h0, t, NP * pocket_force(xs, t, h0), NP * pocket_force(xs - settle, t, h0),
                   NP * pocket_force(xs - late, t, h0),
                   NP * pocket_force(xs - settle_raw, t, h0)))
    phi_flat = x_flat / PITCH[J1["setscrew"]] * 360
    # slack corners: DIN 2093 group 1 l0 +0.10/-0.05 per spring, plunger length ±0.25 (**assumption**), printed flange
    # height ±0.1
    sl = [pocket_slack(dl, dp, df) for dl in (0.10, -0.05) for dp in (0.25, -0.25) for df in (-0.1, 0.1)]
    seq = sequential(F_set / NP, x_set)
    tol_settle = 0.0
    worst_case = min(spring_cases(), key=lambda c: NP * pocket_force(0.75 * NS * c[1] - 0.2, c[2], c[1]))
    while NP * pocket_force(0.75 * NS * worst_case[1] - tol_settle, worst_case[2],
                            worst_case[1]) > j1_preload(NP)["req"]:
        tol_settle += 0.001
    return dict(x_flat=x_flat, x_set=x_set, backoff=x_flat - x_set, backoff_deg=phi_flat / 4, phi_flat=phi_flat,
                phi_lo=0.8 * phi_flat, phi_hi=1.2 * phi_flat,
                F_set=F_set, F_flat=NP * pocket_force(x_flat), settle=settle, settle_late=late, settle_raw=settle_raw,
                F_settled=NP * pocket_force(x_set - settle),
                F_settled_worst=min(c[4] for c in sc), F_late_worst=min(c[5] for c in sc),
                F_raw_worst=min(c[6] for c in sc),
                cases=sc, req=j1_preload(NP)["req"], rows=rows,
                clamp_backoff_deg=45.0, clamp_x=2 * CS.h0 - PITCH["M4"] * 45.0 / 360, tighten=0.2,
                stack_free=NS * DS.l0, slack_nom=pocket_slack(), slack_min=min(sl), slack_max=max(sl),
                turns_lo=min(sl) / PITCH["M6"], turns_hi=max(sl) / PITCH["M6"], seq=seq, tol_settle=tol_settle,
                wrong=wrong_stack(settle))


def main(quiet=False):
    out = []
    pr = out.append
    pl0 = j1_preload(J1["n_pocket"])
    pl = preload()
    F_set, F_pp = pl["F_set"], pl["F_set"] / J1["n_pocket"]
    pr("# Module 1 v3.3: J1 rigid rotor, J1 bearing housing, stops, hanger\n")
    pr(f"Generated by `analysis/j1_v3.py`. Inputs: `hardware/lib/params/`, `l1_module` (requirement, D35). v3.1 "
       f"answered the review `docs/reviews/REVIEW_2026-11-24_m1v3.md` (R1–R20); v3.2 answers the verification "
       f"review `docs/reviews/REVIEW_2026-11-24_m1v31.md` (V1–V26); v3.3 answers the second verification review "
       f"`docs/reviews/REVIEW_2026-11-25_m1v32.md` (W1–W19). Allowables: sustained shear on layer planes "
       f"{TAU_Z_SUST:.1f} MPa (**assumption**: 0.6 × the {PETG['allow_sustained_z']/1e6:.0f} MPa across-layer "
       f"allowable), short-term {TAU_Z_SHORT:.1f} MPa; bearing {P_SUST:.0f} MPa sustained, {P_SHORT:.0f} MPa "
       f"short-term.\n")

    # ============================================================ 1 rotor joint vs permanent preload
    pr("## 1. Rotor joint (flange ↔ spigot) under the permanent spring preload\n")
    pr(f"The {NP} pockets push the flange up off the upper thrust bearing with **{F_set:.0f} N**. Every newton "
       f"passes the flange ↔ spigot joint as tension (bolts on heat-set inserts in the spigot end): a permanent "
       f"pull along Z, so the knurl shear loads the layer planes.\n")
    pr("| Option | Journal | Cable bore | Bolts | Circle r | Load per insert | Knurl shear | Walls to bore / "
       "journal | Verdict |")
    pr("|---|---|---|---|---|---|---|---|---|")
    chosen = None
    for name, jd, bd, nb, ins, r in (("A: D35 as planned", 35.0, 18.0, 4, "M3", 13.0), (
        "B: smaller bore", 35.0, 15.0, 4, "M4L", 12.6),
                                     ("C: 6808 journal", 40.0, 18.0, 6, "M4L", 14.5)):
        F = F_set / nb
        tau = insert_tau(F, ins)
        hole = P.INSERT[ins].hole
        w_in, w_out = r - hole / 2 - bd / 2, jd / 2 - r - hole / 2
        good = tau <= TAU_Z_SUST and min(w_in, w_out) >= 2.0
        if good and chosen is None and jd == 40.0:
            chosen = name
        pr(f"| {name} | Ø{jd:.0f} | Ø{bd:.0f} | {nb} × {ins} | {r} | {F:.0f} N | {tau:.2f} MPa (allow "
           f"{TAU_Z_SUST:.1f}) | {w_in:.1f} / {w_out:.1f} mm | "
           f"{'OK' if good else ('**FAIL** (shear)' if tau > TAU_Z_SUST else '**FAIL** (wall)')} |")
    pr(f"\n- **Chosen: {chosen}**. J1's radial bearing is a **6808 (40 × 52 × 7)**; the Ø40 journal equals the "
       f"51108 bore. 6 × M4 standard-length inserts (8.1 mm) + 3 × Ø{J1['d_dowel']:.0f} dowels share the r "
       f"{J1['r_joint']} circle at 40° pitch.\n")

    # ============================================================ 2 dowels, bolt heads
    pr("## 2. Rotor joint: dowels, bolt heads, tightening\n")
    r = J1["r_joint"] / 1000
    for frac, lab in ((0.5, "stall at the 50 % current limit"), (1.0, "stall at full current (fault)")):
        Ts = NEMA17_HOLD * frac * N1 * 0.9
        Fd = Ts / r / J1["n_dowel"]
        p = Fd / (J1["d_dowel"] * J1["dowel_in"])
        pr(f"- Dowels, {lab}: {Ts:.2f} N·m → {Fd:.0f} N per Ø{J1['d_dowel']:.0f} dowel → bearing {p:.1f} MPa on "
           f"{J1['dowel_in']:.0f} mm (short-term {P_SHORT:.0f}) → {ok(p <= P_SHORT)}.")
    Fb = F_set / J1["n_bolt"]
    A_w = math.pi / 4 * (9.0 ** 2 - 4.5 ** 2)
    A_h = math.pi / 4 * (7.0 ** 2 - 4.5 ** 2)
    A_w8 = math.pi / 4 * (9.0 ** 2 - 4.5 ** 2)
    pr(f"- Bolt heads: the springs keep ≥ {Fb:.0f} N in each bolt for life. A socket head (Ø7) on one DIN 125 does "
       f"not spread the load (review R5), and two loose DIN 125 do not act as one thick washer (V19). v3.2: **ISO "
       f"7380-2 M4 × 20 flanged button head**: its rigid Ø{J1['head_d']} flange covers a DIN 125 Ø9 completely → "
       f"{Fb/A_w8:.1f} MPa on PETG (sustained {P_SUST:.0f}) → {ok(Fb/A_w8 <= P_SUST)}. Each head sits in its own "
       f"Ø10.5 counterbore.")
    T_tight = 0.2
    F_tight = T_tight / (0.2 * 0.004)
    tau_t = insert_tau(F_tight, "M4L")
    pr(f"- Tighten to **{T_tight} N·m** (K 0.2 → {F_tight:.0f} N, {F_tight/Fb:.1f}× the spring share; review R18): "
       f"knurl {tau_t:.2f} MPa (short-term {TAU_Z_SHORT:.1f}) → {ok(tau_t <= TAU_Z_SHORT)}, washer "
       f"{F_tight/A_w8:.1f} MPa (short-term {P_SHORT:.0f}) → {ok(F_tight/A_w8 <= P_SHORT)}. The excess creeps away; "
       f"the spring share stays (rule B1).")
    k_ins = 15e6                                          # N/m axial stiffness of one insert in PETG (**assumption**)
    k_tilt = k_ins * J1["n_bolt"] * r * r / 2
    th = pl0["M_static"] / k_tilt
    M_open = Fb * J1["n_bolt"] * r / 2
    pr(f"- Joint face open (extra clamp crept away): tilt stiffness {k_tilt:.0f} N·m/rad (inserts {k_ins/1e6:.0f} "
       f"kN/mm, **assumption**); static moment {pl0['M_static']:.2f} N·m → {th*1000:.2f} mrad → "
       f"{th*(L1+L2)*1000:.2f} mm at the tip (constant part calibrated). A bolt loses its spring share only above "
       f"{M_open:.1f} N·m → static margin {M_open/pl0['M_static']:.1f}× → {ok(M_open >= 2 * pl0['M_static'])}.\n")

    # ============================================================ 3 preload pockets
    pr(f"## 3. Preload pockets ({NP} in the flange, over the upper 51108 shaft washer)\n")
    pl_d, pl_L = J1["plunger"]
    SS = P.SETSCREW_M6
    ins = P.INSERT[J1["setscrew_insert"]]
    pr(f"Each pocket (Ø{P.cad('spring_pocket')}, r {J1['r_pocket']:.0f}, {NP} pockets midway between the 9 joint "
       f"positions): hardened **plunger Ø{pl_d:.0f} × {pl_L:.0f}** (ISO 8734) on the steel shaft washer, bridging "
       f"the 1 mm gap; **{NS} × DIN 2093 {DS.De:g} × {DS.Di:g} × {DS.t:g} in series**; an **ISO 4026 M6 × "
       f"{J1['setscrew_L']:.0f} flat-point set screw** in an M6 short heat-set insert (Ø{ins.hole} × {ins.L}) "
       f"above. v3.2 (review V4): the flat point replaces the M4 cone point, so nothing reaches into the spring "
       f"bores and no tolerance stack decides where the screw bears.\n")
    Di_max = DS.Di + 0.12                                 # H12
    pr(f"- **Contact (V4, B7):** the screw's flat face (Ø{SS.dp_min}–{SS.dp_max}, h14) bears on the top spring's "
       f"inner edge (Ø{DS.Di}–{Di_max:.2f}, H12): smallest face vs largest edge {SS.dp_min} > {Di_max:.2f} → "
       f"{ok(SS.dp_min > Di_max + 0.2)}. The top spring's outer edge lies {DS.h0} mm *below* its inner edge, while "
       f"the screw's chamfer rises *above* the face, so they cannot touch. Flat faces at both ends of the stack "
       f"(plunger, screw), as DIN 2093 intends.")
    pr("- Stack orientation: an even count presents the same edge type at both ends. **Bottom spring inner edge "
       "down on the plunger, top spring inner edge up against the screw** (review R15; figure generated from this "
       "rule, V11).")
    tau_ss, tau_fl = insert_tau(F_pp, J1["setscrew_insert"]), insert_tau(pl["F_flat"] / NP, J1["setscrew_insert"])
    pr(f"- **Insert (R2):** the springs push the set screw and its insert **up**, the direction it was installed "
       f"from (pull-out). {F_pp:.0f} N → {tau_ss:.2f} MPa sustained (allow {TAU_Z_SUST:.1f}) → "
       f"{ok(tau_ss <= TAU_Z_SUST)}; {pl['F_flat']/NP:.0f} N at flat → {tau_fl:.2f} MPa short-term (allow "
       f"{TAU_Z_SHORT:.1f}) → {ok(tau_fl <= TAU_Z_SHORT)}.")
    # mm: thread + flat-face friction (μ 0.15, **assumption**)
    K_thr = 0.16 * PITCH["M6"] + 0.58 * 0.15 * 5.35 + 0.15 * DS.Di / 2
    worst = []
    for T in (0.3, 0.5):
        Fo = T * 1000 / K_thr
        worst.append((T, Fo, insert_tau(Fo, J1["setscrew_insert"])))
    pr(f"- **Over-torque at flat (V7):** past flat the stack is rigid, so the force follows the applied torque: " +
       ", ".join(f"{T} N·m → {Fo:.0f} N → {tau:.1f} MPa" for T, Fo, tau in worst) +
       f" (short-term {TAU_Z_SHORT:.1f}) → {ok(worst[-1][2] <= TAU_Z_SHORT)}. The manual says: short arm of the 3 "
       f"mm key between two fingertips (≈ 0.3 N·m).")
    x20 = 0.0
    # 'first contact' felt at about 20 N per pocket (**assumption**, review W15)
    while pocket_force(x20) < 20.0:
        x20 += 0.001
    d_con = x20 / PITCH["M6"] * 360
    pr(f"- **Setting (V7, W7, W15):** per pocket, turn to **first contact**, mark the key; keep turning to **flat** "
       f"and write down the angle φ (nominal {pl['phi_flat']:.0f}° = {pl['x_flat']:.2f} mm); then **back off φ/4** "
       f"(nominal {pl['backoff_deg']:.0f}°). This sets 0.75 of the travel of *these* springs, where DIN 2093 "
       f"specifies the force, so the h0 spread of real springs does not change the preload. Contact is felt at "
       f"about 20 N, i.e. {x20*1000:.0f} µm ≈ {d_con:.0f}° late: φ/4 is then {d_con/4:.0f}° short, which sets the "
       f"pocket {(pocket_force(pl['x_set'] + x20/4) - pocket_force(pl['x_set']))/pocket_force(pl['x_set'])*100:.0f} "
       f"% high (W15).")
    seq = pl["seq"]
    pr(f"- **Two passes (W15):** each pocket set later lifts the flange and unloads the ones before (loop ≈ 75 "
       f"µm/kN, **assumption**). One crosswise pass ends at **{seq[0][0]:.0f} N** ({seq[0][1]:.0f}–{seq[0][2]:.0f} "
       f"N per pocket) instead of {F_set:.0f} N. A **second pass** right after it, in the same order, uses the φ "
       f"written down in pass 1: turn to flat, back off φ/4 (no contact needed) → **{seq[1][0]:.0f} N** "
       f"({seq[1][1]:.0f}–{seq[1][2]:.0f} N per pocket) → {ok(seq[1][0] >= 0.98 * F_set)}.")
    nom = [pl["x_flat"] * n / NS for n in (5, 6, 7)]
    pr(f"- **A wrong stack (W7) is not detectable by φ:** with contact uncertain by ±{d_con:.0f}° "
       f"(±{d_con/pl['phi_flat']*100:.0f} %), a missing spring or a flipped end spring (5 series units, φ ≈ "
       f"{nom[0]/PITCH['M6']*360:.0f}°) or an extra spring (7 units, {nom[2]/PITCH['M6']*360:.0f}°) cannot be told "
       f"from the spread of correct stacks. So the manual **counts** instead: exactly {NS * NP} springs are counted "
       f"into a dish first and none may be left over, and each stack is built from **3 lens pairs** (two springs "
       f"touching at their outer edges, hollow inside, which are symmetric, so the pairs "
       "cannot be stacked wrong). The φ window " + f"{pl['phi_lo']:.0f}–{pl['phi_hi']:.0f}° only catches gross "
                                                   f"errors (two springs wrong, a crossed "
       "thread). The method tolerates one wrong pocket: it still sets 0.75 of that pocket's own travel, and after "
       "the full settling sum the total is "
       + ", ".join(f"{F:.0f} N with {n} units" for n, F in pl[
           "wrong"]) + f" (required {pl['req']:.0f}) → {ok(min(F for _, F in pl['wrong']) >= pl['req'])}.")
    pr(f"- **Assembly (V17, W7c):** the set screws start **1 mm proud**: screwed in flush with the flange top, then "
       f"**backed out one full turn** (pitch {PITCH['M6']} mm). Pocket slack {pl['slack_nom']:.2f} mm nominal, "
       f"{pl['slack_min']:.2f}–{pl['slack_max']:.2f} mm at the tolerance corners (DIN 2093 group 1 l0 +0.10/−0.05 "
       f"per spring, plunger ±0.25, printed flange height ±0.1): nothing is pre-compressed while the flange is "
       f"flipped → {ok(pl['slack_min'] > 0.1)}, and first contact comes after "
       f"**{pl['turns_lo']:.1f}–{pl['turns_hi']:.1f} turns**. Engagement at the start {J1['setscrew_L'] - 1.0:.0f} "
       f"mm of {ins.L} mm insert.")
    pr("- Set-screw access from the top of the flange: **the L1 adapter (module 2) keeps 9 × Ø6 access holes over "
       "the pockets** (3 mm hex key).\n")

    # ============================================================ 4 settling sum
    pr("## 4. Settling of the whole preload loop (lessons B3, review W5)\n")
    pr("| Element | Stress | Length | Creep | Bedding |")
    pr("|---|---|---|---|---|")
    for name, s_, L, cr, bed in pl["rows"]:
        pr(f"| {name} | {s_} | {L} | {cr*1000:.0f} µm | {bed*1000:.0f} µm |")
    pr(f"| **Total (no credit for the re-sets)** | | | | **{pl['settle']*1000:.0f} µm** |")
    pr(f"| Still to come after the 48 h re-set ({CREEP_LATE:.0%} of the creep + thermal; bedding is over) | | | | "
       f"**{pl['settle_late']*1000:.0f} µm** |")
    pr(f"\nThe upper washer face (Z 84) is printed on support. As printed it beds by 50–150 µm (review W5, here "
       f"{BED_SUPPORT_RAW*1000:.0f} µm); the manual **laps it** with 240-grit paper on the flat bed face of P12 and "
       f"checks it with the depth rod at 6 points (equal within 0.05), which leaves {BED_SUPPORT*1000:.0f} µm "
       f"(**assumption**). Preload per spring tolerance case (set at 0.75 of the actual travel, section 3):\n")
    pr("| Springs | h0 | t | Set | After the full sum | After the 48 h re-set | Face not lapped | Required | Verdict |")
    pr("|---|---|---|---|---|---|---|---|---|")
    for name, h0, t, Fs, Fd, Fl, Fr in pl["cases"]:
        pr(f"| {name} | {h0:.3f} | {t:.3f} | {Fs:.0f} N | {Fd:.0f} N | {Fl:.0f} N | {Fr:.0f} N | {pl['req']:.0f} N "
           f"| {ok(Fd >= pl['req'] and Fl >= pl['req'])} |")
    pr(f"\nNominal margin {pl['F_settled']/pl['req']:.2f}×, worst {pl['F_settled_worst']/pl['req']:.2f}× with no "
       f"re-set credit; the worst springs tolerate **{pl['tol_settle']*1000:.0f} µm** before 594 N, against "
       f"{pl['settle']*1000:.0f} µm summed. Not lapping costs this margin (worst {pl['F_raw_worst']:.0f} N → "
       f"{ok(pl['F_raw_worst'] >= pl['req'])}), so **lapping is a required step**. The 48 h re-set restores the set "
       f"point (worst {pl['F_late_worst']:.0f} N afterwards → {ok(pl['F_late_worst'] >= pl['req'])}); the 4-week "
       f"re-set takes most of the rest. Ratio of travel to the settling sum (B2): {pl['x_set']/pl['settle']:.1f}× → "
       f"{ok(pl['x_set'] >= 3 * pl['settle'])}; after the 48 h re-set {pl['x_set']/pl['settle_late']:.1f}×. Creep "
       f"factor φ = 1 (**assumption**).")
    A_hf_ = housing_face_area()
    mean_p = F_set / A_hf_
    pr(f"- **Washer dishing (W5):** both printed faces lie outboard of the ball circle (r 25), so the steel housing "
       f"washers tilt by ≈ 2 mrad and load the inner edge of each face more. Upper bound: a triangular pressure, "
       f"peak 2 × the mean {mean_p:.2f} = {2*mean_p:.2f} MPa (sustained {P_SUST:.0f}) → {ok(2 * mean_p <= P_SUST)}. "
       f"The extra edge creep is inside the housing-span row (elastic strain × φ at the peak would add "
       f"{(2*mean_p - mean_p)/E_P*1.0*1000:.1f} µm over a 1 mm deep zone).\n")

    # ============================================================ 5 housing span, 6808, journal
    pr("## 5. Housing in the preload loop, floating 6808, journal fit, run-out (review V1, V2, V5, W5, W6, W10, W11)\n")
    A_hf = housing_face_area()
    pr(f"- **The printed housing carries the preload** (V2, option B). Both washer faces are full annuli r "
       f"{P.cad('seat_6808')/2:.2f}–30.15 ({A_hf:.0f} mm²): {F_set/A_hf:.2f} MPa sustained (allow {P_SUST:.0f}) → "
       f"{ok(F_set/A_hf <= P_SUST)}, counted in section 4.")
    pr("- Print P10 **top face down**: the lower face (Z 75) is a top surface; the upper face (Z 84) is printed on "
       "**build-plate support** and then **lapped** (section 4).")
    g_lo = Z_LOOP["rad"][0] - Z_LOOP["lo_face"]
    g_up = Z_LOOP["up_face"] - Z_LOOP["rad"][1]
    sb = P.cad("seat_6808") + P.PRINT["hole_bias"]
    sbs = P.PRINT["hole_scatter"]
    c_o = (sb - sbs - 52.0, sb + sbs - 52.0)
    pr(f"- **6808 outer ring: plain slide bore, axially free (v3.3, W5/W6/W11).** v3.2 held the outer ring in crush "
       f"ribs and bonded the inner ring, so the 6808 was fixed axially at both rings: once the lower stack settles "
       f"(shoulder, lower 51108, lower face: ≈ 25 µm) the rotor moves against the housing by more than the "
       f"bearing's axial play (≈ ±0.03 mm for a 61808 with CN clearance, **assumption**) and the deep-groove "
       f"bearing would carry preload in parallel with the thrust pair (lesson B9). The outer ring carries a "
       f"**stationary load** (the belt pull, fixed relative to the housing), which is the textbook case for a loose "
       f"ring: it cannot creep. Bore CAD Ø{P.cad('seat_6808')} prints {sb-sbs:.2f}–{sb+sbs:.2f} → clearance "
       f"{c_o[0]:+.2f} … {c_o[1]:+.2f} mm → {ok(c_o[0] > 0)} (always slides). The belt pull "
       f"({2*PRETENSION['J1S2']:.0f} N) holds the ring against one side; the arm's horizontal inertia loads (a few "
       f"N) never reverse it, so there is no play in use. The axis offset (≤ half the clearance) is static and "
       f"taken by the board calibration. Axial friction of the free ring ≈ 0.3 × 60 N = 18 N, negligible against "
       f"the preload. **No press is needed any more** (no crush ribs, no press ring, no draw bolt: W4, W11 closed).")
    pr(f"- **6808 floats axially:** {g_lo:.1f} mm / {g_up:.1f} mm from the two stationary housing washers (set by a "
       f"printed 1.0 mm horseshoe spacer P12 while the inner-ring bond cures), so no stationary part touches the "
       f"rotating inner ring (CAD check [4]). Housing creep (≤ {(pl['rows'][6][3]+pl['rows'][6][4])*1000:.0f} µm) "
       f"never closes the gaps → {ok(min(g_lo, g_up) - 0.1 >= 0.5)}.")
    jp = P.cad("journal_6808") - P.COMP_ASSUMED["boss"]                     # printed nominal
    sc_ = P.PRINT["boss_scatter"]
    jl = P.cad("journal_51108") - P.COMP_ASSUMED["boss"]
    pr(f"- **Journal, two bands (W6).** Lower band (51108 shaft washer, Z 61.5–{J1['z_band']}): CAD "
       f"Ø{P.cad('journal_51108')} prints {jl-sc_:.2f}–{jl+sc_:.2f} → always slides → {ok(jl + sc_ <= 40.0)}. "
       f"**6808 band (Z {J1['z_band']}–{J1['z_relief']:.0f}): sand-to-fit.** CAD Ø{P.cad('journal_6808')} prints "
       f"{jp-sc_:.2f}–{jp+sc_:.2f}, never loose → {ok(jp - sc_ >= 40.0 - 0.005)}. The user sands it (240-grit "
       f"strip, shoe-shine) until the 6808 itself just slides on: ≤ {0.16:.2f} mm to remove on the diameter, ≈ 5–10 "
       f"min. A slide-fit ring bonded with no centring could cure up to half the clearance off-centre (v3.2: 0.08 "
       f"mm, W6); after sanding the clearance is ≤ 0.02 mm (**assumption**, judged by feel: slides, no rock), so e "
       f"≤ 0.01.")
    rows_te = []
    for lab, e in (("v3.2 bond, no centring", 0.08), ("print concentricity, good", 0.015),
                   ("print concentricity, poor", 0.04),
                   ("v3.3: sanded bond 0.01 + good print", 0.025), ("v3.3 acceptance: hub-ring TIR 0.06", 0.03)):
        m_, s_ = pulley_te(e)
        rows_te.append((lab, e, m_, s_))
    pr("\n  Stage-2 transmission error at the tip from a 120T eccentricity e (two-strand model `belt_te`, lessons "
       "C3; the single-strand value is the bound under drive torque):\n")
    pr("  | Cause | e | TE at the tip, at rest | under torque |")
    pr("  |---|---|---|---|")
    for lab, e, m_, s_ in rows_te:
        pr(f"  | {lab} | {e:.3f} mm | {m_:.2f} mm | {s_:.2f} mm |")
    TIR_ACC = 0.06
    pl["tir_acc"] = TIR_ACC
    pr(f"\n  The TE is once per J1 turn and repeatable, but it is not credited to a calibration (C3). **Acceptance: "
       f"hub-ring run-out ≤ {TIR_ACC} mm TIR** (dial gauge on the smooth ring next to the teeth, deck upside down, "
       f"before the base is closed) → e ≤ {TIR_ACC/2:.2f} mm → {rows_te[-1][2]:.2f} mm at rest → "
       f"{ok(rows_te[-1][2] <= 0.4 * TIP_TARGET)} (≤ 40 % of the {TIP_TARGET} mm target). Lesson A2's 0.05 mm is "
       f"kept as the goal; a poor print (TIR 0.08) fails and the rotor is reprinted. The dial gauge is in the tool "
       f"list (W19).")
    A_b = math.pi * 40.0 * 7.0
    T_b = A_b * 2.0 * 0.020
    pr(f"- Bond: {A_b:.0f} mm² × 2 MPa (epoxy on roughened PETG, **assumption**) × r 20 = {T_b:.0f} N·m vs the "
       f"bearing's friction torque (< 0.05 N·m) → {ok(T_b >= 100 * 0.05)}. Above Z 84 the journal is relieved to "
       f"Ø{J1['journal_relief']} (insert bulge).")
    V_gap = math.pi * 40.0 * 3.0 * 0.01
    pr(f"- **Order and glue (V20, W10).** Lower 51108 onto the shoulder; the 1.0 mm horseshoe P12 on its top "
       f"washer; then the 6808, with **non-sag (paste) 2-part epoxy** spread thinly in the **upper 3 mm of its bore "
       f"only** (about a 3 mm bead, ≈ 0.03 ml; a 0.01 mm film needs only ≈ {V_gap:.0f} µl), slid down the sanded "
       f"band onto the horseshoe. The journal enters the dry lower end of the bore first and wipes the excess "
       f"**up**, where it is visible and wiped off dry (no solvent near the seal). A collar of PTFE tape on the "
       f"lower washer around the journal catches any drop. Cure 24 h, pull the horseshoe out sideways. Only then "
       f"does the housing go over the outer ring (slide fit, by hand).\n")

    # ============================================================ 6 housing on 3 studs
    pr("## 6. J1 bearing housing on 3 levelling studs (asymmetric), thumb-wheels, torque keys, squaring\n")
    rs = J1["r_station"] / 1000
    m1, _ = resultant(l1_masses("Al tube 16x1 (design, D21)"))
    m2, _ = resultant(l2_masses("Al tube 16x1 (design, D21)"))
    W = (m1 + m2 + 0.35 + 0.24) * G                  # arm + rotor/flange 0.35 kg (**assumption**) + 2 × 51108 (R20)
    F_belt = 2 * PRETENSION["J1S2"]
    z_belt, z_st = GEO["z_belt2_j1"], sum(STATION_Z["lobe"]) / 2 / 1000
    M_belt_h = F_belt * (z_st - z_belt)
    M_push = 20.0 * (L1 + L2)
    cases = [("static (arm stretched + belt)", W, pl0["M_static"] + M_belt_h, F_belt),
             ("misuse: + 20 N push at the head", W, pl0["M_static"] + M_belt_h + M_push, F_belt + 20.0)]
    pr(f"Stations at r {J1['r_station']:.0f}, at " + "/".join(f"{a:.0f}" for a in J1["station_ang"])
       + f"° (v3.3: not 120° apart, so the housing fits one way only: W16). Station forces solved for a 3-point "
         f"support with these angles, moment in any direction. W = {W:.1f} N incl. the bearings.\n")
    pr("| Case | Moment | Max down per station | Max lift per station | Lateral |")
    pr("|---|---|---|---|---|")
    lift, down = {}, {}
    for name, w, M, Fl in cases:
        dn, up = station_loads(w, M)
        lift[name], down[name] = up, dn
        pr(f"| {name} | {M:.2f} N·m | {dn:.0f} N | {up:.0f} N | {Fl:.0f} N |")
    x_cl = pl["clamp_x"]
    F_cl = disc_spring_force(x_cl / 2, CS.De, CS.Di, CS.t, CS.h0)
    lift_st = lift["static (arm stretched + belt)"]
    pl["F_clamp"] = F_cl
    pr(f"\n- **Station stack (bottom to top):** recess floor → **thumb-wheel P14** (a printed knurled "
       f"Ø{J1['wheel_d']:.0f} ring, {J1['wheel_ribs']} ribs, pressed over a plain M4 nut: the steel nut carries the "
       f"load, the PETG ring only turns it) → DIN 9021 → **lobe** → DIN 9021 → 2 × DIN 2093 {CS.De:g} × {CS.Di:g} × "
       f"{CS.t:g} dome to dome → DIN 125 → top nut. Top nut to **flat, then back off 45°** → {x_cl:.3f} mm "
       f"({x_cl/(2*CS.h0)*100:.0f} % of flat) → **{F_cl:.0f} N** per station. Static lift {lift_st:.0f} N → margin "
       f"{F_cl/max(lift_st,1):.1f}× → {ok(F_cl >= 2 * lift_st)}.")
    # N*m: 7 mm spanner held at its head with two fingers (**assumption**, W13)
    T_grip = 0.3
    F_grip = T_grip / (0.2 * 0.004)
    A9021 = math.pi / 4 * (12.0 ** 2 - 4.5 ** 2)
    pr(f"- **Grip rule (B11, W13):** 'flat' on the top nut is felt with the spanner held at its head between two "
       f"fingers (≈ {T_grip} N·m → {F_grip:.0f} N → {F_grip/A9021:.1f} MPa under the DIN 9021, short-term "
       f"{P_SHORT:.0f} → {ok(F_grip/A9021 <= P_SHORT)}); a full-hand 2 N·m would give {2.0/(0.2*0.004)/A9021:.0f} "
       f"MPa, which the manual forbids. The rod goes in **by hand, fingers on the rod, until the first resistance** "
       f"(bottomed on a {STATION_Z['hole_floor']-STATION_Z['boss_bot']:.0f} mm skin: a boss under the plate, W13).")
    T_stall_full = NEMA17_HOLD * 1.0 * N1 * 0.9
    R_HOLE = J1["r_core"] + 1.5                                    # plate hole around the core (CAD)
    key_ov = J1["r_core"] + J1["key_out"] - R_HOLE                # radial overlap of key and slot wall (bearing width)
    r_key = (R_HOLE + key_ov / 2) / 1000
    key_h = J1["key_z"][1] - J1["key_z"][0]
    # N*m, upper bound of the stop peaks (section 7 table, review: 7.3-8.5)
    T_stop_peak = 9.0
    F_key = T_stop_peak / (2 * r_key)
    p_key = F_key / (key_h * key_ov)
    T_fr = 2 * r_key * (P_SHORT * key_h * key_ov)           # key capacity at the short-term bearing limit
    pl["T_fr"] = T_fr
    pr(f"- **Torque keys (W8):** the stop torque no longer relies on friction (v3.2: 1.2–1.75× at μ 0.2–0.3 against "
       f"A1's 3×). Two **keys** on the "
       f"housing core at " + "/".join(f"{a:.0f}" for a in J1[
           "key_ang"]) + f"° (diametral, {J1['key_w']:.0f} wide × {key_h:.0f} high, {key_ov:.1f} mm bearing "
                         f"overlap) slide in "
       "radial slots in the plate hole. Being opposite each other they take the torque as a **couple** (no net side "
       "force). They constrain two freedoms, the rotation and the shift across the key line; the shift along it "
       "stays with the friction (E12: no redundancy, the studs stay in "
       "clearance holes). Stop peak ≤ " + f"{T_stop_peak:.0f} N·m → {F_key:.0f} N per key → {p_key:.1f} MPa "
                                          f"(short-term {P_SHORT:.0f}) → {ok(p_key <= P_SHORT)}; capacity "
                                          f"{T_fr:.0f} N·m = {T_fr/T_stall_full:.0f}× the full-current stall → "
                                          f"{ok(T_fr >= 3 * T_stall_full)}. Slot clearance (≤ 0.3 mm) only lets the "
                                          f"housing turn ≤ 7 mrad, which moves the stops, not the joint angle. The "
                                          f"keys slide vertically, so squaring is unaffected.")
    F_stud = T_stall_full / (J1["n_station"] * rs)
    pr(f"- PETG under the DIN 9021 washers: {F_cl/A9021:.1f} MPa sustained (allow {P_SUST:.0f}) → "
       f"{ok(F_cl/A9021 <= P_SUST)}. Spring-maintained clamp (B1).")
    lever = (J1["r_station"] - J1["r_core"]) / 1000
    Wl = J1["lobe_w"] / 1000 * (J1["lobe_t"] / 1000) ** 2 / 6
    s_l_st = down[cases[0][0]] * lever / Wl / 1e6
    s_l_mu = down[cases[1][0]] * lever / Wl / 1e6
    pr(f"- Lobe bending ({J1['lobe_w']:g} × {J1['lobe_t']:g}, lever {lever*1000:.0f} mm): static {s_l_st:.1f} MPa "
       f"(sustained {P_SUST:.0f}), misuse {s_l_mu:.1f} MPa (short-term {P_SHORT:.0f}) → "
       f"{ok(s_l_st <= P_SUST and s_l_mu <= P_SHORT)}.")
    ins_up = max(lift["misuse: + 20 N push at the head"], 0)
    t_s, t_m = insert_tau(max(lift_st, 0) + 1e-9, "M4"), insert_tau(ins_up + 1e-9, "M4")
    pr(f"- Stud insert (M4, 5.7 mm): the clamp is internal to the stud; net static lift {max(lift_st,0):.0f} N → "
       f"{t_s:.2f} MPa (allow {TAU_Z_SUST:.1f}); misuse {ins_up:.0f} N → {t_m:.2f} MPa (short-term "
       f"{TAU_Z_SHORT:.1f}) → {ok(t_s <= TAU_Z_SUST and t_m <= TAU_Z_SHORT)}. Stud = M4 threaded rod (DIN 976) cut "
       f"to **{STATION_Z['rod_L']:.0f} mm**, Loctite 243, bottomed (hole floor Z {STATION_Z['hole_floor']:.0f}): "
       f"the rod top is always at Z {STATION_Z['rod'][1]:.0f}.")
    nut_bot = STATION_Z["lobe"][0] - STATION_Z["washer_t"] - STATION_Z["nut_h"]
    top_nut_top = STATION_Z["lobe"][1] + STATION_Z["washer_t"] + 2 * CS.l0 + STATION_Z["din125_t"] + STATION_Z["nut_h"]
    dn_mm, up_mm = nut_bot - STATION_Z["recess_floor"], STATION_Z["rod"][1] - top_nut_top
    _p = [(J1["r_station"] * math.cos(math.radians(a)),
           J1["r_station"] * math.sin(math.radians(a))) for a in J1["station_ang"]]
    _area2 = abs((_p[1][0] - _p[0][0]) * (_p[2][1] - _p[0][1]) - (_p[2][0] - _p[0][0]) * (_p[1][1] - _p[0][1]))
    # smallest altitude of the station triangle
    h_min = min(_area2 / math.dist(_p[(i + 1) % 3], _p[(i + 2) % 3]) for i in range(3))
    lev = h_min                                                              # mm of height per rad of tilt (worst axis)
    slope = 6.7
    # lobe top above the plate top (Z 87)
    pl["lobe_above"] = STATION_Z["lobe"][1] - 87.0
    pr(f"- **Height (W12):** set all three thumb-wheels so that each **lobe top is {pl['lobe_above']:.1f} mm above "
       f"the plate top** (depth rod, ±0.1): this puts the 120T band on the 30T band. One wheel turn = {PITCH['M4']} "
       f"mm. **Squaring range:** lever = smallest triangle altitude {lev:.0f} mm; range +{up_mm:.1f} / −{dn_mm:.1f} "
       f"mm → +{up_mm/lev*1000:.1f} / −{dn_mm/lev*1000:.1f} mrad vs the worst plate slope {slope} mrad → "
       f"{ok(min(up_mm, dn_mm)/lev*1000 >= slope)}.")
    tc = tram_coeffs()
    pl["tram"] = tc
    rt = J1["tram_r"]
    gA = tram_solve(1.0, 0.0)
    gB = tram_solve(0.0, 1.0)
    A_acc = J1["tram_tilt"] / math.hypot(*gA)
    B_acc = J1["tram_tilt"] / math.hypot(*gB)
    pl["tram_A_acc"], pl["tram_B_acc"] = A_acc, B_acc
    # T-section 26 × 5 flange + 5 × 20 web (P11), mm^4 (approx.)
    I_arm = 26 * 5 ** 3 / 12 + 26 * 5 * 7.0 ** 2 + 5 * 20 ** 3 / 12 + 5 * 20 * 5.5 ** 2
    c_arm = 132 ** 3 / (3 * E_P * I_arm)
    pr(f"- **Squaring (V3, W2, W3).** The **dial gauge** (0.01 mm, already on the shopping list) is clamped in P15 "
       f"on an M8 post hanging from the stiff **tram arm P11** (T-section, {c_arm:.3f} mm/N at r {rt:.0f}; v3.2's "
       f"flat bar: 0.91 mm/N). It reads the **Go board** in its playing position "
       f"(the plane the stones are placed on) at J1 = " + ", ".join(f"{j:+.0f}°" for j in J1["tram_j1"])
       + f" (m1, m2, m3). The gauge force changes by < 0.1 N between readings → < {0.1*c_arm*1000:.0f} µm; the "
         f"static sag is the same at every angle and cancels; no cosine error. With **A = m1 − m3** and **B = 2 m2 "
         f"− m1 − m3**, turn each thumb-wheel by the ribs below (clockwise seen from above = lower; negative = "
         f"counter-clockwise = raise): loosen the top nut one turn, turn the wheel, re-clamp (flat − 45°).\n")
    pr("| Station (deg from +X) | mm lowered per 1 mm of A | per 1 mm of B | Wheel ribs per 0.1 mm of A | per 0.1 "
       "mm of B |")
    pr("|---|---|---|---|---|")
    for a_, p_mm, q_mm, p_deg, q_deg, p_r, q_r in tc:
        pr(f"| {a_:.0f} | {p_mm:+.3f} | {q_mm:+.3f} | {p_r:+.1f} | {q_r:+.1f} |")
    r1 = tram_selftest(ang_err=0.0)
    r3 = tram_selftest(ang_err=3.0)
    g0 = math.hypot(4.0e-3, -3.0e-3)
    k_red = r3 / g0
    n_pass = 1
    while slope * 1e-3 * k_red ** n_pass > J1["tram_tilt"]:
        n_pass += 1
    pl["tram_passes"] = n_pass
    pr(f"\n- Self-test (D4): a synthetic 5 mrad tilt is removed to {r1:.1e} rad with exact angles. With each J1 "
       f"position off by up to ±3° (spots marked with a ruler, ±9 mm at r {rt:.0f}) one pass leaves ≤ "
       f"{k_red*100:.0f} % of the tilt, so the worst plate slope ({slope} mrad) needs **{n_pass} passes** to reach "
       f"{J1['tram_tilt']*1000:.1f} mrad → {ok(n_pass <= 3)}. **Acceptance: |A| ≤ {A_acc:.2f} mm and |B| ≤ "
       f"{B_acc:.2f} mm** (≤ {J1['tram_tilt']*1000:.1f} mrad per axis: quill XY error ≤ "
       f"{J1['tram_tilt']*math.sqrt(2)*110:.2f} mm at 110 mm extension, tip height ≤ "
       f"{J1['tram_tilt']*math.sqrt(2)*(L1+L2)*1000:.2f} mm, taken by the sprung quill). Gauge resolution 0.01 mm → "
       f"{0.01*math.hypot(*gB)*1000:.2f} mrad → {ok(0.01*math.hypot(*gB) <= J1['tram_tilt']/3)}.")
    rib_mm = PITCH["M4"] / J1["wheel_ribs"]
    pr(f"- Resolution of the wheel: one rib = {360/J1['wheel_ribs']:.0f}° = {rib_mm*1000:.0f} µm; rounding to the "
       f"nearest rib leaves ≤ ½ rib per station → {rib_mm/2/lev*1000:.2f} mrad → "
       f"{ok(rib_mm/2/lev <= J1['tram_tilt']/2)}.")
    Il = J1["lobe_w"] * J1["lobe_t"] ** 3 / 12
    k_l = 3 * E_P * Il / (lever * 1000) ** 3                                 # N/mm, one lobe
    dF = max(station_loads(0.0, pl0["M_static"]))                            # moment only, actual station angles
    th_v = dF / k_l / h_min
    tip_v = th_v * (L1 + L2) * 1000
    pr(f"- **Tilt variation with J1 (R13):** the static moment ({pl0['M_static']:.2f} N·m) rotates over the "
       f"stations: ΔF ±{dF:.0f} N on a lobe of {k_l:.0f} N/mm → smallest triangle altitude {h_min:.0f} mm → "
       f"±{th_v*1000:.2f} mrad → **±{tip_v:.2f} mm tip height** (pose-dependent, repeatable; budget ≤ 1/4 of the "
       f"{TIP_TARGET} mm target → {ok(tip_v <= TIP_TARGET/4)}). Mostly a height error, which the sprung quill "
       f"absorbs.\n")

    # ============================================================ 7 hard stops
    pr("## 7. Hard end stops (J1 −60° / +170°)\n")
    J_arm = arm_inertia()
    PAD = P.PAD
    tf, S, ks, E_r = pad_model()
    A_pad = PAD.w * PAD.h
    rst = J1["r_stop"] / 1000
    # rubber non-linearity on the peak force above ~20 % strain (**assumption**, review V8d)
    NL = 1.5
    pr(f"- Pad: **{PAD.w:g} × {PAD.h:g} × {PAD.t:g} mm rubber, Shore A 60**, in a {PAD.recess:g} mm pocket, "
       f"**{tf:g} mm free** (the pocketed part is confined and taken as rigid; V8b). v3.2: each pad face lies on "
       f"the **radial plane** the dog face meets at the stop, so the faces close flat, not as a wedge (V8a); block "
       f"r {J1['block_r'][0]}–{J1['block_r'][1]}, Z {J1['block_z'][0]}–{J1['block_z'][1]}: pocket walls ≥ 1.2 mm "
       f"(V8c). Shape factor on the free length {S:.2f}, E {E_r[0]}–{E_r[2]} MPa (**assumption**) → k ≈ {ks[0]:.0f} "
       f"/ **{ks[1]:.0f}** / {ks[2]:.0f} N/mm; peak forces × {NL} for the non-linear rise.")
    cases = [("powered hit at full J1 speed", 0.5 * J_arm * MOTION["w1"] ** 2, NEMA17_HOLD * 0.5 * N1 * 0.9),
             ("unpowered arm swung by hand, 2 rad/s (R16)", 0.5 * J_arm * 2.0 ** 2, 0.0)]
    pr(f"\nArm inertia about J1 (stretched, incl. reflected rotor) {J_arm:.3f} kg·m². Limits: dowel bearing "
       f"{P_SHORT:.0f} MPa, pad strain 50 % of the free length, buckling of the free length (below), stop torque ≤ "
       f"the key capacity ({T_fr:.0f} N·m, section 6).\n")
    pr("| Case | Energy | k (N/mm) | Peak force (× 1.5) | Strain (free) | Peak torque | Dowel bearing | Verdict |")
    pr("|---|---|---|---|---|---|---|---|")
    worst_x, T_max = 0.0, 0.0
    for name, E, Tm in cases:
        for k in ks:
            F = math.sqrt(2 * E * k * 1000)
            x = F / k
            Fp = NL * F
            T = Fp * rst + Tm
            p = T / (J1["r_joint"] / 1000) / J1["n_dowel"] / (J1["d_dowel"] * J1["dowel_in"])
            good = p <= P_SHORT and x / tf <= 0.5 and T <= T_fr
            worst_x, T_max = max(worst_x, x), max(T_max, T)
            pr(f"| {name} | {E:.3f} J | {k:.0f} | {Fp:.0f} N | {x/tf*100:.0f} % | {T:.1f} N·m | {p:.1f} MPa | "
               f"{ok(good)} |")
    t_min = min(PAD.w, PAD.h)
    eps_free = math.pi ** 2 * t_min ** 2 / (12 * tf ** 2)
    L_b = tf - PAD.pin_out
    eps_pin = math.pi ** 2 * t_min ** 2 / (12 * L_b ** 2)
    eps_max = worst_x / tf
    pr(f"\n- **Buckling (W14):** the pad is a short column, fixed in its pocket and held by friction on the dog "
       f"face. Free length {tf:g} on a {t_min:g} mm section: critical strain ≈ π²t²/(12 L²) = {eps_free:.2f} "
       f"against {eps_max:.2f} in the worst case → {ok(eps_free >= 1.3 * eps_max)}. v3.3: a **Ø{PAD.pin_d:g} steel "
       f"pin** pressed {PAD.pin_in:g} mm into the block behind the pocket runs up the pad's axis and guides its "
       f"root {PAD.pin_out:g} mm beyond the block face (the pad is pierced with an awl). Buckling length {L_b:g} mm "
       f"→ {eps_pin:.2f} → {ok(eps_pin >= 1.3 * eps_max)}. The pin tip stays {tf - worst_x - PAD.pin_out:.1f} mm "
       f"clear of the dog at the worst deflection → {ok(tf - worst_x - PAD.pin_out >= 1.0)}.")
    pr(f"- Bare PETG on PETG (4000 N/mm) would give {math.sqrt(2*cases[0][1]*4e6):.0f} N → pads are required. Worst "
       f"pad deflection {worst_x:.1f} mm vs {tf:g} mm free: the dog never reaches the block → "
       f"{ok(worst_x < tf - 0.5)} (CAD check [7]).")
    pr(f"- Continuous stall at full current against a stop ({T_stall_full:.1f} N·m, StallGuard not relied on): "
       f"carried by the torque keys (section 6). Pad pressure {T_stall_full/rst/A_pad:.1f} MPa. The stage-2 belt is "
       f"the weak link in that fault (≈ 5× its working tension); the firmware's 50 % current limit protects it.\n")
    pl["stop_x"] = worst_x

    # ============================================================ 8 motor hanger
    pr("## 8. Motor hanger: belt tension retention (review F20, R10, V9), jack screws (V24) and the stage-2 pull "
       "jack (W1)\n")
    s1 = design()["J1 stage 1 (motor -> intermediate)"]
    F1 = 2 * PRETENSION["J1S1"]
    ang = math.radians(-110.0)
    fx, fy = F1 * abs(math.cos(ang)), F1 * abs(math.sin(ang))
    Lh = 50.5
    span = s1[3]
    phi = 1.0
    t1, _ = peak_torques()
    Tm1 = (t1 + 0.10) / (N1 * 0.9)
    Fe1 = Tm1 / (pd(s1[0]) / 2000)
    T_req = Fe1 / 2 + 5.0
    keep_req = T_req / PRETENSION["J1S1"]
    pr(f"Requirement (lesson C2): stage-1 slack side ≥ 5 N at peak dynamic motor torque ({Tm1*1000:.0f} mN·m → "
       f"effective pull {Fe1:.1f} N) → tension ≥ {T_req:.1f} N = **{keep_req*100:.0f} % of the "
       f"{PRETENSION['J1S1']:.0f} N set**. Creep factor φ {phi} (**assumption**). Box 53 × 53, wall 3.5, windows "
       f"(×0.6 on I); web-post shear (Vierendeel) taken equal to the bending deflection; root joint + slot clamp "
       f"0.2 µm/N (**assumptions**, R10).\n")
    pr("| Hanger | EA belt | c_belt | c_hanger | Tension kept | Verdict |")
    pr("|---|---|---|---|---|---|")
    keeps = []
    for name, Iw, Is, box in (("v2: two legs 4 × 36 (rejected)", 2 * 36 * 4 ** 3 / 12, 2 * 4 * 36 ** 3 / 12, False),
                              ("v3: closed box 53 × 53", 0.6 * (53 ** 4 - 46 ** 4) / 12,
                               0.6 * (53 ** 4 - 46 ** 4) / 12, True)):
        dx = fx * Lh ** 3 / (3 * E_P * Iw)
        dy = fy * Lh ** 3 / (3 * E_P * Is)
        d_u = dx * abs(math.cos(ang)) + dy * abs(math.sin(ang))
        c_m = (2 * d_u if box else d_u) / F1 + 0.0002
        for EA in (12000.0, 30000.0, 50000.0):
            c_b = span / (2 * EA)
            keep = (c_b + c_m) / (c_b + c_m * (1 + phi))
            if box:
                keeps.append(keep)
            pr(f"| {name} | {EA/1000:.0f} kN | {c_b*1000:.2f} µm/N | {c_m*1000:.2f} µm/N | {keep*100:.0f} % | "
               f"{ok(keep >= keep_req)} |")
    pr(f"\n- The box passes C2 at every EA, but only by {(min(keeps)-keep_req)*100:.0f} points at the stiff-belt "
       f"end. **Jack screws** (V24): on each hanger bolt an M4 push screw in a nut-trap lug on the plate top bears "
       f"on the bolt head. Tensioning is one-handed (turn the screw, read the pluck, tighten the bolts), the screw "
       f"stays in contact and carries the belt pull in steel, and the 24 h re-tension is a quarter turn. Disc "
       f"springs under the slot-bolt heads stay (head → DIN 125 → 2 springs → DIN 9021 → plate; V13).")
    F2 = 2 * PRETENSION["J1S2"]
    A_head = math.pi / 4 * (9.0 ** 2 - 4.5 ** 2)
    # nut face (hex 7 A/F) on the trap wall, minus the screw hole
    A_trap = math.sqrt(3) / 2 * 7.0 ** 2 - math.pi / 4 * 4.5 ** 2
    pr(f"- **Stage 2: pull jack from outside (W1).** v3.2's axle push screw lay on the J1 → axle line: its head "
       f"ended inside the J1 housing and no key could reach it (the CAD drew it without a head). v3.3: a printed "
       f"**yoke P13** sits on the plate top under the upper DIN 9021 of the axle, with a wall on the motor side "
       f"holding an M4 nut; an **ISO 4762 M4 × 25** passes a fixed lug further out and pulls the yoke (and the "
       f"axle) away from J1, head outside, key along the free plate top. Worst case the screw carries the whole "
       f"stage-2 pull {F2:.0f} N (stage 1 slack): head on a DIN 125 {F2/A_head:.1f} MPa, nut in its trap "
       f"{F2/A_trap:.1f} MPa, yoke bore on the rod {F2/(8*3):.1f} MPa (sustained {P_SUST:.0f}) → "
       f"{ok(max(F2/A_head, F2/A_trap, F2/24) <= P_SUST)}. Tensioning: loosen the upper axle nut a quarter turn, "
       f"turn the pull screw to the pluck frequency, re-tighten. The CAD now draws every jack screw with its head "
       f"and checks a key path.\n")

    # ============================================================ 9 cable twist
    pr("## 9. Cable twist below J1 (review F8, lessons E5)\n")
    span_deg = J1["stop_deg"][1] - J1["stop_deg"][0]
    Lmin = (span_deg / 2) / 300.0 * 1000
    pr(f"Hard-stop span {span_deg:.0f}° (±{span_deg/2:.0f}°). At ≤ 300°/m the cable needs **≥ {Lmin:.0f} mm of free "
       f"length** below the rotor bore: a loose helix (2 turns, Ø≈ 60) in a guide cup clear of the stage-1 belt, "
       f"set up at J1 ≈ +55°. The vacuum hose shares the bore: its bend radius and torsion are checked with module "
       f"2's routing (docs/design/90 open question).\n")

    # ============================================================ rules
    pr("## 10. Rules from this analysis\n")
    for i, rr in enumerate([
        "J1 radial bearing **6808**, floating axially between the thrust washers (≥ 1 mm each side); **outer ring "
        "in a plain slide bore** (stationary load, axially free: no parallel load path); **inner ring on a "
        "sand-to-fit band, epoxy-bonded** (paste epoxy, upper 3 mm of the bore); no press.",
        f"Rotor joint: 6 × M4 standard-length inserts + **3 × Ø{J1['d_dowel']:.0f} dowels** on r 14.5; ISO 7380-2 "
        f"M4 × 20 with 1 DIN 125 in individual counterbores, {T_tight} N·m.",
        f"Preload pockets: {NP} × (Ø6 × 6 plunger + **{NS} springs** + **M6 × {J1['setscrew_L']:.0f} flat-point** "
        f"set screw in an M6 short insert); count 54 springs, build each stack from 3 lens pairs, start the screws "
        f"1 mm proud; contact → flat → back off φ/4, then a second pass (flat → φ/4); re-set at 48 h and 4 weeks.",
        "The printed housing carries the preload on two full-width faces; the upper face is printed on support and "
        "**lapped flat**.",
        "J1 housing on 3 bottomed M4 rods (Loctite 243) at asymmetric angles, in clearance holes; lower nut = "
        "thumb-wheel P14, spring clamp flat − 45°; two diametral torque keys; squared with the dial gauge on the Go "
        "board (two passes).",
        "Hard stops: pad faces on the radial contact planes; pads in pockets with ≥ 1.2 mm walls, Ø2 core pin; stop "
        "torque on the torque keys.",
        "Motor hanger: closed box, push jack screws, disc springs under the slot bolts; axle: pull jack from "
        "outside; re-tension stage 1 after 24 h.",
        "Pulley run-out ≤ 0.06 mm TIR on the hub ring (dial gauge) before the base is closed.",
        f"Cable free length below J1 ≥ {Lmin:.0f} mm.",
        "Every element of a preload loop gets a row in the settling sum (B3); spring tolerances are evaluated, not "
        "just nominal values (B7).",
    ], 1):
        pr(f"{i}. {rr}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("\n".join(out) + "\n")
    if not quiet:
        print("\n".join(out))
    return pl
    return pl


if __name__ == "__main__":
    main()
