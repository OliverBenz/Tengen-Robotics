"""Level 3: CAD.
- Static single-source test (fast, no FreeCAD): every physics attribute and GEO key a current CAD script reads exists.
  (2026-11-25 it found that build_parts.py still read j1_v4.WAVE after the wave washer was removed.)
- Headless build (slow, needs freecadcmd; run with GOARM_CAD=1): the script builds and its own checks end
  "RESULT: ALL CHECKS PASS". The build runs with GOARM_NO_EXPORT=1 so it does not overwrite STEP/STL/FCStd.
- Committed files (with GOARM_CAD=1): every committed .FCStd equals its CAD baseline and every STL/3MF/STEP has its
  part's volume (committed_cad.py), so a build changed without an export goes red. A fast test keeps the list complete.
- Screw holes (with GOARM_CAD=1): every hole fits the screw or insert in it (screw_holes.py).
"""
import importlib
import os
import re
import shutil
import subprocess
import sys
import unittest

from config import CAD_CURRENT, CAD_HISTORY, COMMITTED_CAD, COMMITTED_EXPORTS, FREECADCMD, LIB, PHYS, ROOT

sys.path[:0] = [PHYS, LIB]


def _read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def physics_imports(src):
    """{name used in the script: physics module} for every analysis module the script imports (aliases included).
    Derived from the import lines, so a new import is covered without editing tests/config.py."""
    mods = {f[:-3] for f in os.listdir(PHYS) if f.endswith(".py")}
    out = {}
    for line in re.findall(r"^\s*import ([\w, ]+?(?: as \w+)?)\s*(?:#.*)?$", src, re.M):
        for part in line.split(","):
            name, _, alias = part.strip().partition(" as ")
            if name in mods:
                out[alias or name] = name
    return out


class TestCadSingleSource(unittest.TestCase):
    def test_references_exist(self):
        for path, spec in CAD_CURRENT.items():
            src = "\n".join(_read(p) for p in [path] + spec.get("src", []))
            code = re.sub(r"#.*", "", src)                           # comments mention file names (j1_v4.py)
            for alias, mod in physics_imports(src).items():
                m = importlib.import_module(mod)
                for attr in sorted(set(re.findall(rf"\b{alias}\.([A-Za-z_]\w*)", code)) - {"py", "md", "json"}):   # file names (results/x.json)
                    with self.subTest(cad=path, ref=f"{mod}.{attr}"):
                        self.assertTrue(hasattr(m, attr), f"{path} reads {mod}.{attr}, which no longer exists")
            for alias, target in spec.get("geo", {}).items():        # alias in the CAD script -> "module.DICT"
                gmod, gname = target.split(".")
                geo = getattr(importlib.import_module(gmod), gname)
                for key in sorted(set(re.findall(rf'\b{alias}\[["\'](\w+)["\']\]', src))):
                    with self.subTest(cad=path, key=key):
                        self.assertIn(key, geo, f"{path} reads {alias}['{key}'], not in {target}")

    def test_imports_found(self):
        """The import scan itself: it must find the modules the scripts are known to read."""
        src = _read("hardware/2_elbow/elbow_parts.py") + _read("hardware/2_elbow/elbow_checks.py")
        self.assertTrue({"j1_v4", "j2_v4", "l1drive_v1", "cable_v11", "arm_v1"} <= set(physics_imports(src).values()))
        self.assertEqual(physics_imports("    import cycle_v11 as cy  # noqa\nimport drivetrain, j1_v4\n"),
                         {"cy": "cycle_v11", "drivetrain": "drivetrain", "j1_v4": "j1_v4"})


class TestCadFingerprint(unittest.TestCase):
    def test_diff_sees_changes(self):
        """The geometry comparison itself: a 0.01 mm move, a lost shape and a new shape are all reported."""
        import tempfile
        import baseline
        d = tempfile.mkdtemp()
        old = (baseline.CAD_BASE, baseline.CAD_CURRENT_DIR)
        baseline.CAD_BASE = baseline.CAD_CURRENT_DIR = d
        try:
            import json
            json.dump({"D/a": [1, 2, 0, 0, 0, 1, 1, 1], "D/b": [1, 2, 0, 0, 0, 1, 1, 1]}, open(os.path.join(d, "x.json"), "w"))
            self.assertEqual(baseline.cad_diff("x"), [])
            baseline.CAD_BASE = os.path.join(d, "base")
            os.makedirs(baseline.CAD_BASE)
            json.dump({"D/a": [1, 2, 0, 0, 0, 1, 1, 1.01], "D/c": [1, 2, 0, 0, 0, 1, 1, 1]},
                      open(os.path.join(baseline.CAD_BASE, "x.json"), "w"))
            self.assertEqual(len(baseline.cad_diff("x")), 3, baseline.cad_diff("x"))
        finally:
            baseline.CAD_BASE, baseline.CAD_CURRENT_DIR = old


