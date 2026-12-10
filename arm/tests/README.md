# Tests

The suite checks the design from the requirements down to the CAD. If a parameter, a calculation or a part changes,
it tells you what broke and where. It uses only the standard-library `unittest`; the CAD builds need FreeCAD 1.1
(`freecadcmd`).

## Run

From `arm/`:

```sh
python3 tests/run_tests.py                 # fast suite, ~40 s
python3 tests/run_tests.py --cad           # + every CAD build, ~2 min
python3 tests/run_tests.py --cad --slow    # + the range-of-motion check with every part (check_motion.py), ~30 min
python3 tests/run_tests.py --only physics  # one or more test sets (comma-separated)
python3 tests/run_tests.py --list          # the test sets
python3 tests/baseline.py diff             # what moved against the committed baseline
python3 tests/baseline.py accept           # take the current state as the new baseline (explain why in the commit)
```

Everything runs in parallel by default:
- the calculations in `analysis/` run once, all at the same time, before the tests read their results;
- the mutation tests run in a pool, one process each;
- with `--cad`, the CAD builds start first, one FreeCAD process each, and overlap the fast suite. Each build takes
  1–2.5 GB of memory, so the runner starts only as many at once as the free memory allows. `--cad-jobs N` sets the
  number.

Another flag: `--no-run` skips re-running the calculations (use it right after `tools/run_physics.py`).

## Test sets

The sets build on each other: a red (failing) set lower in the table usually explains a red set above it.

| Set | File | Checks | Typical cause when red |
|---|---|---|---|
| `requirements` | `test_requirements.py` | top-level targets traced to decisions: cycle time ≤ 2 s per stone (D48), budget (D55) and the BOM total equal to the sum of its rows | a design change that costs speed or money |
| `params` | `test_params.py` | `hardware/lib/params/` is self-consistent: fit windows, ring lands, tube ≤ bore, every vendor value has a source | a typo or an impossible value in the single source |
| `models` | `test_models.py` | shared formulas (spring rate, rubber pads, belt allowable, belt pre-tension, ring eversion, stack signs) against hand-computed values | a wrong formula that every calculation would inherit |
| `physics` | `test_physics.py` | every current calculation ends **ALL CHECKS OK**; **mutation tests** break one input each and require the named check (exact name, read from the ledger) to fail; `coupon_fit.py` (no ledger) ends with exit 0 | a regression; a check that cannot fail (it would hide a problem) |
| `baseline` | `test_baseline.py` | the results equal the committed baseline (`tests/baseline/*.json`): no check removed or flipped, no limit changed, no key number moved; every design input (all constants of `params`, of the calculations and of `drivetrain`, `arm_v1`, `j1_v3`, GEO tables included) equals `tests/baseline/design_values.json` | an unexplained side effect, or a criterion quietly relaxed |
| `generated` | `test_generated.py` | the committed guides, order lists, print lists and shopping list equal what the generators in `tools/docgen/` make today (run in a temporary copy) | documents not regenerated after a change; a generator that changed its output |
| `links` | `test_links.py` | every relative link in the Markdown and HTML documents resolves; no absolute local paths; no `/usr/` or `/opt/` paths in code (it must run on any OS) | a moved or renamed file |
| `cad` | `test_cad.py` | every value a CAD script reads from a calculation still exists (imports found automatically); with `--cad`, every CAD script ends `RESULT: ALL CHECKS PASS` (interference, range of motion, gaps, insertion paths, tool access, print size, overhangs, mass) **and** the geometry of every `build_*` script equals `tests/baseline/cad/` (volume, area, bounding box and centre of mass of each shape) **and** the committed files are fresh: every committed `.FCStd` equals the same baseline, every STL/3MF/STEP has its part's volume (`committed_cad.py`), every line of a committed check report appears in today's build output | CAD out of sync with the calculations; geometry that no longer fits; a cleanup that changed a part; a change committed without exporting the module again |

Without FreeCAD, `--cad` skips the build test.

A calculation that crashes fails the run (`run_tests.py` exits 1 and shows its last lines): the tests would otherwise
read its previous results.

## What is covered

`tests/config.py` lists it: `PHYSICS_CURRENT` (the calculations of the current design), `CAD_CURRENT` (the CAD scripts:
part and assembly builds and the whole-robot checks), `GENERATORS` (the document generators) and `MUTATIONS` (one per
check: the input that breaks it and why).

Not covered automatically: the picture scripts (`render_*.py`) need the FreeCAD GUI; look at the pictures after
re-rendering. `hardware/layout/` and `hardware/integration_v1/` are history (only `integration_v1`'s mass table is still
read, by `analysis/arm_v1.py`).

## Before a cleanup

A refactoring must not change what the design computes or builds. Run `python3 tests/run_tests.py --cad --slow` before
and after: the baselines pin the calculation results, every design input, every generated document and the geometry of
every part, so any change shows up as a named difference.

## Recipes

- **Add a check** to a calculation: call `check("id", value=x, limit=y, op=">=", unit="N", ref="Dxx")` on the
  script's `verify.Ledger`. Add a mutation to `MUTATIONS` that makes it fail. Run the suite; `baseline.py diff` shows
  the new check. Then `accept` and commit.
- **Add a calculation:** use `verify.Ledger`, write `results/<name>.json`, add the name to `PHYSICS_CURRENT`, `accept`.
- **Add a CAD script:** honour `GOARM_NO_EXPORT` (write no files when it is set), end with `RESULT: ALL CHECKS PASS` or
  `FAIL`, register it in `CAD_CURRENT` (with the GEO aliases it reads, and under `src` the files it imports its geometry
  and checks from, so the single-source scan reads them too), run `--cad`, then `baseline.py accept`.
- **Add a document generator:** add it to `GENERATORS`; it must write only below `GENERATED_DIRS`.
- **A test is red:** read the message and fix the design or the calculation. Change a limit, a mutation or the baseline
  only with a written reason in the commit message, never to make a test pass.

## Baseline

**Calculations.** Each calculation records every check (id, value, limit, comparison, unit, reference) and its key
numbers in one ledger, `analysis/results/<script>.json`. `baseline.py diff` lists exactly what moved, for example
`j1_v4: preload_left_worst 30.8 -> 26.1 N (-15.3 %)` or `check 'gaps' LIMIT 1.5 -> 1.0`. Explain each line in the
commit message and `accept` in the same commit. The git diff of `tests/baseline/` is then the reviewable record of the
change.

**Design inputs and CAD geometry.** `baseline.py diff` also lists every changed design constant
(`design.params.FIT.bore_bias: 0.1 -> 0.12`) and every changed shape (`cad 1_base__build_parts: Base/P01_top_plate:
volume 1.234e+05 -> 1.236e+05`). After an intended change, run `run_tests.py --cad`, read the diff, `accept`, export the
changed modules (`tools/cadbuild.py <script> --export`, in build order: later modules read the files of earlier ones),
run `--cad` once more (the committed-files check must pass), and commit with the reason.
