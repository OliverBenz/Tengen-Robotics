"""Level 1: the single source (hardware/lib/params/) is self-consistent. Fast, no physics, no CAD."""
import sys
import unittest

from config import LIB

sys.path.insert(0, LIB)
import params as P  # noqa: E402


class TestParams(unittest.TestCase):
    def test_fit_windows(self):
        for name, f in P.FIT.items():
            lo, hi = f.want
            self.assertLess(lo, hi, f"{name}: wanted window empty")
            self.assertTrue(f.note, f"{name}: fit without a note (where it is used)")

    def test_bearings(self):
        for name, b in P.BRG.items():
            self.assertGreater(b.D, b.d, name)
            if "land_i" in b and "land_o" in b:
                self.assertTrue(b.d < b.land_i < b.land_o < b.D, f"{name}: ring lands out of order")

    def test_spring_counts(self):
        self.assertEqual(set(P.SPRING.n_per_joint), {"J1", "J2"})
        self.assertGreater(P.SPRING.nt, P.SPRING.n, "total coils must exceed active coils")

    def test_sourced_vendor_values(self):
        """H2/C6: vendor ratings carry a source."""
        self.assertIn("source", P.MGN9C)
        self.assertTrue(P.MGN9C.source)

    def test_tube_window(self):
        lo, hi = P.TUBE35.od_window
        self.assertLess(lo, hi)
        self.assertLessEqual(hi, P.BRG["6807"].d + 1e-9, "tube OD above the 6807 bore: the rings would not slide")

    def test_rib_radius_lookup(self):
        for brg in P.RIB.n:
            self.assertGreater(P.rib_r(brg), 0)


if __name__ == "__main__":
    unittest.main()
