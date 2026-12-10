---
name: module-gate
description: Sente arm development loop for one module or one design change: physics → independent review → response → docs → CAD gate → commit. Use for any design or calculation work in this repo, for review responses, and for CAD gates. Keeps the quality rules (AGENTS.md, lessons learned) and cuts repeated bookkeeping. Lists the project's tools and known time-wasters; update it after every gate.
---

# Module gate workflow (Sente arm)

**Priorities (D55):** builder time > machine speed; common online parts; catch failures before anyone prints.
**Quality rules never relax:** computed claims only (H2), checks that can fail (E18), lessons-learned compliance,
independent review before CAD or printing, commit after every unit.

**Ratchet rule for this skill:** a change to this skill may add checks, tools or automation, or remove duplicated
bookkeeping. It may never remove a quality step unless the same purpose is covered elsewhere; say where in the change.
When unsure whether a shortcut lowers quality, keep the step.

## The loop (agile, like a dev team): small items, one at a time
**Base rule: don't sweat the small stuff.** Spend effort where it changes a part, a purchase, a build step or a
pass/fail verdict. Wording, formatting, a 1 % number move, a missing ref: log it in the backlog, fix it when you touch
that file anyway or in one cleanup commit before the gate. Never open a review round for small stuff.

1. **Feature:** build the feature (a module, a mechanism, a fix) to a first working state with its checks.
2. **Find issues:** tests + baseline diff, your own pass, then one review (scoped, or full at a gate).
3. **Triage into a backlog:** the review file's `## Author response` table is the backlog: ID | Severity | Status
   (Todo / Doing / Done / Later / Won't) | what changed. Order: blockers, then majors, then the rest. **Group coupled
   findings into one item** (anything that moves the same budget or the same Z stack: e.g. a tilt term + the spacing that
   pays for it). Minor/Note items that change nothing physical go to **Later** in one cleanup item.
4. **One item per commit:**
   - 3–5 lines of plan in the response row first: cause, fix, which number should move and by roughly how much;
   - make that change only; `run_physics.py --only <script>`, then `arm/tests/run_tests.py` (≈ 40 s);
   - the baseline diff must show **only** the expected moves; anything else is a coupling: stop, add it to the item or
     open a new item;
   - `baseline.py accept`, commit (`Dxx/Rn: …`, the diff lines explained), tick the backlog row;
   - **one-line status to the user** (item, result number, next item).
5. **No review per item.** Tests and the baseline guard each step. After the batch: **one scoped review of the batch's
   baseline diff** (`git diff <start>..HEAD -- arm/tests/baseline/` + the changed functions). Full review only at real gates
   (first CAD of a module, before any "print this" or "order this").
6. Coupled budgets: if an item moves a shared budget past its limit, fix it inside the same item (or split off a new
   item at the top of the backlog). Do not batch "everything that is left" into one commit.

Ratchet note: this loop replaced "a scoped re-review after every fix round" with "tests + baseline per item, one scoped
review per batch". The independent review per module before CAD/printing (AGENTS.md) is unchanged: the gate review covers it.

## 0. Start (≤ 3 min)
1. `git status` clean; else commit the leftovers first (each with its own message).
2. Read `arm/docs/design/README.md` "Next steps" and the newest `arm/docs/reviews/REVIEW_*.md` (findings + author response). A review whose
   `## Author response` is empty is the current task (step 3).
3. Run `python3 arm/tests/run_tests.py` once to see the starting state. The suite is green on `master`; any red is yours to
   explain before you change anything. `arm/tests/README.md` "Recipes" says how to add a check, a script or a CAD script;
   `arm/CONTRIBUTING.md` how a module's code is laid out (`<name>_parts.py`, `<name>_checks.py`, `build_parts.py`).
4. Read only the lessons-learned sections that the change touches (A joints, B preload, C belts, D dynamics, E CAD,
   F process, G printing, H requirements). Read the whole file once per session, not again.
5. Read the "Time-waste log" below; it lists the mistakes this project already paid for.

## 1. Physics change
- Edit the script; every input from `arm/hardware/lib/params/` (single source) or the script's `GEO`. No typed numbers in
  text: format them from variables. Add a sourced comment for every new vendor value (H2/C6).
- While iterating: `python3 arm/tools/run_physics.py --only a,b` (all scripts without `--only`). It prints each verdict, flags FAIL, and lists results that changed against git: a result you
  did not expect to change means a dependency moved. Add `--stale "old value" ...` to grep the docs for old numbers (F4).
- A check fails: **fix the design, not the criterion.** Change a criterion only with a written reason in the script.
- Every new check goes through the script's `verify.Ledger` (`L.check(id, value=, limit=, op=, unit=, ref=)`), every key
  number through `L.value(...)`. Then `python3 arm/tests/baseline.py diff` shows exactly what moved: explain each line in the
  commit message, then `baseline.py accept` in the same commit. Never accept a removed check or a changed limit without a
  written reason. Reviewers get the baseline diff as their scope (scoped review).
- **Before every commit: `python3 arm/tests/run_tests.py`** (≈ 40 s; runs all physics, tests, baseline diff); `--cad` after any CAD or parameter
  change that touches geometry. Commit only on green, or say in the commit message which test is knowingly red and why.
- New check: write down which wrong input would make it fail (E18), **and add a mutation to `arm/tests/config.py`**. Corners and Monte Carlo for tolerance stacks (B10/B16);
  Monte Carlo verdicts over ≥ 3 seeds × 1000, reporting the worst seed (P6c).

## 2. Review: scoped by default, full at gates
- **Scoped** (after a batch of backlog items, scope = the batch's baseline diff): brief `review_scoped.md` with only the changed functions/sections and the
  findings being answered. Target 10–15 min. Re-derive changed numbers by hand, find checks that cannot fail, builder-time
  and sourcing pass on the changed parts.
- **Full** (before a module's first CAD, and before any "print this" message): brief `review_full.md`. 20–30 min.
- Skip a re-review only for a pure text or number correction with no design change; say so in the response.
- Run the agent in the background (`Agent`, general-purpose, `run_in_background: true`). Meanwhile read the CAD you will
  change and draft the response skeleton, but **never draw CAD that depends on an open finding**.
- Follow-up questions to the same reviewer go by `SendMessage` (it keeps its context); a new agent re-reads everything.
- The review file is committed as soon as it arrives (own commit), before the response work.

## 3. Response (write it once, in place; it is the backlog of the loop above)
- Answer in the review file's `## Author response` table: ID | Status (Closed / Closed (calc), open (CAD) / Open / Noted) |
  what changed, with the computed number and where (`script` §). No drafts in the scratchpad; they get lost.
- Every Blocker and Major is fixed in the design or argued with a number. "Accepted, later" is only allowed for CAD items
  and goes into the CAD gate list.
- **Check each reviewer recommendation against the lessons before adopting it** (a reviewer's fix can break a lesson: v42 T2
  floated a circumferentially loaded ring, B17). Say in the response why a recommendation was not taken.
- A change to one joint's Z stack: run **all** scripts before the docs; neighbour checks (L1 channel vs J2 belt, `j2_v4`)
  catch interface moves.
- A finding that is a new kind of mistake gets a lessons-learned row (`arm/docs/design/92_lessons_learned.md`, right section).

## 4. Docs: touch-list (update only what the change touched, from the results, not from memory)
| Changed | Update |
|---|---|
| a decision | `arm/docs/design/91_decisions.md` (new Dxx or amend; numbers copied from results) |
| a script's findings | `arm/analysis/README.md` log row |
| next steps / gate state | `arm/docs/design/README.md` "Next steps" |
| a bought part or quantity | module BOM script → `python3 arm/tools/docgen/order_list.py` (generates `arm/docs/guides/orders/shopping_list.md`; an unmapped BOM row stops it: add a RULE/LINE); what the user bought → `HAVE`-type lines (`have` section) there; `arm/docs/design/14_budget_bom.md` (re-sum the € column with a script) |
| something only the user can supply | `arm/docs/design/90_open_questions.md` ([U] or [M]) |
| a headline number in AGENTS.md | AGENTS.md "Current design" |
Then run `run_physics.py --stale` with the superseded values.

## 5. CAD gate
Follow `cad_gate.md`. In short: derive every dimension from `params` and the physics `GEO`; checks that can fail
(load-path contacts as gap ≤ 0.05, worst-corner clearances, sweep incl. overtravel, insertion, tool access, print size);
`RESULT: ALL CHECKS PASS`; STEP + STL + `.FCStd` + check report + renders committed. The gate also needs
`python3 arm/tests/run_tests.py --cad` green, with the script registered in `arm/tests/config.py` (CAD_CURRENT).

## 6. Commit
- One commit per unit of work, directly on `master`, message `Dxx: …` or `Review …`
  from the session's attribution reminder. End every turn with a clean `git status`. Push only when asked.

## 7. Report to the user (short)
Where we are, what changed (numbers), what you need from them (only measurements, orders, tests, preferences), next.

## 8. Maintain this skill (mandatory at the end of every gate or review round)
- New tool, helper or trick that saved time → add it to "Tools".
- Time lost (a re-run, a wrong assumption, a failed tool call, a stale doc) → add a row to the "Time-waste log" with the
  fix. Automate the fix in `run_physics.py` or a helper when it recurs twice.
- Apply the ratchet rule. Commit the skill change on its own.

---

## Tools (what to use for what)

**Repo helpers**
- `arm/analysis/verify.py`: `Ledger` (checks + key values → `results/<script>.json`). `arm/tests/baseline.py diff|accept`.
- `cadlib.par_map(fn_src, shapes, items, ctx)`: runs `def fn(S, ctx, item)` over many poses/steps in parallel freecadcmd workers (exact, serial fallback; `GOARM_SERIAL=1` forces serial); `cadlib.overhang_scan_many(jobs)` for all parts' overhang scans. Use for any sweep/insertion/scan loop with more than a few booleans.
- `arm/tests/run_tests.py` (`--cad` for headless builds, ≈ 1.5 min: builds start first and run in parallel with the fast tests; physics pre-run and the mutations run in a process pool): requirements, params, physics + mutations, CAD single source and
  build. `--slow` adds the range-of-motion check (≈ 30 min). Summary in `arm/tests/README.md`; coverage list in
  `arm/tests/config.py`.
- Headless FreeCAD: `freecadcmd -c "import runpy; runpy.run_path('<path>', run_name='__main__')"` builds a CAD script
  without the GUI or MCP (scripts need `__file__`, so not `exec(open(...).read())`)
  (FreeCAD 1.1.4 at /usr/bin/freecadcmd). Use it for tests and long builds; the MCP for visual checks.
- `arm/tools/run_physics.py`: run all physics, verdicts, stale results, `--stale` doc grep.
- `arm/tools/cadbuild.py <script> [--export] [--grep "x|y"]`: headless CAD build, prints only failures,
  RESULT and run time; full log in `arm/tools/.logs/`. Use it (in the background) instead of hand-made
  `freecadcmd ... | grep` pipelines (T31).
- `arm/tools/fcq.py <doc.FCStd> <cmd>`: quick geometry questions without a scratch script: `list`, `bbox`,
  `down NAME [ROT]` (down-facing faces), `scan NAME [ROT]` (overhang scan as the gate counts it), `slice NAME Z [box]`,
  `line NAME Z x0 y0 x1 y1` (solid/air probe), `dist`, `common`, `py "<expr>"` (T32).
- `arm/hardware/lib/params/`: single source. `P.cad(name)` (CAD size of a fit), `P.FIT`, `P.rib_tip/rib_bore/rib_r(brg)`,
  `P.bond_ribs(fit)` / `P.bond_ribs_boss(fit)` (one rib model `P.BOND_RIB`), `P.THREAD`, `P.BRG`, `P.INSERT`, `P.SPRING`, `P.TENS_SPRING`, `P.TUBE35`, `P.GT2_BELT`, `P.MGN9C`, `P.ARM`, `P.PAD`.
- `arm/hardware/lib/cadlib/`: `cyl, ring, box, cbox, polar, rounded_rect, slot, hull_belt, rotated, gt2_pd, gt2_pulley,
  rib_seat_tool, plain_seat_tool, teardrop_tool, text_solid, iso_thread (60° helical thread), boss_rib_tool, overhang_scan`. `overhang_scan(shape, rot)` checks a part in
  its print orientation (`PRINT_ORIENT` in the CAD script, lesson G6); test any new CAD helper on a box with a hole first (T30).
- `arm/hardware/1_base/j1_fixed_envelope.brep`: written by the J1 build, read by `arm/hardware/system/build_system.py` (whole-arm
  sweep against the real deck). Rebuild J1 before the system model after any deck change.
- Fit coupon: `arm/hardware/test_print/build_fit_coupon.py` writes the builder's measuring sheet (`measuring_sheet.md`) itself; probes kinds bore/boss/in/out/crest/minor measure any round feature back from the solid.
- `arm/analysis/j1_v4.py` shared models: `spring(sp)` (EN 13906-1), `coil_stack(terms, n, sp=)` (corners + Monte Carlo; pass
  `params.SPRING_SUB` for the marketplace substitute, B21), `tilt_terms()` (J1 axis tilt, one convention, used by `j2_v4`),
  `tensioner(...)`/`tens_rows`, `pad_k` (Gent + shape factor), `ring_eversion` (printed pusher rings), `tube_props`.
  v42b additions in `j1_v4`: `arm_loads()` (M_g, W_arm, belt hub load, spacing; no main() needed), `tilt_terms()` (keys
  clear/q01/lo_ring/elastic, used by j2_v4), `acceptance_force(n, W_hi, fr, W_load)` / `acceptance_j1()` (kitchen-scale
  spring acceptance), `spring(sp, ground=False)` and `coil_stack(..., ground=False)` (unground substitute ends).
  Shared values another script needs are **functions, not globals set inside main()** (a global set in main is
  missing when the module is only imported).
  `arm/analysis/cycle_v11.py`: `belt_allow, belt_pull, t0_target, tight_side`, caps, `leg_time`, `peak_tau2`.
  `arm/analysis/drivetrain.py: design()` (belt lengths and centre distances: never re-type them).
- `arm/hardware/1_base/render_exploded.py`: hero renders (FreeCAD GUI) into `arm/docs/guides/1_base/img/hero/`.
- `arm/hardware/system/build_assembly.py`: linked Assembly-workbench file; a module's new part file gets linked here (body lists
  and axes come from that module's build JSON "kinematics", like `arm/hardware/1_base/parts.json`).
- `arm/tools/docgen/module1_bom_v4.py`: BOM, order list, manual tables and macros from the CAD JSON + physics results (pattern
  for modules 2-4: the CAD exports, the BOM script maps, an unknown CAD body stops it).
- `arm/hardware/lib/partsdoc.py`: `PartsDoc(name, groups)` is a module's document; `add(name, shape, color, group)`,
  `shape(name)`, `.printed`. `fresh.forget_inputs()` reloads params, cadlib and the calculations in a running FreeCAD.

**FreeCAD MCP** (server `freecad`; memory `freecad-mcp-setup`)
- `get_rpc_status` first; "connection refused" → the user clicks Start RPC Server in the MCP Addon workbench.
- Run build scripts as `import runpy; runpy.run_path('<abs path>', run_name='__main__')` via `execute_code` (GUI document, for views), or
  `execute_code_headless` / `freecadcmd` when no view is needed. Builds with many boolean ops or
  sweeps can exceed the default timeout: use `execute_code_async` + `get_async_status`.
- `get_view` for a quick screenshot check of the result before renders; `get_objects` / `get_object` to inspect.
- Object names [A-Za-z0-9_] only (H5). Save `.FCStd` into the repo from the script (`doc.saveAs`).

**Agents**
- Reviews: general-purpose agent, background, brief from this folder. `SendMessage` for follow-ups.
- `web-fetch` agent cannot read PDFs: the harness saves the bytes; read them with `pdftotext <file> -` (poppler).
- `WebSearch` (load via `ToolSearch select:WebSearch`) for vendor ratings; prefer the vendor, mark third-party sources.

**Shell patterns**
- Exact multi-line edits: a short `python3` heredoc with `assert old in s; s = s.replace(old, new)`: fails loudly when the
  text moved. `Write` on an existing file needs a `Read` first.
- Scripts that print on import (`cable_v11`): import inside `contextlib.redirect_stdout(io.StringIO())`.
- Big files: `grep -n "^def \|^# ---"` for an outline, then `Read` with offset/limit.

## Time-waste log (add a row whenever time is lost; newest last)
| # | What happened | Cost | Fix (rule or automation) |
|---|---|---|---|
| T1 | A params change (6807 ribs 12 → 18) left `results/print_tolerances.md` stale; found only by chance | silent wrong doc | `run_physics.py` runs all scripts and lists changed results |
| T2 | Reviews re-reviewed the whole package each round | 20–25 min per round | scoped review brief by default; full only at gates |
| T3 | Author response drafted in the scratchpad, then rewritten into the review file | duplicate work, risk of loss | write the response in place (step 3) |
| T4 | Docs edited from memory carried old numbers (D54 post stiffness, AGENTS.md speed) | an extra review finding | numbers copied from results; `--stale` grep (step 4) |
| T5 | A criterion was nudged to pass (calibration 5 → 9 → 16 points) without the truth model being right | a full review finding (Z7/P6) | fix the model first; criterion changes need a written reason |
| T6 | Belt "working tension" typed instead of sourced | two review rounds | sourced comment required for every vendor value |
| T7 | Unclamped slides, ring friction, pusher stress missed: new parts added without walking their load paths | a blocker + 2 majors | new part → list its loads, its contacts and its stress check before review |
| T8 | `web-fetch` agent could not read a vendor PDF | a retry | `pdftotext` on the saved file |
| T9 | `cable_v11` printed its whole report when imported | noisy runs | redirect stdout on import |
| T10 | CAD check "contact gap ≥ 0" could never fail; the seat it guarded had been cut away (Z1) | a blocker | `cad_gate.md` item 3 |
| T11 | Calibration verdict from one Monte Carlo seed at the edge of the limit | a major | ≥ 3 seeds × 1000, worst seed |
| T12 | Budget total in the BOM was not re-summed after part changes | stale budget | re-sum the € column with a script (step 4); `test_requirements` checks it |
| T13 | The committed J1 CAD no longer built after the physics changed (still read `j1_v4.WAVE`); nobody noticed | a broken gate artefact | `arm/tests/test_cad.py` single-source test; CAD scripts registered in `arm/tests/config.py` |
| T14 | Every CAD change re-runs the whole build script | minutes per iteration | planned `arm/hardware/lib/fcbridge.py` (rebuild one part, checks as JSON, sections, standard views) |
| T15 | Raising the J1 top stack 13.5 mm (new nut) broke the L1 channel vs J2 belt clearance; found only by running j2_v4 | one redesign iteration | run all scripts after any Z-stack change (step 3); keep interface Z (tube top 139) as a fixed input |
| T16 | A python heredoc with several asserted edits stopped at the first failed assert, so none of its edits were written, and a later run used stale code | a confusing FAIL | one heredoc per file; on an AssertionError re-run the whole heredoc after the fix, never assume partial edits |
| T17 | The baseline diff made the review response fast: every moved number was listed with its old and new value | (saved ≈ 15 min) | keep the commit-message baseline summary; reviewers get `git show <commit>` as scope |
| T18 | `git checkout arm/analysis/results/` after a debug run reverted j2 results while only j1 was re-run; the suite then compared stale files | a confusing re-run | after any checkout of results, run `run_physics.py` (all scripts), never one script |
| T19 | A mutation (`NUT_H = 1.0`) changed the stack too, so the targeted check moved below its limit only at a more extreme value | one test iteration | pick a mutation that leaves the stack alone, or check the value under the mutation once before adding it |
| T20 | The fix round pushed a budget (J2 parallelism) over its limit once the review's missing terms were added; the first lever tried (bearing spacing) gave only 1.7 mrad | a parameter sweep | when terms are added to a budget, list every term with its value first and attack the largest (here the fixture bar and the pad circle) |
| T21 | v42b and v42c were each answered as one 12–16-finding batch: a 36 mm spacing went in and came out again one round later, and the user saw progress every 30 min | a full round | the agile loop above: triage, coupled items grouped, one item per commit, one review per batch |
| T22 | Hand-typed numbers in a response (19–69 µm, 205 N, 1644 g) differed from the results | 3 review findings | copy response numbers from `results/` with grep, as the docs touch-list already says |
| T23 | FreeCAD `BoundBox.enlarge()` works in place and returns None; `bb.intersect(None)` raised in a sweep | a rebuild | copy first: `bb = App.BoundBox(s.BoundBox); bb.enlarge(m)` |
| T24 | System sweeps first failed on poses that cannot exist (3° past a hard stop) and on intended running gaps judged by the 3 mm arm margin | a diagnosis run (~2 min) | sweep to the stop + pad squeeze; split joint running gaps (1 mm) from arm clearances; print the colliding pair per pose (scratch `diag_*.py` that execs the build up to the check) |
| T25 | OCC: trimming a fused helical-thread solid with `common` returned an empty shape (and `cut` an invalid one); 4 debug runs | ~10 min | trim the sweep alone, then fuse with the core (`cadlib.iso_thread`) |
| T26 | `_P` (dict subclass) field named `clear` shadowed `dict.clear`: TypeError at first use | a re-run | never name `_P` fields after dict methods (clear, copy, get, items, keys, pop, update, values) |
| T27 | J1 CAD step 2 started from a physics sentence ("axle clamped in the carriage block", Z_CAR typed); ~30 min of layout reasoning by hand, which wrongly concluded the stack has no room (the j1deck_v1 script then showed a straddle cage fits) | half a session | before CAD, grep the physics for typed positions used as lever arms; each must come from a GEO with a fit check (E26); do layout studies as a script with a gap table, never by hand |
| T28 | j1deck_v1 typed hardware sizes from memory (DIN 464 head = the M3 size, DIN 562 M4 thickness = DIN 557's, 20T hub without the NEMA pilot); the review found a blocker and two majors from it | one fix round | every bought-part dimension that sets a gap gets a vendor or standard source comment before the review (H2); if none is at hand, size it for the largest common listing and say so |
| T29 | A `while pgrep -f build_x; do sleep; done` wait loop matched its own command line and never ended (two background shells hung ~20 min) | 20 min | run long builds with `run_in_background: true` and wait for the notification; never poll with `pgrep -f` on a string the loop itself contains |
| T30 | `overhang_scan` v1 flipped already-outward normals for reversed faces (FreeCAD `Face.normalAt` already applies the orientation), so it reported tops as overhangs; a later "improvement" (45° flange from the tooth tips) made the profile self-intersect when the flange is thinner than the tooth depth, giving a 0.7 dm³ rotor | two J1 builds (≈ 35 min) | test a new CAD helper on a box with a hole first; keep a guard (`max(...)`) whose reason you have not re-derived |
| T31 | Each CAD build used a hand-made `grep` filter: one was so broad that the RESULT line fell off `head -30`, one missed a new failure kind | a re-read of the log per build | `cadbuild.py`: one filter for all failure kinds, RESULT and time always shown |
| T32 | Five throw-away probe scripts in one session (face lists, slices, solid/air lines, orientations) to locate a CAD finding | ≈ 5 min each | `fcq.py` commands |
| T33 | A results JSON was read with the wrong key path (`["x"]` instead of `["values"]["x"]`): a 17 min build died at the end | one build | read ledger results through `verify`-style paths (`d["values"][k]["value"]`); try the expression with `python3 -c` first |
| T34 | App::Link by default REPLACES the source object's placement (parts placed by a placement rotation landed elsewhere) | a debug round | `lk.LinkTransform = True`; check every link's bbox against its source |
| T35 | Assembly joints: a vertex as the 2nd reference puts the frame on the circle rim (1 mm off); a headless `solve()` cannot drive a revolute (limits act only in GUI drag) | 3 rebuilds | edge twice for a circle-centre frame; check joint frames on their axes instead of driving revolutes |
| T36 | A stale copy of a part document open in the GUI made 22 links "missing" | a confusing screenshot | close the source doc in the GUI before opening an assembly; noted in the script header |
| T37 | Renamed/removed parts left their old STEP/STL in `step/`, `stl/` (old 5-step forks, spring cup): a builder could print a superseded tool | found by chance at commit | after a part rename, `ls` the export dirs against `parts.json` and `git rm` the orphans (automate in the build export if it recurs) |
| T38 | Test suite all serial (physics, 81 mutations, 5 CAD builds; J1 build 231 s, 131 s of it in `common` booleans of the sweep / insertion / cam loops) | 8.5 min per `--cad` run | Parallel: physics pre-run + mutations in a thread pool, CAD builds started first (`arm/tests/cadrun.py`, own FREECAD_USER_HOME each), and inside a CAD script `cadlib.par_map` / `overhang_scan_many` (fresh freecadcmd workers on BREP files; a fork() child deadlocks in OCC booleans). Exact envelope prefilter in the J1 sweep. 517 s → 92 s, identical check reports. New CAD loops over poses/steps: use `par_map`. |
| T39 | (a) A heredoc edit's target line also matched, as a substring, a more-indented copy of itself (the refinement loop), so `count == 1` failed after the earlier file of the same heredoc was already written; (b) two new CAD checks were first written so they could not fail (a constant compared with itself, E18) | a re-run + a self-review pass | (a) replace the most-indented copy first, or include the next line in the target; one heredoc per file (T16); (b) every new check measures a built shape (probe, `distToShape`, `common`) or a value another part sets |
| T40 | `run_tests.py ... \| grep ... && git commit`: grep succeeded, so a red baseline test was committed (m2release M4) | a fix-up commit | gate the commit on the test exit code: `python3 arm/tests/run_tests.py > $LOG 2>&1 && git commit ...`, then `grep` the log |
| T41 | A new CAD check (jack-screw tip) probed the nominal pose in free air, so it could not fail; a second review round found it (m2fix X1) | one review finding | before committing a new clearance check, delete or move the guarded feature once by hand (or in thought) and confirm the check fails; probe the worst pose the physics script already names, never the nominal one |
| T42 | Head design asked the user to measure bought parts and grew second-order checks; the user asked for less of it (D63) | a session of rework | design to shop specs with tolerance windows or an adjustment step (nuts, slots, "reprint 1 g part"); only the coupon is measured; batch reviews (M3+M4) |
| T43 | The builder's folder collected stale per-module lists and task sheets | the builder could not find the current to-do | the builder's lists are generated from the CAD part lists (`arm/tools/docgen/`); re-run them with `order_list.py` after every export or gate |
| T44 | Coupon DELTA drew glue-rib tips into the nominal rings, so the CAD interference checks failed; then the new print-orientation STL export missed the knobs' pre-rotation and the thread's loose BoundBox | three rebuilds | rib-tip overlaps on glue seats are capped by `params.RIB_TIP_CAP`; the STL export reuses the overhang-scan shape + rotation and `optimalBoundingBox()`; check every STL for bed contact after a re-export |
| T45 | `check_motion.py` ran its 48-angle J1 sweep on a fixed 6 workers on a 32-core machine: 41 min alone, over the 30 min test limit in `--slow` | a failed final run + 41 min timing run | size worker pools from free cores and memory (`check_motion._n_workers`); slow scripts get their own test timeout |
| T46 | T29 again: an `until ! pgrep -f "run_tests.py --cad --slow"` wait matched its own command line | a hung background shell | wait on the background task's own notification, or `pgrep -x freecadcmd` |
| T47 | A build script of the old private repository, run from a scratch copy, still wrote into the original: its `ROOT` is a hard-coded absolute path | exports written into the frozen repo (restored with `git checkout`) | before running an old script elsewhere, grep it for absolute paths; this repo's scripts derive `ROOT` from `__file__` |
