# Concept sketches (v0.1, 2026-11-24)

**Status: adopted as C1 (D20–D23).** The user delegated the engineering decisions (D25). All concepts are our own
(D8/D9). The numbers are first-pass estimates; the calculations are summarised in §7.

---

## 1. Overall architecture — recommended concept "C1"

```
SIDE VIEW (section through J1 and the arm, arm stretched toward the human, +Y →)

                         Z-head (front Z, swappable module)
                                   ┌─┐  ← rack rises above the arm when lifted
  J2 motor = counterweight         │ │
   ┌────┐                          │ │
   │M2  │ stage 1     L1 (300 c-c) │ │    L2 (300 c-c)
   │    ├──┐ belt ═══════════════╗ │ │  ═══════════════════╗ ┌┴─┴┐ 28BYJ-48 + pinion
 ══╪════╪══╪══ 2× Al-tube spars ═╬═╪═╪══ 2× Al-tube spars ══╬═┤   │
   └────┘  │  (belt runs between ║ J2 (51107 pair + 6806)   │ │HEAD│  arm plane ≈ 110 mm
           │   the two spars)    ║ hollow: hose + cables    │ └┬─┬┘  above the table
     ┌─────┴─────────┐           ╚═══════════════════════   │  │ │ quill with spring
     │ J1: 51108 pair│                                       │  │ │ compliance
     │  + 6807,       │                                       │  └┬┘
     │  hollow bore   │                                          ▼  suction cup
     │ J1 pulley      │                                       ──●──── stone on the board
┌────┴───────────────┴──────┐
│ BASE: M1 + 2-stage belt,  │   ballast pocket, pump + valve, electronics bay
│ ≥ 2.5 kg incl. ballast    │
└───────────────────────────┘   ← table
     −200 mm        J1   +50 mm (front edge stays short of the board)
```

**Key choices in C1**
| Item | C1 proposal | Why |
|---|---|---|
| Kinematics | 2R SCARA (J1, J2) plus a **front Z head**, with a fixed arm plane at about 110 mm | User preference (D4); light, swappable head (D19) |
| Link structure | **2 aluminium tubes 16 × 1 mm per link** as spars, clamped in printed joint housings, with a printed snap-on cover | Light (51 g per 400 mm) and stiffer than PETG. See §2 |
| J1 drive | NEMA 17 in the base, **2-stage GT2, about 18:1** | Calculations in §7: motor torque need is small, and the ratio is chosen for resolution and backlash |
| J2 drive | NEMA 17 **on L1 behind J1** (counterweight), 2-stage GT2, about 12:1. The second belt runs along L1 between the spars | Keeps mass off the elbow and partly balances the arm |
| Joints | Preloaded **thrust-bearing pair plus radial bearing**, hollow | Uses the bearings on hand; hollow bores carry the hose and cables |
| Z head | 28BYJ-48 + printed rack and pinion, 100 mm stroke, spring-compliant quill, suction cup | Uses the parts on hand. Upgradeable module |
| Vacuum | Pump and valve **in the base**; the hose runs through J1 and J2 | Light tip. Venting about 1 m of 4 mm hose (about 13 ml) takes about 0.1–0.3 s, which is acceptable |
| Base | Printed shell in 2–3 parts, a ballast pocket (about 1.5–2 kg), side mounting points for the tray modules | Tipping (§7) |

### Alternative architectures (considered, not recommended)
| Concept | Description | Verdict |
|---|---|---|
| C2: Base Z | The whole arm slides on the 4 steel rods and LM10UU bearings, with a NEMA 17 and Tr8 screw at the base | Uses the parts on hand, but lifting a 600 mm arm (about 1.1 kg) needs a tall, stiff column, and the arm plane moves. Heavier and costlier on print time. Keep it as the fallback if the front-Z head disappoints |
| C3: J2 motor at the elbow | Short J2 belt | Adds about 300 g at 300 mm, so +20 % J1 gravity moment, more sag and more inertia. Rejected |
| C4: J2 motor in the base, coaxial drive through J1 | The lightest arm | Coaxial pulley stack through a hollow J1 is complex, and the elbow angle couples to J1 (compensate in software). Possible v2 upgrade |
| C5: Printed box links (2 segments each) | No tubes | About 2× the sag of Al spars plus PETG creep, and a split joint mid-link. Rejected for L1; possible for a short L2 cover |

---

## 2. Link structure — spar options

```
LINK CROSS-SECTION (view along the link)          LINK TOP VIEW (L1)

  ┌───────────────────────┐ ← printed cover          J1 housing           J2 housing
  │  ◯             ◯      │   (snap-on, 2 parts)     ┌──────┐            ┌──────┐
  │ tube        tube      │                          │  ◯───┼────────────┼───◯  │ ← tube 1
  │      ═══ belt ═══     │ ← belt between spars     │      │═══ belt ═══│      │
  └───────────────────────┘                          │  ◯───┼────────────┼───◯  │ ← tube 2
   spar spacing ≈ 40–50 mm                           └──────┘            └──────┘
                                                     tubes clamped (split clamp + M4)
                                                     ≥ 40 mm engagement per end
```

