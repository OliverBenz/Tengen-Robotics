"""Cables and vacuum hose through J1 and J2: the axial twist bundle (v1.1, answers review Y2/Y3).

Idea: the PU hose runs ON the joint axis, the loose silicone wires lie in one layer around it. The bundle is tied at one
anchor below the joint and one above it and simply TWISTS between them over the joint range. No clock spring, no drum,
no slip ring, no connector in the joint.

Why not a clock spring or a rolling U-loop (review Y3 suggestion): a round bundle needs R >= 7.5 x its diameter for a
moving bend; the U-loop annulus would reach r ~ 95 at J1 (the 90T intermediate sits at r 45) and copper strands bent at
R ~ 10 (what fits) see 0.4-0.6 % strain per pass: 1e4-1e5 cycles. A twisting bundle bends its wires into a long helix
(R ~ 400-500 mm): the strand strain is ~ 0.01 % (computed in [3]).

RES (the bundle per joint) is computed on import, without output; main() runs the checks and writes the report.

Checks (each can fail):
  [1] bundle build-up and fit (tube bore, P03 bore, anchor ring)
  [2] hose shear strain from twist   <= 10 %  (PU elastomer, fatigue-safe region; break > 300 %)
  [3] wire helix: strand bending strain <= 0.1 %, shortening <= the slack given at assembly
  [4] twist torque <= 5 % of the J1/J2 planner caps (SF 1.5 leaves 33 % reserve)
  [5] static bends at the anchors: hose >= 15 mm (SMC TU0604 catalogue), wires >= 5 x OD
  [5b] torsional (Greenhill) buckling of the twisted hose, wire bow from the slack vs the bore
  [6] conductor current and voltage drop
  [7] the J2 requirement: minimum free twist length for the module 2 design
Writes results/cable_v11.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import j1_v4  # noqa: E402
import verify  # noqa: E402
import cycle_v11  # noqa: E402

sys.path.insert(0, os.path.join(HERE, "..", "hardware", "lib"))
import params  # noqa: E402

OUT = os.path.join(HERE, "results", "cable_v11.md")


# ---------------------------------------------------------------- inputs (sources in the comments)
# PU 4/6 (SMC TU0604: R_min 15 mm static at 20 °C); Shore 93A PU: E ≈ 40 MPa → G ≈ E/3
HOSE = dict(od=6.0, id=4.0, R_min=15.0, G=13.0)
# silicone hook-up wire (vendor listings of "silicone wire 24/26/28 AWG", strand Ø0.08 mm): OD, cross-section, R per m
# at 20 °C
WIRE = {"24AWG": dict(od=1.6, a=0.205, r=0.0842, strand=0.08),
        "26AWG": dict(od=1.4, a=0.129, r=0.134, strand=0.08),
        "28AWG": dict(od=1.2, a=0.081, r=0.213, strand=0.08)}
I_J2 = 1.2       # A rms, cycle_v11.I_RUN
I_Z = 1.0        # A rms, pancake rated current (cycle_v11 MOTORS)
BUNDLE = {       # what crosses each joint (pump, valve and vacuum sensor stay in the base, D44)
    "J1": [("J2 motor", "24AWG", 4, I_J2), ("Z motor", "26AWG", 4, I_Z), ("opto 5V/GND/out", "28AWG", 3, 0.02),
           ("J2 home switch", "28AWG", 1, 0.01)],
    "J2": [("Z motor", "26AWG", 4, I_Z), ("opto 5V/GND/out", "28AWG", 3, 0.02)],
}
RUN_LEN = {"J1": 0.6, "J2": 0.4}           # m of wire from the board to the motor (base -> L1 -> L2 head), for the drop
TWIST = {"J1": (-60.0, 170.0),              # hard stops (module 1 v4): the worst the bundle ever sees
         "J2": (params.ARM["j2_stop_lo"], params.ARM["j2_stop"])}   # J2 hard stops (module 2 v4, analysis/j2_v4 sec. 5)
G4 = j1_v4.GEO
# top of the P18 tie ring (1.5 below the pulley); upper tie in Q01 at the tube top
ANCHOR_J1 = dict(z_lo=31.0, z_hi=G4["tube_z"][1])
GAMMA_MAX, EPS_MAX = 0.10, 0.001
GAMMA_DESIGN = 0.08          # J2 length is sized for 8 % (margin below the 10 % limit)
T_SHARE = 0.05               # twist torque <= 5 % of the cap: the motors carry SF 1.5 (cycle_v11), i.e. 33 % reserve
CAPS = {"J1": cycle_v11.J1_CAP_DESIGN, "J2": cycle_v11.J2_CAP_DESIGN}   # N*m: the planner caps (D51/D53)
SLACK = 1.0                  # mm of extra wire length between the ties (review Z12b: 3 mm bowed the wires ~10 mm)


def build(items):
    """One layer of wires on the hose. Returns layer radius, bundle OD, count, capacity."""
    d_max = max(WIRE[w]["od"] for _, w, n, _ in items)
    n = sum(k for _, _, k, _ in items)
    r_w = HOSE["od"] / 2 + d_max / 2
    cap = int(2 * math.pi * r_w / d_max)
    return r_w, HOSE["od"] + 2 * d_max, n, cap


def twist(L, phi, r_w, d_strand):
    """Helix of a wire on radius r_w over free length L with twist phi (rad)."""
    c = L / phi                                   # helix pitch / 2 pi
    R = (r_w ** 2 + c ** 2) / r_w                 # helix curvature radius
    eps = d_strand / (2 * R)
    short = L * (math.sqrt(1 + (r_w * phi / L) ** 2) - 1)
    gamma = (HOSE["od"] / 2) * phi / L
    J = math.pi / 32 * (HOSE["od"] ** 4 - HOSE["id"] ** 4)
    T = HOSE["G"] * J * phi / L / 1000.0          # N*m
    return R, eps, short, gamma, T


def bundles():
    """{joint: bundle} for J1 and J2: layer radius r_w, bundle OD, wire count n, free length L (J1: between the ties;
    J2: the length required for GAMMA_DESIGN), half twist range phi (rad), wire shortening, hose shear gamma.
    Read by the module 2 calculations and CAD."""
    res = {}
    for jn in ("J1", "J2"):
        r_w, od, n, cap = build(BUNDLE[jn])
        a0, a1 = TWIST[jn]
        phi = math.radians((a1 - a0) / 2)
        if jn == "J1":
            L = ANCHOR_J1["z_hi"] - ANCHOR_J1["z_lo"]
        else:                                       # J2: the required length, rounded up to 5 mm
            L = max(HOSE["od"] / 2 * phi / GAMMA_DESIGN, 1.0)
            L = math.ceil(L / 5) * 5
        R, eps, short, gamma, T = twist(L, phi, r_w, 0.08)
        res[jn] = dict(r_w=r_w, od=od, n=n, L=L, phi=phi, short=short, gamma=gamma)
    return res


RES = bundles()


def main():
    """Checks [1]-[7]: print the report, write results/cable_v11.md and .json; True when every check passed."""
    lines = []

    def pr(s=""):
        print(s)
        lines.append(s)

    LG = verify.Ledger("cable_v11")
    pr("# Cables and hose through the joints: axial twist bundle (v1.1, review Y2/Y3)")
    pr()
    pr("PU hose 4/6 on the joint axis, silicone wires in one layer around it, tied at an anchor below and above the "
       "joint; the bundle twists between the ties. Neutral (untwisted) at mid-range, so it twists ± half the range.")
    pr()
    pr("| Joint | Wires | Layer r | Bundle OD | Layer capacity | Twist (hard stop to stop) | Free length | Hose "
       "shear | Helix R | Strand strain | Shortening | Torque | Share of cap |")
    pr("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for jn, b in RES.items():
        cap = build(BUNDLE[jn])[3]
        n, r_w, od, L, phi = b["n"], b["r_w"], b["od"], b["L"], b["phi"]
        R, eps, short, gamma, T = twist(L, phi, r_w, 0.08)
        ok = n <= cap and gamma <= GAMMA_MAX and eps <= EPS_MAX and T <= T_SHARE * CAPS[jn]
        LG.check(f"twist {jn}", ok)
        pr(f"| {jn} | {n} | {r_w:.1f} | {od:.1f} | {cap} | ±{math.degrees(phi):.0f}° | {L:.0f} mm | {gamma*100:.1f} "
           f"% | {R:.0f} mm | {eps*100:.3f} % | {short:.2f} mm | {T*1000:.0f} N·mm | {T/CAPS[jn]*100:.1f} % | ")
    pr()
    pr(f"Limits: hose shear ≤ {GAMMA_MAX*100:.0f} %, strand strain ≤ {EPS_MAX*100:.1f} % (high-cycle copper), wires "
       f"≤ one layer, torque ≤ 5 % of the cap (the 1.5 safety factor leaves 33 %).")
    pr()

    pr("## Fit")
    j1 = RES["J1"]
    bore = G4["tube_od"] - 2 * G4["tube_t"]
    for nm, d, need in (("tube bore", bore, 2.0), ("anchor ring P18 (Ø13)", 13.0, 1.0)):
        m = (d - j1["od"]) / 2
        ok = m >= need
        LG.check(f"clearance {nm}", ok)
        pr(f"- J1 bundle Ø{j1['od']:.1f} in the {nm} Ø{d:.1f}: {m:.1f} mm per side (≥ {need}) → "
           f"{'OK' if ok else 'FAIL'}")
    pr(f"- Free twist length J1: anchor ring Z {ANCHOR_J1['z_lo']:.0f} → tie in Q01 at the tube top Z "
       f"{ANCHOR_J1['z_hi']:.0f}.")
    pr()

    pr("## Slack")
    short = max(j1["short"], RES["J2"]["short"])
    bow = 2 / math.pi * math.sqrt(SLACK * min(j1["L"], RES["J2"]["L"]))  # half-sine, excess length SLACK over the span
    room = bore / 2 - j1["od"] / 2
    ok = SLACK >= short + 0.5 and bow <= room
    LG.check("slack and bow", ok)
    pr(f"- The wires shorten by up to {short:.2f} mm at full twist. Assembly: the wires get **{SLACK:.0f} mm more "
       f"length than the hose** between the ties (≥ shortening + 0.5) and are laid on the hose with **½ turn of "
       f"pre-lay** over the free length, so twist changes the lay rather than the length. Bow when untwisted ≈ "
       f"{bow:.1f} mm vs {room:.1f} mm free in the bore → {'OK' if ok else 'FAIL'}. The hose carries the axial "
       f"pull; it is held in printed Ø6 saddles at the ties (a cable tie would squeeze the Ø4 bore).")
    pr("- Tie both ends with J1 (J2) at mid-range, hose and wires untwisted. The manual marks the mid-range "
       "position on the plate.")
    pr()

    pr("## Static bends at the anchors")
    for nm, R_, need in (("hose, anchor → floor (J1)", 18.0, HOSE["R_min"]),
                         ("24AWG wire", 18.0, 5 * WIRE["24AWG"]["od"])):
        ok = R_ >= need
        LG.check(f"bend {nm}", ok)
        pr(f"- {nm}: R {R_:.0f} mm (≥ {need:.0f}) → {'OK' if ok else 'FAIL'}")
    E_HOSE = 3 * HOSE["G"]
    I_h = math.pi / 64 * (HOSE["od"] ** 4 - HOSE["id"] ** 4)
    J_h = math.pi / 32 * (HOSE["od"] ** 4 - HOSE["id"] ** 4)
    for jn in ("J1", "J2"):
        T_cr = 2 * math.pi * E_HOSE * I_h / RES[jn]["L"]  # N·mm, Greenhill (pinned ends)
        T_ = HOSE["G"] * J_h * RES[jn]["phi"] / RES[jn]["L"]
        ok = T_cr >= 3 * T_
        LG.check(f"Greenhill {jn}", ok)
        pr(f"- {jn} hose torsional buckling (Greenhill 2πEI/L): {T_cr:.0f} N·mm vs the twist torque {T_:.0f} N·mm → "
           f"{'OK' if ok else 'FAIL'} (≥ 3×)")
    pr("- Below the anchor ring the bundle bends down (R 18) to the shell floor and runs toward +x (−20°) across "
       "the partition, which is relieved round J1, into the right bay.")
    pr()

    pr("## Conductors")
    pr("| Joint | Signal | Wire | n | I rms | Drop over the run | Note |")
    pr("|---|---|---|---|---|---|---|")
    for nm, w, n, I in BUNDLE["J1"]:
        L_run = RUN_LEN["J1"] if nm != "Z motor" else RUN_LEN["J1"] + RUN_LEN["J2"]
        dv = 2 * I * WIRE[w]["r"] * L_run
        J_ = I / WIRE[w]["a"]
        ok = J_ <= 8.0
        LG.check(f"current {nm} {w}", ok)
        pr(f"| J1 | {nm} | {w} | {n} | {I:.2f} A | {dv:.2f} V ({J_:.1f} A/mm²) | {'OK' if ok else 'FAIL'} |")
    pr()
    pr("Motor phases as twisted pairs (A+/A−, B+/B−); the opto output sits next to its own GND. Steps are low-rate "
       "PWM at 24 V: a few hundred mV of drop are irrelevant for a current-controlled driver.")
    pr()

    pr("## Requirement for module 2 (J2)")
    j2 = RES["J2"]
    pr(f"- J2 bundle: {j2['n']} wires + hose, Ø{j2['od']:.1f}. **Free twist length ≥ {j2['L']:.0f} mm** on the J2 "
       f"axis between the tie in L1 and the tie in L2 (hose shear {j2['gamma']*100:.1f} % at "
       f"±{math.degrees(j2['phi']):.0f}°). The J2 tube bore must pass Ø{j2['od'] + 4:.0f}.")
    pr("- The bundle leaves each tie with a static bend R ≥ 18 mm (hose R_min 15).")
    pr("- Belts and the bundle never share a Z band (review Y2 b–d): the bundle stays inside the tubes and the "
       "lidded channels (open-top duct with snap lids, D54).")
    pr()
    for jn_, r_ in RES.items():
        LG.value(f"{jn_}_free_length", r_["L"], "mm")
        LG.value(f"{jn_}_twist_range", math.degrees(r_["phi"]), "deg")
        LG.value(f"{jn_}_hose_shear", r_["gamma"], "-")
        LG.value(f"{jn_}_shortening", r_["short"], "mm")
    pr(f"**{LG.verdict()}**")
    ok = LG.write(os.path.splitext(OUT)[0] + ".json")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
