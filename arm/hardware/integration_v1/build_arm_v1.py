"""v1.0 integration model of the whole machine (D42): base v3.3 + L1/J2 + L2 + front Z head + trays + board.

Run inside FreeCAD (after hardware/1_base/J1_Base.FCStd exists):
    Run (from arm/): freecadcmd -c "import runpy; runpy.run_path('hardware/integration_v1/build_arm_v1.py', run_name='__main__')"

Interface fidelity: real-sized solids with bearings, motors, belts and fasteners that matter for clearance and
mass; no teeth, ribs or fit tuning. Module 1 is imported as built (v3.3, frozen).

Checks (report -> check_report.txt):
  [1] interface consistency with module 1 (flange top Z, PCD, bore)
  [2] collisions over the workspace: every target (std + envelope grids, tray picks, bins, stow) at cup-down and
      cup-up, plus J1 sweeps at fixed J2; moving groups vs base, environment and each other, with a clearance margin
  [3] Z head: stroke reaches the lowest stone (thin board) and clears the highest obstacle; parts above the board
  [4] base interior: electronics, pump, valve, ballast and the J1 clock-spring cable cavity are free of module 1 parts
  [5] cable/hose routes: bore fill at J1/J2, twist length or clock-spring capacity
  [6] print size of the new printed parts
Exports hardware/integration_v1/mass_props.json (mass, CG, inertia per moving group) for analysis/arm_v1.py.

Frames: world = J1 axis on the table (module 1 frame), +Y toward the human. L1 / L2 frames: joint axis, x along
the link, Z absolute. Pose: t1 from +X (layout convention), t2 elbow angle (sign +1).
"""
import json
import math
import os
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # arm/
HERE = os.path.join(ROOT, "hardware", "integration_v1")
for p in (os.path.join(ROOT, "hardware", "lib"), os.path.join(ROOT, "analysis")):
    if p not in sys.path:
        sys.path.insert(0, p)
import fresh
fresh.forget_inputs()                        # a GUI session keeps old modules: load params, cadlib and the calculations again
import cadlib
import params as P
import drivetrain
from cadlib import box, cyl, ring, gt2_pd

DOC = "GoArm_v1"
A = P.ARM
M = P.MASS
L1, L2 = A["L1"], A["L2"]
REPORT = []


def log(s=""):
    REPORT.append(s)
    print(s)


# ---------------------------------------------------------------- drivetrain (single source)
DT = drivetrain.design()
J2S1 = DT["J2 stage 1 (M2 -> intermediate, on L1 tail)"]
J2S2 = DT["J2 stage 2 (intermediate -> J2 hub, along L1)"]
X_INT2 = L1 - J2S2[3]
X_M2 = X_INT2 - J2S1[3]


def xcyl(r, x0, x1, y, z):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def ycyl(r, y0, y1, x, z):
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))


def tube_x(ro, ri, x0, x1, y, z):
    return xcyl(ro, x0, x1, y, z).cut(xcyl(ri, x0 - 1, x1 + 1, y, z))


def belt_band(xa, ra, xb, rb, z0, z1, t=1.2):
    """Closed belt around two pulleys on the x axis (pitch radii ra, rb), as a thin band."""
    outer = cadlib.hull_belt(V(xa, 0, 0), V(xb, 0, 0), ra + t / 2, rb + t / 2, z0, z1, thick=t)
    return outer


# ---------------------------------------------------------------- body registry
# group: base (fixed), J1 (rotor parts moving with L1), L1, L2, ZQ (moving with the Z slider), ENV (board, trays, table)
BODIES = []


class Body:
    def __init__(self, name, shape, group, kind, mass=None, infill=0.4, color=(0.7, 0.7, 0.7), module="", note=""):
        self.name, self.shape, self.group, self.kind = name, shape, group, kind
        self.infill, self.color, self.module, self.note = infill, color, module, note
        self.mass = mass if mass is not None else self.auto_mass()

    def auto_mass(self):
        v = self.shape.Volume
        if self.kind == "printed":
            shell = min(v, self.shape.Area * 1.2 / 2)      # 3 walls / 5 top-bottom layers ~ 1.2 mm on both faces of every wall
            return M["rho_petg"] * (shell + self.infill * (v - shell))
        if self.kind == "steel":
            return M["rho_steel"] * v
        if self.kind == "alu":
            return 2.7e-6 * v
        if self.kind == "env":
            return 0.0
        raise ValueError(self.name)


def add(name, shape, group, kind, **kw):
    b = Body(name, shape, group, kind, **kw)
    BODIES.append(b)
    return b


COL = dict(petg=(0.95, 0.55, 0.15), l2=(0.25, 0.6, 0.9), head=(0.2, 0.7, 0.3), steel=(0.6, 0.6, 0.65),
           motor=(0.2, 0.2, 0.2), belt=(0.1, 0.1, 0.1), alu=(0.8, 0.8, 0.85), env=(0.86, 0.68, 0.38),
           tray=(0.55, 0.3, 0.6), elec=(0.1, 0.5, 0.2), keep=(0.9, 0.1, 0.1))

# ================================================================ module 1 (imported as built, v3.3)
TOOLS = ("P11_", "P12_", "P15_", "V_tram_post", "V_dial_gauge")
ROTATING = ("P03_", "P04_", "V_dowel4x10", "V_M4x20", "V_plunger", "V_springs6", "V_setscrew")
VENDOR_MASS = {"V_51108": M["51108"], "V_6808": M["6808"], "V_608": M["608"], "V_M1_NEMA17": M["NEMA17"],
               "V_M1_pulley_20T": M["pulley20T"], "V_home_switch_KW11": M["switch"], "V_home_switch_lever": 0.0002,
               "V_pad": None, "V_belt_stage1": 0.240 * M["belt6_per_m"], "V_belt_stage2": 0.310 * M["belt6_per_m"]}
INFILL_M1 = {"P01": 0.4, "P02": 0.2, "P03": 1.0, "P04": 1.0, "P10": 1.0, "P13": 1.0, "P14": 1.0, "P05": 0.6,
             "P06": 0.4, "P07": 0.5, "P08": 0.6, "P09": 1.0}

