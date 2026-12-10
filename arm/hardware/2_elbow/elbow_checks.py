"""Module 2 checks on the document elbow_parts.build() made. run_checks(m) logs the report and returns the results:

  [1] validity and print size (diagonal allowed)  [2] static interference  [3] spar seating (bonded length)
  [4] J2 tube socket and stack (single source)  [5] belt over Q01  [6] overhangs  [7] Q01 over the J1 base
  [8] J2 rotor, cassette, bearing locators  [9] tail drive: float, gaps, travel sweeps, key paths, screw tips
  [10] J2 stops and sweep  [12] J2 home switch and cam  [13] L1 cable path  [11] mass properties
  [15] hardware the CAD does not draw  [14] J2 bonding fixture and balance  [16] feeler forks

(The numbers are the historical ones; the report keeps this order.)
"""
import json
import math
import os
from types import SimpleNamespace

import FreeCAD as App
import Part
from FreeCAD import Vector as V

from elbow_parts import *  # noqa: F401,F403  (the inputs and positions the checks measure against)
from elbow_parts import hardware, l2_pose
from cadlib import box, cbox, cyl, overhang_scan, par_map, polar, print_mass, ring

ALLOWED = {("V_6807_lower", "Q03_J2_inner_sleeve"), ("V_6807_upper", "Q03_J2_inner_sleeve"),   # rib tips on the ring bore
           ("V_MGN9_rail_L1", "V_MGN9C_carriage_sled"), ("V_MGN9_rail_M2", "V_MGN9C_carriage_M2")}   # box carriages wrap their rails
RIB_SEATS = {("V_6807_lower", "Q05_J2_rotor_100T_L2_root"), ("V_608_upper", "Q10_J2_bridge")}
M = P.MASS
RHO_AL, RHO_ST = 2.70e-6, M["rho_steel"]
BAL_MARGIN = 5.0
XR = V(1, 0, 0)
CAM2_SRC = """
def fn(S, C, t2):
    s_ = S["rot"].copy()
    s_.rotate(V(C["L1"], 0, 0), V(0, 0, 1), t2 - C["show"])
    return bool(s_.BoundBox.intersect(S["lev"].BoundBox) and s_.common(S["lev"]).Volume > 0.01)
"""


def footprint(sh):
    """Smallest square side over rotations about Z (the part may lie at any angle on the bed)."""
    best = (1e9, 0.0)
    for a in range(0, 91, 3):
        s_ = sh.copy()
        s_.rotate(V(0, 0, 0), V(0, 0, 1), a)
        bb = s_.BoundBox
        best = min(best, (max(bb.XLength, bb.YLength), a))
    return best


def print_orient(m):
    """Part name -> (rotation into the print orientation or None, supported Z band or None, note)."""
    PRINTED = m.printed
    PRINT_ORIENT = {
        "Q01_L1_hub_tail": (None, None, "upright, hub and saddle underside on the bed; the jig-pad recess bridges core to rim; spar bores as teardrops"),
        "Q02_J2_floor_block": (None, None, "upright, underside on the bed; spar sockets as teardrops, bundle hole vertical"),
        "Q03_J2_inner_sleeve": (None, None, "upright, lower band down (the undercut is a 45 deg-free 1.5 mm step: a short bridge)"),
        "Q04_J2_spacer_ring": (None, None, "upright"),
        "Q05_J2_rotor_100T_L2_root": ((XR, 180.0), None, "INVERTED: rotor top, top flange and root top on the bed; lower 100T flange coned 45 deg, "
                                      "sockets teardrop apex down (= up in print), no internal shoulders"),
        "Q06_J2_pusher": ((XR, 180.0), None, "inverted: pocket side on the bed, foot up; nut slots bridge 5.9 mm"),
        "Q07_J2_cap": ((XR, 180.0), None, "inverted: roof on the bed; flange top coned 45 deg; head counterbores bridge"),
        "Q08_J2_collar": ((XR, 180.0), None, "inverted: cap face on the bed"),
        "Q09_J2_sled": (None, None, "upright, plate on the bed; nut slots from the top; horizontal screw holes Ø3.4/Ø4.4"),
        "Q10_J2_bridge": ((XR, 180.0), None, "inverted: top on the bed, bearing bore open upward"),
        "Q11_J2_pulley_30T_72T": ((XR, 180.0), None, "INVERTED: flat 72T top on the bed; both lower flanges coned 45 deg"),
        "Q12_M2_base_plate": (None, None, "upright, flat underside on the bed"),
        "Q13_M2_upper_bracket": ((XR, 180.0), None, "inverted: motor face on the bed, legs up"),
        "Q14_J2_stop_post_hi": (None, (ST["finger_z0"] - 0.5, ST["finger_z0"] + 0.5), "upright, foot on the bed; SUPPORTS under the finger "
                                "only (14.5 mm cantilever over the belt strand, non-functional underside)"),
        "Q14_J2_stop_post_lo": (None, None, "upright, foot on the bed"),
        "Q15_J2_home_switch_bracket": (None, None, "upright, foot on the bed; switch holes vertical"),
        "Q16_L1_cable_duct": ((V(0, 1, 0), -SLOPE_DEG), None, "floor on the bed (turned by the slope), walls and wings up"),
        "Q17_L1_duct_lid": ((V(0, 1, 0), 180.0 - SLOPE_DEG), None, "top face on the bed, tongues up"),
        "Q18_L1_tie_block": (None, None, "upright"),
        "Q19_L1_hub_cover": ((XR, 180.0), None, "inverted: plate on the bed, tongue up"),
        "Q20_J2_lower_tie": (None, None, "upright, flange on the bed, stem and U-ring up"),
        "T02_J2_fixture_square_block": (None, None, "upright: bar face on the bed, pads = top layer (parallel by the Z axis)"),
        "T03_J2_fixture_V_block": ((V(0, 1, 0), 90.0), None, "on its side: C profile on the bed, foot face a wall, V faces at 40 deg"),
        "T01_J2_cassette_clip_0": (None, None, "flat"), "T01_J2_cassette_clip_1": (None, None, "flat"), "T01_J2_cassette_clip_2": (None, None, "flat"),
    }
    PRINT_ORIENT.update({o.Name: (None, None, "flat: handle on the bed, tines up (tine height = gauge length)") for o in PRINTED
                         if o.Name.startswith("T04_")})
    return PRINT_ORIENT


def part_mass(n, sh):
    if n.startswith(("Q", "T")):
        return print_mass(sh)
    for pre, m_ in (("V_6807", M["6807"]), ("V_608", M["608"]), ("V_NEMA17", M["NEMA17"]), ("V_20T", M["pulley20T"]),
                    ("V_MGN9C", M["MGN9C"])):
        if n.startswith(pre):
            return m_
    if n.startswith("V_MGN9_rail"):
        return M["MGN9_rail_per_m"] * sh.BoundBox.XLength / 1000
    if n.startswith("V_belt_900"):
        return M["belt10_per_m"] * 0.900
    if n.startswith("V_belt_202"):
        return M["belt6_per_m"] * 0.202
    if n.startswith(("V_J2_tube", "V_L1_spar")):
        return RHO_AL * sh.Volume
    if n.startswith("V_bundle"):
        return 0.0                                                   # in UNMODELLED (cable_v11 per-metre masses)
    if n.startswith("V_J2_home_switch"):
        return M["switch"] if n.endswith("KW11") else 0.0
    if n.startswith("V_stop_pad"):
        return M["rho_rubber"] * sh.Volume
    return RHO_ST * sh.Volume                                        # shaft, screws, washers, springs


def izz_axis(sh, m):
    """Izz about the J1 axis (Z through the origin), kg*m^2, the part's mass spread like its solid."""
    sols = sh.Solids or [sh]
    v_ = sum(x.Volume for x in sols)
    if v_ <= 0:
        return 0.0, sh.BoundBox.Center
    i_ = 0.0
    cx = cy = cz = 0.0
    for x in sols:                                                    # parallel-axis sum over the solids (compounds)
        cm = x.CenterOfMass
        i_ += x.MatrixOfInertia.A33 + x.Volume * (cm.x ** 2 + cm.y ** 2)
        cx, cy, cz = cx + cm.x * x.Volume, cy + cm.y * x.Volume, cz + cm.z * x.Volume
    return i_ / v_ * m * 1e-6, V(cx / v_, cy / v_, cz / v_)


def _margin(x, y, pad_r, pad_a):
    pts = [polar(pad_r, a_) for a_ in pad_a]
    out = 1e9
    for q in range(3):
        (x0, y0), (x1, y1) = pts[q], pts[(q + 1) % 3]
        ex, ey = x1 - x0, y1 - y0
        out = min(out, (ex * (y - y0) - ey * (x - x0)) / math.hypot(ex, ey))   # > 0 inside (pads listed CCW)
    return out


