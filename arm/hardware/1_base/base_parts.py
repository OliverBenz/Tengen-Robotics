"""Module 1 parts: the base and the J1 joint, design v4.2 (D56: printed rotor on a commodity Al tube 25 x 2; D47/D49
buildability). Geometry only: build() draws every printed part, bought part and tool into the FreeCAD document "Base".
base_checks.py checks the document; build_parts.py runs both and exports.

J1 joint v4.2 (analysis/j1_v4.py GEO, every dimension from there or params):
  - P03 ROTOR, one print: cam + dog, 120T GT2-15, hub on the lower inner ring, lower band with bond ribs (glued ring),
    upper sand-to-fit band (floating ring), keyed M34x2 collar; Ø25 tube glued in the pulley band, floating above.
  - P10 HOUSING, one print: both 6807 outer rings glued in bond-rib bores against the central web (glue-relief grooves).
  - Preload loop on the rotor: P17 keyed pusher (10 spring pockets, 3 square-nut slots) -> 10 coil springs -> P19 keyed
    spring plate -> P20 collar nut set flush with the collar top. Tools: P21 nut spanner, P22 split clips (cassette).
  - Q01 interface stub (module 2) on the tube top, blind socket, recess over the plate roof (jig pads).
Drive deck v4.2 (analysis/j1deck_v1.py GEO, D58): P05 pulley pair glued on a rotating Ø8 g6 shaft in two 608s, P05b cage
  (arm + wall) and P05c foot on an MGN9H, P06 motor hanger on a second MGN9H, one 150 mm rail on the plate underside,
  M4 threaded-rod pulls with P23 knobs above the plate. Kept from v4.0: shell, lugs, stop block P16 and pads, home switch, P18.

Layout of this file: inputs and shared positions; helpers; one function per printed part (returns its shape); add_*()
functions for groups of bought parts and tools; build(), which files everything in the document in a fixed order.
G4 = j1_v4.GEO, JD = j1deck_v1.GEO and P = params are the single sources; the few numbers typed here are layout choices
with their reason.

Frame: J1 axis = Z axis, origin = shell underside, +Y toward the human. J1 angle from +Y, positive toward +X. The drive
deck is drawn in its own frame (u along the belt line, y across it) and turned into place by dk().
"""
import math
import os
import sys

import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "1_base")
for _p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import cable_v11  # noqa: E402
import drivetrain  # noqa: E402
import j1_v4  # noqa: E402
import j1deck_v1  # noqa: E402
import j1deck_v1 as JDM  # noqa: E402
import params as P  # noqa: E402
from cadlib import (box, boss_rib_tool, cbox, cyl, gt2_pd, gt2_pulley, hull_belt, iso_thread, polar, ring,  # noqa: E402
                    rounded_rect, teardrop_tool, rib_seat_tool, text_solid)
from partsdoc import PartsDoc  # noqa: E402

DOC = "Base"
TOOTHED = True                               # draw the GT2 teeth (False: plain discs, faster while changing the layout)
J1G = P.J1
G4 = j1_v4.GEO
JD = j1deck_v1.GEO

# ---------------------------------------------------------------- drivetrain (single source)
DT = drivetrain.design()
Z1A, Z1B, BELT1, C1 = DT["J1 stage 1 (motor -> intermediate)"]
Z2A, Z2B, BELT2, C2 = DT["J1 stage 2 (intermediate -> J1 hub)"]
ANG_U = JD["ang_u"]
U = V(math.cos(math.radians(ANG_U)), math.sin(math.radians(ANG_U)), 0)
INTER = U * JD["u_I"]
YD = V(math.cos(math.radians(JD["y_dir"])), math.sin(math.radians(JD["y_dir"])), 0)   # deck +y (rail side, -x)
MOTOR = U * JD["u_M"]

# ---------------------------------------------------------------- vertical stack (Z, mm)
Z = dict(floor=JDM.FLOOR_TOP, shell_top=72.0, plate_t=15.0)
Z["plate_top"] = Z["shell_top"] + Z["plate_t"]                         # 87
assert abs(Z["shell_top"] - G4["plate_z"][0]) < 1e-6 and abs(Z["plate_top"] - G4["plate_z"][1]) < 1e-6
Z["st1"] = JD["st1_z"]                                                   # 11.5 band (9 or 10 mm belt, j1deck D4)
Z["st2"] = G4["band_z"]                                                 # 40..56 (GT2-15)
Z["fl_lo"] = (Z["st2"][0] - 1.5, Z["st2"][0])
Z["fl_hi"] = (Z["st2"][1], Z["st2"][1] + 1.5)                          # 56..57.5
Z["cam"] = (G4["pulley_z"][0], Z["fl_lo"][0])                            # 32.5..38.5
Z["hub"] = (Z["fl_hi"][1], G4["lo_brg_z"][0])                           # 57.5..62: pushes the lower inner ring
Z["stop_dog"] = (Z["fl_hi"][1], Z["shell_top"] - 1.5)                    # 1.5 below the plate (G4)
Z["stop_block"] = (Z["hub"][1] - 0.5, Z["shell_top"])                    # 61.5..72 (P16 under the plate)
Z["motor_face"] = JD["motor_face"]
Z["neck"] = (G4["up_brg_z"][1], G4["up_brg_z"][1] + 0.5)                 # plain neck under the thread start
Z["thread"] = (Z["neck"][1], G4["rotor_z"][1])                           # M34x2 collar: pusher, plate rim and nut on it
Z["flange"] = (Z["plate_top"], Z["plate_top"] + 5.0)                     # housing flange on the plate top

FIT = dict(m3=P.cad("m3"), m4=P.cad("m4"), m8=P.cad("m8_slot"), sleeve=P.cad("sleeve"), insert_m3=P.cad("insert_m3"),
           insert_m4=P.cad("insert_m4"), b608=P.cad("seat_608"), spacer_bore=P.cad("spacer_bore"),
           band_sand=P.cad("band_6807_sand"), pusher_bore=P.cad("pusher_bore"), nut_slot=P.cad("nut_slot_m3"))
BT_TIP, BT_BORE, BT_N, BT_R = P.bond_ribs("bond_25")          # tube in the rotor pulley band
BO_TIP, BO_BORE, BO_N, BO_R = P.bond_ribs("bond_6807_od")     # outer rings in the housing
BI_BAND, BI_TIP, BI_N, BI_R = P.bond_ribs_boss("bond_6807_id")  # lower inner ring on the rotor
TH = P.THREAD
KEY_X = TH.d / 2 - P.COLLAR_KEY.dx                     # collar flats (key for pusher and plate): 1 mm off the thread major, above the root
KEY_CLR = P.COLLAR_KEY.clr                               # flat-to-flat clearance of the keyed bores
GROOVE = 1.0                                 # glue-relief groove 1 x 1 at bonded face corners (S5)
N_SP = j1_v4.N_SP
SP_ANG = [36.0 * k for k in range(N_SP)]
CAS_ANG = [SP_ANG[k] + 18.0 for k in (0, 3, 7)]   # cassette screws between pockets, not 3-fold symmetric (E13)
BASE = dict(x=(-115.0, 115.0), y=(-190.0, 50.0), wall=3.2, r_corner=8.0)
NEMA = dict(w=42.3, l=48.0, pcd=31.0, boss=22.0, shaft=24.0)
J1_RANGE = (-50.0, 160.0)
STOPS = J1G["stop_deg"]
SWITCH_ANG = J1G["switch_ang"]
CAM_ANG = SWITCH_ANG - 50.0
LUG = dict(w=40.0, l=25.0, t=8.0)
PLATE_BOLTS = [(-75, -180), (105, -168), (-105, 40), (105, 40), (-105, -70), (105, -70), (0, -180), (-55, 40), (55, 40)]
R_H = 29.0                                   # housing body radius
R_HOLE = R_H + 0.5                           # plate hole
R_HF, R_HB = 45.0, 38.0                      # housing flange radius, bolt circle
HB_ANG = [25.0, 145.0, 250.0]                # housing bolts: not 3-fold symmetric (E13), clear of the switch and the yoke
DOG_C = 90.0
BUMP_T = P.PAD.t - P.PAD.recess
PAD_Z = (Z["stop_dog"][1] - 0.2 - P.PAD.h, Z["stop_dog"][1] - 0.2)
PAD_R = (33.5, 33.5 + P.PAD.w)
A18, R18 = 168.0, 50.0                       # P18 bundle-anchor leg: outside the pulley (r 43.5) and the stage-2 belt
Z_ARM = (G4["pulley_z"][0] - 1.5 - 4.0, G4["pulley_z"][0] - 1.5)   # anchor arm 1.5 below the pulley
SB_BOLT_R = 52.0                              # stop-block screws outside the housing flange (R 45)
SB_ANG = [185.0, 230.0]                      # stop-block bolts: clear of the housing bolts and the intermediate
x0, x1 = BASE["x"]                           # shell outline
y0, y1 = BASE["y"]
w = BASE["wall"]
LUG_X = [sx * (x1 - LUG["w"] / 2) for sx in (-1, 1)]
# lug screws +-6.5 from the lug centre (the inner wide washer clears the rounded shell corner) (1_base/build_assembly.py
# 2026-12-08): at +-10 the outer screw ran into the plate-bolt boss (now: right rear corner bolt y -180 -> -168, clear of
# the nylock and the screw tip; left rear corner x -105 -> -75, because at y -168 it met the deck rail) and its washer
# sat on the lug's gusset rib (ribs at +-14..18; a DIN 125 under the head, the wide DIN 9021 only inside)
LUG_SCREW_DX = (-6.5, 6.5)
# heat-set inserts in the printed parts, counted for the BOM (the assembly finds each hole and checks this count)
INSERTS = {"M4 housing": len(HB_ANG), "M3 rail": len(JD["rail_holes"]), "M4 shell": len(PLATE_BOLTS), "M3 anchor": 2,
           "M4 stop block": len(SB_ANG), "M3 foot": 2, "M3 switch bracket": 2}