src_path = os.path.join(ROOT, "hardware", "1_base", "J1_Base.FCStd")
opened_here = "J1_Base" not in App.listDocuments()
src = App.openDocument(src_path) if opened_here else App.getDocument("J1_Base")
m1_names = []
for o in src.Objects:
    if not hasattr(o, "Shape") or o.Shape.isNull() or o.Shape.Volume <= 0 or o.Name in ("Printed", "Vendor", "Belts"):
        continue
    if o.Name.startswith(TOOLS):
        continue
    grp = "J1" if o.Name.startswith(ROTATING) else "base"
    if o.Name.startswith("P"):
        pid = o.Name.split("_")[0][:3]
        add(o.Name, o.Shape.copy(), grp, "printed", infill=INFILL_M1.get(pid, 0.4), color=COL["petg"], module="M1")
    else:
        key = [k for k in VENDOR_MASS if o.Name.startswith(k)]
        mass = VENDOR_MASS[key[0]] if key else None
        if key and key[0] == "V_pad":
            mass = o.Shape.Volume * M["rho_rubber"]
        add(o.Name, o.Shape.copy(), grp, "steel", mass=mass, color=COL["steel"], module="M1")
    m1_names.append(o.Name)
if opened_here:
    App.closeDocument("J1_Base")
flange = [b for b in BODIES if b.name.startswith("P04_")][0]
rotor = [b for b in BODIES if b.name.startswith("P03_")][0]

# J1-rotating bodies are modelled at J1 = 0 (arm along +Y = t1 90 deg). Bring them into the L1 frame (arm along +x).
for b in BODIES:
    if b.group == "J1":
        b.shape.rotate(V(0, 0, 0), V(0, 0, 1), -90.0)

# ================================================================ module 2: L1 + J2 (L1 frame)
z_if = A["if_z"]
az0, az1 = A["adapter_z"]
b2z0, b2z1 = A["belt2_z"]
b1z0, b1z1 = A["belt1_z"]
fl = A["pulley_flange"]
r100, r30 = gt2_pd(J2S2[1]) / 2, gt2_pd(J2S2[0]) / 2
r72, r20 = gt2_pd(J2S1[1]) / 2, gt2_pd(J2S1[0]) / 2
sy, sz = A["spar1_y"], A["spar1_z"]
sx0, sx1 = A["spar1_x"]

# L1 adapter: disc on the J1 flange + two spar-socket blocks beside the stage-2 belt + tail plate
adapter = cyl(A["adapter_d"] / 2, az0, az1)
for s in (-1, 1):
    adapter = adapter.fuse(box(-35.0, 45.0, s * 18.0 if s > 0 else -42.0, 42.0 if s > 0 else -18.0, az1, sz + 9.0))
adapter = adapter.fuse(box(A["tail_x"][0], -20.0, -34.0, 34.0, az0, az0 + 6.0))                  # tail plate Z 113-119
for s in (-1, 1):                                                                                  # tail side walls
    adapter = adapter.fuse(box(A["tail_x"][0], -35.0, s * 28.0 if s > 0 else -34.0, 34.0 if s > 0 else -28.0, az0, A["m2_face"]))
adapter = adapter.fuse(box(A["tail_x"][0], X_INT2 + 20.0, -34.0, 34.0, A["m2_face"] - 6.0, A["m2_face"]))   # motor + axle top plate (above the 608 hub)
for s in (-1, 1):
    adapter = adapter.cut(xcyl(8.15, -40.0, 50.0, s * sy, sz))                                        # spar sockets
adapter = adapter.cut(cyl(9.0, az0 - 1, az1 + 1))                                                     # cable bore over the J1 bore
adapter = adapter.cut(box(0.0, 50.0, -9.0, 9.0, az0 + 1.5, az1 - 1.5))                                 # cable channel start
adapter = adapter.cut(cyl(4.3, az0 - 1, A["m2_face"] + 1, X_INT2, 0))                                  # M8 axle
adapter = adapter.cut(cyl(11.0, A["m2_face"] - 7, A["m2_face"] + 1, X_M2, 0))                          # M2 boss
add("Q01_L1_adapter_tail", adapter, "L1", "printed", infill=0.6, color=COL["petg"], module="M2",
    note="bolted to the J1 flange (PCD 80); carries the spars, the J2 intermediate and M2")

# spars
for s in (-1, 1):
    add(f"V_L1_spar_{'L' if s > 0 else 'R'}", tube_x(8.0, 7.0, sx0, sx1, s * sy, sz), "L1", "alu",
        mass=(sx1 - sx0) / 1000 * M["Al16x1_per_m"], color=COL["alu"], module="M2")
# bulkheads at the 1/3 points
for xb in (100.0, 200.0):
    bk = box(xb - 4, xb + 4, -sy - 10, sy + 10, sz - 12, sz + 10)
    bk = bk.cut(box(xb - 5, xb + 5, -14, 14, sz - 13, b2z1 + 2.5))   # belt window
    for s in (-1, 1):
        bk = bk.cut(xcyl(8.15, xb - 5, xb + 5, s * sy, sz))
    add(f"Q02_L1_bulkhead_{int(xb)}", bk, "L1", "printed", infill=0.6, color=COL["petg"], module="M2")
# cable channel under the stage-2 belt (U-section)
cz0, cz1 = A["cable_z"]
ch = box(A["cable_x0"], L1 - A["clock_r"] + 2, -10.0, 10.0, cz0, cz1).cut(box(A["cable_x0"] - 1, L1, -8.8, 8.8, cz0 + 1.2, cz1 + 1))
add("Q03_L1_cable_channel", ch, "L1", "printed", infill=1.0, color=COL["petg"], module="M2")

# J2 housing block (stationary on L1): skirt around the lower thrust + web with the 6807 + spar sockets
hbx0, hbx1, by_, bz0 = A["j2_block"]
web0, web1 = A["j2_web"]
hb = box(hbx0, hbx1, -by_ / 2, by_ / 2, bz0, web1)
hb = hb.cut(cyl(28.0, bz0 - 1, web0, L1, 0))            # lower 51107 + rotor shoulder clearance
hb = hb.cut(cyl(22.0, web0 - 1, web1 + 1, L1, 0))       # 6807 seat region (plain cut; seat detail later)
for s in (-1, 1):
    hb = hb.cut(xcyl(8.15, hbx0 - 1, sx1, s * sy, sz))                    # blind spar sockets (end before the bearing)
add("Q04_J2_housing", hb, "L1", "printed", infill=1.0, color=COL["petg"], module="M2")
# J2 clock-spring cable cavity cover (hangs under the 100T, on L1)
cz_0, cz_1 = A["clock_z"]
ck = ring(A["clock_r"] + 2.0, A["clock_r"], cz_0, cz_1, L1, 0).fuse(cyl(A["clock_r"] + 2.0, cz_0, cz_0 + 1.5, L1, 0))
ck = ck.fuse(box(L1 - A["clock_r"] - 2, L1 - 25.0, -10.0, 10.0, cz_0, cz_1))
add("Q05_J2_cable_drum", ck, "L1", "printed", infill=1.0, color=COL["petg"], module="M2",
    note="clock-spring cavity: the cable bundle makes ~1 loose turn here (J2 +27..+165 deg)")
