#!/usr/bin/env python3
"""Run every physics script, print one line per script, list stale results and stale numbers.

Usage (from anywhere in the repo):
  python3 tools/run_physics.py                 # all scripts
  python3 tools/run_physics.py --only j1_v4,j2_v4
  python3 tools/run_physics.py --stale "1.82 s" "J1 cap 2.0"   # also grep docs for old values

Every script is run (not stopped at the first FAIL) so one pass shows all failures. Exit code 1 if any script fails,
or is a current-design script (VERDICT_REQUIRED) whose results do not end in ALL CHECKS OK.
Why all scripts: scripts import each other and params; a params change silently makes other results stale
(example 2026-11-25: RIB.n 6807 12 -> 18 left results/print_tolerances.md stale). The git check below catches that.
"""
import argparse
import os
import re
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))   # arm/
PHYS = os.path.join(ROOT, "analysis")
RES = os.path.join(PHYS, "results")
# Current-design scripts whose results must end in **ALL CHECKS OK**: tests/config.py PHYSICS_CURRENT (skill step 8).
# The others are reports or superseded designs (v1.0/v3.x) that still run because current scripts import them.
sys.path.insert(0, os.path.join(ROOT, "tests"))
from config import PHYSICS_CURRENT  # noqa: E402  (single list, tests/config.py)
VERDICT_REQUIRED = set(PHYSICS_CURRENT)
DOC_DIRS = ["docs/design", "docs/guides", "analysis", "../AGENTS.md"]


def verdict(name):
    p = os.path.join(RES, name + ".md")
    if not os.path.exists(p):
        return "no results file"
    txt = open(p, encoding="utf-8").read()
    m = re.search(r"\*\*(ALL CHECKS OK|FAIL[^*]*)\*\*", txt)
    if m:
        return m.group(1)
    n_fail = len(re.findall(r"\*\*FAIL\b|→ \*\*FAIL", txt))
    return f"{n_fail} FAIL marks" if n_fail else "no verdict line"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="comma-separated script names without .py")
    ap.add_argument("--stale", nargs="*", default=[], help="old values/phrases to grep for in the docs (F4)")
    a = ap.parse_args()
    names = sorted(f[:-3] for f in os.listdir(PHYS) if f.endswith(".py") and not f.startswith("_"))
    if a.only:
        want = set(a.only.split(","))
        names = [n for n in names if n in want]
    bad = []
    print(f"{'script':20s} {'exit':>4s} {'time':>6s}  verdict")
    for n in names:
        t0 = time.time()
        r = subprocess.run([sys.executable, n + ".py"], cwd=PHYS, capture_output=True, text=True)
        dt = time.time() - t0
        v = verdict(n)
        # current design scripts must end ALL CHECKS OK; older reports keep FAIL rows for rejected alternatives (info only)
        flag = r.returncode != 0 or (n in VERDICT_REQUIRED and v != "ALL CHECKS OK")
        if n not in VERDICT_REQUIRED and v != "no results file":
            v = f"report ({v})"
        if flag:
            bad.append(n)
        print(f"{n:20s} {r.returncode:4d} {dt:5.1f}s  {v}{'   <-- CHECK' if flag else ''}")
        if r.returncode != 0:
            print("    " + "\n    ".join((r.stderr or r.stdout).strip().splitlines()[-6:]))
    ch = subprocess.run(["git", "status", "--porcelain", "--", "analysis/results"], cwd=ROOT, capture_output=True, text=True).stdout
    changed = [l[3:] for l in ch.splitlines()]
    print("\nresults changed vs git (commit them; if you did not touch that script's inputs knowingly, a dependency moved):")
    print("  " + ("\n  ".join(changed) if changed else "none"))
    if a.stale:
        print("\nstale-number grep (F4):")
        for s in a.stale:
            g = subprocess.run(["git", "grep", "-n", "-F", s, "--"] + DOC_DIRS, cwd=ROOT, capture_output=True, text=True).stdout
            hits = [h for h in g.splitlines() if "REVIEW_" not in h and "/results/" not in h]   # reviews are history
            print(f"  '{s}': " + (f"{len(hits)} hit(s)\n    " + "\n    ".join(h[:160] for h in hits[:15]) if hits else "none"))
    subprocess.run([sys.executable, os.path.join(ROOT, "tests", "baseline.py"), "diff"])
    print(f"\n{'ALL SCRIPTS OK' if not bad else 'CHECK: ' + ', '.join(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
