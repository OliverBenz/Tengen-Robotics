"""Power architecture and budget (risk register R5, 2026-12-01).

One external 24 V brick (D46: the motors need 24 V) feeds the three TMC2209 directly. Two LM2596 buck modules make
12 V for the pump (DEWIN 12 V, D44) and 5 V for the Pico 2, the vent valve (YINETTECH 5-6 V, D44), the opto and the
switches. No mains inside the printed base.

Checks (each fails on a wrong input, E18):
  - brick load at the worst instant (all three motors at their peak electrical power, pump on, valve on) <= 80 % of
    rating
  - driver supply: brick tolerance + deceleration pump-up stays under the TMC2209 maximum
  - each buck: load <= 70 % of its rating and its input range covers the brick
  - the valve and the pump see their rated voltage
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify  # noqa: E402

import cycle_v11  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "power_v1.md")

# ---------------------------------------------------------------- sourced or assumed values
# shopping list: 24 V 4-5 A brick; regulated bricks hold +-5 % (typical listing)
BRICK = dict(V=24.0, I=5.0, tol=0.05)
# TMC2209 datasheet: VS 4.75...29 V absolute max; 28 V used as the working max
TMC_VMAX = 28.0
# V rise of the 24 V rail when the arm decelerates (bulk 470 uF at each driver; estimate: J1 braking energy into the
# caps, see dv_brake below)
PUMP_UP = 1.0
BUCK = dict(Vin_max=40.0, I=3.0, eta=0.85)     # LM2596 module listings: 4.5-40 V in, 3 A (derated to 70 %)
PUMP = dict(V=12.0, I=0.6)                     # ASSUMED: mini 12 V diaphragm pumps list 0.3-0.6 A; the builder measures
# YINETTECH 5-6 V NC: ASSUMED <= 0.4 A (mini solenoid listings 0.15-0.4 A); user measures
VALVE = dict(V_lo=5.0, V_hi=6.0, I=0.4)
# A at 5 V: Pico 2 under load, opto LED + pull-ups, driver logic
LOGIC_5V = dict(pico=0.10, opto_switches=0.05, tmc_vio=0.03)
# bulk capacitor per driver (electrolytic, low ESR): first run with 470 uF gave 28.7 V > 28 V, so 1000 uF / 35 V (0.5
# EUR each)
CAP_UF, CAP_V = 1000.0, 35.0
DRV_ETA = 0.85                                 # driver + wiring efficiency (chopper losses)
DERATE_BRICK, DERATE_BUCK = 0.80, 0.70

# motors: J1, J2 = 38 mm NEMA 17 at I_RUN; Z = pancake at 80 % of rated (cycle_v11 tables)
MOT = [("J1", cycle_v11.MOTORS["NEMA17-38"], cycle_v11.I_RUN),
       ("J2", cycle_v11.MOTORS["NEMA17-38"], cycle_v11.I_RUN),
       ("Z", cycle_v11.MOTORS["NEMA17-20 pancake"], cycle_v11.MOTORS["NEMA17-20 pancake"]["I_r"] * 0.8)]


def motor_peak_w(mot, I_set, V):
    """Upper bound of the supply power one motor can draw: copper loss of both phases at the set current plus the
    largest mechanical power the torque curve allows at this supply (all motors at that peak at once = worst case)."""
    cu = 2 * I_set ** 2 * mot["R"]
    mech = max(cycle_v11.torque_avail(mot, r * 2 * math.pi / 60, V,
                                      I_set) * r * 2 * math.pi / 60 for r in range(10, 2001, 10))
    return cu, mech


# share of the deceleration-half winding + friction loss credited against the returned energy (1 = all)
REGEN_LOSS = 1.0


def regen_energy():
    """Worst energy the J1/J2 drivers can push back into the bus over one leg (review 2026-12-08: the old bound counted
    the rotors only). Design operating point of cycle_v11 (24 V, pick (+-290, 120), belt caps); for every tray -> board
    leg: kinetic energy at the leg's peak speed (2-link M(q) + motor rotors through N1, N2) minus what the deceleration
    half dissipates on its own: both phases of J1 and J2 at I_RUN in their winding resistance (the chopper keeps the
    current)
    and the joint friction T_FRIC over each joint's remaining travel. Returns (KE, returned, leg)."""
    cv = cycle_v11
    A = cv.arm(cv.arm_v1.cad_lists(cv.arm_v1.load()), cv.Z_OPTIONS[1][1], cv.Z_OPTIONS[1][2])
    mot = cv.MOTORS["NEMA17-38"]
    o = (cv.TAU1_CAP, cv.TAU2_CAP)
    cv.TAU1_CAP, cv.TAU2_CAP = cv.J1_CAP_DESIGN, cv.J2_CAP_DESIGN
    worst = (0.0, 0.0, "")
    try:
        for tx in (0.290, -0.290):
            q0 = cv.ik(tx, 0.120)
            for (x, y) in cv.board_points():
                q1 = cv.ik(x / 1000, y / 1000)
                T = cv.leg_time(A, q0, q1, 24, mot)
                d1, d2 = q1[0] - q0[0], q1[1] - q0[1]
                i = len(cv.MT_V) // 2
                v, s_ = cv.MT_V[i] / T, cv.MT_S[i]
                w1, w2, q2 = d1 * v, d2 * v, q0[1] + d2 * s_
                cq = math.cos(q2)
                M11 = A["I1"] + A["I2"] + A["m2"] * cv.L1 ** 2 + 2 * A["hc"] * cq
                M12, M22 = A["I2"] + A["hc"] * cq, A["I2"]
                ke = 0.5 * (M11 * w1 * w1 + 2 * M12 * w1 * w2 + M22 * w2 * w2) + 0.5 * mot["J"] * ((
                    cv.N1 * w1) ** 2 + (cv.N2 * w2) ** 2)
                loss = REGEN_LOSS * (2 * (2 * cv.I_RUN ** 2 * mot["R"]) * T / 2 + cv.T_FRIC * (abs(d1) + abs(d2)) / 2)
                if ke > worst[0]:
                    worst = (ke, max(ke - loss, 0.0), f"({tx * 1000:+.0f}, 120) → ({x:.0f}, {y:.0f}) in {T:.2f} s")
    finally:
        cv.TAU1_CAP, cv.TAU2_CAP = o
    return worst


