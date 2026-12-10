"""Module 4 checks on the document head_parts.build() made. run_checks(m) logs the report and returns the results:

  [1] validity and print size  [2] static interference  [3] seats and load paths, pull screw, spar sockets
  [3b] module 3: L2 spars and the glue stand  [4] Z stroke sweep  [5] touch-down sensor (fin vs opto beam)
  [6] plunger insertion  [7] hose and key paths  [8] overhangs
"""
from types import SimpleNamespace

from FreeCAD import Vector as V

from head_parts import *  # noqa: F401,F403  (the inputs and positions the checks measure against)
from cadlib import box, overhang_scan

ALLOWED = {("V_MGN7_rail_150", "V_MGN7H_carriage"),
           ("V_plunger_body_M10", "V_nut_M10x1_upper"), ("V_plunger_body_M10", "V_nut_M10x1_lower"),   # threads (nut bore = thread Ø)
           ("V_NEMA17_pancake", "V_motor_screws_M3x6"),                                              # screws in the motor's threads
           ("H04_idler_sled", "V_idler_bolt_M5x30"),                                                 # M5 cuts its own thread in the sled
           ("V_20T_pulley", "V_belt_GT2_6_open"), ("V_20T_idler", "V_belt_GT2_6_open")}             # belt teeth in the grooves
SWEEP_OK = {("V_MGN7H_carriage", "V_MGN7_rail_150"), ("V_MGN7H_carriage", "V_bumper_pads")}
PLUNGER_UP = ["H05_fin_collar", "V_plunger_rod", "V_fitting_PC6_M5", "V_cup_bellows_10"]
CAGE_FIX = ["H02_slider_cage", "H07_cage_front_plate", "V_opto_LM393", "V_nut_M10x1_upper", "V_nut_M10x1_lower"]
ROD_IN_BODY = {("V_plunger_rod", "V_plunger_body_M10")}          # the rod slides in the body by design
STACK = ["V_plunger_rod", "V_plunger_body_M10", "V_nut_M10x1_upper", "V_nut_M10x1_lower", "H05_fin_collar", "V_fitting_PC6_M5", "V_cup_bellows_10"]
YR, XR = V(0, 1, 0), V(1, 0, 0)
PRINT_ORIENT = {
    "H01_head_frame": ((YR, 90.0), "rail face on the bed: sockets, pocket and ledge rise from the back; insert holes from the bed"),
    "H02_slider_cage": ((XR, 180.0), "INVERTED: slider top on the bed, cage up; the floor bridges the U; horizontal holes as "
                        "teardrops (apex up in print)"),
    "H03_belt_clamp_plate": ((XR, 90.0), "outer face on the bed, grooves up"),
    "H04_idler_sled": ((YR, -90.0), "plate-side face on the bed"),
    "H05_fin_collar": ((XR, 180.0), "inverted: collar top and fin top on the bed, skirt up"),
    "H06_rail_end_stop": ((YR, 90.0), "plate face on the bed"),
    "H07_cage_front_plate": ((YR, -90.0), "cage face on the bed, standoff and rib up"),
    "H08_glue_stand": ((XR, 180.0), "top face on the bed, walls up"),
}


