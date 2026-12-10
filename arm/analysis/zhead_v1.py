"""Module 4 v1 — the Z head at part level (system backlog V2, D46).

NEMA 17 pancake (20 mm) on top of the head, 20T pulley -> open GT2-6 belt -> clamp on the slider -> 20T idler at the
bottom. MGN7H carriage on an MGN7 rail on the head plate; a printed cage under the slider holds a bought spring plunger
(M10 x 1 body, 10 mm stroke) with the cup; a fin on the plunger top and a slotted opto are the touch-down sensor (D62).
Frame: L2 frame (x along L2 from the J2 axis, y across, Z above the table, as j2_v4). Every height derived in GEO.
Writes results/zhead_v1.md and .json (ledger).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hardware", "lib"))
import params  # noqa: E402
import verify  # noqa: E402
import j2_v4  # noqa: E402
import cycle_v11  # noqa: E402

OUT = os.path.join(HERE, "results", "zhead_v1.md")
A = params.ARM
RAIL = params.MGN7H
G = 9.81

# ------------------------------------------------------------------ inputs
PULLEY_T = 20                    # the reference 20T GT2 pulley and 20T idler (D46)
BELT_W = 6.0                     # GT2-6 open belt
PLATE_T = 8.0                    # head plate thickness (printed)
BLOCK_GAP = 2.0                  # motor <-> head block (spar clamp) clearance, rotating nothing: static
BELT_OFF = 2.0                   # belt edge off the plate face: pulley flange 1 mm + 0.5 mm gap to the plate (S2-2)
# belt plane / motor shaft y: the motor's inner M3 heads clear the carriage sweep (S2-1); on -y so the wider plate faces
# away from L1 when J2 folds (J2 self-collision sweep)
BELT_Y = -28.0
PULLEY = params.ZPULLEY
IDLER = params.ZIDLER
SHAFT = params.PANCAKE_SHAFT
# belt clamp <-> pulley / idler FLANGE at the stroke ends (S2-2: from the flange, not the pitch)
FLANGE_GAP = 2.0
# plate web under the motor: the motor face sits in a pocket in the plate back (shaft reach)
WEB_T = 3.0
HOLE_SQ = 31.0                   # NEMA 17 M3 hole square
M3_HEAD_R = 2.75                 # DIN 912 M3 head Ø5.5
EDGE_MIN = 2.5                   # material from an M3 clearance hole (Ø3.4) to the plate edge
IDLER_TRAVEL = 4.0               # idler slot travel either way (tensioner, S2-3)
CUT_TOL = 2.0                    # mm: belt cut by the builder with a ruler and scissors
IDLER_BLOCK = 12.0               # idler sled + pull-screw ledge below the idler's lowest position
LEDGE = 4.0                      # printed ledges under the bumper pads (S2-4)
CLAMP = (14.0, 34.0)             # belt clamp on the slider, Z above the carriage bottom (both open ends, 1 mm apart)
# teeth per belt end under the clamp plate (common GT2 clamp practice ≥ 4-5; assumption, C6)
CLAMP_TEETH_MIN = 4
SLIDER_H = 40.0                  # slider height
MOTOR = dict(w=42.3, l=20.0, m=0.140)    # 17HS08-1004S pancake (cycle_v11 MOTORS)
SOCKET = 25.0                    # L2 spar sockets in the head block (Al 16 x 1)
BUMPER = 3.0                     # rubber bumper under the carriage at the bottom of the stroke (power-off drop)
# cup stack (D62): the spring plunger hangs in a printed cage under the slider (no Al quill: the bought stack fills the
# cup drop); its upper nut is screwed flush to the thread end, the cage floor sits between the two nuts
BUF, FIT, CUP, OPTO = params.ZBUFFER, params.ZFITTING, params.ZCUP, params.ZOPTO
CAGE_FLOOR = 5.0                 # cage floor between the plunger's two nuts
# flag collar floor between the plunger top and the fitting hex (the fitting's O-ring seals on it)
COLLAR_T = 1.0
# plunger travel before the fin enters the opto beam (bellows already seated); 4.0 leaves room for a nut / rod
# protrusion up to ≈ 4 mm taller than assumed (review m34 R1)
TRIGGER = 4.0
FIN_T = 2.0                      # fin thickness; it runs in a slot of the front plate (anti-rotation, 0.3 mm a side)
FIN_SLOT = FIN_T + 0.6
CAGE_WALL = 2.5
# the cage is a U-channel open to the front (+x): the plunger with both nuts slides in from the front; the side walls
# hold the upper nut's flats (it cannot turn while the lower nut is tightened from below). A front plate, screwed on
# last, closes the U, carries the fin's guide slot and the opto outside it (fork open toward the axis, fin pointing +x).
CAGE_IN = BUF.nut_af + 0.6                       # inner width (y), centred on the axis
# axis to the back wall: the nut's corners point back (across corners / 2)
CAGE_BACK = BUF.nut_af / math.sqrt(3) + 0.3
FRONT_T = 2.5                                    # front plate
OPTO_GAP = 0.5                   # fork arm tips off the front plate
# fin tip radius from the plunger axis (design value; the checks place it against the beam)
FIN_R = 15.3
HOSE_HOLE = FIT.tube_od + 1.0    # hose hole through the slider (the hose slides 10 mm in it)
# fitting top at full stroke below the slider: the hose bends into the hole without kinking
TOP_GAP_MIN = 10.0
M_PARTS = dict(carriage=RAIL.m, slider_cage=0.025, buffer=BUF.m, fitting=FIT.m, cup=CUP.m, opto=OPTO.m, collar=0.001,
               clamp=0.003, hose_share=0.005)
STONE_TOP = 65.0 + 9.0           # the reference 65 mm board + a stone (D44); trays 60 + 9 are lower
HEAD_CLEAR = 15.0                # lowest fixed head part above a stone top (the head passes over stones)
PUSH = 20.0                      # N misuse: pushed down at the cup
# head block half width (y), spars at ±ARM["spar2_y"]; the plate widens to +y for the motor
PLATE_HALF_W = 32.0
SLACK_MIN_Z = 3.0                # N: slack side of the Z belt at the low end of the pluck setting


def geo():
    g = {}
    pd = PULLEY_T * 2.0 / math.pi
    g["pd"] = pd
    g["plate_face_x"] = A["rail_x"] - RAIL.rail_h              # rail sits on the plate face, the carriage runs on it
    g["carriage_top_x"] = g["plate_face_x"] + RAIL.H           # slider mounts on the block top
    g["plate_x"] = (g["plate_face_x"] - PLATE_T, g["plate_face_x"])
    g["plate_y"] = (min(-PLATE_HALF_W, BELT_Y - MOTOR["w"] / 2 - 2.0), max(PLATE_HALF_W, BELT_Y + MOTOR["w"] / 2 + 2.0))
    sp = j2_v4.GEO["spar2"]
    g["spar_z"] = sp
    g["block_z"] = (sp[0] - 4.0, sp[1] + 4.0)                  # head block clamps both L2 spars
    g["block_x"] = (g["plate_x"][0] - SOCKET, g["plate_x"][1])
    g["C0"] = (A["rail_z0"] + BUMPER, A["rail_z0"] + BUMPER + A["stroke"])   # carriage bottom over the stroke
    g["clamp_z"] = (g["C0"][0] + CLAMP[0], g["C0"][1] + CLAMP[1])            # lowest clamp bottom, highest clamp top
    g["pulley_z"] = g["clamp_z"][1] + PULLEY.flange_od / 2 + FLANGE_GAP
    # slot middle; top of slot keeps the gap
    g["idler_z"] = g["clamp_z"][0] - IDLER.flange_od / 2 - FLANGE_GAP - IDLER_TRAVEL
    g["idler_slot"] = (g["idler_z"] - IDLER_TRAVEL, g["idler_z"] + IDLER_TRAVEL)
    g["motor_face_x"] = g["plate_face_x"] - WEB_T
    g["motor_z"] = (g["pulley_z"] - MOTOR["w"] / 2, g["pulley_z"] + MOTOR["w"] / 2)
    g["motor_x"] = (g["motor_face_x"] - MOTOR["l"], g["motor_face_x"])
    g["plate_z"] = (g["idler_slot"][0] - IDLER_BLOCK, g["motor_z"][1] + 2.0)
    g["rail_z"] = (A["rail_z0"], A["rail_z0"] + A["rail_L"])
    g["belt_x"] = (g["plate_face_x"] + BELT_OFF, g["plate_face_x"] + BELT_OFF + BELT_W)
    # flange | teeth | flange | hub (hub outboard)
    g["pulley_x"] = (g["belt_x"][0] - 1.5, g["belt_x"][0] - 1.5 + PULLEY.L)
    g["idler_x"] = (g["belt_x"][0] - (IDLER.L - BELT_W) / 2, g["belt_x"][1] + (IDLER.L - BELT_W) / 2)
    g["strand_y"] = (BELT_Y - pd / 2, BELT_Y + pd / 2)
    # the strand next to the carriage carries the slider clamp
    g["inner_strand_y"] = min(g["strand_y"], key=abs)
    # closed path through the clamp, ends 1 mm apart
    g["belt_len"] = 2 * (g["pulley_z"] - g["idler_z"]) + math.pi * pd - 1.0
    g["holes"] = [(BELT_Y + sy * HOLE_SQ / 2, g["pulley_z"] + sz * HOLE_SQ / 2) for sy in (-1, 1) for sz in (-1, 1)]
    g["bumper_y"] = (RAIL.rail_w / 2 + 0.5, RAIL.W / 2)        # two pads beside the rail, under the carriage end face
    g["tip"] = (g["C0"][0] - A["cup_drop"], g["C0"][1] - A["cup_drop"])
    # cup stack, Z relative to the carriage bottom C0 (D62)
    d = -A["cup_drop"]                                         # cup tip
    st = dict(tip=d, plunger_bot=d + CUP.L)
    st["plunger_top"] = st["plunger_bot"] + BUF.L              # at rest
    st["thread_top"] = st["plunger_top"] - BUF.rest_top
    st["thread_bot"] = st["thread_top"] - BUF.thread_L
    st["floor"] = (st["thread_top"] - BUF.nut_h - CAGE_FLOOR, st["thread_top"] - BUF.nut_h)
    st["lower_nut_bot"] = st["floor"][0] - BUF.nut_h
    st["collar"] = (st["plunger_top"], st["plunger_top"] + COLLAR_T)
    st["fit_top"] = st["collar"][1] + FIT.L - FIT.thread_L
    # the fin's top edge is level with the collar top (flat print face)
    st["beam"] = st["collar"][1] + TRIGGER
    # long enough to block over the full stroke
    st["fin"] = (st["beam"] - TRIGGER - (BUF.stroke + 1.0), st["beam"] - TRIGGER)
    st["cage_in"] = CAGE_IN
    st["cage_back"] = CAGE_BACK
    st["front_x"] = (CAGE_IN / 2, CAGE_IN / 2 + FRONT_T)                         # front plate, x from the axis
    # PCB face (fork side), arms point to -x
    st["opto_pcb_x"] = CAGE_IN / 2 + FRONT_T + OPTO_GAP + OPTO.arm_h
    st["fin_x"] = FIN_R
    g["stack"] = st
    return g


GEO = geo()


def m_parts_total():
    return sum(M_PARTS.values())


def main():
    out = []
    pr = out.append
    L = verify.Ledger("zhead_v1")
    check = L.check
    g = GEO
    pr("# Module 4 v1 — Z head at part level (D46, system backlog V2)\n")
    pr("Generated by `analysis/zhead_v1.py`. L2 frame (x from the J2 axis along L2), Z above the table. CAD: "
       "`hardware/system/build_system.py` reads `GEO`.\n")
    pr("## Layout\n")
    pr("| Item | Value |")
    pr("|---|---|")
    for k, v in g.items():
        if isinstance(v, dict):
            continue
        if isinstance(v, list):
            txt = "; ".join(", ".join(f"{x:.1f}" for x in t) for t in v)
        else:
            txt = ", ".join(f"{x:.1f}" for x in v) if isinstance(v, tuple) else f"{v:.1f}"
        pr(f"| {k} | {txt} |")

    pr("\n## Checks\n")
    on_rail = g["rail_z"][1] - (g["C0"][1] + RAIL.L)
    pr(f"- Carriage ({RAIL.L} mm) stays on the {A['rail_L']:.0f} mm rail over the stroke (bumper {BUMPER} mm at the "
       f"bottom): {on_rail:.1f} mm to spare at the top → "
       f"**{check('carriage on rail', value=on_rail, limit=0.0, op='>=', unit='mm')}**.")
    t_motor = g["motor_z"][0] - g["block_z"][1]
    pr(f"- Pulley at Z {g['pulley_z']:.1f} (clamp top {g['clamp_z'][1]:.0f} + flange r {PULLEY.flange_od / 2:.0f} + "
       f"{FLANGE_GAP}); the pancake sits in a pocket in the plate back above the L2 spar block: {t_motor:.1f} mm → "
       f"**{check('motor over the spar block', value=t_motor, limit=BLOCK_GAP, op='>=', unit='mm')}**.")
    c_belt = abs(BELT_Y) - IDLER.flange_od / 2 - RAIL.W / 2
    pr(f"- Belt strands at y {g['strand_y'][0]:.1f} / {g['strand_y'][1]:.1f}: the idler / pulley flange "
       f"(Ø{IDLER.flange_od:.0f}) is {c_belt:.1f} mm beside the carriage → "
       f"**{check('belt beside carriage', value=c_belt, limit=1.5, op='>=', unit='mm')}**.")
    # motor mount (S2-1): every M3 hole in plate material, every head clear of the rail and of the carriage / slider
    # sweep
    y_lo, y_hi = g["plate_y"]
    edge = min(min(y - 1.7 - y_lo, y_hi - y - 1.7, z - 1.7 - g["plate_z"][0], g["plate_z"][1] - z - 1.7) for y,
               z in g["holes"])
    sweep_top = g["C0"][1] + SLIDER_H
    def head_clear(y, z):
        c_rail = abs(y) - M3_HEAD_R - RAIL.rail_w / 2 if z - M3_HEAD_R < g["rail_z"][1] else 99.0
        c_car = abs(y) - M3_HEAD_R - RAIL.W / 2 if z - M3_HEAD_R < sweep_top else 99.0
        c_str = abs(y - g["inner_strand_y"]) - M3_HEAD_R - 0.6 if g["idler_z"] < z < g["pulley_z"] else 99.0
        return min(c_rail, c_car, c_str)
    hc = min(head_clear(y, z) for y, z in g["holes"])
    pr(f"- Motor mount: 4 × M3 at y {', '.join(f'{y:.1f}' for y in sorted({h[0] for h in g['holes']}))} / z "
       f"{', '.join(f'{z:.1f}' for z in sorted({h[1] for h in g['holes']}))}, plate y {y_lo:.0f}…{y_hi:.1f}: hole "
       f"edge {edge:.1f} mm → "
       f"**{check('motor holes in plate', value=edge, limit=EDGE_MIN, op='>=', unit='mm', ref='S2-1, E15')}**; "
       f"heads (Ø{2 * M3_HEAD_R}) vs rail, carriage / slider sweep and the inner strand {hc:.1f} mm → "
       f"**{check('motor heads clear', value=hc, limit=1.0, op='>=', unit='mm', ref='S2-1, E14')}**.")
    reach = g["pulley_x"][1] - 1.0 - g["motor_face_x"]
    pr(f"- Pulley hub outboard (set screws reachable from the front, S2-2): the shaft must reach {reach:.1f} mm "
       f"from the motor face (web {WEB_T} mm) vs {SHAFT.L:.0f} mm → "
       f"**{check('shaft reach', value=reach, limit=SHAFT.L, op='<=', unit='mm', ref='S2-2; user to measure')}**.")
    F = m_parts_total() * (G + cycle_v11.Z["a"])
    T0 = (F / 2 + SLACK_MIN_Z) / (1 - cycle_v11.SET_TOL)
    tight = T0 * (1 + cycle_v11.SET_TOL) + F / 2
    allow = cycle_v11.belt_allow(BELT_W)
    span = g["pulley_z"] - g["idler_z"]
    mu = params.MASS["belt6_per_m"] * BELT_W / 6
    f = 1 / (2 * span / 1000) * math.sqrt(T0 / mu)
    pr(f"- Belt tension (S2-3): the idler bolt runs in a {2 * IDLER_TRAVEL:.0f} mm slot; an M3 pull screw from the "
       f"ledge under the plate (head below, L-key from the side) holds the idler sled against the belt, whose pull "
       f"keeps the screw loaded (no clearance in the force path). T0 {T0:.1f} N (slack ≥ {SLACK_MIN_Z} N at "
       f"−{cycle_v11.SET_TOL:.0%}), tight side {tight:.1f} N vs {allow:.0f} N allowable → "
       f"**{check('z belt tension', value=tight, limit=allow, unit='N', ref='C2')}**; pluck the {span:.0f} mm outer "
       f"strand at **{f:.0f} Hz**.")
    teeth = ((CLAMP[1] - CLAMP[0]) - 1.0) / 2 / 2.0
    pr(f"- Belt clamp {CLAMP[1] - CLAMP[0]:.0f} mm on the slider: both open ends meet in it, {teeth:.2f} teeth per "
       f"end under the "
       f"plate → **{check('z belt clamp teeth', value=teeth, limit=CLAMP_TEETH_MIN, op='>=', unit='teeth',
                          ref='C6: practice, assumption')}** "
       f"(tight side {tight:.1f} N).")
    need_t = CUT_TOL / 2 + 1.0
    pr(f"- Cut length {g['belt_len']:.0f} mm (closed path through the slider clamp, ends 1 mm apart); a "
       f"±{CUT_TOL / 2:.0f} mm cut moves the idler ±{CUT_TOL / 4:.1f} mm; slot ±{IDLER_TRAVEL} vs ≥ {need_t:.1f} → "
       f"**{check('idler travel', value=IDLER_TRAVEL, limit=need_t, op='>=', unit='mm')}**.")
    low = g["plate_z"][0] - STONE_TOP
    pr(f"- Lowest fixed head part (plate under the idler) Z {g['plate_z'][0]:.1f}: {low:.1f} mm above a stone on "
       f"the 65 mm board → **{check('head over stones', value=low, limit=HEAD_CLEAR, op='>=', unit='mm',
                                    ref='D44')}**.")
    reach = (g["tip"][0] <= 60.0 + 9.0 - 3.0) and (g["tip"][1] >= STONE_TOP + 15.0)
    pr(f"- Cup tip {g['tip'][0]:.0f}…{g['tip'][1]:.0f}: reaches a tray stone ({60 + 9:.0f}) with 3 mm buffer travel "
       f"and lifts 15 mm over a board stone ({STONE_TOP:.0f}) → **{check('cup reach', reach)}**.")
    m_z = m_parts_total()
    a_z = cycle_v11.Z["a"]
    T = m_z * (G + a_z) * g["pd"] / 2 / 1000
    mot = cycle_v11.MOTORS["NEMA17-20 pancake"]
    pr(f"- Moving Z mass {m_z * 1000:.0f} g; at {a_z:.0f} m/s² up the belt pulls {m_z * (G + a_z):.1f} N → "
       f"{T * 1000:.1f} mN·m on the pulley vs {mot['T_h'] * 1000:.0f} mN·m holding (the speed–torque margin is in "
       f"cycle_v11) → "
       f"**{check('z torque', value=T * 1.5, limit=mot['T_h'] * 0.5, unit='N*m',
                  ref='D46, SF 1.5 vs half holding')}**.")
    E_drop = m_z * G * A["stroke"] / 1000
    pr(f"- Power off: no detent figure is published for the 17HS08, so the slider is assumed to fall: {E_drop:.2f} "
       f"J onto two {BUMPER:.0f} mm rubber pads beside the rail, glued on printed ledges ({LEDGE:.0f} mm) of the "
       f"head frame (S2-4; the CAD checks the carriage end face on the pads). Harmless; the firmware first moves "
       f"the cup off the base footprint (D57), then parks Z low before power-down. Keep the carriage's plastic "
       f"retainer on until it slides onto the rail.")
    e = A["cup_axis_x"] - (g["plate_face_x"] - PLATE_T / 2)      # lever to the plate mid-plane (S2-17)
    w = 2 * PLATE_HALF_W
    sig = PUSH * e / (w * PLATE_T ** 2 / 6)
    pr(f"- {PUSH:.0f} N pushed on the cup, {e:.0f} mm in front of the plate mid-plane: plate bending {sig:.2f} MPa "
       f"→ **{check('plate bending', value=sig, limit=5.0, unit='MPa', ref='B1')}**.")
    pr(f"- Open belt cut from the reference 5 m GT2-6 roll; a 100 mm service loop of hose and the opto cable hangs "
       f"from the head block.")
    # ---- cup stack (D62): bought plunger in a printed cage, fin + slotted opto as the touch-down sensor
    st = g["stack"]
    pr("\n### Cup stack (D62)\n")
    pr(f"Heights from the carriage bottom (C0): cup tip {st['tip']:.0f}, plunger "
       f"{st['plunger_bot']:.0f}…{st['plunger_top']:.0f} (at rest), body thread "
       f"{st['thread_bot']:.0f}…{st['thread_top']:.0f} (upper nut flush with its end), cage floor "
       f"{st['floor'][0]:.0f}…{st['floor'][1]:.0f}, fitting top {st['fit_top']:.0f}, opto beam {st['beam']:.0f}.")
    lo_nut = st["lower_nut_bot"] - st["thread_bot"]
    pr(f"- Both nuts on the body thread: the lower nut ends {lo_nut:.1f} mm above the thread start → "
       f"**{check('plunger nuts on thread', value=lo_nut, limit=2.0, op='>=', unit='mm', ref='D62')}**.")
    eng = FIT.thread_L - COLLAR_T
    pr(f"- Fitting thread through the {COLLAR_T:.1f} mm collar floor: {eng:.1f} mm of M5 × 0.8 engaged = "
       f"{eng / 0.8:.1f} threads → "
       f"**{check('fitting thread engaged', value=eng / 0.8, limit=3.0, op='>=', unit='threads', ref='D62')}** (a "
       f"vacuum fitting, hand-tight: no load but the hose).")
    top_gap = -(st["fit_top"] + BUF.stroke)
    pr(f"- At full stroke the fitting top is {top_gap:.0f} mm under the slider, where the hose enters its "
       f"Ø{HOSE_HOLE:.0f} hole → "
       f"**{check('hose bend room', value=top_gap, limit=TOP_GAP_MIN, op='>=', unit='mm', ref='D62')}**.")
    stop_z = (cycle_v11.Z["v"] ** 2 / (2 * cycle_v11.Z["a"]) + cycle_v11.Z["v"] * j2_v4.LATENCY) * 1000
    over = BUF.stroke - TRIGGER - stop_z
    pr(f"- Touch-down: the fin enters the beam after {TRIGGER:.0f} mm of plunger travel; at full Z speed "
       f"({cycle_v11.Z['v'] * 1000:.0f} mm/s, {cycle_v11.Z['a']:.0f} m/s², {j2_v4.LATENCY * 1000:.0f} ms latency) Z "
       f"stops in {stop_z:.1f} mm; {over:.1f} mm of the {BUF.stroke:.0f} mm stroke is left → "
       f"**{check('plunger over-travel after trigger', value=over, limit=2.0, op='>=', unit='mm',
                  ref='D44, j2_v4 z stop')}**. "
       f"The fin is {st['fin'][1] - st['fin'][0]:.0f} mm tall, so the beam stays blocked to the end of the stroke.")
    tips_x = st["opto_pcb_x"] - OPTO.arm_h                                            # fork arm tips (from the axis)
    reach_f = st["fin_x"] - tips_x                                                     # fin length inside the fork
    past = reach_f - (OPTO.arm_h - OPTO.beam)
    pr(f"- Opto: PCB on the front plate (fork face {st['opto_pcb_x']:.1f} mm in front of the axis), the fork open "
       f"toward the axis; the fin leaves the cage through the plate's guide slot and reaches {reach_f:.1f} mm into "
       f"the {OPTO.slot:.0f} mm fork slot ({(OPTO.slot - FIN_T) / 2:.1f} mm a side), {past:.1f} mm past the beam → "
       f"**{check('fin through the beam', value=past, limit=1.5, op='>=', unit='mm', ref='D62')}**; it stops "
       f"{OPTO.beam - past:.1f} mm short of the fork bottom → "
       f"**{check('fin clear of the fork bottom', value=OPTO.beam - past, limit=1.0, op='>=', unit='mm',
                  ref='D62')}**.")
    # misuse: 20 N sideways at the cup tip (a hand), bending the U-channel at the cage root, both directions
    t_, w_, b_ = CAGE_WALL, CAGE_IN, CAGE_BACK
    # (x0, x1, y0, y1): back wall, two sides
    rects = ([(-b_ - t_, -b_, -w_ / 2 - t_, w_ / 2 + t_)]
             + [(-b_, w_ / 2, y0_, y0_ + t_) for y0_ in (-w_ / 2 - t_, w_ / 2)])
    A_ = sum((x1 - x0) * (y1 - y0) for x0, x1, y0, y1 in rects)
    xc = sum((x1 - x0) * (y1 - y0) * (x0 + x1) / 2 for x0, x1, y0, y1 in rects) / A_
    Iy = sum((y1 - y0) * (x1 - x0) ** 3 / 12 + (x1 - x0) * (y1 - y0) * ((x0 + x1) / 2 - xc) ** 2 for x0, x1, y0,
             y1 in rects)
    Ix = sum((x1 - x0) * (y1 - y0) ** 3 / 12 + (x1 - x0) * (y1 - y0) * ((y0 + y1) / 2) ** 2 for x0, x1, y0, y1 in rects)
    cx = max(abs(-b_ - t_ - xc), abs(w_ / 2 - xc))
    lever = -st["tip"]
    sig_c = max(PUSH * lever * cx / Iy, PUSH * lever * (w_ / 2 + t_) / Ix)
    pr(f"- {PUSH:.0f} N sideways at the cup (a hand), {lever:.0f} mm below the cage root; U-channel {w_:.1f} "
       f"inside, walls {t_:.1f}, front plate not counted (I {Iy:.0f} / {Ix:.0f} mm⁴): {sig_c:.1f} MPa → "
       f"**{check('cage root bending', value=sig_c, limit=20.0, unit='MPa', ref='PETG short-term, B1')}**.")
    for k, v in (("belt_len", g["belt_len"]), ("pulley_z", g["pulley_z"]), ("idler_z", g["idler_z"]),
                 ("plate_bottom", g["plate_z"][0]), ("m_z", m_z * 1000)):
        L.value(k, v, "g" if k == "m_z" else "mm")
    pr(f"\n## Verdict\n\n**{L.verdict()}**\n")
    pr("## Assumptions\n")
    pr(f"- Cup stack: {BUF.source}; {FIT.source}; {CUP.source}; {OPTO.source}. The plunger's spring preload (a few "
       f"N) is the touch-down force; the bellows seats first.")
    pr(f"- MGN7: {RAIL.source}. Moving masses: {', '.join(f'{k} {v * 1000:.0f} g' for k, v in M_PARTS.items())} "
       f"(estimates).")
    pr("- Pancake 17HS08-1004S data as cycle_v11; detent torque not published, so no holding is assumed without power.")
    pr(f"- Pulley: {PULLEY.source}. Idler: {IDLER.source}. Shaft: {SHAFT.source}.")
    pr(f"- Stroke {A['stroke']:.0f} mm kept (S2-14): targets need about 66…89 mm of tip height; the rest is reserve "
       f"for board clearing (deferred). A lost step cannot drive the cup into the board unnoticed: the opto trips "
       f"within the 3 mm buffer travel and the stop distance is checked in j2_v4 §6 (z stop).")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    return L.write(os.path.splitext(OUT)[0] + ".json")


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
