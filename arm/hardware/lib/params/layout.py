"""The arm and the table: link lengths, joint limits, interface heights, and where the board, trays and bins stand.

Frames. Robot frame: the J1 axis at the origin, +Y toward the human player, Z = 0 on the table. J1 is measured from +Y
toward +X (clockwise seen from above); use l1_polar() for the conversion, never a hand-written one (lesson E31).
L1 frame: the J1 axis, x along L1. L2 frame: the J2 axis, x along L2. Elbow sign +1 (J2 > 0).
"""

__all__ = ["J1", "ARM", "LAYOUT", "L1_SPAR", "l1_polar", "grid_points"]

# --------------------------------------------------------------------------- module 1: J1 rotor and housing (D38)
# Many keys date from v3 (analysis/j1_v3.py); the current J1 (v4.2, D56) reads the soft and hard limits, the stow pose
# and the stop geometry from here, the rest from analysis/j1_v4.GEO.
J1 = dict(
    journal="6808",            # radial bearing (journal Ø40 = 51108 bore: the shaft washers centre on the journal)
    bore=18.0,                 # cable bore
    r_joint=14.5,              # dowel / insert circle of the flange <-> spigot joint
    n_bolt=6, n_dowel=3, d_dowel=4.0, dowel_in=5.0,  # v3.1: Ø4 dowels (stop sensitivity, review R8)
    dowel_pos=(0, 3, 5),       # v3.2: dowels at joint positions 0/120/200 deg (of 9 at 40): the flange fits one way only
    # v3.2: ISO 7380-2 M4 x 20 flanged button head (rigid Ø9.4 flange) + 1 DIN 125, own Ø10.5 counterbore
    bolt="M4", insert="M4L", n_washer=1, head_d=9.4, head_h=2.2,
    # v3.2: 9 pockets midway between the 9 joint positions (insert walls); 6 springs per pocket on a Ø6 x 6 hardened
    # plunger (review R1, R3, R4), an ISO 4026 M6 x 6 flat-point set screw on the top spring (review V4)
    r_pocket=25.0, n_pocket=9, pocket_ang0=20.0, d_pocket=6.3,
    n_series=6, plunger=(6.0, 6.0),
    setscrew="M6", setscrew_L=6.0, setscrew_insert="M6S",
    # v3.3: 51108 band Ø39.87 (slide) Z 61.5-75.5; 6808 band sand-to-fit Z 75.5-84 (bonded); relief Ø39.6 above
    journal_relief=39.6, z_relief=84.0, z_band=75.5,
    # v3.3: r 60 so the Ø26 thumb-wheel clears the core by 2 mm; lobe 24 x 10.5 (Z 85-95.5) for the R13 tilt budget
    r_station=60.0, n_station=3, lobe_w=24.0, lobe_t=10.5, r_core=45.0,
    station_ang=(10.0, 165.0, 285.0),  # deg from +X; asymmetric, so the housing fits one way only (review W16)
    soft_deg=(-50.0, 160.0),           # J1 soft limits (D26): the right bin centre needs 159.2, the left bin -38.9
    stow=(150.0, 160.0),               # park pose (J1, J2) before power-off: folded, inside the back wall (m2release M2)
    # stop block on the housing P10 (moves with the rotor when levelling); a friction clamp carries the stop torque
    r_stop=38.0, dog_deg=15.0, stop_deg=(-60.0, 170.0),
    block_r=(31.5, 45.0), block_z=(62.5, 72.0),  # v3.2: wider, lower block: pad pockets with >= 1.2 mm walls (V8)
    # v3.3: a dial gauge on the stiff tram arm P11 reads the Go board at J1 -50/0/+50 (review W2)
    tram_r=180.0, tram_j1=(-50.0, 0.0, 50.0),
    tram_tilt=0.30e-3,                 # rad per axis: squaring acceptance (quill XY error <= 0.05 mm at 110 mm)
    wheel_d=26.0, wheel_ribs=36,       # v3.3: lower stud nut = printed knurled thumb-wheel P14, 10 deg per rib (W3)
    switch_ang=330.0,                  # v3.3: J1 home switch, moved from 0 deg to make room for the 10 deg station
    # v3.3: two diametral keys on the P10 core (r 45-48) in plate slots: torque as a couple, rotation only (W8)
    key_ang=(45.0, 225.0), key_w=6.0, key_out=3.0, key_z=(72.0, 84.0),
)


def l1_polar(j1: float) -> float:
    """THE one J1 conversion (review m2release M2, lesson E31).

    J1 is measured from +Y (robot forward), positive toward +X (clockwise seen from above); L1 points at polar angle
    90 - J1 from +X. A FreeCAD revolute about +Z turns counter-clockwise, so the rotor turned to J1 is a FreeCAD angle
    of -J1."""
    return 90.0 - j1


