#!/usr/bin/env python3
"""Baselines (committed in tests/baseline/): what the design computes and builds, so a change that moves it is seen.

  calculations   tests/baseline/<script>.json        checks, verdicts and values of every current calculation
  design inputs  tests/baseline/design_values.json   every constant of hardware/lib/params/ and of the calculation
                                                     modules (dimensions, fits, GEO tables) that the CAD reads
  CAD geometry   tests/baseline/cad/<script>.json    volume, area and bounding box of every shape each build_* script
                                                     makes (written to tests/.current/cad/ by run_tests.py --cad)

  python3 tests/baseline.py diff     # what moved since the baseline; exit 1 if anything did
  python3 tests/baseline.py accept   # copy the current state into the baseline (after the diff was read and is intended)

A pure cleanup (refactoring, renaming, comments) must leave all three unchanged.

Rules: a check that disappears or flips to FAIL is always reported. A value change is reported when it moves by more
than REL (relative) or ABS (absolute). Accept a baseline only in the same commit as the change that explains it, and
name the moved numbers in the commit message; the git diff of tests/baseline/ is then the reviewable record.
"""
import importlib
import json
import math
import os
import shutil
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from config import LIB, PHYS, PHYSICS_CURRENT  # noqa: E402

BASE = os.path.join(HERE, "baseline")
CAD_BASE = os.path.join(BASE, "cad")
CAD_CURRENT_DIR = os.path.join(HERE, ".current", "cad")
DESIGN = os.path.join(BASE, "design_values.json")
REL, ABS = 1e-6, 1e-9
GEO_ABS = 1e-4          # mm: bounding-box tolerance of the CAD fingerprint (volume and area: REL)
DESIGN_MODULES = ["params"] + PHYSICS_CURRENT + ["drivetrain", "arm_v1", "j1_v3"]   # the last three: read by the CAD


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def diff(name):
    cur_p, base_p = os.path.join(PHYS, "results", name + ".json"), os.path.join(BASE, name + ".json")
    if not os.path.exists(cur_p):
        return [f"{name}: no results JSON (script not run, or not on the ledger)"]
    if not os.path.exists(base_p):
        return [f"{name}: no baseline yet (run `baseline.py accept`)"]
    cur, base = load(cur_p), load(base_p)
    out = []
    for cid, b in base["checks"].items():
        c = cur["checks"].get(cid)
        if c is None:
            out.append(f"{name}: check REMOVED: {cid!r}")
        elif c["ok"] != b["ok"]:
            out.append(f"{name}: check {cid!r} {'OK' if b['ok'] else 'FAIL'} -> {'OK' if c['ok'] else 'FAIL'} (value {b['value']} -> {c['value']} {c['unit']}, limit {c['limit']})")
        elif c["value"] is not None and b["value"] is not None and abs(c["value"] - b["value"]) > max(ABS, REL * abs(b["value"])):
            out.append(f"{name}: check {cid!r} value {b['value']:.6g} -> {c['value']:.6g} {c['unit']} (limit {c['limit']}, margin {_margin(c):+.3g})")
        elif c["limit"] != b["limit"]:
            out.append(f"{name}: check {cid!r} LIMIT {b['limit']} -> {c['limit']} (a criterion change needs a written reason)")
    for cid in cur["checks"].keys() - base["checks"].keys():
        out.append(f"{name}: new check {cid!r}")
    for key, b in base["values"].items():
        c = cur["values"].get(key)
        if c is None:
            out.append(f"{name}: value REMOVED: {key!r}")
        elif c["value"] is not None and b["value"] is not None and abs(c["value"] - b["value"]) > max(ABS, REL * abs(b["value"])):
            rel = (c["value"] - b["value"]) / b["value"] * 100 if b["value"] else float("inf")
            out.append(f"{name}: {key} {b['value']:.6g} -> {c['value']:.6g} {c['unit']} ({rel:+.2f} %)")
    for key in cur["values"].keys() - base["values"].keys():
        out.append(f"{name}: new value {key!r}")
    return out


def _close(a, b, abs_tol=ABS):
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    return abs(a - b) <= max(abs_tol, REL * abs(b))


class _Skip(Exception):
    pass


def _plain(v, depth=0):
    """A JSON-able copy of a design value: numbers, strings, sequences, dicts, simple objects. Raises _Skip otherwise."""
    if depth > 8:
        raise _Skip
    if isinstance(v, str) and os.path.isabs(v):
        raise _Skip                                   # file locations (OUT, HERE): not design values, differ per checkout
    if v is None or isinstance(v, (bool, int, float, str)):
        return v
    if isinstance(v, (list, tuple)):
        return [_plain(x, depth + 1) for x in v]
    if isinstance(v, dict):
        return {str(k): _plain(x, depth + 1) for k, x in v.items()}
    if isinstance(v, (types.ModuleType, types.FunctionType, type)) or callable(v) or not hasattr(v, "__dict__"):
        raise _Skip
    return _plain(vars(v), depth + 1)


