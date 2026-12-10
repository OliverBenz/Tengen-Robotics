"""Level 2a: the shared physics models against hand-calculated values (fast, no script runs).
If one of these fails, every script that uses the model is suspect."""
import contextlib
import io
import math
import sys
import unittest

from config import LIB, PHYS

sys.path[:0] = [PHYS, LIB]
with contextlib.redirect_stdout(io.StringIO()):
    import cycle_v11 as cy  # noqa: E402
    import j1_v4 as j1  # noqa: E402
import params as P  # noqa: E402


class TestSpring(unittest.TestCase):
    def test_rate_by_hand(self):
        # k = G d^4 / (8 D^3 n) = 81500 * 0.8^4 / (8 * 6.2^3 * 7) = 2.501 N/mm (EN 13906-1)
        self.assertAlmostEqual(j1.spring()["k"], 81500 * 0.8 ** 4 / (8 * 6.2 ** 3 * 7), places=6)
        self.assertAlmostEqual(j1.spring()["k"], 2.501, places=3)

    def test_block_length(self):
        self.assertAlmostEqual(j1.spring()["Lc"], P.SPRING.nt * P.SPRING.d)


class TestCoilStack(unittest.TestCase):
    def test_single_term(self):
        st = j1.coil_stack([("W", +1, 12.0, 12.0, 12.0)], n=1, settle=0.0, n_mc=200)
        k = j1.spring()["k"]
        self.assertAlmostEqual(st["F_nom"], k * (P.SPRING.L0 - 12.0))
        self.assertLessEqual(st["F_min"], st["F_nom"])
        self.assertGreaterEqual(st["F_max"], st["F_nom"])

    def test_signs(self):
        """A longer positive term lengthens W (less force); a longer negative term shortens it."""
        a = j1.coil_stack([("a", +1, 10.0, 9.0, 11.0), ("b", -1, 0.0, -1.0, 1.0)], n=1, n_mc=10)
        self.assertAlmostEqual(a["W_lo"], 9.0 - 1.0)
        self.assertAlmostEqual(a["W_hi"], 11.0 + 1.0)


class TestBelts(unittest.TestCase):
    def test_allowable(self):
        # SDP-SI 2M GT2: 111 N per 25.4 mm -> 15 mm: 65.55 N
        self.assertAlmostEqual(cy.belt_allow(15), 111 * 15 / 25.4, places=6)

    def test_t0_target(self):
        F = 40.0
        self.assertAlmostEqual(cy.t0_target(F), (F / 2 + cy.SLACK_MIN + cy.FRICTION_ALLOW) / (1 - cy.SET_TOL))
        # slack side at -10 % setting keeps the minimum; tight side at +10 %
        self.assertAlmostEqual(cy.t0_target(F) * (1 - cy.SET_TOL) - F / 2, cy.SLACK_MIN + cy.FRICTION_ALLOW)
        self.assertAlmostEqual(cy.tight_side(F), cy.t0_target(F) * (1 + cy.SET_TOL) + F / 2)


class TestRubberAndRings(unittest.TestCase):
    def test_gent_shore70(self):
        # Gent: E = 0.0981 (56 + 7.66 s) / (0.137505 (254 - 2.54 s)) = 5.54 MPa at Shore A 70
        self.assertAlmostEqual(j1.pad_k(10, 10, 3, 70)["E"], 5.54, places=2)

    def test_ring_eversion_scaling(self):
        """sigma ~ 1/t^2, phi ~ 1/t^3, both linear in F."""
        a = j1.ring_eversion(100, 24, 18.3, 17.8, 28, 3.0)
        b = j1.ring_eversion(100, 24, 18.3, 17.8, 28, 6.0)
        c = j1.ring_eversion(200, 24, 18.3, 17.8, 28, 3.0)
        self.assertAlmostEqual(a["sigma"] / b["sigma"], 4.0, places=6)
        self.assertAlmostEqual(a["phi"] / b["phi"], 8.0, places=6)
        self.assertAlmostEqual(c["sigma"] / a["sigma"], 2.0, places=6)

    def test_tube_props(self):
        tp = j1.tube_props(35.0, 1.5)
        self.assertAlmostEqual(tp["A"], math.pi / 4 * (35 ** 2 - 32 ** 2))


if __name__ == "__main__":
    unittest.main()