def check_01_print_size(c):
    """[1] Validity and print size."""
    PRINTED, check, log = c.PRINTED, c.check, c.log
    log("[1] Validity and print size (A1 working area 240 x 240, height 240; a part may lie diagonally):")
    for o in PRINTED:
        s_ = o.Shape
        side, ang = footprint(s_)
        ok = s_.isValid() and len(s_.Solids) == 1 and side <= 240.0 and s_.BoundBox.ZLength <= 240.0
        g_ = s_.Volume / 1000 * 1.27 * 0.55
        check(f"{o.Name} printable", ok, f"solids {len(s_.Solids)}, valid {s_.isValid()}, footprint {side:.1f} mm at {ang} deg, "
              f"height {s_.BoundBox.ZLength:.1f}, ~{g_:.0f} g")


def check_02_interference(c):
    """[2] Static interference."""
    check, log, objs = c.check, c.log, c.objs
    log("[2] Static interference (intended glue gaps are clearances; only the bearings sit on their bands at zero interference):")
    # glue-rib seats: CAD rib tips drawn into the ring / pin by the coupon DELTA (they print clear, D66), capped at P.RIB_TIP_CAP
    names = [n for n in objs if not n.startswith(TOOLS_PRE)]              # fixtures: own checks [14] against the step-C [G2] parts
    worst = 0.0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in ALLOWED or (b, a) in ALLOWED:
                continue
            sa, sb = objs[a].Shape, objs[b].Shape
            if not sa.BoundBox.intersect(sb.BoundBox):
                continue
            v = sa.common(sb).Volume
            if ((a, b) in RIB_SEATS or (b, a) in RIB_SEATS) and v <= P.RIB_TIP_CAP:
                continue
            if v > 0.01:
                check(f"{a} x {b}", False, f"interference {v:.2f} mm3")
            worst = max(worst, v)
    check("no interference", worst <= 0.01, f"largest overlap {worst:.3f} mm3 (limit 0.01)")


def check_03_spar_seating(c):
    """[3] Spar seating."""
    check, log, objs = c.check, c.log, c.objs
    log("[3] Spar seating (bonded length = host material in a 1.5 mm shell around the socket bore, per spar end):")
    BOND_MIN = 20.0
    r_b = P.cad(SP["fit"]) / 2 + 0.05
    for nm in ("L", "R"):
        sp_o = [o for n_, o in objs.items() if n_.startswith(f"V_L1_spar_{nm}")][0].Shape
        bb = sp_o.BoundBox
        yc, zc = (bb.YMin + bb.YMax) / 2, (bb.ZMin + bb.ZMax) / 2
        for host in ("Q01_L1_hub_tail", "Q02_J2_floor_block"):
            shell = xcyl(r_b + 1.5, bb.XMin, bb.XMax, yc, zc).cut(xcyl(r_b, bb.XMin - 1, bb.XMax + 1, yc, zc))
            bonded = objs[host].Shape.common(shell).Volume / (math.pi * ((r_b + 1.5) ** 2 - r_b ** 2))
            check(f"spar {nm} in {host.split('_')[0]}", bonded >= BOND_MIN, f"bonded length {bonded:.1f} mm (limit {BOND_MIN})")
    # wall around the spar bores in the hub
    wall_hub = R_HUB - (Y_SP + P.cad(SP["fit"]) / 2)
    check("hub wall outside the spar bores", wall_hub >= 2.0, f"{wall_hub:.2f} mm at x = 0 (limit 2.0)")


def check_04_tube_socket(c):
    """[4] J2 tube socket and stack."""
    check, log = c.check, c.log
    log("[4] J2 tube socket and stack (single source):")
    c_min = SK + P.PRINT["hole_bias"] - P.PRINT["hole_scatter"] - P.FIT["socket_25_gap"].mate
    sock_L = G2["floor_top"] - G2["tube"][0]
    check("socket length = j2_v4 IN socket_L", abs(sock_L - IN2["socket_L"]) < 1e-6, f"{sock_L:.1f} mm")
    check("tube tilt room in the socket", c_min / sock_L >= 0.018, f"{c_min:.2f} mm diametral at the largest tube over {sock_L:.0f} mm = "
          f"{c_min / sock_L * 1000:.0f} mrad (j2_v4 'fixture room' needs the frame error, ~18 mrad)")
    ledge = SK / 2 - (TUBE_ID / 2 - LEDGE + 2.0)
    check("tube end ledge", ledge >= 1.5 and (TUBE_ID / 2 - LEDGE + 2.0) < G1["tube_od"] / 2 - 0.5,
          f"ledge {ledge:.2f} mm radial under the tube wall (tube r {TUBE_ID / 2:.1f}-{G1['tube_od'] / 2:.1f}, hole r {TUBE_ID / 2 - LEDGE + 2.0:.1f})")
    sp_play = (SPACER_ID - BI_TIP) / 2
    check("spacer ring slides over the upper band", sp_play > 0.0, f"spacer ID {SPACER_ID} vs band rib tips {BI_TIP:.2f}: {sp_play:.2f} mm radial")
    check("sleeve bottom on the boss", abs(lo[0] - G2["boss"][1]) < 1e-6, f"sleeve/ring bottom Z {lo[0]:.1f} = boss top {G2['boss'][1]:.1f}")
    rel_v = math.pi * (35.0 - RELIEF) * RELIEF * RELIEF
    check("glue-relief undercut volume", rel_v >= 2 * math.pi * 35.0 * P.BRG["6807"].B * j2_v4.GLUE_FILM,
          f"{rel_v:.0f} mm3 per band vs 2 x {math.pi * 35.0 * P.BRG['6807'].B * j2_v4.GLUE_FILM:.0f} mm3 overfill (j2_v4 L22)")


def check_05_belt_over_hub(c):
    """[5] J2 stage-2 belt over Q01."""
    check, log, objs = c.check, c.log, c.objs
    log("[5] J2 stage-2 belt over Q01:")
    belt_bottom = G2["band"][0] + 0.5
    q01_top = objs["Q01_L1_hub_tail"].Shape.BoundBox.ZMax
    tail_top = GL["wall_z"][1]
    check("belt over the Q01 hub", belt_bottom - Q01_TOP >= 1.5, f"hub top {Q01_TOP:.1f}, belt bottom {belt_bottom:.1f}: {belt_bottom - Q01_TOP:.1f} mm")
    log(f"      (tail wall top Z {tail_top:.1f}: the belt ends at the intermediate, x {GL['X_I2']:.1f}, ahead of the wall at x {X_TAIL + WALL_T:.1f})")


def check_06_overhangs(c):
    """[6] Overhangs in the print orientation. Passes on: PRINT_ORIENT."""
    PRINTED, check, log, m = c.PRINTED, c.check, c.log, c.m
    OVH_MAX = P.PRINT["overhang_max"]
    OVH = dict(run=P.PRINT["overhang_run"], bridge_span=P.PRINT["bridge_span"])      # same rules as module 1 (params.PRINT)
    log(f"[6] Overhangs in the print orientation (largest unsupported down-facing face <= {OVH_MAX:.0f} mm2, bridges <= {OVH['bridge_span']:.0f} mm):")
    PRINT_ORIENT = print_orient(m)
    for o in PRINTED:
        rot_, sup_, note_ = PRINT_ORIENT[o.Name]
        sh_ = o.Shape.copy()
        sh_.translate(V(0, 0, -sh_.BoundBox.ZMin))
        big_, tot_, rows_ = overhang_scan(sh_, rot_, **OVH)
        if sup_:
            z0_ = sup_[0] - o.Shape.BoundBox.ZMin
            z1_ = sup_[1] - o.Shape.BoundBox.ZMin
            rows_ = [r_ for r_ in rows_ if not z0_ <= r_[1] <= z1_]
            big_ = rows_[0][0] if rows_ else 0.0
        check(f"{o.Name} overhangs", big_ <= OVH_MAX, f"{note_}: largest {big_:.1f} mm2")
    c.PRINT_ORIENT = PRINT_ORIENT


def check_07_clear_of_base(c):
    """[7] Q01 over the J1 base."""
    check, log, objs = c.check, c.log, c.objs
    log("[7] Q01 over the J1 base (Base.FCStd): stationary parts under the whole swept disc, rotor parts at the home pose:")
    J1DOC = App.openDocument(os.path.join(ROOT, "hardware", "1_base", "Base.FCStd"))
    ROTOR_J1 = ("P03_", "P17_", "P19_", "P20_", "P27_", "V_spring_", "V_Al_tube", "X_Q01", "V_bundle", "V_6807_upper")
    qsh = objs["Q01_L1_hub_tail"].Shape
    r_sweep = max(math.hypot(x, y) for x in (qsh.BoundBox.XMin, qsh.BoundBox.XMax) for y in (qsh.BoundBox.YMin, qsh.BoundBox.YMax))
    top_st, who = 0.0, ""
    for o in J1DOC.Objects:
        if o.TypeId != "Part::Feature" or o.Shape.isNull() or o.Name.startswith(ROTOR_J1) or o.Name.startswith("P2") and "tool" in o.Name:
            continue
        if o.Shape.BoundBox.ZMax > top_st:
            top_st, who = o.Shape.BoundBox.ZMax, o.Name
    check("Q01 clears the stationary base", G1["q01_bottom"] - top_st >= 3.0,
          f"Q01 underside Z {G1['q01_bottom']:.1f}, highest stationary part {who} at Z {top_st:.1f} (anywhere; the Q01 sweeps r <= {r_sweep:.0f}): "
          f"{G1['q01_bottom'] - top_st:.1f} mm (limit 3.0)")
    for nm in ("P19_spring_plate", "P20_collar_nut_M34"):
        o = J1DOC.getObject(nm)
        d_ = qsh.distToShape(o.Shape)[0]
        check(f"Q01 vs {nm} (rotates with Q01)", d_ >= 0.9, f"{d_:.2f} mm (J_GAP {j1_v4.J_GAP}, limit 0.9)")
    App.closeDocument(J1DOC.Name)


