"""Material and purchased-part data used by the physics scripts.

All values are typical/approximate (datasheet-class), SI units.
Printed-PETG values are conservative estimates for FDM parts (0.4 nozzle,
>=4 walls, 40-50 % infill near loads). Verify with tests where it matters.
"""
G = 9.81  # m/s^2

# --- PETG, FDM printed (approximate) ---------------------------------------
PETG = dict(
    E=1.8e9,               # Pa, in-plane (XY) modulus
    sigma_t_xy=40e6,       # Pa, tensile strength along the extrusions (XY)
    sigma_t_z=20e6,        # Pa, tensile strength across layers (Z), about 50 % of XY
    sigma_c=50e6,          # Pa, compressive yield
    # Allowables: printed parts, scatter, notch effects, ageing
    allow_short=15e6,      # Pa, short-term or occasional load (XY)
    allow_short_z=8e6,     # Pa, short-term load across layers
    allow_sustained=5e6,   # Pa, permanent load: keeps creep strain small (<~0.5 % over years)
    allow_sustained_z=3e6, # Pa, permanent load across layers
    rho=1270.0,            # kg/m^3 (solid)
)

# --- Spar materials ---------------------------------------------------------
AL6060 = dict(E=69e9, yield_=150e6, rho=2700.0)   # typical extruded Al tube (6060-T6/T66)
STEEL_C45 = dict(E=210e9, yield_=350e6, rho=7850.0)  # linear shaft, h8, unhardened core (conservative)

# --- Bearings (catalogue-class values; dims in m, loads in N) ---------------
BEARINGS = {
    "51107": dict(d=0.035, D=0.052, H=0.012, C=18_600, C0=45_000),
    "51108": dict(d=0.040, D=0.060, H=0.013, C=26_500, C0=62_000),
    "6806":  dict(d=0.030, D=0.042, B=0.007, C=4_500,  C0=3_450),
    "6807":  dict(d=0.035, D=0.047, B=0.007, C=4_750,  C0=4_150),
    "608":   dict(d=0.008, D=0.022, B=0.007, C=3_450,  C0=1_370),
}

# --- Fasteners --------------------------------------------------------------
# Typical preload when "snugged" by hand with a hex key (not torque-controlled), N
BOLT_PRELOAD_SNUG = {"M3": 1500.0, "M4": 2500.0, "M5": 4000.0}
WASHER_OD = {"M3": 0.007, "M4": 0.009, "M5": 0.010}          # DIN 125 washers
WASHER_OD_LARGE = {"M3": 0.009, "M4": 0.012, "M5": 0.015}    # DIN 9021 (wide)
HOLE_D = {"M3": 0.0034, "M4": 0.0045, "M5": 0.0055}

# --- Motors -----------------------------------------------------------------
NEMA17_HOLD = 0.40   # N*m, typical 40-48 mm NEMA 17 holding torque (unknown model -> assumption)
