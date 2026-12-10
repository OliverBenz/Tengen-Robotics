"""Printed fits: every hole, bore and band that meets a bought part, and the rib features that make them play-free.

FIT[name] holds the CAD value before correction, the feature class (printer.DELTA), the mating part's nominal
diameter and the wanted window (printed - mating part, on diameter, print scatter included; holes and bosses alike,
review K3). Build scripts never use FIT[...].cad directly; they call cad(name), which adds the coupon correction.

Two rib families (D36, D56):
  crush ribs (RIB, rib_tip, rib_bore)      bearing seats where the ring touches only rib tips (historic press seats)
  bond ribs (BOND_RIB, bond_ribs[_boss])   glue bores and bands: ribs centre the part, epoxy fills the gap, no press
"""
from __future__ import annotations   # type hints like float | None on Python < 3.10 (older FreeCAD)

from dataclasses import dataclass

from .printer import COMP_ASSUMED, DELTA
from .vendor import BRG, TUBE25, Spec

__all__ = ["Fit", "FIT", "cad", "RIB", "rib_r", "rib_tip", "rib_bore", "BOND_RIB", "RIB_TIP_CAP", "bond_ribs",
           "bond_ribs_boss", "THREAD", "COLLAR_KEY"]


@dataclass
class Fit:
    """One printed fit. cad: CAD diameter before DELTA; cls: feature class (printer.DELTA key); mate: nominal diameter
    of the mating part; want: wanted (printed - mate) window on diameter; note: what the fit is for."""

    cad: float
    cls: str
    mate: float
    want: tuple
    note: str = ""