def run_checks(m):
    """All checks on PartsDoc m. Returns .report (lines), .fails (names), .objs."""
    doc, PRINTED = m.doc, m.printed
    REPORT, FAILS = [], []


    def log(s=""):
        REPORT.append(s)
        print(s)


    def check(name, ok, msg):
        log(f"  [{'OK' if ok else 'FAIL'}] {name}: {msg}")
        if not ok:
            FAILS.append(name)


    objs = {o.Name: o for o in doc.Objects if o.TypeId == "Part::Feature" and not o.Shape.isNull()
            and o.Name != "H08_glue_stand"}                          # the glue stand (a tool) has its own checks [3b]
    log("[1] Validity and print size (A1 working area 240 x 240, height 240):")
    for o in PRINTED:
        s_ = o.Shape
        bb = s_.BoundBox
        side = sorted((bb.XLength, bb.YLength, bb.ZLength))
        ok = s_.isValid() and len(s_.Solids) == 1 and side[2] <= 240.0 and side[1] <= 240.0
        check(f"{o.Name} printable", ok, f"solids {len(s_.Solids)}, valid {s_.isValid()}, box {bb.XLength:.1f} x {bb.YLength:.1f} x "
              f"{bb.ZLength:.1f}, ~{s_.Volume / 1000 * 1.27 * 0.55:.0f} g")

    log("[2] Static interference (slider at the bottom of the stroke; contacts listed are intended):")
    names = list(objs)
    worst = 0.0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in ALLOWED or (b, a) in ALLOWED:
                continue
            sa, sb = objs[a].Shape, objs[b].Shape
            if not sa.BoundBox.intersect(sb.BoundBox):
                continue
            v = sa.common(sb).Volume
            if v > 0.01:
                check(f"{a} x {b}", False, f"interference {v:.2f} mm3")
            worst = max(worst, v)
    check("no interference", worst <= 0.01, f"largest overlap {worst:.3f} mm3 (limit 0.01)")


    def gap(a, b):
        return objs[a].Shape.distToShape(objs[b].Shape)[0]


    log("[3] Seats and load paths (contact = gap <= 0.05 mm):")
    for a, b, what in (("V_MGN7H_carriage", "V_bumper_pads", "carriage end face on the bumper pads (bottom of the stroke)"),
                       ("V_bumper_pads", "H06_rail_end_stop", "pads on the end stop"),
                       ("H06_rail_end_stop", "H01_head_frame", "end stop on the plate face"),
                       ("V_MGN7_rail_150", "H01_head_frame", "rail on the plate face"),
                       ("H02_slider_cage", "V_MGN7H_carriage", "slider on the carriage top"),
                       ("V_nut_M10x1_upper", "H02_slider_cage", "upper nut on the cage floor"),
                       ("V_nut_M10x1_lower", "H02_slider_cage", "lower nut under the cage floor"),
                       ("H05_fin_collar", "V_plunger_rod", "collar on the plunger top"),
                       ("V_fitting_PC6_M5", "H05_fin_collar", "fitting hex on the collar"),
                       ("H07_cage_front_plate", "H02_slider_cage", "front plate on the cage front"),
                       ("V_opto_LM393", "H07_cage_front_plate", "opto PCB on its standoff"),
                       ("V_belt_GT2_6_open", "H02_slider_cage", "belt back on the slider arm"),
                       ("V_belt_GT2_6_open", "H03_belt_clamp_plate", "belt teeth on the clamp plate")):
        g_ = gap(a, b)
        check(f"seat: {what}", g_ <= 0.05, f"{a} to {b}: {g_:.3f} mm")
    sled_bot = (iz - Z.IDLER_TRAVEL - 6.0, iz + Z.IDLER_TRAVEL - 6.0)    # over the idler slot
    tip_ = GZ["plate_z"][0] + PULL_L
    eng_lo, poke = tip_ - sled_bot[1], tip_ - (sled_bot[0] + 12.0)
    check("pull screw engagement over the idler travel", 3.0 <= eng_lo and poke <= 3.0,
          f"M3 x {PULL_L:.0f} from under the ledge: {eng_lo:.1f} mm into the sled at the highest idler (>= 3), the tip {poke:.1f} mm "
          "above the sled top at the lowest (<= 3, free space)")
    sock_bot = GZ["block_x"][0] + Z.SOCKET
    fr_ = objs["H01_head_frame"].Shape
    for sy in (-1, 1):                                                   # bonded length: host material in a 1.5 mm shell
        shell = xcyl(P.cad("socket_16") / 2 + 1.5, GZ["block_x"][0], sock_bot, sy * Y_SP, ZC_SP).cut(
            xcyl(P.cad("socket_16") / 2 + 0.05, GZ["block_x"][0] - 1, sock_bot + 1, sy * Y_SP, ZC_SP))
        frac = shell.common(fr_).Volume / shell.Volume
        check(f"L2 spar socket y {sy * Y_SP:+.0f}", frac >= 0.99, f"{Z.SOCKET:.0f} mm bonded, {frac * 100:.1f} % of the shell in material")

    log("[3b] Module 3: L2 spars and the glue stand (D63):")
    eng_root = ROOT_MOUTH - SPAR_X[0]
    check("L2 spar in the J2 root socket", eng_root >= (ROOT_MOUTH - ROOT_FLOOR) - SPAR_PLAY - 0.5,
          f"cut {SPAR_L:.1f} mm, pushed to the head socket bottom: {eng_root:.1f} of {ROOT_MOUTH - ROOT_FLOOR:.0f} mm in the root, "
          f"{Z.SOCKET:.0f} in the head; {SPAR_X[0] - ROOT_FLOOR:.1f} mm end play at the root floor")
    check("L2 spar heights match (root vs head sockets)", abs(M2J["l2_sock_z"] - ZC_SP) <= 0.05, f"root {M2J['l2_sock_z']:.2f} / head {ZC_SP:.2f}")
    st_ = doc.getObject("H08_glue_stand").Shape
    check("seat: head frame on the glue stand", st_.distToShape(objs["H01_head_frame"].Shape)[0] <= 0.05 and
          st_.common(objs["H01_head_frame"].Shape).Volume <= 0.01, f"stand top at Z {st_.BoundBox.ZMax:.1f} = plate bottom "
          f"{GZ['plate_z'][0]:.1f} (Z above the table), the plate rests flat, so the rail stands vertical")
    hit_ = [n_ for n_ in GLUE_FIXED[1:] if st_.common(objs[n_].Shape).Volume > 0.01]
    check("glue stand clear of the parts on the frame", not hit_, f"{hit_ or 'clear'} (slider not yet mounted while gluing)")

    log("[4] Z stroke sweep (moving head parts vs the fixed head parts, every 5 mm over the stroke):")
    FIXED = [n for n in objs if n not in MOVING and not n.startswith(("V_belt", "V_hose"))]
    STROKE = GZ["C0"][1] - GZ["C0"][0]
    worst_s = (1e9, "")
    for dz in [5.0 * k for k in range(int(STROKE / 5) + 1)]:
        for m_ in MOVING:
            sh = objs[m_].Shape.copy()
            sh.translate(V(0, 0, dz))
            for f_ in FIXED:
                if (m_, f_) in SWEEP_OK or not sh.BoundBox.intersect(objs[f_].Shape.BoundBox):
                    continue
                d_ = sh.distToShape(objs[f_].Shape)[0]
                if d_ < worst_s[0]:
                    worst_s = (d_, f"{m_} vs {f_} at +{dz:.0f}")
    check("Z stroke sweep", worst_s[0] >= 0.5, f"closest {worst_s[0]:.2f} mm ({worst_s[1]}), stroke {STROKE:.0f} mm, limit 0.5")
    top_car = GZ["C0"][1] + RL.L
    check("carriage on the rail at the top", top_car <= GZ["rail_z"][1], f"carriage top {top_car:.1f} vs rail end {GZ['rail_z'][1]:.1f}")

    log("[5] Touch-down sensor (fin vs opto beam over the plunger stroke, D62):")
    fin_ = objs["H05_fin_collar"].Shape
    res = []
    for t_ in (0.0, Z.TRIGGER - 0.5, Z.TRIGGER + 0.5, BUF.stroke):
        sh = fin_.copy()
        sh.translate(V(0, 0, t_))
        res.append(sh.common(BEAM).Volume > 0.01)
    check("beam clear at rest, blocked from the trigger to the end of the stroke", res == [False, False, True, True],
          f"blocked at 0 / {Z.TRIGGER - 0.5:.1f} / {Z.TRIGGER + 0.5:.1f} / {BUF.stroke:.0f} mm of plunger travel: {res}")
    worst_p = (1e9, "")
    for t_ in [0.5 * k for k in range(int(BUF.stroke / 0.5) + 1)]:
        for m_ in PLUNGER_UP:
            sh = objs[m_].Shape.copy()
            sh.translate(V(0, 0, t_))
            for f_ in CAGE_FIX:
                if not sh.BoundBox.intersect(objs[f_].Shape.BoundBox):
                    continue
                d_ = sh.distToShape(objs[f_].Shape)[0]
                if d_ < worst_p[0]:
                    worst_p = (d_, f"{m_} vs {f_} at +{t_:.1f}")
    check("plunger stroke sweep (rod, collar + fin, fitting, cup)", worst_p[0] >= 0.3, f"closest {worst_p[0]:.2f} mm ({worst_p[1]}) "
          "vs the cage, front plate, opto, nuts")
    side_ = min(abs(Z.FIN_T / 2 - OPTO.slot / 2), Z.FIN_SLOT / 2 - Z.FIN_T / 2)
    check("fin in its guide and fork slots", Z.FIN_SLOT / 2 - Z.FIN_T / 2 >= 0.25 and OPTO.slot / 2 - Z.FIN_T / 2 >= 1.0,
          f"guide {Z.FIN_SLOT:.1f} / fork {OPTO.slot:.1f} for a {Z.FIN_T:.1f} mm fin: {Z.FIN_SLOT / 2 - Z.FIN_T / 2:.2f} / "
          f"{OPTO.slot / 2 - Z.FIN_T / 2:.2f} mm a side")

    log("[6] Plunger insertion from the cage front (bench-assembled: cup, plunger, both nuts, collar + fin, fitting):")
    hits_i = []
    for dx in [2.0 * k for k in range(1, 26)]:
        for m_ in STACK:
            sh = objs[m_].Shape.copy()
            sh.translate(V(dx, 0, 0))
            v_ = sh.common(objs["H02_slider_cage"].Shape).Volume
            if v_ > 0.01:
                hits_i.append(f"{m_} at +{dx:.0f} ({v_:.1f} mm3)")
    check("plunger stack slides in from the front", not hits_i, f"overlaps on the way in (front plate and opto off; the nuts slide on the "
          f"floor faces): {hits_i[:3] or 'none'}")
    nut_rot = hexprism(BUF.nut_af, C0 + ST["thread_top"] - BUF.nut_h, C0 + ST["thread_top"], QX, 0)
    nut_rot.rotate(V(QX, 0, 0), V(0, 0, 1), 12.0)
    check("upper nut held by the cage walls", nut_rot.common(objs["H02_slider_cage"].Shape).Volume > 0.5,
          "turned 12 deg the nut runs into a side wall, so it cannot turn while the lower nut is tightened")

    log("[7] Hose and key paths:")
    hose_ = objs["V_hose_PU_4_6"].Shape
    hit_h = [n for n in ("H02_slider_cage", "H05_fin_collar", "H07_cage_front_plate") if hose_.common(objs[n].Shape).Volume > 0.01]
    check("hose path up through the slider", not hit_h, f"PU 4/6 from the fitting through the Ø{Z.HOSE_HOLE:.0f} hole: hits {hit_h or 'nothing'}")
    for y_h, z_h in CAR_SCREWS:
        key = xcyl(0.75, XS1 + CAR_CLAMP + HEAD2[1] + 0.2, XS1 + 80, y_h, z_h)
        hit = [n for n in objs if n not in ("V_hose_PU_4_6",) and key.common(objs[n].Shape).Volume > 0.01]
        check(f"key path: carriage screw y {y_h:+.0f} z {z_h - C0:+.1f}", not hit, f"1.5 mm key from the front: {hit or 'clear'}")
    for z_h in CLAMP_SCREW_Z:
        key = ycyl(1.25, Y_TIPS - 4.0 - HEAD3[1] - 60, Y_TIPS - 4.0 - HEAD3[1] - 0.2, CLAMP_SCREW_X, z_h)
        hit = [n for n in objs if key.common(objs[n].Shape).Volume > 0.01]
        check(f"key path: belt clamp screw z {z_h - C0:+.0f}", not hit, f"2.5 mm key from -y (slider at the bottom): {hit or 'clear'}")

    log("[8] Overhangs in the print orientation:")
    OVH_MAX = P.PRINT["overhang_max"]
    OVH = dict(run=P.PRINT["overhang_run"], bridge_span=P.PRINT["bridge_span"])
    for o in PRINTED:
        rot_, note_ = PRINT_ORIENT[o.Name]
        sh_ = o.Shape.copy()
        big_, tot_, rows_ = overhang_scan(sh_, rot_, **OVH)
        check(f"{o.Name} overhangs", big_ <= OVH_MAX, f"{note_}: largest {big_:.1f} mm2 (limit {OVH_MAX:.0f})")

    log(f"\nRESULT: {'ALL CHECKS PASS' if not FAILS else 'FAIL: ' + ', '.join(FAILS)}")
    return SimpleNamespace(report=REPORT, fails=FAILS, objs=objs)
