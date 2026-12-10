"""Module 2 v1 — the J2 drive on the L1 tail at part level (system review S2-5..S2-7, S2-12; j2_v4 sec. 4).

The 30T/72T intermediate is one print glued on a rotating Ø8 g6 × 40 hardened shaft that runs in two 608s which STRADDLE
both belt loads: the lower 608 in a boss on the sled under the 30T, the upper 608 in a bridge over the 72T (two legs on
the sled beside the pulleys). The sled rides on an MGN9C (100 mm stock rail) in the tail; M2 on its own MGN9C (100 mm
stock rail, offset in y beside the axle boss) and a bracket on the sled. Tensioning (j2_v4 sec. 4, D56): each slide is
PULLED toward the tail end by a screw whose head sits outside a wall with the tension spring between head and wall; the
screw threads into a captive DIN 562 square nut in a boss on the slide. Frame: L1 frame (x along L1 from J1, J2 at x =
L1), Z above the table. CAD: `hardware/system/build_system.py` reads GEO. Writes results/l1drive_v1.md and .json
(ledger).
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
import j1_v4  # noqa: E402
import j2_v4  # noqa: E402

OUT = os.path.join(HERE, "results", "l1drive_v1.md")
A = params.ARM
MG = params.MGN9C
B608 = params.BRG["608"]
TS = params.TENS_SPRING
L1 = A["L1"]

# ------------------------------------------------------------------ inputs
FL = 1.5                         # printed pulley flange
RUN_GAP = 1.5                    # rotating flange <-> stationary boss / bridge (608 inner-ring spacer washer)
SEAT_FLOOR = 1.0                 # shoulder under / over each 608 outer ring
SLED_T = 6.0                     # sled plate
BOSS_WALL = 2.5                  # printed wall around a 608 seat
# Ø8 g6 hardened linear shaft × 40 (not an m6 dowel: no 608 press, j1deck review D6), glued in the pulley, rotating in
# the 608s
AXLE = (8.0, 40.0)
# sled travel either way: flange slip, belt length, L1 build (j2_v4 sec. 4)
TRAVEL = 2.0 + j2_v4.BELT_LEN_TOL / 2 + 1.5
# upper 608 inner ring axial float on the shaft (D58 rule, m2pre L11): the flat 72T top face is the stop (the pulley
# pair prints inverted, CAD step 3)
FLOAT = RUN_GAP
TRAVEL_M2 = 2.0                  # M2 slide travel either way (stage 1, 202 belt: short centre distance)
# intermediate axis (stage-2 centre distance from J2); the tail layout is relative to it
_X_I2 = L1 - j2_v4.ST2[3]
# tail end wall outer face (Q01 one print); kept 114.7 behind the axis + extra travel
X_TAIL = round(_X_I2 - 114.7 - (TRAVEL - 3.8), 1)
WALL_T = 6.0
SLED_X0 = round(_X_I2 - 104.7, 1)   # sled rear end (an input, so 'sled travel room' can fail: E18)
SLED_HALF_W = 34.0               # sled half width: the bridge legs stand outside the 72T flange
LEG = (6.0, 16.0)                # bridge leg thickness (y), length (x)
RAIL_L = 100.0                   # stock MGN9 rails (shopping list: no cutting)
# sled carriage centre: 22 behind the axis so its screws clear the lower 608 boss (m2pre L7)
X_CAR = round(_X_I2 - 22.0, 1)
M2_RAIL_Y = -20.0                # M2 rail offset beside the lower 608 boss (y 0)
# DIN 562 square nut width, thickness (M4 is 2.2; 3.2 was DIN 557, j1deck review D14)
NUT = {"M4": (7.0, 2.2), "M3": (5.5, 1.8)}
BOSS_NUT_WALL = 2.0              # printed wall around a nut slot
SCREW_D = {"M4": 4.0, "M3": 3.0}
# nut boss heights above the sled top / M2 bracket plate (inputs: 'nut bosses' can fail)
BOSS_H = {"st2": 11.0, "st1": 9.5}
M2_BRACKET_DX = 26.0             # bracket half length (x) about the M2 axis
# DIN 9021 large washers (OD, t): the M3 head (Ø5.5) would pass the spring bore
WASHER = {"M4": (12.0, 1.0), "M3": (9.0, 0.8)}
STD_L = (16, 20, 25, 30, 35, 40, 45, 50)   # stock ISO 4762 / ISO 4017 lengths M3/M4 (mm)
NUT_PAST = 1.0                   # tip at least 2 threads past the square nut's far face (E29)
TIP_CLEAR = 0.5                  # tip clear of the next part, or a tip pocket in it
# slide position spread in service (belt, build)
OP_SLIDE = {"st2": j2_v4.BELT_LEN_TOL / 2 + 1.5, "st1": j2_v4.BELT_LEN_TOL / 2 + 0.5}
SPAR_KERF = 2.0                  # hacksaw cut + filing per cut (L1 and L2 spars from 1 m bars)
SPAR_UNDER = 1.5                 # L1 spar top under the sled bottom (S2-5 rework widened the sled to the spars)


def geo():
    g = {}
    DT = j2_v4.DT
    C3 = DT["J2 stage 1 (M2 -> intermediate, on L1 tail)"][3]
    C4 = DT["J2 stage 2 (intermediate -> J2 hub, along L1)"][3]
    band = j2_v4.GEO["band"]
    g["X_I2"] = L1 - C4
    g["X_M2"] = g["X_I2"] - C3
    g["band"] = band
    # lower 608 housing on the sled top
    g["boss_z"] = (band[0] - FL - RUN_GAP - B608.B - SEAT_FLOOR, band[0] - FL - RUN_GAP)
    g["sled_z"] = (g["boss_z"][0] - SLED_T, g["boss_z"][0])
    g["rail_z"] = (g["sled_z"][0] - MG.H, g["sled_z"][0] - MG.H + MG.rail_h)               # carriage face = sled bottom
    g["tailp_z"] = (g["rail_z"][0] - 6.0, g["rail_z"][0])
    # 72T (6 mm belt) above the 30T
    g["st1_z"] = (band[1] + 2 * FL, band[1] + 2 * FL + 6.0)
    g["bridge_z"] = (g["st1_z"][1] + FL + RUN_GAP, g["st1_z"][1] + FL + RUN_GAP + B608.B + SEAT_FLOOR)
    g["lo608_z"] = (g["boss_z"][0] + SEAT_FLOOR, g["boss_z"][0] + SEAT_FLOOR + B608.B)
    g["up608_z"] = (g["bridge_z"][0], g["bridge_z"][0] + B608.B)
    g["axle_z"] = (g["lo608_z"][0], g["lo608_z"][0] + AXLE[1])
    g["boss_r"] = B608.D / 2 + BOSS_WALL
    r72 = 72 * 2 / math.pi / 2 + FL
    g["leg_y"] = (r72 + 3.0, r72 + 3.0 + LEG[0])
    g["leg_x"] = (g["X_I2"] - LEG[1] / 2, g["X_I2"] + LEG[1] / 2)
    # front flush with the 608 boss (Q01 ring)
    g["sled_x"] = (SLED_X0, g["X_I2"] + g["boss_r"])
    g["rail_x"] = (X_CAR - RAIL_L + 30.0, X_CAR + 30.0)
    g["car_x"] = (X_CAR - MG.L / 2, X_CAR + MG.L / 2)
    # stage-2 jack: M4 through the tail wall into a nut boss on the sled's rear end (above the sled)
    nw, nt = NUT["M4"]
    g["j2_axis_z"] = g["sled_z"][1] + BOSS_NUT_WALL + nw / 2
    g["j2_boss"] = (g["sled_x"][0], g["sled_x"][0] + 12.0, g["sled_z"][1], g["sled_z"][1] + BOSS_H["st2"])
    g["wall_z"] = (g["tailp_z"][0], g["j2_boss"][3] + 1.0)
    # M2 slide on its own rail on the sled top, y offset
    g["m2rail_x"] = (g["X_M2"] - 45.0, g["X_M2"] - 45.0 + RAIL_L)
    g["m2car_z"] = (g["sled_z"][1], g["sled_z"][1] + MG.H)
    g["m2plate_z"] = (g["m2car_z"][1], g["m2car_z"][1] + 3.0)
    g["m2face_z"] = (g["st1_z"][1] + 1.0, g["st1_z"][1] + 5.0)                               # face plate over the 20T
    g["m2_x"] = (g["X_M2"] - M2_BRACKET_DX, g["X_M2"] + M2_BRACKET_DX)
    # stage-1 jack: M3 through a wall on the sled (behind the M2 bracket) into a nut boss on the bracket's rear end
    nw1, nt1 = NUT["M3"]
    g["j1_axis_z"] = g["m2plate_z"][1] + BOSS_NUT_WALL + nw1 / 2
    g["j1_boss"] = (g["m2_x"][0], g["m2_x"][0] + 10.0, g["m2plate_z"][1], g["m2plate_z"][1] + BOSS_H["st1"])
    g["st1wall_x"] = (g["m2_x"][0] - TRAVEL_M2 - 4.0 - 5.0, g["m2_x"][0] - TRAVEL_M2 - 4.0)
    g["st1wall_z"] = (g["sled_z"][1], g["j1_axis_z"] + 6.0)
    g["spar_z"] = g["sled_z"][0] - SPAR_UNDER - params.L1_SPAR["d"] / 2     # L1 spar centre (Al 20 x 1.5, m2pre L15)
    return g


GEO = geo()


def main():
    out = []
    pr = out.append
    L = verify.Ledger("l1drive_v1")
    check = L.check
    g = GEO
    pr("# Module 2 v1 — J2 drive on the L1 tail at part level (system review S2-5..S2-7)\n")
    pr("Generated by `analysis/l1drive_v1.py`. L1 frame (x from J1 along L1), Z above the table. CAD: "
       "`hardware/system/build_system.py` reads `GEO`.\n")
    pr("## Layout\n")
    pr("| Item | Value |")
    pr("|---|---|")
    for k, v in g.items():
        pr(f"| {k} | " + (", ".join(f"{x:.1f}" for x in v) if isinstance(v, tuple) else f"{v:.1f}") + " |")

    pr("\n## Checks\n")
    # forces: the same calls as j2_v4 sec. 4
    F_pull2 = cycle_v11.belt_pull(cycle_v11.J2_CAP_DESIGN, cycle_v11.R100)
    T_int = (cycle_v11.J2_CAP_DESIGN + cycle_v11.T_FRIC) / (j2_v4.T100 / j2_v4.T30) / math.sqrt(cycle_v11.ETA)
    F_pull1 = T_int / (j2_v4.pd(j2_v4.ST1[1]) / 2000)
    with contextlib.redirect_stdout(io.StringIO()):
        t2 = j1_v4.tensioner(F_pull2, *j2_v4.ST2[:4], cycle_v11.BELT_J2, n_springs=1, L_pet=100.0,
                             L_al=j2_v4.ST2[3] - 100.0)
        t1 = j1_v4.tensioner(F_pull1, *j2_v4.ST1[:4], 6, n_springs=1, L_pet=j2_v4.ST1[3])
    # belt resultants on the intermediate (tight + slack ≈ 2 T0 + pull at the cap), opposite directions along x
    R_st2 = 2 * t2["T0"] * t2["cos_a"] + F_pull2
    R_st1 = 2 * t1["T0"] * t1["cos_a"] + F_pull1
    z_lo, z_up = sum(g["lo608_z"]) / 2, sum(g["up608_z"]) / 2
    z_st2, z_st1 = sum(g["band"]) / 2, sum(g["st1_z"]) / 2
    span = z_up - z_lo
    # +x force 852 at z_st2, -x force 202 at z_st1; reactions at the two 608s (moments about the lower 608)
    R_up = (R_st2 * (z_st2 - z_lo) - R_st1 * (z_st1 - z_lo)) / span
    R_lo = R_st2 - R_st1 - R_up
    straddle = g["lo608_z"][1] <= g["band"][0] and g["up608_z"][0] >= g["st1_z"][1]
    pr(f"- Belt resultants on the intermediate: 900 (stage 2) {R_st2:.0f} N toward J2 at Z {z_st2:.1f}, 202 (stage "
       f"1) {R_st1:.0f} N toward M2 at Z {z_st1:.1f}. The 608s at Z {z_lo:.1f} / {z_up:.1f} straddle both belt "
       f"bands (S2-5) → **{check('608s straddle the belts', straddle, ref='S2-5')}**; reactions {abs(R_lo):.0f} / "
       f"{abs(R_up):.0f} N.")
    p_seat = max(abs(R_lo), abs(R_up)) / (B608.D * B608.B)
    pr(f"- Printed 608 seats (Ø{B608.D:.0f} × {B608.B:.0f}): projected pressure {p_seat:.2f} MPa → "
       f"**{check('608 seat pressure', value=p_seat, limit=5.0, unit='MPa', ref='B1')}**.")
    # axle bending: worst section moment between the bearings
    M_ax = max(abs(R_lo) * (z_st2 - z_lo), abs(R_up) * (z_up - z_st1)) / 1000
    sig = M_ax / (math.pi * (AXLE[0] / 1000) ** 3 / 32) / 1e6
    pr(f"- Ø{AXLE[0]:.0f} g6 shaft between the 608s: M {M_ax * 1000:.0f} N·mm → σ {sig:.1f} MPa (hardened pin) → "
       f"**{check('axle bending', value=sig, limit=200.0, unit='MPa')}**. Pin length {AXLE[1]:.0f} = lower 608 "
       f"bottom to upper 608 top {g['up608_z'][1] - g['lo608_z'][0]:.0f} mm → "
       f"**{check('axle length', abs(AXLE[1] - (g['up608_z'][1] - g['lo608_z'][0])) <= 1.0)}**.")
    pitch = z_st2 - g["sled_z"][0]
    pr(f"- Stage-2 band {pitch:.1f} mm above the sled carriage face (j2_v4 sec. 4 sized the carriage moment for ≤ "
       f"25) → **{check('stage-2 pitch height', value=pitch, limit=25.0, unit='mm', ref='j2_v4 sec. 4')}**.")
    room = g["sled_x"][0] - (X_TAIL + WALL_T)
    pr(f"- Sled rear end {room:.1f} mm in front of the tail wall vs travel {TRAVEL} → "
       f"**{check('sled travel room', value=room, limit=TRAVEL, op='>=', unit='mm')}**.")
    on_rail = min(g["car_x"][0] - TRAVEL - g["rail_x"][0], g["rail_x"][1] - (g["car_x"][1] + TRAVEL))
    x_m2c = (g["X_M2"] - MG.L / 2, g["X_M2"] + MG.L / 2)
    on_rail_m2 = min(x_m2c[0] - TRAVEL_M2 - g["m2rail_x"][0], g["m2rail_x"][1] - (x_m2c[1] + TRAVEL_M2))
    pr(f"- Carriages on their 100 mm stock rails over the travel: sled {on_rail:.1f} mm, M2 {on_rail_m2:.1f} mm to "
       f"the rail end → "
       f"**{check('carriages on rails', value=min(on_rail, on_rail_m2), limit=0.0, op='>=', unit='mm')}**.")
    # the M2 rail must not reach the stage-1 wall or the lower 608 boss
    c_wall = g["m2rail_x"][0] - g["st1wall_x"][1] if abs(M2_RAIL_Y) - MG.rail_w / 2 < 8.0 else 99.0
    c_boss = abs(M2_RAIL_Y) - MG.rail_w / 2 - g["boss_r"] if g["m2rail_x"][1] > g["X_I2"] - g["boss_r"] else 99.0
    c_leg = g["leg_y"][0] - (abs(M2_RAIL_Y) + MG.rail_w / 2) if g["m2rail_x"][1] > g["leg_x"][0] else 99.0
    c_m2 = min(c_wall, c_boss, c_leg)
    pr(f"- M2 rail at y {M2_RAIL_Y:.0f}, x {g['m2rail_x'][0]:.0f}…{g['m2rail_x'][1]:.0f}: clear of the stage-1 "
       f"wall, the lower 608 boss (r {g['boss_r']:.1f}) and the bridge leg by {c_m2:.1f} mm (S2-7) → "
       f"**{check('M2 rail clear', value=c_m2, limit=1.0, op='>=', unit='mm', ref='S2-7')}**.")
    M_y = (R_st1) * abs(M2_RAIL_Y) / 1000
    pr(f"- The offset rail adds a yaw couple {M_y:.2f} N·m on the M2 carriage vs {MG.MY * MG.knock:.1f} N·m "
       f"(×{MG.knock}) → "
       f"**{check('M2 carriage yaw', value=M_y * 1.5, limit=MG.MY * MG.knock, unit='N*m', ref='SF 1.5')}**.")
    # nut bosses (S2-6): each nut slot has printed wall all round and the screw engages the full nut
    eng = []
    for nm, (x0, x1, z0, z1), axis, size in (("stage 2 (sled)", g["j2_boss"], g["j2_axis_z"], "M4"),
                                             ("stage 1 (M2 bracket)", g["j1_boss"], g["j1_axis_z"], "M3")):
        nw, nt = NUT[size]
        wall = min(axis - nw / 2 - z0, z1 - (axis + nw / 2), (x1 - x0 - nt) / 2)
        eng.append((nm, size, wall))
    w_min = min(w for _, _, w in eng)
    v_boss = check('nut bosses', value=w_min, limit=BOSS_NUT_WALL - 0.01, op='>=', unit='mm', ref='S2-6, E2')
    pr("- Jack-screw nut bosses (S2-6): " + "; ".join(f"{nm} {size} DIN 562 nut, wall {w:.1f} mm" for nm, size,
                                                      w in eng)
       + f" → **{v_boss}**. Both screws are pulled (j2_v4 'pushes' corrected, S2-12): the head sits outside the "
         f"wall with the spring between head and wall; turning in pulls the slide toward the tail end and tightens "
         f"the belt. Both heads face the tail end.")
    sp_hi = g["j1_axis_z"] - WASHER["M3"][0] / 2 - g["j2_boss"][3]
    sp_in = TS.De - 2 * TS.d
    pr(f"- Spring seats: each screw head bears on a DIN 9021 washer (M4 Ø{WASHER['M4'][0]:.0f}, M3 "
       f"Ø{WASHER['M3'][0]:.0f}) wider than the spring (Ø{TS.De:.0f}, bore {sp_in:.0f}); an M3 head Ø5.5 alone "
       f"would slip into the bore → "
       f"**{check('spring seats', all(WASHER[sz][0] >= TS.De + 1.0 for sz in WASHER), ref='system CAD load paths')}**.")
    pr(f"- The stage-1 spring and washer (Ø{WASHER['M3'][0]:.0f}, working {t1['Lw']:.1f} mm) run above the stage-2 "
       f"nut boss: {sp_hi:.1f} mm → "
       f"**{check('stage-1 spring over boss', value=sp_hi, limit=1.0, op='>=', unit='mm')}**. Working lengths from "
       f"j2_v4: stage 2 {t2['Lw']:.1f} mm, stage 1 {t1['Lw']:.1f} mm.")
    # jack-screw lengths from the geometry (review m2pre L6, E29): least engagement at the longest spring + slide away
    # from the head; deepest tip at the shortest spring + slide toward the head (fork range from j1_v4.fork_range)
    scr = {}
    for nm, t_, x_wall, boss, size, nxt, nxt_name in (
            ("st2", t2, X_TAIL, g["j2_boss"], "M4", g["st1wall_x"][0], "stage-1 wall"),
            ("st1", t1, g["st1wall_x"][0], g["j1_boss"], "M3", None,
             "free space behind the M2 bracket boss (CAD check)")):
        lo_, hi_ = j1_v4.fork_range(t_)
        Lw_max, Lw_min = t_["Lw"] + hi_ * j1_v4.FORK_STEP, t_["Lw"] + lo_ * j1_v4.FORK_STEP
        w_t = WASHER[size][1]
        x_n_far = (boss[0] + boss[1]) / 2 + NUT[size][1] / 2
        need = (x_n_far + OP_SLIDE[nm] + NUT_PAST) - (x_wall - Lw_max - w_t)
        L_ = min(l for l in STD_L if l >= need)
        tip = x_wall - Lw_min - w_t + L_ + OP_SLIDE[nm]               # in the slide's frame, deepest
        past = tip - boss[1]
        pocket = max(0.0, tip + TIP_CLEAR - nxt) if nxt is not None else 0.0
        scr[nm] = dict(L=L_, need=need, tip=tip, past=past, pocket=pocket, size=size, nxt_name=nxt_name)
        L.value(f"jack_{nm}_L", L_, "mm")
    pk = scr["st2"]["pocket"]
    wall_left = (g["st1wall_x"][1] - g["st1wall_x"][0]) - pk
    v_tips = check('jack screw tips', value=wall_left, limit=1.5, op='>=', unit='mm', ref='L6/E29')
    pr("- **Jack-screw lengths from the geometry (review m2pre L6, E29):** " + "; ".join(
        f"{v['size']} × **{v['L']}** ({nm}: needs ≥ {v['need']:.1f} for {NUT_PAST:.0f} mm past the nut at the "
        f"longest spring and the slide {OP_SLIDE[nm]:.1f} mm away; at the shortest spring the tip runs "
        f"{v['past']:.1f} mm past its boss into the {v['nxt_name']})"
        for nm, v in scr.items()) + f". Stage 2: a Ø5 tip pocket {pk:.1f} mm deep in the stage-1 wall (CAD), "
                                    f"leaving {wall_left:.1f} mm of wall → **{v_tips}**. The module-2 CAD checks "
                                    f"the deepest tip (shortest spring, slide toward the head) against the real "
                                    f"parts (check [9] 'jack screw tip clearance', review m2fix X1).")
    # spar cut list (review m2pre L10): from the CAD geometry, both L1 and L2 spars from 1 m bars
    sock = 30.0
    L1_sp = (L1 - 45 + sock - 0.5) - X_TAIL
    pr(f"- **L1 spar cut length (review m2pre L10):** tail wall to the J2 floor-block socket bottom − 0.5: "
       f"**{L1_sp:.1f} mm** × 2 (one 1 m bar: 2 × {L1_sp:.1f} + 2 × {SPAR_KERF:.0f} kerf = "
       f"{2 * L1_sp + 2 * SPAR_KERF:.0f} mm → "
       f"**{check('L1 spars from one 1 m bar', value=2 * L1_sp + 2 * SPAR_KERF, limit=1000.0, unit='mm',
                  ref='L10')}**); "
       f"{params.MASS[params.L1_SPAR['mass']] * L1_sp:.0f} g each (Al {params.L1_SPAR['d']:.0f} × "
       f"{params.L1_SPAR['t']}). The L2 spars come from the second bar (module 3 cut list).")
    L.value("l1_spar_L", L1_sp, "mm")
    pr(f"- **Intermediate bearings (review m2pre L11/L25, the D58 rule):** (a) bench: the 30T/72T pair is glued on "
       f"the Ø8 g6 × {AXLE[1]:.0f} shaft, and the **lower 608's inner ring is glued** on the shaft's lower end "
       f"(shaft end flush with the ring, squeeze-out visible and wiped at the end face); the **upper 608's outer "
       f"ring is glued** into the separate **bridge** (squeeze-out visible on the bench). Cure. (b) On the sled: "
       f"the lower 608's **outer ring is not glued**: it sits in a sand-to-fit seat in the sled boss (sanded until "
       f"it slides in without rock; stationary outer ring with a point load from the belts, so a slide fit is the "
       f"correct fit, as the J1 upper ring) on its seat floor; the shaft hangs on it. Both belts looped on the "
       f"pulley pair, shaft + lower 608 dropped into the boss; the bridge lowered over the shaft top, the upper "
       f"inner ring **slides** on the shaft ({FLOAT:.1f} mm axial float to the flat 72T top face, which also limits "
       f"how far the lower 608 can lift); the 2 M3 bridge screws (inserts in the legs, clearance holes in the "
       f"bridge) are tightened while the shaft turns, so the shaft aligns the bridge. No glue is applied on the "
       f"robot here and none passes a bearing. The separate bridge also opens the belt replacement path (L21).")
    # carriage screw access (review m2pre L7/L24): MGN9C holes B x C around the carriage centre
    hx, hy = MG.C / 2, MG.B / 2
    head_r = 2.75                                                 # ISO 4762 M3 head
    d_boss = min(math.hypot(X_CAR + sx * hx - g["X_I2"],
                            sy * hy) for sx in (-1, 1) for sy in (-1, 1)) - head_r - g["boss_r"]
    pr(f"- **Carriage screws (review m2pre L7/L24):** MGN9C holes {MG.B:.0f} × {MG.C:.0f} (M3 × {MG.car_thread:.0f} "
       f"deep, `params`). Sled carriage at x {X_CAR:.1f}: the nearest screw head clears the lower 608 boss by "
       f"{d_boss:.1f} mm → "
       f"**{check('sled carriage screws clear the boss', value=d_boss, limit=1.0, op='>=', unit='mm', ref='L7')}**. "
       f"The **M2 bracket is two parts**: a base plate screwed onto the M2 carriage first (its 4 screws open from "
       f"above), then the upper bracket (face plate, legs, motor) screwed onto the base plate with 2 M3 from above "
       f"outside the motor footprint; a clamped static joint (friction of 2 M3 ≫ the {R_st1:.0f} N stage-1 pull), "
       f"not a torque path of a joint. Key access to every screw is a CAD check.")
    for k, v in (("R_lo608", abs(R_lo)), ("R_up608", abs(R_up)), ("pitch", pitch), ("st2_Lw", t2["Lw"]),
                 ("st1_Lw", t1["Lw"])):
        L.value(k, v, "N" if k.startswith("R_") else "mm")
    pr(f"\n## Verdict\n\n**{L.verdict()}**\n")
    pr("## Assumptions\n")
    pr("- Belt resultants as 2 T0 cos α + the pull at the planner cap (both strands toward the same pulley), forces "
       "from j2_v4 sec. 4 (`j1_v4.tensioner`). 608 data from params; DIN 562 nut sizes M3 5.5 × 1.8, M4 7 × 2.2.")
    pr("- The stage-2 belt (900 × 10) goes onto the 100T before the J2 rotor is glued (S2-18, see D57); stage 1 is "
       "fitted before the M2 face plate is screwed down (20T under the plate).")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    return L.write(os.path.splitext(OUT)[0] + ".json")


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