FIT = {
    # ---- bearing seats, plain (reference only: real seats use ribs)
    "seat_6807": Fit(47.15, "hole_L", 47.0, (-0.05, 0.0), "hand press, zero play"),
    "seat_608": Fit(22.12, "hole_L", 22.0, (-0.06, 0.0),
                    "hand press (was 22.05 in v2: predicted -0.10, too tight); superseded by bond_608_od"),
    "seat_608_sand": Fit(22.00, "hole_L", 22.0, (-0.25, 0.0),
                         "J2 sled boss, lower 608 outer ring (stationary, point load from the belts): prints undersize, "
                         "sanded until the ring slides in without rock, NOT glued (m2pre L25)"),
    "bond_608_od": Fit(22.60, "hole_L", 22.0, (0.30, 0.70),
                       "v4.2 epoxy rib bore for a 608 outer ring (J1 deck cage + foot, J2 sled): no press, "
                       "zero play from the glue (review j1cad G4: the press window -0.06...0 is narrower than the scatter)"),
    # ---- journals (printed slightly oversize, sized to the bearing)
    "journal_6807": Fit(34.95, "boss", 35.0, (-0.02, 0.02), "slide/transition, zero play"),
    "journal_6808": Fit(40.03, "boss", 40.0, (0.0, 0.16),
                        "v3.3 sand-to-fit band (prints 40.00-40.16, always oversize): sanded until the 6808 just slides, "
                        "then bonded (review W6: e <= 0.01)"),
    "journal_51108": Fit(39.87, "boss", 40.0, (-0.16, 0.0),
                         "lower 51108 shaft-washer band below the 6808: always a slide (prints 39.92 ± 0.08)"),
    "seat_6808": Fit(52.25, "hole_L", 52.0, (0.0, 0.20),
                     "v3.3 J1 housing: plain slide bore (prints 52.10 ± 0.08): stationary outer ring, stationary load, "
                     "axially free (review W5/W6/W11: no press)"),
    # ---- sockets, sleeves, holes
    "socket_16": Fit(16.30, "hole_L", 16.0, (0.05, 0.40), "bonded spar socket, glue gap"),
    "socket_20": Fit(20.30, "hole_L", 20.0, (0.05, 0.40),
                     "bonded L1 spar socket (Al 20 x 1.5, review m2pre L15), glue gap"),
    "socket_25_gap": Fit(26.20, "hole_L", 25.4, (0.5, 0.8),
                         "J2 tube in the L1 floor: plain glue bore, NO ribs, so the fixture can tilt the tube to the J1 "
                         "axis (review m2pre L9); clearance on the largest accepted tube 25.4, 1.5 diametral on the "
                         "smallest (24.6), non-sag epoxy"),
    "sleeve": Fit(6.10, "hole_S", 6.0, (-0.10, 0.02), "light press"),
    "m3": Fit(3.40, "hole_S", 3.0, (0.10, 0.60), "clearance"),
    "m4": Fit(4.50, "hole_S", 4.0, (0.10, 0.70), "clearance"),
    "m5": Fit(5.50, "hole_S", 5.0, (0.10, 0.80), "clearance"),
    "tap_m5": Fit(4.55, "hole_S", 4.4, (-0.30, 0.20),
                  "M5 screw cuts its own thread in PETG (low load: Z idler bolt). Drawn 4.55 so it prints ~4.4: the "
                  "reference printer made the 4.20 hole 4.05 (H04, 2026-12-06), too tight to turn by hand"),
    "tap_m2": Fit(1.80, "hole_S", 1.65, (-0.15, 0.15),
                  "M2 screw cuts its own thread in PETG (KW11 home switches on P07 and Q15). Drawn 1.80 so it prints "
                  "~1.65, like tap_m5; a 2.2 hole (P07 before 2026-12-11) left the 2.0 mm screw almost nothing to cut"),
    "m8_slot": Fit(8.60, "hole_S", 8.0, (0.15, 0.80), "clearance"),
    "spacer_bore": Fit(12.50, "hole_S", 12.0, (0.10, 0.80), "Ø12 printed spacer through the 30T"),
    "insert_m3": Fit(4.00, "hole_S", 4.0, (-0.30, 0.10), "heat-set insert hole (vendor value)"),
    "insert_m4": Fit(5.60, "hole_S", 5.6, (-0.30, 0.10), "heat-set insert hole (vendor value)"),
    "insert_m2": Fit(3.20, "hole_S", 3.2, (-0.30, 0.10), "M2 heat-set insert hole (vendor value; the screw kit to measure)"),
    "m2": Fit(2.40, "hole_S", 2.0, (0.10, 0.60), "clearance"),
    "m10": Fit(10.60, "hole_S", 10.0, (0.10, 0.90), "clearance (spring plunger body thread in the cage floor)"),
    "dowel3_pilot": Fit(2.70, "hole_S", 2.9, (-0.40, -0.10), "pilot, drilled 2.9 at assembly (match drill)"),
    "dowel4_pilot": Fit(3.85, "hole_S", 3.9, (-0.40, -0.10),
                        "pilot prints 3.70: the 3.9 drill removes 0.1 per side and follows it (review W9); match-drilled"),
    "spring_pocket": Fit(6.30, "hole_S", 6.0, (0.10, 0.40),
                         "guides the 6-spring stack, the Ø6 plunger and the M6 set screw (review R3)"),
    "insert_m6s": Fit(8.00, "hole_S", 8.0, (-0.30, 0.10), "M6 short heat-set insert hole (vendor value)"),
    # ---- module 1 v4 (D50)
    "seat_6807_slide": Fit(47.15, "hole_L", 47.0, (0.02, 0.15),
                           "v4.1 upper J2 6807 outer ring (point load): coupon-tuned drop-in slide, ≤ 0.15 clearance "
                           "(review Z5); hand-sand if tight (D49)"),
    "bond_35": Fit(35.40, "hole_L", 35.0, (0.10, 0.50), "v4 glue bore on the Ø35 Al tube (pulley, Q01); centred by bond_ribs"),
    # ---- module 1 v4.2 (D56)
    "seat_6807_sand": Fit(47.00, "hole_L", 47.0, (-0.25, 0.0),
                          "v4.2 J2 upper 6807 outer ring (point load): bore prints always undersize, sanded (paper on the "
                          "printed mandrel in a hand drill) until the ring drops in and does not rock: 0.01-0.06 (D56, "
                          "review B-10)"),
    "bond_25": Fit(26.00, "hole_L", 25.0, (0.40, 1.10),
                   "v4.2 glue bore on the Ø25 Al tube (rotor pulley band, Q01): rib tips at 25.4 + tip_clear, epoxy fills "
                   "≤ 0.70 radial at the smallest accepted tube (24.6)"),
    "band_6807_sand": Fit(35.06, "boss", 35.0, (0.0, 0.20),
                          "v4.2 rotor band under the floating upper 6807 inner ring: prints always oversize, sanded until "
                          "the ring just slides (no rock), like journal_6808 (D56)"),
    "bond_6807_od": Fit(47.60, "hole_L", 47.0, (0.30, 0.70),
                        "v4.2 epoxy bore for a 6807 outer ring (J1 housing): bond-rib tips at zero interference, no press "
                        "(D56, review B-8)"),
    "bond_6807_id": Fit(34.40, "boss", 35.0, (-0.70, -0.40),
                        "v4.2 epoxy band for the lower 6807 inner ring on the printed rotor: bond-rib tips at zero "
                        "interference (D56)"),
    # ---- fit coupon v4.2 (review B-9)
    "pocket_coil": Fit(7.60, "hole_S", 7.0, (0.30, 0.90),
                       "coil-spring pocket (0.8 x 7 x 20): the spring drops in and stands upright (B-4)"),
    "bond_8": Fit(8.60, "hole_S", 8.0, (0.30, 0.70),
                  "glue bore on an Ø8 pin / tube (J2 30T/72T on the dowel pin, Z quill in the slider): 4 centring ribs"),
    "nut_slot_m3": Fit(5.90, "hole_S", 5.5, (0.10, 0.60), "DIN 562 M3 square-nut slot width (pusher cassette)"),
    "pusher_bore": Fit(34.60, "hole_L", 34.0, (0.30, 1.00), "J1 pusher / spring plate bore: slides over the M34 collar thread crests"),
}


def cad(name: str, offset: float = 0.0) -> float:
    """CAD diameter of a fit, coupon correction included."""
    f = FIT[name]
    return round(f.cad + DELTA[f.cls] + offset, 3)


