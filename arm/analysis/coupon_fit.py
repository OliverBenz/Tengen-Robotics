"""Fit coupon plate 1: derive params.DELTA from the reference caliper readings, D66.

    python3 analysis/coupon_fit.py      -> analysis/results/coupon_fit.txt

Readings are copied here (this script never parses the sheet). For each feature:
CAD Ø (from params with DELTA = 0, i.e. what the coupon was printed with), printed mean, measured compensation
(CAD - printed) and the correction against the assumed compensation. Then the chosen DELTA predicts the next print.
"""
import os
import statistics as st
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hardware", "lib"))
import params as P  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "coupon_fit.txt")

# caliper readings (1st, 2nd) per piece, plate 1
A_TIP = [47.37, 47.44, 47.32, 47.48, 47.41, 47.59]     # 6807 glue bores, over the rib tips
A_BORE = [47.53, 47.57, 47.60, 47.56, 47.63, 47.58]    # same, between the ribs
B = [46.83, 46.94, 46.85, 46.95, 46.87, 46.86]         # 6807 sand-to-fit bores (plain)
C = [35.18, 35.02, 35.08, 34.95, 34.93, 35.08]         # Ø35 sand-to-fit bands (plain boss)
D_TIP = [34.54, 34.67, 34.56, 35.02, 34.59, 35.05]     # Ø35 glue bands, over the rib tips
D_BAND = [34.40, 34.46, 34.40, 34.45, 34.48, 34.46]    # same, between the ribs
HOLE_S = [(4.20, 4.05), (3.40, 3.20), (4.00, 3.90)]    # head parts (lesson H10): CAD, printed

# what the coupon was printed with (DELTA all 0 at the time)
CA = P.COMP_ASSUMED
A_TIP_CAD = P.BOND_RIB.mate["bond_6807_od"] + P.BOND_RIB.tip_clear + CA["rib"]
A_BORE_CAD = P.FIT["bond_6807_od"].cad
B_CAD = P.FIT["seat_6807_sand"].cad
C_CAD = P.FIT["band_6807_sand"].cad
D_TIP_CAD = P.BOND_RIB.mate["bond_6807_id"] - P.BOND_RIB.tip_clear + CA["boss"]
D_BAND_CAD = P.FIT["bond_6807_id"].cad

def row(L, name, cad, meas, cls):
    """One feature: append its line to L and return the full DELTA it implies (measured - assumed compensation)."""
    m = st.mean(meas)
    comp = cad - m
    L.append(f"{name:28s} CAD {cad:7.3f}  printed {m:7.3f} (min {min(meas):.2f} max {max(meas):.2f})  comp "
             f"{comp:+.3f}  assumed {CA[cls]:+.3f}  full DELTA {comp - CA[cls]:+.3f}")
    return comp - CA[cls]


def main():
    """Print and write the derivation and the prediction for the next print; True when every prediction passes."""
    L = []
    L.append("Fit coupon plate 1: measured compensation per feature (DELTA = measured comp - assumed comp)")
    row(L, "A bond bore, between ribs", A_BORE_CAD, A_BORE, "hole_L")
    dB = row(L, "B plain bore (sand seat)", B_CAD, B, "hole_L")
    dC = row(L, "C plain band (sand band)", C_CAD, C, "boss")
    row(L, "D glue band, between ribs", D_BAND_CAD, D_BAND, "boss")
    dA = row(L, "A rib tips (bore)", A_TIP_CAD, A_TIP, "rib")
    dD = row(L, "D rib tips (band)", D_TIP_CAD, D_TIP, "boss")
    hs = st.mean(c - p for c, p in HOLE_S)
    L.append(f"{'small holes (H10)':28s} mean comp {hs:+.3f}  assumed {CA['hole_S']:+.3f}  full DELTA "
             f"{hs - CA['hole_S']:+.3f}")
    L.append(f"rib height lost per side: bore "
             f"{((st.mean(A_BORE) - st.mean(A_TIP)) - (A_BORE_CAD - A_TIP_CAD)) / -2:+.3f}, band "
             f"{((st.mean(D_TIP) - st.mean(D_BAND)) - (D_TIP_CAD - D_BAND_CAD)) / -2:+.3f}")
    L.append("")
    L.append(f"chosen DELTA {P.DELTA} (params/printer.py; rib and rib_boss deliberately short of the full value, D66)")

    # prediction for the next print with the chosen DELTA (same per-feature offsets as measured)
    tipA = P.bond_ribs("bond_6807_od")[0]
    predA = tipA - (A_TIP_CAD - st.mean(A_TIP))
    band, tipD = P.bond_ribs_boss("bond_6807_id")[:2]
    predD = tipD - (D_TIP_CAD - st.mean(D_TIP))
    predDmax = tipD - (D_TIP_CAD - max(D_TIP))
    predC = P.cad("band_6807_sand") - (C_CAD - st.mean(C))
    predCmin = P.cad("band_6807_sand") - (C_CAD - min(C))
    predB = P.cad("seat_6807_sand") - (B_CAD - st.mean(B))
    predBmax = P.cad("seat_6807_sand") - (B_CAD - max(B))
    L.append("prediction for the next print:")
    checks = [
        ("6807 glue bore rib tips over the ring (47.00): 0.00..0.25", predA - 47.0, 0.0, 0.25),
        ("6807 glue band rib tips under the ring (35.00), mean: 0.00..0.25", 35.0 - predD, 0.0, 0.25),
        ("  worst tip (35.05 reading): press <= 0.15 (sand a rib)", predDmax - 35.0, -1.0, 0.15),
        ("sand band over 35.00, mean: 0.03..0.25", predC - 35.0, 0.03, 0.25),
        ("  smallest reading still over 35.00 - 0.02", predCmin - 35.0, -0.02, 1.0),
        ("sand bore under 47.00, mean: 0.03..0.25", 47.0 - predB, 0.03, 0.25),
        ("  largest reading still under 47.00", 47.0 - predBmax, 0.0, 1.0),
    ]
    ok = True
    for name, v, lo, hi in checks:
        good = lo <= v <= hi
        ok &= good
        L.append(f"  {'PASS' if good else 'FAIL'} {name}: {v:+.3f}")
    L.append("VERDICT " + ("PASS" if ok else "FAIL"))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
