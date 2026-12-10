"""Module 1 v4.2 — the J1 drive deck at part level (open question #28, lesson E26; review 2026-11-26 j1deck D1–D14).

j1_v4 sec. 1b sizes the belts and the live spring tensioners; it said the intermediate axle is "clamped in a
carriage-mounted block" with a typed carriage height, and no GEO placed the block (E26). This script places every deck
part from the stack and checks that it fits between its neighbours.

Layout (the l1drive_v1 pattern, D56):
- The 90T/30T pulley pair is one print glued on a rotating Ø8 g6 hardened shaft (bond_8, coupon G) that runs in two 608s
  STRADDLING both belts: the upper 608 in an arm above the 30T, the lower 608 in a bolted foot under the 90T.
  Upper 608: outer ring glued into a bond-rib bore in the arm on its shoulder (G4), inner ring glued on the shaft (the
  shaft hangs from it). Lower 608: outer ring glued into a bond-rib bore in the foot on its shoulder, inner ring slides
  on the shaft: the axial float (D5).
- Arm and wall are one print (P05b cage) hung from an MGN9H carriage; the wall stands beside the 90T flange.
- ONE 150 mm MGN9 rail with two pre-mounted MGN9H carriages (D7/D8) on the plate underside, on the -x side of the belt
  line (D9), carries the cage and the motor hanger. Both slides move along the belt line U.
- Each slide has a post that rises through a plate slot. An M4 threaded rod (DIN 976) with a printed knob pulls the post
  away from J1, the tension spring between the knob (DIN 9021 washer) and a lug or the post, the thread in a DIN 562
  nut. Everything that is set or checked sits above the plate (feeler fork, B-6). Frame: u along the belt line from the
  J1 axis toward the motor, y across it (rail side +, = the -x side in the base frame), Z above the table. Writes
  results/j1deck_v1.md and .json (ledger). CAD: hardware/1_base/build_parts.py reads GEO.
"""
import contextlib
import io
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hardware", "lib"))
import params  # noqa: E402
import verify  # noqa: E402
import cycle_v11  # noqa: E402
import drivetrain  # noqa: E402
import j1_v4  # noqa: E402
import l1drive_v1  # noqa: E402

OUT = os.path.join(HERE, "results", "j1deck_v1.md")
MG = params.MGN9H
B608 = params.BRG["608"]
TS = params.TENS_SPRING
G = 9.81
E_PETG = j1_v4.E_PETG

# ------------------------------------------------------------------ inputs (pattern constants shared with l1drive_v1)
# deg: belt line J1 -> intermediate -> motor in the base frame (the CAD reads it from here)
ANG_U = -110.0
FL = l1drive_v1.FL                # printed pulley flange (radial height above the pitch circle and thickness)
SEAT_FLOOR = l1drive_v1.SEAT_FLOOR
BOSS_WALL = l1drive_v1.BOSS_WALL
NUT = l1drive_v1.NUT              # DIN 562 (M4 7 × 2.2)
WASHER = l1drive_v1.WASHER        # DIN 9021 (M4 Ø12 × 1.0)
BOSS_NUT_WALL = l1drive_v1.BOSS_NUT_WALL
# DIN 125-1 A 8.4 washer on the shaft (OD, t, ±tol on t) between the lower inner ring and the pair
WASH8 = (16.0, 1.6, 0.2)
# printed hub on the pulley pair under the glued upper inner ring (OD < shield bore 12.5, so epoxy squeeze-out stays on
# rotating faces; replaces a Ø16 washer, review j1cad G14), Z ± one layer
UP_SPACER = (11.0, 1.6, 0.1)
FLOOR_TOP = 4.0                   # shell floor top (P02); CAD Z["floor"]
FOOT_Z0 = 5.0                     # foot underside (1 mm over the floor top; input so 'deck stack fit' can fail, E18)
# stage-1 band between the 90T flanges: takes a 9 or a 10 mm belt (B-16; W_ST1 9 sizes it)
BAND1 = 11.5
ST1_Z0 = 17.2                     # stage-1 band bottom (input: the axial float is measured from it, D19)
# printed shoulder-to-shoulder span over foot + wall + arm (G4: ±½ layer per face + flare)
SPAN_TOL = 0.3
FLOAT_MIN = 0.2                   # at the short corner
# Ø8 g6 hardened linear shaft, seller-cut lengths, chamfered (D16/D20)
SHAFT_STOCK = (40.0, 50.0, 60.0, 70.0, 80.0, 100.0)
# bore of the annular shoulders over/under the 608 outer rings (clear of the inner ring, D15)
SHOULDER_D = 16.0
RING_I_OD = 12.1                  # 608 inner ring face outer Ø (shield bore ≈ 12.5; DIN 625 608 typical)
SHAFT_END_GAP = 0.5               # shaft top below the arm roof (sets the shaft position; G5)
# shaft lateral position error at the floor: rail float ±0.25 + print ±0.25 (review j1cad2 H5)
POCKET_Y = 0.5
# shaft position in the glued pair: printed setting cup (depth = shaft bottom → pair bottom), ± print + glue seat
SHAFT_SET = 0.3
FLOOR_POCKET = 2.0                # blind pocket in the shell floor under the shaft (floor left 2 mm), G5
G_ST = 79e3                       # steel shear modulus, MPa (rail torsion, H7)
# full arm section under the cage post: ≥ 3 mm (15 layers) so the post root is not a skin over the relief (H2)
POST_ROOT_MIN = 3.0
K_INS = (2e3, 20e3)               # N/mm: axial stiffness of one M3 heat-set insert in PETG (assumption range for G11)
ROT_GAP = 1.5                     # rotating ↔ stationary at the worst corner (gate rule 4)
WALL_GAP = 3.0                    # cage wall inner face outside the 90T flange (l1drive leg 3.0)
# cage wall across the belt line: 3 mm past the carriage edge so the carriage-screw counterbores (y 45.5 ± 3.25) stay
# inside (CAD)
WALL_Y = (33.5, 51.0)
WALL_L = 36.0                     # cage wall length along u (longer than the carriage: torsion sets the shaft tilt)
ARM_LOW = 45.0                    # arm underside where y >= ARM_LOW_Y (below the carriage)
ARM_LOW_Y = 22.0                  # clear of the back of the stage-2 strand over the carriage length (D18, checked)
BELT_BACK = 1.1                   # GT2 belt back above the pitch line (1.38 thick, pitch line 0.25 inside the teeth)
# rail centre across the belt line (carriage over the wall; motor hanger box at |y| <= 26.5)
RAIL_Y = 38.0
PULLEY20 = (1.0, 11.0, 8.0)       # metal 20T for 9/10 mm belts: flange, band, hub (longest common listing)
NEMA_W = 42.3                     # NEMA 17 body width
# J1 motor body: the reference STEPPERONLINE 0.42 N·m 38 mm (D44, cycle_v11 "NEMA17-38"; review j1cad G3)
NEMA_L = 38.0
NEMA_PILOT = 2.0                  # Ø22 pilot boss height on the face (17HS19 drawing, review D2)
# NEMA 17 face M3 thread depth (typical 17HS drawing 'M3 deep 4.5', review j1cad G16; confirm on the real motor)
NEMA_M3_DEPTH = 4.5
NEMA_SHAFT = 24.0                 # shaft length from the face
MOTOR_GAP = 0.5                   # pulley hub -> pilot face (minimum)
MOTOR_FACE = 40.2                 # motor face Z (input: the hub/pilot gap is measured from it, D19)
# rear-cap connector + plug + cable bend: out from the body side (-y), z below the motor top (D3)
CONN = (15.0, 3.0, 10.0)
# slide travel either way: 2 mm to slip a belt over a flange, ±0.25 belt length, ±1 deck print
TRAVEL = 2.0 + 0.25 + 1.0
SLOT_EXTRA = 0.5                  # plate slots allow this beyond TRAVEL: the slot ends are the hard stops
RAIL_L = 150.0                    # stock MGN9 rail with 2 × MGN9H pre-mounted (seller option, D8)
RAIL_U0 = 40.0                    # rail start along u (r ≈ 55 from J1, outside the stop block r 45; input, E18)
POST = (14.0, 14.0)               # post through the plate slot: along u, across y
POST_I_DU = -6.5                  # cage post centre along u from the shaft (still on the arm boss; y 0 keeps yaw 0)
JACK = "M4"                       # pull screws (both slides): M4 threaded rod DIN 976, fully threaded (D17)
SCREW_STOCK = (40.0, 45.0, 50.0, 55.0, 60.0)   # rod cut lengths (hacksaw, 5 mm steps)
KNOB = (14.0, 6.0)                # printed knurled knob with a captive M4 nut, glued on the rod end (Ø, length, D1/D21)
JACK_Z = 97.0                     # pull-screw axis Z (input: knob clearances are measured from it, D19)
# gap between the facing knobs: a fingertip between them to hold one while turning the other
FINGER = 5.0
KNOB_CLR = 1.5                    # knob / washer bottom above the plate top and the motor top
TAIL_MAX = 10.0                   # screw tail beyond its nut part at the working length
LUG_T = 10.0                      # fixed lug on the plate top (along u)
TAIL_GAP = 5.0                    # above-plate items below the L1 tail underside
# assumption: synchronous-belt angular misalignment 1/4 deg (Gates guidance, page not cited, D12)
TILT_MAX = math.radians(0.25)
MOTOR_M = cycle_v11.MOTORS["NEMA17-38"]["m"] + params.MASS["pulley20T"]   # same motor as the cycle model (G3)
SIG_SHAFT = 200.0                 # MPa: hardened shaft bending (l1drive_v1)
SIG_PETG = 5.0                    # MPa: long-term printed PETG stress (B1)


