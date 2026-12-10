# AGENTS.md

## Project

Open hardware for Tengen (天元), the physical side of [Tengen-Go](https://github.com/OliverBenz/Tengen-Go): a
3D-printed SCARA arm, **Sente**, that picks and places Go stones on a real 19 × 19 board (also 13 × 13 and 9 × 9),
opposite a human player. Its stones come from tray modules beside its base.

The arm lives in `arm/`. Paths in this file and in every document inside `arm/` are relative to `arm/`.

## Roles

- **The design engineer** (a person or an agent) makes the technical decisions, justifies them with calculations and
  logs them in `docs/design/91_decisions.md`.
- **The builder** is an inexperienced home tinkerer who prints, orders and assembles. Ask the builder only for what they
  alone can supply: measurements of real parts, print and test results, and preferences on usability, scope or budget.
- **Budget:** about 250 € per robot for the full build, including PETG. It is a guide, not a hard limit. Spend headroom
  on bought precision instead of built precision. Keep `docs/design/14_budget_bom.md` current.
- **Buildability** (decisions D47, D49): hand tools, a hand drill and sparing hand sanding. No lapping, match-drilling,
  shimming or measuring tools beyond calipers. Re-tighten only screws that can be reached. Calibrate in software. The
  whole build takes about a week of evenings. Complexity needs a numeric motive. Usability first: never require fiddly
  work.

## Layout

```
arm/
├── hardware/      lib/ (params/: every fit and vendor dimension; cadlib/: geometry), one folder per module:
│                  1_base, 2_elbow, 4_head, 5_electronics, system (whole arm), layout, test_print (fit coupon),
│                  integration_v1 (v1.0 whole-arm model, source of the arm masses)
├── analysis/      engineering calculations (re-runnable Python), results/ (Markdown + JSON ledgers)
├── docs/          design/ (requirements, concepts, decisions, lessons, open questions), reviews/, guides/ (HTML build
│                  guides, order and print lists), img/
├── tools/         docgen/ (BOM, guides, order list), cadbuild.py, fcq.py, run_physics.py
└── tests/         the test suite (tests/README.md)
.agents/skills/    module-gate: the development loop for a design change
```

## Prerequisites

- Python 3.11+ (standard library only for analysis and tests).
- FreeCAD 1.1 (`freecadcmd` on the PATH) for the CAD builds and `--cad` tests.

## Build and test

```sh
cd arm
python3 tests/run_tests.py                                            # fast suite, parallel (~40 s): requirements, params, models, calculations, baseline
python3 tests/run_tests.py --cad                                      # + every CAD build headless, in parallel (~2 min)
python3 tests/run_tests.py --cad --slow                               # + the range-of-motion check; run before and after any refactoring
python3 tools/run_physics.py --only j1_v4,j2_v4                       # re-run calculations while iterating
python3 tools/cadbuild.py hardware/1_base/build_parts.py [--export]   # one CAD build, short report
```

A CAD script runs inside FreeCAD with `runpy`, because it needs `__file__`. From `arm/`, run
`freecadcmd -c "import runpy; runpy.run_path('hardware/1_base/build_parts.py', run_name='__main__')"`, or make the same
`runpy` call in the Python console of the FreeCAD GUI. `GOARM_NO_EXPORT=1` runs the checks without writing files.
Memory: each CAD build is a FreeCAD process of 1–2 GB; never start more than the suite does.

## Rules

- **Before any design or calculation work, read `docs/design/92_lessons_learned.md`** and apply every relevant item.
  Add an entry whenever a mistake is found.
- **Single source:** every fit value and vendor dimension comes from `hardware/lib/params/`. Geometry that another
  module needs is read from that module's exported JSON or shapes, never typed in again.
- **Computed claims only:** a number in a document comes from a script's results. Every check in a calculation must be
  able to fail (a mutation in `tests/config.py` proves it). A failing check is fixed in the design, not by moving the
  limit. A changed criterion needs a written reason.
- **Independent review:** every module's calculations get a review by a separate reviewer before CAD or printing.
  Record the review and the response in `docs/reviews/REVIEW_*.md`.
- **Decisions** go into `docs/design/91_decisions.md`, open items into `docs/design/90_open_questions.md`.
- **Original designs only.** Outside ideas are loose guidelines: re-derive every idea from the requirements and log it
  in `docs/design/03_ideas.md`. Never adopt product-specific mechanisms of commercial Go robots.
- **Printing:** every printed part fits the Bambu Lab A1 bed (256 × 256 × 256 mm, working limit 240 × 240) and is
  PETG. Clearances come from `docs/design/11_constraints_printer_material.md`; fits are tuned with the fit coupon
  (`hardware/test_print/`).
- **Each module** has a CAD script with checks (interference, sweep, insertion paths, print size), a calculation
  script, a BOM generator, a build guide and exploded renders. Generated files are never edited by hand.
- **Joints are zero-backlash:** no clearance in any torque path (decisions D32, D56).
- Commit every finished unit of work with the tests green.

## Licensing (REUSE)

File-level licenses are in `REUSE.toml`, texts in `LICENSES/`, notices in `NOTICES.md`; check with `reuse lint`.
Hardware design (CAD, exports, renders, docs, data): CERN-OHL-S-2.0. Software (`*.py`, `*.sh`, firmware sources `*.rs`/`*.c`/`*.cpp`/`*.h`/`*.hpp`…, and all of `firmware/` and `software/`): AGPL-3.0-only (`REUSE.toml`).
Never remove or change license notices. Ask when the license of a new file is unclear.

## Current design (concept C1, `docs/design/20_concepts.md`)

- Speed target ≤ 2 s per stone mean (D48): 1.91 s computed (`analysis/cycle_v11.py`, D54, D60). 24 V.
- 2R SCARA, L1 = L2 = 300 mm, near row 100 mm from the base; J1 −50…+160° soft, J2 20…162° soft, one elbow side
  (`params.ARM`). Front Z head (the carriage-utility mechanism): NEMA 17 pancake, open GT2 belt, MGN7 rail,
  spring-buffered suction cup with an optical touch-down sensor (D46).
- Links: two aluminium tubes per link, clamped in printed joint housings. Joints: 2 × 6807 per joint on a printed rotor
  or sleeve over a commodity Al tube 25 × 2, rings glued except one floating ring per joint, coil-spring preload
  (D50/D54/D56).
- Drives: NEMA 17, two-stage GT2 with printed intermediate pulleys: J1 18:1, J2 12:1 (D51). TMC2209 drivers, RP2350
  controller with custom firmware (`docs/design/60_firmware.md`).
- Stone handling: left and right modules, each a supply tray with a funnel plus a clip-on prisoner bin (module 6, not
  yet designed). Pump and valve in the base; vacuum sensor.
- Base clamped to the table with two C-clamps plus about 1–1.5 kg ballast (D27).
