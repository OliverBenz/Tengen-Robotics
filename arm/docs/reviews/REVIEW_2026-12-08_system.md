# Review: calculations and Python, whole system (2026-12-08)

Independent reviewer (separate agent) re-ran all 12 physics scripts: every result file reproduces byte-for-byte.
Confirmed consistent: cycle 1.91 s mean / 2.82 s worst, J1 belt 65.3 of 65.6 N, J2 belt 38.9 of 43.7 N, ratios 18:1 / 12:1,
belt lengths 240/310/202/900, vacuum grip 1.06 ≥ 1.02 N at 21 kPa, spring counts 10/6, J1 stops [−60, 170] vs soft −50…160.
Each finding below was **verified by the design engineer before acting** (project rule: verify, don't accept blindly).

| # | Finding | Verified? | Response |
|---|---|---|---|
| 1 | `power_v1` braking bound counts only the motor rotors (0.13 J); arm KE is 1.23 J | **Yes** (1226 mJ reproduced) | `regen_energy()`: worst leg KE minus copper loss (J1+J2 at I_RUN) and friction over the deceleration half → 0 mJ returned (≈ 6.7 J dissipated). Check now shows it instead of assuming it. |
| 2 | `check_motion` J1 limits typed (−60 came from `glue_j1` by coincidence) | Yes | Reads `P.J1["soft_deg"]`, `P.J1["stop_deg"]`. |
| 3 | Board, pick, bin positions typed in 6+ places (H12) | Yes | `params.LAYOUT` + `params.grid_points()`; used by `build_system_v1`, `check_motion`, `cycle_v11`, `vacuum_v1`, `j2_v4`. Concept scripts left as records. |
| 4 | `build_layout.py` stale, its scan cannot fail | Yes | Marked superseded (kept as the D26 record); `check_motion.py` checks reach and collisions with the real parts. |
| 5a | Right bin centre 0.7° inside the J1 soft limit | Yes (159.3°) | Bin drop point (±290, 10), inside the bin: J1 149°. |
| 5b | Board placement window −6.1 / +3.5 mm; far side unchecked | Yes | Far-side check added to `j2_v4` §5 (≥ 3 mm). Lowering the J2 soft-lo limit was rejected: the released module 2 home cam needs the lever released ≥ 1° below it. Window recorded in docs/design/90 as a setup rule. |
| 5c | Far corner r 587.7 > docs/design/12 rule 2L·0.97 | Yes | docs/design/12 rule marked superseded by the J2 soft limit (r ≤ 590.9). |
| 6 | `build_system_v1` "soft limits" check tests J2 against the hard stops | Yes | Board/tray/bin poses vs soft limits; homing sweep kept separate. |
| 7 | CLAUDE.md / docs/design/README stale (310 belt width, d, J2 limits, L1 tube, 3 s) | Yes | Corrected (D51, Y7, `params.L1_SPAR`, D48). |
| 8 | No L2-side mass check vs the cycle allowance | Yes (none existed) | `hardware/system/check_mass_l2.py`: CAD L2 side 592 g vs 749 g, first moment −6 %, Izz −8 % → cycle model holds. |
| 9 | `drivetrain.py` belt-load table stale | Yes | Table removed; points to `cycle_v11` §5b and `j1_v4`/`j2_v4`. |
| 10 | `cycle_v11`: literal 15, mislabelled row, unused arg | Yes | `BELT_J1`; row relabelled "v1.0 trays"; `z_drive_check` radius from the pulley pitch (451 → 450 rpm). |
| 11a | Vent release modelled fully choked; ratio 0.605 is subsonic | Yes | Integrated choked→subsonic inflow: release 46 → **62 ms**, still ≤ 80 ms. |
| 11b | `board_points()[::3]` subsample | Checked | Kept: every third point covers each row and column end; peak error < 2 % (adjacent points differ by one pitch). |
| 12 | `build_assembly` J1 limit check compares with itself; spar radius typed | Yes | Compares with `P.J1["stop_deg"]`; radius `P.TUBE.D / 2`. |
| 13 | `params.ARM` comments stale | Yes | Updated. |

## Range of motion with every part (`hardware/system/check_motion.py`, report `check_report_motion.txt`)

The arm has grown bulkier since the D26/D57 sweeps (pancake head, every screw drawn), so the full assembly was swept again.
Each failure was judged before the check was changed:

| Check | First result | Verdict | Action |
|---|---|---|---|
| [5] J2 at the hard stop | spar 2.5 mm from the low stop pad | Designed: the L2 root lands on the pad | Stop parts checked apart incl. 1° stall overtravel: 1.71 mm, no contact |
| [6] J1 at −60° | rotor touches `V_pad_lo`, lever gap 0.6 → 0.2 mm, rotor 2.2 mm from `P16_stop_block` | Designed: the dog lands on the pads held by P16 and the home cam rides the lever; module 1 v4 [3]/[7] check them (dog to block 1.52 mm at worst pad deflection) | Excluded from [6], with a pointer to module 1 |
| [6] rotor vs deck | rotor underside 2.34 mm over the intermediate pulley (J1 24°, 1° sweep of that pair) | Vertical stack gap inside module 1; module 1's rotating-to-stationary rule is ≥ 1.5 mm (Y13d/G4), the 3 mm arm margin is for the arm vs the world | Rotor vs deck judged at 1.5 mm, rotor vs environment at 3 mm |
| [7] travel height | cup touches the top plate when folded over the base | Expected: D57 lifts Z over the top plate +15 mm | Check now asserts every near pose has the cup inside that zone and no target lies in it |
| [7] top of stroke | head's M3 × 20 tensioner screw 2.15–2.7 mm over top-plate M4 heads | Real but only at J2 ≥ 162° (no commanded pose: highest 160.8°, stow 160°), reached only by J1 homing with J2 unknown, Z up, slow | Accepted at ≥ 2 mm, no contact, for homing-only poses; commanded poses keep 3 mm |

Clearances at the targets: 7.1 mm at travel (head frame over the top plate at (69, 100)), nothing within 15 mm when placing,
L2/head vs L1 4.97 mm over the J2 range. Reach: grid J1 −9…132°, J2 23…161°; bins J1 −27…149°.