# J1 glue alignment arrow (L8). J1 is measured from +Y, positive toward +X (this file's frame), so L1 points at
# 90 - J1 from +X; the Q01 line sits q01_mark_ang further on (L1 frame, from L1). Review m2release M1: was J1 + mark
# (210 deg off).
ARROW_A = (90.0 - P.ARM["glue_j1"] + P.ARM["q01_mark_ang"]) % 360.0
ARROW_R = P.ARM["p01_arrow_r"]               # arrow from r0 (tip) to r1


def stop_faces():
    half = J1G["dog_deg"] / 2
    return DOG_C - STOPS[0] + half, DOG_C - STOPS[1] - half + 360.0


def local_box(ang, x0, x1, y0, y1, z0, z1):
    b = box(x0, x1, y0, y1, z0, z1)
    b.rotate(V(0, 0, 0), V(0, 0, 1), ang)
    return b


def at(r, a):
    return polar(r, a)


lo_f, hi_f = stop_faces()                    # stop-block faces the dog presses on (deg)


def dk(shape):
    """Deck frame -> base frame: u along the belt line (local +X), deck y = local -Y (the rail on the -x side, D9)."""
    shape.rotate(V(0, 0, 0), V(0, 0, 1), ANG_U)
    return shape


def dbox(u0, u1, ya, yb, z0, z1):
    return dk(box(u0, u1, -yb, -ya, z0, z1))


def dcyl(r, z0, z1, u, y=0.0):
    return dk(cyl(r, z0, z1, u, -y))


def drod(ro, u0, u1, y, z, ri=0.0):
    """Cylinder (or tube) along u."""
    s_ = Part.makeCylinder(ro, u1 - u0, V(u0, -y, z), V(1, 0, 0))
    if ri > 0:
        s_ = s_.cut(Part.makeCylinder(ri, u1 - u0 + 2, V(u0 - 1, -y, z), V(1, 0, 0)))
    return dk(s_)


def dpt(u, y, z=0.0):
    return U * u + YD * y + V(0, 0, z)



def keyed_bore(r, z0, z1):
    """Bore of radius r with two flats KEY_X + KEY_CLR off the axis (slides over the collar flats, keyed)."""
    return cyl(r, z0, z1).common(box(-(KEY_X + KEY_CLR), KEY_X + KEY_CLR, -r - 1, r + 1, z0 - 1, z1 + 1))


# ---------------------------------------------------------------- drive deck positions (deck frame, j1deck_v1.GEO)
uI, uM = JD["u_I"], JD["u_M"]
JZ, CF = JD["jack_z"], JD["car_face"]
MG_ = P.MGN9H
NW, NT = JDM.NUT[JDM.JACK]
NUT_SLOT = (NT + 0.3, NW + (FIT["nut_slot"] - 5.5))       # DIN 562 slot: same clearance as the coupon-tuned M3 slot
PH = JDM.POST[1] / 2
STOP = JDM.TRAVEL + JDM.SLOT_EXTRA
PLUG_OUT = 12.0     # mm: motor plug travel to unplug/plug from above (D3; 6-pin 2.54 plug engages ~6 mm, rest to grip; assumption)
POST_SLOT_Y = 1.5                                                                        # per side: rail float + screw play + prints (≈ ±0.55), j1cad G17
RAIL_HOLES = list(JD["rail_holes"])                                                      # from GEO (pitch, rail_end; j1cad2 H6)
LUG_TOP = JZ + NW / 2 + JDM.BOSS_NUT_WALL
sw = V(*polar(62.0, SWITCH_ANG), 0)          # home switch position
B8_TIP, B8_BORE, B8_N, B8_R = P.bond_ribs("bond_8")
br = JD["boss_r"]
fz0, fz1 = JD["foot_z"]
az0 = JD["arm_z"][0]
atop = JD["arm_top"]
wy0, wy1 = JD["wall_y"]
WL2 = JDM.WALL_L / 2
SH_R = JDM.SHOULDER_D / 2
pI, pM = JD["post_I_u"], JD["post_M_u"]      # cage and hanger posts (u range)
B6_TIP, B6_BORE, B6_N, B6_R = P.bond_ribs("bond_608_od")                                   # 608 outer rings glued (review j1cad G4)
FOOT_SCREWS = [(uI + s_ * 13.5, wy0 + 6.5) for s_ in (-1, 1)]                               # y 40: 2.5 mm to the carriage counterbores (E15, G7)
zf = Z["motor_face"]
hz0_ = JD["hanger_z0"]
HB_O, HB_I = 26.5, 23.0                      # motor hanger box: outer and inner half width
WIN_W = 30.0                                 # hanger window width

# ---------------------------------------------------------------- bought parts and pull chains (j1deck sec. 5)
B7 = j1_v4.BRG
TUBE_N = f"V_Al_tube_25x2x{G4['tube_z'][1] - G4['tube_z'][0]:g}".replace(".", "_")
# pull chains at the nominal working lengths (j1deck sec. 5): cage = post(nut) - gap - lug - spring - washer - knob (+u);
# hanger = knob - washer - spring - post - gap - lug(nut) (+u)
FRC = JDM.forces()
Lw2, Lw1 = FRC["t2"]["Lw"], FRC["t1"]["Lw"]
WT = JDM.WASHER[JDM.JACK][1]
KD, KL = JDM.KNOB
TSP = P.TENS_SPRING
CH = {}
l1_ = JD["lug_I_u"][1]
CH["cage"] = dict(sp=(l1_, l1_ + Lw2), wa=(l1_ + Lw2, l1_ + Lw2 + WT), kn=(l1_ + Lw2 + WT, l1_ + Lw2 + WT + KL),
                  nut=((pI[0] + pI[1]) / 2, "post"))
m0_ = pM[0]
CH["hanger"] = dict(sp=(m0_ - Lw1, m0_), wa=(m0_ - Lw1 - WT, m0_ - Lw1), kn=(m0_ - Lw1 - WT - KL, m0_ - Lw1 - WT),
                    nut=((JD["lug_M_u"][0] + JD["lug_M_u"][1]) / 2, "lug"))
ROD_L = {"cage": j1deck_v1.screw(JD, "I", FRC["t2"])["L"], "hanger": j1deck_v1.screw(JD, "M", FRC["t1"])["L"]}

# ---------------------------------------------------------------- screw plans (lengths picked from clamp + engagement)
# deck screws (review j1cad G16): ISO 4762 M3, length = clamped material + thread engagement, largest standard length that fits
STD_L = (4, 5, 6, 8, 10, 12, 16, 20)
M3_HEAD = (5.5, 3.0)


def pick_L(clamp, eng_min, eng_max):
    ok_ = [L_ for L_ in STD_L if clamp + eng_min <= L_ <= clamp + eng_max]
    if not ok_:
        raise ValueError(f"no M3 length for clamp {clamp:.1f}, engagement {eng_min}-{eng_max}")
    return ok_[-1]


# deck assembly steps (j1cad G2), bench frame = plate upside down: 1 rail on the plate (carriages slid clear of each hole);
# 2 cage and hanger on their carriages, motor into the hanger; 3 shaft + pulley pair up into the upper 608, belts;
# 4 foot onto the shaft end and the wall. Parts that come later are absent from the key-path test of a step.
_LATER = {1: ("P05", "V_MGN9H", "V_M1", "V_scr_car", "V_scr_motor", "V_scr_foot", "V_608", "V_shaft", "V_washer8", "V_belt", "P06", "P23",
              "V_rod", "V_nut", "V_spring_tension", "V_washer9021"),
          2: ("P05_", "P05c", "V_scr_foot", "V_608_deck_lower", "V_shaft", "V_washer8", "V_belt", "P23", "V_rod", "V_nut", "V_spring_tension",
              "V_washer9021"),
          4: ("P23", "V_rod", "V_nut", "V_spring_tension", "V_washer9021")}
DECK_ABSENT = {k: v + ("P02", "P08", "V_scr_") for k, v in _LATER.items()}       # base shell closed last; screws never block keys
# (group, u, y, head face Z, clamp, engagement window, assembly step); all driven from below (bench: from above)
INS_ENG = (3.0, P.INSERT["M3"].L + 0.8)                                       # into an insert: ≥ 3 threads, ≤ hole depth


def _deck_screws():
    DS = []
    for ru in RAIL_HOLES:
        DS.append(("rail", ru, JDM.RAIL_Y, Z["shell_top"] - MG_.rail_h + MG_.rail_cb[1], MG_.rail_h - MG_.rail_cb[1], INS_ENG, 1))
    for nm_, uc_, zf_ in (("car_cage", uI, CF - 3.0), ("car_hanger", uM, CF - 3.0)):
        for du in (-8.0, 8.0):
            for dy in (-7.5, 7.5):
                DS.append((nm_, uc_ + du, JDM.RAIL_Y + dy, zf_, 3.0, (2.0, MG_.car_thread - 0.5), 2))   # ≥ 2 mm in steel, 0.5 short of the thread bottom (j1cad2 H4)
    for (hx, hy) in ((15.5, 15.5), (-15.5, 15.5), (15.5, -15.5), (-15.5, -15.5)):
        DS.append(("motor", uM + hx, -hy, hz0_ + 2.5, zf - hz0_ - 2.5, (2.4, JDM.NEMA_M3_DEPTH), 2))
    for (fu, fy) in FOOT_SCREWS:
        DS.append(("foot", fu, fy, fz0 + 3.0, fz1 - fz0 - 3.0, INS_ENG, 4))
    return DS


DS = _deck_screws()
SCREW_L = {grp: pick_L(clamp, *eng) for grp, _, _, _, clamp, eng, _ in DS}
# hanger box stiffness under the stage-1 pull (j1deck D12, CAD gate): closed box section, cantilever from the carriage flange
T_HB = HB_O - HB_I                                                                 # wall, window width (windows in the u-normal walls)
I_hb = 2 * T_HB * (2 * HB_O) ** 3 / 12 + 2 * (2 * HB_O - WIN_W) * T_HB * (HB_O - T_HB / 2) ** 2   # section through the windows (j1cad G10)
F1_ = 2 * FRC["t1"]["T0"] * (1 + j1deck_v1.cycle_v11.SET_TOL) * FRC["t1"]["cos_a"]
L_hb = CF - sum(Z["st1"]) / 2
HB_TILT = F1_ * L_hb ** 2 / (2 * j1_v4.E_PETG * j1_v4.KNOCK * I_hb)                             # rad, slope at the belt band
# housing and stop-block screws: ISO 7380 M4 button head on a DIN 125 (0.8), into M4 inserts; lengths picked from the clamp
# and the insert like the deck screws (review m1final K2: the typed M4 x 16 reached 0.2 mm into its insert, the typed
# M4 x 20 housing screw would have bottomed 7.5 mm short of clamping)
INS_ENG4 = (3.0, P.INSERT["M4"].L + 0.8)                                           # >= 3 threads, tip >= 0.2 above the hole bottom


