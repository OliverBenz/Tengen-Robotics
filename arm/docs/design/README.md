# Design documents

The design of Sente, from the first brief to the current release plan. The numbered files are the source of truth for
requirements and decisions. The numbers in them come from the calculations in `analysis/` and the CAD checks in
`hardware/`.

**Start here:** [91_decisions.md](91_decisions.md) (what was decided and why; its first section lists the decisions that
define the current design), then [95_release_plan.md](95_release_plan.md) (what is done and what comes next).
**Before any design or calculation work**, read [92_lessons_learned.md](92_lessons_learned.md).

## Requirements and constraints

| File | Contents |
|---|---|
| [00_project_brief.md](00_project_brief.md) | Goals and design preferences |
| [02_design_principles.md](02_design_principles.md) | The Z-placement trade-off and general principles |
| [03_ideas.md](03_ideas.md) | General ideas from outside sources (guidelines only, re-derived before use) |
| [04_functional_requirements.md](04_functional_requirements.md) | What the robot must do: play, remove captures, set up problems, clear the board |
| [10_constraints_go_equipment.md](10_constraints_go_equipment.md) | Board and stone sizes, the design envelope, tray and bin requirements |
| [11_constraints_printer_material.md](11_constraints_printer_material.md) | Printer volume, PETG behaviour, clearances |
| [12_constraints_workspace.md](12_constraints_workspace.md) | Layout, reach, Z stroke, accuracy budget |
| [13_constraints_electronics.md](13_constraints_electronics.md) | Power, I/O, driver and controller options |
| [14_budget_bom.md](14_budget_bom.md) | Per-robot cost estimate |

## Concept and modules

| File | Contents | State |
|---|---|---|
| [20_concepts.md](20_concepts.md) | Concepts C1 and C2; **C1 adopted** (2R SCARA, front Z head) | concept current; part details superseded by the module decisions |
| [21_layout.md](21_layout.md) | First layout: reach scan, joint ranges, clearances | current values live in `params.ARM` and `params.LAYOUT` |
| [22_physics_findings.md](22_physics_findings.md) | First joint-load results and the rules derived from them | history (D27) |
| [30_j1_base_design.md](30_j1_base_design.md) | Module 1 (base and J1), versions v1 to v3.3 | history: the current J1 is v4.2 (D56, D58) |
| [40_l1_j2_design.md](40_l1_j2_design.md) | Module 2 (L1 and J2), first concept | history: the current J2 is D56 and its amendments |
| [50_integration_v1.md](50_integration_v1.md) | First whole-machine model (v1.0) and its findings | history (D42, D43); the current whole-robot model is `hardware/system/` |
| [60_firmware.md](60_firmware.md) | Firmware requirements collected from the design | current |

## Project state

| File | Contents |
|---|---|
| [90_open_questions.md](90_open_questions.md) | Unresolved items |
| [91_decisions.md](91_decisions.md) | Decision log |
| [92_lessons_learned.md](92_lessons_learned.md) | Checklist of past mistakes, read before every design or calculation |
| [95_release_plan.md](95_release_plan.md) | Modules, gates and the order of work to a first release |
| [96_risk_register.md](96_risk_register.md) | Technical risks and their mitigations |

Independent reviews of every module and the responses to them are in [`../reviews/`](../reviews/README.md).

## How to run things

- Tests: `python3 tests/run_tests.py` (see `tests/README.md`).
- Calculations: `python3 tools/run_physics.py` runs all current scripts; `--only j1_v4,j2_v4` runs a few.
- CAD: `python3 tools/cadbuild.py hardware/<module>/build_parts.py [--export]`, or the `runpy` call in the FreeCAD GUI
  console (`AGENTS.md`, "Build and test").
- Development loop for a design change: [`.agents/skills/module-gate/SKILL.md`](../../../.agents/skills/module-gate/SKILL.md) (at the repository root).
