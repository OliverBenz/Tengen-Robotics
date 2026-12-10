"""Catalogue and datasheet masses of bought parts (kg) and material densities (kg/mm³).

Assumptions are marked in analysis/arm_v1.py, which builds the arm's mass model from these.
"""

__all__ = ["MASS"]

MASS = {
    "51108": 0.110, "51107": 0.075, "6808": 0.026, "6807": 0.025, "608": 0.012,
    "NEMA17": 0.340, "pulley20T": 0.008, "28BYJ": 0.037,
    "MGN7_rail_per_m": 0.22, "MGN7H": 0.015,
    "MGN9_rail_per_m": 0.38, "MGN9C": 0.026,  # HIWIN MGN9R / MGN9C catalogue weights
    # Al 20 x 1.5: 2.70 g/cm³ x pi/4 (20² - 17²) = 0.235 kg/m (m2pre L15)
    "Al16x1_per_m": 0.127, "Al20x1.5_per_m": 0.235, "belt6_per_m": 0.0077, "belt9_per_m": 0.0116, "belt10_per_m": 0.0129,
    "cable_per_m": 0.025, "hose_per_m": 0.009,
    "controller": 0.080, "pump": 0.060, "valve": 0.030, "switch": 0.002, "cup": 0.008,
    "rho_steel": 7.85e-6, "rho_petg": 1.27e-6, "rho_rubber": 1.2e-6,  # kg/mm³
}