class TestCommittedList(unittest.TestCase):
    def test_every_committed_cad_file_is_checked(self):
        """A new module's .FCStd or export folder must be added to config.COMMITTED_CAD / COMMITTED_EXPORTS."""
        files = subprocess.run(["git", "ls-files", "*.FCStd", "*.stl", "*.step", "*.3mf"], cwd=ROOT, capture_output=True,
                               text=True).stdout.split()
        checked = {f for f, _, _ in COMMITTED_CAD}
        for f in files:
            if any(f.startswith(h) for h in CAD_HISTORY) or f.startswith("hardware/system/step/"):
                continue
            with self.subTest(f=f):
                if f.endswith(".FCStd"):
                    self.assertIn(f, checked, "add it to config.COMMITTED_CAD")
                else:
                    self.assertIn(os.path.dirname(os.path.dirname(f)), COMMITTED_EXPORTS, "add its folder to config.COMMITTED_EXPORTS")


@unittest.skipUnless(os.environ.get("GOARM_CAD") == "1", "slow: set GOARM_CAD=1")
@unittest.skipUnless(shutil.which(FREECADCMD), "freecadcmd not installed")
class TestCommittedFiles(unittest.TestCase):
    def test_committed_files_are_fresh(self):
        import cadrun
        cadrun.start()
        bad, out = cadrun._FUT[cadrun.COMMITTED].result()
        self.assertIsNotNone(bad, "committed_cad.py crashed:\n" + "\n".join(out.strip().splitlines()[-15:]))
        self.assertFalse(bad, "committed CAD files are stale (export the module again: tools/cadbuild.py <script> --export):\n  "
                         + "\n  ".join(bad[:30]))

    def test_every_hole_fits_its_screw(self):
        """screw_holes.py: clearance, insert, sleeve and self-tapping holes match each screw's size (params)."""
        import cadrun
        cadrun.start()
        bad, out = cadrun._FUT[cadrun.SCREWS].result()
        self.assertIsNotNone(bad, "screw_holes.py crashed:\n" + "\n".join(out.strip().splitlines()[-15:]))
        self.assertFalse(bad, "holes that do not fit their screw:\n  " + "\n  ".join(bad[:30]))


@unittest.skipUnless(os.environ.get("GOARM_CAD") == "1", "slow: set GOARM_CAD=1")
@unittest.skipUnless(shutil.which(FREECADCMD), "freecadcmd not installed")
class TestCadBuild(unittest.TestCase):
    def test_builds_and_checks_pass(self):
        import baseline
        import cadrun                                            # parallel builds, started by run_tests.py --cad (or here)
        paths = cadrun.selected()
        for path in paths:
            self.assertIn("GOARM_NO_EXPORT", _read(path), f"{path}: honour GOARM_NO_EXPORT first, or the test overwrites its files")
        outs = cadrun.results()
        for path in paths:
            with self.subTest(cad=path):
                out = outs[path]
                self.assertIn("RESULT: ALL CHECKS PASS", out, f"{path}:\n" + "\n".join(out.strip().splitlines()[-15:]))
                rep = CAD_CURRENT[path].get("report")
                if rep:                                          # the committed report is what the build says today
                    said = {ln.rstrip() for ln in re.sub(r"\t*\(\d+ %\)\t*", "", out).splitlines()}
                    stale = [ln.rstrip() for ln in _read(rep).splitlines()
                             if ln.strip() and ln.rstrip() not in said and not re.search(r"\.brep sha256 ", ln)]
                    self.assertFalse(stale, f"{rep} is stale (export again: tools/cadbuild.py {path} --export):\n  "
                                     + "\n  ".join(stale[:10]))
                if cadrun.fingerprinted(path):
                    lines = baseline.cad_diff(cadrun.slug(path))
                    self.assertFalse(lines, f"{path}: geometry differs from tests/baseline/cad/ (accept only if intended):\n  "
                                     + "\n  ".join(lines[:30]) + (f"\n  ... {len(lines) - 30} more" if len(lines) > 30 else ""))


if __name__ == "__main__":
    unittest.main()