def design_values():
    """{module: {NAME: value}} for every upper-case module constant of params and the current calculations."""
    sys.path[:0] = [PHYS, LIB]
    out = {}
    for name in DESIGN_MODULES:
        m = importlib.import_module(name)              # calculations print nothing on import (test_physics checks it)
        vals = {}
        for k, v in vars(m).items():
            if k.isupper() or (k[:1].isupper() and k.replace("_", "").isupper()):
                try:
                    vals[k] = _plain(v)
                except _Skip:
                    pass
        out[name] = vals
    return out


def _walk(a, b, path, out):
    """Differences of the current value a against the baseline value b, as 'path: b -> a' lines."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(a.keys() | b.keys()):
            if k not in a:
                out.append(f"{path}.{k}: REMOVED")
            elif k not in b:
                out.append(f"{path}.{k}: new")
            else:
                _walk(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            _walk(x, y, f"{path}[{i}]", out)
    elif isinstance(a, float) or isinstance(b, float):
        if not (isinstance(a, (int, float)) and isinstance(b, (int, float)) and _close(float(a), float(b))):
            out.append(f"{path}: {b!r} -> {a!r}")
    elif a != b:
        out.append(f"{path}: {b!r} -> {a!r}")


def design_diff():
    if not os.path.exists(DESIGN):
        return ["design values: no baseline yet (run `baseline.py accept`)"]
    out = []
    _walk(json.loads(json.dumps(design_values())), load(DESIGN), "design", out)
    return out


def cad_diff(slug):
    """Shapes of one CAD script that appeared, disappeared or changed since the baseline."""
    cur_p, base_p = os.path.join(CAD_CURRENT_DIR, slug + ".json"), os.path.join(CAD_BASE, slug + ".json")
    if not os.path.exists(cur_p):
        return [f"cad {slug}: no fingerprint (run `python3 tests/run_tests.py --cad`)"]
    if not os.path.exists(base_p):
        return [f"cad {slug}: no baseline yet (run `baseline.py accept`)"]
    cur, base = load(cur_p), load(base_p)
    out = [f"cad {slug}: shape REMOVED: {k}" for k in sorted(base.keys() - cur.keys())]
    out += [f"cad {slug}: new shape: {k}" for k in sorted(cur.keys() - base.keys())]
    from cadfp import NAMES as names
    for k in sorted(base.keys() & cur.keys()):
        moved = [f"{n} {b:.6g} -> {c:.6g}" for n, b, c in zip(names, base[k], cur[k])
                 if not _close(c, b, ABS if n in ("volume", "area") else GEO_ABS)]
        if len(base[k]) != len(cur[k]):
            moved.append(f"{len(base[k])} values in the baseline, {len(cur[k])} now (accept the new fingerprint)")
        if moved:
            out.append(f"cad {slug}: {k}: " + ", ".join(moved))
    return out


def cad_slugs():
    return sorted(f[:-5] for f in os.listdir(CAD_CURRENT_DIR) if f.endswith(".json")) if os.path.isdir(CAD_CURRENT_DIR) else []


def _margin(c):
    if c["limit"] is None or c["value"] is None:
        return float("nan")
    return (c["limit"] - c["value"]) if c["op"] in ("<=", "<") else (c["value"] - c["limit"])


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "diff"
    if cmd == "accept":
        os.makedirs(CAD_BASE, exist_ok=True)
        for n in PHYSICS_CURRENT:
            shutil.copy(os.path.join(PHYS, "results", n + ".json"), os.path.join(BASE, n + ".json"))
            print(f"baseline <- results/{n}.json")
        with open(DESIGN, "w", encoding="utf-8") as f:
            json.dump(design_values(), f, indent=1, sort_keys=True)
        print("baseline <- design values")
        for slug in cad_slugs():
            shutil.copy(os.path.join(CAD_CURRENT_DIR, slug + ".json"), os.path.join(CAD_BASE, slug + ".json"))
            print(f"baseline <- .current/cad/{slug}.json")
        return 0
    lines = [l for n in PHYSICS_CURRENT for l in diff(n)] + design_diff() + [l for s_ in cad_slugs() for l in cad_diff(s_)]
    print("baseline diff:\n  " + ("\n  ".join(lines) if lines else "no change"))
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