def _m4_screws():
    """Housing and stop-block screws: (length per group, [(group, angle, x, y, top Z, head top)], thread in the insert)."""
    lengths, pos, tips = {}, [], []
    for grp_, angs_, rr_, zt_, hole_top_ in (("housing", HB_ANG, R_HB, Z["flange"][1], Z["plate_top"]),
                                              ("stopblock", SB_ANG, SB_BOLT_R, Z["plate_top"], Z["stop_block"][1])):
        L4_ = max(L_ for L_ in STD_L if (zt_ + 0.8 - hole_top_) + INS_ENG4[0] <= L_ <= (zt_ + 0.8 - hole_top_) + INS_ENG4[1])
        lengths[grp_] = L4_
        for a in angs_:
            bx, by = at(rr_, a)
            pos.append((grp_, a, bx, by, zt_, L4_))
            tips.append((grp_, a, hole_top_ - (zt_ + 0.8 - L4_), P.INSERT["M4"].L + 1.0))   # thread below the hole top, hole depth
    return lengths, pos, tips


SCREW_M4, M4_POS, M4_TIPS = _m4_screws()
HSCREWS = [(a, V(bx, by, zt_ + 3.0)) for _, a, bx, by, zt_, _ in M4_POS]      # screw heads (key paths)
PIN_R, PIN_Z = (PAD_R[0] + PAD_R[1]) / 2, (PAD_Z[0] + PAD_Z[1]) / 2


def _forks():
    """P25 feeler forks per belt: (first step index, number of tines), from j1_v4.fork_range (spring corners)."""
    out = {}
    for bn, t_ in (("stage1", FRC["t1"]), ("stage2", FRC["t2"])):
        k_lo, k_hi = j1_v4.fork_range(t_)
        out[bn] = (k_lo, k_hi - k_lo + 1)
    return out


FORKS = _forks()
BLUE, ORANGE, GREEN, GREY, DARK, BRASS, RED, PURPLE, ALU = (
    (0.25, 0.4, 0.65), (0.95, 0.55, 0.15), (0.3, 0.65, 0.35), (0.72, 0.72, 0.75), (0.15, 0.15, 0.15), (0.8, 0.65, 0.2),
    (0.8, 0.2, 0.2), (0.55, 0.35, 0.7), (0.85, 0.87, 0.9))


# ================================================================= printed parts
def _arrow_face():
    _ra, _rb = ARROW_R
    _tri = Part.Face(Part.makePolygon([V(_ra, 0, 0), V(_ra + 8, 4, 0), V(_ra + 8, 1, 0), V(_rb, 1, 0), V(_rb, -1, 0),
                                       V(_ra + 8, -1, 0), V(_ra + 8, -4, 0), V(_ra, 0, 0)]))
    return _tri


def arrow_tool():
    """The 0.8 mm deep glue alignment arrow cut into the P01 top face."""
    ARROW_TOOL = _arrow_face().extrude(V(0, 0, 2.0))
    ARROW_TOOL.translate(V(0, 0, Z["plate_top"] - 0.8))
    ARROW_TOOL.rotate(V(0, 0, 0), V(0, 0, 1), ARROW_A)
    return ARROW_TOOL


def arrow_up():
    """The arrow's column above the plate: nothing may cover it (it is read from above while gluing)."""
    ARROW_UP = _arrow_face().extrude(V(0, 0, 300.0))
    ARROW_UP.translate(V(0, 0, Z["plate_top"] + 0.01))
    ARROW_UP.rotate(V(0, 0, 0), V(0, 0, 1), ARROW_A)
    return ARROW_UP


def top_plate():
    """P01: the plate on the shell, carrying the housing, the deck rail (below), the pull lugs (above), the switch
    bracket and the glue arrow. Returns (shape, arrow volume in material before the cut)."""
    plate = rounded_rect(x0, x1, y0, y1, Z["shell_top"], Z["plate_top"], BASE["r_corner"])
    plate = plate.cut(cyl(R_HOLE, Z["shell_top"] - 1, Z["plate_top"] + 1))
    for a in HB_ANG:                                                                         # housing flange M4 inserts from the top
        plate = plate.cut(cyl(FIT["insert_m4"] / 2, Z["plate_top"] - P.INSERT["M4"].L - 1.0, Z["plate_top"] + 1, *at(R_HB, a)))
    for a in SB_ANG:
        plate = plate.cut(cyl(FIT["m4"] / 2, Z["shell_top"] - 1, Z["plate_top"] + 1, *at(SB_BOLT_R, a)))
    plate = plate.cut(dbox(uM - NEMA["w"] / 2 - 1.5 - STOP, JD["post_M_u"][1] + STOP + 0.5, -NEMA["w"] / 2 - 1.5, NEMA["w"] / 2 + 1.5,
                           Z["shell_top"] - 1, Z["plate_top"] + 1))                                  # motor + hanger post, lengthened by the stops
    plate = plate.cut(dbox(uM - 12.0 - STOP, uM + 12.0 + STOP, JD["conn"][0] - PLUG_OUT - 1.5, 0.0, Z["shell_top"] - 1, Z["plate_top"] + 1))   # connector bay (D3)
    plate = plate.cut(dbox(JD["slot_I"][0], JD["slot_I"][1], -PH - POST_SLOT_Y, PH + POST_SLOT_Y, Z["shell_top"] - 1, Z["plate_top"] + 1))   # cage post slot (u ends = stops)
    for ru in RAIL_HOLES:                                                                    # M3 inserts for the rail, from below
        plate = plate.cut(dcyl(FIT["insert_m3"] / 2, Z["shell_top"] - 0.01, Z["shell_top"] + P.INSERT["M3"].L + 1.0, ru, JDM.RAIL_Y))
    for nm, (l0, l1), nut in (("I", JD["lug_I_u"], False), ("M", JD["lug_M_u"], True)):
        lug = dbox(l0, l1, -PH, PH, Z["plate_top"] - 0.5, LUG_TOP)
        lug = lug.cut(drod(FIT["m4"] / 2, l0 - 1, l1 + 1, 0.0, JZ))
        if nut:                                                                              # DIN 562 from the top
            lc_ = (l0 + l1) / 2
            lug = lug.cut(dbox(lc_ - NUT_SLOT[0] / 2, lc_ + NUT_SLOT[0] / 2, -NUT_SLOT[1] / 2, NUT_SLOT[1] / 2, JZ - NUT_SLOT[1] / 2, LUG_TOP + 1))
        plate = plate.fuse(lug)
    for dt in (-8.0, 8.0):
        p_ = sw + V(*polar(dt, SWITCH_ANG + 90), 0)
        plate = plate.cut(cyl(FIT["m3"] / 2, Z["shell_top"] - 1, Z["plate_top"] + 1, p_.x, p_.y))
    for (bx, by) in PLATE_BOLTS:
        plate = plate.cut(cyl(FIT["sleeve"] / 2, Z["shell_top"] - 1, Z["plate_top"] + 1, bx, by))
    tool = arrow_tool()
    arrow_in = tool.common(plate).Volume                                               # before the cut: all of the 0.8 mm must be material
    plate = plate.cut(tool)
    return plate.removeSplitter(), arrow_in


def base_shell():
    """P02: the shell with floor, partition, plate-bolt bosses, lug screw holes, rear ports and the deck shaft pocket."""
    shell = rounded_rect(x0, x1, y0, y1, 0, Z["shell_top"], BASE["r_corner"])
    shell = shell.cut(rounded_rect(x0 + w, x1 - w, y0 + w, y1 - w, Z["floor"], Z["shell_top"] + 1, BASE["r_corner"] - w))
    for (bx, by) in PLATE_BOLTS:
        shell = shell.fuse(cyl(6.0, Z["floor"], Z["shell_top"], bx, by))
        shell = shell.cut(cyl(FIT["insert_m4"] / 2, Z["shell_top"] - 10, Z["shell_top"] + 1, bx, by))
    part_ = box(15.0, 17.4, y0 + w, y1 - w, Z["floor"], 40.0)
    part_ = part_.cut(cyl(46.0, Z["floor"] - 1, 41.0))                                    # I3: partition relieved round the J1 axis
    part_ = part_.cut(box(14.0, 18.4, -70.0, -50.0, Z["floor"], 41.0))                       # bundle notch to the right bay (to the floor)
    shell = shell.fuse(part_)
    shell = shell.fuse(box(x0 + w, 15.0, -162.4, -160.0, Z["floor"], 30.0))
    for lx in LUG_X:
        for dx in LUG_SCREW_DX:
            shell = shell.cut(teardrop_tool(FIT["sleeve"], V(lx + dx, y0 - 1, 18), w + 2, axis="y"))
    shell = shell.cut(box(55, 85, y0 - 1, y0 + w + 1, 15, 27))                               # rear cable / USB port, 30 × 12 ...
    shell = shell.cut(Part.Face(Part.makePolygon([V(55, y0 - 1, 27 - 0.01), V(85, y0 - 1, 27 - 0.01), V(70, y0 - 1, 42),
                                                 V(55, y0 - 1, 27 - 0.01)])).extrude(V(0, w + 2, 0)))   # ... with a 45° gable top (no flat bridge)
    shell = shell.cut(teardrop_tool(8.2, V(62.0, y0 - 1, 47.0), w + 2, axis="y"))           # I4: DC jack Ø8
    PK_L, PK_R = JD["pocket"]                                                                    # slot over the slide stroke (j1cad2 H5)
    _pk = (Z["floor"] - JDM.FLOOR_POCKET, Z["floor"] + 1)
    shell = shell.cut(dcyl(PK_R, *_pk, uI - (PK_L - PK_R))).cut(dcyl(PK_R, *_pk, uI + (PK_L - PK_R))).cut(
        dbox(uI - (PK_L - PK_R), uI + (PK_L - PK_R), -PK_R, PK_R, *_pk))                       # pocket under the deck shaft end (G5)
    return shell.removeSplitter()