def geo():
    g = {}
    DT = drivetrain.design()
    z1a, z1b, L1b, C1 = DT["J1 stage 1 (motor -> intermediate)"]
    z2a, z2b, L2b, C2 = DT["J1 stage 2 (intermediate -> J1 hub)"]
    g["ang_u"] = ANG_U
    # rail side = the -x side of the belt line (D9)
    g["y_dir"] = ANG_U - 90.0
    g["u_I"], g["u_M"] = C2, C2 + C1
    g["r90_fl"] = z1b / math.pi + FL
    # vertical stack at the intermediate (bottom up): foot shoulder, lower 608, float, washer, pulley pair, washer,
    # upper 608
    g["foot_z"] = (FOOT_Z0, FOOT_Z0 + SEAT_FLOOR + B608.B)
    g["lo608_z"] = (g["foot_z"][0] + SEAT_FLOOR, g["foot_z"][1])
    g["st1_z"] = (ST1_Z0, ST1_Z0 + BAND1)
    g["pair_z"] = (ST1_Z0 - FL, None)
    g["float"] = g["pair_z"][0] - WASH8[1] - g["lo608_z"][1]                 # lower inner ring <-> washer, nominal (D5)
    g["st2_z"] = tuple(j1_v4.GEO["band_z"])                                   # fixed by the J1 rotor 120T
    # 30T has no flange (the 120T carries both); printed spacer on top
    g["pair_z"] = (g["pair_z"][0], g["st2_z"][1] + UP_SPACER[1])
    g["hub_z"] = (g["st1_z"][1] + FL, g["st2_z"][0])
    g["up608_z"] = (g["pair_z"][1], g["pair_z"][1] + B608.B)
    g["arm_z"] = (g["up608_z"][0], g["up608_z"][1] + SEAT_FLOOR)
    g["plate_z"] = tuple(j1_v4.GEO["plate_z"])
    # carriage mounting face (rail on the plate underside)
    g["car_face"] = g["plate_z"][0] - MG.H
    # carriage moment reference: mid-rail (ball tracks)
    g["z_ref"] = g["plate_z"][0] - MG.rail_h / 2
    g["arm_top"] = g["plate_z"][0] - 0.5
    # arm deepens to Z 45 for y >= 17 (under the carriage)
    g["arm_low"] = (ARM_LOW_Y, ARM_LOW)
    g["boss_r"] = B608.D / 2 + BOSS_WALL
    need = g["up608_z"][1] - g["lo608_z"][0]
    g["shaft_L"] = min((s for s in SHAFT_STOCK if s >= need), default=0.0)
    g["shaft_z"] = (g["arm_z"][1] - SHAFT_END_GAP - g["shaft_L"], g["arm_z"][1] - SHAFT_END_GAP)
    # Ø16 relief over the upper 608: only as high as the worst shaft top + ROT_GAP (0.5 mm steps), so the arm keeps a
    # full section under the cage post above it (review j1cad2 H2: the relief up to arm_top − 1 undercut the post root)
    g["relief_z1"] = math.ceil((g["shaft_z"][1] + SHAFT_SET + ROT_GAP) * 2) / 2
    # floor pocket under the shaft end: a slot along u over the full slide stroke to the hard stops (review j1cad2 H5)
    # half-length u, half-width
    g["pocket"] = (TRAVEL + SLOT_EXTRA + B608.d / 2 + ROT_GAP, B608.d / 2 + POCKET_Y + ROT_GAP)
    # motor: 20T band centred on the stage-1 band; hub top + gap under the pilot boss
    c1 = sum(g["st1_z"]) / 2
    g["p20_z"] = (c1 - PULLEY20[1] / 2 - PULLEY20[0],
                  c1 - PULLEY20[1] / 2 - PULLEY20[0] + 2 * PULLEY20[0] + PULLEY20[1] + PULLEY20[2])
    g["motor_face"] = MOTOR_FACE
    g["motor_top"] = g["motor_face"] + NEMA_L
    g["shaft_end_M"] = g["motor_face"] - NEMA_SHAFT
    g["conn"] = (-(NEMA_W / 2 + CONN[0]), g["motor_top"] - CONN[2], g["motor_top"] - CONN[1])   # y outer edge, z range
    g["hanger_z0"] = g["motor_face"] - 5.0                                    # hanger face plate under the motor face
    # rail and carriages (u)
    g["car_I"] = (g["u_I"] - MG.L / 2, g["u_I"] + MG.L / 2)
    g["car_M"] = (g["u_M"] - MG.L / 2, g["u_M"] + MG.L / 2)
    g["rail_u"] = (RAIL_U0, RAIL_U0 + RAIL_L)
    # rail holes: as many at the pitch as fit with ≥ rail_end at each end, centred (seller cut; the builder measures the
    # real end distances before P01 is printed, review j1cad2 H6)
    n_h = int((RAIL_L - 2 * MG.rail_end) // MG.pitch) + 1
    e_h = (RAIL_L - (n_h - 1) * MG.pitch) / 2
    g["rail_holes"] = tuple(RAIL_U0 + e_h + MG.pitch * k for k in range(n_h))
    g["rail_y"] = (RAIL_Y - MG.rail_w / 2, RAIL_Y + MG.rail_w / 2)
    g["car_y"] = (RAIL_Y - MG.W / 2, RAIL_Y + MG.W / 2)
    g["wall_y"] = WALL_Y
    # pull screws: one axis height for both, the knobs clear the plate and the motor top
    g["jack_z"] = JACK_Z
    nw, nt = NUT[JACK]
    g["post_top"] = g["jack_z"] + nw / 2 + BOSS_NUT_WALL
    g["post_I_u"] = (g["u_I"] + POST_I_DU - POST[0] / 2, g["u_I"] + POST_I_DU + POST[0] / 2)   # on the arm, y 0: no yaw
    g["post_M_u"] = (g["u_M"] + NEMA_W / 2 + 1.0, g["u_M"] + NEMA_W / 2 + 1.0 + POST[0])        # beyond the motor body
    g["slot_I"] = (g["post_I_u"][0] - TRAVEL - SLOT_EXTRA, g["post_I_u"][1] + TRAVEL + SLOT_EXTRA)
    # cage: nut in the post; screw through a lug beyond it (+u), spring between the lug and the knob further +u
    g["lug_I_u"] = (g["post_I_u"][1] + TRAVEL + SLOT_EXTRA, g["post_I_u"][1] + TRAVEL + SLOT_EXTRA + LUG_T)
    # hanger: the same pull folded back over the motor (inside the base): nut in a lug beyond the post, screw through
    # the post, spring between the post and the knob on the motor side (-u)
    g["lug_M_u"] = (g["post_M_u"][1] + TRAVEL + SLOT_EXTRA, g["post_M_u"][1] + TRAVEL + SLOT_EXTRA + LUG_T)
    g["tail_z"] = l1drive_v1.GEO["tailp_z"][0]
    return g


GEO = geo()


def forces():
    """Belt loads from the same calls as j1_v4 sec. 1b (no re-typed tensions)."""
    DT = drivetrain.design()
    z1a, z1b, L1b, C1b = DT["J1 stage 1 (motor -> intermediate)"]
    z2a, z2b, L2b, C2b = DT["J1 stage 2 (intermediate -> J1 hub)"]
    F_pull = cycle_v11.belt_pull(cycle_v11.J1_CAP_DESIGN, cycle_v11.R120)
    T_int = (cycle_v11.J1_CAP_DESIGN + cycle_v11.T_FRIC) / (z2b / z2a) / math.sqrt(cycle_v11.ETA)
    F1 = T_int / (z1b / math.pi / 1000)
    with contextlib.redirect_stdout(io.StringIO()):
        t1 = j1_v4.tensioner(F1, z1a, z1b, L1b, C1b, j1_v4.W_ST1, n_springs=1, L_pet=C1b)
        t2_free = j1_v4.tensioner(F_pull, z2a, z2b, L2b, C2b, 15, n_springs=1, L_pet=C2b)
        pull1 = 2 * t1["T0"] * t1["cos_a"]
        t2 = j1_v4.tensioner(F_pull, z2a, z2b, L2b, C2b, 15, n_springs=1, L_pet=C2b, F_spring=t2_free["Fs_tot"] - pull1)
    return dict(t1=t1, t2=t2, F1=F1, F2=F_pull, T_int=T_int)


def shaft_loads(g, Fu2, Fu1, Fy2, Fy1):
    """608 reactions and the largest shaft moment. Applied: stage 2 Fu2 toward J1 (-u) at the st2 centre, stage 1 Fu1
    toward
    the motor (+u) at the st1 centre; lateral Fy2, Fy1 in phase. Returns reactions and the moment from both ends
    (self-check)."""
    z1c, z2c = sum(g["st1_z"]) / 2, sum(g["st2_z"]) / 2
    z_lo, z_up = sum(g["lo608_z"]) / 2, sum(g["up608_z"]) / 2
    sp = z_up - z_lo
    loads = [(-Fu2, Fy2, z2c), (Fu1, Fy1, z1c)]
    Ru_up = -sum(fu * (z - z_lo) for fu, _, z in loads) / sp            # reactions balance the applied loads
    Ry_up = -sum(fy * (z - z_lo) for _, fy, z in loads) / sp
    Ru_lo = -sum(fu for fu, _, _ in loads) - Ru_up
    Ry_lo = -sum(fy for _, fy, _ in loads) - Ry_up

    def m_below(z):                                                    # moment at z from everything below it
        mu = Ru_lo * (z - z_lo) + sum(fu * (z - zz) for fu, _, zz in loads if zz < z)
        my = Ry_lo * (z - z_lo) + sum(fy * (z - zz) for _, fy, zz in loads if zz < z)
        return mu, my

    def m_above(z):                                                    # the same section from above (opposite sign)
        mu = Ru_up * (z_up - z) + sum(fu * (zz - z) for fu, _, zz in loads if zz > z)
        my = Ry_up * (z_up - z) + sum(fy * (zz - z) for _, fy, zz in loads if zz > z)
        return mu, my

    Ms = []
    for zc in (z1c, z2c):
        b, a = m_below(zc + 1e-9), m_above(zc + 1e-9)
        Ms.append((math.hypot(*b), math.hypot(*a)))
    return dict(R_up=math.hypot(Ru_up, Ry_up), R_lo=math.hypot(Ru_lo, Ry_lo), Ru_lo=Ru_lo, Ry_lo=Ry_lo, Ru_up=Ru_up,
                Ry_up=Ry_up, M=max(m for m, _ in Ms), M_selfcheck=max(abs(m - a) for m, a in Ms), span=sp,
                z1c=z1c, z2c=z2c, z_lo=z_lo, z_up=z_up)


def screw(g, side, t):
    """Pull-screw chain along u for one slide: needed length (thread start at the spring free length, slide at the far
    slot stop), the stock length, its tail at the working length. side 'I': knob-washer-spring-lug-gap-post(nut);
    side 'M': knob-washer-spring-post-gap-lug(nut)."""
    nw, nt = NUT[JACK]
    first = LUG_T if side == "I" else POST[0]                          # plain part next to the spring
    nut_part = POST[0] if side == "I" else LUG_T                       # part with the nut (nut centred in it)
    gap_nom, gap_far = TRAVEL + SLOT_EXTRA, 2 * TRAVEL + 2 * SLOT_EXTRA
    # under the knob -> nut near face
    to_nut = lambda Lsp, gap: WASHER[JACK][1] + Lsp + first + gap + nut_part / 2 - nt / 2
    need = to_nut(TS.L0, gap_far) + 1.2 * 0.7                           # 1.2 turns engaged at the free length, far stop
    L = min((s for s in SCREW_STOCK if s >= need), default=0.0)
    tail = L - (to_nut(t["Lw"], gap_nom) + nt / 2 + nut_part / 2)      # beyond the nut part at the working length
    return dict(need=need, L=L, tail=tail)


def main():
    out = []
    pr = out.append
    L = verify.Ledger("j1deck_v1")
    check = L.check
    g = GEO
    f = forces()
    t1, t2 = f["t1"], f["t2"]
    tol = 1 + cycle_v11.SET_TOL
    pr("# Module 1 v4.2 — J1 drive deck at part level (open question #28, E26; review j1deck D1–D14)\n")
    pr(f"Generated by `analysis/j1deck_v1.py`. u along the belt line from J1 toward the motor, y across it (rail "
       f"side +, the -x side: y direction {g['y_dir']:.0f}° in the base frame), Z above the table. CAD: "
       f"`hardware/1_base/build_parts.py` reads `GEO`.\n")
    pr("## Layout\n")
    pr("| Item | Value |")
    pr("|---|---|")
    for k, v in g.items():
        pr(f"| {k} | " + (", ".join(f"{x:.1f}" for x in v) if isinstance(v, tuple) else f"{v:.1f}") + " |")

    pr("\n## 1. Stack fit (E26: every part between its neighbours)\n")
    knob_bot = g["jack_z"] - KNOB[0] / 2
    gaps = [
        ("foot underside above the shell floor", g["foot_z"][0] - FLOOR_TOP, 0.5),
        ("90T top flange below the 30T band (pulley-pair hub)", g["st2_z"][0] - (g["st1_z"][1] + FL), 0.0),
        ("shaft bottom above the floor pocket (worst set + floor warp)",
         g["shaft_z"][0] - SHAFT_SET - (FLOOR_TOP - FLOOR_POCKET)
         - params.PRINT["warp_large"][1], ROT_GAP),
        ("shaft bottom through the lower inner ring (worst set)", g["lo608_z"][0] - (g["shaft_z"][0] + SHAFT_SET), 0.0),
        ("shaft top below the relief ceiling (worst set)", g["relief_z1"] - (g["shaft_z"][1] + SHAFT_SET), ROT_GAP),
        ("full arm section under the cage post (above the relief)", g["arm_top"] - g["relief_z1"], POST_ROOT_MIN),
        ("20T hub top below the NEMA pilot", g["motor_face"] - NEMA_PILOT - g["p20_z"][1], MOTOR_GAP),
        ("motor shaft end above the floor", g["shaft_end_M"] - FLOOR_TOP, 1.0),
        ("motor shaft end below the 20T bottom (full engagement)", g["p20_z"][0] - g["shaft_end_M"], 0.0),
        ("knobs / washers above the motor top (hanger knob over the motor)", knob_bot - g["motor_top"], KNOB_CLR),
        ("knobs / washers above the plate top", min(knob_bot, g["jack_z"] - WASHER[JACK][0] / 2) - g["plate_z"][1],
         KNOB_CLR),
        ("hanger face plate above the ballast cross wall (Z 30)", g["hanger_z0"] - 30.0, 1.0),
        ("post top below the L1 tail", g["tail_z"] - g["post_top"], TAIL_GAP),
    ]
    pr("| Gap | mm | min |")
    pr("|---|---|---|")
    for nm, v, lim in gaps:
        pr(f"| {nm} | {v:.1f} | {lim:.1f} |")
    worst = min(v - lim for _, v, lim in gaps)
    pr(f"\n- Worst margin {worst:.1f} mm → "
       f"**{check('deck stack fit', value=worst, limit=0.0, op='>=', unit='mm', ref='E26')}**. Stage 1 band "
       f"{g['st1_z'][0]:.1f}–{g['st1_z'][1]:.1f} ({BAND1} mm: a 9 or 10 mm belt, B-16/D4). The motor top "
       f"({g['motor_top']:.1f}) stands {g['motor_top'] - g['plate_z'][1]:+.1f} mm against the plate top in its "
       f"cut-out; its connector (rear cap, toward −y, Z {g['conn'][1]:.0f}–{g['conn'][2]:.0f}, out to y "
       f"{g['conn'][0]:.0f}) needs a side bay in the plate cut-out and a cable path down past the hanger (CAD, D3).")
    fl_nom = g["float"]
    fl_min = fl_nom - SPAN_TOL - WASH8[2] - UP_SPACER[2]
    pr(f"- Axial float of the lower inner ring on the shaft (D5): nominal {fl_nom:.1f}, short corner (span "
       f"−{SPAN_TOL}, both DIN 125 washer +{WASH8[2]}, printed spacer +{UP_SPACER[2]}) {fl_min:.1f} mm → "
       f"**{check('axial float', value=fl_min, limit=FLOAT_MIN, op='>=', unit='mm', ref='D5')}**; long corner "
       f"{fl_nom + SPAN_TOL + WASH8[2] + UP_SPACER[2]:.1f} mm (the pulley pair hangs from the glued upper inner ring).")
    pr(f"- Shaft: Ø8 g6 × {g['shaft_L']:.0f} (608 span {g['up608_z'][1] - g['lo608_z'][0]:.1f}), Z "
       f"{g['shaft_z'][0]:.1f}–{g['shaft_z'][1]:.1f} → **{check('shaft length', g['shaft_L'] > 0)}**. g6 (−5/−14 "
       f"µm) in the 608 bore (0/−8 µm): +3 µm interference to 14 µm clearance, slides on by hand; no bearing press "
       f"(D56, D6, D16). Seller-cut and chamfered (hardened chrome cannot be hacksawed, D20). The upper inner ring "
       f"is glued (project epoxy) on the top 3 mm of the shaft only (S5); it sits on a printed Ø{UP_SPACER[0]:.0f} "
       f"spacer on the pair, inside the shield bore, so squeeze-out reaches only rotating faces (G14). Turn the "
       f"pair a few times before the cure.")
    # spacer on the inner ring only (G14)
    sh_ok = RING_I_OD + 2 * 0.5 <= SHOULDER_D <= B608.land_o and 8.0 < UP_SPACER[0] <= RING_I_OD
    pr(f"- Shoulders over/under the 608 outer rings: annular, bore Ø{SHOULDER_D:.0f} (inner ring face Ø{RING_I_OD}, "
       f"outer ring land Ø{B608.land_o:.0f}) → **{check('shoulders on the outer rings', sh_ok, ref='D15')}**; the "
       f"arm roof gets a glue-relief groove under the upper inner ring (CAD).")
    # stage-2 strand back vs the arm step (D18): +y strand from the 30T toward the 120T at J1 (-u)
    DT = drivetrain.design()
    z2a, z2b, _, C2 = DT["J1 stage 2 (intermediate -> J1 hub)"]
    ra, Rb = z2a / math.pi, z2b / math.pi
    sa = (Rb - ra) / C2
    ca = math.sqrt(1 - sa ** 2)
    # arm step extends over the carriage / wall length
    du = -max(MG.L, WALL_L) / 2
    y_back = ra * ca + (ra * sa - du) * sa / ca + BELT_BACK
    c_str = ARM_LOW_Y - y_back
    pr(f"- Arm step (Z {ARM_LOW:.0f}–, y ≥ {ARM_LOW_Y:.0f}) over u ±{-du:.1f}: stage-2 strand back at y "
       f"{y_back:.1f} there → {c_str:.1f} mm → "
       f"**{check('arm step clear of the strand', value=c_str, limit=2.0, op='>=', unit='mm', ref='D18')}**.")
    c_wall = g["wall_y"][0] - g["r90_fl"]
    pr(f"- Cage wall at y {g['wall_y'][0]:.1f}–{g['wall_y'][1]:.1f}, 90T flange r {g['r90_fl']:.1f}: {c_wall:.1f} "
       f"mm → **{check('wall clear of the 90T', value=c_wall, limit=WALL_GAP, op='>=', unit='mm')}**.")

    pr("\n## 2. Rail and travel\n")
    stop = TRAVEL + SLOT_EXTRA                                         # the slot ends are the hard stops
    on_rail = min(g["car_I"][0] - stop - g["rail_u"][0], g["rail_u"][1] - (g["car_M"][1] + stop))
    gap_car = g["car_M"][0] - g["car_I"][1] - 2 * stop
    pr(f"- One {RAIL_L:.0f} mm rail, u {g['rail_u'][0]:.1f}–{g['rail_u'][1]:.1f}, two pre-mounted MGN9H ({MG.L} "
       f"long): cage at u {g['u_I']:.1f}, hanger at u {g['u_M']:.1f}, hard stops ±{stop:.2f} at the slot ends "
       f"(travel {TRAVEL:.2f}: 2 mm belt over a flange, ±0.25 belt, ±1 print). Margin to the rail ends "
       f"{on_rail:.1f} mm → **{check('carriages on the rail', value=on_rail, limit=1.0, op='>=', unit='mm')}**; "
       f"carriages {gap_car:.1f} mm apart at their closest → "
       f"**{check('carriages apart', value=gap_car, limit=1.0, op='>=', unit='mm')}**. The carriages never leave "
       f"the rail (B-14); the rail end at u 190 must stay inside the shell wall (CAD check).")
    # belt fitting (B-20): slack at the slack-side hard stop after the worst belt (−0.25) and print (−1) corners
    slack = 2 * (stop - 0.25 - 1.0)
    L.value("belt_fit_slack", slack, "mm")
    pr(f"- Belt fitting (B-20): at the slack-side hard stop each loop has {slack:.1f} mm of extra length (worst "
       f"belt and print corners). Order: the 310 loop goes on the 120T band before the rotor enters the housing "
       f"(CAD [5]), and on the 30T band before the pair goes up into the cage; the 240 loop goes on the 90T band "
       f"before the pair goes up, then over the motor 20T: walked on over its flange by turning the motor shaft by "
       f"hand (the standard way for closed GT2 loops on flanged pulleys) with the hanger at its slack stop.")

    pr("\n## 3. Intermediate: shaft, 608s, cage\n")
    # strength: both strands at the +10 % tight-side bound (upper bound); lateral F·sin α in phase
    Rs = shaft_loads(g, 2 * t2["tight"] * t2["cos_a"], 2 * t1["tight"] * t1["cos_a"], t2["F_lat"], t1["F_lat"])
    pr(f"- Belt loads (strength case, both strands at the tight-side bound): stage 2 "
       f"{2 * t2['tight'] * t2['cos_a']:.0f} N toward J1 at Z {Rs['z2c']:.1f}, stage 1 "
       f"{2 * t1['tight'] * t1['cos_a']:.0f} N toward the motor at Z {Rs['z1c']:.1f}; lateral ±{t2['F_lat']:.1f} / "
       f"±{t1['F_lat']:.1f} N. The 608s at Z {Rs['z_lo']:.1f} / {Rs['z_up']:.1f} straddle both bands (by "
       f"construction of the stack); reactions lower {Rs['R_lo']:.0f} N, upper {Rs['R_up']:.0f} N.")
    p_seat = max(Rs["R_lo"], Rs["R_up"]) / (B608.D * B608.B)
    pr(f"- Printed 608 seats (Ø{B608.D:.0f} × {B608.B:.0f}, outer rings glued in bond_608_od rib bores, zero play "
       f"without a press (review j1cad G4): the lower load direction swings with the lateral push, D6): "
       f"{p_seat:.2f} MPa → **{check('608 seat pressure', value=p_seat, limit=SIG_PETG, unit='MPa', ref='B1')}**.")
    sig = Rs["M"] / (math.pi * 8.0 ** 3 / 32)
    pr(f"- Ø8 shaft: largest moment {Rs['M']:.0f} N·mm (at a belt band; from below = from above within "
       f"{Rs['M_selfcheck']:.1e}, D10) → σ {sig:.0f} MPa → "
       f"**{check('shaft bending', value=sig, limit=SIG_SHAFT, unit='MPa')}** (hardened linear shaft). The pulley "
       f"pair is one print, so no belt torque passes through the shaft bond (D11).")
    b_u = 2 * g["boss_r"]
    arm_h = g["arm_top"] - g["arm_z"][0]
    foot_h = g["foot_z"][1] - g["foot_z"][0]
    lev = g["wall_y"][0]
    sec = lambda h, b: h * b ** 2 / 6                                  # u load on a section b along u, h tall
    wt, wl = g["wall_y"][1] - g["wall_y"][0], WALL_L
    hw = g["car_face"] - g["foot_z"][1]
    s_arm = Rs["R_up"] * lev / sec(arm_h, b_u)
    root_h = g["car_face"] - ARM_LOW                                   # arm root under the carriage edge (y = car_y0)
    s_root = Rs["R_up"] * g["car_y"][0] / sec(root_h, b_u)
    s_foot = Rs["R_lo"] * lev / sec(foot_h, b_u)
    s_wall = Rs["R_lo"] * hw / sec(wt, wl) + Rs["R_lo"] * (lev + wt / 2) / (0.23 * wl * wt ** 2)
    s_max = max(s_arm, s_root, s_foot, s_wall)
    pr(f"- Cage stresses (arm {arm_h:.1f} × {b_u:.0f}; arm root under the carriage edge y {g['car_y'][0]:.0f}, Z "
       f"{ARM_LOW:.0f}–{g['car_face']:.0f}; foot {foot_h:.1f} × {b_u:.0f}; wall {wt:.1f} × {wl:.1f} over {hw:.0f} "
       f"mm): arm {s_arm:.2f}, root {s_root:.2f}, foot {s_foot:.2f}, wall {s_wall:.2f} MPa → "
       f"**{check('cage stress', value=s_max, limit=SIG_PETG, unit='MPa', ref='B1')}**.")
    # tilt at the live-spring loads (D12): all cage terms, both planes
    Rl = shaft_loads(g, 2 * t2["T0"] * tol * t2["cos_a"], 2 * t1["T0"] * tol * t1["cos_a"], t2["F_lat"], t1["F_lat"])
    Ek = E_PETG * j1_v4.KNOCK
    cant = lambda F, Lc, I: F * Lc ** 3 / (3 * Ek * I)
    d_arm = cant(Rl["R_up"], lev, arm_h * b_u ** 3 / 12)
    d_foot = cant(Rl["R_lo"], lev, foot_h * b_u ** 3 / 12)
    d_wu = cant(abs(Rl["Ru_lo"]), hw, wt * wl ** 3 / 12)
    d_wy = cant(abs(Rl["Ry_lo"]), hw, wl * wt ** 3 / 12)
    th = abs(Rl["Ru_lo"]) * (lev + wt / 2) * hw / (Ek / 2.6 * 0.23 * wl * wt ** 3)
    d_tor = th * (lev + wt / 2)
    tilt = (d_arm + d_foot + math.hypot(d_wu + d_tor, d_wy)) / Rl["span"]
    pr(f"- Shaft tilt at the live-spring loads (+10 %), ×{j1_v4.KNOCK} printed knock-down: arm {d_arm * 1000:.0f}, "
       f"foot {d_foot * 1000:.0f}, wall u {d_wu * 1000:.0f} + torsion {d_tor * 1000:.0f}, wall y {d_wy * 1000:.0f} "
       f"µm over {Rl['span']:.0f} mm → {tilt * 1000:.2f} mrad vs ¼° (assumption) → "
       f"**{check('shaft tilt', value=tilt * 1000, limit=TILT_MAX * 1000, unit='mrad', ref='D12')}**. The motor "
       f"hanger tilt adds to it on stage 1: the CAD gate computes the hanger box stiffness.")

    pr("\n## 4. Carriage moments (positions from GEO, E26; combined, D7)\n")
    caps = dict(P=MG.MP * MG.knock / 1.5, R=MG.MR * MG.knock / 1.5, Y=MG.MY * MG.knock / 1.5)
    zr, zs = g["z_ref"], g["jack_z"]
    z1c, z2c = Rs["z1c"], Rs["z2c"]
    worst = dict(I=0.0, M=0.0)
    Mp = dict(I=0.0, M=0.0)
    roll = dict(I=(abs(t2["F_lat"]) * (zr - z2c) + abs(t1["F_lat"]) * (zr - z1c)) / 1000,
                M=abs(t1["F_lat"]) * (zr - z1c) / 1000 + MOTOR_M * G * RAIL_Y / 1000)
    for k1 in (1 - cycle_v11.SET_TOL, tol):
        for k2 in (1 - cycle_v11.SET_TOL, tol):
            P2 = 2 * t2["T0"] * k2 * t2["cos_a"]
            P1 = 2 * t1["T0"] * k1 * t1["cos_a"]
            S = P2 - P1                                                # cage spring (pulls +u)
            M_I = abs(-P2 * (z2c - zr) + P1 * (z1c - zr) + S * (zs - zr)) / 1000
            M_M = abs(-P1 * (z1c - zr) + P1 * (zs - zr)) / 1000         # hanger: a couple, belt band to jack axis
            Mp["I"], Mp["M"] = max(Mp["I"], M_I), max(Mp["M"], M_M)
    for s_ in ("I", "M"):
        worst[s_] = Mp[s_] / caps["P"] + roll[s_] / caps["R"] + 0.0 / caps["Y"]
    pr(f"- Pitch, all ±{cycle_v11.SET_TOL * 100:.0f} % setting corners (belts at Z {z1c:.1f} / {z2c:.1f}, pull "
       f"screws at Z {zs:.1f}): cage {Mp['I']:.2f}, hanger {Mp['M']:.2f} N·m (its belt and spring form a couple "
       f"{zs - z1c:.0f} mm tall). Roll: cage {roll['I']:.2f}, hanger {roll['M']:.2f} N·m (motor {MOTOR_M:.2f} kg at "
       f"y {RAIL_Y:.0f}). Yaw 0 (posts and belt lines on y 0, ΣF_u = 0 on each slide).")
    ratio = max(worst.values())
    pr(f"- MGN9H ×{MG.knock} (clone) / 1.5: M_P {caps['P']:.2f}, M_R {caps['R']:.2f} N·m ({MG.source}). Combined "
       f"ΣM/M_cap: cage {worst['I']:.2f}, hanger {worst['M']:.2f} → "
       f"**{check('carriage combined', value=ratio, limit=1.0, unit='-', ref='D7, SF 1.5')}**.")

    # rail on the plate inserts (B6, review j1cad G11): the steel rail on its M3 inserts is a beam on an elastic
    # foundation; a point moment M0 gives the largest foundation pull p = 0.322·M0·β² per mm (Hetényi, infinite beam:
    # max of e^-u sin u), β = (k_f / 4EI)^¼, k_f = insert axial stiffness / pitch. k per insert is not known: evaluated
    # over K_INS.
    E_ST = 200e3
    I_rail = MG.rail_w * MG.rail_h ** 3 / 12
    n_ins = len(g["rail_holes"])
    # roll (review j1cad2 H7): one screw row on the rail centreline, so roll pries about a rail edge at rail_w/2. The
    # rail is a torsion bar on rotational springs (insert k · (rail_w/2)² per pitch): a point torque T0 decays as
    # e^(-x/λ), λ = sqrt(GJ / k_t), peak foundation torque T0 / (2λ) per mm. J: Roark rectangle b·t³·(1/3 − 0.21 t/b (1
    # − t⁴/12b⁴)). Near a rail end the decaying field folds back: end factor 1 + e^(-x/len) with x = block centre to the
    # nearer rail end (exact 2 at the end, → 1 far from it), applied to both terms.
    b_, t_ = MG.rail_w, MG.rail_h
    J_rail = b_ * t_ ** 3 * (1 / 3 - 0.21 * t_ / b_ * (1 - t_ ** 4 / (12 * b_ ** 4)))
    x_end = {s_: min(u_ - g["rail_u"][0], g["rail_u"][1] - u_) for s_, u_ in (("I", g["u_I"]), ("M", g["u_M"]))}
    F_ins, F_rows = 0.0, {}
    for k_ins in K_INS:
        beta = (k_ins / MG.pitch / (4 * E_ST * I_rail)) ** 0.25
        lam = math.sqrt(G_ST * J_rail / (k_ins * (MG.rail_w / 2) ** 2 / MG.pitch))
        for s_ in ("I", "M"):
            F_p = 0.322 * Mp[s_] * 1000 * beta ** 2 * MG.pitch * (1 + math.exp(-beta * x_end[s_]))
            F_r = roll[s_] * 1000 / (2 * lam) * MG.pitch / (MG.rail_w / 2) * (1 + math.exp(-x_end[s_] / lam))
            if F_p + F_r > F_ins:
                F_ins, F_rows = F_p + F_r, dict(s=s_, p=F_p, r=F_r, lam=lam, x=x_end[s_])
    tau_ins = F_ins / (math.pi * params.INSERT["M3"].hole * params.INSERT["M3"].L)
    pr(f"- Rail on {n_ins} M3 inserts (pitch {MG.pitch:.0f}): steel rail EI {E_ST * I_rail / 1e6:.1f} N·m² on "
       f"inserts of {K_INS[0] / 1000:.0f}–{K_INS[1] / 1000:.0f} kN/mm (assumption) spreads the largest slide pitch "
       f"{max(Mp.values()):.2f} N·m and roll about the rail edge (rail torsion, λ {F_rows['lam']:.0f} mm, rail-end "
       f"factor at {F_rows['x']:.0f} mm) to ≤ {F_ins:.0f} N per insert "
       f"({'cage' if F_rows['s'] == 'I' else 'hanger'}: pitch {F_rows['p']:.0f} + roll {F_rows['r']:.0f}); knurl "
       f"shear along Z {tau_ins:.2f} MPa → "
       f"**{check('rail inserts sustained', value=tau_ins, limit=1.8, unit='MPa', ref='B6')}**. The hand-snug screw "
       f"preload relaxes by creep (B1) and is not counted; the rail stays seated as long as the external pull is "
       f"carried.")

    pr("\n## 5. Pull screws, posts, springs\n")
    nw, nt = NUT[JACK]
    pr(f"- DIN 562 {JACK} nuts ({nw} × {nt}): post {POST[0]:.0f} × {POST[1]:.0f} walls {(POST[1] - nw) / 2:.1f} mm "
       f"→ **{check('post nut boss', value=(POST[1] - nw) / 2, limit=BOSS_NUT_WALL, op='>=', unit='mm',
                    ref='S2-6, E2')}**; "
       f"hanger lug {LUG_T:.0f} along u, walls {(LUG_T - nt) / 2:.1f} → "
       f"**{check('lug nut boss', value=(LUG_T - nt) / 2, limit=BOSS_NUT_WALL, op='>=', unit='mm', ref='S2-6, E2')}**.")
    sc = {s_: screw(g, s_, t) for s_, t in (("I", t2), ("M", t1))}
    ok_sc = all(v["L"] > 0 and 0.0 <= v["tail"] <= TAIL_MAX for v in sc.values())
    pr("- Pull rods (DIN 976 " + JACK + " threaded rod, fully threaded so the nut finds thread at every corner, "
                                        "D17; knob Ø" + f"{KNOB[0]:.0f} × {KNOB[1]:.0f} with a captive nut, glued): " +
       "; ".join(f"{nm} needs ≥ {v['need']:.1f} (1.2 turns in the nut at the spring free length, slide at the far "
                 f"stop) → cut {v['L']:.0f}, tail {v['tail']:.1f} mm at the working length"
                 for nm, v in (("cage", sc["I"]), ("hanger", sc["M"]))) +
       f" → **{check('screw length', ok_sc)}** (tail 0…{TAIL_MAX:.0f}).")
    S_max = max(t2["Fs"], t1["Fs"]) * tol
    # root taken at the relief ceiling: below it the arm is cut away (H2)
    lev_p = zs - g["relief_z1"]
    s_post = S_max * lev_p / sec(POST[1], POST[0])
    pr(f"- Post bending: spring {S_max:.0f} N (+10 %) at {lev_p:.1f} mm above the relief ceiling (the full post "
       f"section ends there, review j1cad2 H2) → {s_post:.2f} MPa → "
       f"**{check('post bending', value=s_post, limit=SIG_PETG, unit='MPa', ref='B1')}**.")
    pr(f"- Spring seats: DIN 9021 {JACK} washer Ø{WASHER[JACK][0]:.0f} under the knob, over the spring Ø{TS.De:.0f} "
       f"→ **{check('spring seats', WASHER[JACK][0] >= TS.De + 1.0)}**; working lengths stage 2 {t2['Lw']:.1f}, "
       f"stage 1 {t1['Lw']:.1f} mm (j1_v4 sec. 1b), set with the feeler fork (B-6). Turning torque ≈ "
       f"{S_max * (0.7 / (2 * math.pi) + 0.15 * 3.55 / 2 / math.cos(math.radians(30)) + 0.15 * 5.0) / 1000:.2f} "
       f"N·m: finger-tight on the knob.")
    Lw_hi = lambda t: TS.L0 + j1_v4.TENS_L0_TOL - t["Fs"] / (t["sp"]["k"] * (1 + TS.k_tol))   # long-spring corner (D21)
    end_I = g["lug_I_u"][1] + Lw_hi(t2) + WASHER[JACK][1] + KNOB[1]
    start_M = g["post_M_u"][0] - Lw_hi(t1) - WASHER[JACK][1] - KNOB[1]
    c_chain = start_M - stop - (end_I + stop)
    pr(f"- Above the plate: cage lug u {g['lug_I_u'][0]:.1f}–{g['lug_I_u'][1]:.1f}, its spring and knob to u "
       f"{end_I:.1f}; hanger knob and spring from u {start_M:.1f} to its post, lug u "
       f"{g['lug_M_u'][0]:.1f}–{g['lug_M_u'][1]:.1f} (deck ends there). The two chains stay {c_chain:.1f} mm apart "
       f"with both slides at their stops and both springs at the long corner (L0 +{j1_v4.TENS_L0_TOL}, rate "
       f"+{TS.k_tol * 100:.0f} %) → "
       f"**{check('jack chains apart', value=c_chain, limit=FINGER, op='>=', unit='mm')}** (a fingertip between the "
       f"knobs).")
    on_arm = g["post_I_u"][0] >= g["u_I"] - g["boss_r"] - 1e-6
    pr(f"- Cage post u {g['post_I_u'][0]:.1f}–{g['post_I_u'][1]:.1f} on the arm boss (u "
       f"{g['u_I'] - g['boss_r']:.1f}–{g['u_I'] + g['boss_r']:.1f}) → **{check('cage post on the arm', on_arm)}**. "
       f"Plate slot u {g['slot_I'][0]:.1f}–{g['slot_I'][1]:.1f}; the hanger post rises beyond the motor body "
       f"through the motor cut-out, lengthened by the stops.")

    for k, v, u in (("R_lo608", Rs["R_lo"], "N"), ("R_up608", Rs["R_up"], "N"), ("shaft_sigma", sig, "MPa"),
                    ("combined_worst", ratio, "-"), ("tilt", tilt * 1000, "mrad"), ("st1_z0", g["st1_z"][0], "mm"),
                    ("motor_top", g["motor_top"], "mm"), ("jack_z", g["jack_z"], "mm"),
                    ("deck_u_end", g["lug_M_u"][1], "mm")):
        L.value(k, v, u)
    pr(f"\n## Verdict\n\n**{L.verdict()}**\n")
    pr("## Assumptions\n")
    pr("- Strength checks (shaft, 608 seats, cage): both strands of each belt at the +10 % tight-side bound (upper "
       "bound, ≈ 1.8× the strand sum). Carriage moments and tilt: the strand sum is set by the live spring (fixed "
       "centre: T_t + T_s = 2 T0) at the ±10 % setting corners.")
    pr("- Cage compliance: rectangular sections, PETG E × knock-down; torsion constant 0.23·b·t³ (exact 0.249 at "
       "b/t 2.5).")
    pr("- Two glue sessions (review j1cad2 H10). Cure 1 (one evening, overnight): upper 608 outer ring into the "
       "cage arm, lower 608 outer ring into the foot (bond-rib bores, D56 glue), pulley pair onto the shaft in its "
       "setting cup (glue on the top 3 mm of the pair's bore only; tape on the cup rim; wipe the shaft below the "
       "pair before it cures, H3). Cure 2 (next evening, overnight): the shaft top into the upper inner ring with "
       "the belts already looped; tension only after it.")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    return L.write(os.path.splitext(OUT)[0] + ".json")


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