def check_08_j2_rotor(c):
    """[8] J2 rotor, cassette and bearing locators."""
    check, log, objs = c.check, c.log, c.objs
    log("[8] J2 rotor, cassette and bearing locators (j2_v4 sec. 1-2, m2pre L1/L12/L27):")
    check("lower ring drops through the rotor", 2 * R_PASS - BRG.D >= 0.3 and 2 * R_SAND >= BRG.D - 0.25,
          f"passage Ø{2 * R_PASS:.2f} (ring Ø{BRG.D:.0f}), upper bore Ø{2 * R_SAND:.2f} undersize, sanded to the ring first; no shoulder: "
          "the lip locates the lower ring, the pusher the upper ring")
    check("lip on the outer-ring face only", R_LIP >= BRG.land_o / 2 + 0.5 and R_LIP <= BRG.D / 2 - 1.0,
          f"lip r {R_LIP:.1f}: ring shoulder r {BRG.land_o / 2:.1f}, ring OD r {BRG.D / 2:.1f}")
    check("cap inserts by free-space scan", ins_clear(INS_A0) >= 1.5,
          f"angles {INS_ANG} deg at r {R_INS}: smallest wall {ins_clear(INS_A0):.2f} mm to the spar sockets / passage / rim (limit 1.5)")
    hk = R_INS - HEAD_D / 2 - SKIRT_OUT
    check("cap screw heads beside the skirt", hk >= 0.5, f"counterbore Ø{HEAD_D} at r {R_INS}: {hk:.2f} mm to the skirt (r {SKIRT_OUT:.1f}); "
          "2.5 mm key straight down")
    check("cap seat outside the skirt (L12)", R_TOPFL - SKIRT_OUT >= 6.0, f"flange r {SKIRT_OUT:.1f}-{R_TOPFL:.1f} on the rotor top flange")
    g_root = Z_ROOT[0] - (G2["band"][1] + 0.5)
    check("L2 root over the J2 belt", g_root >= 1.0, f"root bottom Z {Z_ROOT[0]:.1f}, belt top {G2['band'][1] + 0.5:.1f}: {g_root:.1f} mm")
    w_len = G2["pocket_ceiling"] - (G2["pusher_body"][1] - IN2["push_pocket"])
    check("spring working length = W_NOM", abs(w_len - W_NOM) < 1e-6, f"{w_len:.2f} mm (j1_v4 W_NOM {W_NOM})")
    check("clip thickness", abs(CLIP_H - (IN2["cap_gap"] + W_PRE - W_NOM)) < 1e-9 and CLIP_H - j1_v4.CLIP_TOL > IN2["cap_gap"],
          f"{CLIP_H - j1_v4.CLIP_TOL:.2f} mm printed (nominal {CLIP_H:.2f} - tol {j1_v4.CLIP_TOL}) > cap gap {IN2['cap_gap']}: holds W_PRE")
    for a_, b_, need in (("Q05_J2_rotor_100T_L2_root", "Q02_J2_floor_block", 1.5), ("Q05_J2_rotor_100T_L2_root", "Q04_J2_spacer_ring", 1.5),
                         ("Q05_J2_rotor_100T_L2_root", "Q03_J2_inner_sleeve", 1.5), ("Q06_J2_pusher", "Q08_J2_collar", 1.5),
                         ("Q07_J2_cap", "Q08_J2_collar", 1.5), ("Q05_J2_rotor_100T_L2_root", "Q01_L1_hub_tail", 1.5)):
        d_ = objs[a_].Shape.distToShape(objs[b_].Shape)[0]
        check(f"rotating {a_.split('_')[0]} vs stationary {b_.split('_')[0]}", d_ >= need, f"{d_:.2f} mm (limit {need})")
    for nm_, o_ in objs.items():
        if nm_.startswith(("Q05", "Q06", "Q07", "Q08")):
            log(f"      {nm_}: ~{o_.Shape.Volume / 1000 * 1.27 * 0.55:.0f} g printed (55 % of solid PETG)")


