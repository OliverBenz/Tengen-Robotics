"""Transmission error of a two-pulley toothed-belt stage caused by pulley eccentricity.

Model (kinematic, quasi-static, belt at rest with both strands pretensioned):
  * pitch circles R1 (driver) and R2 (driven); centre distance C
  * either pulley's pitch circle may be offset by e from its rotation axis
    (the offset rotates with the pulley)
  * each strand is a common external tangent; belt coordinate continuity along a strand gives
        R1*(phi_t - th1) - R2*(phi_t - th2) + side*L = const
  * with two elastic strands of equal stiffness the driven pulley settles at the mean of the two
    single-strand solutions (holds while both strands stay taut, i.e. at rest / low torque)
Returns the peak transmission error (rad at the driven shaft) over one revolution of the eccentric pulley.

Run standalone for a table: python3 analysis/belt_te.py
"""
import math


def _tangent(c1, r1, c2, r2, side):
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    th = math.atan2(dy, dx)
    a = math.acos((r1 - r2) / d)
    n = (math.cos(th + side * a), math.sin(th + side * a))
    p1 = (c1[0] + r1 * n[0], c1[1] + r1 * n[1])
    p2 = (c2[0] + r2 * n[0], c2[1] + r2 * n[1])
    return p1, p2, th + side * a


def transmission_error(R1, R2, C, e, which="driven", n=360):
    """Peak TE (rad, driven shaft). which: 'driven' or 'driver' (the eccentric one)."""
    def centres(th1, th2):
        c1 = (e * math.cos(th1), e * math.sin(th1)) if which == "driver" else (0.0, 0.0)
        c2 = (C + e * math.cos(th2), e * math.sin(th2)) if which == "driven" else (C, 0.0)
        return c1, c2

    def strand_const(th1, th2, side):
        c1, c2 = centres(th1, th2)
        p1, p2, ang = _tangent(c1, R1, c2, R2, side)
        return R1 * (ang - th1) - R2 * (ang - th2) + side * math.hypot(p2[0] - p1[0], p2[1] - p1[1])

    # one full revolution of the eccentric pulley
    turns = 2 * math.pi
    sols = []
    for side in (1, -1):
        c0 = strand_const(0.0, 0.0, side)
        errs = []
        for k in range(n + 1):
            if which == "driven":
                th2i = turns * k / n
                th1 = th2i * R2 / R1
            else:
                th1 = turns * k / n
                th2i = th1 * R1 / R2
            lo, hi = th2i - 0.05, th2i + 0.05
            f = lambda t2: strand_const(th1, t2, side) - c0
            flo = f(lo)
            for _ in range(70):
                mid = 0.5 * (lo + hi)
                fm = f(mid)
                if flo * fm <= 0:
                    hi = mid
                else:
                    lo, flo = mid, fm
            errs.append(0.5 * (lo + hi) - th2i)
        sols.append(errs)
    mean = [(a + b) / 2 for a, b in zip(*sols)]
    return (max(mean) - min(mean)) / 2, max((max(s) - min(s)) / 2 for s in sols)


if __name__ == "__main__":
    from drivetrain import design, pd
    print("| Stage | eccentric pulley | e/R bound (mrad) | single strand | two strands (at rest) |")
    print("|---|---|---|---|---|")
    for name, (z1, z2, L, C) in design().items():
        R1, R2 = pd(z1) / 2, pd(z2) / 2
        for which, Rx in (("driven", R2), ("driver", R1)):
            m, s = transmission_error(R1, R2, C, 0.05, which)
            bound = 0.05 / Rx * (1 if which == "driven" else R1 / R2)
            print(f"| {name} | {which} ({z2 if which=='driven' else z1}T), e 0.05 | {bound*1e3:.3f} | {s*1e3:.3f} | "
                  f"{m*1e3:.3f} |")
