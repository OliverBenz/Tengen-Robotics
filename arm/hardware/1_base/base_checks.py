"""Module 1 checks on the document base_parts.build() made. Checks(m).run() logs the report and counts the failures:

  [1] static interference   [2] J1 sweep between the hard stops   [3] home-cam window
  [4] minimum gaps (rotating-to-stationary >= 1.5, Y13d), load-path contacts (gap <= 0.05, E24), hex-key paths
  [5] insertion paths (rotor up through both rings with the sanded band)   [6] print size / validity, overhangs
  [7] hard stops      [8] single source (j1_v4.GEO), stack, poka-yoke

Every check can fail (E18): the allowances below are name-prefix pairs, capped by volume where a screw sits in a vendor
thread, so a part in the wrong place still shows up.
"""
import json
import math
import os

import Part
from FreeCAD import Vector as V

from base_parts import *  # noqa: F401,F403  (the inputs and positions the checks measure against; sets sys.path)
from base_parts import ARROW_R, arrow_tool, arrow_up, dog
import j1_v3  # noqa: E402
from cadlib import box, cyl, overhang_scan_many, overhang_selftest, par_map, ring

CAP_CAR = 1.05 * math.pi * 1.5 ** 2 * MG_.car_thread
CAP_MOT = 1.05 * math.pi * 1.5 ** 2 * JDM.NEMA_M3_DEPTH
CAP_RAIL = 1.05 * math.pi * ((M3_HEAD[0] / 2) ** 2 * M3_HEAD[1] + 1.5 ** 2 * (MG_.rail_h - MG_.rail_cb[1]))
ALLOWED = [
    ("V_6807", "P10"), ("V_6807", "P03"), ("V_6807_upper", "P17"), ("V_Al_tube", "P03"), ("V_Al_tube", "X_Q01"),
    ("V_spring", "P17"), ("V_spring", "P19"), ("P20", "P03"), ("P20", "P19"),
    ("P10", "P01"), ("V_sleeve", "P10"), ("V_screw_housing", "V_sleeve"), ("V_screw_housing", "P01"), ("V_screw_housing", "P10"),
    ("V_screw_stopblock", "P01"), ("V_screw_stopblock", "P16"), ("P16", "P01"),
    # deck (j1cad G9, j1cad2 H8): screws in vendor threads / rail holes (not modelled), each capped at the volume a screw of
    # the right length can take (shank to the thread depth; rail: head in the counterbore + shank through the rail)
    ("V_scr_car_cage", "V_MGN9H_cage", CAP_CAR), ("V_scr_car_hanger", "V_MGN9H_hanger", CAP_CAR),
    ("V_scr_motor", "V_M1_NEMA17", CAP_MOT), ("V_scr_rail", "V_MGN9_rail", CAP_RAIL),
    ("V_padpin", "V_pad"), ("V_padpin", "P16"), ("V_pad", "P16"),
    ("P01_top_plate", "P02_base_shell"), ("P01_top_plate", "P07_home_switch_bracket"), ("P02_base_shell", "P08_clamp_lug"),
    ("V_belt_stage1", "P05_"), ("V_belt_stage1", "V_M1_pulley"), ("V_belt_stage2", "P05_"), ("V_belt_stage2", "P03"),
    ("V_home_switch", "P07"), ("V_home_switch_KW11", "V_home_switch_lever"), ("P18", "P16"), ("V_screw_M3x8_anchor", "P18"), ("V_screw_M3x8_anchor", "P16"),
    # glue-rib seats: CAD rib tips drawn into the ring / pin by the coupon DELTA (they print clear, D66), capped
    ("V_608_deck", "P05b_cage", P.RIB_TIP_CAP), ("V_608_deck", "P05c_foot", P.RIB_TIP_CAP),
]
RIB_SEATS = {("V_6807_lower", "P10_J1_housing_v4"), ("V_6807_upper", "P10_J1_housing_v4"), ("V_608_deck_upper", "P05b_cage"), ("V_608_deck_lower", "P05c_foot")}
PUL, HOU, PP = "P03_J1_rotor_120T_GT2_15", "P10_J1_housing_v4", "P05_intermediate_pulley_pair"


def allowed(a, b, v=0.0):
    """Name-prefix pairs; an entry with a third value allows at most that common volume (mm³), so a screw that is too
    long or in the wrong part still fails (j1cad2 H8)."""
    for e in ALLOWED:
        p, q = e[0], e[1]
        if (a.startswith(p) and b.startswith(q)) or (a.startswith(q) and b.startswith(p)):
            return len(e) < 3 or v <= e[2]
    return False


def key_paths():
    """Hex-key paths: (name, key cylinder[, name prefixes of the parts not yet fitted at that assembly step])."""
    KEYPATH = []
    for k, (grp, u_, y_, zh, clamp, eng, step) in enumerate(DS):
        # 2.5 mm hex key straight down from the head, at its step (later parts absent; bench: plate upside down)
        KEYPATH.append((f"deck_{grp}_{k}", dcyl(1.4, zh - M3_HEAD[1] - 60.0, zh - M3_HEAD[1] - 0.5, u_, y_),
                        DECK_ABSENT[step]))
    for t_ in (-8.5, 8.5):
        px_ = V(*at(R18, A18), 0) + V(*polar(t_, A18 + 90.0), 0)
        KEYPATH.append((f"anchor_{int(t_ + 10)}", Part.makeCylinder(1.0, 25.0, V(px_.x, px_.y, Z["stop_block"][0] - 4.0 - 1.0), V(0, 0, -1))))   # 2 mm key from below
    for a, top in HSCREWS:
        KEYPATH.append((f"screw_{int(a)}", Part.makeCylinder(2.0, 25.0, top + V(0, 0, -1.0), V(0, 0, 1))))   # 2.5 mm key straight down
    return KEYPATH


