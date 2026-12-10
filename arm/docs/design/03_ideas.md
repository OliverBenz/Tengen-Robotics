# General design ideas (re-derive before use)

These ideas are common practice for small SCARA and printed arms, collected at the start of the project (D8). Every
idea is re-derived from our own requirements before we use it; no dimensions, geometry, mechanisms or layouts are
copied from anyone. Product-specific mechanisms of commercial Go robots are excluded (D9).

## Generally useful ideas (re-derive before use)
| # | Idea | Our take |
|---|---|---|
| I1 | Size the reach from the board: far corner plus about 3–5 % margin; the near corner sets the minimum reach and the elbow fold | Already our method, in 12_constraints_workspace. Our envelope is larger, so our numbers are our own |
| I2 | Use an `atan2`-based inverse kinematics (IK) with **one global elbow sign** and explicit limit checks, and avoid `atan(x/y)` with quadrant fix-ups | Adopt in firmware/host |
| I3 | The board-to-arm transform must be fixed, so register the board mechanically to the robot. Use two dowels (one round, one slotted) to avoid over-constraint | Our own variant: a baseplate or locator for the board, plus software corner calibration (D6). Not the clip-in-feet scheme |
| I4 | **Tipping:** a long cantilevered arm needs ballast or a wide footprint under the base | Check the overturning moment once the link masses are known |
| I5 | **Magnetic encoders on the joint output** (for example AS5600 with a diametric magnet on the hollow axis) remove belt backlash from the position estimate | **Option** for J1/J2 if belt play limits accuracy. Common off-the-shelf part |
| I6 | **No play in torque paths:** use tight bolt holes or keys | Already a principle, in 02_design_principles |
| I7 | **Fit coupons** before big prints, and tune XY compensation | Already in 11_constraints_printer_material |
| I8 | **Base rigidity:** a thick, ribbed J1 deck; a metal plate or turntable bearing as options | Highly relevant, because our reach is about 600 mm |
| I9 | Use a **synchronised multi-axis planner** (GRBL-style) rather than independent per-motor profiles | Adopt in the firmware choice |
| I10 | **CNC shield gotchas:** A-axis clone jumpers on D12/D13; EN (D8) must be LOW; the Z-limit pin varies between clones. (D8, D12 and D13 here are Arduino pins, not decisions) | Check during electronics bring-up |
| I11 | **Cable management:** high-flex cable, service loops, J1 rotation limit well under 360°, keep cables away from pulley nuts | Adopt. The vacuum hose also runs this way (D10) |
| I12 | A Tr8×2 screw is self-locking and doesn't back-drive | Relevant if any screw-driven Z is used |
| I13 | **Stow pose:** fold the arm to a defined rest position after every move or at power-off | Adopt. Rest on the robot side, clear of the human (D12) |
| I14 | **Safety:** stop on blockage or contact and don't push | Adopt as a requirement (stall or lost-step detection; option I5 helps) |
| I15 | Engine integration through **GTP** (Go Text Protocol; for example KataGo) on a separate host | Later scope; GTP is an open standard |