def housing():
    """P10 J1 housing v4.2 (one print, upright: both bond-rib bores coaxial)."""
    hz0, hz1 = G4["housing_z"]
    hs = cyl(R_H, hz0, hz1).fuse(cyl(R_HF, *Z["flange"]))
    lo_seat = rib_seat_tool(BO_TIP, BO_BORE, BO_N, -G4["lo_brg_z"][1], -hz0 + 0.01, r_rib=BO_R, chamfer=P.RIB.chamfer)
    lo_seat.rotate(V(0, 0, 0), V(1, 0, 0), 180.0)                                            # mouth at the bottom (ring from below)
    hs = hs.cut(lo_seat)
    hs = hs.cut(rib_seat_tool(BO_TIP, BO_BORE, BO_N, G4["up_brg_z"][0], hz1 + 0.01, r_rib=BO_R, chamfer=P.RIB.chamfer))
    hs = hs.cut(cyl(G4["web_id"] / 2, G4["web_z"][0] - 0.01, G4["web_z"][1] + 0.01))
    for zg in (G4["web_z"][0] - GROOVE, G4["web_z"][1]):                                    # glue-relief grooves at both web faces (S5)
        hs = hs.cut(ring(BO_BORE / 2 + GROOVE, BO_BORE / 2 - 0.01, zg, zg + GROOVE))
    for a in HB_ANG:
        hs = hs.cut(cyl(FIT["sleeve"] / 2, Z["flange"][0] - 1, Z["flange"][1] + 1, *at(R_HB, a)))   # brass compression sleeves (B1)
    return hs.removeSplitter()


def stop_block():
    """P16 stop block under the plate (2 x M4 from the top), with the pad pockets and the P18 ear."""
    BR = J1G["block_r"]
    _n = 24
    _pts = [V(*at(BR[0], lo_f + (hi_f - lo_f) * k / _n), 0) for k in range(_n + 1)] + \
           [V(*at(BR[1], hi_f - (hi_f - lo_f) * k / _n), 0) for k in range(_n + 1)]
    blk = Part.Face(Part.makePolygon(_pts + [_pts[0]])).extrude(V(0, 0, Z["stop_block"][1] - Z["stop_block"][0]))
    blk.translate(V(0, 0, Z["stop_block"][0]))
    for fa, d in ((lo_f, +1), (hi_f, -1)):
        y0_, y1_ = (-1.0, BUMP_T) if d > 0 else (-BUMP_T, 1.0)
        blk = blk.cut(local_box(fa, 0.0, 60.0, y0_, y1_, Z["stop_block"][0] - 1, Z["stop_block"][1] + 1))
    for fa, d in ((lo_f, +1), (hi_f, -1)):
        y0_, y1_ = (BUMP_T - 0.01, P.PAD.t + 0.2) if d > 0 else (-P.PAD.t - 0.2, -BUMP_T + 0.01)
        blk = blk.cut(local_box(fa, PAD_R[0] - 0.3, PAD_R[1] + 0.3, y0_, y1_, PAD_Z[0] - 0.1, PAD_Z[1] + 0.1))
        t0, t1 = P.PAD.t, P.PAD.t + P.PAD.pin_in
        yy0, yy1 = (t0, t1) if d > 0 else (-t1, -t0)
        pr_c = (PAD_R[0] + PAD_R[1]) / 2
        blk = blk.cut(local_box(fa, pr_c - 0.95, pr_c + 0.95, yy0 - 0.01, yy1, sum(PAD_Z) / 2 - 0.95, sum(PAD_Z) / 2 + 0.95))
    blk = blk.fuse(local_box(A18, BR[1] - 0.5, R18 + 5.0, -13.0, 13.0, *Z["stop_block"]))                           # P18 ear
    for a in SB_ANG:                                                                                # ears out to the screw circle
        blk = blk.fuse(cyl(5.5, *Z["stop_block"], *at(SB_BOLT_R, a))).fuse(local_box(a, BR[1] - 1.0, SB_BOLT_R, -5.5, 5.5, *Z["stop_block"]))
    for t_ in (-8.5, 8.5):              # after the ears (1_base/build_assembly.py 2026-12-08: the 185 deg ear half-filled one M3 hole)
        px_ = V(*at(R18, A18), 0) + V(*polar(t_, A18 + 90.0), 0)
        blk = blk.cut(cyl(FIT["insert_m3"] / 2, Z["stop_block"][0] - 1, Z["stop_block"][0] + P.INSERT["M3"].L + 1.0, px_.x, px_.y))
    for a in SB_ANG:
        blk = blk.cut(cyl(FIT["insert_m4"] / 2, Z["stop_block"][1] - P.INSERT["M4"].L - 1.0, Z["stop_block"][1] + 1, *at(SB_BOLT_R, a)))
    return blk.removeSplitter()


def dog():
    """The rotor's stop dog (also checked against the pads and the block at the hard stops)."""
    _d = J1G["dog_deg"] / 2
    _dp = [V(*at(33.0, DOG_C - _d + 2 * _d * k / 8), 0) for k in range(9)] + [V(*at(43.0, DOG_C + _d - 2 * _d * k / 8), 0) for k in range(9)]
    DOG = Part.Face(Part.makePolygon(_dp + [_dp[0]])).extrude(V(0, 0, Z["stop_dog"][1] - Z["stop_dog"][0]))
    DOG.translate(V(0, 0, Z["stop_dog"][0]))
    return DOG


def rotor():
    """P03 J1 rotor v4.2: cam, 120T GT2-15, hub, bands, keyed M34 collar (one print, upright)."""
    rot = gt2_pulley(Z2B, *Z["st2"], bore=None, toothed=TOOTHED, grow=P.GT2_GROW, scale=P.GT2_SCALE)
    rot = rot.fuse(cyl(41.0, Z["cam"][0], Z["fl_lo"][0] + 0.01))                                              # cam ring
    rot = rot.fuse(cyl(G4["hub_od"] / 2, Z["hub"][0] - 0.01, Z["hub"][1]))                                    # hub on the lower inner ring
    rot = rot.fuse(boss_rib_tool(BI_BAND, BI_TIP, BI_N, Z["hub"][1] - 0.01, G4["lo_brg_z"][1], r_rib=BI_R, ang0=90.0 / BI_N))   # lower band, glued ring
    rot = rot.fuse(cyl(G4["rotor_mid_od"] / 2, G4["lo_brg_z"][1] - 0.01, G4["up_brg_z"][0] + 0.01))          # passes the lower ring (assembly)
    rot = rot.fuse(cyl(FIT["band_sand"] / 2, G4["up_brg_z"][0], G4["up_brg_z"][1] + 0.01))                    # upper band, sanded to fit
    rot = rot.fuse(cyl(TH.d / 2 - 0.6134 * TH.p, *Z["neck"]))
    rot = rot.fuse(iso_thread(TH.d - TH.c_male, TH.p, Z["neck"][1] - 0.01, Z["thread"][1]))
    for sx in (-1, 1):                                                                                        # collar flats (key)
        rot = rot.cut(box(min(sx * KEY_X, sx * 30), max(sx * KEY_X, sx * 30), -30, 30, Z["neck"][0], Z["thread"][1] + 1))
    rot = rot.cut(ring(BI_BAND / 2 + 0.01, BI_BAND / 2 - GROOVE, Z["hub"][1], Z["hub"][1] + GROOVE))         # glue-relief groove at the hub face (S5)
    _pts = []
    for a_, r_ in [(-43.0, 40.5), (-43.0, 41.0), (-46.0, 43.5), (-56.0, 43.5), (-59.0, 41.0), (-59.0, 40.5)]:
        _pts.append(V(*polar(r_, a_ + CAM_ANG + 50.0), Z["cam"][0]))
    rot = rot.fuse(Part.Face(Part.makePolygon(_pts + [_pts[0]])).extrude(V(0, 0, Z["cam"][1] - Z["cam"][0])))
    DOG = dog()
    dog_ = DOG.copy()
    dog_.translate(V(0, 0, -0.5))
    rot = rot.fuse(dog_.fuse(DOG))
    rot = rot.cut(rib_seat_tool(BT_TIP, BT_BORE, BT_N, Z["cam"][0] - 0.01, G4["tube_bond"][1], r_rib=BT_R, chamfer=0.4))   # tube glue bore
    rot = rot.cut(cyl(BT_BORE / 2, G4["tube_bond"][1] - 0.01, G4["rotor_z"][1] + 1))                         # tube floats above (thermal)
    return rot.removeSplitter()


def pusher():
    """P17 keyed pusher ring: spring pockets and cassette nut slots (preload loop on the rotor)."""
    pf, pb = G4["pusher_foot"], G4["pusher_body"]
    pu = ring(G4["foot_r"][1], G4["foot_r"][0], *pf).fuse(cyl(G4["pusher_r"][1], *pb)).cut(keyed_bore(FIT["pusher_bore"] / 2, pb[0] - 0.01, pb[1] + 0.01))
    for a in SP_ANG:
        pu = pu.cut(cyl(G4["spring_pocket_d"] / 2, G4["pocket_floor"], pb[1] + 1, *at(G4["spring_r"], a)))
    SLOT_Z = (pb[1] - j1_v4.SLOT_ROOF - j1_v4.SQNUT[1] - 0.2, pb[1] - j1_v4.SLOT_ROOF)                      # +0.2 print clearance under the nut
    for a in CAS_ANG:
        pu = pu.cut(local_box(a, G4["spring_r"] - FIT["nut_slot"] / 2, G4["pusher_r"][1] + 1, -FIT["nut_slot"] / 2, FIT["nut_slot"] / 2, *SLOT_Z))
        pu = pu.cut(cyl(FIT["m3"] / 2, pb[0] - 1, pb[1] + 1, *at(G4["spring_r"], a)))
    return pu.removeSplitter()