def check_09_tail_drive(c):
    """[9] Tail drive. Uses from earlier steps: JACK. Passes on: LEG_ENG."""
    JACK, check, log, objs = c.JACK, c.check, c.log, c.objs
    log("[9] Tail drive (l1drive_v1): float stop, gaps, travel sweeps, key paths, screw lengths:")
    fl_ = GL["up608_z"][0] - (st1[1] + LD.FL)
    check("upper 608 float = flat 72T top", abs(fl_ - LD.FLOAT) < 1e-6, f"{fl_:.2f} mm (l1drive_v1 FLOAT {LD.FLOAT})")
    for a_, b_, need in (("Q11_J2_pulley_30T_72T", "Q09_J2_sled", 1.4), ("Q11_J2_pulley_30T_72T", "Q10_J2_bridge", 1.4),
                         ("Q11_J2_pulley_30T_72T", "Q13_M2_upper_bracket", 1.5), ("V_20T_GT2_M2", "Q12_M2_base_plate", 1.5),
                         ("V_belt_202x6_stage1", "Q13_M2_upper_bracket", 0.5), ("V_belt_202x6_stage1", "Q10_J2_bridge", 0.5),
                         ("V_belt_900x10_stage2", "Q01_L1_hub_tail", 1.0), ("V_belt_900x10_stage2", "Q09_J2_sled", 0.5)):
        d_ = objs[a_].Shape.distToShape(objs[b_].Shape)[0]
        check(f"{a_} vs {b_}", d_ >= need, f"{d_:.2f} mm (limit {need})")
    SLED_G = ("Q09", "Q10", "Q11", "Q12", "Q13", "V_608", "V_shaft", "V_MGN9C_carriage_sled", "V_MGN9_rail_M2", "V_MGN9C_carriage_M2",
              "V_NEMA17", "V_20T", "V_belt_202", "V_jack_screw_st1", "V_washer9021_st1", "V_tension_spring_st1", "V_jack_screw_st2")
    # each jack screw moves with the slide that holds its nut (review m2release M5): st2 with the sled, st1 with the M2 plate
    M2_G = ("Q12", "Q13", "V_MGN9C_carriage_M2", "V_NEMA17", "V_20T", "V_jack_screw_st1")
    FIXED = [n for n in objs if not n.startswith(SLED_G) and not n.startswith(("V_belt_900", "V_washer9021_st2", "V_tension_spring_st2",
                                                                               "V_MGN9_rail_L1") + TOOLS_PRE)]
    SLIDE_OK = {("V_MGN9C_carriage_sled", "V_MGN9_rail_L1"), ("V_MGN9C_carriage_M2", "V_MGN9_rail_M2"),
                ("Q12_M2_base_plate", "V_jack_screw_st1_M3x45"), ("V_jack_screw_st1_M3x45", "Q12_M2_base_plate"),
                ("V_jack_screw_st2_M4x40", "Q01_L1_hub_tail"),            # through the tail-wall hole by design (head and washer outside)
                ("V_jack_screw_st1_M3x45", "Q09_J2_sled")}                # through the sled wall hole by design
    for _sc, _st in (("V_jack_screw_st1_M3x45", "st1"), ("V_jack_screw_st2_M4x40", "st2")):     # the screw carries its washer and
        SLIDE_OK |= {(_sc, f"V_washer9021_{_st}"), (_sc, f"V_tension_spring_{_st}")}            # runs inside its spring

    def sweep(group, others, dx_list):
        worst = (1e9, "")
        for dx in dx_list:
            for g_ in group:
                sh = objs[g_].Shape.copy()
                sh.translate(V(dx, 0, 0))
                for o_ in others:
                    if (g_, o_) in SLIDE_OK or not sh.BoundBox.intersect(objs[o_].Shape.BoundBox):
                        continue
                    d_ = sh.distToShape(objs[o_].Shape)[0]
                    if d_ < worst[0]:
                        worst = (d_, f"{g_} vs {o_} at {dx:+.1f}")
        return worst

    grp_s = [n for n in objs if n.startswith(SLED_G)]
    w_s = sweep(grp_s, FIXED, (-LD.TRAVEL, LD.TRAVEL))
    check("sled travel sweep", w_s[0] >= 0.1, f"sled group ±{LD.TRAVEL} mm vs Q01/spars/J2: closest {w_s[0]:.2f} mm ({w_s[1]}; the tail wall at full travel = l1drive_v1 'sled travel room')")
    grp_m = [n for n in objs if n.startswith(M2_G)]
    w_m = sweep(grp_m, [n for n in grp_s if n not in grp_m and not n.startswith("V_belt_202")] + FIXED, (-LD.TRAVEL_M2, LD.TRAVEL_M2))
    check("M2 travel sweep", w_m[0] >= 0.5, f"M2 group ±{LD.TRAVEL_M2} mm vs the sled and the fixed parts: closest {w_m[0]:.2f} mm ({w_m[1]})")

    def key_path(x, y, z0, blockers):
        k_ = cyl(1.6, z0, z0 + 150.0, x, y)
        hit = [b for b in blockers if objs[b].Shape.common(k_).Volume > 0.01]
        return hit

    KEYS = []                                                            # (name, x, y, head top z, parts in place at that step)
    for sx in (-1, 1):
        for sy in (-1, 1):
            KEYS.append((f"sled carriage screw {sx:+d}{sy:+d}", X_CAR + sx * MG.C / 2, sy * MG.B / 2, sz0 + 3.0 + HEAD3[1],
                         ["Q09_J2_sled", "Q01_L1_hub_tail"]))
            KEYS.append((f"M2 carriage screw {sx:+d}{sy:+d}", X_M2 + sx * MG.C / 2, MRY + sy * MG.B / 2, pz1 + HEAD3[1],
                         ["Q09_J2_sled", "Q12_M2_base_plate", "Q10_J2_bridge", "Q11_J2_pulley_30T_72T"]))
    for sy in (-1, 1):
        KEYS.append((f"bracket leg screw {sy:+d}", LEG_X, sy * LEG_Y, LEG_CB_Z + HEAD3[1], [n for n in objs if n.startswith(("Q", "V_NEMA"))]))
        KEYS.append((f"bridge screw {sy:+d}", X_I2, sy * LEG_YC, GL["bridge_z"][1] + HEAD3[1], [n for n in objs if n.startswith(("Q", "V_NEMA"))]))
    for nm_, x_, y_, z_, bl_ in KEYS:
        hit = key_path(x_, y_, z_ + 0.2, bl_)
        check(f"key path: {nm_}", not hit, "2.5 mm key straight down " + ("clear" if not hit else f"blocked by {hit}"))
    # E2 exception (review m2release M6): the M2-rail inserts sit in through holes of the 6 mm sled plate (bosses under the plate
    # would spoil its flat print face; a thicker plate lifts the belt planes). Allowed when the insert is >= 0.3 mm shorter than
    # the plate and is set with the sled underside on a flat tile (manual Step A), so it ends flush on top and cannot bulge below.
    for xh in RAIL_HOLES_M2:
        t_ = objs["Q09_J2_sled"].Shape.common(cyl(INS3_D / 2 + 1.0, sz0 - 1, sz1 + 1, xh, MRY).cut(cyl(INS3_D / 2 + 0.05, sz0 - 2, sz1 + 2, xh, MRY))).BoundBox
        check(f"sled M2-rail insert at x {xh:.0f} (E2 exception)", t_.ZLength - P.INSERT["M3"].L >= 0.3 - 1e-6,
              f"plate {t_.ZLength:.2f} mm around the through hole vs insert {P.INSERT['M3'].L} mm: {t_.ZLength - P.INSERT['M3'].L:.2f} mm (≥ 0.3), set on a tile")
    tip_r = sz1 + RAIL_CB_FLOOR - RAIL_SCREW_L
    check("M2 rail screw tips in the sled", tip_r >= sz0 + 0.5, f"M3 x {RAIL_SCREW_L}: tip Z {tip_r:.1f}, sled underside {sz0:.1f}")
    eng_ = L_LEG - (LEG_CB_Z - PAD_Z1)
    LEG_ENG = eng_
    check("bracket leg screws", 4.0 <= eng_ <= INS3_DEPTH - 0.5, f"M3 x {L_LEG}: {eng_:.1f} mm into the {P.INSERT['M3'].L} mm insert (hole {INS3_DEPTH:.1f})")
    # jack-screw tips (review m2release M5, m2fix X1): the head is held off the wall by the spring and the nut rides in the
    # slide, so relative to the slide the tip goes deepest at the shortest fork step with the slide toward the head
    # (l1drive_v1: tip = wall - Lw_min - washer + L + OP_SLIDE). The shank, moved there and lengthened by the clearance, must
    # touch nothing (it runs in clearance holes, so only a pocket floor, a wall or the 20T can be hit).
    for nm_, need_, host_ in (("st2", 0.5, "Q09_J2_sled"), ("st1", 1.0, "V_20T_GT2_M2")):
        x_w, x_t, zc, d_s, x_wall, Lw, *_ = JACK[nm_]
        deep_ = -RES2[f"j2_{nm_}_fork_lo"] * FORK_STEP + l1drive_v1.OP_SLIDE[nm_]
        log(f"      jack screw {nm_}: head seat x {x_w:.1f}, tip x {x_t:.1f} at Z {zc:.1f}; deepest tip x {x_t + deep_:.1f}")
        probe_ = xcyl(d_s / 2, x_w + deep_, x_t + deep_ + need_, 0, zc)
        hit_ = [(round(probe_.common(o.Shape).Volume, 3), n) for n, o in objs.items()
                if not n.startswith(TOOLS_PRE + (f"V_jack_screw_{nm_}",)) and probe_.common(o.Shape).Volume > 0.001]
        check(f"jack screw {nm_} tip clearance", not hit_,
              f"deepest tip x {x_t + deep_:.1f} (+{deep_:.1f} mm: shortest step, slide toward the head) + {need_} mm touches "
              f"{hit_ or 'nothing'} (fails without the st2 tip pocket: the stage-1 wall face is at x {wx0:.1f})")
    c.LEG_ENG = LEG_ENG


def check_10_j2_stops(c):
    """[10] J2 stops and sweep. Uses from earlier steps: POSTS. Passes on: l2_at."""
    POSTS, check, log, m, objs = c.POSTS, c.check, c.log, c.m, c.objs
    log("[10] J2 stops and sweep (j2_v4 STOP, m2pre L18; review E3: the real rotor and cap over the range):")
    for nm, d_ in POSTS.items():
        f_ = d_["foot"].common(box(0, 600, -300, 300, G2["floor_top"], G2["floor_top"] + 1.0))   # 1 mm slab of the foot
        f_.translate(V(0, 0, -1.0))                                                               # ... moved into the block top
        q02_full = objs["Q02_J2_floor_block"].Shape.fuse([cyl(INS3_D / 2, G2["floor_top"] - 2, G2["floor_top"], x_, y_) for x_, y_ in d_["ins"]])
        on = f_.common(q02_full).Volume / max(f_.Volume, 1e-9)
        check(f"stop post {nm} foot on Q02", on >= 0.999, f"{on * 100:.1f} % of the foot over the floor block")
        for x_, y_ in d_["ins"]:
            e_ = min(abs(x_ - Q02_X[0]), abs(x_ - Q02_X[1]), abs(y_ - Q02_Y[0]), abs(y_ - Q02_Y[1]))
            check(f"stop post {nm} insert at ({x_:.0f}, {y_:.0f}) in Q02", e_ >= INS3_D / 2 + 2.0, f"{e_:.1f} mm to the block edge")

    def l2_at(t2):
        return l2_pose(m, t2)

    STAT = [n for n in objs if not n.startswith(("Q05", "Q06", "Q07", "V_spring_J2", "V_belt_900", "V_6807", "Q08", "Q03", "Q04", "V_J2_tube", "V_J2_home_switch_lever") + TOOLS_PRE)]   # the lever: check [12]
    STAT_C = Part.makeCompound([objs[n].Shape for n in STAT])
    g_hi = l2_at(A["j2_stop"]).distToShape(objs["V_stop_pad_hi_3mm_shore70"].Shape)[0]
    g_lo = l2_at(A["j2_stop_lo"]).distToShape(objs["V_stop_pad_lo_3mm_shore70"].Shape)[0]
    check("J2 root meets the pads at the stops", g_hi <= 0.05 and g_lo <= 0.05,
          f"{A['j2_stop']:.0f} deg: {g_hi:.2f} mm, {A['j2_stop_lo']:.0f} deg: {g_lo:.2f} mm (<= 0.05)")
    worst_j2 = (1e9, 0.0)
    for k in range(41):
        t_ = A["j2_stop_lo"] + 1.0 + k * (A["j2_stop"] - A["j2_stop_lo"] - 2.0) / 40
        d_ = l2_at(t_).distToShape(STAT_C)[0]
        worst_j2 = min(worst_j2, (d_, t_))
    check("J2 sweep 1 deg inside the stops", worst_j2[0] >= 0.5, f"rotor + cap + spar stubs vs posts, pads, L1 frame and tail drive: "
          f"closest {worst_j2[0]:.2f} mm at {worst_j2[1]:.1f} deg (41 poses)")
    belt2 = objs["V_belt_900x10_stage2"].Shape
    for nm, d_ in POSTS.items():
        g_ = objs[f"Q14_J2_stop_post_{nm}"].Shape.distToShape(belt2)[0]
        check(f"stop post {nm} vs the stage-2 belt", g_ >= 1.5, f"{g_:.2f} mm (finger over the strand: j2_v4 2.5 nominal)")
    c.l2_at = l2_at


