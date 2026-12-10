"""What the test suite covers. Add every new module here (module-gate skill, step 8)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHYS = os.path.join(ROOT, "analysis")
LIB = os.path.join(ROOT, "hardware", "lib")

# physics scripts of the current design: results must end in **ALL CHECKS OK**
# calculations without a ledger: they must only end with exit 0 (test_physics.TestExitOnly)
EXIT_ONLY = ["coupon_fit"]      # D66: the corrections chosen from the coupon readings predict the next print
PHYSICS_CURRENT = ["cycle_v11", "cable_v11", "j1_v4", "j2_v4", "zhead_v1", "l1drive_v1", "j1deck_v1", "power_v1", "vacuum_v1"]   # also read by run_physics.py (single list)

# current CAD scripts, in build order (a module's parts before its assembly, modules before the system). Each one must end
# "RESULT: ALL CHECKS PASS" (headless, test_cad.py). "geo": the GEO dictionaries a script reads through an alias
# (alias -> "module.DICT"); the physics modules it imports are found from its import lines. "src": the module files the
# script is built from (geometry and checks), scanned with it. "report": its committed check report; every line of it
# must appear in the fresh build's output (the .brep sha256 lines are written only on export).
CAD_CURRENT = {
    "hardware/test_print/build_fit_coupon.py": {"report": "hardware/test_print/check_report.txt", "geo": {}},
    "hardware/1_base/build_parts.py": {"report": "hardware/1_base/check_report.txt", "geo": {"G4": "j1_v4.GEO", "JD": "j1deck_v1.GEO"},
                                       "src": ["hardware/1_base/base_parts.py", "hardware/1_base/base_checks.py"]},
    "hardware/1_base/build_assembly.py": {"geo": {"G4": "j1_v4.GEO"}},
    "hardware/2_elbow/build_parts.py": {"report": "hardware/2_elbow/check_report.txt", "geo": {"G1": "j1_v4.GEO", "G2": "j2_v4.GEO", "GL": "l1drive_v1.GEO", "IN2": "j2_v4.IN",
                                                "ST": "j2_v4.STOP"},
                                        "src": ["hardware/2_elbow/elbow_parts.py", "hardware/2_elbow/elbow_checks.py"]},
    "hardware/2_elbow/build_assembly.py": {"geo": {"G2": "j2_v4.GEO", "GL": "l1drive_v1.GEO"}},
    "hardware/4_head/build_parts.py": {"report": "hardware/4_head/check_report.txt", "geo": {"GZ": "zhead_v1.GEO"},
                                       "src": ["hardware/4_head/head_parts.py", "hardware/4_head/head_checks.py"]},
    "hardware/4_head/build_assembly.py": {"geo": {"GZ": "zhead_v1.GEO"}},
    "hardware/4_head/check_bench_parts.py": {"geo": {}},
    "hardware/5_electronics/build_parts.py": {"report": "hardware/5_electronics/check_report.txt", "geo": {}},
    "hardware/system/build_system.py": {"geo": {"G1": "j1_v4.GEO", "G2": "j2_v4.GEO", "GZ": "zhead_v1.GEO", "GL": "l1drive_v1.GEO"}},
    "hardware/system/build_assembly.py": {"report": "hardware/system/check_report_assembly.txt", "geo": {}},
    "hardware/system/check_mass_l2.py": {"geo": {}},
    "hardware/system/check_motion.py": {"geo": {}, "slow": True},   # starts 6 FreeCAD workers of its own
}

# committed CAD documents and the CAD baseline they must equal (test_cad.TestCommittedFiles, gap review 2026-12-11).
# The CAD tests build with GOARM_NO_EXPORT, and later builds read these committed files: a build changed and its
# baseline accepted without an export would leave stale files that every test still reads. (file, baseline, doc)
COMMITTED_CAD = [
    ("hardware/test_print/Fit_Coupon.FCStd", "test_print__build_fit_coupon", "Fit_Coupon"),
    ("hardware/1_base/Base.FCStd", "1_base__build_parts", "Base"),
    ("hardware/1_base/Base_assembly.FCStd", "1_base__build_assembly", "Base"),
    ("hardware/2_elbow/Elbow.FCStd", "2_elbow__build_parts", "Elbow"),
    ("hardware/2_elbow/Elbow_assembly.FCStd", "2_elbow__build_assembly", "Elbow"),
    ("hardware/4_head/Head.FCStd", "4_head__build_parts", "Head"),
    ("hardware/4_head/Head_assembly.FCStd", "4_head__build_assembly", "Head"),
    ("hardware/5_electronics/Electronics.FCStd", "5_electronics__build_parts", "Electronics"),
    ("hardware/system/System.FCStd", "system__build_system", "System"),
    ("hardware/system/Assembly.FCStd", "system__build_assembly", "Assembly"),
]
# folders with stl/ and step/ exports, and the document whose parts they are (each file must match its part's volume)
COMMITTED_EXPORTS = {"hardware/test_print": "Fit_Coupon", "hardware/1_base": "Base", "hardware/2_elbow": "Elbow",
                     "hardware/4_head": "Head", "hardware/5_electronics": "Electronics"}
CAD_HISTORY = ["hardware/integration_v1/", "hardware/layout/"]    # frozen history: not rebuilt, not checked

# document generators (tools/docgen/): run in this order, they rewrite every generated file below GENERATED_DIRS.
# full_guide.py runs the module guides (base, elbow, l2, head, tray) and joins them.
GENERATORS = ["tools/docgen/module1_bom_v4.py", "tools/docgen/module2_bom.py", "tools/docgen/order_list.py",
              "tools/docgen/full_guide.py"]
GENERATED_DIRS = ["docs/guides", "tools/docgen/generated"]

# mutation tests (E18: a check that cannot fail is a defect). Each entry breaks one input in a subprocess and expects
# the named check to FAIL. Code runs after "import <module> as m"; m.OUT is redirected to a temp file first.
MUTATIONS = [
    ("j2_v4", "m.STOP['ins_in'] = 19.0", "stop post fixing", "post inserts at the toe: no lever against the stop moment (m2pre L18)"),
    ("j2_v4", "m.IN['pusher_r'] = (22.2, 31.0)", "J2 pusher walls", "the old pusher radius: 0.2 mm outer pocket wall (m2pre L23)"),
    ("j2_v4", "m.RELIEF = 1.0", "glue relief", "the 1 x 1 groove that cannot hold the overfill (m2pre L22)"),
    ("l1drive_v1", "m.X_CAR = m.GEO['X_I2'] - 12.0", "sled carriage screws clear the boss", "carriage screws under the lower 608 boss (m2pre L7/L24)"),
    ("j2_v4", "m.PRINT_ANGLE = 0.01", "fixture room", "printed bores so skewed the tube socket cannot take the frame error (m2pre L9)"),
    # (j2_v4 'counterweight window' removed, review m2fix X3a: the window is the module-2 CAD check 'Step G', which fails
    #  for pads too close: one source instead of a circle model that disagreed with it)
    ("j2_v4", "m.SPAR_FREE = 400.0", "parallelism", "a long soft L1 frame that tilts J2 out of the budget (m2pre L15)"),
    ("j2_v4", "m.j1_v4.W_PRE = 17.0", "J2 cap screw start", "a cassette set so long the cap screws cannot start before the springs bear (m2pre L4)"),
    ("l1drive_v1", "m.NUT_PAST = 4.0", "jack screw tips", "a longer jack screw whose tip pocket eats the stage-1 wall (m2pre L6)"),
    ("l1drive_v1", "m.SPAR_KERF = 30.0", "L1 spars from one 1 m bar", "L1 spars too long to come from one bar (m2pre L10)"),
    ("j2_v4", "m.GLUE_FILM = 0.5", "glue relief", "a thick glue film that the relief groove cannot hold (m2pre L3)"),
    ("j2_v4", "m.j1_v4.RAIL_DRAG = 5.0", "J2 stage 1 setting", "rail drag so high the stage-1 error exceeds the TOL_MAX cap (m2pre L5/L26)"),
    ("j2_v4", "m.cycle_v11.J2_CAP_DESIGN = 0.85", "J2 fill on a 5 kg scale", "a J2 cap so high the stage-2 spring is not weighable (m2pre L5)"),
    ("j2_v4", "m.j1_v4.TENS_L0_TOL = 9.0", "J2 fork range", "a fork range whose thinnest step blocks the spring (m2pre L5)"),
    ("j1_v4", "m.TENS_L0_TOL = 9.0", "fork range", "a fork range so wide its thinnest step blocks the spring (m1final K4)"),
    ("j1_v4", "m.N_SP = 4", "preload", "too few preload springs"),
    ("j1_v4", "m.GEO['spring_r'] = 24.0", "pusher walls", "spring pockets too close to the pusher rim / nut slots (2026-11-26)"),
    ("j1_v4", "m.cycle_v11.J1_CAP_DESIGN = 2.6", "belts", "belt cap above the GT2-15 rating"),
    ("j1_v4", "m.Q_GAP = 0.9", "plate gap", "pusher hits the spring plate at the shortest working length"),
    ("j1_v4", "m.N_SP = 8", "preload substitute", "8 springs fail with the marketplace stainless spring (review B-7)"),
    ("j1_v4", "m.SCALE_TOL = 0.08", "tension setting", "a kitchen scale that is 8 % off (review B-6)"),
    ("j1_v4", "m.MU_THREAD = 0.6", "nut torque", "dry, rough printed thread: the nut cannot be set by hand"),
    ("j1_v4", "m.params.PRINT['boss_bias'] = -0.10", "sand band", "an undersize printed band leaves nothing to sand (S13)"),
    ("j1_v4", "m.RIB_CLEAR = 0.04", "rib interference", "bond ribs that print into interference (E20/S13)"),
    ("j1_v4", "import types; m.TUBE = types.SimpleNamespace(D=25.0, t=2.0, od_accept=(23.5, 25.4))", "tube gap", "a thin tube leaves > 1 mm glue gap"),
    ("j1_v4", "m.BATCH_VAR = 0.25", "spring acceptance", "acceptance threshold above what good springs reach (S2)"),
    ("j1_v4", "m.RIM_T = 1.5", "plate rim", "thin spring-plate rim (S7)"),
    ("j1_v4", "m.NUT_H = 0.7", "thread", "short nut: printed thread overloaded (S7)"),
    ("j1_v4", "m.W_PRE = 15.0", "nut start", "cassette too long: the nut cannot reach its thread (S1)"),
    ("j1_v4", "m.FORK_TOL = 0.30", "tension setting", "a printed fork with 0.3 mm step error (S4)"),
    ("j1_v4", "m.SQNUT = (4.0, 1.8)", "cassette nuts", "small square nuts crush the PETG under the cassette load (R2)"),
    ("j1_v4", "m.SLOT_ROOF = 3.0", "cassette screw tip", "nut slot low in the pusher: the screw hits the housing top (R2)"),
    ("j1_v4", "m.TUBE_T_MIN = 0.3", "tube stress", "a very thin accepted tube wall (R7)"),
    ("j2_v4", "m.j1_v4.CLEAR_UP = (0.04, 0.16)", "height drift", "a loose J1 floating ring: the height map drifts beyond the touch window (R1)"),
    ("j2_v4", "m.BUFFER = 2.0", "z stop", "a cup buffer shorter than the Z stop distance (R1)"),
    ("l1drive_v1", "m.M2_RAIL_Y = -12.0; m.GEO = m.geo()", "M2 rail clear", "M2 rail moved onto the lower 608 boss (S2-7)"),
    ("l1drive_v1", "m.SLED_T = 10.0; m.GEO = m.geo()", "stage-2 pitch height", "thicker sled lowers the carriage face: band 26 mm above it"),
    ("l1drive_v1", "m.NUT['M4'] = (9.0, 3.2); m.GEO = m.geo()", "nut bosses", "nut slot wider than its boss wall allows (S2-6)"),
    ("l1drive_v1", "m.WASHER['M3'] = (5.0, 0.8)", "spring seats", "no large washer: the M3 head slips into the spring"),
    ("l1drive_v1", "m.TRAVEL = 6.0", "sled travel room", "travel larger than the gap to the tail wall"),
    ("j1deck_v1", "m.FOOT_Z0 = 4.2; m.GEO = m.geo()", "deck stack fit", "foot on the shell floor (E26)"),
    ("j1deck_v1", "m.MOTOR_FACE = 39.5; m.GEO = m.geo()", "deck stack fit", "motor face on the 20T hub (pilot forgotten, D2)"),
    ("j1deck_v1", "m.JACK_Z = 95.0; m.GEO = m.geo()", "deck stack fit", "knob on the motor top (D1/D2)"),
    ("j1deck_v1", "m.ARM_LOW_Y = 17.0", "arm step clear of the strand", "arm step into the stage-2 strand (D18)"),
    ("j1deck_v1", "m.SHOULDER_D = 12.0", "shoulders on the outer rings", "shoulder rubbing the rotating inner ring (D15)"),
    ("j1deck_v1", "m.ST1_Z0 = 16.8; m.GEO = m.geo()", "axial float", "608 span that binds at the short print corner (D5)"),
    ("j1deck_v1", "m.RAIL_L = 100.0; m.GEO = m.geo()", "carriages on the rail", "a 100 mm rail: the hanger carriage runs off its end"),
    ("j1deck_v1", "m.WALL_Y = (31.0, 51.0); m.GEO = m.geo()", "wall clear of the 90T", "cage wall against the 90T flange"),
    ("j1deck_v1", "m.WALL_L = 8.0", "shaft tilt", "a short cage wall twists: the shaft tilts past 1/4 deg"),
    ("j1deck_v1", "m.K_INS = (2e3, 2e6)", "rail inserts sustained", "rail screws into stiff bushings: the pitch lands on 1-2 inserts"),
    ("j1deck_v1", "m.SHAFT_SET = 1.5", "deck stack fit", "shaft glued 1.5 mm off: the lower inner ring is no longer fully on the shaft"),
    ("j1deck_v1", "m.MG = m.params.MGN9C", "carriage combined", "MGN9C carriages: the hanger couple + roll exceed the halved rating (D7)"),
    ("j1deck_v1", "m.SHAFT_STOCK = (40.0, 50.0); m.GEO = m.geo()", "shaft length", "no stock shaft long enough for the 608 span"),
    ("j1deck_v1", "m.SCREW_STOCK = (40.0, 45.0, 50.0)", "screw length", "M4 × 50 too short: no thread start at the spring free length (D1)"),
    ("j1deck_v1", "m.POST = (14.0, 10.0)", "post nut boss", "post too narrow for the M4 nut walls"),
    ("j1deck_v1", "m.LUG_T = 6.0", "lug nut boss", "thin hanger lug round the nut slot"),
    ("j1deck_v1", "m.POST_I_DU = -12.0; m.GEO = m.geo()", "cage post on the arm", "cage post overhangs the arm boss"),
    ("j1deck_v1", "m.KNOB = (14.0, 15.0)", "jack chains apart", "long knobs: the two pull screws meet"),
    ("j1deck_v1", "m.SHAFT_END_GAP = -2.0; m.GEO = m.geo()", "deck stack fit", "shaft pushed up: the relief undercuts the cage post root (j1cad2 H2)"),
    ("j1deck_v1", "m.G_ST = 1e3", "rail inserts sustained", "a torsionally soft rail: the slide roll lands on one insert (j1cad2 H7)"),
    ("j1deck_v1", "m.TS = m.params.Spec(**{**dict(m.TS), 'De': 12.0})", "spring seats", "spring wider than the washer"),
    ("j1deck_v1", "m.POST = (6.0, 14.0)", "post bending", "a thin post bends under the spring pull"),
    ("j1deck_v1", "m.TRAVEL = 16.0; m.GEO = m.geo()", "carriages apart", "long travel: the two carriages touch"),
    ("j1deck_v1", "m.SIG_SHAFT = 15.0", "shaft bending", "a soft shaft"),
    ("j1deck_v1", "m.SIG_PETG = 0.4", "cage stress", "a cage material far weaker than PETG"),
    ("j1deck_v1", "m.SIG_PETG = 0.4", "608 seat pressure", "a seat material far weaker than PETG"),
    ("j2_v4", "m.IN['spar_wall'] = 0.5", "root sockets", "thin socket walls under the L2 spars (S2-11)"),
    ("zhead_v1", "m.BELT_Y = 12.0; m.GEO = m.geo()", "belt beside carriage", "belt plane moved onto the carriage"),
    ("vacuum_v1", "m.cy.VAC['dp_hold'] = 6.5e3", "hold at threshold", "the old 6.5 kPa grip threshold: a 2.2 g sideways jerk drops a Yunzi"),
    ("vacuum_v1", "m.CUP = 'flat 10'", "cup seals on the dome", "a flat 10 mm cup leaks on the Yunzi dome"),
    ("power_v1", "m.CAP_UF = 470.0; m.REGEN_LOSS = 0.0", "driver supply", "470 uF caps and no winding loss credited: the arm's 1.2 J pumps the bus past the TMC2209 limit"),
    ("power_v1", "m.PUMP['I'] = 2.5", "12 V buck load", "a pump that draws 2.5 A overloads the LM2596"),
    ("zhead_v1", "m.FLANGE_GAP = -30.0; m.GEO = m.geo()", "motor over the spar block", "pulley (and motor) moved down into the L2 spars"),
    ("zhead_v1", "m.BELT_Y = 18.0; m.GEO = m.geo()", "motor heads clear", "motor centred on the old belt plane: a head under the rail (S2-1)"),
    ("zhead_v1", "m.WEB_T = 6.0; m.GEO = m.geo()", "shaft reach", "thicker web: the 20 mm shaft no longer reaches the hub"),
    ("zhead_v1", "m.IDLER_TRAVEL = 0.5; m.GEO = m.geo()", "idler travel", "slot too short for the cut tolerance"),
    ("zhead_v1", "m.A['rail_z0'] = 70.0; m.GEO = m.geo()", "head over stones", "head plate lowered onto the stones"),
    ("zhead_v1", "m.BUMPER = 40.0; m.GEO = m.geo()", "carriage on rail", "stroke shifted off the rail top"),
    ("zhead_v1", "m.TRIGGER = 6.0; m.GEO = m.geo()", "plunger over-travel after trigger", "late trigger: Z cannot stop inside the plunger stroke (D62)"),
    ("zhead_v1", "m.OPTO_GAP = 4.0; m.GEO = m.geo()", "fin through the beam", "opto set off the wall without a longer fin (D62)"),
    ("zhead_v1", "m.FIN_R = 20.5; m.GEO = m.geo()", "fin clear of the fork bottom", "fin long enough to hit the PCB (D62)"),
    ("zhead_v1", "m.COLLAR_T = 2.0", "fitting thread engaged", "thick collar floor: the fitting barely starts its thread (D62)"),
    ("zhead_v1", "m.BUF = m.params.Spec(**dict(m.BUF, L=60.0)); m.GEO = m.geo()", "hose bend room", "fitting so high the hose kinks at the slider (D62)"),
    ("zhead_v1", "m.CAGE_WALL = 0.8", "cage root bending", "paper-thin cage walls (D62)"),
    ("zhead_v1", "m.CLAMP = (14.0, 22.0); m.GEO = m.geo()", "z belt clamp teeth", "short clamp: 2 teeth per belt end (D62)"),
    ("zhead_v1", "m.CAGE_FLOOR = 15.0; m.GEO = m.geo()", "plunger nuts on thread", "thick cage floor: the lower nut runs off the thread (D62)"),
    ("j2_v4", "m.N_SP = 5", "preload substitute", "5 springs fail with the marketplace stainless spring (S3)"),
    ("j2_v4", "m.V_TOL = 0.2", "parallelism", "a warped fixture V-block (S6)"),
    ("j1_v4", "m.PUSHER = (2.0, 2.0); m.GEO['pusher_body'] = (106.0, 108.0)", "pusher ring", "2 mm pusher (review P5)"),
    ("j1_v4", "m.MU_RING = 0.6", "preload", "dry, sticking upper ring"),
    ("j2_v4", "m.IN['gap_floor'] = 1.2; m.GEO = m.stack()", "gaps", "rotor-floor gap below 1.5 at the worst corner"),
    ("j2_v4", "m.cycle_v11.J2_CAP_DESIGN = 1.0", "tensioners", "J2 cap above the GT2-9 rating"),
    ("j2_v4", "m.ERR['jog'] = 0.8", "calibration", "sloppy calibration jog"),
    # cycle time and cables (gap review 2026-12-11: these had no mutation; speed target is the headline D48 check)
    ("cycle_v11", "m.SF = 2.5", "speed target", "more torque reserve: slower moves miss the 2 s target"),
    ("cycle_v11", "m.J1_CAP_DESIGN = 3.0", "J1 belt tight side", "J1 planner cap above the GT2-15 rating"),
    ("cycle_v11", "m.J2_CAP_DESIGN = 2.0", "J2 belt tight side", "J2 planner cap above the GT2-10 rating"),
    ("cable_v11", "m.WIRE['24AWG']['a'] = 0.1; m.RES = m.bundles()", "current J2 motor 24AWG", "thin wire for the J2 motor"),
    ("cable_v11", "m.HOSE['od'] = 12.0; m.RES = m.bundles()", "clearance anchor ring P18 (Ø13)", "a fat hose"),
    ("cable_v11", "m.HOSE['R_min'] = 60.0; m.RES = m.bundles()", "bend hose, anchor → floor (J1)", "a stiff hose"),
    ("cable_v11", "m.SLACK = 0.0; m.RES = m.bundles()", "slack and bow", "no slack between the ties"),
    ("cable_v11", "m.TWIST['J1'] = (-200.0, 200.0); m.RES = m.bundles()", "Greenhill J1", "more J1 twist than the stops allow"),
    ("cable_v11", "m.T_SHARE = 0.001; m.RES = m.bundles()", "twist J1", "twist torque budget near zero"),
]

FREECADCMD = "freecadcmd"