def spring_plate():
    """P19 keyed spring plate."""
    sp_ = G4["spring_plate"]
    pl_ = ring(G4["plate_r"], G4["plate_step_r"], *sp_).fuse(cyl(G4["plate_step_r"] + 0.01, *G4["plate_rim"]))
    pl_ = pl_.cut(keyed_bore(FIT["pusher_bore"] / 2, sp_[0] - 0.01, G4["plate_rim"][1] + 0.01))
    for a in SP_ANG:
        pl_ = pl_.cut(cyl(G4["spring_pocket_d"] / 2, sp_[0] - 1, G4["pocket_ceiling"], *at(G4["spring_r"], a)))
    for a in CAS_ANG:
        pl_ = pl_.cut(cyl(FIT["m3"] / 2, sp_[0] - 1, sp_[1] + 1, *at(G4["spring_r"], a)))
    return pl_.removeSplitter()


def collar_nut():
    """P20 M34 collar nut with spanner slots."""
    nz = G4["nut_z"]
    nut = cyl(G4["nut_od"] / 2, *nz).cut(iso_thread(TH.d + TH.c_nut, TH.p, nz[0] - 1.0, nz[1] + 1.0))
    for sx in (-1, 1):                                                                                        # spanner slots in the top face
        nut = nut.cut(box(min(sx * 15.0, sx * 25.0), max(sx * 15.0, sx * 25.0), -1.6, 1.6, nz[1] - 1.5, nz[1] + 1))
    return nut.removeSplitter()


def pulley_pair():
    """P05 pulley pair (one print, upright): 90T with flanges, hub, 30T with a lower flange; bond_8 rib bore on the shaft."""
    pr_ = gt2_pulley(Z1B, *JD["st1_z"], uI, 0, toothed=TOOTHED, grow=P.GT2_GROW, scale=P.GT2_SCALE).fuse(
        gt2_pulley(Z2A, *JD["st2_z"], uI, 0, flange=0.0, toothed=TOOTHED, grow=P.GT2_GROW, scale=P.GT2_SCALE))
    pr_ = pr_.fuse(cyl(gt2_pd(Z2A) / 2 - 1.5, JD["st1_z"][1] + JDM.FL, JD["st2_z"][0], uI, 0))
    R30F, R30H = gt2_pd(Z2A) / 2 + 3.5, gt2_pd(Z2A) / 2 - 1.5
    pr_ = pr_.fuse(cyl(R30F, JD["st2_z"][0] - JDM.FL, JD["st2_z"][0], uI, 0))                                 # 30T lower flange
    pr_ = pr_.fuse(Part.makeCone(R30H, R30F, R30F - R30H, V(uI, 0, JD["st2_z"][0] - JDM.FL - (R30F - R30H))))  # 45 deg flare under it (K12)
    pr_ = pr_.fuse(cyl(JDM.UP_SPACER[0] / 2, JD["st2_z"][1] - 0.01, JD["pair_z"][1], uI, 0))               # printed spacer under the upper inner ring (G14)
    pr_ = pr_.cut(rib_seat_tool(B8_TIP, B8_BORE, B8_N, JD["pair_z"][0] - 0.01, JD["pair_z"][1], uI, 0, r_rib=B8_R, chamfer=0.4))
    return dk(pr_.removeSplitter())


def cage():
    """P05b cage (one print, inverted: arm roof on the bed): arm round the upper 608, wall beside the 90T, step under the
    carriage, post."""
    ARM_CAR_GAP = 1.0                                                                             # arm face clear of the carriage side (j1cad G6)
    cg = cyl(br, az0, atop, uI, 0).fuse(box(uI - br, uI + br, -(JD["car_y"][0] - ARM_CAR_GAP), 0, az0, atop))
    cg = cg.fuse(box(uI - WL2, uI + WL2, -wy1, -JDM.ARM_LOW_Y, JDM.ARM_LOW, CF))
    CH_ = wy0 - JDM.ARM_LOW_Y                                                                       # 45° chamfer under the step (prints upright, G8)
    _ch = Part.Face(Part.makePolygon([V(uI - WL2, -wy0, JDM.ARM_LOW - CH_), V(uI - WL2, -wy0, JDM.ARM_LOW),
                                      V(uI - WL2, -JDM.ARM_LOW_Y, JDM.ARM_LOW), V(uI - WL2, -wy0, JDM.ARM_LOW - CH_)])).extrude(V(2 * WL2, 0, 0))
    cg = cg.fuse(_ch)
    cg = cg.fuse(box(uI - WL2, uI + WL2, -wy1, -wy0, fz1, CF))
    cg = cg.fuse(box(pI[0], pI[1], -PH, PH, JD["relief_z1"], JD["post_top"]))             # full post section down to the relief ceiling (j1cad2 H2)
    pc_ = (pI[0] + pI[1]) / 2
    cg = cg.cut(box(pc_ - NUT_SLOT[0] / 2, pc_ + NUT_SLOT[0] / 2, -NUT_SLOT[1] / 2, NUT_SLOT[1] / 2, JZ - NUT_SLOT[1] / 2, JD["post_top"] + 1))
    cg = cg.cut(Part.makeCylinder(FIT["m4"] / 2, pI[1] - pI[0] + 2, V(pI[0] - 1, 0, JZ), V(1, 0, 0)))
    seat_u = rib_seat_tool(B6_TIP, B6_BORE, B6_N, -JD["up608_z"][1], -az0 + 0.01, r_rib=B6_R, chamfer=0.4)
    seat_u.rotate(V(0, 0, 0), V(1, 0, 0), 180.0)
    seat_u.translate(V(uI, 0, 0))
    cg = cg.cut(seat_u)                                                                           # upper 608 from below (glued, G4)
    cg = cg.cut(cyl(SH_R, JD["up608_z"][1] - 0.01, JD["relief_z1"], uI, 0))                  # annular shoulder + shaft / glue relief (D15, G5)
    R_LEDGE = B6_BORE / 2 - 0.6                                                                      # 0.6 mm flat ledge on the outer ring face (r 9.5-11)
    H_CONE = min(R_LEDGE - SH_R, JD["relief_z1"] - JD["up608_z"][1])                                # capped at the relief ceiling (j1cad2 H2)
    cg = cg.cut(Part.makeCone(R_LEDGE, R_LEDGE - H_CONE, H_CONE + 0.01, V(uI, 0, JD["up608_z"][1] - 0.01)))   # then 45° to the relief: no support in the bore (G8)
    for du in (-8.0, 8.0):                                                        # MGN9H 4 × M3 (C 16 × B 15), heads from below
        for dy in (-7.5, 7.5):
            y_ = JDM.RAIL_Y + dy
            z_lo = JDM.ARM_LOW - CH_ if y_ < wy0 else fz1
            cg = cg.cut(cyl(FIT["m3"] / 2, z_lo - 1, CF + 0.01, uI + du, -y_))
            cg = cg.cut(cyl(3.25, z_lo - 1, CF - 3.0, uI + du, -y_))
    for (fu, fy) in FOOT_SCREWS:                                                                  # foot screws into M3 inserts in the wall bottom
        cg = cg.cut(cyl(FIT["insert_m3"] / 2, fz1 - 0.01, fz1 + P.INSERT["M3"].L + 1.0, fu, -fy))
    return dk(cg.removeSplitter())


def foot():
    """P05c foot (one print): lower 608 seat from above, annular shoulder, 2 × M3 counterbored from below."""
    ft = cyl(br, fz0, fz1, uI, 0).fuse(box(uI - br, uI + br, -wy0, 0, fz0, fz1)).fuse(box(uI - WL2, uI + WL2, -wy1, -wy0, fz0, fz1))
    ft = ft.cut(rib_seat_tool(B6_TIP, B6_BORE, B6_N, JD["lo608_z"][0], fz1, uI, 0, r_rib=B6_R, chamfer=0.4))
    ft = ft.cut(cyl(SH_R, fz0 - 1, JD["lo608_z"][0] + 0.01, uI, 0))
    for (fu, fy) in FOOT_SCREWS:
        ft = ft.cut(cyl(FIT["m3"] / 2, fz0 - 1, fz1 + 1, fu, -fy)).cut(cyl(3.25, fz0 - 1, fz0 + 3.0, fu, -fy))
    return dk(ft.removeSplitter())