def check_12_home_switch(c):
    """[12] J2 home switch and cam. Uses from earlier steps: l2_at."""
    check, l2_at, log, objs = c.check, c.l2_at, c.log, c.objs
    log("[12] J2 home switch and cam (m2pre L19; same lever travel as the J1 cam):")
    for x_, y_ in SW_INS_W:
        e_ = min(abs(x_ - Q02_X[0]), abs(x_ - Q02_X[1]), abs(y_ - Q02_Y[0]), abs(y_ - Q02_Y[1]))
        check(f"switch bracket insert at ({x_:.0f}, {y_:.0f}) in Q02", e_ >= INS3_D / 2 + 2.0, f"{e_:.1f} mm to the block edge")
    f_ = objs["Q15_J2_home_switch_bracket"].Shape.common(box(0, 600, -300, 300, G2["floor_top"], G2["floor_top"] + 1.0))
    f_.translate(V(0, 0, -1.0))
    q02_full = objs["Q02_J2_floor_block"].Shape.fuse([cyl(INS3_D / 2, G2["floor_top"] - 2, G2["floor_top"], x_, y_) for x_, y_ in SW_INS_W])
    on = f_.common(q02_full).Volume / max(f_.Volume, 1e-9)
    check("switch bracket foot on Q02", on >= 0.999, f"{on * 100:.1f} % of the foot over the floor block")
    cam2_t = [A["j2_stop_lo"] - 5.0 + k for k in range(int(A["j2_stop"] - A["j2_stop_lo"]) + 6)]
    trig2 = [t_ for t_, on_ in zip(cam2_t, par_map(CAM2_SRC, {"rot": objs["Q05_J2_rotor_100T_L2_root"].Shape,
                                                              "lev": objs["V_J2_home_switch_lever"].Shape}, cam2_t,
                                                   dict(L1=L1, show=J2_SHOW))) if on_]
    ok_ = (bool(trig2) and min(trig2) <= A["j2_stop_lo"] - 3.0 and A["j2_stop_lo"] + 1.5 <= max(trig2) <= A["j2_soft_lo"] - 1.0
           and len(trig2) == max(trig2) - min(trig2) + 1)
    check("home cam window", ok_, f"lever pressed for J2 in [{min(trig2) if trig2 else '-'} .. {max(trig2) if trig2 else '-'}] deg "
          f"(one window from <= stop {A['j2_stop_lo']:.0f} - 3 (pad squeeze) to stop + 1.5 .. soft limit {A['j2_soft_lo']:.0f} - 1; plateau "
          f"{CAM2_H - 0.6:.1f} mm into the roller, as the J1 cam)")
    d_lv = min(l2_at(t_).distToShape(objs["V_J2_home_switch_KW11"].Shape)[0] for t_ in (A["j2_stop_lo"], A["j2_stop_lo"] + 5.0))
    check("switch body clear of the rotor and root", d_lv >= 1.0, f"{d_lv:.2f} mm at the low stop and 5 deg above (limit 1.0)")
    d_b = objs["Q15_J2_home_switch_bracket"].Shape.distToShape(objs["V_belt_900x10_stage2"].Shape)[0]
    check("switch bracket vs the stage-2 belt", d_b >= 1.5, f"{d_b:.2f} mm")


def check_13_cable_path(c):
    """[13] L1 cable path. Uses from earlier steps: HUB_TOP, MARK_EXP, MARK_IN, MARK_UP. Passes on: DUCT_ENG."""
    HUB_TOP, MARK_EXP, MARK_IN, MARK_UP, check, log = c.HUB_TOP, c.MARK_EXP, c.MARK_IN, c.MARK_UP, c.check, c.log
    objs = c.objs
    log("[13] L1 cable path (j2_v4 sec. 0, cable_v11; m2pre L19): bends, belt, spars, duct fitting path, lowest point:")
    HOSE_RMIN = 15.0                                                     # SMC TU0604 min bend radius (cable_v11 [5])
    d_in = objs["V_bundle_L1"].Shape.common(objs["Q16_L1_cable_duct"].Shape).Volume
    check("bundle bends", RB >= HOSE_RMIN and 0.0 < SLOPE_DEG < 20.0 and d_in < 0.01,
          f"two bends R {RB:.0f} (hose R_min 15, cable_v11), joined by one straight fall of {SLOPE_DEG:.1f} deg from x {T1.x:.1f} to {T2.x:.1f}")
    for nm_ in ("Q17_L1_duct_lid", "Q19_L1_hub_cover", "Q16_L1_cable_duct"):
        d_ = objs[nm_].Shape.distToShape(objs["V_belt_900x10_stage2"].Shape)[0]
        check(f"{nm_} under the stage-2 belt", d_ >= 1.5, f"{d_:.2f} mm (j2_v4 Y2: >= 1.5)")
    for nm_ in ("Q16_L1_cable_duct", "Q17_L1_duct_lid"):
        d_ = min(objs[nm_].Shape.distToShape(o_.Shape)[0] for n_, o_ in objs.items() if n_.startswith("V_L1_spar"))
        check(f"{nm_} between the spars", d_ >= 1.0, f"{d_:.2f} mm to the nearer spar")
    d_ok, d_hit = True, ""
    duct_s = objs["Q16_L1_cable_duct"].Shape
    for k in range(1, 9):                                                # fitting: in along the slope into the Q01 chamber, then up
        sh_ = duct_s.copy()                                              # (the reverse path: out 10 mm along the slope, then down 40)
        off = DIR * min(k, 4) * 2.5 + V(0, 0, -10.0 * max(0, k - 4))
        sh_.translate(off)
        blockers_ = ["Q01_L1_hub_tail", "Q02_J2_floor_block"] + [n for n in objs if n.startswith("V_L1_spar")]
        assert len(blockers_) == 4, blockers_                            # review m2release M7b: a typo here skipped the spars
        for n_ in blockers_:
            if sh_.common(objs[n_].Shape).Volume > 0.01:
                d_ok, d_hit = False, f"{n_} at step {k}"
    check("duct fitting path", d_ok, "slides 10 mm along the slope out of the Q01 chamber, then drops 40 mm: clear" if d_ok else f"blocked: {d_hit}")
    low_ = min(o_.Shape.BoundBox.ZMin for n_, o_ in objs.items() if not n_.startswith(("V_bundle",) + TOOLS_PRE))
    low_who = min((o_.Shape.BoundBox.ZMin, n_) for n_, o_ in objs.items() if not n_.startswith(("V_bundle",) + TOOLS_PRE))[1]
    log(f"      lowest point of the L1 group: Z {low_:.1f} ({low_who}, x {objs[low_who].Shape.BoundBox.XMax:.0f}); "
        f"j2_v4 bundle centre at J2 {G2['chan_j2']:.1f}: the whole-arm sweep must use this (system model)")
    DUCT_ENG = 99.0
    for x_, y_ in DUCT_INS:                                             # counterbore floor measured on the part (ring probe)
        pr_ = ring(3.0, 2.0, Q02_Z0 - 40.0, Q02_Z0, x_, y_).common(objs["Q16_L1_cable_duct"].Shape)
        eng_ = DUCT_SCREW_L - (Q02_Z0 - pr_.BoundBox.ZMin) if pr_.Volume > 0 else -1.0
        DUCT_ENG = min(DUCT_ENG, eng_)
        check(f"duct screw at ({x_:.0f}, {y_:.0f})", 4.0 <= eng_ <= INS3_DEPTH - 0.5,
              f"M3 x {DUCT_SCREW_L} from below: {eng_:.1f} mm into the insert (hole {INS3_DEPTH:.1f}); head in a Ø6.6 counterbore")

    cov_ = [n for n, o in objs.items() if MARK_UP.common(o.Shape).Volume > 0.01]
    check("Q01 glue alignment line", abs(MARK_IN - MARK_EXP) < 0.01 and MARK_EXP > 4.0 and not cov_,
          f"0.8 deep x 1.2 wide groove on the hub top Z {HUB_TOP:.1f}, r {P.ARM['q01_mark_r'][0]:.0f}..{P.ARM['q01_mark_r'][1]:.0f} at "
          f"{MARK_A:.0f} deg; cut into material ({MARK_IN:.1f} of {MARK_EXP:.1f} mm³); seen from above: {'free' if not cov_ else 'covered by ' + ', '.join(cov_)}")
    tz_ = objs["Q20_J2_lower_tie"].Shape.BoundBox.ZMax
    free2 = G2["tie_hi"][0] - tz_
    check("J2 lower tie height", abs(tz_ - G2["tie_lo"][1]) < 0.01 and free2 >= cable_v11.RES["J2"]["L"],
          f"tie top Z {tz_:.1f} (j2_v4 tie_lo {G2['tie_lo'][1]:.1f}); free twist length to the cap tie {free2:.1f} mm "
          f">= {cable_v11.RES['J2']['L']:.0f} (cable_v11 J2)")
    for x_, y_ in TIE2_INS:
        e_ = min(abs(L1 + x_ - Q02_X[0]), abs(L1 + x_ - Q02_X[1]), abs(y_ - Q02_Y[0]), abs(y_ - Q02_Y[1]))
        g_ = (L1 + x_ - (L1 + 12.0), abs(y_) - WC)                       # vs the stepped tunnel (x <= L1 + 12, |y| <= WC)
        check(f"J2 tie insert at ({L1 + x_:.0f}, {y_:.0f})", e_ >= INS3_D / 2 + 2.0 and max(g_) >= INS3_D / 2 + 1.0,
              f"{e_:.1f} mm to the Q02 edge, {max(g_):.1f} mm from the tunnel; M3 x {TIE2_SCREW_L}: 3 mm flange + "
              f"{TIE2_SCREW_L - 3} into the insert")
    c.DUCT_ENG = DUCT_ENG


