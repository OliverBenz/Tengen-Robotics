"""v1.0 integration physics (D42): the whole machine with masses from the CAD model.

Inputs: hardware/integration_v1/mass_props.json (from hardware/integration_v1/build_arm_v1.py), params.ARM, the module
scripts. Run:  cd physics && python3 arm_v1.py  -> results/arm_v1.md plus results/j1_v3_cadmass.md and
results/l1_module_cadmass.md (the module-1/2 reports re-run with the CAD masses; the v3.3 reports themselves stay on the
estimates until module 1 v3.4 adopts the CAD masses).

Sections
  1. CAD masses vs the hand estimates (arm_model.py)
  2. Module 1 and 2 re-evaluated with the CAD masses (J1 preload requirement, station lift, motors, modes)
  3. Tipping and clamping over the whole workspace (static, 20 N push, dynamic)
  4. Coupled modes including base / clamp / table compliance (open question 23)
  5. Z head: force, speed and Z time per stone
SI units inside; the report uses mm, N, N*m, Hz.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "hardware", "lib"))
import params as P  # noqa: E402
import arm_model  # noqa: E402
import l1_module  # noqa: E402
import j1_v3  # noqa: E402
from drivetrain import pd  # noqa: E402
from materials import G, NEMA17_HOLD  # noqa: E402

OUT = os.path.join(HERE, "results", "arm_v1.md")
JS = os.path.join(ROOT, "hardware", "integration_v1", "mass_props.json")
A = P.ARM
L1, L2 = A["L1"] / 1000, A["L2"] / 1000
ROT_PREFIX = ("P03_", "P04_", "V_dowel4x10", "V_M4x20", "V_plunger", "V_springs6", "V_setscrew")
AL = "Al tube 16x1 (design, D21)"

ASSUMPTIONS = [
    ("Printed-part mass", "PETG 1.27 g/cm³; 1.2 mm solid skin on every face + infill per part (M1: BOM values; new "
                          "parts 40–100 %)", "weigh after printing"),
    ("Vendor masses", "params.MASS (catalogue values; NEMA 17 48 mm 0.34 kg)", "motor model unknown"),
    ("Pump / valve / controller", "60 / 30 / 80 g", "pump not yet measured"),
    ("Clamp lug lateral stiffness", "1–5 kN/mm per lug (PETG gusset in shear + clamped foot)", "estimate"),
    ("Base tilt stiffness on the table", "10–50 kN·m/rad (front edge contact + clamped rear lugs + shell bending)",
     "estimate; measure with the dial gauge"),
    (
        "Table lateral stiffness at the top", "20 kN/m (light folding table) … 1 MN/m (solid table)",
        "open question 23: which table"),
    ("28BYJ-48 torque", "pull-in ≈ 0.03 N·m at 15 rpm (5 V unipolar), 25–30 rpm bipolar", "datasheet-class"),
    ("Misuse push", "20 N vertical at the head; dynamic factor on the arm inertia forces 1.5", "as in joint_loads.py"),
]


def load():
    with open(JS) as f:
        return json.load(f)


def lumped(m, x_cg, Izz):
    """Two equal point masses on the link axis with the same mass, first and second moment (m, m*x, Izz)."""
    var = max(Izz / m - x_cg ** 2, 0.0)
    s = math.sqrt(var)
    return [("CAD lump a", m / 2, x_cg - s), ("CAD lump b", m / 2, x_cg + s)]


def cad_lists(js):
    g = js["groups"]
    rot = [(n, w / 1000) for n, w in g["L1"]["parts"] if n.startswith(ROT_PREFIX)]
    m_rot = sum(w for _, w in rot)
    mL1 = g["L1"]["m"] - m_rot                                   # rotor/flange sit on the J1 axis (x = 0)
    xL1 = g["L1"]["cg"][0] / 1000 * g["L1"]["m"] / mL1
    I_rot = m_rot * 0.035 ** 2 / 2                               # rotor/flange ≈ discs of r 35-48 mm
    IL1 = g["L1"]["Izz_axis"] - I_rot
    mL2 = g["L2"]["m"] + g["ZQ"]["m"]
    xL2 = (g["L2"]["m"] * g["L2"]["cg"][0] + g["ZQ"]["m"] * g["ZQ"]["cg"][0]) / 1000 / mL2
    IL2 = g["L2"]["Izz_axis"] + g["ZQ"]["Izz_axis"]
    return dict(m_rot=m_rot, mL1=mL1, xL1=xL1, IL1=IL1, mL2=mL2, xL2=xL2, IL2=IL2,
                l1=lumped(mL1, xL1, IL1), l2=lumped(mL2, xL2, IL2))


def est():
    m1, mx1 = arm_model.resultant(arm_model.l1_masses(AL))
    m2, mx2 = arm_model.resultant(arm_model.l2_masses(AL))
    I1 = sum(m * x * x for _, m, x in arm_model.l1_masses(AL))
    I2 = sum(m * x * x for _, m, x in arm_model.l2_masses(AL))
    return dict(mL1=m1, xL1=mx1 / m1, IL1=I1, mL2=m2, xL2=mx2 / m2, IL2=I2)


def patch(c):
    """Point the module scripts at the CAD lumped masses (spars are inside the lumps: the scripts still add
    2 x spar bar inertia, ≈ +2 % of I_L1, conservative)."""
    f1 = lambda kind: c["l1"]  # noqa: E731
    f2 = lambda kind: c["l2"]  # noqa: E731
    for mod in (arm_model, l1_module, j1_v3):
        mod.l1_masses, mod.l2_masses = f1, f2


def count(path, word):
    try:
        return len(re.findall(r"\b" + word + r"\b", open(path).read()))
    except OSError:
        return -1


def run_modules():
    """Re-run j1_v3 and l1_module with the patched masses into *_cadmass.md; return j1_v3's dict."""
    o1, o2 = j1_v3.OUT, l1_module.OUT
    j1_v3.OUT = o1.replace(".md", "_cadmass.md")
    l1_module.OUT = o2.replace(".md", "_cadmass.md")
    try:
        import io
        import contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            pl = j1_v3.main(quiet=True)
            l1_module.main()
    finally:
        j1_v3.OUT, l1_module.OUT = o1, o2
    return pl


