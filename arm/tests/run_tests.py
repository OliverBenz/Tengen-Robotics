#!/usr/bin/env python3
"""Run the test suite (all sets run in parallel where they can; see tests/README.md).

  python3 tests/run_tests.py               fast suite (~15-40 s): calculations once in parallel, then every test set
  python3 tests/run_tests.py --cad         + every CAD build headless, in parallel, overlapping the fast suite (~2 min)
  python3 tests/run_tests.py --cad --slow  + the range-of-motion check with every part (check_motion.py)
  python3 tests/run_tests.py --only physics,baseline    only these test sets (names: python3 tests/run_tests.py --list)
  python3 tests/run_tests.py --no-run      skip re-running the calculations (their results are already fresh)
  python3 tests/run_tests.py --cad-jobs 2  at most 2 CAD builds at once (default: as many as the free memory carries)
"""
import argparse
import os
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from config import PHYS, PHYSICS_CURRENT  # noqa: E402

SETS = {                                       # name: (module, what it checks)
    "requirements": ("test_requirements", "top-level targets (speed, budget) read from the generated results"),
    "params": ("test_params", "hardware/lib/params/ is self-consistent"),
    "models": ("test_models", "shared formulas against hand-computed values"),
    "physics": ("test_physics", "every calculation passes all its checks; mutations prove each check can fail"),
    "baseline": ("test_baseline", "results equal the committed baseline (nothing moved unexplained)"),
    "generated": ("test_generated", "the committed guides and order lists equal what the generators make today"),
    "links": ("test_links", "every relative link in the documents and guides resolves; no absolute local paths"),
    "cad": ("test_cad", "CAD scripts read existing calculation values; with --cad: every CAD build passes its checks"),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cad", action="store_true", help="also build every CAD module headless (needs freecadcmd)")
    ap.add_argument("--slow", action="store_true", help="with --cad: also the slow checks (check_motion, ~ several min)")
    ap.add_argument("--only", help="comma-separated test sets (default: all)")
    ap.add_argument("--no-run", action="store_true", help="do not re-run the calculations first")
    ap.add_argument("--cad-jobs", type=int, help="parallel CAD builds (default: by free memory)")
    ap.add_argument("--list", action="store_true", help="list the test sets and exit")
    a = ap.parse_args()
    if a.list:
        for k, (m, txt) in SETS.items():
            print(f"{k:13s} {m + '.py':22s} {txt}")
        return 0
    names = a.only.split(",") if a.only else list(SETS)
    unknown = [n for n in names if n not in SETS]
    if unknown:
        ap.error(f"unknown test set(s) {unknown}; --list shows them")

    t0 = time.time()
    if a.cad:
        os.environ["GOARM_CAD"] = "1"
        if a.slow:
            os.environ["GOARM_CAD_SLOW"] = "1"
        if a.cad_jobs:
            os.environ["GOARM_CAD_JOBS"] = str(a.cad_jobs)
        import cadrun                                        # the builds start now and overlap everything below
        cadrun.start()
        print(f"CAD builds started ({cadrun.jobs()} at a time)")
    bad = []
    if not a.no_run:
        def run(n):
            r = subprocess.run([sys.executable, n + ".py"], cwd=PHYS, capture_output=True, text=True)
            return n, r.returncode, (r.stdout + r.stderr).strip().splitlines()[-8:]
        with ThreadPoolExecutor(max_workers=len(PHYSICS_CURRENT)) as ex:   # the test sets read results/*.json
            bad = [(n, tail) for n, rc, tail in ex.map(run, PHYSICS_CURRENT) if rc]
        print(f"calculations: {len(PHYSICS_CURRENT)} run" + (f", exit != 0: {[n for n, _ in bad]}" if bad else ""))
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(SETS[n][0]) for n in names)
    res = unittest.TextTestRunner(verbosity=1).run(suite)
    if "baseline" in names:
        subprocess.run([sys.executable, os.path.join(HERE, "baseline.py"), "diff"])
    for n, tail in bad:            # a crashed calculation leaves its old results/*.json behind: the suite must not pass
        print(f"FAIL: calculation {n}.py ended with an error; the tests above read its previous results:\n    "
              + "\n    ".join(tail))
    print(f"wall time {time.time() - t0:.0f} s")
    return 0 if res.wasSuccessful() and not bad else 1


if __name__ == "__main__":
    sys.exit(main())
