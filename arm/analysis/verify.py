"""Machine-readable verification ledger for the physics scripts (tests/README.md).

Every check and every key number of a script goes through one Ledger, which writes analysis/results/<script>.json:
  {"script", "verdict", "checks": {id: {ok, value, limit, op, unit, ref}}, "values": {key: {value, unit, ref}}}
The test suite compares this JSON with the committed baseline (tests/baseline/), so an agent sees exactly which check
or number moved, and a check that silently disappears is a failure.

Usage in a script:
    L = verify.Ledger("j1_v4")
    L.check("preload", value=F_left, limit=20.0, op=">=", unit="N", ref="B18")   # computed pass/fail
    L.check("tube fit", ok_fit)                                                   # boolean, when no single value exists
    L.value("preload_F_min", st["F_min"], "N")
    L.write()        # at the end; returns True when every check passed
"""
import json
import math
import os

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
OPS = {"<=": lambda v, l: v <= l + 1e-9, ">=": lambda v, l: v >= l - 1e-9, "<": lambda v, l: v < l, ">": lambda v,
       l: v > l}


def _num(v):
    if v is None:
        return None
    v = float(v)
    return None if math.isnan(v) else round(v, 9)


class Ledger:
    def __init__(self, script):
        self.script = script
        self.checks = {}
        self.values = {}

    def check(self, cid, ok=None, *, value=None, limit=None, op="<=", unit="", ref=""):
        """Record a check and return "OK"/"FAIL" for the report text. Give value + limit (+ op) for a computed check,
        or ok for a combined boolean. IDs are unique per script."""
        assert cid not in self.checks, f"duplicate check id {cid!r} in {self.script}"
        if value is not None and limit is not None:
            computed = OPS[op](value, limit)
            ok = computed if ok is None else (bool(ok) and computed)
        assert ok is not None, f"check {cid!r}: give ok or value + limit"
        self.checks[cid] = dict(ok=bool(ok), value=_num(value), limit=_num(limit), op=op if limit is not None else None,
                                unit=unit, ref=ref)
        return "OK" if ok else "FAIL"

    def value(self, key, v, unit="", ref=""):
        """Record a key number (it enters the baseline diff). Returns v, so it can wrap an expression."""
        assert key not in self.values, f"duplicate value key {key!r} in {self.script}"
        self.values[key] = dict(value=_num(v), unit=unit, ref=ref)
        return v

    def failed(self):
        return [k for k, c in self.checks.items() if not c["ok"]]

    def verdict(self):
        f = self.failed()
        return "ALL CHECKS OK" if not f else "FAIL: " + ", ".join(f)

    def write(self, path=None):
        path = path or os.path.join(RES, self.script + ".json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dict(script=self.script, verdict=self.verdict(), checks=self.checks, values=self.values), f,
                      indent=1, ensure_ascii=False, sort_keys=True)
            f.write("\n")
        return not self.failed()