def motor_hanger():
    """P06 motor hanger on its MGN9H (j1deck D58)."""
    hb = cbox(uM, 0, 2 * HB_O, 2 * HB_O, hz0_, atop)
    hb = hb.cut(cbox(uM, 0, 2 * HB_I, 2 * HB_I, zf, atop + 1))
    hb = hb.cut(cyl(NEMA["boss"] / 2 + 0.6, hz0_ - 1, zf + 1, uM, 0))
    for (hx, hy) in ((15.5, 15.5), (-15.5, 15.5), (15.5, -15.5), (-15.5, -15.5)):
        hb = hb.cut(cyl(FIT["m3"] / 2, hz0_ - 1, zf + 1, uM + hx, hy))
        hb = hb.cut(cyl(3.2, hz0_ - 1, hz0_ + 2.5, uM + hx, hy))
    for ang in (0, 180):                                                                          # windows along u (belt side, post side)
        win = cbox(HB_O - 1.5, 0, 6.0, WIN_W, zf + 7.0, min(zf + 31.0, atop - 3.0))   # 3 mm band over the window (38 mm motor: was a 0.3 mm skin, j1cad2 H1)
        win.rotate(V(0, 0, 0), V(0, 0, 1), ang)
        win.translate(V(uM, 0, 0))
        hb = hb.cut(win)
    if JD["conn"][1] - 1.5 < atop:                                                                # connector beside the 38 mm motor's rear cap (G3)
        hb = hb.cut(box(uM - 9.5, uM + 9.5, HB_I - 1.0, HB_O + 1.0, JD["conn"][1] - 1.5, atop + 1))
    # the connector (-y side) sits in this window and the plate bay; its cable runs down outside the -y wall (D3)
    hb = hb.fuse(box(uM - MG_.L / 2, uM + MG_.L / 2, -JD["car_y"][1], -HB_I, CF - 6.0, CF))        # flange under the carriage
    GW = min(JD["car_y"][1] - HB_O, CF - 6.0 - hz0_)                                                                      # ≤45° gusset, not below the floor (G8)
    hb = hb.fuse(Part.Face(Part.makePolygon([V(uM - MG_.L / 2, -HB_O, CF - 6.0 - GW), V(uM - MG_.L / 2, -HB_O, CF - 6.0),
                                             V(uM - MG_.L / 2, -JD["car_y"][1], CF - 6.0), V(uM - MG_.L / 2, -HB_O, CF - 6.0 - GW)])).extrude(V(MG_.L, 0, 0)))
    for du in (-8.0, 8.0):
        for dy in (-7.5, 7.5):
            y_ = JDM.RAIL_Y + dy
            hb = hb.cut(cyl(FIT["m3"] / 2, CF - 7.0, CF + 0.01, uM + du, -y_)).cut(cyl(3.25, hz0_ - 1.0, CF - 3.0, uM + du, -y_))   # key tunnel through the gusset
    hb = hb.fuse(box(uM + HB_I, pM[1], -PH, PH, atop - 8.0, atop)).fuse(box(pM[0], pM[1], -PH, PH, atop - 8.0, JD["post_top"]))
    PW = pM[1] - (uM + HB_O)                                                                        # 45° gusset under the post arm (G8)
    hb = hb.fuse(Part.Face(Part.makePolygon([V(uM + HB_O, -PH, atop - 8.0 - PW), V(uM + HB_O, -PH, atop - 8.0), V(pM[1], -PH, atop - 8.0),
                                             V(uM + HB_O, -PH, atop - 8.0 - PW)])).extrude(V(0, 2 * PH, 0)))
    hb = hb.cut(Part.makeCylinder(FIT["m4"] / 2, pM[1] - pM[0] + 2, V(pM[0] - 1, 0, JZ), V(1, 0, 0)))
    return dk(hb.removeSplitter())


def switch_bracket():
    """P07 home-switch bracket (cam at Z 34-40)."""
    sb = cbox(0, 0, 8, 28, Z["cam"][0] - 2, Z["shell_top"])
    sb = sb.fuse(cbox(-8.0, 0, 8.0, 22, Z["cam"][0] - 2, Z["cam"][0] + 2))
    for dt in (-8.0, 8.0):
        sb = sb.cut(cyl(FIT["insert_m3"] / 2, Z["shell_top"] - 8, Z["shell_top"] + 1, 0, dt))
    for dt in (-4.75, 4.75):
        sb = sb.cut(teardrop_tool(P.cad("tap_m2"), V(-14, dt, Z["cam"][0] + 6.5), 20, axis="x"))   # KW11: M2 self-tapping
    sb.rotate(V(0, 0, 0), V(0, 0, 1), SWITCH_ANG)
    sb.translate(sw)
    return sb.removeSplitter()


def home_switch():
    """KW11 switch body and lever, in place: (body, lever)."""
    swb = cbox(-8.8, 0, 6.4, 20, Z["cam"][0] + 2, Z["cam"][0] + 12.3)
    lever = cyl(2.4, Z["cam"][0] + 1, Z["cam"][0] + 5, -18.0, 0).fuse(cbox(-15.0, 0, 6.0, 1.0, Z["cam"][0] + 2.5, Z["cam"][0] + 3.5))
    for s_ in (swb, lever):
        s_.rotate(V(0, 0, 0), V(0, 0, 1), SWITCH_ANG)
        s_.translate(sw)
    return swb, lever


def clamp_lug(lx):
    """P08 clamp lug at x = lx (the base C-clamps press on it)."""
    lug = box(lx - LUG["w"] / 2, lx + LUG["w"] / 2, y0 - LUG["l"], y0, 0, LUG["t"])
    lug = lug.fuse(box(lx - LUG["w"] / 2, lx + LUG["w"] / 2, y0 - 6, y0, 0, 30))
    for sx in (-1, 1):
        xr = lx + sx * (LUG["w"] / 2 - 2)
        rib = Part.Face(Part.makePolygon([V(xr, y0 - LUG["l"], LUG["t"]), V(xr, y0 - 6, 30), V(xr, y0 - 6, LUG["t"]), V(xr, y0 - LUG["l"], LUG["t"])]))
        lug = lug.fuse(rib.extrude(V(-sx * 4, 0, 0)))
    for dx in LUG_SCREW_DX:
        lug = lug.cut(teardrop_tool(FIT["m4"], V(lx + dx, y0 - 7, 18), 8, axis="y"))
    return lug.removeSplitter()


def bundle_anchor():
    """P18 bundle anchor: cable/hose tie ring on the J1 axis (cable_v11.py)."""
    leg = local_box(A18, R18 - 4.0, R18 + 4.0, -5.0, 5.0, Z_ARM[0], Z["stop_block"][0])
    leg = leg.fuse(local_box(A18, R18 - 5.0, R18 + 5.0, -13.0, 13.0, Z["stop_block"][0] - 4.0, Z["stop_block"][0]))      # flange under the ear
    _zf18 = Z["stop_block"][0] - 4.0
    _tp = Part.Face(Part.makePolygon([V(R18 - 5.0, -5.0, _zf18 - 8.0), V(R18 - 5.0, 5.0, _zf18 - 8.0), V(R18 - 5.0, 13.0, _zf18 + 0.01),
                                      V(R18 - 5.0, -13.0, _zf18 + 0.01), V(R18 - 5.0, -5.0, _zf18 - 8.0)])).extrude(V(10.0, 0, 0))
    _tp.rotate(V(0, 0, 0), V(0, 0, 1), A18)
    leg = leg.fuse(_tp)                                                                       # 45° taper under the flange (prints as modelled, j1cad2 H1)
    for t_ in (-8.5, 8.5):                                                                    # screw-head pockets through the taper (key from below)
        px_ = V(*at(R18, A18), 0) + V(*polar(t_, A18 + 90.0), 0)
        leg = leg.cut(cyl(3.2, _zf18 - 9.0, _zf18 + 0.01, px_.x, px_.y))
    arm_ = local_box(A18, 0.0, R18 + 4.0, -5.0, 5.0, *Z_ARM).fuse(cyl(10.0, *Z_ARM))
    a18 = leg.fuse(arm_).cut(cyl(6.5, Z_ARM[0] - 1, Z_ARM[1] + 1))                                                      # Ø13 tie ring
    for side in (-1, 1):                                                                                                 # cable-tie tunnels
        a18 = a18.cut(local_box(A18 + 90.0 * side, 5.5, 11.0, -2.0, 2.0, Z_ARM[0] + 1.0, Z_ARM[1] - 1.0))
    for t_ in (-8.5, 8.5):
        px_ = V(*at(R18, A18), 0) + V(*polar(t_, A18 + 90.0), 0)
        a18 = a18.cut(cyl(FIT["m3"] / 2, Z["stop_block"][0] - 5, Z["stop_block"][0] + 1, px_.x, px_.y))
    return a18.removeSplitter()


def bundle():
    """Cable + hose bundle (cable_v11.py): on the axis up to the Q01 tie, R 18 down to the floor, across the relieved
    partition into the right bay."""
    BR_OD = cable_v11.RES["J1"]["od"]
    zc = Z["floor"] + BR_OD / 2 + 0.1
    DIR_B = V(math.cos(math.radians(-20.0)), math.sin(math.radians(-20.0)), 0)   # across the partition where it is relieved round J1 (r < 46)
    R_B = Z_ARM[0] - zc
    p_top, p_b0 = V(0, 0, G4["tube_z"][1]), V(0, 0, zc + R_B)
    p_b1 = DIR_B * R_B + V(0, 0, zc)
    p_mid = DIR_B * (R_B * (1 - math.cos(math.radians(45)))) + V(0, 0, zc + R_B * (1 - math.sin(math.radians(45))))
    path = Part.Wire([Part.LineSegment(p_top, p_b0).toShape(), Part.Arc(p_b0, p_mid, p_b1).toShape(),
                      Part.LineSegment(p_b1, DIR_B * 95.0 + V(0, 0, zc)).toShape()])
    prof = Part.Wire(Part.makeCircle(BR_OD / 2, p_top, V(0, 0, -1)))
    bundle = path.makePipeShell([prof], True, True)
    return bundle


def q01_stub():
    """Module-2 interface stub: Q01 boss with a blind socket on the tube top, recess over the plate roof (jig pads, S10/S11)."""
    q_top = G4["q01_socket_ceiling"] + 4.0
    q = cyl(G4["plate_step_r"] - 1.0, G4["q01_bottom"], q_top).fuse(cyl(G4["plate_r"] + 8.0, G4["q01_pad_z"], q_top))
    q = q.cut(cyl(BT_BORE / 2, G4["q01_bottom"] - 1, G4["q01_socket_ceiling"]))
    q = q.cut(cyl(G4["tube_od"] / 2 - G4["tube_t"] - 0.5, 0, 200))
    return q.removeSplitter()