# worker code for par_map (runs in separate FreeCAD processes): one J1 pose, one cam pose, one insertion step
SWEEP_SRC = """
def fn(S, C, j1):
    h_, rot = [], {}
    for rn, sn in C["pairs"]:
        if rn not in rot:
            rot[rn] = S[rn].copy()
            rot[rn].rotate(V(0, 0, 0), V(0, 0, 1), -j1)
        s_ = rot[rn]
        if not s_.BoundBox.intersect(S[sn].BoundBox):
            continue
        v = s_.common(S[sn]).Volume
        if v > 0.05 and not (sn.startswith("V_home_switch_lever") and j1 <= C["j1_lo"] + 6):
            h_.append((j1, rn, sn, v))
    return h_
"""
CAM_SRC = """
def fn(S, C, j1):
    s_ = S["rot"].copy()
    s_.rotate(V(0, 0, 0), V(0, 0, 1), -j1)
    return bool(s_.BoundBox.intersect(S["lev"].BoundBox) and s_.common(S["lev"]).Volume > 0.01)
"""
INS_SRC = """
def fn(S, C, it):
    i, k = it
    t = S["p%d" % i].copy()
    t.translate(V(*C["dir"][i]) * k)
    h = S["h%d" % i]
    return t.common(h).Volume if t.BoundBox.intersect(h.BoundBox) else 0.0
"""
# print orientation and overhang scan (review j1cad G8): rotation applied before printing, supports allowed or not, note.
# Supports: None, or a Z band (above the bed, print frame) where tree supports go; down-facing area outside it still counts
# (j1cad2 H1). Thresholds from params.PRINT (bridge_span, overhang_run, overhang_max).
XR = V(1, 0, 0)
PRINT_ORIENT = {
    "P01_top_plate": (None, False, "as modelled, underside on the bed"),
    "P02_base_shell": (None, False, "upright, floor on the bed"),
    "P10_J1_housing_v4": ((XR, 180.0), (10.0, 14.0), "inverted: the seating face prints as a top face (flat, B14); supports under the "
                          "flange top only (washers bear on the brass sleeves)"),
    "P16_stop_block": (None, False, "as modelled"),
    "P03_J1_rotor_120T_GT2_15": (None, False, "upright, hub down"),
    "P17_pusher_ring": ((XR, 180.0), False, "inverted: body on the bed, foot up"),
    "P19_spring_plate": (None, False, "as modelled"),
    "P20_collar_nut_M34": (None, False, "flat"),
    "P05_intermediate_pulley_pair": (None, False, "upright, 90T bottom flange on the bed"),
    "P05b_cage": (None, (42.0, 47.0), "upright, wall bottom on the bed; tree supports from the bed under the arm only (not a functional face)"),
    "P05c_foot": (None, False, "upright, underside on the bed"),
    "P06_motor_hanger": (None, False, "upright, floor on the bed"),
    "P07_home_switch_bracket": (None, False, "as modelled"),
    "P08_clamp_lug": (None, False, "as modelled"),
    "P18_bundle_anchor": (None, False, "as modelled"),
    "P23_knob": ((V(0, 1, 0), 90.0), False, "standing on an end face (either way: the nut pocket and bore are vertical)"),
    "P21_tool_nut_spanner": ((XR, 180.0), False, "flat, key teeth up"),
    "P22_tool_split_clip": (None, False, "flat"),
    "P24_tool_shaft_setting_cup": (None, False, "upright"), "P25_tool_feeler_fork": (None, False, "flat"),
    "P26_tool_spring_gauge": (None, False, "flat"), "P27_tool_jig_pad": (None, False, "flat"), "P28_tool_plate_leg": (None, False, "upright"),
    "P29_tool_weigh_bracket": (None, False, "flat"),
    "P29b_tool_weigh_hook": ((XR, 90.0), False, "on its side (12 mm face on the bed): layers along the hook, not across it"),
}
BRIDGE_MAX = P.PRINT["overhang_max"]
OVH = dict(run=P.PRINT["overhang_run"], bridge_span=P.PRINT["bridge_span"])
IR_MIN = 0.5                                        # j1deck D15: rotating inner-ring face to stationary printed parts


