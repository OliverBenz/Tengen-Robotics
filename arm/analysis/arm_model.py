"""Lumped mass model of the C1 arm (docs/design/20_concepts, docs/design/21_layout).

Each link is a list of point masses (name, kg, x) with x in metres along the
link from its proximal joint axis. Masses are estimates; update them with
real weights after printing.
"""
import math

from materials import AL6060, STEEL_C45

L1 = 0.300
L2 = 0.300
SPAR_LEN = 0.400


def tube_mass(do, di, length, rho):
    return math.pi * (do**2 - di**2) / 4 * length * rho


SPARS = {
    "Al tube 16x1 (design, D21)": dict(do=0.016, di=0.014, mat=AL6060),
    "Steel rod 10 (on hand)": dict(do=0.010, di=0.0, mat=STEEL_C45),
}


def spar_props(kind):
    s = SPARS[kind]
    I = math.pi * (s["do"]**4 - s["di"]**4) / 64
    m = tube_mass(s["do"], s["di"], SPAR_LEN, s["mat"]["rho"])
    return dict(I=I, m=m, c=s["do"] / 2, **s)


def l2_masses(kind):
    """L2 assembly (module 3 + 4 estimate) relative to the J2 axis; x along L2.

    The J2 rotor (100T pulley + spigot, top flange) rotates with L2 and is counted here.
    """
    sp = spar_props(kind)
    return [
        ("2 spars (x -0.05..0.35)", 2 * sp["m"], 0.150),
        ("J2 rotor: 100T pulley + spigot (printed)", 0.050, 0.000),
        ("J2 rotor: L2 top flange (printed) + dowels/bolts/springs", 0.070, 0.000),
        ("L2 body/cover (printed)", 0.100, 0.150),
        ("head clamp (printed)", 0.020, 0.290),
        ("Z head: 28BYJ-48 + carriage + quill + cup (module 4 estimate)", 0.150, 0.300),
        ("hose + cables along L2", 0.020, 0.150),
    ]


def l1_masses(kind):
    """L1 assembly (module 2) relative to the J1 axis; x along L1 (J2 at +0.300).

    Positions follow analysis/drivetrain.py: J2 intermediate at x = 0.300 - 0.3603,
    M2 at x = intermediate - 0.0524. Bearing masses: SKF 51107 0.075 kg, 6806 0.019 kg.
    """
    sp = spar_props(kind)
    return [
        ("2 spars (x -0.05..0.35)", 2 * sp["m"], 0.150),
        ("L1 J1 adapter + tail block (printed)", 0.180, -0.040),
        ("J2 housing block (printed)", 0.110, 0.300),
        ("J2 bearings 2 x 51107 + 6806", 0.169, 0.300),
        ("J2 intermediate: 72T/30T compound, 2 x 608, axle", 0.070, -0.0603),
        ("M2 NEMA 17 (J2 motor) + 20T", 0.340, -0.1127),
        ("L1 cover/ribs (printed)", 0.060, 0.130),
        ("belts (852 + 202), hose, cables", 0.040, 0.120),
        ("fasteners, inserts, dowels", 0.040, 0.100),
    ]


def resultant(masses):
    m = sum(mm for _, mm, _ in masses)
    mx = sum(mm * x for _, mm, x in masses)
    return m, mx  # total mass, first moment (kg*m)
