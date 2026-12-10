# Design principles & concept trade-offs

These are our own design considerations, based on general engineering practice. No external product designs are used.

## Z-axis placement trade-off
| | Front Z (actuator at the arm tip, fixed arm plane) | Base Z (lifts the whole arm) |
|---|---|---|
| Moving mass during Z | Small (gripper only) | Whole arm |
| Mass at the arm tip | Higher, adding inertia and sag at 600 mm reach | Lower |
| Arm height | Fixed, low and stiff; can sit just above the stones | Moves; needs guide rods and a tall column |
| Parts | Needs a small actuator at the tip, such as a cheap stepper | Uses the 10 mm rods, LM10UU bearings and Tr8 screw on hand |
| Wiring | Z motor wires run through J1 and J2 | Simpler |

## Buildability (D47, binding)
The builder is an inexperienced home tinkerer. The buildability rules B-1…B-6 are in `91_decisions.md` under D47,
amended by D49. In short:
- Hand tools, a hand drill and hand sanding (sparingly). Re-tightening reachable screws is fine.
- No lapping, no shimming, and no measuring tools beyond calipers.
- Calibrate in software.
- At most 30 steps and at most 15 printed parts per module.
- Buy precision (bearings, shafts, metal pulleys) rather than build it from printed parts and adjustment.

## General design principles
1. **Torque paths must have no play.** Clearance bolts in joints that transmit torque cause backlash. Use tight holes,
   keys or dowels, or clamping friction instead.
2. **Print fit-test coupons** for every bearing and rod seat before printing large parts.
3. **Build in belt tensioning**, with slotted motor mounts or adjustable idlers.
4. **Plan cable routing** through hollow joints from the start.
5. **Split large parts** and keep each print under about 10 h.
6. **Assembly stays doable for one person at home** (user, 2026-11-24). The builder orders and assembles everything
   alone. Every design change is checked against the manual steps it touches:
   - no third hand and no tools beyond the BOM tool list;
   - no step that is easy to get wrong without noticing (use self-locating or captive parts and asymmetric features);
   - every irreversible step (match-drilling, glue) is flagged and placed after a check.

   Every module review includes an assembly-doability pass.