class Checks:
    """The checks of module 1 on PartsDoc m. run() logs each check; .report holds the lines, .fails the failures;
    .ovh_jobs (parts in print orientation) and .over (stall overtravel, deg) are kept for the export."""

    def __init__(self, m):
        self.m, self.doc = m, m.doc
        self.report, self.fails = [], 0
        self.objs = [o for o in m.doc.Objects if o.TypeId == "Part::Feature" and o not in m.tools]
        self.static = [o for o in self.objs if o not in m.rotor and not o.Name.startswith(("V_belt_stage2", "V_6807"))]
        self.ovh_jobs, self.over = {}, 0.0

    def log(self, s=""):
        print(s)
        self.report.append(s)

    def gap(self, a, b):
        return self.doc.getObject(a).Shape.distToShape(self.doc.getObject(b).Shape)[0]

    def run(self):
        log = self.log
        hz0, hz1 = G4["housing_z"]
        log("=" * 78)
        log("Module 1 (base + J1), design v4.2 checks (D56)")
        log(f"Drivetrain: stage 1 {Z1A}T->{Z1B}T belt {BELT1} mm C {C1:.1f}; stage 2 {Z2A}T->{Z2B}T GT2-15 belt {BELT2} mm C {C2:.1f}; ratio {Z1B/Z1A*Z2B/Z2A:.1f}:1")
        log(f"J1: Al tube Ø{G4['tube_od']} × {G4['tube_t']} Z {G4['tube_z'][0]:.1f}..{G4['tube_z'][1]:.1f} ({G4['tube_z'][1]-G4['tube_z'][0]:.1f} mm), 6807 at "
            f"{G4['lo_brg_z']} / {G4['up_brg_z']}, rotor {G4['rotor_z'][0]:.1f}..{G4['rotor_z'][1]:.1f}, {N_SP} springs at r {G4['spring_r']}, housing {hz0:.0f}..{hz1:.0f}")
        for check in (self.interference, self.sweep, self.home_cam, self.gaps, self.insertion, self.print_size,
                      self.hard_stops, self.single_source):
            self.fails += check()
        fails = self.fails
        log("")
        log(f"RESULT: {'ALL CHECKS PASS' if fails == 0 else f'{fails} FAIL(S)'}")

        log("    pull rods (info, not a check: lengths come from j1deck_v1.screw(), D17): " + ", ".join(f"{k} {v:.0f} mm" for k, v in ROD_L.items()))
        return self

    def interference(self):
        """[1] no two bodies overlap, except the allowed pairs."""
        log, objs = self.log, self.objs
        hits = []
        for i, a in enumerate(objs):
            for b in objs[i + 1:]:
                if not a.Shape.BoundBox.intersect(b.Shape.BoundBox):
                    continue
                v = a.Shape.common(b.Shape).Volume
                if v > 0.05 and not allowed(a.Name, b.Name, v):
                    hits.append((a.Name, b.Name, v))
        log(f"\n[1] Static interference ({len(objs)} bodies): " + ("NONE" if not hits else f"{len(hits)} hits"))
        for a, b, v in hits:
            log(f"    ! {a} x {b}: {v:.2f} mm3")
        return len(hits)

    def sweep(self):
        """[2] the rotating bodies clear every stationary one over the whole J1 range."""
        log, doc, static, ROTOR, fails = self.log, self.doc, self.static, self.m.rotor, 0
        sweep_hits = []
        angles = [STOPS[0] + 1.0] + [J1_RANGE[0] + i * 5.0 for i in range(int((J1_RANGE[1] - J1_RANGE[0]) / 5) + 1)] + [STOPS[1] - 1.0]
        # exact prefilter (speed): a rotating part never leaves the cylinder r <= its largest radius, Z within its extent; a static
        # part that does not enter that cylinder cannot collide at any angle, so its 45 per-angle booleans are skipped
        SWEEP_PAIRS = set()
        for ro in ROTOR:
            bb_ = ro.Shape.BoundBox
            r_env = math.hypot(max(abs(bb_.XMin), abs(bb_.XMax)), max(abs(bb_.YMin), abs(bb_.YMax)))
            env = cyl(r_env + 0.01, bb_.ZMin - 0.01, bb_.ZMax + 0.01)
            for so in static:
                if allowed(ro.Name, so.Name) or not env.BoundBox.intersect(so.Shape.BoundBox):
                    continue
                if env.common(so.Shape).Volume > 0.05:
                    SWEEP_PAIRS.add((ro.Name, so.Name))
        pairs_ = sorted(SWEEP_PAIRS)
        sh_ = {n: doc.getObject(n).Shape for pr_ in pairs_ for n in pr_}
        for h_ in par_map(SWEEP_SRC, sh_, angles, ctx={"pairs": pairs_, "j1_lo": J1_RANGE[0]}):   # poses in parallel, exact
            sweep_hits += [tuple(x) for x in h_]
        log(f"[2] J1 sweep {STOPS[0]+1:.0f}, {J1_RANGE[0]:.0f}..{J1_RANGE[1]:.0f} (5 deg), {STOPS[1]-1:.0f} deg ({len(angles)} poses): "
            + ("NO COLLISION" if not sweep_hits else f"{len(sweep_hits)} hits"))
        for h in sweep_hits[:20]:
            log(f"    ! J1 {h[0]:.0f}: {h[1]} x {h[2]}: {h[3]:.2f} mm3")
        fails += len(sweep_hits)
        return fails

    def home_cam(self):
        """[3] the cam presses the home switch lever just below the J1 soft limit."""
        log, doc, fails = self.log, self.doc, 0
        rot_o = doc.getObject("P03_J1_rotor_120T_GT2_15")
        lev_o = doc.getObject("V_home_switch_lever")
        cam_angles = [J1_RANGE[0] + i for i in range(-8, int(J1_RANGE[1] - J1_RANGE[0]) + 1)]
        trig = [j1 for j1, on_ in zip(cam_angles, par_map(CAM_SRC, {"rot": rot_o.Shape, "lev": lev_o.Shape}, cam_angles)) if on_]
        cam_ok = bool(trig) and J1_RANGE[0] + 2 <= max(trig) <= J1_RANGE[0] + 8 and min(trig) <= J1_RANGE[0] - 3
        fails += not cam_ok
        log(f"[3] Home cam presses the lever for J1 in [{min(trig) if trig else '-'} .. {max(trig) if trig else '-'}] deg -> {'OK' if cam_ok else 'CHECK'}")
        return fails

    def gaps(self):
        """[4] minimum gaps, load-path contacts, hex-key paths."""
        log, doc, objs, gap, fails = self.log, self.doc, self.objs, self.gap, 0
        KEYPATH = key_paths()
        log("[4] Minimum gaps (J1 = 0); rotating-to-stationary >= 1.5 (review Y13d, G4):")
        for a, b, need in ((PUL, HOU, 1.5), (PUL, "P16_stop_block", 1.5), ("X_Q01_interface_stub", HOU, 1.5), ("X_Q01_interface_stub", f"V_screw_housing_M4x{SCREW_M4['housing']}_25", 1.5),
                           (TUBE_N, HOU, 0.5), ("P17_pusher_ring", HOU, 1.5), ("P19_spring_plate", HOU, 1.5), ("P20_collar_nut_M34", "X_Q01_interface_stub", 0.9),
                           ("P19_spring_plate", "X_Q01_interface_stub", 0.9), ("V_spring_0", "P03_J1_rotor_120T_GT2_15", 1.0), (PUL, "P01_top_plate", 1.5),
                           (PUL, "P07_home_switch_bracket", 1.0), (PUL, "P02_base_shell", 2.0), ("V_belt_stage2_GT2_15", "P07_home_switch_bracket", 2.0),
                           ("V_belt_stage2_GT2_15", HOU, 2.0), ("V_belt_stage2_GT2_15", "P16_stop_block", 2.0), ("V_belt_stage2_GT2_15", "P01_top_plate", 2.0),
                           (PP, "P05b_cage", 1.0), (PP, "P05c_foot", 1.0), (PP, "P06_motor_hanger", 1.0), (PP, "P01_top_plate", 1.0), (PP, "P02_base_shell", 2.0),
                           ("V_belt_stage1", "P05b_cage", 2.0), ("V_belt_stage2_GT2_15", "P05b_cage", 2.0), ("V_belt_stage1", "P05c_foot", 1.0),
                           ("V_belt_stage1", "P06_motor_hanger", 1.0), ("V_M1_NEMA17", "P02_base_shell", 1.0), ("V_shaft_8g6x60", "P02_base_shell", 0.5),
                           ("P05b_cage", "P02_base_shell", 1.0), ("P05c_foot", "P02_base_shell", 0.5), ("P06_motor_hanger", "P02_base_shell", 1.0),
                           ("P05b_cage", "P01_top_plate", 0.4), ("P06_motor_hanger", "P01_top_plate", 0.4), ("P05b_cage", "P06_motor_hanger", 2.0),
                           ("V_MGN9H_cage", "V_MGN9H_hanger", 2.0 * STOP + 1.0), ("V_MGN9_rail_150", "P02_base_shell", 1.0), ("V_MGN9_rail_150", "P16_stop_block", 1.0),
                           ("V_MGN9_rail_150", HOU, 2.0), ("V_M1_connector", "P01_top_plate", 1.0), ("V_M1_connector", "P06_motor_hanger", 1.0),
                           ("P23_knob_hanger", "V_M1_NEMA17", JDM.KNOB_CLR), ("P23_knob_cage", "P01_top_plate", JDM.KNOB_CLR), ("P23_knob_hanger", "P01_top_plate", JDM.KNOB_CLR),
                           ("P23_knob_cage", "P23_knob_hanger", 2.0 * STOP + JDM.FINGER), ("P05b_cage", HOU, 2.0), ("P05b_cage", "P16_stop_block", 2.0),
                           (HOU, "P16_stop_block", 2.0),
                           (PUL, "P18_bundle_anchor", 1.5), ("V_belt_stage2_GT2_15", "P18_bundle_anchor", 2.0), (PP, "P18_bundle_anchor", 2.0),
                           ("V_bundle_hose_wires", "P18_bundle_anchor", 0.5), (TUBE_N, "V_bundle_hose_wires", 2.0), ("V_bundle_hose_wires", "P02_base_shell", 0.05), ("V_bundle_hose_wires", "P07_home_switch_bracket", 3.0),
                           ("V_bundle_hose_wires", "P05c_foot", 3.0), ("V_bundle_hose_wires", "P05b_cage", 3.0), ("V_bundle_hose_wires", PP, 3.0)):
            g_ = gap(a, b)
            ok = g_ >= need
            fails += not ok
            log(f"    {a:30s} <-> {b:28s} {g_:6.2f} mm  (need >= {need}) {'OK' if ok else 'TOO SMALL'}")
        log("    load-path contacts (gap <= 0.05, E24):")
        for a, b in (("V_6807_lower", PUL), ("V_6807_upper", "P17_pusher_ring"), ("V_6807_lower", HOU), ("V_6807_upper", HOU),
                     ("P20_collar_nut_M34", "P19_spring_plate"), ("V_spring_0", "P17_pusher_ring"), ("V_spring_0", "P19_spring_plate"),
                     (HOU, "P01_top_plate"), ("V_608_deck_upper", "P05b_cage"), ("V_608_deck_lower", "P05c_foot"), ("P05c_foot", "P05b_cage"),
                     ("V_608_deck_upper", PP), ("V_washer8_lower", "V_608_deck_lower"),
                     ("V_MGN9H_cage", "P05b_cage"), ("V_MGN9H_hanger", "P06_motor_hanger"), ("V_MGN9_rail_150", "P01_top_plate"),
                     ("V_MGN9H_cage", "V_MGN9_rail_150"), ("V_M1_NEMA17", "P06_motor_hanger"),
                     ("V_spring_tension_cage", "P01_top_plate"), ("V_spring_tension_cage", "V_washer9021_M4_cage"), ("V_washer9021_M4_cage", "P23_knob_cage"),
                     ("V_spring_tension_hanger", "P06_motor_hanger"), ("V_spring_tension_hanger", "V_washer9021_M4_hanger"), ("V_washer9021_M4_hanger", "P23_knob_hanger")):
            g_ = gap(a, b)
            v_ = doc.getObject(a).Shape.common(doc.getObject(b).Shape).Volume       # a contact, not an interpenetration (j1cad G9)
            ok = g_ <= 0.05 and v_ < (P.RIB_TIP_CAP if (a, b) in RIB_SEATS else 0.05)
            fails += not ok
            log(f"    {a:30s} <-> {b:28s} {g_:6.3f} mm, overlap {v_:5.2f} mm³  {'CONTACT' if ok else ('OPEN' if g_ > 0.05 else 'SUNK IN')}")
        log("    hex-key paths (housing/stop-block screws: 2.5 mm key straight down, before Q01 is glued; deck pulls are turned by hand on P23 knobs):")
        for nm, kp, *absent_ in KEYPATH:
            hit = [o.Name for o in objs if not o.Name.startswith(("V_screw", "X_Q01", "V_bundle") + (absent_[0] if absent_ else ()))
                   and o.Shape.BoundBox.intersect(kp.BoundBox) and kp.common(o.Shape).Volume > 0.05]
            fails += bool(hit)
            log(f"      {nm:12s}: {'free' if not hit else 'BLOCKED by ' + ', '.join(hit)}")
        return fails

    def insertion(self):
        """[5] every part can come out of its neighbours along its assembly direction."""
        log, doc, fails = self.log, self.doc, 0
        log("[5] Assembly insertion paths:")
        INSERT = [(PUL, "P01_top_plate", V(0, 0, -1), 80),                          # the rotor comes from below into plate + housing (K1)
                  ("V_M1_connector", "P01_top_plate", -YD, PLUG_OUT), ("V_M1_connector", "P06_motor_hanger", -YD, PLUG_OUT),   # unplug (D3)
                  ("V_6807_lower", HOU, V(0, 0, -1), 30), ("V_6807_upper", HOU, V(0, 0, 1), 30), (HOU, "P01_top_plate", V(0, 0, 1), 60),
                  ("P16_stop_block", "P01_top_plate", V(0, 0, -1), 30), (TUBE_N, PUL, V(0, 0, -1), 110),
                  (PUL, HOU, V(0, 0, -1), 70), (PUL, "V_6807_lower", V(0, 0, -1), 70), (PUL, "V_6807_upper", V(0, 0, -1), 70),
                  ("P17_pusher_ring", PUL, V(0, 0, 1), 25), ("P19_spring_plate", PUL, V(0, 0, 1), 25),
                  (PUL, "P16_stop_block", V(0, 0, -1), 70), (PUL, "P02_base_shell", V(0, 0, -1), 0),
                  ("V_608_deck_upper", "P05b_cage", V(0, 0, -1), 20), ("V_608_deck_lower", "P05c_foot", V(0, 0, 1), 20),
                  ("P05c_foot", "P05b_cage", V(0, 0, -1), 20), (PP, "P05b_cage", V(0, 0, -1), 60), ("V_shaft_8g6x60", "P05b_cage", V(0, 0, -1), 70),
                  ("P05b_cage", "P01_top_plate", V(0, 0, -1), 40), ("P06_motor_hanger", "P01_top_plate", V(0, 0, -1), 40),
                  ("P18_bundle_anchor", "P16_stop_block", V(0, 0, -1), 40), ("P18_bundle_anchor", PUL, V(0, 0, -1), 40), ("V_M1_NEMA17", "P06_motor_hanger", V(0, 0, 1), 60),
                  # B-20: the 310 loop is on the 120T band before the rotor goes up; it rides with the rotor (out = down), clear of
                  # the housing and the plate; the bundle and P18 come after it, so the loop is never captured
                  ("V_belt_stage2_GT2_15", HOU, V(0, 0, -1), 70), ("V_belt_stage2_GT2_15", "P01_top_plate", V(0, 0, -1), 70)]
        INS_SH, INS_ITEMS, INS_DIR = {}, [], []
        for i_, (part, seat, dirv, travel) in enumerate(INSERT):                      # every step of every path at once
            ps = doc.getObject(part).Shape
            if part == PUL:                                                             # the upper band is sanded to the ring bore first
                ps = ps.cut(ring(FIT["band_sand"] / 2 + 1, B7["d"] / 2 - 0.01, *G4["up_brg_z"]))
                ps = ps.cut(cyl(TH.d / 2 + 1, Z["neck"][0], Z["thread"][1] + 1)).fuse(cyl((TH.d - TH.c_male) / 2, Z["neck"][0], Z["thread"][1]))   # thread -> crest envelope (OCC booleans on the helix are unreliable, T25)
            INS_SH[f"p{i_}"], INS_SH[f"h{i_}"] = ps, doc.getObject(seat).Shape
            INS_DIR.append((dirv.x, dirv.y, dirv.z))
            INS_ITEMS += [(i_, k) for k in range(1, int(travel) + 1)]
        INS_V = par_map(INS_SRC, INS_SH, INS_ITEMS, ctx={"dir": INS_DIR})
        INS_WORST = {}
        for (i_, k), v_ in zip(INS_ITEMS, INS_V):
            INS_WORST[i_] = max(INS_WORST.get(i_, 0.0), v_)
        for i_, (part, seat, dirv, travel) in enumerate(INSERT):
            worst = INS_WORST.get(i_, 0.0)
            if (part, seat) in RIB_SEATS:
                worst = 0.0 if worst <= P.RIB_TIP_CAP else worst                      # rib tips print clear (D66)
            fails += worst >= 0.05
            if travel:
                log(f"    {part:28s} out of {seat:28s} along {('+Z' if dirv.z > 0 else '-Z') if abs(dirv.z) > 0.99 else f'({dirv.x:+.2f}, {dirv.y:+.2f}, {dirv.z:+.2f})'}: {'free' if worst < 0.05 else f'BLOCKED ({worst:.1f} mm3)'}")
        log("    deck order (j1cad G2; glue session before: 608 outer rings into cage and foot, pulley pair on the shaft in its setting cup): "
            f"1 rail on the plate underside, {len(RAIL_HOLES)} × M3x{SCREW_L['rail']} (slide the carriages clear); 2 cage and hanger on their "
            f"carriages, 8 × M3x{SCREW_L['car_cage']}, motor into the hanger 4 × M3x{SCREW_L['motor']}; 3 shaft + pair up into the upper 608 "
            f"(top 3 mm of the shaft glued), belts looped; 4 foot onto the shaft end, 2 × M3x{SCREW_L['foot']} into the wall inserts; "
            "5 rods, springs, washers, knobs above the plate")
        log("    order (j1_v4 sec. 3, review m1final K1/K3): housing into the plate first (3 × M4); outer rings glued into the housing with the "
            "plate upright (upper) and upside down (lower); tube glued into the rotor; 310 loop on the 120T; rotor hub-down on the table, lower band "
            "glued, plate + housing lowered over it onto the P28 legs; cassette over the collar, nut on to contact, cassette screws and clips out, "
            "nut 1/4 turn to flush; stop block from below; "
            "Q01 glued onto the tube top on the jig pads (module 2)")
        return fails

    def print_size(self):
        """[6] every printed part fits the A1 bed as one valid solid, has a print orientation and no unsupported
        overhang."""
        log, PRINTED, fails = self.log, self.m.printed, 0
        log("[6] Printed parts vs A1 bed (240 x 240 x 240):")
        for o in PRINTED:
            bb = o.Shape.BoundBox
            dims = sorted((bb.XLength, bb.YLength, bb.ZLength), reverse=True)
            ok = dims[0] <= 240 and dims[1] <= 240 and dims[2] <= 240 and o.Shape.isValid() and len(o.Shape.Solids) == 1
            fails += not ok
            log(f"    {o.Name:30s} {bb.XLength:6.1f} x {bb.YLength:6.1f} x {bb.ZLength:5.1f}   vol {o.Shape.Volume/1000:6.1f} cm3  "
                f"~{o.Shape.Volume/1000*1.27*0.55:4.0f} g  {'OK' if ok else 'FAIL'}  solids={len(o.Shape.Solids)} valid={o.Shape.isValid()}")
        log(f"    PETG total (55 % effective density): ~{sum(o.Shape.Volume for o in PRINTED)/1000*1.27*0.55:.0f} g; printed parts: {len(PRINTED)}")
        for nm_, big_, want_, ok_ in overhang_selftest():                     # the scan must see what it is meant to see (E18)
            fails += not ok_
            log(f"    overhang_scan self-test: {nm_}: {big_:.0f} mm² ({'overhang' if want_ else 'prints'} expected)  {'OK' if ok_ else 'FAIL'}")
        log(f"    print orientation and overhangs (down-facing > 44°, off a wall > {OVH['run']} mm, not a bridge ≤ {OVH['bridge_span']:.0f} mm; "
            f"largest face outside the support band <= {BRIDGE_MAX:.0f} mm²):")
        OVH_JOBS = {}
        for o in PRINTED:
            key = next((k for k in PRINT_ORIENT if o.Name.startswith(k)), None)
            if key is not None:
                sh_ = o.Shape.copy()
                if key == "P23_knob":                                         # knob axis along u: lay it on its outer face
                    sh_.rotate(V(0, 0, 0), V(0, 0, 1), -ANG_U)
                OVH_JOBS[o.Name] = (sh_, PRINT_ORIENT[key][0])
        OVH_RES = dict(zip(OVH_JOBS, overhang_scan_many(list(OVH_JOBS.values()), **OVH)))   # all parts in parallel
        for o in PRINTED:
            key = next((k for k in PRINT_ORIENT if o.Name.startswith(k)), None)
            if key is None:
                fails += 1
                log(f"    {o.Name:30s} no print orientation stated  FAIL")
                continue
            rot_, sup_, note_ = PRINT_ORIENT[key]
            big_, tot_, rows_ = OVH_RES[o.Name]
            if sup_:                                                          # supported faces must lie in the band; the rest counts
                rows_ = [r_ for r_ in rows_ if not sup_[0] <= r_[1] <= sup_[1]]
                big_, tot_ = (rows_[0][0] if rows_ else 0.0), sum(a_ for a_, _ in rows_)
            ok_ = big_ <= BRIDGE_MAX
            fails += not ok_
            log(f"    {o.Name:30s} {note_}: largest {big_:6.1f} mm² (at {rows_[0][1] if rows_ else 0:5.1f} above the bed), total {tot_:6.1f} mm²"
                f"{f' outside the support band Z {sup_[0]:.0f}–{sup_[1]:.0f}' if sup_ else ''}  {'OK' if ok_ else 'OVERHANG'}")
        self.ovh_jobs = OVH_JOBS
        return fails

    def hard_stops(self):
        """[7] the dog meets the pads (not the block) at the stops; nothing else collides at the stall overtravel."""
        log, doc, static, ROTOR, fails = self.log, self.doc, self.static, self.m.rotor, 0
        DOG = dog()
        log("[7] Hard stops (dog vs pads and block):")
        x_pad = j1_v3.stop_worst_deflection()
        over = math.degrees(x_pad / PAD_R[0])
        BLOCK = doc.getObject("P16_stop_block").Shape
        for j1, name, want_touch in ((STOPS[0] + 0.5, "V_pad_lo", False), (STOPS[0] - 1.0, "V_pad_lo", True),
                                     (STOPS[1] - 0.5, "V_pad_hi", False), (STOPS[1] + 1.0, "V_pad_hi", True)):
            s_ = DOG.copy()
            s_.rotate(V(0, 0, 0), V(0, 0, 1), -j1)
            pd_ = doc.getObject(name).Shape
            d = s_.distToShape(pd_)[0]
            touch = d < 1e-6 and s_.common(pd_).Volume > 0.0
            good = touch == want_touch
            fails += not good
            log(f"    J1 {j1:+6.1f}: dog {'compresses' if touch else 'clear of'} {name} (gap {d:.2f} mm) -> {'OK' if good else 'FAIL'}")
        for j1 in (STOPS[0] - over, STOPS[1] + over):
            s_ = DOG.copy()
            s_.rotate(V(0, 0, 0), V(0, 0, 1), -j1)
            d = s_.distToShape(BLOCK)[0]
            log(f"    J1 {j1:+6.1f} (worst pad deflection {x_pad:.1f} mm): dog to block face {d:.2f} mm -> {'OK' if d >= 0.5 else 'FAIL'}")
            fails += not (d >= 0.5)
        # whole rotor at the stall overtravel (review j1cad G13, D54): the larger of the j1_v3 pad deflection and the j1_v4 stall
        # overtravel (results/j1_v4.json 'stop_overtravel'); only the dog may press into its pad there
        OVER_V4 = json.load(open(os.path.join(ROOT, "analysis", "results", "j1_v4.json")))["values"]["stop_overtravel"]["value"]
        OVER = max(over, OVER_V4)
        ot_hits = []
        for j1 in (STOPS[0] - OVER, STOPS[1] + OVER):
            for ro in ROTOR:
                s_ = ro.Shape.copy()
                s_.rotate(V(0, 0, 0), V(0, 0, 1), -j1)
                for so in static:
                    if allowed(ro.Name, so.Name) or (ro.Name.startswith("P03") and so.Name.startswith("V_pad")) \
                            or not s_.BoundBox.intersect(so.Shape.BoundBox):
                        continue
                    v = s_.common(so.Shape).Volume
                    if v > 0.05:
                        ot_hits.append((j1, ro.Name, so.Name, v))
        fails += len(ot_hits)
        log(f"    whole rotor at the stall overtravel J1 {STOPS[0] - OVER:+.1f} / {STOPS[1] + OVER:+.1f} (j1_v4 {OVER_V4:.1f}°, pad deflection "
            f"{over:.1f}°): " + ("no collision -> OK" if not ot_hits else f"{len(ot_hits)} hits -> FAIL"))
        for h in ot_hits[:10]:
            log(f"    ! J1 {h[0]:.1f}: {h[1]} x {h[2]}: {h[3]:.2f} mm3")
        pz_ = doc.getObject("V_pad_hi").Shape.BoundBox
        ok_cov = DOG.BoundBox.ZMin <= pz_.ZMin and DOG.BoundBox.ZMax >= pz_.ZMax - 0.3
        fails += not ok_cov
        log(f"    dog Z {DOG.BoundBox.ZMin:.2f}..{DOG.BoundBox.ZMax:.2f} covers pad Z {pz_.ZMin:.2f}..{pz_.ZMax:.2f} -> {'OK' if ok_cov else 'FAIL'}")
        self.over = OVER
        return fails

    def single_source(self):
        """[8] the stack matches j1_v4.GEO and j1deck_v1.GEO; inserts sit in material; poka-yoke; screw threads."""
        log, doc, objs, fails = self.log, self.doc, self.objs, 0
        log("[8] Single source, stack and details:")
        IR_GAP = min(dcyl(JDM.RING_I_OD / 2, *JD[k], uI).cut(dcyl(4.0, JD[k][0] - 1, JD[k][1] + 1, uI)).distToShape(doc.getObject(n).Shape)[0]
                     for k in ("up608_z", "lo608_z") for n in ("P05b_cage", "P05c_foot"))
        TILT_J1D = json.load(open(os.path.join(ROOT, "analysis", "results", "j1deck_v1.json")))["values"]["tilt"]["value"]
        _cage = doc.getObject("P05b_cage").Shape
        _zr = JD["relief_z1"] + 0.1
        POST_ROOT_A = _cage.common(dbox(pI[0], pI[1], -PH, PH, _zr, _zr + 0.01)).Volume / 0.01
        _shaft, _shell = doc.getObject("V_shaft_8g6x60").Shape, doc.getObject("P02_base_shell").Shape
        SHAFT_STOP_GAP = [_shaft.translated(U * (k_ * (JDM.TRAVEL + JDM.SLOT_EXTRA)) + V(0, 0, -JDM.SHAFT_SET)).distToShape(_shell)[0]
                          for k_ in (-1, 1)]
        log(f"    rail holes from GEO: {len(RAIL_HOLES)} at pitch {MG_.pitch:.0f}, first/last {RAIL_HOLES[0] - JD['rail_u'][0]:.1f} / "
            f"{JD['rail_u'][1] - RAIL_HOLES[-1]:.1f} mm from the rail ends (assumed; the builder measures the real rail before P01, j1cad2 H6)")
        # D3: plug and cable clear of the fixed parts at both slide stops (the motor rides on the hanger slide)
        _D3 = [(n_, k_ * STOP, doc.getObject(m_).Shape.translated(U * (k_ * STOP)).distToShape(doc.getObject(n_).Shape)[0])
               for m_ in ("V_M1_connector", "V_M1_cable_envelope") for k_ in (-1, 1)
               for n_ in ("P01_top_plate", "P02_base_shell", "P16_stop_block", "P18_bundle_anchor", "V_bundle_hose_wires", "V_MGN9_rail_150")]
        D3_MIN = min(_D3, key=lambda t: t[2])
        checks8 = [
            *[(f"M4 {g_} screw at {a_:.0f} deg: {e_:.1f} mm of thread in the insert hole, tip {d_ - e_:.1f} mm above its bottom "
               f"(>= {INS_ENG4[0]:.0f}, >= 0.2; m1final K2)", INS_ENG4[0] <= e_ <= d_ - 0.2) for g_, a_, e_, d_ in M4_TIPS],
            (f"motor plug and cable vs fixed parts at both slide stops: worst {D3_MIN[2]:.2f} mm ({D3_MIN[0]} at {D3_MIN[1]:+.2f}) >= 1.0 (D3)",
             D3_MIN[2] >= 1.0),
            ("rotor hub top = lower inner ring bottom (rotor position by contact)", abs(Z["hub"][1] - G4["lo_brg_z"][0]) < 1e-6),
            ("pusher foot = upper inner ring top", abs(G4["pusher_foot"][0] - G4["up_brg_z"][1]) < 1e-6),
            ("tube bond = pulley band (j1_v4 tube_bond)", abs(Z["cam"][0] - G4["tube_bond"][0]) < 1e-6 and abs(Z["hub"][1] - G4["tube_bond"][1]) < 1e-6),
            ("Q01 socket blind SOCKET_RELIEF above the tube top", abs(G4["q01_socket_ceiling"] - G4["tube_z"][1] - j1_v4.SOCKET_RELIEF) < 1e-6),
            ("collar nut top = collar top (flush)", abs(G4["nut_z"][1] - G4["rotor_z"][1]) < 1e-6),
            ("hub OD < 6807 inner land (clear of the seal)", G4["hub_od"] < B7["land_i"]),
            ("pusher foot on the inner ring only (foot OD < inner land)", 2 * G4["foot_r"][1] < B7["land_i"]),
            ("rotor above the lower band passes the 6807 bore (thread, mid, lower rib tips)", max(TH.d - TH.c_male, G4["rotor_mid_od"], BI_TIP) < B7["d"]),
            ("upper band printed oversize (material to sand)", FIT["band_sand"] - P.COMP_ASSUMED["boss"] - P.PRINT["boss_scatter"] > B7["d"]),
            ("collar flats above the thread root (keys bite on full material)", KEY_X > TH.d / 2 - 0.6134 * TH.p),
            ("cassette screws between pockets (18 deg off)", all(min(abs((a - b + 180) % 360 - 180) for b in SP_ANG) > 17.9 for a in CAS_ANG)),
            ("cassette screws not 3-fold symmetric (E13)", not any(sorted((b + m) % 360 for b in CAS_ANG) == sorted(CAS_ANG) for m in range(1, 360))),
            ("M4 insert in the plate (5.7) <= 15 − 1", P.INSERT["M4"].L <= Z["plate_t"] - 1.0),
            ("M4 insert in the stop block <= block height − 1", P.INSERT["M4"].L <= Z["stop_block"][1] - Z["stop_block"][0] - 1.0),
            ("housing bolt pattern not rotationally symmetric (E13)", not any(sorted((b + m) % 360 for b in HB_ANG) == sorted(HB_ANG) for m in range(1, 360))),
            (f"608 inner-ring faces clear of the cage and foot (D15 section): {IR_GAP:.2f} mm >= {IR_MIN}", IR_GAP >= IR_MIN),
            ("deck from j1deck_v1.GEO: stage-1 band, 30T band = 120T band, motor face", Z["st1"] == JD["st1_z"] and tuple(JD["st2_z"]) == tuple(Z["st2"]) and Z["motor_face"] == JD["motor_face"]),
            ("deck belt line and rail side from GEO (ANG_U, y_dir = ANG_U - 90)", ANG_U == JD["ang_u"] and abs(JD["y_dir"] - (ANG_U - 90.0)) < 1e-9),
            (f"cage post root: full post section at the relief ceiling Z {JD['relief_z1'] + 0.1:.1f}: {POST_ROOT_A:.0f} of "
             f"{JDM.POST[0] * JDM.POST[1]:.0f} mm² (j1cad2 H2)", POST_ROOT_A >= 0.99 * JDM.POST[0] * JDM.POST[1]),
            (f"deck shaft vs the shell floor pocket at both hard stops, worst set: {min(SHAFT_STOP_GAP):.2f} mm >= ROT_GAP {JDM.ROT_GAP} "
             "(j1cad2 H5)", min(SHAFT_STOP_GAP) >= JDM.ROT_GAP - 0.01),
            (f"stage-1 misalignment: shaft tilt {TILT_J1D:.2f} + hanger tilt {HB_TILT * 1000:.2f} mrad <= 1/4 deg (j1deck D12)", TILT_J1D + HB_TILT * 1000 <= JDM.TILT_MAX * 1000),
        ]
        plate_s = doc.getObject("P01_top_plate").Shape
        # E15 on the deck inserts (j1cad G7): a 2 mm ring round every insert hole lies in its part's material
        INSERT_SITES = [("P01_top_plate", dpt(ru, JDM.RAIL_Y), Z["shell_top"] + 0.2, Z["shell_top"] + P.INSERT["M3"].L) for ru in RAIL_HOLES] + \
                       [("P05b_cage", dpt(fu, fy), fz1 + 0.2, fz1 + P.INSERT["M3"].L) for (fu, fy) in FOOT_SCREWS]
        for nm_, pt_, z0_, z1_ in INSERT_SITES:
            shell_ = ring(FIT["insert_m3"] / 2 + 2.0, FIT["insert_m3"] / 2, z0_, z1_, pt_.x, pt_.y)
            frac_ = shell_.common(doc.getObject(nm_).Shape).Volume / shell_.Volume
            checks8.append((f"M3 insert in {nm_} at ({pt_.x:.0f}, {pt_.y:.0f}): 2 mm ring in material {frac_ * 100:.0f} % (E15)", frac_ > 0.97))
        for a in HB_ANG + SB_ANG:
            r_ = R_HB if a in HB_ANG else SB_BOLT_R
            sx_, sy_ = at(r_, a)
            shell_ = ring(FIT["insert_m4"] / 2 + 2.0, FIT["insert_m4"] / 2, Z["shell_top"] + 1, Z["plate_top"] - 1, sx_, sy_)
            checks8.append((f"hole at {a:.0f} deg r {r_:.0f}: 2 mm ring in plate material (E15)", shell_.common(plate_s).Volume / shell_.Volume > 0.97))
        ARROW_TOOL, ARROW_UP, ARROW_IN = arrow_tool(), arrow_up(), self.m.arrow_in
        _ra, _rb = ARROW_R
        _ad = ARROW_TOOL.common(box(-500, 500, -500, 500, Z["plate_top"] - 1, Z["plate_top"]))
        _cov = [o.Name for o in objs if ARROW_UP.common(o.Shape).Volume > 0.01]
        checks8.append((f"glue alignment arrow at {ARROW_A:.0f} deg from +X (L1 at 90 - J1 {P.ARM['glue_j1']:.0f} = {90 - P.ARM['glue_j1']:.0f}, + Q01 mark {P.ARM['q01_mark_ang']:.0f}), "
                        f"r {_ra:.0f}..{_rb:.0f}: 0.8 deep in material ({ARROW_IN:.1f} of {_ad.Volume:.1f} mm³), seen from above "
                        f"{'free' if not _cov else 'covered by ' + ', '.join(_cov)}", abs(ARROW_IN - _ad.Volume) < 0.01 and not _cov))
        for nm, ok in checks8:
            fails += not ok
            log(f"    {nm}: {'OK' if ok else 'FAIL'}")
        return fails
