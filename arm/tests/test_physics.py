"""Level 2b: calculations. Every current physics script passes, and every guarded check can fail (mutation tests, E18)."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

from config import EXIT_ONLY, MUTATIONS, PHYS, PHYSICS_CURRENT


def run(code):
    return subprocess.run([sys.executable, "-c", code], cwd=PHYS, capture_output=True, text=True)


class TestPhysicsVerdicts(unittest.TestCase):
    def test_current_scripts_pass(self):
        """Reads the ledger JSON written by the pre-run in run_tests.py (or run_physics.py)."""
        for name in PHYSICS_CURRENT:
            with self.subTest(script=name):
                d = json.load(open(os.path.join(PHYS, "results", name + ".json"), encoding="utf-8"))
                self.assertEqual(d["verdict"], "ALL CHECKS OK", f"{name}: {d['verdict']}")
                self.assertTrue(d["checks"], f"{name}: no checks recorded")


class TestQuietImport(unittest.TestCase):
    def test_import_prints_and_writes_nothing(self):
        """The CAD and the tests import calculations for their values: an import computes, it never reports or writes."""
        before = {f: os.path.getmtime(os.path.join(PHYS, "results", f)) for f in os.listdir(os.path.join(PHYS, "results"))}
        for name in PHYSICS_CURRENT:
            with self.subTest(module=name):
                r = run(f"import {name}")
                self.assertEqual(r.returncode, 0, r.stderr[-300:])
                self.assertEqual(r.stdout, "", f"{name} prints on import")
        after = {f: os.path.getmtime(os.path.join(PHYS, "results", f)) for f in os.listdir(os.path.join(PHYS, "results"))}
        self.assertEqual(before, after, "an import wrote into analysis/results")


class TestExitOnly(unittest.TestCase):
    def test_exit_only_scripts_pass(self):
        """Calculations without a ledger (config.EXIT_ONLY) must end with exit 0, e.g. coupon_fit's prediction (D66)."""
        for name in EXIT_ONLY:
            with self.subTest(script=name):
                r = subprocess.run([sys.executable, name + ".py"], cwd=PHYS, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, f"{name}.py: " + (r.stdout + r.stderr)[-600:])


class TestChecksCanFail(unittest.TestCase):
    """Break one input; the named check must report FAIL. A check that stays OK is a check that cannot fail."""

    @staticmethod
    def _mutate(item):
        module, patch, check, why = item
        out = tempfile.NamedTemporaryFile(suffix=".md", delete=False).name
        code = (f"import contextlib, io, sys\n"
                f"with contextlib.redirect_stdout(io.StringIO()):\n"
                f"    import {module} as m\n"
                f"m.OUT = {out!r}\n{patch}\n"
                f"with contextlib.redirect_stdout(io.StringIO()):\n"
                f"    ok = m.main()\n"
                f"ok = ok['ok'] if isinstance(ok, dict) else ok\n"          # cycle_v11.main() returns its results
                f"sys.exit(0 if ok else 1)\n")
        r = run(code)
        js = os.path.splitext(out)[0] + ".json"                 # the ledger, written next to m.OUT
        failed = ([k for k, c in json.load(open(js, encoding="utf-8"))["checks"].items() if not c["ok"]]
                  if os.path.exists(js) else None)
        for p in (out, js):
            if os.path.exists(p):
                os.unlink(p)
        return r, failed

    def test_mutations(self):
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:       # independent processes: run them all at once
            outs = list(ex.map(self._mutate, MUTATIONS))
        for (module, patch, check, why), (r, failed) in zip(MUTATIONS, outs):
            with self.subTest(module=module, check=check, why=why):
                self.assertNotEqual(r.returncode, 0, f"{why}: script still passes ({r.stderr[-300:]})")
                self.assertIsNotNone(failed, f"{why}: no ledger written ({r.stderr[-300:]})")
                self.assertIn(check, failed, f"{why}: expected check '{check}' to fail, got {failed}")   # exact name

if __name__ == "__main__":
    unittest.main()