# ================================================================= bought parts and tools
def add_vendor(m):
    """Bearings, springs, tube, deck 608s, shaft, rail, carriages, motor with plug and pulley."""
    add = m.add
    add("V_6807_lower", ring(B7["D"] / 2, B7["d"] / 2, *G4["lo_brg_z"]), GREY)
    add("V_6807_upper", ring(B7["D"] / 2, B7["d"] / 2, *G4["up_brg_z"]), GREY)
    for k, a in enumerate(SP_ANG):
        add(f"V_spring_{k}", ring(P.SPRING.De / 2, P.SPRING.De / 2 - P.SPRING.d, G4["pocket_floor"], G4["pocket_ceiling"], *at(G4["spring_r"], a)), GREY, rotor=True)
    TUBE = ring(G4["tube_od"] / 2, G4["tube_od"] / 2 - G4["tube_t"], *G4["tube_z"])
    add(TUBE_N, TUBE, ALU, rotor=True)
    add("V_608_deck_lower", dcyl(11, *JD["lo608_z"], uI).cut(dcyl(4, JD["lo608_z"][0] - 1, JD["lo608_z"][1] + 1, uI)), GREY)
    add("V_608_deck_upper", dcyl(11, *JD["up608_z"], uI).cut(dcyl(4, JD["up608_z"][0] - 1, JD["up608_z"][1] + 1, uI)), GREY)
    add("V_shaft_8g6x60", dcyl(4.0, *JD["shaft_z"], uI), DARK)
    w8 = JDM.WASH8
    add("V_washer8_lower", dcyl(w8[0] / 2, JD["lo608_z"][1], JD["lo608_z"][1] + w8[1], uI).cut(dcyl(4.2, 0, 100, uI)), DARK)
    add("V_MGN9_rail_150", dbox(*JD["rail_u"], *JD["rail_y"], Z["shell_top"] - MG_.rail_h, Z["shell_top"]), GREY)
    for nm, uc in (("cage", uI), ("hanger", uM)):
        car = dbox(uc - MG_.L / 2, uc + MG_.L / 2, *JD["car_y"], CF, Z["shell_top"] - 2.0).cut(
            dbox(uc - MG_.L / 2 - 1, uc + MG_.L / 2 + 1, *JD["rail_y"], Z["shell_top"] - MG_.rail_h - 0.01, Z["shell_top"]))
        add(f"V_MGN9H_{nm}", car, GREY)
    mot = cbox(uM, 0, NEMA["w"], NEMA["w"], zf, JD["motor_top"])
    mot = mot.fuse(cyl(NEMA["boss"] / 2, zf - JDM.NEMA_PILOT, zf, uM, 0)).fuse(cyl(2.5, JD["shaft_end_M"], zf, uM, 0))
    add("V_M1_NEMA17", dk(mot), DARK)
    add("V_M1_connector", dbox(uM - 8.0, uM + 8.0, JD["conn"][0], -NEMA["w"] / 2, JD["conn"][1], JD["conn"][2]), RED)
    CABLE_D = 6.0       # mm: motor cable (4 × AWG 26 in a sleeve) going straight down from the plug to the shell floor (D3)
    add("V_M1_cable_envelope", dbox(uM - CABLE_D / 2, uM + CABLE_D / 2, JD["conn"][0], JD["conn"][0] + CABLE_D, Z["floor"] + 2.0, JD["conn"][1]), RED)   # ends where it bends flat onto the floor
    p20 = JD["p20_z"]
    fl20, band20, hub20 = JDM.PULLEY20
    add("V_M1_pulley_20T_metal", dk(gt2_pulley(Z1A, p20[0] + fl20, p20[0] + fl20 + band20, uM, 0, bore=5.0, flange=fl20, toothed=TOOTHED, top_cone=False)
        .fuse(cyl(8.0, p20[1] - hub20, p20[1], uM, 0)).cut(cyl(2.5, 0, zf, uM, 0))), GREY)


def add_pull_chains(m):
    """Tension pull chains at the nominal working lengths: spring, washer, P23 knob with its nut, rod, DIN 562 nut."""
    add = m.add
    for nm, c_ in CH.items():
        add(f"V_spring_tension_{nm}", drod(TSP.De / 2, *c_["sp"], 0.0, JZ, ri=TSP.De / 2 - TSP.d), GREY)
        add(f"V_washer9021_M4_{nm}", drod(JDM.WASHER[JDM.JACK][0] / 2, *c_["wa"], 0.0, JZ, ri=2.2), DARK)
        k0, k1 = c_["kn"]
        kn = Part.makeCylinder(KD / 2, k1 - k0, V(k0, 0, JZ), V(1, 0, 0))
        r_hex = (NW + FIT["nut_slot"] - 5.5) / math.sqrt(3)                                     # M4 nut AF + the coupon-tuned slot clearance (G15)
        hexp = Part.Face(Part.makePolygon([V(0, r_hex * math.cos(math.radians(30 + 60 * i)), r_hex * math.sin(math.radians(30 + 60 * i))) for i in range(7)]))
        hexp = hexp.extrude(V(3.4, 0, 0))
        outer = k1 if nm == "cage" else k0                                                         # nut pocket on the outer face
        hexp.translate(V(outer - 3.4 if nm == "cage" else outer, 0, JZ))
        kn = kn.cut(hexp).cut(Part.makeCylinder(FIT["m4"] / 2, k1 - k0 + 2, V(k0 - 1, 0, JZ), V(1, 0, 0)))
        kn.translate(V(0, 0, 0))
        add(f"P23_knob_{nm}", dk(kn.removeSplitter()), RED, "Printed", 0)
        nut_ = Part.Face(Part.makePolygon([V(0, 7.0 / math.sqrt(3) * math.cos(math.radians(30 + 60 * i)),
                                             7.0 / math.sqrt(3) * math.sin(math.radians(30 + 60 * i))) for i in range(7)])).extrude(V(3.2, 0, 0))
        nut_ = nut_.cut(Part.makeCylinder(2.0, 5.0, V(-1, 0, 0), V(1, 0, 0)))                 # ISO 4032 M4 (s 7, m 3.2), glued in the knob (K7)
        nut_.translate(V(outer - 3.3 if nm == "cage" else outer + 0.1, 0, JZ))
        add(f"V_nut_M4_knob_{nm}", dk(nut_), DARK)
        r0 = (k1 - ROD_L[nm]) if nm == "cage" else k0
        add(f"V_rod_M4x{ROD_L[nm]:.0f}_{nm}", drod(2.0, r0, r0 + ROD_L[nm], 0.0, JZ), DARK)
        nc = c_["nut"][0]
        add(f"V_nut_DIN562_M4_{nm}", dbox(nc - NT / 2, nc + NT / 2, -NW / 2, NW / 2, JZ - NW / 2, JZ + NW / 2).cut(drod(2.0, nc - 5, nc + 5, 0.0, JZ)), DARK)


def add_deck_screws(m):
    add = m.add
    for k, (grp, u_, y_, zh, clamp, eng, step) in enumerate(DS):
        L_ = pick_L(clamp, *eng)
        scr = dcyl(1.5, zh, zh + L_, u_, y_).fuse(dcyl(M3_HEAD[0] / 2, zh - M3_HEAD[1], zh, u_, y_))
        add(f"V_scr_{grp}_M3x{L_}_{k}", scr, DARK)


def add_m4_screws(m):
    """Housing and stop-block screws (with the housing's brass sleeves) and the two M3 anchor screws."""
    add = m.add
    for grp_, a, bx, by, zt_, L4_ in M4_POS:
        if grp_ == "housing":
            add(f"V_sleeve_6x5_{int(a)}", ring(3.0, 2.5, Z["flange"][0], zt_ - 0.15, bx, by), BRASS)       # 0.15 shorter than the flange (A4)
        s_ = cyl(2.0, zt_ + 0.8 - L4_, zt_ + 0.8, bx, by).fuse(cyl(4.5, zt_, zt_ + 0.8, bx, by)).fuse(cyl(3.6, zt_ + 0.8, zt_ + 3.0, bx, by))
        add(f"V_screw_{grp_}_M4x{L4_}_{int(a)}", s_, DARK)
    for t_ in (-8.5, 8.5):                                                     # ISO 7380 M3 x 8 from below into the stop-block ear
        px_ = V(*at(R18, A18), 0) + V(*polar(t_, A18 + 90.0), 0)
        zb_ = Z["stop_block"][0] - 4.0
        add(f"V_screw_M3x8_anchor_{int(t_ + 10)}", cyl(1.5, zb_, zb_ + 8.0, px_.x, px_.y).fuse(cyl(2.85, zb_ - 1.65, zb_, px_.x, px_.y)), DARK)


def add_stop_pads(m):
    add = m.add
    for fa, d, nm in ((lo_f, +1, "lo"), (hi_f, -1, "hi")):
        y0_, y1_ = (0.0, P.PAD.t) if d > 0 else (-P.PAD.t, 0.0)
        add(f"V_pad_{nm}", local_box(fa, PAD_R[0], PAD_R[1], y0_, y1_, *PAD_Z), DARK)
        t_back = P.PAD.t + P.PAD.pin_in
        t_tip = BUMP_T - P.PAD.pin_out
        yb, yt = (t_back, t_tip) if d > 0 else (-t_back, -t_tip)
        add(f"V_padpin_{nm}", local_box(fa, PIN_R - 1.0, PIN_R + 1.0, min(yb, yt), max(yb, yt), PIN_Z - 1.0, PIN_Z + 1.0), GREY)