# ------------------------------------------------------------------------------------- the arm (D42, interfaces)
# Pose: t1 from +X (layout convention), J1 angle from +Y = 90 - t1; elbow sign +1 (t2 > 0).
ARM = dict(
    L1=300.0, L2=300.0,
    if_z=113.0,                          # J1 flange top = L1 interface (module 1; checked in the v1 build)
    adapter_z=(113.0, 121.0), adapter_d=96.0,
    belt2_z=(122.5, 131.5),              # J2 stage 2 band of the v1.0 model (the loop is now 900 x 10, cycle_v11 BELT_J2)
    belt1_z=(137.0, 143.0),              # J2 stage 1, 6 mm GT2, 20T -> 72T
    pulley_flange=1.5,
    j2_lo_thrust=(133.5, 145.5), j2_web=(145.5, 157.5), j2_up_thrust=(157.5, 169.5),  # 51107 / web with 6807 / 51107
    l2_flange=(170.5, 182.5), l2_flange_d=80.0,
    # v1.0 L1 spars (now Al 20 x 1.5, L1_SPAR), 307 mm: they end before the J2 51107 (r 26), 30 mm socket
    spar1_y=30.0, spar1_z=144.0, spar1_x=(-35.0, 272.0),
    spar2_y=22.0, spar2_z=187.0, spar2_x=(-30.0, 265.0),  # L2 spars, 295 mm
    j2_block=(240.0, 341.0, 82.0, 134.0),  # J2 housing block x0, x1, y width, z0 (top = web top); sockets on the J1 side
    # L1 cable channel (starts outside the J1 flange r 48); J2 clock-spring cavity under the 100T
    cable_z=(109.0, 121.0), cable_x0=50.0, clock_r=40.0, clock_z=(104.0, 120.0),
    # v1.0 integration model only (hardware/integration_v1/build_arm_v1.py); the current system model uses
    # analysis/l1drive_v1.GEO and zhead_v1.GEO (S2-16). 608 pair in the hub above the 72T (the 30T is too small for one)
    m2_face=159.0, tail_x=(-140.0, -35.0), inter_hub=(144.5, 152.5),
    # front Z head (module 4), L2 frame. head_plate: x0, x1, y0, y1, z0, z1; z0 is 3 above the J1 stud nuts (Z 102),
    # so the head may pass over the base
    head_plate=(268.0, 276.0, -28.0, 24.0, 106.0, 262.0),
    rail="MGN7", rail_L=150.0, rail_z0=108.0, rail_x=276.0,
    # pinion and motor on the side away from L1 at full fold
    stroke=100.0, slider_L=145.0, pinion_z=230.0, pinion_y=-21.0, pinion_pd=20.0,
    cup_drop=105.0,  # cup tip below the carriage bottom (tip Z 3 at the bottom: 3 mm into the 5 mm sprung travel)
    cup_axis_x=300.0,
    # J1 glue alignment (D56 L8): Q01 is glued on the J1 rotor held on its -60 deg stop; a line on the Q01 hub top at
    # q01_mark_ang (L1 frame, from the L1 direction) sits over an engraved arrow in the P01 top plate at
    # 90 - glue_j1 + q01_mark_ang from +X (review m2release M1). The arrow is outside the J1 housing flange (r 45).
    glue_j1=-60.0, q01_mark_ang=90.0, q01_mark_r=(34.0, 41.0), p01_arrow_r=(48.0, 63.0),
    # J2 limits (review Y7, d = 100): the nearest row needs 160.8, the far board corner 23.3, the tray picks 116.9;
    # each hard stop 1-5 deg past its soft limit (analysis/j2_v4 sec. 5)
    j2_soft=162.0, j2_stop=163.0,
    j2_soft_lo=20.0, j2_stop_lo=15.0,
    clear_margin=3.0,  # mm, minimum clearance between moving and fixed bodies
)

# L1 spars (review m2pre L15): Al 20 x 1.5 stock tube; 16 x 1 failed the J1/J2 parallelism budget. y 28 keeps the outer
# spar edge at +-38, as 16 x 1 had at +-30 (J2 fold-back clearance, system check 9).
L1_SPAR = dict(d=20.0, t=1.5, y=28.0, fit="socket_20", mass="Al20x1.5_per_m")

# ------------------------------------------------------------------------ table layout (single source, lesson H12)
# The reference 19 x 19 board (D44).
LAYOUT = dict(
    board=(-212.0, 212.0, 95.0, 555.0, 65.0),  # x0, x1, y0, y1, top Z (424 x 460 x 65)
    grid0=(-207.0, 100.0), pitch=(23.0, 25.0),  # first intersection (near left); pitch x, y; nearest row d = 100 (Y7)
    stone_h=9.0, hover=10.0,                    # stone height; cup tip above a stone top while travelling
    pick=(290.0, 120.0),                        # tray pick (+-x), trays forward (D46)
    tray=(225.0, 365.0, 50.0, 190.0, 60.0),     # |x0|, |x1|, y0, y1, height
    bin=(225.0, 365.0, -130.0, 35.0, 45.0),     # prisoner bins behind the trays
    bin_drop=(290.0, 10.0),                     # inside the bin at J1 149 deg: 11 deg from the soft limit
)


def grid_points() -> list[tuple[float, float]]:
    """The 361 board intersections (x, y) in mm."""
    (x0, y0), (px, py) = LAYOUT["grid0"], LAYOUT["pitch"]
    return [(x0 + px * i, y0 + py * j) for i in range(19) for j in range(19)]