# J2 bearings (stationary reference: L1)
lt0, lt1 = A["j2_lo_thrust"]
ut0, ut1 = A["j2_up_thrust"]
add("V_J2_51107_lower", ring(26.0, 17.5, lt0, lt1, L1, 0), "L1", "steel", mass=M["51107"], color=COL["steel"], module="M2")
add("V_J2_51107_upper", ring(26.0, 17.5, ut0, ut1, L1, 0), "L1", "steel", mass=M["51107"], color=COL["steel"], module="M2")
add("V_J2_6807", ring(23.5, 17.5, web0 + 2.5, web0 + 9.5, L1, 0), "L1", "steel", mass=M["6807"], color=COL["steel"], module="M2")
# J2 intermediate: 30T + 72T compound on an M8 axle with 2 x 608
hz0, hz1 = A["inter_hub"]
inter = cyl(r30 - 0.3, b2z0 - 0.5, b2z1 + 0.5, X_INT2, 0).fuse(cyl(r30 + 2.0, b2z0 - fl - 0.5, b2z0 - 0.5, X_INT2, 0))
inter = inter.fuse(cyl(r30 + 2.0, b2z1 + 0.5, b1z0 - 0.5, X_INT2, 0))
inter = inter.fuse(cyl(r72 - 0.3, b1z0 - 0.5, b1z1 + 0.5, X_INT2, 0)).fuse(cyl(r72 + 2.0, b1z1 + 0.5, hz0, X_INT2, 0))
inter = inter.fuse(cyl(13.5, hz0, hz1, X_INT2, 0))
inter = inter.cut(cyl(11.0, hz1 - 14.0, hz1 + 1, X_INT2, 0)).cut(cyl(4.3, 0, 300, X_INT2, 0))   # 2 x 608 from the top; cantilevered 30T below
add("Q06_J2_intermediate_72T_30T", inter, "L1", "printed", infill=0.6, color=COL["petg"], module="M2")
add("V_J2_M8_axle", cyl(4.0, az0 - 4, A["m2_face"] + 6, X_INT2, 0), "L1", "steel", color=COL["steel"], module="M2")
add("V_J2_608_pair", cyl(11.0, hz1 - 14.0, hz1, X_INT2, 0).cut(cyl(4.0, 0, 300, X_INT2, 0)),
    "L1", "steel", mass=2 * M["608"], color=COL["steel"], module="M2")
# M2 (shaft down) + 20T
add("V_M2_NEMA17", box(X_M2 - 21.15, X_M2 + 21.15, -21.15, 21.15, A["m2_face"], A["m2_face"] + 48.0), "L1", "steel",
    mass=M["NEMA17"], color=COL["motor"], module="M2")
add("V_M2_pulley_20T", cyl(8.0, b1z0 - 1, b1z1 + 7, X_M2, 0), "L1", "steel", mass=M["pulley20T"], color=COL["steel"], module="M2")
# belts
add("V_J2_belt_stage1_202", belt_band(X_M2, r20, X_INT2, r72, b1z0, b1z1), "L1", "steel", mass=0.202 * M["belt6_per_m"],
    color=COL["belt"], module="M2")
add("V_J2_belt_stage2_852_9mm", belt_band(X_INT2, r30, L1, r100, b2z0, b2z1), "L1", "steel", mass=0.852 * M["belt9_per_m"],
    color=COL["belt"], module="M2")
# cables + hose along L1 (lumped in the channel)
add("V_L1_cables_hose", box(A["cable_x0"] + 1, L1 - 45.0, -6.0, 6.0, cz0 + 1.5, cz0 + 7.5), "L1", "steel",
    mass=0.6 * (3 * M["cable_per_m"] + M["hose_per_m"]), color=COL["belt"], module="M2")

# ================================================================ module 2/3: J2 rotor (moves with L2), L2 frame
# 100T pulley + spigot (integral, inserted from below), L2 flange joined by dowels (D32 pattern)
r2 = cyl(r100 - 0.3, b2z0 - 0.5, b2z1 + 0.5).fuse(cyl(r100 + 2.0, b2z0 - fl - 0.5, b2z0 - 0.5)).fuse(cyl(r100 + 2.0, b2z1 + 0.5, lt0))
r2 = r2.fuse(cyl(17.45, lt0, ut1)).cut(cyl(9.0, 0, 300))
add("Q07_J2_rotor_100T", r2, "L2", "printed", infill=1.0, color=COL["l2"], module="M3")
f0, f1 = A["l2_flange"]
s2y, s2z = A["spar2_y"], A["spar2_z"]
s2x0, s2x1 = A["spar2_x"]
hub = cyl(A["l2_flange_d"] / 2, f0, f1).fuse(box(-35.0, 45.0, -s2y - 10, s2y + 10, f0, s2z + 10))
for s in (-1, 1):
    hub = hub.cut(xcyl(8.15, -40.0, 50.0, s * s2y, s2z))
hub = hub.cut(cyl(9.0, f0 - 1, s2z + 11))
add("Q08_L2_flange_hub", hub, "L2", "printed", infill=1.0, color=COL["l2"], module="M3")
for s in (-1, 1):
    add(f"V_L2_spar_{'L' if s > 0 else 'R'}", tube_x(8.0, 7.0, s2x0, s2x1, s * s2y, s2z), "L2", "alu",
        mass=(s2x1 - s2x0) / 1000 * M["Al16x1_per_m"], color=COL["alu"], module="M3")
hp = A["head_plate"]
endb = box(225.0, hp[0], -s2y - 10, s2y + 10, s2z - 10, s2z + 11)
for s in (-1, 1):
    endb = endb.cut(xcyl(8.15, 220.0, hp[0] - 4, s * s2y, s2z))
add("Q09_L2_end_block", endb, "L2", "printed", infill=0.6, color=COL["l2"], module="M3")
add("V_L2_cables_hose", box(40.0, 225.0, -5.0, 5.0, s2z + 10, s2z + 14), "L2", "steel",
    mass=0.35 * (2 * M["cable_per_m"] + M["hose_per_m"]), color=COL["belt"], module="M3")

# ================================================================ module 4: front Z head (L2 frame)
plate = box(*hp)
plate = plate.cut(xcyl(6.0, hp[0] - 1, hp[1] + 1, A["pinion_y"], A["pinion_z"]))           # pinion hub passes the plate
add("Q10_head_plate", plate, "L2", "printed", infill=0.6, color=COL["head"], module="M4")
rx = A["rail_x"]
rz0 = A["rail_z0"]
rail_h, rail_w, car_h, car_w, car_L = 4.8, 7.0, 8.0, 17.0, 30.8      # MGN7 rail / MGN7H carriage (datasheet)
add("V_head_MGN7_rail", box(rx, rx + rail_h, -rail_w / 2, rail_w / 2, rz0, rz0 + A["rail_L"]), "L2", "steel",
    mass=A["rail_L"] / 1000 * M["MGN7_rail_per_m"], color=COL["steel"], module="M4")
