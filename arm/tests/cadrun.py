"""Headless CAD builds in parallel, started early so they overlap the fast tests (run_tests.py --cad).

Alongside the builds, committed_cad.py checks that the committed .FCStd/STL/3MF/STEP files equal the CAD baseline
(and so the fresh build). After each build_* script the process also writes a geometry fingerprint of every open document (volume, area,
bounding box and centre of mass of each shape, cadfp.py) to tests/.current/cad/<script>.json; test_cad.py compares it with tests/baseline/cad/.

Each build runs in its own freecadcmd process with its own throw-away FreeCAD user directory (FREECAD_USER_HOME), so
parallel processes never race on your FreeCAD configuration. Results are cached per process: run_tests.py calls
start() first thing; test_cad.py calls results(), which starts the builds if nobody did and waits for them.
"""
import json
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

from config import CAD_CURRENT, FREECADCMD, ROOT

_POOL = None
_FUT = {}
COMMITTED = "tests/committed_cad.py"      # keys of the checks over the committed files in results()
SCREWS = "tests/screw_holes.py"


CURRENT = os.path.join(ROOT, "tests", ".current", "cad")

FINGERPRINT = """
import json as _j, sys as _s, FreeCAD as _A
_s.path.insert(0, %r)
from cadfp import fingerprint as _f
_fp = {}
for _d in _A.listDocuments().values():
    _fp.update({_d.Name + "/" + k: v for k, v in _f(_d).items()})
_j.dump(_fp, open(%r, "w"), indent=0, sort_keys=True)
"""


def slug(path):
    """tests/.current/cad/<slug>.json for a CAD script: hardware/1_base/build_parts.py -> 1_base__build_parts"""
    return path.removeprefix("hardware/").removesuffix(".py").replace("/", "__")


def fingerprinted(path):
    return os.path.basename(path).startswith("build_")


def _build(path):
    home = tempfile.mkdtemp(prefix="goarm_fc_")
    try:
        code = f"import runpy; runpy.run_path({os.path.join(ROOT, path)!r}, run_name='__main__')"
        if fingerprinted(path):
            os.makedirs(CURRENT, exist_ok=True)
            out = os.path.join(CURRENT, slug(path) + ".json")
            if os.path.exists(out):
                os.remove(out)
            code += "\n" + FINGERPRINT % (os.path.join(ROOT, "tests"), out)
        env = dict(os.environ, GOARM_NO_EXPORT="1", FREECAD_USER_HOME=home)
        r = subprocess.run([FREECADCMD, "-c", code], capture_output=True, text=True, env=env,
                           timeout=5400 if CAD_CURRENT[path].get("slow") else 1800)   # check_motion: ~28 min alone
        return r.stdout + r.stderr
    finally:
        shutil.rmtree(home, ignore_errors=True)


GB_PER_BUILD = 2.5        # GB: peak memory of one headless CAD build (the system build also starts its motion workers)


def jobs():
    """Parallel CAD builds: GOARM_CAD_JOBS if set, else as many as the free memory carries (at least 1, at most all)."""
    if os.environ.get("GOARM_CAD_JOBS"):
        return max(1, int(os.environ["GOARM_CAD_JOBS"]))
    try:
        free = next(int(ln.split()[1]) for ln in open("/proc/meminfo") if ln.startswith("MemAvailable")) / 1048576
    except (OSError, StopIteration):
        free = 8.0
    return max(1, min(len(CAD_CURRENT), int(free / GB_PER_BUILD)))


def selected():
    """The CAD scripts of this run: all of CAD_CURRENT, without the slow ones unless GOARM_CAD_SLOW=1."""
    slow = os.environ.get("GOARM_CAD_SLOW") == "1"
    return [p for p, spec in CAD_CURRENT.items() if slow or not spec.get("slow")]


def _committed(script=COMMITTED, var="GOARM_COMMITTED_OUT"):
    """A check script over the committed CAD files in its own freecadcmd: (problems, output)."""
    home = tempfile.mkdtemp(prefix="goarm_fc_")
    out = os.path.join(home, "problems.json")
    try:
        r = subprocess.run([FREECADCMD, "-c", f"import runpy; runpy.run_path({os.path.join(ROOT, script)!r})"],
                           capture_output=True, text=True, timeout=1800,
                           env=dict(os.environ, FREECAD_USER_HOME=home, **{var: out}))
        return (json.load(open(out)) if os.path.exists(out) else None), r.stdout + r.stderr
    finally:
        shutil.rmtree(home, ignore_errors=True)


def start():
    """Launch every selected CAD build (one process each) and the committed-files check; returns immediately."""
    global _POOL
    if _POOL is None and shutil.which(FREECADCMD):
        _POOL = ThreadPoolExecutor(max_workers=jobs())
        _FUT[COMMITTED] = _POOL.submit(_committed)
        _FUT[SCREWS] = _POOL.submit(_committed, SCREWS, "GOARM_SCREWS_OUT")
        for p in selected():
            _FUT[p] = _POOL.submit(_build, p)


def results():
    """{path: combined output}; waits for the builds."""
    start()
    return {p: f.result() for p, f in _FUT.items()}