def check_11_mass(c):
    """[11] Mass properties. Passes on: MASS_OUT."""
    check, log, objs = c.check, c.log, c.objs
    log("[11] Mass properties (review m2pre L16): printed parts by print_mass (1.2 mm shell + 25 % infill), vendor by catalogue")
    J2ROT = ("Q05", "Q06", "Q07", "V_spring_J2")
    UNMODELLED = [("bundle along L1 (cable_v11, ~0.55 m wires + hose)", 0.55 * (M["cable_per_m"] + M["hose_per_m"]), 150.0),
                  ("J2 home switch wires (estimate)", 0.004, 150.0),
                  ("inserts, small screws (estimate)", 0.015, -60.0)]
    grp = {"L1": [0.0, 0.0, 0.0], "J2rot": [0.0, 0.0, 0.0]}                  # m [kg], m*x [kg*mm], Izz about J1 [kg*m^2]
    rows_m = []
    for n, o in objs.items():
        if n.startswith(TOOLS_PRE):
            continue
        m_ = part_mass(n, o.Shape)
        I_, c_ = izz_axis(o.Shape, m_)
        g_ = grp["J2rot" if n.startswith(J2ROT) else "L1"]
        g_[0] += m_
        g_[1] += m_ * c_.x
        g_[2] += I_
        rows_m.append((m_, n, c_.x))
    for nm_, m_, x_ in UNMODELLED:
        grp["L1"][0] += m_
        grp["L1"][1] += m_ * x_
        grp["L1"][2] += m_ * x_ ** 2 * 1e-6
    for m_, n, _ in sorted(rows_m, reverse=True)[:12]:
        log(f"      {n:38s} {m_ * 1000:6.1f} g")
    log("      not yet modelled (added): " + ", ".join(f"{nm_} {m_ * 1000:.0f} g" for nm_, m_, _ in UNMODELLED))
    import arm_v1  # noqa: E402
    mp10 = json.load(open(os.path.join(ROOT, "hardware", "integration_v1", "mass_props.json")))   # v1.0 whole-arm CAD
    v10, c10 = mp10["groups"], arm_v1.cad_lists(mp10)
    m_j2_10 = sum(w for n_, w in v10["L2"]["parts"] if n_.startswith(("Q08_L2_flange_hub", "Q07_J2_rotor"))) / 1000
    I_new = grp["L1"][2] + grp["J2rot"][0] * (L1 / 1000) ** 2
    I_old = c10["IL1"] + m_j2_10 * (L1 / 1000) ** 2
    log(f"      L1 group: {grp['L1'][0]:.3f} kg, CG x {grp['L1'][1] / grp['L1'][0]:.0f} mm, Izz(J1) {grp['L1'][2]:.4f} kg*m2 "
        f"(v1.0 CAD: {c10['mL1']:.3f} kg, CG {c10['xL1'] * 1000:.0f} mm, {c10['IL1']:.4f}); J2 rotating group {grp['J2rot'][0] * 1000:.0f} g "
        f"(v1.0 rotor + L2 flange hub {m_j2_10 * 1000:.0f} g)")
    check("J1 inertia of module 2 within the cycle allowance", I_new <= I_old * 1.15,
          f"L1 group + J2 rotating parts at L1: {I_new:.4f} kg*m2 vs v1.0 {I_old:.4f} x 1.15 = {I_old * 1.15:.4f} (cycle_v11 allowance); "
          f"{(I_new / I_old - 1) * 100:+.0f} %")
    MASS_OUT = dict(source="hardware/2_elbow/build_parts.py (module 2 CAD v1, print_mass)", L1=dict(m=grp["L1"][0], x_cg=grp["L1"][1] / grp["L1"][0],
                    Izz_axis=grp["L1"][2]), J2rot=dict(m=grp["J2rot"][0], x_cg=grp["J2rot"][1] / max(grp["J2rot"][0], 1e-9)),
                    parts={n: dict(g=round(m_ * 1000, 1), x=round(x_, 1)) for m_, n, x_ in rows_m}, unmodelled=UNMODELLED)
    c.MASS_OUT = MASS_OUT


def check_15_hardware(c):
    """[15] Hardware the CAD does not draw. Uses from earlier steps: DUCT_ENG, HW, HW_SCREWS, INSERTS_M2, LEG_ENG,
    PRINT_ORIENT. Passes on: PARTS_OUT."""
    DUCT_ENG, HW, HW_SCREWS, INSERTS_M2, LEG_ENG = c.DUCT_ENG, c.HW, c.HW_SCREWS, c.INSERTS_M2, c.LEG_ENG
    PRINTED, PRINT_ORIENT, check, log, objs = c.PRINTED, c.PRINT_ORIENT, c.check, c.log, c.objs
    log("[15] Hardware the CAD does not draw (screws, inserts, nuts): lengths from clamp + engagement (E29), counts from the hole lists")
    # (sub-assembly, use, size, clamp, engagement, count) ; typed lengths (already checked above) as (L, None)
    # typed screws (review m2release M7a): length fixed by the design, engagement measured on the CAD and checked below
    _rail_l1 = objs["V_MGN9_rail_L1"].Shape.distToShape(objs["Q01_L1_hub_tail"].Shape)[0]       # rail base on Q01
    _rail_m2 = objs["V_MGN9_rail_M2"].Shape.distToShape(objs["Q09_J2_sled"].Shape)[0]           # rail base on the sled
    _post_t = f_t                                                                               # post foot thickness (j2_v4 STOP)
    _post_g = max(objs[n].Shape.distToShape(objs["Q02_J2_floor_block"].Shape)[0] for n in objs if n.startswith("Q14_"))
    _tie_t = Q02_Z0 - objs["Q20_J2_lower_tie"].Shape.BoundBox.ZMin                              # flange under Q02
    _tie_g = objs["Q20_J2_lower_tie"].Shape.distToShape(objs["Q02_J2_floor_block"].Shape)[0]
    TYPED_ENG = {"upper bracket legs": (LEG_ENG, 0.0), "L1 rail into Q01": (RAIL_SCREW_L - RAIL_CB_FLOOR, _rail_l1),
                 "M2 rail into the sled": (RAIL_SCREW_L - RAIL_CB_FLOOR, _rail_m2), "stop posts into Q02": (POST_SCREW_L - _post_t, _post_g),
                 "duct wings into Q02": (DUCT_ENG, 0.0), "J2 lower tie into Q02": (TIE2_SCREW_L - _tie_t, _tie_g)}
    for sa, use, size, clamp, eng, n in HW_SCREWS:
        L_ = clamp[0] if isinstance(clamp, tuple) else pick_L(clamp, eng)
        if isinstance(clamp, tuple):                                     # typed: measured engagement and seat contact (E18)
            e_, g_ = TYPED_ENG[use]
            check(f"screw length: {use}", INS_ENG[0] <= e_ <= INS_ENG[1] and g_ <= 0.05,
                  f"ISO 4762 {size} x {L_} x {n}: {e_:.1f} mm into the insert (window {INS_ENG[0]:.1f}..{INS_ENG[1]:.1f}), "
                  f"clamped part on its seat (gap {g_:.3f})")
        else:
            check(f"screw length: {use}", L_ is not None, f"ISO 4762 {size} x {L_} x {n} (clamp {clamp:.1f} + engagement "
                  f"{eng[0]:.1f}..{eng[1]:.1f})")
    log(f"      inserts: {sum(INSERTS_M2.values())} x M3 ({', '.join(f'{k} {v}' for k, v in INSERTS_M2.items())})")
    PARTS_OUT = dict(source="hardware/2_elbow/build_parts.py", printed=[dict(name=o.Name, grams=round(print_mass(o.Shape) * 1000, 1),
                     orient=PRINT_ORIENT[o.Name][2], supports=PRINT_ORIENT[o.Name][1], tool=o.Name.startswith("T"),
                     size=[round(x, 1) for x in (o.Shape.BoundBox.XLength, o.Shape.BoundBox.YLength, o.Shape.BoundBox.ZLength)])
                     for o in PRINTED],
                     vendor={n: 1 for n in objs if n.startswith("V_")}, hardware=HW, inserts=INSERTS_M2)
    c.PARTS_OUT = PARTS_OUT


