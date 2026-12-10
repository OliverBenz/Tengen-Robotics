#!/usr/bin/env python3
"""Run a CAD build script headless and print only what matters (module-gate tool, T31).

    python3 tools/cadbuild.py hardware/1_base/build_parts.py            # checks only (GOARM_NO_EXPORT)
    python3 tools/cadbuild.py hardware/1_base/build_parts.py --export   # also STEP/STL/FCStd/report
    python3 tools/cadbuild.py <script> --grep "post root|hard stops"         # extra lines to show

The full log goes to tools/.logs/<script>.log (git-ignored). Shown: tracebacks, every line with
FAIL / OVERHANG / BLOCKED / SUNK / OPEN / "! " (hits), the RESULT line, the save line, the run time. Exit code 0 only on
"ALL CHECKS PASS". Long builds: run it with the Bash tool's run_in_background and wait for the notification (T29).
"""
import os
import re
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))   # arm/
LOGS = os.path.join(os.path.dirname(__file__), ".logs")
BAD = re.compile(r"Traceback|Error|FAIL|OVERHANG|BLOCKED|SUNK|OPEN|^\s*! |RESULT|saved ")


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    script = os.path.abspath(os.path.join(ROOT, args[0]))
    export = "--export" in args
    extra = None
    if "--grep" in args:
        extra = re.compile(args[args.index("--grep") + 1])
    os.makedirs(LOGS, exist_ok=True)
    log = os.path.join(LOGS, os.path.relpath(script, ROOT).replace(os.sep, "__").replace(".py", ".log"))
    env = dict(os.environ)
    if not export:
        env["GOARM_NO_EXPORT"] = "1"
    else:
        env.pop("GOARM_NO_EXPORT", None)
    t0 = time.time()
    with open(log, "w") as f:
        p = subprocess.run(["freecadcmd", "-c", f"import runpy; runpy.run_path({script!r}, run_name='__main__')"], stdout=f, stderr=subprocess.STDOUT,
                           cwd=ROOT, env=env)
    dt = time.time() - t0
    text = open(log, errors="replace").read()
    lines = [ln for ln in text.splitlines() if "Step File Name" not in ln]
    tb = False
    shown = 0
    for i, ln in enumerate(lines):
        if ln.startswith("Traceback"):
            tb = True
        if tb or BAD.search(ln) or (extra and extra.search(ln)):
            print(f"{i + 1:5d}: {ln[:240]}")
            shown += 1
            if shown > 80:
                print("  ... (more in the log)")
                break
        if tb and ln and not ln.startswith((" ", "Traceback")):
            tb = False
    ok = "RESULT: ALL CHECKS PASS" in text
    print(f"--- {os.path.relpath(script, ROOT)}: {'ALL CHECKS PASS' if ok else 'NOT PASSING'} in {dt / 60:.1f} min "
          f"(freecadcmd exit {p.returncode}); log {os.path.relpath(log, ROOT)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