# 28BYJ-48: shaft along x through the plate, body behind; shaft offset 8 mm from the body centre
py, pz = A["pinion_y"], A["pinion_z"]
yo = 8.0 if py < 0 else -8.0                                          # body centre 8 mm off the shaft, toward the plate centre
byj = xcyl(14.0, hp[0] - 19.0 - 1.0, hp[0] - 1.0, py + yo, pz).fuse(box(hp[0] - 2.0, hp[0], py + yo - 3.5, py + yo + 3.5, pz - 21.0, pz + 21.0))
add("V_head_28BYJ48", byj, "L2", "steel", mass=M["28BYJ"], color=COL["motor"], module="M4")
pin = xcyl(A["pinion_pd"] / 2 + 1.0, rx + car_h, rx + car_h + 6.0, py, pz).fuse(xcyl(5.0, hp[0], rx + car_h, py, pz))
add("Q11_head_pinion", pin, "L2", "printed", infill=1.0, color=COL["head"], module="M4")
add("V_head_Z_switch", box(rx, rx + 10.0, 12.0, 22.0, rz0 + A["rail_L"] - 2.0, rz0 + A["rail_L"] + 8.0), "L2", "steel",
    mass=M["switch"], color=COL["motor"], module="M4")


def zq_shapes(c0):
    """Moving Z parts (L2 frame) with the carriage bottom at Z c0."""
    out = {}
    out["V_head_MGN7H_carriage"] = box(rx, rx + car_h, -car_w / 2, car_w / 2, c0, c0 + car_L)
    sl = box(rx + car_h, rx + car_h + 6.0, -10.0, 10.0, c0, c0 + A["slider_L"])
    ry0 = -11.5 if A["pinion_y"] < 0 else 10.0
    sl = sl.fuse(box(rx + car_h, rx + car_h + 6.0, ry0, ry0 + 1.5, c0 + 5.0, c0 + A["slider_L"]))      # rack teeth band (pinion side)
    out["Q12_head_slider_rack"] = sl
    qx = A["cup_axis_x"]
    hold = box(rx + car_h + 6.0, qx + 6.0, -8.0, 8.0, c0, c0 + 14.0).cut(cyl(4.2, c0 - 1, c0 + 15, qx, 0))
    out["Q13_head_quill_holder"] = hold
    tip = c0 - A["cup_drop"]
    out["V_head_quill_tube"] = cyl(4.0, tip + 12.0, c0 + 14.0, qx, 0).cut(cyl(2.5, tip, c0 + 20, qx, 0))
    out["V_head_bellows_cup"] = cyl(7.0, tip, tip + 12.0, qx, 0)
    return out


C0_LOW = A["rail_z0"]                        # carriage at the bottom: cup tip at C0_LOW - cup_drop
for k, s in zq_shapes(C0_LOW).items():
    kind = "printed" if k.startswith("Q") else "steel"
    mass = {"V_head_MGN7H_carriage": M["MGN7H"], "V_head_bellows_cup": M["cup"]}.get(k)
    add(k, s, "ZQ", kind, mass=mass, infill=1.0, color=COL["head"] if kind == "printed" else COL["steel"], module="M4")
add("V_head_hose_cables", box(hp[0] - 25.0, hp[0], -10.0, 0.0, 200.0, 205.0), "L2", "steel",
    mass=0.15 * (2 * M["cable_per_m"] + M["hose_per_m"]), color=COL["belt"], module="M4")

# ================================================================ base interior: electronics, pump, valve, ballast (world)
ELEC = [
    ("E1_controller_PCB", box(28.0, 98.0, -176.0, -76.0, 6.0, 31.0), M["controller"], "Pico 2 + 2 TMC2209 + ULN2003 + MOSFETs on a 100 x 70 board (long side along y), 25 mm tall incl. standoffs; right-rear bay"),
    ("E2_vacuum_pump", box(28.0, 98.0, -72.0, -48.0, 6.0, 36.0), M["pump"], "12 V micro diaphragm pump on rubber feet (reference pump: size to confirm); right bay"),
    ("E3_valve", box(-105.0, -65.0, -30.0, -5.0, 6.0, 46.0), M["valve"], "3-way solenoid valve, vents the cup; left-front bay"),
    ("E4_DC_jack", box(55.0, 70.0, -186.8, -176.8, 40.0, 55.0), 0.005, "panel jack body inside the rear wall, above the PCB (needs a Ø8 wall hole: v3.4)"),
]
BALLAST = [
    ("E5_ballast_rear_L", box(-88.0, -12.0, -175.0, -163.0, 4.5, 60.0)),
    ("E6_ballast_front_R", box(24.0, 106.0, -28.0, 33.5, 4.5, 16.5)),
]
for n, s, m, note in ELEC:
    add(n, s, "base", "steel", mass=m, color=COL["elec"], module="M1-int", note=note)
for n, s in BALLAST:
    add(n, s, "base", "steel", color=(0.35, 0.35, 0.35), module="M1-int", note="steel ballast (flat bar / cut Ø10 rods), bonded or screwed to the floor")
CLOCK1 = cyl(40.0, 5.0, 43.0)                                                        # J1 clock-spring cable cavity under the rotor (P05 reaches r 46.5)
KEEP = [("K_J1_clock_spring", CLOCK1)]

# ================================================================ environment (world)
LAY = dict(d=95.0, board_std=(424.0, 455.0), grid_std=(22.0, 23.7), board_env=(480.0, 500.0), grid_env=(23.0, 25.0),
           th_thin=0.0, th_std=30.0, th_max=60.0, stone_h=(6.0, 9.0, 13.0),
           tray_x=(255.0, 405.0), tray_y=(-40.0, 110.0), tray_h=60.0, bin_y=(115.0, 230.0), bin_h=70.0, pick=(300.0, 20.0))
