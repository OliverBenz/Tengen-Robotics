"""Module 2 (L1 + J2 elbow + tail drive, CAD v1) bill of materials: single source for the shopping CSV, the order list and
the print list. Same pattern as module1_bom_v4.py.

Run:  python3 tools/docgen/module2_bom.py     (after hardware/2_elbow/build_parts.py with export)
Reads: hardware/2_elbow/parts.json (printed parts with mass and print orientation, vendor bodies, the hardware the CAD does
not draw with lengths picked from clamp + engagement, insert counts from the hole lists).
Writes:
  docs/guides/orders/module2_shopping.csv      flat list (sub-assembly, item, spec, qty, unit, total)
  docs/guides/orders/module2_order.md                  order list with spares (generated, do not edit by hand)
  docs/guides/orders/module2_print.md      printed parts and tools: orientation, supports, grams, hours
  tools/docgen/generated/m2_values.json    key numbers the elbow guide quotes
Every vendor body in the CAD must map to a row in VENDOR_MAP (the script stops on an unknown one). Prices: estimates
(2026 budget online shops), the same as docs/design/14_budget_bom.md; 0.00 = included in another module's purchase.
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GEN = os.path.join(ROOT, "tools", "docgen", "generated")
sys.path.insert(0, os.path.join(ROOT, "hardware", "lib"))
sys.path.insert(0, os.path.join(ROOT, "tools", "docgen"))
import params as P  # noqa: E402
from module1_bom_v4 import print_list  # noqa: E402

SP, TS = P.SPRING, P.TENS_SPRING
VENDOR_MAP = [
    (r"V_6807_", ("A J2 joint", "Ball bearing", "6807-2RS (61807), 35 × 47 × 7", 4.00)),
    (r"V_J2_tube", ("A J2 joint", "Aluminium round tube", "Ø25 × 2, any alloy (offcut of the J1 tube, D56)", 1.50)),
    (r"V_spring_J2", ("A J2 joint", "Compression spring", f"wire {SP.d}, OD {SP.De}, free length {SP.L0} (as J1)", 0.30)),
    (r"V_L1_spar", ("C Tail drive", "Aluminium round tube", "Ø20 × 1.5 (L1 spar, from 1 m; cut length in the manual)", 2.00)),
    (r"V_belt_900", ("A J2 joint", "Closed timing belt", "GT2, 900 mm, 10 mm wide (J2 stage 2)", 6.00)),
    (r"V_belt_202", ("C Tail drive", "Closed timing belt", "GT2, 202 mm, 6 mm wide (J2 stage 1)", 2.50)),
    (r"V_608_", ("C Tail drive", "Ball bearing", "608-2RS, 8 × 22 × 7", 0.30)),
    (r"V_shaft_8x40", ("C Tail drive", "Linear shaft", "Ø8 g6 hardened, seller-cut 40, chamfered", 1.50)),
    (r"V_MGN9_rail", ("C Tail drive", "Linear rail", "MGN9, 100 mm, with 1 × MGN9C pre-mounted (one item)", 10.00)),
    (r"V_MGN9C_", None),                                                                    # comes with the rail
    (r"V_NEMA17_M2", ("C Tail drive", "Stepper motor", "NEMA 17, 38 mm (one of your three, D44)", 0.00)),
    (r"V_20T_GT2", ("C Tail drive", "GT2 pulley", "20T, 5 mm bore, 6 mm belt (from your belt kit, D44)", 0.00)),
    (r"V_jack_screw_st1", ("C Tail drive", "Socket head screw", "ISO 4762 M3 × 45 (stage-1 jack screw)", 0.10)),
    (r"V_jack_screw_st2", ("C Tail drive", "Socket head screw", "ISO 4762 M4 × 40 (stage-2 jack screw)", 0.12)),
    (r"V_tension_spring", ("C Tail drive", "Compression spring", f"music wire {TS.d} × Ø{TS.De:.0f} × {TS.L0:.0f}, ends closed and ground", 0.50)),
    (r"V_washer9021_st1", ("C Tail drive", "Washer, wide", "DIN 9021 M3 (stage-1 jack screw spring seat)", 0.05)),
    (r"V_washer9021_st2", ("C Tail drive", "Washer, wide", "DIN 9021 M4 (stage-2 jack screw spring seat)", 0.05)),
    (r"V_stop_pad", ("B Stops + home", "Rubber stop pad", "Shore A 70, 3 mm sheet, cut to the post pad", 0.20)),
    (r"V_J2_home_switch_KW11", ("B Stops + home", "Roller-lever micro switch", "KW11 class, SPDT", 0.20)),
    (r"V_J2_home_switch_lever", None),
    (r"V_bundle", None),                                                                     # harness: module 3 / base
    (r"V_fixture_bar", ("E Tools", "Aluminium flat bar", "40 × 5, 0.5 m, cut to 350 (J2 gluing fixture)", 3.00)),
]
SPARE_BY_RISK = [("6807", 1), ("music wire", 1)]       # a glue or spring mistake scraps it (as module 1, m1final K9)
EXTRA = [
    ("D Cable path", "Cable tie", "2.5 mm wide, 100 mm (bundle ties at Q18, Q20, cap)", 4, 0.02),
    ("E Tools", "Rubber band", "household (pulls the J2 rings into the V-block)", 1, 0.00),
    ("E Tools", "Water bottle", "0.5 l, on a string from the tail wall (Step C balance)", 1, 0.00),
    ("E Tools", "Freezer bag", "small, with coins or rice, max. 10 cm tall (Step G balance)", 1, 0.00),
]


def rows_from(data):
    rows = []
    for key in sorted(data["vendor"]):
        hit = next((m for pat, m in VENDOR_MAP if re.match(pat, key)), "unknown")
        if hit == "unknown":
            raise SystemExit(f"module2_bom: CAD body {key} has no VENDOR_MAP row (add it, or None if not bought)")
        if hit is not None:
            rows.append((hit[0], hit[1], hit[2], data["vendor"][key], hit[3]))
    for sa, item, spec, n in data["hardware"]:
        rows.append((sa, item, spec, n, 0.05))
    for use, n in data["inserts"].items():
        rows.append(("F Inserts", "Heat-set insert", f"M3, standard ({P.INSERT['M3'].L} long): {use[3:]}", n, 0.10))
    rows += EXTRA
    merged = {}
    for sa, item, spec, q, u in rows:
        k = (sa, item, spec)
        merged[k] = (merged[k][0] + q, u) if k in merged else (q, u)
    return sorted(((sa, it, sp, q, u) for (sa, it, sp), (q, u) in merged.items()), key=lambda r: (r[0], r[1], r[2]))


def main():
    data = json.load(open(os.path.join(ROOT, "hardware", "2_elbow", "parts.json")))
    os.makedirs(GEN, exist_ok=True)
    vend = rows_from(data)
    with open(os.path.join(ROOT, "docs", "guides", "orders", "module2_shopping.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sub-assembly", "item", "spec", "qty", "unit_eur", "total_eur"])
        for sa, item, spec, q, u in vend:
            w.writerow([sa, item, spec, q, f"{u:.2f}", f"{q * u:.2f}"])
    with open(os.path.join(ROOT, "docs", "guides", "orders", "module2_order.md"), "w") as f:
        f.write("# Module 2 order list (L1 + J2, generated)\n\nGenerated by `tools/docgen/module2_bom.py` from the module-2 CAD "
                "(`hardware/2_elbow/parts.json`). Do not edit by hand. *Order* = need + spares (+2 for small parts under 0.50 €, "
                "+10 % otherwise, +1 6807 and +1 tensioner spring because a glue or spring mistake scraps them). "
                "`shopping_list.md` says what you already have; module 1 and module 2 rows of the same part add up.\n\n")
        f.write("| ☐ | Sub-assembly | Item | Spec | Need | Order |\n|---|---|---|---|---|---|\n")
        for sa, item, spec, q, u in vend:
            spare = 0 if u == 0 else 2 if u < 0.5 else int(q * 0.1)
            spare += next((n_ for pat, n_ in SPARE_BY_RISK if pat in spec), 0)
            f.write(f"| ☐ | {sa} | {item} | {spec} | {q} | {q + spare} |\n")
    tot_g, tot_h = print_list(data["printed"], os.path.join(ROOT, "docs", "guides", "orders", "module2_print.md"),
                              "Module 2 print list", "hardware/2_elbow", "module2_bom.py", r"_(\d|lo|hi)$")
    tot_v = sum(q * u for _, _, _, q, u in vend)
    vals = {}
    for sc in ("j2_v4", "l1drive_v1"):
        for k, v in json.load(open(os.path.join(ROOT, "analysis", "results", f"{sc}.json")))["values"].items():
            vals[f"{sc}.{k}"] = v["value"]
    gm, hl = data["geom"], data["geom"]["hw_lengths"]
    mac = dict(MiiPrintG=f"{tot_g:.0f}", MiiPrintH=f"{tot_h:.0f}", MiiVendorEur=f"{tot_v:.0f}",
               MiiParts=str(len(data["printed"])), MiiInserts=str(sum(data["inserts"].values())),
               MiiSpar=f"{vals['l1drive_v1.l1_spar_L']:.1f}", MiiTube=f"{vals['j2_v4.tube_length']:.1f}",
               MiiSpringG=f"{vals['j2_v4.spring_accept_g']:.0f}", MiiFillA=f"{vals['j2_v4.j2_fill_st1_g']:.0f}",
               MiiFillB=f"{vals['j2_v4.j2_fill_st2_g']:.0f}", MiiCwLo=f"{gm['cw_bag_g'][0]:.0f}", MiiCwHi=f"{gm['cw_bag_g'][1]:.0f}", MiiBagH=f"{gm['bag_h'] / 10:.0f}",
               MiiFxOver=f"{gm['fx_over'] / 10:.0f}",
               MiiFxLo=f"{gm['fx_bottle_g'][0]:.0f}", MiiFxHi=f"{gm['fx_bottle_g'][1]:.0f}",
               MiiJackA=f"{vals['l1drive_v1.jack_st1_L']:.0f}", MiiJackB=f"{vals['l1drive_v1.jack_st2_L']:.0f}")
    for k_, use in (("Cap", "cap to rotor inserts"), ("Car", "sled to the L1 carriage"), ("Bridge", "bridge to the sled legs"),
                    ("Motor", "motor to the upper bracket"), ("Leg", "upper bracket legs"), ("Rail", "L1 rail into Q01"),
                    ("Post", "stop posts into Q02"), ("Sw", "switch bracket into Q02"), ("Duct", "duct wings into Q02"),
                    ("Tie", "J2 lower tie into Q02")):
        mac[f"MiiScr{k_}"] = str(hl[use])
    with open(os.path.join(GEN, "m2_values.json"), "w") as f:
        json.dump(mac, f, indent=1)
        f.write("\n")
    print(f"module 2: {len(data['printed'])} printed parts/tools {tot_g:.0f} g (~{tot_h:.0f} h), "
          f"{len(vend)} purchased rows {tot_v:.2f} EUR")


if __name__ == "__main__":
    main()
