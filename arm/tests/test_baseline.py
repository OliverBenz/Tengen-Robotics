"""Level 2c: nothing moved unexplained. The calculation results and the design inputs equal the committed baseline
(tests/baseline/); the CAD geometry is compared in test_cad.py after the builds. Intended changes: read
`python3 tests/baseline.py diff`, then `python3 tests/baseline.py accept` in the same commit as the change."""
import unittest

import baseline
from config import PHYSICS_CURRENT


class TestBaseline(unittest.TestCase):
    def test_results_unchanged(self):
        lines = [l for n in PHYSICS_CURRENT for l in baseline.diff(n)]
        self.assertFalse(lines, "results differ from tests/baseline/ (accept only if intended):\n  " + "\n  ".join(lines))

    def test_design_values_unchanged(self):
        lines = baseline.design_diff()
        self.assertFalse(lines, "design inputs differ from tests/baseline/design_values.json (accept only if intended):\n  "
                         + "\n  ".join(lines[:40]))

    def test_snapshot_sees_changes(self):
        """The comparison itself: a 1e-4 relative change, a new key and a removed key are all reported."""
        out = []
        baseline._walk({"a": 1.0001, "n": 1, "new": 2}, {"a": 1.0, "n": 1, "gone": 3}, "x", out)
        self.assertEqual(sorted(out), ["x.a: 1.0 -> 1.0001", "x.gone: REMOVED", "x.new: new"])
        out = []
        baseline._walk({"a": [1.0, 2.0]}, {"a": [1.0, 2.0 + 1e-12]}, "x", out)
        self.assertEqual(out, [])


if __name__ == "__main__":
    unittest.main()
