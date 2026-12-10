# Reviews

An independent reviewer checked every module's calculations and CAD before anything was printed. Each file holds one
review: the findings (numbered, with a severity: Blocker, Major, Minor) and the response to each. The response is
usually a design change logged in [`../design/91_decisions.md`](../design/91_decisions.md).

Each review is a record of its date. It describes the design as it was then, including parts and methods that changed
later. The reviews keep their original finding IDs, because the decision log and the code cite them (for example
"review m1final K4"). Paths in them are also the paths of their date: the LaTeX manual they cite (`docs/manual/`) was
replaced by the HTML guides (D71). For the current design, read the decision log. For the history of one detail, follow
its finding ID here.

| Date | File | Scope | Finding IDs |
|---|---|---|---|
| 2026-11-24 | [REVIEW_2026-11-24.md](REVIEW_2026-11-24.md) | first physics review (joint loads, belts, accuracy) | F |
| 2026-11-24 | [REVIEW_2026-11-24_m1v3.md](REVIEW_2026-11-24_m1v3.md) | module 1 v3 (rigid J1 rotor, bearing housing, stops) | R |
| 2026-11-24 | [REVIEW_2026-11-24_m1v31.md](REVIEW_2026-11-24_m1v31.md) | module 1 v3.1, verification | V |
| 2026-11-25 | [REVIEW_2026-11-25_m1v32.md](REVIEW_2026-11-25_m1v32.md) | module 1 v3.2, verification | W |
| 2026-11-25 | [REVIEW_2026-11-25_m1v33.md](REVIEW_2026-11-25_m1v33.md) | module 1 v3.3, verification | X |
| 2026-11-25 | [REVIEW_2026-11-25_v1.md](REVIEW_2026-11-25_v1.md) | first whole-machine model v1.0 | Y |
| 2026-11-25 | [REVIEW_2026-11-25_v11.md](REVIEW_2026-11-25_v11.md) | v1.1: cycle time, J1 v4, cable twist bundle, J2 v4 | Z |
| 2026-11-25 | [REVIEW_2026-11-25_v41.md](REVIEW_2026-11-25_v41.md) | v4.1 joint calculations | P |
| 2026-11-25 | [REVIEW_2026-11-25_v42_builder.md](REVIEW_2026-11-25_v42_builder.md) | v4.1 from the builder's point of view | B- |
| 2026-11-25 | [REVIEW_2026-11-25_v42b.md](REVIEW_2026-11-25_v42b.md) | v4.2, scoped re-review | S |
| 2026-11-25 | [REVIEW_2026-11-25_v42c.md](REVIEW_2026-11-25_v42c.md) | v4.2 fix round, scoped re-review | R |
| 2026-11-25 | [REVIEW_2026-11-25_system_v2v4.md](REVIEW_2026-11-25_system_v2v4.md) | system model: Z head, J2 drive, L2 root | S2 |
| 2026-11-26 | [REVIEW_2026-11-26_coupon42.md](REVIEW_2026-11-26_coupon42.md) | fit coupon v4.2 | K |
| 2026-11-26 | [REVIEW_2026-11-26_j1deck.md](REVIEW_2026-11-26_j1deck.md) | J1 drive deck | D |
| 2026-11-26 | [REVIEW_2026-11-26_j1cad.md](REVIEW_2026-11-26_j1cad.md) | module 1 v4.2 CAD gate | G |
| 2026-11-26 | [REVIEW_2026-11-26_j1cad2.md](REVIEW_2026-11-26_j1cad2.md) | module 1 CAD, re-review | H |
| 2026-11-27 | [REVIEW_2026-11-27_m1final.md](REVIEW_2026-11-27_m1final.md) | module 1 release gate | K |
| 2026-11-27 | [REVIEW_2026-11-27_m2pre.md](REVIEW_2026-11-27_m2pre.md) | module 2 before part CAD | L |
| 2026-12-01 | [REVIEW_2026-12-01_m2release.md](REVIEW_2026-12-01_m2release.md) | module 2 release gate | M |
| 2026-12-01 | [REVIEW_2026-12-01_m2fix.md](REVIEW_2026-12-01_m2fix.md) | module 2 release fixes | X |
| 2026-12-01 | [REVIEW_2026-12-01_m34.md](REVIEW_2026-12-01_m34.md) | module 3 (L2) and module 4 (Z head) | R |
| 2026-12-08 | [REVIEW_coupon_fit.md](REVIEW_coupon_fit.md) | fit corrections from the coupon readings | C |
| 2026-12-08 | [REVIEW_2026-12-08_system.md](REVIEW_2026-12-08_system.md) | calculations and code of the whole system | H |

Finding letters repeat between reviews (several reviews use K, R or X). The review name in a citation tells them
apart.