def main():
    out = []
    pr = out.append
    L = verify.Ledger("power_v1")
    check = L.check
    V = BRICK["V"]
    pr("# Power architecture and budget (risk R5)\n")
    pr("Generated by `analysis/power_v1.py`. One external **24 V** brick → three TMC2209 (J1, J2, Z) directly; "
       "LM2596 **24 → 12 V** for the pump; LM2596 **24 → 5 V** for the Pico 2, the vent valve, the opto and the "
       "switches. Pump and valve switched by logic-level MOSFETs with flyback diodes.\n")
    pr("| Load | Rail | Peak power [W] | From the brick [W] |")
    pr("|---|---|---|---|")
    p24 = 0.0
    for nm, mot, I_set in MOT:
        cu, mech = motor_peak_w(mot, I_set, V * cycle_v11.V_EFF)
        p_in = (cu + mech) / DRV_ETA
        p24 += p_in
        pr(f"| motor {nm} ({I_set:.1f} A): copper {cu:.1f} + mechanical {mech:.1f} | 24 V | {cu + mech:.1f} | "
           f"{p_in:.1f} |")
    p_pump = PUMP["V"] * PUMP["I"]
    i5 = VALVE["I"] + sum(LOGIC_5V.values())
    p5 = 5.0 * i5
    p24 += p_pump / BUCK["eta"] + p5 / BUCK["eta"]
    pr(f"| pump ({PUMP['I']} A, assumed) | 12 V buck | {p_pump:.1f} | {p_pump / BUCK['eta']:.1f} |")
    pr(f"| valve ({VALVE['I']} A, assumed) + Pico + opto/switches + driver logic | 5 V buck | {p5:.1f} | "
       f"{p5 / BUCK['eta']:.1f} |")
    i24 = p24 / V
    pr(f"| **total, worst instant** | | | **{p24:.0f} W = {i24:.2f} A at 24 V** |\n")
    L.value("p24_peak_w", p24, "W")
    pr(f"- Brick {V:.0f} V {BRICK['I']:.0f} A: worst-instant load {i24:.2f} A ≤ {DERATE_BRICK * 100:.0f} % = "
       f"{DERATE_BRICK * BRICK['I']:.1f} A → "
       f"**{check('brick load', value=i24, limit=DERATE_BRICK * BRICK['I'], unit='A', ref='R5')}**. Typical draw is "
       f"far lower (motors rarely at peak power together; holding current only between moves).")
    # driver supply: tolerance + braking pump-up into the bulk caps
    E_ke, E_brake, leg_w = regen_energy()
    C_bulk = 3 * CAP_UF * 1e-6
    dv_brake = math.sqrt(V ** 2 + 2 * E_brake / C_bulk) - V
    v_drv = V * (1 + BRICK["tol"]) + max(dv_brake, 0.0)
    pr(f"- Driver supply: {V:.0f} V +{BRICK['tol'] * 100:.0f} % + braking pump-up {dv_brake:.2f} V (worst leg "
       f"{leg_w}: arm + rotor kinetic energy {E_ke * 1000:.0f} mJ at peak speed, minus the copper loss of J1 and J2 "
       f"at their set current and the joint friction over the deceleration half = {E_brake * 1000:.0f} mJ returned, "
       f"into 3 × {CAP_UF:.0f} µF; the brick sinks nothing) = {v_drv:.1f} V ≤ {TMC_VMAX:.0f} V → "
       f"**{check('driver supply', value=v_drv, limit=TMC_VMAX, unit='V', ref='TMC2209 VS')}**. Each driver board "
       f"gets a {CAP_UF:.0f} µF / {CAP_V:.0f} V low-ESR capacitor at its VM pins (carrier boards have 100 µF only) "
       f"→ capacitor rating **{check('capacitor rating', value=v_drv, limit=CAP_V, unit='V')}**.")
    i12_in = p_pump / BUCK["eta"] / V
    pr(f"- 12 V buck: {PUMP['I']:.2f} A ≤ {DERATE_BUCK * 100:.0f} % of {BUCK['I']:.0f} A → "
       f"**{check('12 V buck load', value=PUMP['I'], limit=DERATE_BUCK * BUCK['I'], unit='A')}**; input {v_drv:.1f} "
       f"V ≤ {BUCK['Vin_max']:.0f} V → "
       f"**{check('buck input range', value=v_drv, limit=BUCK['Vin_max'], unit='V')}** (same module for 5 V).")
    pr(f"- 5 V buck: {i5:.2f} A ≤ {DERATE_BUCK * BUCK['I']:.1f} A → "
       f"**{check('5 V buck load', value=i5, limit=DERATE_BUCK * BUCK['I'], unit='A')}**. Set with the trimmer "
       f"before connecting anything (multimeter): 12.0 V and 5.0 V.")
    ok_v = VALVE["V_lo"] <= 5.0 <= VALVE["V_hi"]
    pr(f"- Valve rated {VALVE['V_lo']:.0f}–{VALVE['V_hi']:.0f} V on the 5.0 V rail → "
       f"**{check('valve voltage', ok_v)}**; pump 12 V on its own buck (PWM straight from 24 V would double its "
       f"peak voltage) → **"
       + check("pump voltage", PUMP["V"] == 12.0) + "**.")
    L.value("i24_peak_a", i24, "A")
    L.value("v_driver_max", v_drv, "V")
    pr("\n## Wiring rules (manual)\n")
    pr("- One star point: brick (−) → driver GNDs, buck GNDs and the Pico GND meet on one terminal strip in the base.")
    pr("- 24 V through a 5 A blade fuse right after the DC jack; a rocker switch before the fuse.")
    pr("- Never plug or unplug a motor while the drivers are powered (TMC2209 damage).")
    pr(f"\n## Verdict\n\n**{L.verdict()}**\n")
    pr("## Assumptions\n")
    pr(f"- Pump {PUMP['I']} A and valve {VALVE['I']} A are listing-class assumptions until measured; both bucks "
       f"keep ≥ 2× margin for a larger value.")
    pr("- Motor data, I_RUN and the torque model come from `cycle_v11` (single source).")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    return L.write(os.path.splitext(OUT)[0] + ".json")


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
