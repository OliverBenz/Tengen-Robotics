# Constraints — printer & material

## Bambu Lab A1
- Build volume: **256 × 256 × 256 mm**. Use **≤ 240 × 240 mm** per part as the working limit, which leaves margin for
  brim and purge.
- The flat diagonal is about 360 mm. Long thin parts up to about **330 mm** fit diagonally, but avoid that if possible,
  because the warping risk grows with length.
- Nozzle: 0.4 mm. Assume 0.2 mm layers, ≥ 4 walls on load-bearing parts (≥ 1.6 mm), and 25–40 % gyroid infill (≥ 50 %
  around bearing and bolt bosses).
- The A1 is a bed-slinger (the bed moves in Y), so tall, thin parts wobble. Keep the height-to-footprint ratio sensible
  or print them lying down.
- Sources: [Bambu A1 spec sheet](https://cdn.shopify.com/s/files/1/0635/8247/0318/files/A1_Spec_EN_1.pdf),
  [Tom's Hardware review](https://www.tomshardware.com/3d-printing/bambu-lab-a1-review).

**Consequence:** the arm links (L ≈ 290–315 mm, see workspace) do **not** fit in one piece. Either split each link in
two with bolted, overlapping or keyed joints, or use the 10 mm steel rods or printed tubes as spars with printed end
blocks.

## PETG behaviour (relevant to design)
- It is tougher than PLA and creeps less under steady load. It is good for clamps and snap fits. It is slightly more
  flexible, so links need deeper sections for stiffness.
- It **strings and oozes**, so small holes and fine features come out undersized. Holes need more clearance than in
  PLA.
- It bonds very well to PEI, so use glue stick or a textured plate as a release agent.
- Shrinkage is about 0.3–0.5 %, which is noticeable over 250 mm (≈ 1 mm). **Don't rely on long printed distances for
  precision.** Precision comes from bearings, rods and calibration.
- Bridging and overhangs are worse than with PLA. Keep overhangs ≤ 45°, and design horizontal holes as teardrops or
  diamonds.
- Heat-set inserts (M3/M4) work well in PETG. Prefer them over self-tapping into plastic for joints that get
  reassembled.

## Default clearances (start values; calibrate with test coupons)

> **See `analysis/results/print_tolerances.md` (D36):** these values alone don't guarantee critical fits.
> Bearing/journal fits need crush ribs or coupon tuning.

"Tolerances not too tight" means we start loose and tighten only where needed. All values are **diametral** (added to
the nominal diameter) unless noted.

| Fit | Use | Adjustment from nominal |
|---|---|---|
| Free sliding / rotating | Shafts in plain printed holes, covers | **+0.40 to +0.50** |
| Easy slip-in | Rods into clamps (10 mm → 10.3), bolt clearance | **+0.30**. Bolt holes: M3 3.4, M4 4.5, M5 5.5, M8 8.5 |
| Bearing seat (radial, press by hand) | 608 (22 → 22.15), 6806 (42 → 42.15), 6807 (47 → 47.15), LM10UU (19 → 19.15) | **+0.10 to +0.20**, plus crush ribs (3–6 ribs, 0.2 mm high) so slightly oversize holes still grip |
| Bearing on printed shaft | Bearing ID on a printed spigot | **−0.05 to −0.10** on the spigot, with crush ribs |
| Torque-transmitting bolt hole | Joint coupler bolts (no play in torque paths) | Bolt hole equal to the **tap drill size** (M4 → 3.5, then drilled or tapped), or a printed key/dowel |
| Nut trap | Hex across flats | **+0.30** across flats, +0.5 depth |
| Heat-set insert | Per the insert datasheet | As specified, usually −0.1 to −0.2 against the insert OD |
| Mating printed parts | Tongue in groove, stacking | **0.20 to 0.30 gap per side** |
| Thrust bearing (51107 / 51108) | Locating spigot and recess | **+0.30** on the recess OD and −0.30 on the spigot. Loose is fine, because the axial preload does the locating |

☐ Before large prints, print a **fit-test coupon** with the 608, 6806, 6807 and LM10UU seats, a 10 mm rod hole, M3/M4
bolt holes and nut traps, and a T8 nut pocket. Record the results here.

## Print-time budget
- Keep any single part under about **10 h**, at PETG standard speeds on the A1 (slower than PLA).
- Expect a total print time of 100+ h for the whole robot. Estimate it per part once modelling starts.