def check_14_bonding_fixture(c):
    """[14] J2 bonding fixture. Passes on: BAG_H, FX_BOTTLE, FX_OVER, ok_c, win_c, win_g."""
    check, log, objs = c.check, c.log, c.objs
    log("[14] J2 bonding fixture (Step C [G2], j2_v4 sec. 6, lesson E30):")
    G3 = ["Q01_L1_hub_tail", "Q02_J2_floor_block", "V_J2_tube_Al25x2", "Q03_J2_inner_sleeve", "Q04_J2_spacer_ring",
          "V_6807_lower", "V_6807_upper"] + [n for n in objs if n.startswith("V_L1_spar")]
    t02s, t03s, bars = (objs[n].Shape for n in ("T02_J2_fixture_square_block", "T03_J2_fixture_V_block", "V_fixture_bar_Al40x5x350"))
    # square block: pads on the annulus, nothing else touched; seated on the bar; L1 lowered onto it from above
    d_ = [p_.distToShape(objs["Q01_L1_hub_tail"].Shape)[0] for p_ in
          (t02s.common(cbox(*polar(FX_PAD_R, a_), FX_PAD_W + 0.2, FX_PAD_W + 0.2, G1["q01_bottom"] - 1.0, G1["q01_pad_z"] + 0.1)) for a_ in FX_PAD_A)]
    ov_ = max(t02s.common(objs[n].Shape).Volume for n in G3)
    gap_ = min(t02s.cut(box(-100, 100, -100, 100, G1["q01_bottom"] - 1.05, 300)).distToShape(objs[n].Shape)[0] for n in G3)
    check("fixture square block on the pad annulus", max(d_) <= 0.05 and ov_ < 0.01 and gap_ >= 0.9,
          f"3 pads r {FX_PAD_R:.1f} (annulus {FX_ANN[0]:.1f}..{FX_ANN[1]:.1f}) touch Q01's pad face (gaps {', '.join(f'{x:.2f}' for x in d_)}), "
          f"overlap {ov_:.3f} mm³; the block body {gap_:.1f} mm below Q01")
    ins_ = max(max(t02s.translated(V(0, 0, -dz)).common(objs[n].Shape).Volume for n in G3) for dz in (0.3, 1.0, 2.0, 3.5, 6, 10, 20))
    check("fixture square block: L1 lowered onto it", ins_ < 0.01, f"block 0.3..20 mm below its seat: overlap {ins_:.3f} mm³")
    # V-block: both rings in the V, clear of everything else, slid in along -y
    dv_ = [t03s.distToShape(objs[n].Shape)[0] for n in ("V_6807_lower", "V_6807_upper")]
    ov3_ = max(t03s.common(objs[n].Shape).Volume for n in G3)
    cl3_ = min((t03s.distToShape(objs[n].Shape)[0], n) for n in G3 if not n.startswith("V_6807"))
    check("fixture V-block on both rings", max(dv_) <= 0.05 and ov3_ < 0.01 and cl3_[0] >= 1.0,
          f"{2 * V_HALF:.0f} deg V, apex at r {V_APEX:.1f}: ring gaps {dv_[0]:.3f} / {dv_[1]:.3f} mm, overlap {ov3_:.3f} mm³; closest other part {cl3_[0]:.1f} mm ({cl3_[1]})")
    ins3_ = max(max(t03s.translated(V(0, dy, 0)).common(objs[n].Shape).Volume for n in G3) for dy in (0.3, 1, 3, 8, 15, 25, 40, 60))
    check("fixture V-block slides in along -y", ins3_ < 0.01, f"0.3..60 mm out along +y: overlap {ins3_:.3f} mm³")
    # bar: both blocks on it, clear of every module-2 part (the duct and Q20 may already be on)
    sb_ = [x.distToShape(bars)[0] for x in (t02s, t03s)]
    clb_ = min((bars.distToShape(o.Shape)[0], n) for n, o in objs.items() if not n.startswith(TOOLS_PRE + ("V_bundle",)))
    check("fixture bar under both blocks, clear of the arm", max(sb_) <= 0.01 and clb_[0] >= 2.0,
          f"blocks on the bar (gaps {sb_[0]:.3f} / {sb_[1]:.3f}); closest module-2 part {clb_[0]:.1f} mm ({clb_[1]})")
    # balance (review m2release M3/M8/M10): a hanging weight on the tail keeps the CG over the three pads. One model for both
    # glue steps: the CG of the parts present, in x AND y (Q02 sits off-centre), plus the weight at its hang point, must lie
    # inside the pad triangle with BAL_MARGIN to every edge; the window is scanned in 5 g steps. The weight must hang free:
    # its hang point stands high enough above whatever is under it (table edge in Step C, the desk in Step G).
    def _cg(names):
        m_ = mx_ = my_ = 0.0
        for n in names:
            sh_ = objs[n].Shape
            g_ = part_mass(n, sh_)
            if g_ <= 0 or sh_.Volume <= 0:
                continue
            c_ = sum((so.CenterOfMass * so.Volume for so in sh_.Solids), V(0, 0, 0)) * (1.0 / sh_.Volume)
            m_, mx_, my_ = m_ + g_, mx_ + g_ * c_.x, my_ + g_ * c_.y
        return m_, mx_ / m_, my_ / m_

    def bal_window(names, pad_r, pad_a, hang):
        m_, x_, y_ = _cg(names)
        ok_ = [w / 1000 for w in range(0, 1505, 5)
               if _margin((m_ * x_ + w / 1000 * hang[0]) / (m_ + w / 1000), (m_ * y_ + w / 1000 * hang[1]) / (m_ + w / 1000), pad_r, pad_a) >= BAL_MARGIN]
        return m_, x_, y_, (min(ok_), max(ok_)) if ok_ else None

    js2 = objs[next(n for n in objs if n.startswith("V_jack_screw_st2"))].Shape.BoundBox
    HANG = (js2.XMin + 2.0, 0.5 * (js2.YMin + js2.YMax), 0.5 * (js2.ZMin + js2.ZMax))   # string round the stage-2 jack-screw head / hole
    # Step C [G2]: on the fixture bar. Instruction: the bar's T02 end sticks out FX_OVER over the table edge; the tail hangs over
    # the floor and the 0.5 l bottle hangs free beside the table edge.
    FX_OVER, BOTTLE_R, BOTTLE_H, LOOP = 20.0, 35.0, 210.0, 30.0
    FX_EDGE_X = -25.0 + FX_OVER                                           # table edge (the bar starts at x -25)
    # the jack screws go in only at Step D, so in Step C the string runs through the tail-wall hole (review m2fix X2)
    q01b_ = objs["Q01_L1_hub_tail"].Shape.BoundBox
    HANG_C = (q01b_.XMin + 2.0, HANG[1], HANG[2])
    m_c, x_c, y_c, win_c = bal_window(G3, FX_PAD_R, FX_PAD_A, HANG_C)
    FX_BOTTLE = (0.03, 0.55)                                              # kg: an empty .. full 0.5 l bottle
    ok_c = win_c is not None and min(win_c[1], FX_BOTTLE[1]) - max(win_c[0], FX_BOTTLE[0]) >= 0.10
    check("Step C: L1 stands on the fixture pads with the bottle on the tail", ok_c,
          f"[G2] {m_c * 1000:.0f} g, CG ({x_c:.1f}, {y_c:.1f}) mm; bottle through the tail-wall hole at x {HANG_C[0]:.0f}: "
          f"{'none' if win_c is None else f'{win_c[0] * 1000:.0f}..{win_c[1] * 1000:.0f} g'} keeps the CG ≥ {BAL_MARGIN:.0f} mm inside "
          f"the pad triangle (x and y); bottle {FX_BOTTLE[0] * 1000:.0f}..{FX_BOTTLE[1] * 1000:.0f} g; overlap ≥ 100 g")
    free_c = FX_EDGE_X - HANG_C[0] - BOTTLE_R
    check("Step C: the bottle hangs free beside the table edge", free_c >= 20.0,
          f"hang point {FX_EDGE_X - HANG_C[0]:.0f} mm beyond the table edge (bar sticks out {FX_OVER:.0f} mm), bottle radius "
          f"{BOTTLE_R:.0f}: {free_c:.0f} mm clear (≥ 20); below it only the floor")
    # Step G [G6]: complete L1 on the J1 jig pads (one pad under the L1 centre line), base on the desk at Z 0; the weight is a
    # small bag of coins or rice on a short loop, at most BAG_H tall, so it hangs free above the desk.
    G6 = [n for n in objs if not n.startswith(TOOLS_PRE)]                   # complete L1 (module 2 without tools)
    m_g, x_g, y_g, win_g = bal_window(G6, j1_v4.PAD_D / 2, (0.0, 120.0, 240.0), HANG)
    check("Step G: complete L1 stands on the J1 jig pads with a bag on the tail", win_g is not None and win_g[1] - win_g[0] >= 0.10,
          f"L1 {m_g * 1000:.0f} g, CG ({x_g:.1f}, {y_g:.1f}) mm; pads r {j1_v4.PAD_D / 2:.1f}; bag at x {HANG[0]:.0f}: "
          f"{'none' if win_g is None else f'{win_g[0] * 1000:.0f}..{win_g[1] * 1000:.0f} g'} (window ≥ 100 g)")
    BAG_H = 100.0
    check("Step G: the bag hangs free above the desk", HANG[2] - LOOP - BAG_H >= 20.0,
          f"hang point {HANG[2]:.0f} mm above the desk − loop {LOOP:.0f} − bag {BAG_H:.0f} = {HANG[2] - LOOP - BAG_H:.0f} mm (≥ 20; "
          f"the 0.5 l bottle, {BOTTLE_H:.0f} mm, would stand on the desk)")
    c.BAG_H = BAG_H
    c.FX_BOTTLE = FX_BOTTLE
    c.FX_OVER = FX_OVER
    c.ok_c = ok_c
    c.win_c = win_c
    c.win_g = win_g


