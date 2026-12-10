"""Joint loads and printed-part stresses for J2 (elbow) and J1 (shoulder).

Question (user, 2026-11-24): is the weight of the metal spars too much for
the plastic joint in the middle (J2)?

Run:  python3 analysis/joint_loads.py      -> prints and writes analysis/results/joint_loads.md
Models are deliberately simple and conservative; assumptions are listed in the output.
"""
import math
import os

from arm_model import L1, L2, SPARS, l1_masses, l2_masses, resultant, spar_props
from materials import (BOLT_PRELOAD_SNUG, BEARINGS, G, HOLE_D, NEMA17_HOLD, PETG,
                       WASHER_OD, WASHER_OD_LARGE)

OUT = os.path.join(os.path.dirname(__file__), "results", "joint_loads.md")

# ---------------------------------------------------------------- geometry assumptions
GEO = dict(
    spar_gap=0.045,         # spar centre spacing (side by side, horizontal)
    socket_len=0.050,       # spar engagement in a printed hub
    hub_b=0.060,            # printed hub block width where the spars enter
    hub_h=0.035,            # hub block height
    seat_t=0.005,           # effective PETG thickness compressed under a thrust ring
    ratio_j2=12.0, ratio_j1=18.0, belt_eff=0.85,
    torque_bolts_pcd=0.040, torque_bolts_n=4, torque_bolt="M3", torque_hole_len=0.006,
    push_tip=20.0,          # N, misuse: a hand resting/pressing on the head
    dyn_factor=2.0,         # vertical dynamic factor (touch-down, vibration)
    base_mass=2.5, base_front=0.050, base_centroid_y=-0.070,
)

THRUST = {"J2": BEARINGS["51107"], "J1": BEARINGS["51108"]}


def thrust_ring(b):
    r = (b["d"] + b["D"]) / 4          # pitch radius
    w = (b["D"] - b["d"]) / 2          # ring radial width
    return r, w


def utilisation(val, allow):
    u = val / allow
    return u, ("OK" if u < 0.5 else "watch" if u < 1.0 else "FAIL")


def joint_checks(name, M_static, F_static, M_push, torque_stall, spar, M_spar_socket):
    """Return rows of (check, value, allowable, utilisation, verdict, note)."""
    rows = []
    r_p, w = thrust_ring(THRUST[name])
    # load cases (moment about a horizontal axis through the joint, N*m)
    lc = {
        "LC1 static (permanent)": (M_static, PETG["allow_sustained"], PETG["allow_sustained_z"]),
        "LC2 static x dyn factor": (M_static * GEO["dyn_factor"], PETG["allow_short"], PETG["allow_short_z"]),
        "LC3 + hand push at tip": (M_static + M_push, PETG["allow_short"], PETG["allow_short_z"]),
    }
    for lcname, (M, allow_xy, allow_z) in lc.items():
        # (a) spar sockets: rigid pin in an elastic socket, moment + shear, two spars share
        Ms = M_spar_socket * (M / M_static) / 2
        p = 6 * Ms / (spar["do"] * GEO["socket_len"]**2) + (F_static / 2) / (spar["do"] * GEO["socket_len"])
        u, v = utilisation(p, allow_xy)
        rows.append((f"{lcname}: spar socket pressure", p, allow_xy, u, v, "contact pressure in the printed socket"))
        # (b) hub block bending about a horizontal axis -> stress runs ACROSS layers (hub printed axis-vertical)
        W = GEO["hub_b"] * GEO["hub_h"]**2 / 6
        s = M / W
        u, v = utilisation(s, allow_z)
        rows.append((f"{lcname}: hub bending (across layers)", s, allow_z, u, v,
                     f"block {GEO['hub_b']*1e3:.0f}x{GEO['hub_h']*1e3:.0f} mm"))
        # (c) thrust ring on the PETG seat: preload needed against lift-off, and peak seat pressure
        P_need = 2 * M / r_p
        q_p = P_need / (2 * math.pi * r_p)
        q0 = M / (math.pi * r_p**2)
        p_seat = (q_p + q0) / w
        u, v = utilisation(p_seat, allow_xy)
        rows.append((f"{lcname}: thrust seat pressure (preload {P_need:.0f} N)", p_seat, allow_xy, u, v,
                     f"ring r={r_p*1e3:.1f} w={w*1e3:.1f} mm; preload just prevents lift-off"))
        # (d) bearing itself
        u, v = utilisation(P_need + q0 * 2 * math.pi * r_p, THRUST[name]["C0"])
        rows.append((f"{lcname}: thrust bearing load vs C0", P_need + q0 * 2 * math.pi * r_p, THRUST[name]["C0"], u,
                     v, "steel bearing"))
        # (e) spar bending at the socket (metal)
        sig = Ms * spar["c"] / spar["I"]
        u, v = utilisation(sig, spar["mat"]["yield_"])
        rows.append((f"{lcname}: spar bending stress", sig, spar["mat"]["yield_"], u, v, "metal spar at the socket"))
    # (f) torque path at stall (in-plane): bolts through the printed pulley/hub
    F_bolt = torque_stall / (GEO["torque_bolts_pcd"] / 2) / GEO["torque_bolts_n"]
    p_hole = F_bolt / (HOLE_D[GEO["torque_bolt"]] * GEO["torque_hole_len"])
    u, v = utilisation(p_hole, PETG["allow_short"])
    rows.append((f"(v2 only, superseded by dowels D32) Stall torque {torque_stall:.1f} N*m: bolt-hole bearing pressure",
                 p_hole, PETG["allow_short"], u, v,
                 f"{GEO['torque_bolts_n']}x {GEO['torque_bolt']} on PCD {GEO['torque_bolts_pcd']*1e3:.0f}"))
    return rows