| Spar | Mass per 400 mm piece | Arm mass | J1 gravity moment | L1 sag (L2 + head load) |
|---|---|---|---|---|
| Steel rod Ø10 (on hand) | 247 g | 1.90 kg | 4.9 N·m | 0.33 mm |
| **Al tube 16 × 1 (order)** | **51 g** | **1.11 kg** | **2.6 N·m** | **0.17 mm** |
| Al tube 12 × 1 | 37 g | 1.06 kg | 2.4 N·m | 0.39 mm |
| Carbon tube 16 × 14 | 29 g | 1.03 kg | 2.35 N·m | 0.09 mm |

- **Recommendation: Al 16 × 1**. It is cheap, easy to cut, and stiff enough. Carbon is a later upgrade.
- Sag is mostly **repeatable** (it depends on the pose and can be calibrated). What matters is variation and play in
  the joints.
- The 10 mm steel rods, Tr8 screws and LM10UU bearings become **spares or ballast** in C1. The steel rods are about
  1 kg of ready-made ballast for the base. They stay available for the C2 fallback.
- Tubes 400 mm long fit a 300 mm centre-to-centre link with about 50 mm engagement at each end.

---

## 3. Joint stack (J1 shown; J2 is the same pattern, smaller)

```
SECTION THROUGH J1 (schematic)

        arm L1 hub (printed) ──┐  clamps the tubes and carries the J2 motor tail
                               │
   ┌───────────────────────────┴──┐
   │   thrust 51108 (upper)       │ ← axial preload via 4–6 bolts through the hub/pulley sandwich
 ══╪══════════════════════════════╪══ base top plate (printed, ribbed, ≥ 15 mm)
   │   thrust 51108 (lower)       │
   │   radial 6807 (35×47) seat   │ ← centres the hollow hub
   │   J1 driven pulley (≈96T)    │ ← keyed or tight-bolted to the hub (no clearance)
   └──────────┬───────────────────┘
              │ hollow bore ≈ 25 mm: vacuum hose + J2 motor cable + head cable
```

- The **moment load** (gravity about 2.6 N·m plus dynamics) is carried by the **preloaded thrust pair**: a 60 mm OD
  gives a good lever. The radial bearing only centres the hub.
- **Torque path:** pulley → hub → arm, with no clearance fits. Use tight bolts (tap-drill holes), printed keys, or a
  clamped spline (02_design_principles §1).
- **J2:** a 51107 pair plus a 6806 (30 × 42), with a hollow bore of about 20 mm. The J2 driven pulley sits on the L2
  hub.
- **Bearings used:** 2× 51108, 1–2× 6807, 2× 51107, 1–2× 6806, and 608s for the intermediate pulley shafts. All are
  on hand.

---

## 4. Drivetrain sketch (ratios are a proposal)

```
J1 (in base):  M1 20T ──belt──> 60T │ 16T ──belt──> 96T on the J1 hub      = 3 × 6 = 18 : 1
                                    └ intermediate shaft on 2× 608 (M8), slotted for tension

J2 (on L1):    M2 20T ──belt──> 60T │ 20T ──long belt along L1──> 80T on the J2 hub = 3 × 4 = 12 : 1
               (M2 behind J1)       └ intermediate on 2× 608, slotted for tension
```
- J1 at 18:1 gives 6.3 mdeg per microstep (1/16), about 63 µm at the 0.58 m tip.
- The J1 motor needs about 40–60 mN·m at about 200 rpm for the 3 s cycle target. A NEMA 17 (about 250 mN·m at that
  speed) has a large margin.
- Pulley diameters: a 96T GT2 pulley is about 61 mm and an 80T about 51 mm. Both are printable; aluminium output
  pulleys are an upgrade.
- **Tensioning:** slotted intermediate shafts plus an optional idler. The long J2 belt (about 2 × 370 mm) needs a
  solid tensioner; consider a 9 mm belt.
- Open question: is the user's belt GT2, and how wide (open question 10)?

---

## 5. Z head (v1, swappable module)

```
FRONT VIEW of the head                     interface to L2 (defined, D19)
                                           ┌─────────────────────────────┐
      ┌─────────┐ 28BYJ-48                 │ 2–4 bolts + locating spigot │
      │   (M)   │                          │ 1 stepper plug (4-wire)     │
      └──┬──────┘                          │ 1 endstop plug              │
     pinion ◎ ║ rack (printed, module 1)   │ hose push-fit (4 mm)        │
            ║ ║                            └─────────────────────────────┘
   guide ═══╬═╬═══ 2× Ø6 rods + LM6UU
            ║ ║    (to order) or a printed
            ║ ║    dovetail slide
      spring║ ║ ← quill compliance (≈ 5 mm), so the cup touches down softly
           ┌┴─┴┐
           │cup│ ← bellows cup (≈ Ø10–15), hose inside the quill
           └───┘
```
- Stroke 100 mm. A Z endstop at the top homes the head.
- **Speed (v1):** a Ø20 pinion at 15 rpm moves about 16 mm/s, so a 25 mm lift takes about 1.6 s, and the Z share of
  the cycle is about 6 s. That fits the v1 acceptance of 6–8 s (D19). Bipolar overdrive could roughly halve it.