def check_16_feeler_forks(c):
    """[16] J2 feeler forks T04. Uses from earlier steps: BAG_H, FX_BOTTLE, FX_OVER, HW, HW_SCREWS, JACK, PARTS_OUT,
    ok_c, win_c, win_g."""
    BAG_H, FAILS, FX_BOTTLE, FX_OVER, HW, HW_SCREWS = c.BAG_H, c.FAILS, c.FX_BOTTLE, c.FX_OVER, c.HW, c.HW_SCREWS
    JACK, PARTS_OUT, check, doc, log, objs, ok_c = c.JACK, c.PARTS_OUT, c.check, c.doc, c.log, c.objs, c.ok_c
    win_c, win_g = c.win_c, c.win_g
    log("[16] J2 feeler forks T04 (review m2release M4): the nominal tine on the modelled spring, and its way in")
    NO_HIT = tuple(TOOLS_PRE)
    for nm_, (lo_, n_) in FORKS2.items():
        x_w, _, zc, d_s, x_wall, Lw, w_od = JACK[nm_]
        hits = {}
        for dname, (dy, dz) in (("from above", (0.0, 1.0)), ("from +y", (1.0, 0.0)), ("from -y", (-1.0, 0.0))):
            # U in the y-z plane: bridge beyond the spring on the entry side, prongs either side; thickness along x = Lw
            u_ = box(x_wall - Lw, x_wall, -(F_SLOT / 2 + F_PRONG), F_SLOT / 2 + F_PRONG, -(TS.De / 2 + F_TAIL), TS.De / 2 + F_BRIDGE).cut(
                 box(x_wall - Lw - 1, x_wall + 1, -F_SLOT / 2, F_SLOT / 2, -(TS.De / 2 + F_TAIL + 1.0), TS.De / 2))
            if (dy, dz) != (0.0, 1.0):
                u_.rotate(V(0, 0, 0), V(1, 0, 0), -90.0 * dy)                    # bridge toward the entry side
            u_.translate(V(0, 0, zc))
            path_ = [u_.translated(V(0, dy * t_, dz * t_)) for t_ in (0.0, 2, 5, 10, 20, 30, 45, 60)]
            worst_ = max((pp.common(o.Shape).Volume, o.Name) for pp in path_ for o in doc.Objects
                         if o.TypeId == "Part::Feature" and not o.Name.startswith(NO_HIT))
            hits[dname] = (worst_, u_)
        way = [d for d, ((v_, _), _) in hits.items() if v_ < 0.01]
        u0 = hits[way[0]][1] if way else hits["from above"][1]
        g_w = u0.distToShape(objs[next(n for n in objs if n.startswith(f"V_washer9021_{nm_}"))].Shape)[0]
        host = min(((u0.distToShape(o.Shape)[0], n) for n, o in objs.items() if not n.startswith(NO_HIT + ("V_washer9021", "V_tension_spring", "V_jack_screw"))))
        check(f"{nm_}: nominal tine ({Lw:.2f} mm) seats on the washer and the wall", g_w <= 0.05 and host[0] <= 0.05,
              f"washer gap {g_w:.3f}, wall gap {host[0]:.3f} mm ({host[1]}); limit 0.05")
        check(f"{nm_}: the fork has a clear way in", bool(way),
              f"clear: {', '.join(way) or 'none'}; blocked: " + "; ".join(f"{d} by {v[0][1]} ({v[0][0]:.1f} mm³)" for d, v in hits.items() if d not in way))
        check(f"{nm_}: fork steps cover the spring corners", lo_ <= 0 < lo_ + n_ and n_ == int(RES2[f"j2_{nm_}_fork_hi"]) - lo_ + 1,
              f"{n_} tines {lo_:+d}..{lo_ + n_ - 1:+d} × {FORK_STEP} mm = {Lw + lo_ * FORK_STEP:.2f}..{Lw + (lo_ + n_ - 1) * FORK_STEP:.2f} mm "
              f"(j2_v4 fork range); {math.ceil(n_ / FORK_PIECE)} pieces")
    PARTS_OUT["geom"] = dict(l2_sock_x=[round(X_SOCK, 2), round(X_SOCK + SOCK_L2, 2)], l2_sock_z=round(ZC2, 2), forks2={k: [v[0], v[1], math.ceil(v[1] / FORK_PIECE)] for k, v in FORKS2.items()}, fx_bottle_g=[math.ceil(max(win_c[0], FX_BOTTLE[0]) * 100) * 10, math.floor(min(win_c[1], FX_BOTTLE[1]) * 100) * 10] if ok_c else [0, 0],
                             cw_bag_g=[math.ceil(win_g[0] * 100) * 10, math.floor(win_g[1] * 100) * 10] if win_g else [0, 0], bag_h=BAG_H, fx_over=FX_OVER,
                             hw_lengths={use: L_ for (_, use, _, _, _, _), (_, _, spec, _) in zip(HW_SCREWS, HW) for L_ in
                                         [int(spec.split("× ")[1].split(" ")[0])]})

    ok_all = not FAILS
    log(f"\nRESULT: {'ALL CHECKS PASS' if ok_all else 'FAIL: ' + ', '.join(FAILS)}")


# the report order (historical: [11] and [15] before [14])
STEPS = (check_01_print_size, check_02_interference, check_03_spar_seating, check_04_tube_socket,
         check_05_belt_over_hub, check_06_overhangs, check_07_clear_of_base, check_08_j2_rotor, check_09_tail_drive,
         check_10_j2_stops, check_12_home_switch, check_13_cable_path, check_11_mass, check_15_hardware,
         check_14_bonding_fixture, check_16_feeler_forks)


def run_checks(m):
    """All checks on PartsDoc m, in the report order. Returns .report (lines), .fails (names), .objs, .print_orient,
    .mass_out, .parts_out."""
    doc, PRINTED, POSTS, JACK = m.doc, m.printed, m.posts, m.jack
    HUB_TOP, MARK_UP, MARK_EXP, MARK_IN = (m.mark[k] for k in ("HUB_TOP", "MARK_UP", "MARK_EXP", "MARK_IN"))
    HW_SCREWS, HW, INSERTS_M2 = hardware(POSTS)
    REPORT, FAILS = [], []

    def log(s=""):
        REPORT.append(s)
        print(s)

    def check(name, ok, msg):
        log(f"  [{'OK' if ok else 'FAIL'}] {name}: {msg}")
        if not ok:
            FAILS.append(name)

    objs = {o.Name: o for o in doc.Objects if o.TypeId == "Part::Feature" and not o.Shape.isNull()}
    # c carries what the steps share; a step adds to it the values a later step reads (see its docstring)
    c = SimpleNamespace(FAILS=FAILS, HUB_TOP=HUB_TOP, HW=HW, HW_SCREWS=HW_SCREWS, INSERTS_M2=INSERTS_M2, JACK=JACK,
                        MARK_EXP=MARK_EXP, MARK_IN=MARK_IN, MARK_UP=MARK_UP, POSTS=POSTS, PRINTED=PRINTED,
                        REPORT=REPORT, check=check, doc=doc, log=log, m=m, objs=objs)
    for step in STEPS:
        step(c)
    return SimpleNamespace(report=REPORT, fails=FAILS, objs=objs, print_orient=c.PRINT_ORIENT, mass_out=c.MASS_OUT,
                           parts_out=c.PARTS_OUT)