def tilt_tip_deflection(M, joint, lever):
    """Elastic tilt of the joint from PETG seat compression under both thrust rings."""
    r_p, w = thrust_ring(THRUST[joint])
    k = 2 * PETG["E"] * math.pi * r_p**3 * w / GEO["seat_t"]   # N*m/rad, two rings
    th = M / k
    return th, th * lever


def main():
    out = []
    pr = out.append
    pr("# Joint loads & printed-part stresses (J2 elbow, J1 shoulder)\n")
    pr("Generated by `analysis/joint_loads.py`. Don't edit by hand; re-run the script.\n")
    pr("Utilisation = value / allowable. **OK < 0.5**, watch 0.5–1, FAIL ≥ 1. PETG allowables: sustained 5 MPa (XY) "
       "/ 3 MPa (across layers), short-term 15 / 8 MPa (see `materials.py`).\n")
    summary = []
    for kind in SPARS:
        sp = spar_props(kind)
        m2, mx2 = resultant(l2_masses(kind))
        m1, mx1 = resultant(l1_masses(kind))
        # J2: moment of the L2 assembly about J2
        M2 = G * mx2
        F2 = G * m2
        M2_socket = G * sum(m * (x - 0.0) for _, m, x in l2_masses(kind) if x > 0)  # outboard of hub
        M2_push = GEO["push_tip"] * L2
        T2 = NEMA17_HOLD * GEO["ratio_j2"] * GEO["belt_eff"]
        # J1: whole arm stretched out (worst case)
        M1 = G * (mx1 + m2 * L1 + mx2)
        F1 = G * (m1 + m2)
        M1_socket = G * (sum(m * x for _, m, x in l1_masses(kind) if x > 0) + m2 * L1 + mx2)
        M1_push = GEO["push_tip"] * (L1 + L2)
        T1 = NEMA17_HOLD * GEO["ratio_j1"] * GEO["belt_eff"]

        pr(f"\n## Spars: {kind}\n")
        pr(f"- One spar (400 mm): **{sp['m']*1e3:.0f} g**. L2 assembly: {m2*1e3:.0f} g, centre of mass at "
           f"{mx2/m2*1e3:.0f} mm from J2. Arm total: {(m1+m2)*1e3:.0f} g.")
        pr(f"- **J2** gravity moment {M2:.2f} N·m, shear {F2:.1f} N. **J1** (arm stretched) {M1:.2f} N·m, shear "
           f"{F1:.1f} N.")
        pr(f"- Hand push {GEO['push_tip']:.0f} N at the head adds {M2_push:.1f} N·m at J2 and {M1_push:.1f} N·m at "
           f"J1.\n")
        for joint, M, F, Mp, T, Ms in (("J2", M2, F2, M2_push, T2, M2_socket), ("J1", M1, F1, M1_push, T1, M1_socket)):
            pr(f"### {joint}\n")
            pr("| Check | Value | Allowable | Util. | Verdict | Note |")
            pr("|---|---|---|---|---|---|")
            worst = (0, "")
            for c, val, al, u, v, note in joint_checks(joint, M, F, Mp, T, sp, Ms):
                unit = "N" if "C0" in c else "MPa"
                sc = 1 if unit == "N" else 1e-6
                pr(f"| {c} | {val*sc:.2f} {unit} | {al*sc:.1f} {unit} | {u:.2f} | {v} | {note} |")
                if u > worst[0]:
                    worst = (u, c)
            th, d = tilt_tip_deflection(M, joint, L2 if joint == "J2" else L1 + L2)
            pr(f"\nSeat-compliance tilt under static load: {math.degrees(th)*3600:.1f} arcsec, so the tip moves "
               f"{d*1e3:.3f} mm.\n")
            summary.append((kind, joint, worst))
        # spar sag (elastic, static)
        EI = sp["mat"]["E"] * 2 * sp["I"]
        w_sp = 2 * sp["m"] / 0.4 * G
        F_head = 0.17 * G
        sag2 = F_head * L2**3 / (3 * EI) + w_sp * L2**4 / (8 * EI)
        F_tip1 = F2 + (0.110 + 0.169) * G        # + J2 housing and bearings carried at the L1 tip (review F12)
        sag1 = F_tip1 * L1**3 / (3 * EI) + M2 * L1**2 / (2 * EI) + w_sp * L1**4 / (8 * EI)
        rot1 = F_tip1 * L1**2 / (2 * EI) + M2 * L1 / EI
        pr(f"**Spar sag, static:** L1 tip {sag1*1e3:.2f} mm, plus L1 end rotation × L2 = {rot1*L2*1e3:.2f} mm, plus "
           f"L2 {sag2*1e3:.2f} mm, so the **head sags about {(sag1+rot1*L2+sag2)*1e3:.2f} mm** at full reach. This "
           f"is repeatable and pose-dependent, so calibration and a compliant cup absorb it.\n")

    # bolt preload creep (independent of spars)
    pr("\n## Bolt clamping on PETG (the real creep risk)\n")
    pr("| Bolt / washer | Preload (snug) | Pressure on PETG | vs sustained 5 MPa | Verdict |")
    pr("|---|---|---|---|---|")
    for b in ("M3", "M4"):
        for wname, wd in (("DIN 125", WASHER_OD[b]), ("DIN 9021 wide", WASHER_OD_LARGE[b])):
            A = math.pi / 4 * (wd**2 - HOLE_D[b]**2)
            p = BOLT_PRELOAD_SNUG[b] / A
            u, v = utilisation(p, PETG["allow_sustained"])
            pr(f"| {b} + {wname} | {BOLT_PRELOAD_SNUG[b]:.0f} N | {p*1e-6:.1f} MPa | {u:.1f}× | {v} |")
    pr("\nA bolt snugged by hand clamps PETG at **tens of MPa**: far above the creep limit. The plastic slowly "
       "flows, the preload drops, and the joint develops play. That is what loosens printed joints, not the arm "
       "weight.\n")

    # base tipping under the push
    pr("\n## Base tipping (related misuse case)\n")
    for kind in SPARS:
        m2, mx2 = resultant(l2_masses(kind))
        m1, mx1 = resultant(l1_masses(kind))
        M_arm_front = G * (mx1 + m2 * L1 + mx2 - (m1 + m2) * GEO["base_front"])
        M_push = GEO["push_tip"] * (L1 + L2 - GEO["base_front"])
        M_res = G * GEO["base_mass"] * (GEO["base_front"] - GEO["base_centroid_y"])
        need = (M_arm_front + M_push) * 1.5 / (G * (GEO["base_front"] - GEO["base_centroid_y"]))
        pr(f"- {kind}: arm alone {M_arm_front:.2f} N·m, plus a {GEO['push_tip']:.0f} N push {M_push:.1f} N·m, "
           f"against a {GEO['base_mass']} kg base resisting {M_res:.2f} N·m. "
           f"**{'TIPS' if M_arm_front + M_push > M_res else 'stable'}** (base mass needed with SF 1.5: {need:.1f} kg)")
    pr("")
    pr("## Assumptions\n")
    pr(f"- Masses from `arm_model.py` (estimates). Geometry: {GEO}.")
    pr("- Socket pressure: rigid pin in an elastic socket, triangular pressure, plus shear. Thrust seats: cosine "
       "load distribution on the ring pitch circle, with just enough preload against lift-off.")
    pr("- NEMA 17 holding torque 0.40 N·m (motor model unknown). StallGuard (TMC2209) would cut stall torque in "
       "practice.")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))
    print("\nWorst utilisation per joint:")
    for kind, joint, (u, c) in summary:
        print(f"  {kind:28s} {joint}: {u:.2f}  ({c})")


if __name__ == "__main__":
    main()