- **Optional sensors:** a vacuum pressure sensor in the base line confirms that the stone is held. A slotted opto at
  the quill could detect touch-down.

---

## 6. Tray module (supply funnel + clip-on prisoner bin)

Two singulation concepts:

```
T1: PASSIVE CHUTE                              T2: INCLINED POCKET WHEEL (spare 28BYJ-48)

  pour in ─▶ ╲          ╱  hopper                pour in ─▶  ┌──── hopper ────┐
              ╲________╱                                       │  ○ ○ ○ (bulk) │
                   │ sloped channel, 1 stone wide             ╱ ◯  pocket disc  ╲ tilted ≈ 30–45°
                   │ height ≈ 1.3 × stone thickness          │ ◯    (28BYJ)    ◯│ pockets ≈ Ø24,
                   ▼                                          ╲ ◯             ◯ ╱ depth ≈ 1 stone
              [pick stop] ← robot picks here                     ╲──── ◯ ────╱ ← stone carried to
                                                                        ▲        the top, drops onto
                                                                     [pick ledge]  the pick ledge
```
| | T1 passive chute | T2 pocket wheel |
|---|---|---|
| Parts | None | 1 spare 28BYJ-48 + ULN2003 per tray (3 spares on hand) |
| Reliability | Shingling or jams likely with thin or biconvex stones. Must be tuned to one stone type | Robust singulation from a bulk pile, much like a coin or seed singulator. Tolerant of stone type |
| Height | Low pick point (about 30–40 mm) | The pick ledge is higher (about 70–100 mm at 30–45° tilt), so the arm plane or Z stroke may need about +30 mm |
| Usability | Good until it jams | Best: pour in and forget |

- **Recommendation: try T1 first** (cheap to print and test with the real stones), with **T2 as the robust option**.
  Decide after a print-and-test with the user's stones.
- **Prisoner bin:** a clip-on box on the human-facing side of each tray (dovetail slide or snap-hook), with a wide
  opening (≥ 60 × 60 mm) and a pour spout. Size it for about 180 stones (open question 18).
- **Module placement:** each module attaches to the base with a **printed connecting arm**, so its pick point sits at
  a fixed, known position relative to J1 and needs no calibration. The board itself stays free and is
  corner-calibrated.

---

## 7. Calculation summary (assumptions are explicit; refine once parts are measured)

| Quantity | Value | Assumptions |
|---|---|---|
| Arm mass (C1, Al 16 × 1) | ≈ 1.1 kg | Spars 4 × 51 g, printed parts about 0.22 kg, J2 hardware 0.24 kg, J2 motor 0.30 kg, head 0.15 kg |
| J1 inertia, arm extended | ≈ 0.13 kg·m² | J2 motor 70 mm behind J1 |
| J1 gravity moment, extended | ≈ 2.6 N·m | — |
| Cycle-motion budget | 2 legs × 350 mm in 0.9 s each | ≤ 3 s target (D19). Peak about 0.58 m/s and 1.9 m/s² |
| J1 joint torque (dynamic, +50 %) | ≈ 0.64 N·m | α ≈ 3.9 rad/s² at r = 0.5 m. This used I = 0.11 kg·m², below the 0.13 above; at 0.13 it is about 0.76 N·m, still a large margin |
| J1 motor torque at 18:1 | ≈ 40–45 mN·m at about 200 rpm | 85 % belt efficiency. NEMA 17 margin is large |
| L1 sag (Al 16 × 1) | ≈ 0.17 mm (L1 alone, simplified). **Full head sag ≈ 1.1 mm**: see analysis/results/joint_loads.md | Repeatable, vertical only |
| Base mass against tipping | **≥ 2.5 kg incl. ballast** | Base footprint −200…+50 mm around J1, SF 1.5, arm extended forward. ≈ 1–1.5 kg of ballast; the spare steel rods work |

Assumptions to verify: the NEMA 17 torque curve (unknown model), the real masses of the printed parts, and the belt
elasticity.

---

## 8. Review outcome (2026-11-24)
All of the items below were decided by engineering judgement (D20–D24).

### Original review items
1. **C1 overall** (front Z head, fixed arm plane, J2 motor on L1 behind J1).
2. **Order aluminium tubes 16 × 1 mm** (4 × 400 mm) for the spars. The on-hand steel rods become ballast or the
   fallback.
3. **Tray singulation:** test T1 first, with T2 (using the spare 28BYJ-48s) as the robust option.
4. Is it acceptable that the 10 mm rods, LM10UU bearings and Tr8 screws are **unused in C1** (kept for the C2
   fallback)?
