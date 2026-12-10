"""Module 2 (link L1 + elbow J2) engineering calculations, plus the whole-arm
dynamics, stiffness and accuracy budget that module 2 decides.

Rev 2 (2026-11-24): incorporates the independent review (docs/reviews/REVIEW_2026-11-24.md):
full 2-link inverse dynamics (incl. coupling + Coriolis), coupled 2-DOF modes over poses,
belt slack-side checks with per-stage pretension, preload with 4-series spring stacks and a
settling sweep, rotor-joint geometry that fits the bearing journals (6807 at J1 and J2),
exact belt free spans, homing / socket / interface / twist terms in the accuracy budget,
cable twist rates.

Run:  python3 analysis/l1_module.py   -> results/l1_module.md
SI units inside (m, N, kg, rad); the report uses mm, MPa, N*m, deg.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "lib"))
import params as P_  # noqa: E402

from arm_model import L1, L2, l1_masses, l2_masses, resultant, spar_props
from belt_te import transmission_error
from drivetrain import design, pd
from j1_module import disc_spring_force
from materials import AL6060, G, NEMA17_HOLD

OUT = os.path.join(os.path.dirname(__file__), "results", "l1_module.md")
AL = "Al tube 16x1 (design, D21)"
SP = spar_props(AL)
E_AL, G_AL = AL6060["E"], 26e9

# ============================================================== inputs
DT = design()
J1S1, J1S2 = DT["J1 stage 1 (motor -> intermediate)"], DT["J1 stage 2 (intermediate -> J1 hub)"]
J2S1, J2S2 = DT["J2 stage 1 (M2 -> intermediate, on L1 tail)"], DT["J2 stage 2 (intermediate -> J2 hub, along L1)"]
N1 = (J1S1[1] / J1S1[0]) * (J1S2[1] / J1S2[0])          # 18
N2 = (J2S1[1] / J2S1[0]) * (J2S2[1] / J2S2[0])          # 12
X_INT2 = L1 - J2S2[3] / 1000
X_M2 = X_INT2 - J2S1[3] / 1000
# N per strand (review F5: J1 stage 2 raised to 30)
PRETENSION = {"J1S1": 15.0, "J1S2": 30.0, "J2S1": 15.0, "J2S2": 15.0}

GEO = dict(
    spar_y=0.030, spar_free=0.255, socket_comp=1.3,
    k_tors_eff=800.0,           # N*m/rad, L1 torsion with compliant printed bulkheads (review F10 grillage: 695-1040)
    z_belt2_j2=0.124, z_bearing_j2=0.147, z_cup_drop=0.150,
    z_belt2_j1=0.055, z_bearing_j1=0.0795,                # J1: stage-2 belt plane and bearing-pair centre (CAD)
    j1_thrust_r=(0.040 + 0.060) / 4, j2_thrust_r=(0.035 + 0.052) / 4,
    journal_r=0.0175,            # 6807 bore at J1 AND J2 (review F6: J2 changed from 6806 to 6807)
    bore_r=0.009,                # Ø18 cable bore in both rotors
    dowel_r=0.013, d_dowel=0.003, n_dowel=3, dowel_len=0.008,
    insert_r=0.013, insert_od=0.0046,
    l1_if_pcd=0.080,
)
MOTION = dict(w1=1.2, a1=4.0, w2=1.8, a2=6.0)            # 3 s/stone profile (rad/s, rad/s^2)
_DS = P_.DISC_SPRING                                   # single source (review R17)
# J2 pockets (J1 v3.1: analysis/j1_v3.py)
SPRING = dict(De=_DS.De, Di=_DS.Di, t=_DS.t, h0=_DS.h0, n_series=4, backoff=0.15, settle_design=0.12)
ASSUMPTIONS = [
    ("GT2-6 belt axial stiffness EA", "12 / 20 / 30 / 50 kN",
     "generic closed loops can be as low as 10-15 kN; **measure** (hang test)"),
    ("Belt tooth-mesh compliance", "+30 % on belt compliance", "printed pulleys"),
    ("Stepper small-angle stiffness", "T_hold*(pi/2)/1.8 deg; **IHOLD = IRUN = 50 %** (rule)", "NEMA 17 0.40 N*m hold"),
    ("Rotor inertia NEMA 17", "54 g*cm2", ""),
    ("Bearing friction at rest", "thrust mu 0.0013 x preload; 2RS seal 0.02 N*m", ""),
    ("Cable + hose twist torque", "0.05 N*m per joint", ""),
    ("Damping ratio", "0.02 / 0.04 / 0.08", ""),
    ("Motion profile",
     f"J1 {MOTION['w1']} rad/s, {MOTION['a1']} rad/s2; J2 {MOTION['w2']} rad/s, {MOTION['a2']} rad/s2", "3 s/stone"),
    ("Preload settling (creep, bedding-in, thermal)", "0.08-0.14 mm; design value 0.12 mm", "review F1"),
    ("Printed pulley run-out", "0.03 mm (requirement, dial-gauge verified) / 0.05 / 0.15 mm", ""),
    ("Thermal swing between calibrations", "10 K", ""),
    ("Belt mass per length", "7.7 g/m (to verify by weighing)", "affects the pluck frequencies only"),
]


def pocket_force(x):
    """Force (N) of one 4-series disc-spring pocket compressed by x (mm)."""
    return disc_spring_force(max(x, 0) / SPRING["n_series"], SPRING["De"], SPRING["Di"], SPRING["t"], SPRING["h0"])


def j1_preload(n_pockets=8):
    """J1 thrust-pair preload: requirement and pocket forces (single source for l1_module and j1_v3)."""
    m1, mx1 = resultant(l1_masses(AL))
    m2, mx2 = resultant(l2_masses(AL))
    M_static = (mx1 + m2 * L1 + mx2) * G
    M_belt = 2 * PRETENSION["J1S2"] * (GEO["z_bearing_j1"] - GEO["z_belt2_j1"])
    req = 2 * (2 * M_static + M_belt) / GEO["j1_thrust_r"]
    x_set = SPRING["n_series"] * SPRING["h0"] - SPRING["backoff"]
    return dict(M_static=M_static, M_belt=M_belt, req=req, x_set=x_set,
                F_set=n_pockets * pocket_force(x_set),
                F_settled=n_pockets * pocket_force(x_set - SPRING["settle_design"]),
                F_flat=n_pockets * pocket_force(SPRING["n_series"] * SPRING["h0"]))


def free_span(st):
    """Exact free-strand length (m) of an open belt: sqrt(C^2 - (R-r)^2)."""
    R, r, C = pd(st[1]) / 2000, pd(st[0]) / 2000, st[3] / 1000
    return math.sqrt(C * C - (R - r) ** 2)


def peak_torques():
    """Peak J1 / J2 joint torques (N*m) over all poses and motion signs (same model as main() §2)."""
    m1, mx1 = resultant(l1_masses(AL))
    m2, mx2 = resultant(l2_masses(AL))
    r2 = mx2 / m2
    I_L1 = sum(m * x * x for _, m, x in l1_masses(AL)) + 2 * SP["m"] * 0.4 ** 2 / 12 + 0.34 * 0.042 ** 2 / 6
    I2 = sum(m * x * x for _, m, x in l2_masses(AL)) + 2 * SP["m"] * 0.4 ** 2 / 12
    Jr = 54e-7
    h_c = m2 * L1 * r2
    w1, a1, w2, a2 = MOTION["w1"], MOTION["a1"], MOTION["w2"], MOTION["a2"]
    t1m = t2m = 0.0
    for deg in range(27, 163, 3):
        q2 = math.radians(deg)
        M11 = I_L1 + I2 + m2 * L1 ** 2 + 2 * h_c * math.cos(q2) + Jr * N1 ** 2
        M12 = I2 + h_c * math.cos(q2)
        M22 = I2 + Jr * N2 ** 2
        hs = h_c * math.sin(q2)
        for s1 in (1, -1):
            for s2 in (1, -1):
                for v1 in (w1, -w1):
                    for v2 in (w2, -w2):
                        t1m = max(t1m, abs(M11 * s1 * a1 + M12 * s2 * a2 - hs * (2 * v1 * v2 + v2 * v2)))
                        t2m = max(t2m, abs(M12 * s1 * a1 + M22 * s2 * a2 + hs * v1 * v1))
    return t1m, t2m


def main():
    out = []
    pr = out.append
    I_t = SP["I"]
    J_t = 2 * I_t
    A_t = math.pi / 4 * (SP["do"] ** 2 - SP["di"] ** 2)
    pr("# Module 2 (L1 + J2) and whole-arm dynamics, stiffness, accuracy — rev 2\n")
    pr("Generated by `analysis/l1_module.py`. Rev 2 incorporates the independent review "
       "(`docs/reviews/REVIEW_2026-11-24.md`). Inputs and assumptions are listed at the end of this report.\n")

    # ================================================================ 1 mass properties
    m1, mx1 = resultant(l1_masses(AL))
    m2, mx2 = resultant(l2_masses(AL))
    x1, r2 = mx1 / m1, mx2 / m2
    I_L1 = sum(m * x * x for _, m, x in l1_masses(AL)) + 2 * SP["m"] * 0.4 ** 2 / 12 + 0.34 * 0.042 ** 2 / 6
    I2 = sum(m * x * x for _, m, x in l2_masses(AL)) + 2 * SP["m"] * 0.4 ** 2 / 12
    Jr = 54e-7
    Jr1, Jr2 = Jr * N1 ** 2, Jr * N2 ** 2
    h_c = m2 * L1 * r2

    def Mmat(q2):
        M11 = I_L1 + I2 + m2 * L1 ** 2 + 2 * h_c * math.cos(q2) + Jr1
        M12 = I2 + h_c * math.cos(q2)
        M22 = I2 + Jr2
        return M11, M12, M22

    pr("## 1. Mass properties\n")
    pr(f"- L1: **{m1:.3f} kg**, CG x = {x1*1000:.0f} mm; L2 + head: **{m2:.3f} kg**, CG {r2*1000:.0f} mm from J2. "
       f"Coupling h = m2·L1·r2 = {h_c:.4f} kg·m².")
    M11s, M12s, M22s = Mmat(0.0)
    M11f, _, _ = Mmat(math.radians(165))
    pr(f"- Mass matrix (stretched): M11 {M11s:.3f}, M12 {M12s:.4f}, M22 {M22s:.4f} kg·m²; M11 folded {M11f:.3f}. "
       f"The off-diagonal M12 is large relative to M22, so **the joints are strongly coupled** (review F4).\n")

    # ================================================================ 2 dynamics (full 2-link inverse dynamics)
    pr("## 2. Joint torques (full 2-link inverse dynamics), motors, belt slack sides\n")
    w1, a1, w2, a2 = MOTION["w1"], MOTION["a1"], MOTION["w2"], MOTION["a2"]
    T_fric = 0.10
    tau1_max = tau2_max = 0.0
    for deg in range(27, 163, 3):
        q2 = math.radians(deg)
        M11, M12, M22 = Mmat(q2)
        hs = h_c * math.sin(q2)
        for s1 in (1, -1):
            for s2 in (1, -1):
                for v1 in (w1, -w1):
                    for v2 in (w2, -w2):
                        t1 = M11 * s1 * a1 + M12 * s2 * a2 - hs * (2 * v1 * v2 + v2 * v2)
                        t2 = M12 * s1 * a1 + M22 * s2 * a2 + hs * v1 * v1
                        tau1_max, tau2_max = max(tau1_max, abs(t1)), max(tau2_max, abs(t2))
    pr("| Joint | Peak joint torque (all poses, signs) | Motor torque needed | Motor speed | Stage-2 effective pull "
       "Fe | Pretension | Slack side | Tight side |")
    pr("|---|---|---|---|---|---|---|---|")
    for jn, tau, N, w, st2, key in (("J1", tau1_max, N1, w1, J1S2, "J1S2"), ("J2", tau2_max, N2, w2, J2S2, "J2S2")):
        Tm = (tau + T_fric) / (N * 0.9)
        Fe = (tau + T_fric) / (pd(st2[1]) / 2000)
        T0 = PRETENSION[key]
        pr(f"| {jn} | {tau:.2f} N·m | **{Tm*1000:.0f} mN·m** | {w*N*60/(2*math.pi):.0f} rpm | {Fe:.0f} N | {T0:.0f} "
           f"N | **{T0-Fe/2:.0f} N** | {T0+Fe/2:.0f} N |")
    Tm1 = (tau1_max + T_fric) / (N1 * 0.9)
    Tm2 = (tau2_max + T_fric) / (N2 * 0.9)
    pr(f"\n- Motor margin at about 150 mN·m available (200 rpm, 12 V, 50 % current, conservative): **J1 "
       f"{0.15/Tm1:.1f}×, J2 {0.15/Tm2:.1f}×**.")
    pr(f"- Both stage-2 slack sides stay taut at peak dynamic torque, so the two-strand stiffness and the TE model "
       f"(`belt_te.py`) are valid during placement. J1 stage 2 needs the raised pretension of "
       f"{PRETENSION['J1S2']:.0f} N (at 15 N the slack side would fall to about "
       f"{15-(tau1_max+T_fric)/(pd(J1S2[1])/2000)/2:.0f} N).")
    for jn, N, st2, key in (("J1", N1, J1S2, "J1S2"), ("J2", N2, J2S2, "J2S2")):
        Ts = NEMA17_HOLD * 0.5 * N * 0.9
        pr(f"- {jn} stall at 50 % current: {Ts:.2f} N·m → tight side about "
           f"{PRETENSION[key] + Ts/(pd(st2[1])/2000)/2:.0f} N (slack side unloads; a fault case: the motor slips "
           f"before the belt is overloaded, so **re-home after any stall**).")
    pr("- The earlier \"tooth jump needs 4–5×\" statement is withdrawn (unsupported). Stall protection relies on "
       "the current limit plus re-homing.\n")

    # ================================================================ 3 L1 structure
    pr("## 3. L1 structure\n")
    L = GEO["spar_free"]
    EIc = E_AL * I_t
    a = GEO["spar_y"]
    W_j2 = (0.110 + 0.169 + m2) * G
    M_l2 = m2 * G * r2
    w_self = 2 * SP["m"] * G / 0.4
    M_root = W_j2 * L + M_l2 + w_self * L ** 2 / 2
    sig_v = (M_root / 2) * SP["c"] / I_t
    d_v = ((W_j2 * L ** 3 / (3 * 2 * EIc) + M_l2 * L ** 2 / (2 * 2 * EIc) + w_self * L ** 4 / (8 * 2 * EIc))
           * GEO["socket_comp"])
    slope_v = ((W_j2 * L ** 2 / (2 * 2 * EIc) + M_l2 * L / (2 * EIc) + w_self * L ** 3 / (6 * 2 * EIc))
               * GEO["socket_comp"])
    slope_var = (M_l2 * L / (2 * EIc)) * GEO["socket_comp"]          # part that changes with the J2 angle (cos phi)
    sig_push = ((M_root + 20 * (L + L2)) / 2) * SP["c"] / I_t
    pr(f"- Vertical: root moment {M_root:.2f} N·m → {sig_v/1e6:.1f} MPa static, {sig_push/1e6:.0f} MPa with a 20 N "
       f"push (Al 150 MPa; at the cross-bolt hole Kt ≈ 3 gives {3*sig_push/1e6:.0f} MPa locally, **so the bolt goes "
       f"at the low-moment inner end of the socket**, review F19). Sag at J2 {d_v*1000:.2f} mm, J2-axis tilt "
       f"{math.degrees(slope_v)*60:.1f}′ (pose-varying part {math.degrees(slope_var)*60:.1f}′).")
    I_comp = 2 * (I_t + A_t * a * a)
    c_b = L ** 3 / (3 * E_AL * I_comp)
    k_ip = 1 / ((c_b + (L ** 3 / (24 * EIc)) / 9) * GEO["socket_comp"])
    k_t_rigid = (2 * G_AL * J_t / L + 24 * EIc * a * a * 9 / L ** 3) / GEO["socket_comp"]
    pr(f"- In-plane at J2: {k_ip/1000:.0f} N/mm with 3 panels; as a joint-equivalent stiffness k_ip·L1² = "
       f"{k_ip*L1**2:.0f} N·m/rad, ≫ the drive stiffness, so **link flexibility barely affects the modes**.")
    pr(f"- Torsion: {k_t_rigid:.0f} N·m/rad for rigid bulkheads (closed form, confirmed by the review's grillage "
       f"FE). **Compliant printed bulkheads give 695–1040** (review F10); used here: {GEO['k_tors_eff']:.0f} "
       f"N·m/rad. → **Rule: bolt a full-length printed shear plate (top cover) to both spars every ≈ 50 mm**, which "
       f"closes the section and recovers the rigid value.")
    tw = M_l2 / GEO["k_tors_eff"]
    pr(f"- L2 folded sideways ({M_l2:.2f} N·m): L1 twist {math.degrees(tw)*60:.1f}′ → cup shift "
       f"{tw*GEO['z_cup_drop']*1000:.2f} mm.")
    pr("- **Spar sockets (review F7):** the radial fit is a zero-backlash requirement. **Bond the tubes with "
       "structural epoxy** in +0.2–0.3 mm bores, plus one M3 cross bolt at the inner end of each socket. A clamp or "
       "bolt alone leaves about 0.3 mm of rocking, up to 1–2 mm at J2.\n")

    # ================================================================ 4 preload (both joints)
    pr("## 4. Bearing preload: 4-series disc-spring pockets with a settling sweep\n")
    De, Di, t, h0 = SPRING["De"], SPRING["Di"], SPRING["t"], SPRING["h0"]
    ns = SPRING["n_series"]
    travel = ns * h0
    x_set = travel - SPRING["backoff"]

    def F_pocket(x):
        return disc_spring_force(max(x, 0) / ns, De, Di, t, h0)

    M_belt1 = 2 * PRETENSION["J1S2"] * (GEO["z_bearing_j1"] - GEO["z_belt2_j1"])
    M_belt2 = 2 * PRETENSION["J2S2"] * (GEO["z_bearing_j2"] - GEO["z_belt2_j2"])
    req1 = j1_preload()["req"]
    req2 = 2 * (2 * M_l2 + M_belt2) / GEO["j2_thrust_r"]
    n_p = {"J1": 8, "J2": 4}
    pr(f"Stack: {ns} × DIN 2093 {De:g} × {Di:g} × {t:g} in series per pocket (travel {travel:.2f} mm). Set: flat, "
       f"then **back off {SPRING['backoff']:.2f} mm = {SPRING['backoff']/0.5*360:.0f}° on the M3 set screw**, so "
       f"compression is {x_set:.2f} mm. Requirement: no lift-off at 2 × static + belt-hub moment (J1 belt moment "
       f"{M_belt1:.2f} N·m at {PRETENSION['J1S2']:.0f} N pretension, review F16).\n")
    pr("| Settling | J1 (8 pockets) | J2 (4 pockets) |")
    pr("|---|---|---|")
    for s in (0.0, 0.04, 0.08, 0.10, 0.12, 0.14):
        pr(f"| {s:.2f} mm | {n_p['J1']*F_pocket(x_set-s):.0f} N | {n_p['J2']*F_pocket(x_set-s):.0f} N |")
    pr(f"| **required** | **{req1:.0f} N** | **{req2:.0f} N** |")
    sd = SPRING["settle_design"]
    pr(f"\n→ At the design settling of {sd:.2f} mm: J1 {n_p['J1']*F_pocket(x_set-sd):.0f} N (margin "
       f"{n_p['J1']*F_pocket(x_set-sd)/req1:.2f}×), J2 {n_p['J2']*F_pocket(x_set-sd):.0f} N (margin "
       f"{n_p['J2']*F_pocket(x_set-sd)/req2:.2f}×). Spring stiffness per J1 pocket at the set point ≈ "
       f"{(F_pocket(x_set+0.005)-F_pocket(x_set-0.005))/0.01:.0f} N/mm, so the old 2-series stack (467 N/mm) lost "
       f"force 2.4× faster per µm of settling.")
    pr("- **Re-set the preload after 48 h** (flat, then back off again): this removes most bedding-in. Solid infill "
       "(100 %) under every spring seat, insert and the spigot tension path. The springs sit between steel "
       "(set-screw tip on a hardened washer, and the shaft washer).\n")

    # ================================================================ 5 rotor joints & interfaces (geometry that fits)
    pr("## 5. Rotor joints (zero backlash) — geometry check\n")
    jr, br, dr, dd = GEO["journal_r"], GEO["bore_r"], GEO["dowel_r"], GEO["d_dowel"]
    pr("- Both joints use a **6807 journal (Ø35)**. J2 changes from the 6806 (Ø30) to a 6807: two are on hand, and "
       "its bore matches the 51107 (Ø35) (review F6).")
    pr(f"- Joint annulus r {br*1000:.0f}–{jr*1000:.1f} mm (Ø18 cable bore in both rotors): **3 × Ø3 dowels at r "
       f"{dr*1000:.0f}** → walls {(dr-dd/2-br)*1000:.1f} mm to the bore and {(jr-dr-dd/2)*1000:.1f} mm to the "
       f"journal. M3 inserts (Ø{GEO['insert_od']*1000:.1f}) on the same circle → walls "
       f"{(GEO['insert_r']-GEO['insert_od']/2-br)*1000:.1f} / {(jr-GEO['insert_r']-GEO['insert_od']/2)*1000:.1f} "
       f"mm. J1: 3 dowels + 4 bolts, J2: 3 + 3 (spacing ≥ 11 mm).")
    pr("- Dowel fit: drill Ø2.9 mm and press a hardened Ø3 pin (light press), or drill Ø3.0 and bond with epoxy. "
       "**No heavy interference next to a journal** (it bulges the journal).")
    for jn, N, Fpre, nb in (("J1", N1, n_p["J1"] * F_pocket(x_set), 4), ("J2", N2, n_p["J2"] * F_pocket(x_set), 3)):
        Ts = NEMA17_HOLD * 0.5 * N * 0.9
        Fd = Ts / dr / GEO["n_dowel"]
        Fdyn = (tau1_max if jn == "J1" else tau2_max) / dr / GEO["n_dowel"]
        p_s = Fd / (dd * GEO["dowel_len"])
        p_d = Fdyn / (dd * GEO["dowel_len"])
        Fb = Fpre / nb
        pr(f"- {jn}: stall (50 %) {Ts:.2f} N·m → {Fd:.0f} N per dowel → {p_s/1e6:.1f} MPa (short-term 15); dynamic "
           f"{p_d/1e6:.1f} MPa (sustained 5). Bolts carry the preload reaction {Fpre:.0f} N / {nb} = {Fb:.0f} N "
           f"each → under a **2 mm hardened Ø9 washer** {Fb/(math.pi/4*(9**2-3.2**2)):.1f} MPa (review F17: no thin "
           f"DIN 9021 on PETG under concentrated loads).")
    T_if = NEMA17_HOLD * 0.5 * N1 * 0.9
    pr(f"- J1 hub ↔ L1 adapter: 6 × M4 on PCD 80 + **2 × Ø4 dowels on PCD 80** ({T_if/0.04/2:.0f} N each at a 50 % "
       f"stall). **Sleeves 0.1–0.2 mm shorter than the PETG stack** so the faces are clamped (review F23); "
       f"otherwise 0.1 mm of sleeve tolerance rocks the arm by 1.25 mrad.\n")

    # ================================================================ 6 stiffness, coupled modes, settling
    pr("## 6. Drive stiffness, coupled modes, settling\n")

    def k_drive(EA, s1, s2, ihold=0.5):
        r1 = pd(s1[1]) / 2000
        r2_ = pd(s2[1]) / 2000
        k1_ = 2 * EA / free_span(s1) * r1 ** 2 / 1.3
        k2_ = 2 * EA / free_span(s2) * r2_ ** 2 / 1.3
        km = NEMA17_HOLD * ihold * (math.pi / 2) / math.radians(1.8)
        n2s = s2[1] / s2[0]
        ntot = (s1[1] / s1[0]) * n2s
        return 1 / (1 / k2_ + 1 / (k1_ * n2s ** 2) + 1 / (km * ntot ** 2))

    def modes(k1, k2, q2):
        M11, M12, M22 = Mmat(q2)
        det = M11 * M22 - M12 * M12
        b = k1 * M22 + k2 * M11
        disc = math.sqrt(b * b - 4 * det * k1 * k2)
        l1_, l2_ = (b - disc) / (2 * det), (b + disc) / (2 * det)
        return math.sqrt(l1_) / (2 * math.pi), math.sqrt(l2_) / (2 * math.pi)

    pr("| EA | k J1 / k J2 (N·m/rad) | stretched (φ 27°) | φ 90° | folded (φ 162°) | uncoupled f1 / f2 (old method) |")
    pr("|---|---|---|---|---|---|")
    k_nom = None
    f_low = {}
    for EA in (12e3, 20e3, 30e3, 50e3):
        k1, k2 = k_drive(EA, J1S1, J1S2), k_drive(EA, J2S1, J2S2)
        cells = []
        lows = []
        for deg in (27, 90, 162):
            fa, fb = modes(k1, k2, math.radians(deg))
            cells.append(f"{fa:.1f} / {fb:.1f} Hz")
            lows.append(fa)
        f_low[EA] = (min(lows), max(lows))
        fu1 = math.sqrt(k1 / (Mmat(0.0)[0])) / (2 * math.pi)
        fu2 = math.sqrt(k2 / Mmat(0.0)[2]) / (2 * math.pi)
        pr(f"| {EA/1e3:.0f} kN | {k1:.0f} / {k2:.0f} | " + " | ".join(cells) + f" | {fu1:.1f} / {fu2:.1f} |")
        if EA == 30e3:
            k_nom = (k1, k2)
    k1n, k2n = k_nom
    pr(f"\n- **The lowest mode moves with pose: {f_low[30e3][0]:.1f}–{f_low[30e3][1]:.1f} Hz at EA 30 kN, down to "
       f"{f_low[12e3][0]:.1f} Hz at 12 kN.** Input shaping must be **pose-scheduled** (frequency from the current "
       f"J2 angle) or a robust shaper (EI/ZVD, ±20 %). Measure the frequencies at 3 poses at commissioning.")
    k1q, k2q = k_drive(30e3, J1S1, J1S2, 0.25), k_drive(30e3, J2S1, J2S2, 0.25)
    pr(f"- With holding current reduced to 25 % (TMC IHOLD) the stiffness drops to {k1q:.0f} / {k2q:.0f} N·m/rad → "
       f"**rule: IHOLD = IRUN** (review F18).")
    a_tip = a1 * (L1 + L2 - 0.02)
    pr(f"\n**Residual vibration** (trapezoid acceleration, a_tip = {a_tip:.2f} m/s²; the worst case after an "
       f"acceleration step is 2·a/ω²; settle to < 0.2 mm):\n")
    pr("| Lowest mode | Amplitude (2a/ω²) | ζ 0.02 | ζ 0.04 | ζ 0.08 |")
    pr("|---|---|---|---|---|")
    for f in sorted({round(f_low[30e3][0], 1), round(f_low[30e3][1], 1), round(f_low[12e3][0], 1)}):
        wn = 2 * math.pi * f
        x0 = 2 * a_tip / wn ** 2
        pr(f"| {f:.1f} Hz | {x0*1000:.2f} mm | " + " | ".join(
            f"{math.log(max(x0/0.0002,1))/(z*wn):.2f} s" for z in (0.02, 0.04, 0.08)) + " |")
    pr("\n→ Unshaped, settling takes up to about 1–2 s at low damping. **S-curve moves + a pose-scheduled ZVD "
       "shaper** bring it to about one period (0.1–0.15 s).\n")
    pr("**Belt free spans, pretension and pluck frequencies** (exact span √(C² − (R − r)²); μ = 7.7 g/m, weigh to "
       "verify):\n")
    for name, st, key in (("J1 stage 1", J1S1, "J1S1"), ("J1 stage 2", J1S2, "J1S2"), ("J2 stage 1", J2S1, "J2S1"),
                          ("J2 stage 2 (852)", J2S2, "J2S2")):
        sp = free_span(st)
        f_b = 1 / (2 * sp) * math.sqrt(PRETENSION[key] / 0.0077)
        pr(f"- {name}: span {sp*1000:.1f} mm, {PRETENSION[key]:.0f} N → **{f_b:.0f} Hz**")
    pr("")

    # ================================================================ 7 accuracy budget
    pr("## 7. Placement accuracy budget (XY at the stone), target ±1.5 mm\n")
    r_tip = L1 + L2 - 0.02
    T_f1 = 2 * 0.0013 * n_p["J1"] * F_pocket(x_set) * GEO["j1_thrust_r"] + 0.02 + 0.05
    T_f2 = 2 * 0.0013 * n_p["J2"] * F_pocket(x_set) * GEO["j2_thrust_r"] + 0.02 + 0.05

    def ecc(e_print, e_metal=0.00002):
        def stage(st, e_drv, e_dvn):
            R1, R2, C = pd(st[0]) / 2000, pd(st[1]) / 2000, st[3] / 1000
            return transmission_error(R1, R2, C, e_dvn, "driven")[0] + transmission_error(R1, R2, C, e_drv, "driver")[0]
        j1 = stage(J1S2, e_print, e_print) + stage(J1S1, e_metal, e_print) / (J1S2[1] / J1S2[0])
        j2 = stage(J2S2, e_print, e_print) + stage(J2S1, e_metal, e_print) / (J2S2[1] / J2S2[0])
        return j1 * r_tip + j2 * L2

    R = [  # random (not calibratable)
        ("Friction × drive compliance, J1 (k at EA 30 kN, IHOLD = IRUN)", T_f1 / k1n * r_tip),
        ("Friction × drive compliance, J2", T_f2 / k2n * L2),
        ("Microstep error ±5 % full step, J1 + J2",
         math.radians(1.8 * 0.05 / N1) * r_tip + math.radians(1.8 * 0.05 / N2) * L2),
        ("Thermal, 10 K since calibration", 10 * (23.6e-6 * (L1 + L2) + 60e-6 * 0.10)),
        ("Homing: switch + motor electrical index (MSCNT), J1 + J2",
         math.radians(1.8 * 0.05 / N1) * r_tip + math.radians(1.8 * 0.05 / N2) * L2),
        ("Spar sockets bonded (residual), L1 + L2", 0.00005),
        ("L1 interface, controlled clamp (residual rocking)", 0.00005),
    ]
    S = [  # systematic (calibration absorbs the constant/smooth part)
        ("L1 twist variation over poses (k_t 800 N·m/rad)", tw * GEO["z_cup_drop"]),
        ("J2-axis tilt variation with the J2 angle (constant part → link-length calibration)",
         slope_var * GEO["z_cup_drop"]),
        ("Top-plate tilt variation", 0.00002),
    ]
    pr("| Contribution | ± mm | Type |")
    pr("|---|---|---|")
    for n, v in R:
        pr(f"| {n} | {v*1000:.2f} | random |")
    for n, v in S:
        pr(f"| {n} | {v*1000:.2f} | systematic, smooth |")
    E = [(e, ecc(e / 1000)) for e in (0.03, 0.05, 0.15)]
    for e, v in E:
        pr(f"| Pulley eccentricity, all pulleys, run-out {e:.2f} mm (two-strand TE) | {v*1000:.2f} | systematic, "
           f"periodic |")
    pr(f"| **Without** switch + motor index: ramp-only homing at 0.05 / 0.1 mm switch repeatability | "
       f"{0.00005/0.0477*r_tip*1000:.2f} / {0.0001/0.0477*r_tip*1000:.2f} | random (review F2) |")
    rnd = [v for _, v in R]
    rss, wc = math.sqrt(sum(v * v for v in rnd)), sum(rnd)
    sys_s = sum(v for _, v in S)
    pr(f"\n- **Random: RSS ±{rss*1000:.2f} mm, worst-case sum ±{wc*1000:.2f} mm.**")
    pr("\n**Totals without an angle-error table** (A = as designed, linear worst case; B = statistical RSS of all "
       "terms; C = linear worst case **with mitigations M1–M4**):\n")
    # mitigations: M1 same-direction approach -> friction offset becomes a repeatable bias (30 % residual);
    # M2 model-based deflection compensation (twist/tilt from the known loads; 30 % residual);
    # M3 board-corner check at session start -> thermal swing 3 K instead of 10 K;
    # M4 9 mm belt on J2 stage 2 (EA x1.5 -> J2 friction term / 1.4)
    def mitigated():
        rr = []
        for n, v in R:
            if n.startswith("Friction") and "J2" in n:
                rr.append(v * 0.3 / 1.4)
            elif n.startswith("Friction"):
                rr.append(v * 0.3)
            elif n.startswith("Thermal"):
                rr.append(v * 0.3)
            else:
                rr.append(v)
        return sum(rr), sum(v for _, v in S) * 0.3
    wc_m, sys_m = mitigated()
    pr("| Run-out | A: as designed (linear) | B: RSS (all terms) | C: with M1–M4 (linear) |")
    pr("|---|---|---|---|")
    for e, v in E:
        A_ = wc + sys_s + v
        B_ = math.sqrt(sum(x * x for x in rnd) + sum(x * x for _, x in S) + v * v)
        C_ = wc_m + sys_m + v
        flag = lambda x: "✅" if x <= 0.0015 else "❌"
        pr(f"| {e:.2f} mm | ±{A_*1000:.2f} {flag(A_)} | ±{B_*1000:.2f} {flag(B_)} | ±{C_*1000:.2f} {flag(C_)} |")
    pr("\n- **M1:** always approach the final point from the same direction, so the friction offset becomes a "
       "repeatable bias that the calibration absorbs (30 % residual assumed). **M2:** compensate the link twist and "
       "tilt in the kinematics from the known loads (30 % residual). **M3:** board-corner check at the start of "
       "each session (3 K instead of 10 K). **M4:** a 9 mm belt on J2 stage 2 (stiffer long belt).")
    pr("- **Conclusion (review F3, corrected):** *as designed* the linear worst case does **not** meet ±1.5 mm at "
       "any run-out. The statistical total does at ≤ 0.05 mm. **With M1–M4 the worst case meets ±1.5 mm for pulley "
       "run-out ≤ 0.05 mm (target 0.03 mm, dial-gauge verified).** M1–M4 become requirements (rules 7, 8, 10). An "
       "angle-error table (camera, module 6) would remove the periodic eccentricity term (0.5–0.9 mm) and is the "
       "margin reserve. It is not a dependency.")
    pr("- Homing must use the switch only to choose the motor's electrical index (4 full steps = 0.4° at J1): the "
       "switch then needs ±0.17 mm repeatability at the ramp, which a roller micro switch easily meets.\n")

    # ================================================================ 8 cables, end stops, thermal
    pr("## 8. Cable twist, end stops, thermal\n")
    for jn, half in (("J1", 105.0), ("J2", 82.5)):
        for Lf in (0.08, 0.30, 0.50):
            pr(f"- {jn} ±{half:.1f}° over {Lf*1000:.0f} mm free twist length: **±{half/Lf:.0f}°/m**"
               + (" ← v2 design (too high)" if Lf == 0.08 and jn == "J1" else ""))
    pr("- Torsion-rated cables manage about ±180–360°/m → **free twist length ≥ 300 mm at J1 (loose helix in the "
       "base under the J1 bore) and ≥ 250 mm at J2 (cables unclamped along the L1 channel, anchored at both "
       "ends)**. Use torsion-rated or silicone multi-core; check the PU hose for kinking.")
    pr("- **Hard end stops** at J1 about −60° / +170° and J2 about −5° / +170°: not in a torque path, only a "
       "backstop for homing or switch failure (review F9).")
    pr("- **Motor case ≤ 50 °C** (current limit; an air gap to PETG in the plate pocket and hanger), because PETG "
       "creep allowables roughly halve at 40–50 °C (review F22).\n")

    # ================================================================ 9 rules
    pr("## 9. Design rules (rev 2)\n")
    rules = [
        "Rigid rotors at J1 and J2: integral pulley + spigot on a **6807 journal** (J2 changes from the 6806), with "
        "a top flange joined by **3 × Ø3 dowels at r 13** + bolts on the same circle.",
        f"Preload: **{ns}-series DIN 2093 6 × 3.2 × 0.3 per pocket**, J1 8 pockets, J2 4 pockets; flat, then back "
        f"off {SPRING['backoff']:.2f} mm ({SPRING['backoff']/0.5*360:.0f}°); **re-set after 48 h**; 100 % infill in "
        f"the preload path.",
        f"Belt pretension: **J1 stage 2 {PRETENSION['J1S2']:.0f} N**, the others 15 N; check by pluck frequency "
        f"(section 6).",
        "Spars: **epoxy-bonded** in their sockets + one M3 cross bolt at the inner end; a **bolted full-length "
        "shear plate**; 2 bulkheads.",
        "Every printed-to-printed torque interface: steel dowels. Clamped joints: sleeves 0.1–0.2 mm short; 2 mm "
        "hardened washers under concentrated loads.",
        "Homing: switch → motor electrical index (MSCNT). Hard end stops. Re-home after any stall.",
        "Firmware: IHOLD = IRUN (about 50 %), StallGuard, S-curve moves, pose-scheduled ZVD shaping, same-direction "
        "approach.",
        "QA: pulley run-out ≤ 0.05 mm (target 0.03) by dial gauge; measure belt EA and the mode frequencies at 3 "
        "poses.",
        "Cables: free twist length ≥ 300 mm (J1) / ≥ 250 mm (J2), torsion-rated.",
        "Accuracy mitigations M1–M4 are requirements: same-direction approach, model-based deflection compensation, "
        "session-start board-corner check, 9 mm belt on J2 stage 2.",
    ]
    for i, r_ in enumerate(rules, 1):
        pr(f"{i}. {r_}")
    pr("\n## Inputs and assumptions\n")
    pr("| Item | Value | Note |")
    pr("|---|---|---|")
    for a_, b_, c_ in ASSUMPTIONS:
        pr(f"| {a_} | {b_} | {c_} |")
    pr(f"\nGeometry: {GEO}. Pretension: {PRETENSION}. Ratios: J1 {N1:.0f}:1, J2 {N2:.0f}:1. M2 at x = "
       f"{X_M2*1000:.1f} mm, J2 intermediate at {X_INT2*1000:.1f} mm.")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
