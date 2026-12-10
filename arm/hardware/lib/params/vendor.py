"""Bought parts: nominal dimensions (mm), ratings and where each value comes from.

Each part is a Spec: a dict whose keys also read as attributes (P.BRG["6807"].D == P.BRG["6807"]["D"]).
Values marked "typical listing" are what common shop listings state; the design is checked over their usual spread
(D63), so the builder never has to measure a bought part.
"""

__all__ = [
    "Spec", "BRG", "TUBE", "TUBE25", "TUBE35", "SLEEVE", "DOWEL", "INSERT", "DISC_SPRING", "CLAMP_SPRING", "SETSCREW_M6",
    "SPRING", "SPRING_SUB", "TENS_SPRING", "PAD", "GT2_BELT", "MGN9C", "MGN9H", "MGN7H",
    "ZPULLEY", "ZIDLER", "PANCAKE_SHAFT", "ZBUFFER", "ZFITTING", "ZCUP", "ZOPTO",
]


class Spec(dict):
    """A part's data: a dict whose keys can also be read as attributes."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(name) from None


# ------------------------------------------------------------------------------------------------------------ bearings
# C, C0: dynamic and static load ratings (N); m: mass (kg); land_o / land_i: ring shoulder diameters (approximate,
# printed parts keep >= 0.5 mm radial margin to them, review Z15).
BRG = {
    # SKF 61807: d 35 (0/-12 µm, P0), B 7 (0/-120 µm)
    "6807": Spec(d=35.0, D=47.0, B=7.0, land_o=43.4, land_i=38.6, d_tol=(-0.012, 0.0), B_tol=(-0.12, 0.0), C=4.36e3,
                 C0=3.35e3, m=0.025),
    "608": Spec(d=8.0, D=22.0, B=7.0, land_o=19.0),
    "6806": Spec(d=30.0, D=42.0, B=7.0, land_o=38.5),
    "6808": Spec(d=40.0, D=52.0, B=7.0, land_o=47.4, land_i=44.6),  # 61808 / "6808-2RS" thin section
    "51108": Spec(d=40.0, D=60.0, H=13.0),
    "51107": Spec(d=35.0, D=52.0, H=12.0),
}

# --------------------------------------------------------------------------------------------- tubes, sleeves, pins
TUBE = Spec(D=16.0, t=1.0)  # L2 spar tube (Al 16 x 1)
# Joint tube (D56, review B-1): the structural core and cable conduit, glued inside printed parts with a gap (bond
# ribs), so its tolerance does not matter: any Al tube 25 x 2 (EN AW-6060/6063, DIY-store or metal-shop stock, typically
# +-0.1...0.3). 25 (not 30/35) leaves a 4.5 mm printed wall under the bearing bands and room for the M34 preload thread.
# od_accept: what the glue bores take (rib tips at the top of the window, glue gap <= 0.5 mm radial at the bottom).
TUBE25 = Spec(D=25.0, t=2.0, od_accept=(24.6, 25.4))
# History (v4.1, review Z2; superseded by TUBE25, D56): drawn precision tube 35 x 1.5 ordered "OD 35 -0.05/0".
TUBE35 = Spec(D=35.0, t=1.5, od_window=(34.95, 35.00), sand_above=35.00, compound_gap=0.10)
SLEEVE = Spec(D=6.0)          # brass compression-limiter sleeve, outer diameter
DOWEL = {"3": 3.0, "4": 4.0}  # ISO 8734 m6 dowel pins

# Heat-set inserts: hole diameter and length. M4L = standard-length M4; M6S = CNC Kitchen M6 short (OD 8.7, hole from
# the vendor table); M2 = CNC Kitchen M2 x 4 class (kit inserts vary).
INSERT = {"M3": Spec(hole=4.0, L=5.7), "M4": Spec(hole=5.6, L=5.7), "M4L": Spec(hole=5.6, L=8.1),
          "M6S": Spec(hole=8.0, L=6.8, D=8.7),
          "M2": Spec(hole=3.2, L=4.0)}

# ---------------------------------------------------------------------------------------------- springs and screws
# Disc springs DIN 2093: h0 = cone height, l0 = free height (review R17)
DISC_SPRING = Spec(De=6.0, Di=3.2, t=0.3, h0=0.15, l0=0.45)   # 6 x 3.2 x 0.3
CLAMP_SPRING = Spec(De=8.0, Di=4.2, t=0.4, h0=0.2, l0=0.6)    # 8 x 4.2 x 0.4 (housing studs, hanger bolts)
SETSCREW_M6 = Spec(dp_min=3.7, dp_max=4.0, pitch=1.0, hex=3.0)  # ISO 4026 M6 flat point: dp 4.0 h14

# Bearing preload spring (review Z3/Z4): music wire EN 10270-1 SH, ends closed and ground, d 0.8, De 7.0, L0 20, 7 active
# / 9 total coils. Rate from EN 13906-1 (G 81.5 GPa); tolerance DIN 2095 grade 2 (rate +-10 %, L0 +-2 %; used: +-15 % /
# +-0.4 mm). Per joint: J1 10 (friction of the floating ring, P3, and the stainless substitute, B-7), J2 6.
SPRING = Spec(d=0.8, De=7.0, L0=20.0, n=7, nt=9, G=81500.0, Rm=2200.0, k_tol=0.15, L0_tol=0.4,
              n_per_joint={"J1": 10, "J2": 6})
# What marketplaces mostly sell as "0.8 x 7 x 20" (review B-7): stainless 1.4310 (EN 10270-3: G 70 GPa; Rm ~1900 MPa at
# d 0.8, conservative), unground ends, L0 +-1. Caliper and coil-count acceptance (7 active / 9 total) keeps n; the
# design must still pass with this spring at its tolerance corners.
SPRING_SUB = Spec(d=0.8, De=7.0, L0=20.0, n=7, nt=9, G=70000.0, Rm=1900.0, k_tol=0.15, L0_tol=1.0)
# Belt-tensioner spring (review Z6): spring-backed jack screw on a floating slide; music wire d 1.0, De 8, L0 25, 6 active
# / 8 total. The pluck frequency sets the tension; the spring keeps it through temperature and belt relaxation.
TENS_SPRING = Spec(d=1.0, De=8.0, L0=25.0, n=6, nt=8, G=81500.0, Rm=2100.0, k_tol=0.15)

# Rubber stop pad cut from 15 mm sheet, Shore A 70 (review P12); a Ø2 core pin guides its root 3 mm (buckling, W14).
PAD = Spec(w=9.0, h=7.5, t=15.0, recess=4.0, pin_d=2.0, pin_in=5.0, pin_out=3.0, shore=70.0)

# --------------------------------------------------------------------------------------------------------- belts
# GT2 2 mm, fibreglass cord, per mm of width. Source: SDP-SI "Synchronous Belt Data Summary", Gates 2M PowerGrip GT2 row:
# recommended working tension 111 N per 25.4 mm (used as the allowable tight-side tension, review Z6); tensile modulus
# 18000 lbf per inch of width per unit strain; -10 % for widths below 1/2" (narrow_knock, applied to EA).
GT2_BELT = Spec(T_work_per_mm=111.0 / 25.4, EA_per_mm=18000 * 4.448 / 25.4, narrow_knock=0.9, alpha=6e-6)

# --------------------------------------------------------------------------------------------- linear guides
# Under every belt-tensioner slide (review P1): no lateral clearance in the torque path. Preload Z0 (zero clearance).
# M_R, M_P, M_Y: moment ratings (N·m); knock 0.5: use half the rating for no-name clones; drag: carriage and seals (N).
MGN9C = Spec(C0=2840.0, MR=13.05, MP=8.97, MY=8.97, knock=0.5, drag=1.0, rail_w=9.0, rail_h=6.5, H=10.0, W=20.0, L=28.9,
             screw="M3", pitch=20.0, B=15.0, C=10.0, car_thread=3.0,
             source="Lily Bearing MGN9C1R175Z0C product page (HIWIN-interchangeable); carriage hole pattern B 15 x C 10, M3 x 3 deep "
                    "(HIWIN MGN9C catalogue, m2pre L24)")
# Long block for the J1 drive deck (review D7)
MGN9H = Spec(MR=19.6, MP=18.62, MY=18.62, knock=0.5, drag=1.0, rail_w=9.0, rail_h=6.5, H=10.0, W=20.0, L=39.9,
             screw="M3", pitch=20.0, rail_hole=3.5, rail_cb=(6.0, 3.5), rail_end=7.5, car_thread=3.0,
             source="Remlagret MGN9H product page (generic, HIWIN-interchangeable); L/H/W HIWIN MGN9H; rail hole d 3.5 / D 6 / h 3.5, "
                    "end 7.5, block mounting M3 x 3 deep: Lily Bearing MGN9H HIWIN-interchangeable listings (third-party, 2026-11-26)")
# Z-head rail (D46)
MGN7H = Spec(rail_w=7.0, rail_h=4.8, H=8.0, W=17.0, L=30.8, m=0.015, screw="M2", B=12.0, C=13.0, car_thread=2.5,
             pitch=15.0, E=5.0, hole_d=2.4, cb_d=4.2, cb_h=2.3,
             source="HIWIN MG series catalogue, MGN7H block (B 12 x C 13, M2 x 2.5 deep) / MGN7R rail (H rail bottom -> block "
                    "top; holes d 2.4 / D 4.2 x 2.3, pitch 15, end 5)")

# ---------------------------------------------------------------------------------------------- Z head (module 4)
ZPULLEY = Spec(flange_od=16.0, L=16.0, hub_L=7.0, bore=5.0,
               source="GT2 20T 5 mm bore, 6 mm belt: typical listing 16 x 16 mm (flange | teeth 7 | flange | hub 7, 2 x M3 set screws); user to measure")
ZIDLER = Spec(flange_od=18.0, L=8.5, bore=5.0,
              source="GT2 20T idler, 5 mm bore, 6 mm belt, from the reference belt kit (2026-12-05): typical listing OD 18 x 8.5 mm")
PANCAKE_SHAFT = Spec(d=5.0, L=20.0, source="17HS08-1004S: 5 mm shaft, 20 mm long (typical listing); user to measure the real motor")
# Cup stack (D46, D62). Spring plunger ("level compensator"): M10 x 1 body with two nuts, plunger M5 female at both
# ends, 10 mm stroke; Schmalz FSTIm M5-IG 10 class (H 49, thread length 21; generic copies are sold as "spring buffer
# suction cup holder M10 M5 10 mm"). rest_top: plunger top above the body's thread end at rest.
ZBUFFER = Spec(thread=10.0, nut_af=14.0, nut_h=4.0, thread_L=21.0, L=49.0, stroke=10.0, rest_top=5.0, rod_d=8.0, m=0.018,
               source="spring plunger M10x1 / M5-F both ends / stroke 10 (Schmalz FSTIm M5-IG class, generic copies); user to measure")
ZFITTING = Spec(thread_L=4.0, hex_af=10.0, body_d=11.5, L=19.0, tube_od=6.0, m=0.004,
                source="push-in fitting PC6-M5 (straight, 6 mm tube, M5 male): typical listing; user to measure")
ZCUP = Spec(d=10.0, L=16.0, m=0.002, source="bellows cup Ø10 with M5 male stud (D60): typical listing incl. stud; user to measure the LINTRA kit")
# Touch-down sensor: slotted opto module (LM393 comparator, digital out, 3 pins), e.g. "FC-03 / H2010": PCB 32 x 14 x
# 1.6; fork with a 5 mm slot, arms 10 tall (beam 7 above the PCB face), 6 along the PCB, 4.5 across; one Ø3.2 hole
# 3.5 mm from the PCB end away from the fork.
ZOPTO = Spec(pcb_L=32.0, pcb_W=14.0, pcb_t=1.6, slot=5.0, arm_h=10.0, arm_t=6.0, arm_w=4.5, beam=7.0, hole_d=3.2,
             hole_x=3.5, m=0.004, source="LM393 slotted opto module (FC-03 class): typical listing; user to measure")
