"""par_map: run a check over many items in parallel FreeCAD worker processes.

Exact: the results equal a serial run. A forked child cannot be used, because OCC's boolean thread pool deadlocks
after fork() (tested 2026-11-30); each worker is a fresh freecadcmd that loads the shapes from BREP files.
"""
from __future__ import annotations   # type hints like float | None on Python < 3.10 (older FreeCAD)

import json
import math
import os
import shutil
import subprocess
import tempfile

import Part
from FreeCAD import Vector as V

__all__ = ["par_map"]

# Runs in each worker: load the shapes, define fn from its source, apply it to this worker's items.
_WORKER = r"""
import json, sys, Part, FreeCAD
from FreeCAD import Vector as V
job = json.load(open(sys.argv[-1] if sys.argv[-1].endswith('.json') else JOBFILE))
S = {}
for n, f in job["shapes"].items():
    sh = Part.Shape(); sh.importBrep(f); S[n] = sh
exec(job["src"])
res = [fn(S, job["ctx"], it) for it in job["items"]]
open(job["out"], "w").write(json.dumps(res))
"""


def par_map(fn_src: str, shapes: dict, items, ctx: dict | None = None, procs: int | None = None) -> list:
    """[fn(S, ctx, item) for item in items], computed in parallel freecadcmd worker processes.

    fn_src: source code of `def fn(S, ctx, item)` (S = {name: Part.Shape}; ctx and item JSON-able; returns JSON-able).
    shapes: {name: Part.Shape}, written once as BREP and loaded by every worker. Each worker gets its own
    FREECAD_USER_HOME, so your FreeCAD configuration is never touched. Runs serially in this process when freecadcmd
    is missing, for <= 2 items, or with GOARM_SERIAL=1."""
    items = list(items)
    ctx = ctx or {}
    exe = shutil.which("freecadcmd")
    if not exe or len(items) <= 2 or os.environ.get("GOARM_SERIAL"):
        g_ = {"V": V, "Part": Part, "math": math}
        exec(fn_src, g_)
        return [g_["fn"](shapes, ctx, it) for it in items]
    tmp = tempfile.mkdtemp(prefix="goarm_par_")
    try:
        files = {}
        for k, (n, sh) in enumerate(shapes.items()):
            files[n] = os.path.join(tmp, f"s{k}.brep")
            sh.exportBrep(files[n])
        n_w = min(procs or os.cpu_count() or 4, len(items))
        chunks = [items[k::n_w] for k in range(n_w)]  # interleaved: items of similar cost spread over the workers
        workers = []
        for k, ch in enumerate(chunks):
            job = os.path.join(tmp, f"job{k}.json")
            out = os.path.join(tmp, f"out{k}.json")
            with open(job, "w") as f:
                json.dump(dict(shapes=files, src=fn_src, ctx=ctx, items=ch, out=out), f)
            home = os.path.join(tmp, f"home{k}")
            os.makedirs(home)
            code = f"JOBFILE = {job!r}\n" + _WORKER
            env = dict(os.environ, FREECAD_USER_HOME=home)
            workers.append((subprocess.Popen([exe, "-c", code], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                             text=True), out))
        res = [None] * len(items)
        for k, (proc, out) in enumerate(workers):
            _, err = proc.communicate(timeout=1800)
            if not os.path.exists(out):
                raise RuntimeError(f"par_map worker {k} failed: {err[-800:]}")
            with open(out) as f:
                for m, r in enumerate(json.load(f)):
                    res[k + m * n_w] = r
        return res
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