# ------------------------------------------------------------------------------------- crush-rib bearing seats (G1)
# The bearing touches only the rib tips; the bore between the ribs has clearance, so the printed scatter of the bore
# does not matter and the ribs deform locally (zero play, moderate press force).
RIB = Spec(
    interf=0.20,         # rib-tip interference on diameter, printed (chosen from the coupon: 0.10 / 0.20 / 0.30)
    height=0.45,         # rib height above the bore wall (printed)
    r=1.0,               # rib profile radius (semicircular ribs, ~1.7 mm wide at the wall)
    r_n={"6807": 2.0},   # wider ribs where a stationary load sits on them (J1 lower seat, review P12): ~2.4 mm wide
    n={"6807": 18, "6808": 12, "608": 8},  # 6807: 18 for the stationary J1 belt load, <= 5 MPa per rib (review P12)
    chamfer=0.6,         # lead-in chamfer at the seat mouth
)


def rib_r(brg: str) -> float:
    """Rib profile radius for this bearing seat."""
    return RIB.r_n.get(brg, RIB.r)


def rib_tip(brg: str, interf: float | None = None) -> float:
    """CAD diameter of the rib-tip circle of a bearing seat."""
    i = RIB.interf if interf is None else interf
    return round(BRG[brg].D - i + COMP_ASSUMED["rib"] + DELTA["rib"], 3)


def rib_bore(brg: str, interf: float | None = None) -> float:
    """CAD diameter of the bore between the ribs."""
    return round(rib_tip(brg, interf) + 2 * RIB.height, 3)


# ---------------------------------------------------------------------------------- glue bores with bond ribs (D56)
# One model for every glue bore and band: the coupon and every CAD script call bond_ribs / bond_ribs_boss (review K1).
BOND_RIB = Spec(
    tip_clear=0.08,  # mm on Ø: rib tips drawn this far clear of the mating part, so +scatter prints at most zero
                     # interference (j1_v4 S13)
    r=1.0, n=6,      # rib profile radius and count (default)
    n_fit={"bond_8": 4}, r_fit={"bond_8": 0.6},
    # bond_8: 4 small ribs (r 0.6) on a steel pin, not on the coupon: keep the assumed tips (review coupon_fit C2: a
    # true-printing small rib with DELTA rib would press 0.22 on the pin and wipe the glue)
    no_rib_delta=("bond_8",),
    mate={"bond_6807_od": 47.0, "bond_35": 35.0, "bond_25": TUBE25.od_accept[1], "bond_8": 8.0, "bond_6807_id": 35.0,
          "bond_608_od": 22.0},
)

# The CAD rib tips of glue seats are drawn up to ~0.07 mm into the nominal ring or pin (DELTA rib, D66): they print
# clear. The CAD checks accept a rib-tip overlap up to this volume on glue-rib seats only; a wrong seat size (0.1 mm all
# round a 6807) overlaps ~100 mm³ and still fails.
RIB_TIP_CAP = 2.0  # mm³


def bond_ribs(fit: str) -> tuple[float, float, int, float]:
    """Glue BORE with centring ribs: (rib-tip Ø, bore Ø, rib count, rib radius).

    The tips print BOND_RIB.tip_clear over the mating part (the largest accepted size for the tube); the glue fills
    between the ribs. The tips tune with class 'rib', the bore with its FIT class."""
    d_rib = 0.0 if fit in BOND_RIB.no_rib_delta else DELTA["rib"]
    tip = round(BOND_RIB.mate[fit] + BOND_RIB.tip_clear + COMP_ASSUMED["rib"] + d_rib, 3)
    return tip, cad(fit), BOND_RIB.n_fit.get(fit, BOND_RIB.n), BOND_RIB.r_fit.get(fit, BOND_RIB.r)


def bond_ribs_boss(fit: str) -> tuple[float, float, int, float]:
    """Glue BAND with centring ribs on a printed boss: (band Ø, rib-tip Ø, rib count, rib radius).

    The tips print BOND_RIB.tip_clear under the mating bore; both tune with class 'boss' (review K2)."""
    tip = round(BOND_RIB.mate[fit] - BOND_RIB.tip_clear + COMP_ASSUMED["boss"] + DELTA["boss"] + DELTA["rib_boss"], 3)
    return cad(fit), tip, BOND_RIB.n_fit.get(fit, BOND_RIB.n), BOND_RIB.r_fit.get(fit, BOND_RIB.r)


# ----------------------------------------------------------------------------------------------- printed threads
THREAD = Spec(d=34.0, p=2.0, c_male=0.2, c_nut=0.4,
              source="printed ISO 60° M34 x 2 (J1 collar + nut, j1_v4): diametral clearances off nominal; c_nut chosen from "
                     "coupon nuts N1-N3 (0.2 / 0.4 / 0.6)")
COLLAR_KEY = Spec(dx=1.0, clr=0.3,
                  source="J1 collar key flats (pusher + spring plate keyed, no torque in service): flats dx below the thread "
                         "major radius (above the root, full material), keyed bores clr wider flat to flat; coupon T/P (K4)")
