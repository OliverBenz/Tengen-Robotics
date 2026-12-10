"""Level 0: top-level requirements, each traced to a decision and checked against generated results.
A requirement change = edit REQS (and the decision); the suite then shows what no longer meets it."""
import os
import re
import unittest

from config import ROOT


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def cycle_mean():
    m = re.search(r"Design operating point.*?\*\*([\d.]+) s mean", read("analysis/results/cycle_v11.md"))
    return float(m.group(1))


def budget_total():
    t = 0.0
    for line in read("docs/design/14_budget_bom.md").splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) >= 7 and c[1] and not c[1].startswith("**") and c[1] not in ("Group", "---"):
            try:
                t += float(c[5])
            except ValueError:
                pass
    return t


def stated_budget():
    m = re.search(r"\*\*Total \(v1\)\*\*.*?≈ (\d+) €", read("docs/design/14_budget_bom.md"))
    return float(m.group(1))


# (ID, decision, statement, measured value function, limit, comparison)
REQS = [
    ("R-SPEED", "D48/D55", "mean time per stone ≤ 2.0 s (target, never traded for builder time)", cycle_mean, 2.0, "le"),
    ("R-BUDGET", "D55", "BOM estimate ≤ 260 €", budget_total, 260.5, "le"),
]


class TestRequirements(unittest.TestCase):
    def test_requirements(self):
        for rid, dec, text, fn, lim, cmp_ in REQS:
            with self.subTest(req=rid):
                v = fn()
                ok = v <= lim if cmp_ == "le" else v >= lim
                self.assertTrue(ok, f"{rid} ({dec}) {text}: measured {v:.2f}, limit {lim}")

    def test_budget_total_matches_rows(self):
        """The stated total in the BOM equals the sum of its rows (time-waste T12)."""
        self.assertAlmostEqual(stated_budget(), budget_total(), delta=1.0)


if __name__ == "__main__":
    unittest.main()