def add_tools(m):
    """Printed tools, drawn beside the base: removed after assembly."""
    add = m.add
    TX = 200.0                                                                                               # drawn beside the base
    spn = ring(G4["nut_od"] / 2 + 4.0, 16.0, 0, 4.0, TX, 0)
    for sx in (-1, 1):
        spn = spn.fuse(box(TX + min(sx * 15.4, sx * 24.6), TX + max(sx * 15.4, sx * 24.6), -1.3, 1.3, -1.3, 0.01))
    spn = spn.fuse(box(TX + G4["nut_od"] / 2 + 3.0, TX + 80.0, -6.0, 6.0, 0, 4.0))
    add("P21_tool_nut_spanner", spn.removeSplitter(), RED, "Tools", 0)
    clip_h = j1_v4.Q_GAP + j1_v4.W_PRE - j1_v4.W_NOM
    for k in range(3):
        c_ = ring(3.5, FIT["m3"] / 2, 0, clip_h, TX + 50.0 + 10.0 * k, 30.0).cut(box(TX + 50.0 + 10.0 * k - 0.9, TX + 50.0 + 10.0 * k + 0.9, 30.0, 35.0, -1, clip_h + 1))
        add(f"P22_tool_split_clip_{k}", c_, RED, "Tools", 0)
    # P24 shaft setting cup (j1cad G5): the shaft stands in a blind bore; the pair slides down until its bottom face sits on the rim
    SET_D = JD["pair_z"][0] - JD["shaft_z"][0]                                                                # shaft below the pair
    sc_ = cyl(10.0, 0, SET_D + 3.0, TX, -40.0).cut(cyl(4.0 + 0.25, 3.0, SET_D + 3.1, TX, -40.0))
    sc_ = sc_.cut(cyl(7.0, SET_D, SET_D + 3.1, TX, -40.0))      # Ø14 × 3 glue trap: squeeze-out collects here, the pair bears on r 7–10 (j1cad2 H3)
    add("P24_tool_shaft_setting_cup", sc_.removeSplitter(), RED, "Tools", 0)
    # P25 feeler forks per belt (B-6/S4, review m1final K4): steps from j1_v4.fork_range (spring corners), numbered from the
    # thinnest; split into pieces of <= 6 tines to fit the bed. Tine thickness = the spring length it gauges (washer to seat).
    FORK_PIECE = 6
    for bi, (bn, t_) in enumerate((("stage1", FRC["t1"]), ("stage2", FRC["t2"]))):
        k_lo, n_ = FORKS[bn]
        steps = list(range(n_))
        slot_w, prong = TSP.De + 1.0, 4.0
        pitch = slot_w + 2 * prong + 3.0
        for pc, k0 in enumerate(range(0, len(steps), FORK_PIECE)):
            ks = steps[k0:k0 + FORK_PIECE]
            fy0 = -80.0 - 45.0 * (2 * bi + pc)
            fk = box(TX - 5.0, TX + len(ks) * pitch + 5.0, fy0 - 12.0, fy0, 0, 3.0)                     # handle
            for m_, k in enumerate(ks):
                tk = t_["Lw"] + (k + k_lo) * j1_v4.FORK_STEP
                x0 = TX + m_ * pitch
                f_ = box(x0, x0 + slot_w + 2 * prong, fy0, fy0 + TSP.De + 6.0, 0, tk).cut(
                    box(x0 + prong, x0 + prong + slot_w, fy0 + 3.0, fy0 + TSP.De + 7.0, -1, tk + 1))
                fk = fk.fuse(f_).cut(text_solid(str(k), 4.0, x0 + prong + slot_w / 2, fy0 - 6.0, 3.0 - 0.6, 1.0))
            add(f"P25_tool_feeler_fork_{bn}_{pc}", fk.removeSplitter(), RED, "Tools", 0)
    # Hanging dead-weight stand (review m1final K5/K14): P29 bracket clamped to the table edge (one of the base C-clamps),
    # its arm overhangs the edge; the spring sits on the seat boss around an M4 rod, DIN 9021 washer + nut on top; the rod
    # hangs through the seat hole (Ø FIT m4 + 0.6 clearance, self-centring) and carries the P29b hook (captive ISO 4032 nut)
    # with a bucket of water. Preload springs: P26 go-gauge = one tine of thickness W_NOM; tensioner springs: the P25 forks.
    SP_ = P.SPRING
    STX, STY = TX + 40.0, -300.0
    BR_L, BR_W, BR_T, BR_OVER = 150.0, 50.0, 10.0, 45.0          # bracket on the table; the last BR_OVER mm overhang the edge
    HOLE_D = FIT["m4"] + 0.6
    SEAT_R = 8.0
    br_ = box(STX, STX + BR_L, STY - BR_W / 2, STY + BR_W / 2, 0, BR_T)
    hx_ = STX + BR_L - BR_OVER / 2                                  # rod axis, mid overhang
    br_ = br_.fuse(cyl(SEAT_R, BR_T, BR_T + 2.0, hx_, STY)).cut(cyl(HOLE_D / 2, -1, BR_T + 3, hx_, STY))
    br_ = br_.cut(text_solid("EDGE", 5.0, STX + BR_L - BR_OVER - 8.0, STY, BR_T - 0.6, 1.0))   # line the edge up here
    add("P29_tool_weigh_bracket", br_.removeSplitter(), RED, "Tools", 0)
    # P29b hook: block with a captive nut on top (rod screwed in), a J hook below for the bucket handle
    HKX = STX + 190.0
    hk_ = box(HKX - 9, HKX + 9, STY - 6, STY + 6, 0, 14.0).cut(cyl(HOLE_D / 2, -1, 15, HKX, STY))
    hex_ = Part.Face(Part.makePolygon([V(HKX + (7.0 + 0.3) / math.sqrt(3) * math.cos(math.radians(30 + 60 * i)),
                                         STY + (7.0 + 0.3) / math.sqrt(3) * math.sin(math.radians(30 + 60 * i)), 14.0 - 3.6) for i in range(7)]))
    hk_ = hk_.cut(hex_.extrude(V(0, 0, 3.7)))
    hk_ = hk_.fuse(box(HKX - 4, HKX + 4, STY - 6, STY + 6, -30.0, 0.0))                       # shank
    hk_ = hk_.fuse(box(HKX - 4, HKX + 22, STY - 6, STY + 6, -38.0, -30.0))                    # bottom bar
    hk_ = hk_.fuse(box(HKX + 14, HKX + 22, STY - 6, STY + 6, -38.0, -22.0))                   # tip
    add("P29b_tool_weigh_hook", hk_.removeSplitter().translated(V(0, 0, 38.0)), RED, "Tools", 0)
    # P26 go-gauge for the preload springs: one tine of thickness W_NOM straddling the spring
    GGX = STX + 240.0
    slot_g = SP_.De + 1.0
    gg_ = box(GGX, GGX + slot_g + 8.0, STY, STY + SP_.De + 6.0, 0, j1_v4.W_NOM).cut(
        box(GGX + 4.0, GGX + 4.0 + slot_g, STY + 3.0, STY + SP_.De + 7.0, -1, j1_v4.W_NOM + 1))
    gg_ = gg_.fuse(box(GGX - 5.0, GGX + slot_g + 13.0, STY - 25.0, STY, 0, 3.0))
    gg_ = gg_.cut(text_solid(f"{j1_v4.W_NOM:.0f}", 5.0, GGX + slot_g / 2 + 4.0, STY - 12.0, 3.0 - 0.6, 1.0))
    add("P26_tool_spring_gauge", gg_.removeSplitter(), RED, "Tools", 0)
    # P28 plate legs (review m1final K1): the plate with the housing screwed in is lowered over the rotor standing hub-down on
    # the table; 1 mm shorter than the rotor bottom -> plate underside, so the plate's weight seats the lower inner ring on the hub
    LEG_H = Z["shell_top"] - m.shape("P03_J1_rotor_120T_GT2_15").BoundBox.ZMin - 1.0
    m.leg_h = LEG_H                                                     # read by build_assembly.py
    for k_ in range(3):
        add(f"P28_tool_plate_leg_{k_}", cyl(10.0, 0, LEG_H, TX + 110.0 + 25.0 * k_, -40.0), RED, "Tools", 0)
    # P27 Q01 jig pads x3 (S10): one ring cut in three, height J_GAP, on the pad circle
    for k in range(3):
        a0 = 120.0 * k
        pad_ = ring(j1_v4.PAD_D / 2 + 1.5, j1_v4.PAD_D / 2 - 1.5, 0, j1_v4.J_GAP, TX + 150.0, -40.0).common(
            Part.makeCylinder(60.0, 5.0, V(TX + 150.0, -40.0, -1), V(0, 0, 1), 20.0).rotated(V(TX + 150.0, -40.0, 0), V(0, 0, 1), a0))
        add(f"P27_tool_jig_pad_{k}", pad_.removeSplitter(), RED, "Tools", 0)


# ================================================================= the document
def build() -> PartsDoc:
    """All of module 1 in the document "Base" (an open one is replaced). Returns the PartsDoc with two extra
    attributes: .arrow_in, the glue arrow's volume in plate material (base_checks), and .leg_h, the height of the P28
    plate legs (build_assembly; set by add_tools(), which measures the rotor and so runs after it)."""
    m = PartsDoc(DOC, ("Printed", "Vendor", "Belts", "Interface", "Tools"))
    add = m.add
    plate, m.arrow_in = top_plate()
    add("P01_top_plate", plate, BLUE, "Printed", 30)
    add("P02_base_shell", base_shell(), BLUE, "Printed", 50)
    add("P10_J1_housing_v4", housing(), PURPLE, "Printed", 0)
    add("P16_stop_block", stop_block(), PURPLE, "Printed", 0)
    add("P03_J1_rotor_120T_GT2_15", rotor(), ORANGE, "Printed", 0, rotor=True)
    add("P17_pusher_ring", pusher(), GREEN, "Printed", 0, rotor=True)
    add("P19_spring_plate", spring_plate(), GREEN, "Printed", 0, rotor=True)
    add("P20_collar_nut_M34", collar_nut(), GREEN, "Printed", 0, rotor=True)
    add("P05_intermediate_pulley_pair", pulley_pair(), ORANGE, "Printed", 0)
    add("P05b_cage", cage(), GREEN, "Printed", 0)
    add("P05c_foot", foot(), GREEN, "Printed", 0)
    add("P06_motor_hanger", motor_hanger(), GREEN, "Printed", 0)
    add("P07_home_switch_bracket", switch_bracket(), GREEN, "Printed", 0)
    swb, lever = home_switch()
    add("V_home_switch_KW11", swb, RED)
    add("V_home_switch_lever", lever, RED)
    for side, lx in zip(("L", "R"), LUG_X):
        add(f"P08_clamp_lug_{side}", clamp_lug(lx), BLUE, "Printed", 0)
    add("P18_bundle_anchor", bundle_anchor(), GREEN, "Printed", 0)
    add_vendor(m)
    add_pull_chains(m)
    add_deck_screws(m)
    add_m4_screws(m)
    add_stop_pads(m)
    add("V_bundle_hose_wires", bundle(), (0.9, 0.9, 0.6), "Vendor", 30)
    add("V_belt_stage1", hull_belt(MOTOR, INTER, gt2_pd(Z1A) / 2, gt2_pd(Z1B) / 2, Z["st1"][0] + 0.5, Z["st1"][1] - 0.5), DARK, "Belts")
    add("V_belt_stage2_GT2_15", hull_belt(INTER, V(0, 0, 0), gt2_pd(Z2A) / 2, gt2_pd(Z2B) / 2, Z["st2"][0] + 0.5, Z["st2"][1] - 0.5), DARK, "Belts")
    add("X_Q01_interface_stub", q01_stub(), (0.6, 0.85, 0.3), "Interface", 40, rotor=True)
    add_tools(m)
    m.doc.recompute()
    return m
