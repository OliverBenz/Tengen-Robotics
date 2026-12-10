# Sente, the Tengen Go arm

Sente (先手, "the move that keeps the initiative") is a 3D-printed SCARA arm that plays Go on a real board. It sits
opposite the human player, takes its stones from tray modules beside its base and places them on a 19 × 19 board (also
13 × 13 and 9 × 9). [Tengen-Go](https://github.com/OliverBenz/Tengen-Go) tells it where to play.

<p align="center">
  <img src="docs/img/sente_hero.png" alt="CAD render of the Sente arm placing a stone on a 19 by 19 board, with stone trays and prisoner bins beside its base" width="700">
</p>

### Views

The whole system in one scene: the full CAD model of the arm with every screw, a 424 × 460 × 65 mm board with a game in
progress, and the stone trays and prisoner bins at their planned places (the trays are not designed yet and are shown as
plain boxes). The arm holds a black stone over its next point. All pictures come from
[`hardware/system/render_hero.py`](hardware/system/render_hero.py) and live in [`docs/img/`](docs/img/).

| | |
|---|---|
| ![The player's view across the board](docs/img/sente_human_view.png) | ![Plan view: board, arm reach, trays and bins](docs/img/sente_top.png) |
| The player's view across the board | Plan view: board, trays and bins |
| ![From the player's left](docs/img/sente_left.png) | ![From the player's right](docs/img/sente_right.png) |
| From the player's left | From the player's right |
| ![From behind the robot](docs/img/sente_behind.png) | |
| From behind the robot | |

## Design choices

The arm has to be **stable, fast and maintainable by a hobbyist**, and **as cheap as possible** within those three.

- **Printed where possible.** Most parts are PETG prints that fit a 256 mm printer. If one breaks, print it again. The
  bought parts are standard items from common online shops and cheap to reorder.
- **Stable:** zero-backlash joints (no play in any torque path), two aluminium tubes per link, and the base clamped to
  the table. Fits are tuned to your printer with a test coupon, and the remaining errors are calibrated in software.
- **Fast:** two 300 mm links cover the whole board; the target is ≤ 2 s per stone (1.91 s computed).
- **Maintainable:** hand tools only, no measuring beyond calipers, and no fitting work that needs a workshop. Every
  screw is drawn in the build guides.
- **Cost:** about 260 € of parts used, including filament. Because you buy whole packs and kits, the
  [order list](docs/guides/orders/shopping_list.md) comes to about 360 € plus filament.

This is a project for people who enjoy building: printing, assembling and doing their own electronics, over about a
week of evenings. If you would rather not, a ready-made desktop robot arm with a suction cup is the better choice (eBay
and similar marketplaces have plenty).

## Current state

**Version 1.0: still under construction.** The design is published so others can follow it, build it and improve it.
It is not a finished product yet.

- **Designed and checked in CAD, not yet proven on the table.** Modules 1–5 pass every CAD check and calculation, and
  the fit coupon has been printed and measured. Real-world testing is still under way: the complete robot has not
  played a game yet.
- **Expect errors.** The design may still contain mistakes, and parts may need adjusting or reprinting before the robot
  works fully. Fixes found while testing go into later versions.
- **Use at your own risk.** The design and its documentation are provided as is, without any warranty. The authors
  take no responsibility for costs, damage or injury that result from using this publication: parts you buy, prints
  that fail, or a robot that does not work. The binding terms are in
  [NOTICES.md](../NOTICES.md#no-warranty-no-liability).
- **Mind the hazards.** The arm moves fast and has belts and pulleys that can pinch fingers. The electronics run on a
  24 V mains power supply. Keep your hands clear while it runs, and wire the power side only if you know how.

| Module | What | State |
|---|---|---|
| 1 Base | base, J1 joint, drive deck | printable: CAD checked, reviewed, parts lists, build guide |
| 2 Elbow | upper arm L1, J2 joint, tail drive | printable: CAD checked, reviewed, parts lists, build guide |
| 3 Forearm | L2 tubes | printable (part of the whole-robot model), build guide |
| 4 Head | Z axis, suction cup, touch-down sensor | printable: CAD checked, reviewed, build guide |
| 5 Electronics | tray for controller, drivers, power, pump and valve | printable: tray and layout, build guide; wiring plan missing |
| 6 Stone trays | supply funnels, prisoner bins | concept and positions fixed; CAD not started |

### Missing for a working robot

- **Electronics:** the wiring plan (connectors, wire lengths, which pin goes where) and the power-up and safety checks
  for the 24 V side. The parts are chosen (RP2350 / Pico 2, three TMC2209 drivers, 24 V supply, pump, valve, vacuum
  sensor) and are on the shopping list.
- **Firmware** (RP2350): homing, motion control with speed limits and vibration damping, vacuum pick and place,
  touch-down detection, stall detection. Specified in [docs/design/60_firmware.md](docs/design/60_firmware.md); not
  written yet.
- **Calibration:** the 16-point board calibration and the tray positions, in software.
- **Game interface:** the link to [Tengen-Go](https://github.com/OliverBenz/Tengen-Go) (moves in, prisoner count out).
- **Stone trays** (module 6): one supply funnel per side, prisoner bins, a first test print of the chute.
- **Tested on a real board:** the acceptance test of v1.0 (50 placements in a row, accuracy within a quarter of the grid
  spacing, captures removed, ≤ 8 s per stone; [release plan](docs/design/95_release_plan.md)).

Later, after v1.0: clearing the board at the end of a game, 13 × 13 and 9 × 9 boards, speeds toward the 2 s target.

## Build one

Read [Current state](#current-state) first: the robot is not proven yet.

1. Print the fit coupon first (`hardware/test_print/`). It tunes the print fits to your printer.
2. Order the parts from the [shopping list](docs/guides/orders/shopping_list.md).
3. Follow the [build guides](docs/guides/README.md), module by module. The STL files are in `hardware/<module>/stl/`,
   already in print orientation.

## Change the design

The CAD is code. A Python script builds each module's parts in FreeCAD from one parameter source,
`hardware/lib/params/`, and from the calculations in `analysis/`. The `.FCStd` and STL files are outputs. A change goes
into the scripts, which then rebuild the parts and run their checks (interference, range of motion, insertion paths,
print size).

```sh
cd arm
python3 tests/run_tests.py --cad                                         # everything, in parallel (~2 min)
python3 tools/cadbuild.py hardware/1_base/build_parts.py --export        # rebuild one module's parts and files
```

Requirements: Python 3.11+, FreeCAD 1.1 (`freecadcmd`). Details: [CONTRIBUTING.md](CONTRIBUTING.md) (how the code is
organised), [tests/README.md](tests/README.md), [AGENTS.md](../AGENTS.md) (the working rules),
[docs/design/](docs/design/README.md) (requirements, concepts, decisions).

| Folder | Contents |
|---|---|
| `hardware/` | CAD build scripts, FreeCAD files, STEP/STL exports and check reports per module |
| `analysis/` | engineering calculations (loads, belts, bearings, speed, accuracy) and their results |
| `docs/design/` | requirements, constraints, concepts, decisions, lessons learned, open questions, release plan |
| `docs/reviews/` | independent reviews of every module and the responses |
| `docs/guides/` | HTML build guides and order lists |
| `tools/` | generators for BOMs, guides and order lists; CAD and calculation helpers |
| `tests/` | the test suite |