ew, el = LAY["board_env"]
near_env = LAY["d"] - (el - 18 * LAY["grid_env"][1]) / 2
far_env = near_env + el
ENV = {
    "board_env_max": box(-ew / 2, ew / 2, near_env, far_env, 0, LAY["th_max"]),
    "stones_on_max_board": box(-9 * LAY["grid_env"][0] - 12, 9 * LAY["grid_env"][0] + 12, LAY["d"] - 12, LAY["d"] + 18 * LAY["grid_env"][1] + 12,
                               LAY["th_max"], LAY["th_max"] + LAY["stone_h"][2]),
    "table": box(-600, 600, -215, 750, -5, 0),
}
for sgn, side in ((1, "R"), (-1, "L")):
    x0, x1 = sorted((sgn * LAY["tray_x"][0], sgn * LAY["tray_x"][1]))
    ENV[f"tray_{side}"] = box(x0, x1, LAY["tray_y"][0], LAY["tray_y"][1], 0, LAY["tray_h"])
    ENV[f"bin_{side}"] = box(x0, x1, LAY["bin_y"][0], LAY["bin_y"][1], 0, LAY["bin_h"])
    ENV[f"tray_arm_{side}"] = box(min(sgn * 115, sgn * 255), max(sgn * 115, sgn * 255), -30, 0, 0, 15)

# ================================================================ kinematics + posing
G_BASE = [b for b in BODIES if b.group == "base"]
G_J1 = [b for b in BODIES if b.group in ("J1", "L1")]
G_L2 = [b for b in BODIES if b.group == "L2"]


def ik(x, y):
    c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    if abs(c2) > 1:
        return None
    t2 = math.acos(c2)
    t1 = math.atan2(y, x) - math.atan2(L2 * math.sin(t2), L1 + L2 * math.cos(t2))
    return math.degrees(t1), math.degrees(t2)


def placed(shape, t1, t2=None, lvl=1):
    s = shape.copy()
    if lvl == 2:
        s.rotate(V(0, 0, 0), V(0, 0, 1), t2)
        s.translate(V(L1, 0, 0))
    s.rotate(V(0, 0, 0), V(0, 0, 1), t1)
    return s


def pose_shapes(t1, t2, c0):
    out = {}
    for b in G_J1:
        out[b.name] = ("L1", placed(b.shape, t1))
    for b in G_L2:
        out[b.name] = ("L2", placed(b.shape, t1, t2, 2))
    for k, s in zq_shapes(c0).items():
        out[k] = ("ZQ", placed(s, t1, t2, 2))
    return out


def j1_from_y(t1):
    a = 90.0 - t1
    return (a + 180.0) % 360.0 - 180.0


def c0_for_cup(z_tip):
    return z_tip + A["cup_drop"]


C0_MIN, C0_MAX = A["rail_z0"], A["rail_z0"] + A["stroke"]

# ================================================================ checks
log("v1.0 integration model (D42) — check report")
log("=" * 70)
fails = []


V34 = []
V34_EXPECTED = {"K_J1_clock_spring": ("P02_base_shell", "relieve the central floor rib (x 15-17.4) inside r 42 under the J1 bore, Z 4-44"),
                "E4_DC_jack": ("P02_base_shell", "Ø8 hole for the panel jack in the rear wall")}


def v34(msg):
    log("  V3.4 " + msg)
    V34.append(msg)


