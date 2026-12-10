"""Level 2d: the committed documents are what the generators make today.

The guides, order lists, print lists and the shopping list are generated from the CAD reports, the BOM data and the
calculation results (tools/docgen/). This test copies arm/ without the large binary files into a temporary folder, runs
every generator there and compares each generated text file with the committed one. A difference means either a
generator or its input changed and the documents were not regenerated, or a cleanup changed what a generator writes.
Fix: run the generators (`python3 tools/docgen/<name>.py`, see GENERATORS in config.py) and review the diff.
"""
import filecmp
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from config import GENERATED_DIRS, GENERATORS, ROOT

BINARY = ("*.FCStd", "*.stl", "*.step", "*.3mf", "*.brep", "*.png", "*.jpg", "*.FCBak", "__pycache__", ".current")
TEXT = (".md", ".csv", ".html", ".json", ".txt")


class TestGenerated(unittest.TestCase):
    def test_documents_up_to_date(self):
        tmp = tempfile.mkdtemp(prefix="goarm_gen_")
        try:
            copy = os.path.join(tmp, "arm")
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(*BINARY))
            for g in GENERATORS:
                r = subprocess.run([sys.executable, g], cwd=copy, capture_output=True, text=True, timeout=300)
                self.assertEqual(r.returncode, 0, f"{g} failed:\n{r.stderr[-2000:]}")
            stale, missing = [], []
            for d in GENERATED_DIRS:
                for dirpath, _, files in os.walk(os.path.join(copy, d)):
                    for fn in files:
                        if not fn.endswith(TEXT):
                            continue
                        new = os.path.join(dirpath, fn)
                        rel = os.path.relpath(new, copy)
                        old = os.path.join(ROOT, rel)
                        if not os.path.exists(old):
                            missing.append(rel)
                        elif not filecmp.cmp(new, old, shallow=False):
                            stale.append(rel)
            self.assertFalse(stale or missing, "generated documents differ from the committed ones (run the generators in "
                             "tests/config.py GENERATORS and review the diff):\n  stale: " + ", ".join(stale)
                             + "\n  not committed: " + ", ".join(missing))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