def main():
    out = []
    pr = out.append
    js = load()
    g = js["groups"]
    e = est()
    pl_est = None
    import io
    import contextlib
    o1 = j1_v3.OUT
    j1_v3.OUT = os.path.join(HERE, "results", "_scratch_j1_v3_est.md")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            pl_est = j1_v3.main(quiet=True)
            pre_est = l1_module.j1_preload(P.J1["n_pocket"])
            tq_est = l1_module.peak_torques()
    finally:
        os.remove(j1_v3.OUT)
        j1_v3.OUT = o1
    c = cad_lists(js)
    patch(c)
    pre_cad = l1_module.j1_preload(P.J1["n_pocket"])
    tq_cad = l1_module.peak_torques()
    pl_cad = run_modules()

    pr("# v1.0 integration physics — the whole machine with CAD masses (D42)\n")
    pr("Generated by `analysis/arm_v1.py` from `hardware/integration_v1/mass_props.json` (CAD v1.0). Module 1 is "
       "the frozen v3.3 base; modules 2–4 are at interface fidelity. Assumptions are listed at the end.\n")

    # ------------------------------------------------------------ 1 masses
    pr("## 1. CAD masses vs the hand estimates\n")
    pr("| Group | Estimate (arm_model.py) | CAD v1.0 | Change |")
    pr("|---|---|---|---|")
    rows = [("L1 mass (without the J1 rotor/flange)", e["mL1"], c["mL1"], "kg"), (
        "L1 CG from J1", e["xL1"] * 1000, c["xL1"] * 1000, "mm"),
            ("L2 + head mass", e["mL2"], c["mL2"], "kg"), (
                "L2 + head CG from J2", e["xL2"] * 1000, c["xL2"] * 1000, "mm"),
            ("I_L1 about J1 (link alone)", e["IL1"], c["IL1"], "kg·m²"), ("I_L2 about J2", e["IL2"], c["IL2"], "kg·m²")]
    for n, a, b, u in rows:
        pr(f"| {n} | {a:.4g} {u} | **{b:.4g} {u}** | {(b / a - 1) * 100:+.0f} % |")
    pr(f"\n- J1 rotor + flange + rotor hardware (module 1, on the axis): {c['m_rot'] * 1000:.0f} g. Base (shell, "
       f"plate, drive, electronics, pump, ballast): **{g['base']['m']:.2f} kg**, CG ({g['base']['cg'][0]:.0f}, "
       f"{g['base']['cg'][1]:.0f}) mm.")
    tot = g["base"]["m"] + g["L1"]["m"] + g["L2"]["m"] + g["ZQ"]["m"]
    pr(f"- **Whole machine ≈ {tot:.2f} kg** (base {g['base']['m']:.2f}, arm incl. J1 rotor {
        tot - g['base']['m']:.2f}).")
    heavy = sorted(g["L1"]["parts"] + g["L2"]["parts"] + g["ZQ"]["parts"], key=lambda t: -t[1])[:8]
    pr("- Heaviest arm items: " + ", ".join(f"{n} {w:.0f} g" for n, w in heavy) + ".")
    m_arm_e, m_arm_c = e["mL1"] + e["mL2"], c["mL1"] + c["mL2"]
    mom_e = e["mL1"] * e["xL1"] + e["mL2"] * (L1 + e["xL2"])
    mom_c = c["mL1"] * c["xL1"] + c["mL2"] * (L1 + c["xL2"])
    pr(f"- Arm (without the J1 rotor) {m_arm_e:.2f} → **{m_arm_c:.2f} kg ({(m_arm_c / m_arm_e - 1) * 100:+.0f} "
       f"%)**; first moment about J1 (stretched) {(mom_c / mom_e - 1) * 100:+.0f} %; inertia about J1 (stretched) "
       f"follows in §2/§4. The estimate missed the J2 housing block and the L1 adapter/tail size; the L2 CG moved "
       f"inward because the head is lighter than its envelope suggested and the L2 hub is heavy.\n")

    # ------------------------------------------------------------ 2 module re-evaluation
    pr("## 2. Modules 1 and 2 re-evaluated with the CAD masses\n")
    pr("| Quantity | v3.3 (estimates) | with CAD masses | Note |")
    pr("|---|---|---|---|")
    pr(f"| J1 static moment (arm stretched) | {pre_est['M_static']:.2f} N·m | **{pre_cad['M_static']:.2f} N·m** | "
       f"{(pre_cad['M_static'] / pre_est['M_static'] - 1) * 100:+.0f} % |")
    pr(f"| J1 preload requirement | {pre_est['req']:.0f} N | **{pre_cad['req']:.0f} N** | no lift-off at 2 × static "
       f"+ belt |")
    pr(f"| J1 preload, worst springs after the 48 h re-set | {pl_est['F_late_worst']:.0f} N | "
       f"{pl_cad['F_late_worst']:.0f} N | margin {pl_cad['F_late_worst'] / pre_cad['req']:.2f}× → "
       f"{'OK' if pl_cad['F_late_worst'] >= pre_cad['req'] else '**FAIL**'} |")
    pr(f"| J1 preload, worst, lapped, before re-set | {pl_est['F_settled_worst']:.0f} N | "
       f"{pl_cad['F_settled_worst']:.0f} N | {'OK' if pl_cad['F_settled_worst'] >= pre_cad['req'] else '**FAIL**'} |")
    pr(f"| Peak joint torque J1 / J2 (3 s profile) | {tq_est[0]:.2f} / {tq_est[1]:.2f} N·m | **{tq_cad[0]:.2f} / "
       f"{tq_cad[1]:.2f} N·m** | |")
    for jn, tq, N, st in (("J1", tq_cad[0], l1_module.N1, None), ("J2", tq_cad[1], l1_module.N2, None)):
        Tm = (tq + 0.10) / (N * 0.9)
        pr(f"| {jn} motor torque needed | | {Tm * 1000:.0f} mN·m | margin {0.15 / Tm:.1f}× at 150 mN·m available |")
    f_est = count(o1, "FAIL")
    f_cad = count(o1.replace(".md", "_cadmass.md"), "FAIL")
    f2e = count(l1_module.OUT, "FAIL")
    f2c = count(l1_module.OUT.replace(".md", "_cadmass.md"), "FAIL")
    pr(f"\n- FAIL words in the reports: `j1_v3.md` {f_est} → `j1_v3_cadmass.md` {f_cad}; `l1_module.md` {f2e} → "
       f"`l1_module_cadmass.md` {f2c} (the v3.3 reports contain FAIL rows for rejected alternatives and comparison "
       f"cases; a change in the count flags a new failure).")
    new_fail = f_cad > f_est or f2c > f2e
    pr(f"- **{'New failures appear with the CAD masses: see the _cadmass reports.' if new_fail
              else 'No new failures with the CAD masses.'}**")
    if pl_cad.get("F_clamp"):
        pr(f"- Station clamp per J1 housing stud {pl_cad['F_clamp']:.0f} N (unchanged: spring set point).")
    pr("")

    # ------------------------------------------------------------ 3 tipping / clamps
    pr("## 3. Tipping and clamping over the workspace\n")
    fp = js["base_footprint"]
    x0, x1 = fp["x"]
    y0, y1 = fp["y"]
    lug_y, lug_x = js["clamp_lugs_y"], js["clamp_lugs_x"]
    mb = g["base"]["m"]
    bx, by = g["base"]["cg"][0], g["base"]["cg"][1]
    m_rot = c["m_rot"]
    mL1, xL1 = c["mL1"] * 1000, c["xL1"] * 1000
    mL2, xL2 = c["mL2"] * 1000, c["xL2"] * 1000

    def arm_cg(t1, t2):
        a1, a12 = math.radians(t1), math.radians(t1 + t2)
        px = (mL1 * xL1 * math.cos(a1) + mL2 * (A["L1"] * math.cos(a1) + xL2 * math.cos(a12))) / 1000
        py = (mL1 * xL1 * math.sin(a1) + mL2 * (A["L1"] * math.sin(a1) + xL2 * math.sin(a12))) / 1000
        tip = (A["L1"] * math.cos(a1) + A["L2"] * math.cos(a12), A["L1"] * math.sin(a1) + A["L2"] * math.sin(a12))
        return px, py, tip                                # kg*mm first moments, tip position (mm)

    def ik(x, y):
        c2 = (x * x + y * y - A["L1"] ** 2 - A["L2"] ** 2) / (2 * A["L1"] * A["L2"])
        if abs(c2) > 1:
            return None
        t2 = math.acos(c2)
        t1 = math.atan2(y, x) - math.atan2(A["L2"] * math.sin(t2), A["L1"] + A["L2"] * math.cos(t2))
        return math.degrees(t1), math.degrees(t2)

    poses = []
    for gx, gy in ((22.0, 23.7), (23.0, 25.0)):
        for i in range(19):
            for j in range(19):
                r = ik(-9 * gx + i * gx, 95.0 + j * gy)
                if r:
                    poses.append(r)
    for sgn in (1, -1):
        for xy in ((300.0, 20.0), (330.0, 172.0), (405.0, 230.0)):
            r = ik(sgn * xy[0], xy[1])
            if r:
                poses.append(r)
    for j1 in range(-50, 161, 5):
        for t2 in (27.0, 90.0, 162.0):
            poses.append((90.0 - j1, t2))
    m_tot = mb + (m_rot * 1000 + mL1 + mL2) / 1000
    edges = {"front (y 50)": (lambda x, y: y1 - y, lambda: y1 - lug_y),
             "rear (y −190)": (lambda x, y: y - y0, lambda: 0.0),
             "right (x 115)": (lambda x, y: x1 - x, lambda: x1 + lug_x),
             "left (x −115)": (lambda x, y: x - x0, lambda: -x0 + lug_x)}
    res = {k: dict(worst_static=1e9, worst_push=1e9, clamp=0.0, pose=None) for k in edges}
    for t1, t2 in poses:
        px, py, tip = arm_cg(t1, t2)
        cx = (mb * bx + px) / m_tot
        cy = (mb * by + py) / m_tot
        for k, (arm_fn, lug_fn) in edges.items():
            a_cg = arm_fn(cx, cy) / 1000                   # m, CG inside the edge (>0 = stable)
            M_res = m_tot * G * a_cg
            a_tip = arm_fn(*tip) / 1000
            M_push = 20.0 * (-a_tip) if a_tip < 0 else 0.0   # a downward push outside the edge tips the base
            margin_s = M_res
            margin_p = M_res - M_push
            if margin_p < res[k]["worst_push"]:
                res[k].update(worst_push=margin_p, pose=(t1, t2))
            res[k]["worst_static"] = min(res[k]["worst_static"], margin_s)
            lever = lug_fn() / 1000
            if lever > 0 and margin_p < 0:
                res[k]["clamp"] = max(res[k]["clamp"], -margin_p * 1.5 / lever)
    pr(f"Base {mb:.2f} kg at ({bx:.0f}, {by:.0f}); whole machine {m_tot:.2f} kg. Footprint x {x0:.0f}…{x1:.0f}, y "
       f"{y0:.0f}…{y1:.0f}; clamp lugs at (±{lug_x:.0f}, {lug_y:.1f}). {len(poses)} poses (both grids, trays, bins, "
       f"J1 sweeps at J2 27/90/162°).\n")
    pr("| Tipping edge | Worst static margin (no clamps) | Worst with a 20 N push on the head | Clamp force needed "
       "(SF 1.5) |")
    pr("|---|---|---|---|")
    for k, r in res.items():
        st = "stands" if r["worst_static"] > 0 else "**tips**"
        pr(f"| {k} | {r['worst_static']:.2f} N·m ({st}) | {r['worst_push']:.2f} N·m | "
           f"{('%.0f N total on the lug(s)' % r['clamp']) if r['clamp'] > 0 else '—'} |")
    need = max(r["clamp"] for r in res.values())
    pr(f"\n- **Without clamps the machine stands in every pose** (the static margins are positive), so a clamp that "
       f"slips is not a crash; it tips only under a push. With the push, the worst edge needs **{need:.0f} N** of "
       f"clamp hold-down (SF 1.5). A hand-tight small C-clamp gives ≈ 500–1500 N, so **one clamp alone holds every "
       f"case**: clamping is required, the clamp force is not critical.")
    # dynamic horizontal forces (arm inertia at the arm plane) vs friction under the base
    F_dyn = 1.5 * (c["mL1"] * c["xL1"] + c["mL2"] * (L1 + c["xL2"])) * l1_module.MOTION["a1"]
    pr(f"- Arm inertia force in a J1 acceleration ≈ {F_dyn:.1f} N (×1.5) at Z ≈ 0.14 m → overturning "
       f"{F_dyn * 0.14:.2f} N·m, small against {m_tot * G * 0.05:.1f} N·m of weight about the nearest edge; sliding "
       f"is held by friction (μ 0.3 × {m_tot * G:.0f} N = {0.3 * m_tot * G:.0f} N) even before the clamps.\n")

    # ------------------------------------------------------------ 4 modes with base / table compliance
    pr("## 4. Coupled modes including the base, clamps and table (open question 23)\n")
    DT = l1_module.DT
    J1S1, J1S2, J2S1, J2S2 = l1_module.J1S1, l1_module.J1S2, l1_module.J2S1, l1_module.J2S2
    N1, N2 = l1_module.N1, l1_module.N2

    def k_drive(EA, s1, s2, ihold=0.5):
        r1, r2_ = pd(s1[1]) / 2000, pd(s2[1]) / 2000
        k1_ = 2 * EA / l1_module.free_span(s1) * r1 ** 2 / 1.3
        k2_ = 2 * EA / l1_module.free_span(s2) * r2_ ** 2 / 1.3
        km = NEMA17_HOLD * ihold * (math.pi / 2) / math.radians(1.8)
        n2s = s2[1] / s2[0]
        return 1 / (1 / k2_ + 1 / (k1_ * n2s ** 2) + 1 / (km * (s1[1] / s1[0] * n2s) ** 2))

    Jr = 54e-7
    m2, r2, I2 = c["mL2"], c["xL2"], c["IL2"]
    I_L1 = c["IL1"] + c["m_rot"] * 0.035 ** 2 / 2
    hc = m2 * L1 * r2
    I2cg = I2 - m2 * r2 ** 2

    def Mmat(q2):
        return (I_L1 + I2 + m2 * L1 ** 2 + 2 * hc * math.cos(q2) + Jr * N1 ** 2, I2 + hc * math.cos(q2),
                I2 + Jr * N2 ** 2)

    def modes(k1, k2, q2):
        M11, M12, M22 = Mmat(q2)
        det = M11 * M22 - M12 * M12
        b = k1 * M22 + k2 * M11
        disc = math.sqrt(b * b - 4 * det * k1 * k2)
        return math.sqrt((b - disc) / (2 * det)) / (2 * math.pi), math.sqrt((b + disc) / (2 * det)) / (2 * math.pi)

    EA = 30e3
    k1, k2 = k_drive(EA, J1S1, J1S2), k_drive(EA, J2S1, J2S2)
    # base yaw: two lugs at r_lug in series with the drive (k_yaw = 2 k_lug r^2); table translation as an equivalent
    # rotational spring
    r_lug = math.hypot(lug_x, lug_y) / 1000
    pr(f"J1/J2 drive stiffness at EA 30 kN: {k1:.0f} / {k2:.0f} N·m/rad (l1_module §6). CAD inertia I_L1 "
       f"{I_L1:.4f}, I_L2 {I2:.4f} kg·m², m2 {m2:.3f} kg at {r2 * 1000:.0f} mm.\n")
    import numpy as np
    m_arm = c["mL1"] + c["mL2"] + c["m_rot"]

    def modes3(q2, k_lug, k_tab):
        """3-DOF: J1 angle, J2 angle, base translation u on the table spring (worst direction), base yaw in series with
        J1.
        Mass matrix from the kinetic energy; the coupling terms are the arm's linear momentum per unit joint rate."""
        M11, M12, M22 = Mmat(q2)
        r2v = (L1 + r2 * math.cos(q2), r2 * math.sin(q2))               # L2 CG in the L1 frame
        # ẑ × (Σ m r) for θ̇1 (L1 CG on the x axis)
        p1 = (-m2 * r2v[1], c["mL1"] * c["xL1"] + m2 * r2v[0])
        p2 = (-m2 * r2 * math.sin(q2), m2 * r2 * math.cos(q2))                # ẑ × (m2 r2 e12) for θ̇2 (about J2)
        n = math.hypot(*p1)
        u = (p1[0] / n, p1[1] / n)
        S1, S2 = n, p2[0] * u[0] + p2[1] * u[1]
        Mb = mb + m_arm
        Mm = np.array([[M11, M12, S1], [M12, M22, S2], [S1, S2, Mb]])
        kk1 = k1 if k_lug is None else 1 / (1 / k1 + 1 / (2 * k_lug * r_lug ** 2))
        K = np.diag([kk1, k2, 1e12 if k_tab is None else k_tab])
        w2 = np.sort(np.real(np.linalg.eigvals(np.linalg.solve(Mm, K))))
        return math.sqrt(w2[0]) / (2 * math.pi)

    pr("| Ground model | Lowest mode, stretched (J2 27°) | J2 90° | folded (J2 162°) |")
    pr("|---|---|---|---|")
    pr("| rigid ground, estimate masses (l1_module.md, v3.3) | 8.4 Hz | 10.1 Hz | 11.5 Hz |")
    f_rows = {}
    for name, k_lug, k_tab in (("rigid ground, CAD masses", None, None), ("lugs 5 kN/mm, solid table 1 MN/m", 5e6, 1e6),
                               ("lugs 1 kN/mm, table 100 kN/m", 1e6, 1e5),
                               ("lugs 1 kN/mm, light folding table 20 kN/m", 1e6, 2e4)):
        fs = [modes3(math.radians(d), k_lug, k_tab) for d in (27, 90, 162)]
        f_rows[name] = fs
        pr(f"| {name} | " + " | ".join(f"{f:.1f} Hz" for f in fs) + " |")
    f_rig = min(f_rows["rigid ground, CAD masses"])
    f_soft = min(f_rows["lugs 1 kN/mm, light folding table 20 kN/m"])
    f_tab_mode = 1 / (2 * math.pi) * math.sqrt(2e4 / (mb + m_arm))
    pr(f"\n- A light table alone (machine {mb + m_arm:.1f} kg on 20 kN/m) has its own sway mode at ≈ "
       f"{f_tab_mode:.1f} Hz, close to the arm modes, so the two couple. The table mass is ignored (the table top "
       f"moves with the robot), which is conservative for a light table.")
    pr(f"- The base yaw through the clamped lugs is {2 * 1e6 * r_lug ** 2:.0f}–{2 * 5e6 * r_lug ** 2:.0f} N·m/rad, "
       f"{2 * 1e6 * r_lug ** 2 / k1:.0f}–{2 * 5e6 * r_lug ** 2 / k1:.0f}× the J1 drive: negligible. **A light "
       f"folding table is the only ground effect that matters: the lowest mode drops from {f_rig:.1f} to "
       f"{f_soft:.1f} Hz ({(f_soft / f_rig - 1) * 100:+.0f} %).** The input shaper is tuned on the measured "
       f"frequency at commissioning, so it covers the table too; a solid table is recommended in the "
       f"manual" +
       (", and the shaper must be robust (EI/ZVD ±20 %) because the table mode moves with the pose."
        if f_soft < 0.85 * f_rig else "."))
    # vertical (bounce) mode: static head sag + base tilt
    k_tilt = (1e4, 5e4)
    M_st = pre_cad["M_static"]
    sag = 1.67e-3 * (c["mL2"] / 0.51)                         # l1_module sag scaled with the tip mass (first order)
    for kt in k_tilt:
        d_tot = sag + M_st / kt * (L1 + L2)
        pr(f"- Vertical bounce with base tilt stiffness {kt / 1e3:.0f} kN·m/rad: static head drop "
           f"{d_tot * 1000:.2f} mm (arm sag {sag * 1000:.2f} + base tilt {M_st / kt * (L1 + L2) * 1000:.2f}) → f ≈ "
           f"{1 / (2 * math.pi) * math.sqrt(G / d_tot):.1f} Hz.")
    pr("- The bounce mode is vertical and the quill is sprung: it does not move the stone in XY. The base tilt is "
       "static (calibrated); only its variation with the pose matters and is inside the J1 housing tilt budget "
       "(j1_v3 R13).\n")

    # ------------------------------------------------------------ 5 Z head
    pr("## 5. Z head: force, speed, Z time per stone\n")
    mz = g["ZQ"]["m"]
    stone = 6.2e-3                                            # heaviest stone: Yunzi, 31.0 g / 5
    W_z = (mz + stone) * G
    # MGN7 carriage seal drag + hose/cable drag (N, **assumption**)
    F_fric = 0.15 + 0.05
    F_spring = 0.5                                            # quill spring preload while lifting (N, **assumption**)
    # counter-spring: balances the weight to ±25 % over the stroke (constant-force spring)
    cs_tol = 0.25
    need_plain = W_z + F_fric + F_spring
    need_cs = cs_tol * W_z + F_fric + F_spring
    std_board, stone_h, tray = 30.0, 9.0, 60.0
    travel = max(std_board + stone_h + 10.0, tray + 10.0)
    z_path = 2 * (travel - tray) + 2 * (travel - (std_board + stone_h - 3.0))
    pr(f"Moving Z mass {mz * 1000:.0f} g + heaviest stone {stone * 1000:.1f} g (Yunzi, measured). Lift force needed "
       f"{need_plain:.2f} N plain, {need_cs:.2f} N with a counter-spring (±{cs_tol * 100:.0f} % of the weight). One "
       f"stone on a 30 mm board: travel height {travel:.0f} mm (≥ tray rim + 10, ≥ stones + 10) → Z path "
       f"{z_path:.0f} mm per stone.\n")
    pr("| Pinion | Drive | Speed | Force available | Margin plain / with counter-spring | Z time per stone |")
    pr("|---|---|---|---|---|---|")
    options = []
    for d in (20.0, 25.0, 30.0):
        for rpm, drv, kt in ((15, "ULN2003 unipolar 15 rpm", 1.0), (28, "TMC2209 bipolar 28 rpm", 0.7)):
            v = math.pi * d * rpm / 60
            Fa = 0.03 * kt / (d / 2000)
            t = z_path / v
            options.append((d, drv, v, Fa, t))
            pr(f"| Ø{d:.0f} | {drv} | {v:.0f} mm/s | {Fa:.2f} N | {Fa / need_plain:.1f}× / {Fa / need_cs:.1f}× | "
               f"{t:.1f} s |")
    ok_opts = [o for o in options if o[3] / need_cs >= 2.0]
    best = min(ok_opts, key=lambda o: o[4])
    t_cycle = best[4] + 2 * 0.9 + 0.5
    pr(f"\n- **Chosen (computed: fastest option with a force margin ≥ 2× with the counter-spring): Ø{best[0]:.0f} "
       f"pinion, {best[1]}** → {best[4]:.1f} s of Z per stone; with XY 2 × 0.9 s and 0.5 s for vacuum/release ≈ "
       f"**{t_cycle:.1f} s per stone** ({'inside' if t_cycle <= 8.0 else 'outside'} the v1 acceptance of 6–8 s, "
       f"D19). The head stays a swappable module; a NEMA 11/14 head is the upgrade to ≤ 3 s.")
    hold = 40e3 * math.pi * 0.010 ** 2 / 4
    pr(f"- Suction: a Ø14 bellows cup (≈ Ø10 effective) at −40 kPa holds ≈ {hold:.1f} N against {stone * G:.2f} N "
       f"of stone ({hold / (stone * G * 3):.0f}× at 3 g of vertical acceleration).\n")
    # ------------------------------------------------------------ findings
    pr("## 6. Integration findings (feed v3.4 and the module 2–4 designs)\n")
    pr("Collected in `docs/design/50_integration_v1.md` together with the CAD findings "
       "(`hardware/integration_v1/check_report.txt`).\n")
    pr("## Assumptions\n")
    pr("| Item | Value | Note |")
    pr("|---|---|---|")
    for a in ASSUMPTIONS:
        pr("| " + " | ".join(a) + " |")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))
    return dict(pre_est=pre_est, pre_cad=pre_cad, pl_cad=pl_cad, clamp=need, f_rig=f_rig, f_soft=f_soft,
                new_fail=new_fail, z_best=best, t_cycle=t_cycle)


if __name__ == "__main__":
    main()