def check(cond, msg):
    log(("  OK   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


# [1] interface consistency with module 1
log("\n[1] Interface with module 1 (v3.3 as built)")
fbb = flange.shape.BoundBox
check(abs(fbb.ZMax - z_if) < 0.01, f"J1 flange top Z {fbb.ZMax:.2f} = L1 interface Z {z_if}")
check(abs(fbb.XLength - A["adapter_d"]) < 0.5, f"J1 flange Ø {fbb.XLength:.1f} = adapter Ø {A['adapter_d']}")
adap = [b for b in BODIES if b.name.startswith("Q01")][0]
c = adap.shape.common(flange.shape).Volume
check(c < 1.0, f"L1 adapter does not overlap the J1 flange (common {c:.2f} mm3)")
rb = rotor.shape.BoundBox
check(rb.ZMin < 50 and rb.ZMax > 95, f"J1 rotor spans Z {rb.ZMin:.0f}..{rb.ZMax:.0f} (bore continuous to the adapter)")
log(f"  info J2 stage 1 C {J2S1[3]:.1f} mm (belt {J2S1[2]}), stage 2 C {J2S2[3]:.1f} mm (belt {J2S2[2]}); "
    f"intermediate x {X_INT2:.1f}, M2 x {X_M2:.1f}")

# [2] static self-interference of the arm at the reference pose (all groups at t1 = 90, t2 = 90)
log("\n[2] Static interference inside the arm (pose t1 90, t2 90, cup up), intended contacts whitelisted")
WHITE = {frozenset(p) for p in [
    ("Q01_L1_adapter_tail", "V_L1_spar_L"), ("Q01_L1_adapter_tail", "V_L1_spar_R"), ("Q01_L1_adapter_tail", "V_J2_M8_axle"),
    ("Q01_L1_adapter_tail", "V_M2_NEMA17"), ("Q04_J2_housing", "V_L1_spar_L"), ("Q04_J2_housing", "V_L1_spar_R"),
    ("Q02_L1_bulkhead_100", "V_L1_spar_L"), ("Q02_L1_bulkhead_100", "V_L1_spar_R"), ("Q02_L1_bulkhead_200", "V_L1_spar_L"),
    ("Q02_L1_bulkhead_200", "V_L1_spar_R"), ("Q06_J2_intermediate_72T_30T", "V_J2_M8_axle"), ("Q06_J2_intermediate_72T_30T", "V_J2_608_pair"),
    ("V_J2_M8_axle", "V_J2_608_pair"), ("V_M2_NEMA17", "V_M2_pulley_20T"), ("Q07_J2_rotor_100T", "V_J2_51107_lower"),
    ("Q07_J2_rotor_100T", "V_J2_51107_upper"), ("Q07_J2_rotor_100T", "V_J2_6807"), ("Q04_J2_housing", "V_J2_51107_lower"),
    ("Q04_J2_housing", "V_J2_6807"), ("Q08_L2_flange_hub", "V_L2_spar_L"), ("Q08_L2_flange_hub", "V_L2_spar_R"),
    ("Q09_L2_end_block", "V_L2_spar_L"), ("Q09_L2_end_block", "V_L2_spar_R"), ("Q09_L2_end_block", "Q10_head_plate"),
    ("Q10_head_plate", "V_head_MGN7_rail"), ("Q10_head_plate", "V_head_28BYJ48"), ("Q10_head_plate", "Q11_head_pinion"),
    ("V_head_28BYJ48", "Q11_head_pinion"), ("V_head_MGN7_rail", "V_head_MGN7H_carriage"), ("V_head_MGN7H_carriage", "Q12_head_slider_rack"),
    ("Q12_head_slider_rack", "Q13_head_quill_holder"), ("Q13_head_quill_holder", "V_head_quill_tube"), ("V_head_quill_tube", "V_head_bellows_cup"),
    ("Q11_head_pinion", "Q12_head_slider_rack"), ("V_head_Z_switch", "V_head_MGN7_rail"), ("V_head_Z_switch", "Q10_head_plate"),
    ("V_J2_belt_stage1_202", "Q06_J2_intermediate_72T_30T"), ("V_J2_belt_stage1_202", "V_M2_pulley_20T"),
    ("V_J2_belt_stage2_852_9mm", "Q06_J2_intermediate_72T_30T"), ("V_J2_belt_stage2_852_9mm", "Q07_J2_rotor_100T"),
    ("V_L1_cables_hose", "Q03_L1_cable_channel"), ("V_L2_cables_hose", "Q08_L2_flange_hub"), ("V_L2_cables_hose", "Q09_L2_end_block"),
    ("V_head_hose_cables", "Q10_head_plate"), ("V_head_hose_cables", "Q09_L2_end_block"), ("Q03_L1_cable_channel", "Q05_J2_cable_drum"),
    ("Q01_L1_adapter_tail", "Q03_L1_cable_channel"), ("Q01_L1_adapter_tail", "V_L1_cables_hose"),
    ("Q01_L1_adapter_tail", "V_J2_608_pair"), ("Q04_J2_housing", "Q05_J2_cable_drum"), ("Q03_L1_cable_channel", "Q04_J2_housing"),
]}
ref = pose_shapes(90.0, 90.0, C0_MAX)
names = list(ref)
n_hits = 0
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        if a.startswith(("P0", "V_dowel", "V_M4x20", "V_plunger", "V_springs", "V_setscrew")) and b.startswith(("P0", "V_dowel", "V_M4x20", "V_plunger", "V_springs", "V_setscrew")):
            continue                                    # module 1 rotor internals: checked in the module 1 build
        sa, sb = ref[a][1], ref[b][1]
        if not sa.BoundBox.intersect(sb.BoundBox):
            continue
        v = sa.common(sb).Volume
        if v > 1.0 and frozenset((a, b)) not in WHITE:
            n_hits += 1
            check(False, f"{a} x {b}: {v:.0f} mm3")
check(n_hits == 0, f"no unintended overlaps among {len(names)} arm bodies")


# [3] workspace sweep
log("\n[3] Workspace sweep: moving groups vs base, environment and each other (margin "
    f"{A['clear_margin']:.0f} mm)")
BASE_TOP = [b for b in G_BASE if b.shape.BoundBox.ZMax > 85.0]        # only parts that reach up toward the arm
log(f"  info base bodies above Z 85 (candidates): {len(BASE_TOP)}")
ENV_SH = {k: v for k, v in ENV.items() if k != "table"}


def min_gap(sa, sb, margin):
    bb = sa.BoundBox
    bb.enlarge(margin)
    if not bb.intersect(sb.BoundBox):
        return None
    if sa.common(sb).Volume > 0.5:
        return -1.0
    return sa.distToShape(sb)[0]


targets = []
for gx, gy in (LAY["grid_std"], LAY["grid_env"]):
    for i in range(0, 19, 3):
        for j in range(0, 19, 3):
            targets.append(("grid", -9 * gx + i * gx, LAY["d"] + j * gy))
    for i in (0, 18):
        for j in (0, 18):
            targets.append(("corner", -9 * gx + i * gx, LAY["d"] + j * gy))
for sgn in (1, -1):
    targets.append(("tray_pick", sgn * LAY["pick"][0], LAY["pick"][1]))
    targets.append(("bin", sgn * 330.0, 172.0))
STOW = (90.0 - 150.0, A["j2_soft"])                # J1 150 from +Y, J2 at the soft limit (layout D26 had 165 = the hard stop)

worst = {}
coll = []


def test_pose(tag, t1, t2, c0, against_env=True, margin=None):
    mg = A["clear_margin"] if margin is None else margin
    ps = pose_shapes(t1, t2, c0)
    for n, (g, s) in ps.items():
        if n.startswith(("P03", "P04", "V_dowel", "V_M4x20", "V_plunger", "V_springs", "V_setscrew")):
            continue                                                         # rotor internals: same as the J1 stack
        if n.startswith("Q01"):
            pool = [b for b in BASE_TOP if not b.name.startswith(("P04", "P03"))]
        else:
            pool = BASE_TOP
        for b in pool:
            d = min_gap(s, b.shape, mg)
            if d is not None:
                key = (n, b.name)
                worst[key] = min(worst.get(key, 1e9), d)
                if d < mg:
                    coll.append((tag, n, b.name, d))
        if against_env:
            for en, es in ENV_SH.items():
                if g == "ZQ" and n in ("V_head_bellows_cup", "V_head_quill_tube"):
                    continue                                                 # the cup touches stones by design (stroke check [4])
                d = min_gap(s, es, mg)
                if d is not None:
                    key = (n, en)
                    worst[key] = min(worst.get(key, 1e9), d)
                    if d < mg:
                        coll.append((tag, n, en, d))
    # L2 group vs L1 group (fold)
    l1s = [(n, s) for n, (g, s) in ps.items() if g == "L1" and not n.startswith(("P03", "P04", "V_dowel", "V_M4x20", "V_plunger", "V_springs", "V_setscrew"))]
    l2s = [(n, s) for n, (g, s) in ps.items() if g in ("L2", "ZQ")]
    for n2, s2 in l2s:
        for n1, s1 in l1s:
            if frozenset((n1, n2)) in WHITE:
                continue
            if n2 == "Q07_J2_rotor_100T" or n1 in ("Q04_J2_housing", "V_J2_51107_lower", "V_J2_51107_upper", "V_J2_6807", "Q05_J2_cable_drum") and n2 in ("Q07_J2_rotor_100T", "Q08_L2_flange_hub"):
                continue
            d = min_gap(s2, s1, mg)
            if d is not None:
                key = (n2, n1)
                worst[key] = min(worst.get(key, 1e9), d)
                if d < mg:
                    coll.append((tag, n2, n1, d))


n_poses = 0
travel_c0 = C0_MAX
for kind, x, y in targets:
    r = ik(x, y)
    if r is None:
        coll.append((kind, "unreachable", f"({x:.0f},{y:.0f})", 0))
        continue
    t1, t2 = r
    # cup down on the target: thin board stone (6 mm) for the grid, tray stone top for picks
    if kind in ("grid", "corner"):
        z_tip = LAY["th_thin"] + LAY["stone_h"][0]
    elif kind == "tray_pick":
        z_tip = LAY["tray_h"]
    else:
        z_tip = LAY["bin_h"] + 10.0
    test_pose(f"{kind}({x:.0f},{y:.0f}) down", t1, t2, c0_for_cup(z_tip))
    test_pose(f"{kind}({x:.0f},{y:.0f}) up", t1, t2, travel_c0)
    n_poses += 2
# stow + J1 sweeps over the base at a folded and a straight elbow (cup up)
test_pose("stow", STOW[0], STOW[1], travel_c0)
n_poses += 1
for j1 in range(-50, 161, 15):
    for t2 in (27.0, 90.0, A["j2_soft"]):
        test_pose(f"sweep J1 {j1} J2 {t2:.0f}", 90.0 - j1, t2, travel_c0)
        n_poses += 1
for j1 in range(-50, 161, 15):                    # hard stop: no contact (margin 0.5 mm)
    test_pose(f"J2 hard stop J1 {j1}", 90.0 - j1, A["j2_stop"], travel_c0, margin=0.5)
    n_poses += 1
log(f"  info {n_poses} poses, {len(targets)} targets (fold sweeps at the J2 soft limit {A['j2_soft']:.0f} deg with the margin, at the hard stop {A['j2_stop']:.0f} deg with 0.5 mm)")
# collapse collisions by pair
pairs = {}
for tag, a, b, d in coll:
    k = (a, b)
    if k not in pairs or d < pairs[k][1]:
        pairs[k] = (tag, d)
for (a, b), (tag, d) in sorted(pairs.items(), key=lambda kv: kv[1][1]):
    check(False, f"{a} vs {b}: gap {d:.1f} mm (worst at {tag})")
check(not pairs, "no collisions or gaps below the margin over the workspace")
close = sorted(((d, k) for k, d in worst.items() if d >= A["clear_margin"]), key=lambda t: t[0])[:8]
for d, (a, b) in close:
    log(f"  info closest: {a} vs {b}: {d:.1f} mm")

# [4] Z head stroke
log("\n[4] Z head: stroke and heights")
tip_lo, tip_hi = C0_MIN - A["cup_drop"], C0_MAX - A["cup_drop"]
check(tip_lo <= LAY["th_thin"] + LAY["stone_h"][0] - 0.5,
      f"lowest cup tip Z {tip_lo:.0f} reaches a 6 mm stone on a board lying flat (Z {LAY['th_thin'] + LAY['stone_h'][0]:.0f}) with the 5 mm sprung quill")
travel_need = LAY["th_max"] + LAY["stone_h"][2] + 10.0
check(tip_hi >= travel_need, f"highest cup tip Z {tip_hi:.0f} clears stones on the 60 mm board by >= 10 mm (need {travel_need:.0f})")
check(tip_lo <= LAY["tray_h"] <= tip_hi, f"tray pick Z {LAY['tray_h']:.0f} inside the stroke")
fixed_low = min(b.shape.BoundBox.ZMin for b in G_L2)
check(fixed_low >= LAY["th_max"] + LAY["stone_h"][2] + 10.0,
      f"lowest fixed head/L2 part Z {fixed_low:.0f} >= stones on the 60 mm board + 10 ({LAY['th_max'] + LAY['stone_h'][2] + 10:.0f})")
l1_low = min(b.shape.BoundBox.ZMin for b in G_J1 if b.group == "L1" and b.shape.BoundBox.XMax > 60)
check(l1_low >= LAY["th_max"] + LAY["stone_h"][2] + 10.0, f"lowest L1 part beyond the base Z {l1_low:.0f} clears the 60 mm board + stones + 10")
sl_top = C0_MAX + A["slider_L"]
log(f"  info slider top at full lift Z {sl_top:.0f} (rises above the arm, as designed)")
check(C0_MIN <= A["pinion_z"] - 5 and C0_MAX + A["slider_L"] >= A["pinion_z"] + 10 and C0_MAX <= A["pinion_z"] - 5,
      f"rack meshes with the pinion (Z {A['pinion_z']:.0f}) over the full stroke")
log(f"  info stroke {A['stroke']:.0f} mm: 28BYJ at 15 rpm on a Ø{A['pinion_pd']:.0f} pinion = {math.pi * A['pinion_pd'] * 15 / 60:.0f} mm/s")

# [5] base interior
log("\n[5] Base interior: electronics, pump, valve, ballast, J1 cable cavity vs module 1 parts")
m1_base = [b for b in G_BASE if b.module == "M1"]
inner = box(-115 + 3.2, 115 - 3.2, -190 + 3.2, 50 - 3.2, 4.0, 72.0)
for n, s in [(b.name, b.shape) for b in BODIES if b.module == "M1-int"] + KEEP:
    hits = []
    for b in m1_base:
        if not s.BoundBox.intersect(b.shape.BoundBox):
            continue
        v = s.common(b.shape).Volume
        if v > 1.0:
            hits.append(f"{b.name} {v:.0f} mm3")
    inside = s.common(inner).Volume > 0.98 * s.Volume
    msg = f"{n}: {'free' if not hits else 'hits ' + ', '.join(hits)}{'' if inside else ', NOT inside the shell'}"
    if n in V34_EXPECTED and hits and inside and all(h.startswith(V34_EXPECTED[n][0]) for h in hits):
        v34(f"{msg} -> {V34_EXPECTED[n][1]}")
    else:
        check(not hits and inside, msg)

v34("E4_DC_jack: " + V34_EXPECTED["E4_DC_jack"][1] + " (x 62, Z 47)")
v34("J1 cable exit: the bundle leaves the J1 bore at Z 44 into the clock-spring cavity and must pass the central rib to the right bay (PCB, pump): notch in the rib")

# [6] cables and hose
log("\n[6] Cables and hose through the joints")
bundle = {"vacuum hose PU 4/2.5": 4.0, "M2 cable 4 x 0.25 (Ø5)": 5.0, "Z motor 28BYJ 5 x 0.14 (Ø4.5)": 4.5,
          "J2 home switch 2 x 0.14 (Ø3)": 3.0, "Z home switch 2 x 0.14 (Ø3)": 3.0}
a_b = sum(math.pi * d * d / 4 for d in bundle.values())
for jn, bore in (("J1", P.J1["bore"]), ("J2", 18.0)):
    items = bundle if jn == "J1" else {k: v for k, v in bundle.items() if not k.startswith(("M2", "J2"))}
    a = sum(math.pi * d * d / 4 for d in items.values())
    fill = a / (math.pi * bore ** 2 / 4)
    check(fill <= 0.40, f"{jn} bore Ø{bore:.0f}: {len(items)} items, {a:.0f} mm2, fill {fill * 100:.0f} % (<= 40 %)")
for jn, rng, r_cav, h_cav in (("J1", 210.0, 40.0, 38.0), ("J2", 138.0, A["clock_r"], A["clock_z"][1] - A["clock_z"][0])):
    # clock spring: the bundle lies as a loose spiral; it must be able to wind/unwind the range plus 30 %
    # with a free spiral length of >= 1 turn at the mean radius
    r_m = (r_cav + 12.0) / 2
    L_sp = 2 * math.pi * r_m * 1.25
    check(r_cav >= 30.0 and h_cav >= 12.0,
          f"{jn} clock-spring cavity r {r_cav:.0f} x h {h_cav:.0f}: loose spiral ~{L_sp:.0f} mm for {rng:.0f} deg (no torsion in the cable)")

# [7] print size
log("\n[7] Print size (A1 working limit 240 x 240 x 240) of the new printed parts")
for b in BODIES:
    if b.kind != "printed" or b.module == "M1":
        continue
    bb = b.shape.BoundBox
    dims = sorted((bb.XLength, bb.YLength, bb.ZLength))
    check(dims[2] <= 240 and dims[1] <= 240, f"{b.name:30s} {bb.XLength:6.1f} x {bb.YLength:6.1f} x {bb.ZLength:6.1f}  ~{b.mass * 1000:4.0f} g  valid={b.shape.isValid()}")

# ================================================================ mass properties (per group, in the group frame)
log("\n[8] Mass properties (group frames: base = world; L1 = J1 axis; L2 = J2 axis; ZQ = J2 axis, carriage low)")


def vol_props(s):
    """Volume, centroid and Izz about the world Z axis (mm^5) of a solid or compound."""
    v, c, izz = 0.0, V(0, 0, 0), 0.0
    for so in (s.Solids if s.Solids else [s]):
        vi = so.Volume
        ci = so.CenterOfMass
        v += vi
        c = c + ci * vi
        izz += so.MatrixOfInertia.A33 + vi * (ci.x ** 2 + ci.y ** 2)
    return v, c * (1.0 / v), izz


def props(bodies):
    m, cg, Izz = 0.0, V(0, 0, 0), 0.0
    for b in bodies:
        if b.mass <= 0:
            continue
        v, com, izz = vol_props(b.shape)
        m += b.mass
        cg = cg + com * b.mass
        Izz += izz * b.mass / v                       # kg mm^2 about the group's joint axis (frame origin)
    return m, (cg * (1.0 / m) if m else cg), Izz


groups = {}
for gname, sel in (("base", lambda b: b.group == "base"), ("L1", lambda b: b.group in ("J1", "L1")),
                   ("L2", lambda b: b.group == "L2"), ("ZQ", lambda b: b.group == "ZQ")):
    bs = [b for b in BODIES if sel(b)]
    m, cg, Izz = props(bs)
    groups[gname] = dict(m=m, cg=[cg.x, cg.y, cg.z], Izz_axis=Izz * 1e-6,
                         parts=sorted([(b.name, round(b.mass * 1000, 1)) for b in bs], key=lambda t: -t[1]))
    log(f"  {gname:4s} m {m * 1000:7.0f} g   CG ({cg.x:7.1f}, {cg.y:6.1f}, {cg.z:6.1f}) mm   Izz about its axis {Izz * 1e-6:.4f} kg m2")
for g in ("L1", "L2", "ZQ"):
    top = ", ".join(f"{n} {w:.0f}" for n, w in groups[g]["parts"][:6])
    log(f"  info {g} heaviest (g): {top}")
mod_m = {}
for b in BODIES:
    mod_m[b.module] = mod_m.get(b.module, 0.0) + b.mass
log("  info mass per module: " + ", ".join(f"{k} {v * 1000:.0f} g" for k, v in sorted(mod_m.items())))
out = dict(source="hardware/integration_v1/build_arm_v1.py (CAD v1.0)", groups=groups, ARM=A,
           zq_c0_low=C0_MIN, zq_c0_high=C0_MAX, x_int2=X_INT2, x_m2=X_M2,
           base_footprint=dict(x=(-115.0, 115.0), y=(-190.0, 50.0)), clamp_lugs_y=-202.5, clamp_lugs_x=95.0)
with open(os.path.join(HERE, "mass_props.json"), "w") as f:
    json.dump(out, f, indent=1)

# ================================================================ document
if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)


def grp(name):
    return doc.addObject("App::DocumentObjectGroup", name)


G = {k: grp(k) for k in ("Module1_base", "Module2_L1_J2", "Module3_L2", "Module4_Z_head", "Base_interior", "Environment", "Ghost_poses")}
SHOW = (90.0 - 60.0, 70.0, C0_MAX)              # display pose: J1 60 deg, elbow 70 deg
show = pose_shapes(*SHOW)
for b in BODIES:
    s = show[b.name][1] if b.name in show else b.shape
    o = doc.addObject("Part::Feature", b.name)
    o.Shape = s
    gk = {"M1": "Module1_base", "M2": "Module2_L1_J2", "M3": "Module3_L2", "M4": "Module4_Z_head", "M1-int": "Base_interior"}[b.module]
    G[gk].addObject(o)
    if App.GuiUp:
        o.ViewObject.ShapeColor = b.color
for n, s in KEEP:
    o = doc.addObject("Part::Feature", n)
    o.Shape = s
    G["Base_interior"].addObject(o)
    if App.GuiUp:
        o.ViewObject.ShapeColor = COL["keep"]
        o.ViewObject.Transparency = 70
for n, s in ENV.items():
    o = doc.addObject("Part::Feature", "ENV_" + n)
    o.Shape = s
    G["Environment"].addObject(o)
    if App.GuiUp:
        o.ViewObject.ShapeColor = COL["env"] if "board" in n or "stone" in n else (COL["tray"] if "tray" in n or "bin" in n else (0.85, 0.85, 0.85))
        o.ViewObject.Transparency = 60 if n != "table" else 80
for tag, (x, y) in (("far_corner", (-9 * 23.0, 95.0 + 18 * 25.0)), ("tray_pick_R", (300.0, 20.0))):
    t1, t2 = ik(x, y)
    comp = Part.makeCompound([s for n, (g, s) in pose_shapes(t1, t2, c0_for_cup(60.0)).items() if g in ("L1", "L2", "ZQ")])
    o = doc.addObject("Part::Feature", f"Ghost_{tag}")
    o.Shape = comp
    G["Ghost_poses"].addObject(o)
    if App.GuiUp:
        o.ViewObject.Transparency = 80
doc.recompute()
doc.saveAs(os.path.join(HERE, "GoArm_v1.FCStd"))

log("\nModule 1 changes required by the integration (v3.4 backlog):")
for m_ in V34:
    log("  - " + m_)
log("\n" + ("ALL CHECKS PASS" if not fails else f"{len(fails)} FAIL(S)") + f" ({len(V34)} module-1 change(s) for v3.4)")
with open(os.path.join(HERE, "check_report.txt"), "w") as f:
    f.write("\n".join(REPORT) + "\n")
