"""What the printer does, and the correction measured on the fit coupon.

Fit model: every printed fit has a CAD value and a feature class (fits.py). The CAD diameter is

    cad(name) = FIT[name].cad + DELTA[class]

PRINT holds the assumed behaviour of the printer (a Bambu Lab A1 class machine with PETG). COMP_ASSUMED is the
compensation the FIT values already contain. DELTA is what the fit coupon (hardware/test_print/) showed on top of that:

    DELTA[class] = (measured CAD - printed) - COMP_ASSUMED[class]

After measuring a coupon, set DELTA and rebuild the CAD. analysis/coupon_fit.py derives the values below (D66).
"""

__all__ = ["PRINT", "COMP_ASSUMED", "DELTA", "GT2_GROW", "GT2_SCALE"]

PRINT = dict(
    hole_bias=-0.15, hole_scatter=0.08,  # vertical holes print undersize on diameter (mm), +- scatter
    boss_bias=+0.05, boss_scatter=0.08,  # outer diameters print slightly oversize
    z_quant=0.10,                        # +- half a 0.2 mm layer
    elephant=0.20,                       # first-layer flare (mm), bottom 0.3 mm
    warp_large=(0.10, 0.40),             # flatness of a 230 x 240 mm PETG plate (mm), good .. poor
    warp_small=(0.02, 0.06),             # flatness of a ~100 mm part
    concentric=(0.03, 0.08),             # run-out between features of one part
    shrink=(0.003, 0.005),
    # Overhang rules of the CAD print check (cadlib.overhang_scan):
    bridge_span=30.0,   # mm: a flat ceiling held on two opposite sides prints unsupported (PETG, A1 bridge settings;
                        # an assumption: common slicer test towers pass 30-40 mm)
    overhang_run=1.5,   # mm: a down face within this distance of a wall below prints (about 3 perimeters' step-out)
    overhang_max=60.0,  # mm²: largest unsupported down-facing face the CAD gate accepts
)

# Compensation (CAD - printed, on diameter) that the FIT values assume, per feature class.
COMP_ASSUMED = {
    "hole_L": -PRINT["hole_bias"],  # vertical holes >= 20 mm (bearing seats, sockets)
    "hole_S": -PRINT["hole_bias"],  # vertical holes < 20 mm (sleeves, bolts, pockets)
    "boss": -PRINT["boss_bias"],    # outer diameters (journals)
    "rib": -PRINT["hole_bias"],     # crush-rib tip circle
}

# Measured correction per class, from the reference coupon (plate 1, calipers, 2026-12-08; D66):
#   hole_L    B1-B3 plain Ø47.00 printed 46.88 (comp +0.12 vs +0.15 assumed): -0.03 is inside the scatter -> 0
#   hole_S    head parts (H10): 4.20 -> 4.05, 3.40 -> 3.20, 4.00 -> 3.90: mean comp +0.15 = assumed -> 0
#   boss      C1-C3 plain Ø35.06 printed 35.04 (comp +0.02 vs -0.05 assumed): +0.07 (the sand bands must print over 35.00)
#   rib       A1-A3 rib tips CAD 47.23 printed 47.44: the tiny ribs print ~0.11 mm/side short. -0.30 (full: -0.36), so
#             the tips land ~0.13 over the ring on diameter (centring within 0.07 radial), never a press even if taller
#             ribs print truer (~0.09 then). Not for bond_8 (fits.BOND_RIB.no_rib_delta)
#   rib_boss  D1-D3 band rib tips CAD 34.87 printed 34.74 (two readings at 35.02/35.05): +0.02 on top of 'boss' (+0.09
#             of the full +0.18), so the worst tip stays under 35.15: a hand push, sand one rib if tight
DELTA = {"hole_L": 0.0, "hole_S": 0.0, "boss": 0.07, "rib": -0.30, "rib_boss": 0.02}

# Printed GT2 pulleys (cadlib.gt2_pulley)
GT2_GROW = 0.05    # mm: extra groove radius; chosen from coupon G1..G3
GT2_SCALE = 1.004  # tooth-profile scale for PETG shrink (0.3-0.5 %, analysis/print_tolerances). Applied in the CAD,
                   # never in the slicer: a slicer scale would also scale bores and journals (lesson E8)
