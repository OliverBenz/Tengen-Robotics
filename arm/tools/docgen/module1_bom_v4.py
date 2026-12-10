"""Module 1 v4.2 (J1 + drive deck, D56/D58) bill of materials: single source for the shopping CSV, the order list and the
print list.

Run:  python3 tools/docgen/module1_bom_v4.py     (after hardware/1_base/build_parts.py with export)
Reads: hardware/1_base/parts.json (printed parts with mass and print orientation, vendor bodies counted, screw lengths).
Writes:
  docs/guides/orders/module1_shopping.csv      flat list (sub-assembly, item, spec, qty, unit, total)
  docs/guides/orders/module1_order.md                  order list with spares (generated, do not edit by hand)
  docs/guides/orders/module1_print.md      printed parts and tools: orientation, supports, grams, hours
Every vendor body in the CAD must map to a row in VENDOR_MAP (the script stops on an unknown one), so a part added to the
CAD cannot silently miss the order list. Prices: estimates (2026 budget online shops), the same as docs/design/14_budget_bom.md.
"""
import csv
import json
import math
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ORDERS = os.path.join(ROOT, "docs", "guides", "orders")
sys.path.insert(0, os.path.join(ROOT, "hardware", "lib"))
import params as P  # noqa: E402

PRINT_G_PER_H = 22.0          # A1, PETG standard profile, rough (as module1_bom.py)

# CAD vendor body (name without the trailing _<n>) -> (sub-assembly, item, spec, unit EUR); None = drawn, not bought
VENDOR_MAP = [
    (r"V_6807_", ("A J1 joint", "Ball bearing", "6807-2RS (61807), 35 × 47 × 7", 4.00)),
    (r"V_Al_tube", ("A J1 joint", "Aluminium round tube", "Ø25 × 2 (or × 1.5), any alloy, cut 106.5 ± 0.5", 1.50)),
    (r"V_spring_tension", ("C Drive deck", "Compression spring", "music wire 1.0 × Ø8 × 25, ends closed and ground", 0.50)),
    (r"V_spring$", ("A J1 joint", "Compression spring", "wire 0.8, OD 7.0, free length 20", 0.30)),
    (r"V_sleeve_6x5", ("A J1 joint", "Compression sleeve", "brass tube 6 × 0.5, cut 4.85 (flange − 0.15) (from 1 m)", 0.05)),
    (r"V_screw_housing_M4", ("A J1 joint", "Button head screw, flanged", "ISO 7380-2 M4 × {housing} + DIN 125 M4", 0.12)),
    (r"V_screw_stopblock_M4", ("B Stops + home", "Button head screw", "ISO 7380 M4 × {stopblock} + DIN 125 M4", 0.10)),
    (r"V_pad_", ("B Stops + home", "Rubber stop pad", "Shore A 70, 15 mm sheet, cut 9 × 7.5 × 15", 0.30)),
    (r"V_padpin", ("B Stops + home", "Cylindrical pin", "Ø2 × 12, steel (pad core)", 0.10)),
    (r"V_home_switch_KW11", ("B Stops + home", "Roller-lever micro switch", "KW11 class, SPDT", 0.20)),
    (r"V_home_switch_lever", None),
    (r"V_screw_M3x8_anchor", ("B Stops + home", "Socket head screw", "ISO 4762 M3 × 8 (cable anchor)", 0.05)),
    (r"V_608_deck", ("C Drive deck", "Ball bearing", "608-2RS, 8 × 22 × 7", 0.30)),
    (r"V_shaft_8g6x60", ("C Drive deck", "Linear shaft", "Ø8 g6 hardened, seller-cut 60, chamfered", 2.00)),
    (r"V_washer8", ("C Drive deck", "Washer", "DIN 125 M8 (8.4 × 16 × 1.6)", 0.05)),
    (r"V_MGN9_rail", ("C Drive deck", "Linear rail", "MGN9, 150 mm, with 2 × MGN9H pre-mounted (one item)", 15.00)),
    (r"V_MGN9H_", None),                                                                   # comes with the rail
    (r"V_rod_M4", ("C Drive deck", "Threaded rod", "DIN 976 M4, cut 55 (all M4 rod pieces from one 1 m rod)", 0.20)),
    (r"V_nut_M4_knob", ("C Drive deck", "Hex nut", "ISO 4032 M4 (glued into the knob)", 0.03)),
    (r"V_nut_DIN562", ("C Drive deck", "Square nut", "DIN 562 M4, 7 × 2.2 (not DIN 557)", 0.05)),
    (r"V_washer9021", ("C Drive deck", "Washer, wide", "DIN 9021 M4 (Ø12)", 0.05)),
    (r"V_M1_NEMA17", ("C Drive deck", "Stepper motor", "NEMA 17, 38 mm (one of your three, D44)", 0.00)),
    (r"V_M1_connector", None),
    (r"V_M1_cable_envelope", None),                                                         # comes with the motor
    (r"V_M1_pulley_20T", ("C Drive deck", "GT2 pulley, aluminium", "20T, 5 mm bore, for 9/10 mm belt", 3.00)),
    (r"V_belt_stage1", ("C Drive deck", "Closed timing belt", "GT2, 240 mm, 9 or 10 mm wide", 4.00)),
    (r"V_belt_stage2", ("C Drive deck", "Closed timing belt", "GT2, 310 mm, 15 mm wide", 6.00)),
    (r"V_bundle", None),                                                                    # module 3 harness
]
SPARE_BY_RISK = [("6807", 1), ("music wire 1.0 × Ø8 × 25", 2)]   # spec text -> extra spares (review m1final K9)
SCREW_ROW = {"rail": "rail to plate", "car_cage": "cage carriage", "car_hanger": "hanger carriage", "motor": "motor to hanger",
             "foot": "foot to cage wall"}
# bought, but not a CAD body (consumables, inserts, ...): (sub-assembly, item, spec, qty, unit EUR)
EXTRA = [
    ("A J1 joint", "Socket head screw", "ISO 4762 M3 × 16 (spring cassette, temporary, reused for J2)", 3, 0.05),
    ("A J1 joint", "Square nut", "DIN 562 M3 (spring cassette, stay in the pusher)", 3, 0.05),
    ("C Drive deck", "Threaded rod", "DIN 976 M4, cut 80 (P29 weighing stand; same 1 m rod)", 1, 0.00),
    ("C Drive deck", "Hex nut", "ISO 4032 M4 (P29 weighing stand: top nut + hook nut)", 2, 0.03),
    ("C Drive deck", "Washer, wide", "DIN 9021 M4 (Ø12) (P29 weighing stand)", 1, 0.05),
    ("D Consumables", "2-part structural epoxy", "60 min pot life or slower (the only adhesive, D56)", 1, 6.00),
    ("D Consumables", "Isopropanol", "small bottle + lint-free cloth (degrease, wipe the seals)", 1, 3.00),
    ("D Consumables", "Paint pen", "any colour (witness mark nut / collar)", 1, 1.50),
    ("D Consumables", "Thread locker", "medium strength (blue), small bottle (20T set screw)", 1, 3.00),
    ("D Consumables", "Bearing grease", "small tube, lithium/PTFE", 1, 2.00),
    ("D Consumables", "Sandpaper", "400 grit, 1 sheet (the one sand-to-fit band)", 1, 1.00),
    ("D Consumables", "Packing tape", "a short piece (setting-cup release, j1cad2 H3)", 1, 0.00),
    ("E Base", "C-clamp / F-clamp", "opening ≥ 80 mm (D27/D44)", 2, 4.00),
    ("E Base", "Ballast", "≈ 1 kg steel offcuts or the spare Ø10 rods", 1, 0.00),
]


def vendor_rows(data):
    rows = []
    for key, n in sorted(data["vendor"].items()):
        if key.startswith("V_scr_"):
            continue
        hit = next((m for pat, m in VENDOR_MAP if re.match(pat, key)), "unknown")
        if hit == "unknown":
            raise SystemExit(f"module1_bom_v4: CAD body {key} has no VENDOR_MAP row (add it, or None if not bought)")
        if hit is not None:
            rows.append((hit[0], hit[1], hit[2].format(**data["screws_m4"]), n, hit[3]))   # M4 lengths from the CAD (K2)
    for grp, L_ in data["screws"].items():                                  # deck screws from the CAD (review j1cad G16)
        n = sum(v for k, v in data["vendor"].items() if k.startswith(f"V_scr_{grp}_"))
        rows.append(("C Drive deck", "Socket head screw", f"ISO 4762 M3 × {L_} ({SCREW_ROW.get(grp, grp)})", n, 0.05))
    for size, n in data["inserts"].items():                                 # every insert hole cut in the CAD
        rows.append(("F Inserts", "Heat-set insert", f"{size[:2]}, standard ({P.INSERT[size[:2]].L} long): {size[3:]}", n, 0.10))
    # screws the CAD does not draw, sized from its geometry like the deck screws (clamp + engagement, standard lengths)
    gm = data["geom"]
    STD = (6, 8, 10, 12, 16, 20, 25, 30, 35, 40)
    pick = lambda lo, hi: max(L_ for L_ in STD if lo <= L_ <= hi)
    eng = (3.0, gm["insert_L"] + 0.8)
    n_sh = data["inserts"].get("M4 shell", 0)
    L_sh = pick(gm["plate_t"] + 1.0 + eng[0], gm["plate_t"] + 1.0 + eng[1])     # DIN 9021 (1.0) on the plate top
    rows += [("E Base", "Socket head screw", f"ISO 4762 M4 × {L_sh} (plate to shell, into the shell inserts)", n_sh, 0.06),
             ("E Base", "Washer, wide", "DIN 9021 M4 (Ø12)", n_sh, 0.05),
             ("E Base", "Compression sleeve", f"brass tube 6 × 0.5, cut {gm['plate_t'] - 0.15:.2f} (plate − 0.15) (plate holes)", n_sh, 0.05)]
    nut = 5.0                                                                  # DIN 985 M4 nylock height
    L_lug = pick(gm["lug_wall"] + gm["shell_wall"] + 2 * 1.0 + nut, gm["lug_wall"] + gm["shell_wall"] + 2 * 1.0 + nut + 6)
    rows += [("E Base", "Socket head screw", f"ISO 4762 M4 × {L_lug} (clamp lugs through the shell wall)", gm["lug_screws"], 0.06),
             ("E Base", "Lock nut", "DIN 985 M4 (nylock)", gm["lug_screws"], 0.05),
             ("E Base", "Washer, wide", "DIN 9021 M4 (Ø12) (inside the shell)", gm["lug_screws"], 0.05),
             ("E Base", "Washer", "DIN 125 M4 (under the head: the lug ribs leave no room for a wide one)", gm["lug_screws"], 0.02),
             ("E Base", "Compression sleeve", f"brass tube 6 × 0.5, cut {gm['shell_wall'] - 0.15:.2f} (wall − 0.15) (shell wall)", gm["lug_screws"], 0.05)]
    n_sw = data["inserts"].get("M3 switch bracket", 0)
    L_sw = pick(gm["plate_t"] + eng[0], gm["plate_t"] + eng[1])
    rows += [("B Stops + home", "Socket head screw", f"ISO 4762 M3 × {L_sw} (switch bracket, through the plate)", n_sw, 0.05),
             ("B Stops + home", "Screw + nut", "M2 × 12 + M2 nut (micro switch)", 2, 0.05)]
    rows += EXTRA
    merged = {}
    for sa, item, spec, q, u in rows:                                        # same item + spec in one row
        k = (sa, item, spec)
        merged[k] = (merged[k][0] + q, u) if k in merged else (q, u)
    return sorted(((sa, it, sp, q, u) for (sa, it, sp), (q, u) in merged.items()), key=lambda r: (r[0], r[1], r[2]))


def main():
    data = json.load(open(os.path.join(ROOT, "hardware", "1_base", "parts.json")))
    vend = vendor_rows(data)
    with open(os.path.join(ROOT, "docs", "guides", "orders", "module1_shopping.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sub-assembly", "item", "spec", "qty", "unit_eur", "total_eur"])
        for sa, item, spec, q, u in vend:
            w.writerow([sa, item, spec, q, f"{u:.2f}", f"{q * u:.2f}"])
    with open(os.path.join(ROOT, "docs", "guides", "orders", "module1_order.md"), "w") as f:
        f.write("# Module 1 order list (v4.2, generated)\n\nGenerated by `tools/docgen/module1_bom_v4.py` from the J1 CAD "
                "(`hardware/1_base/parts.json`). Do not edit by hand. *Order* = need + spares (+2 for small parts under 0.50 € that get lost easily, +10 % "
                "otherwise, +1 6807 and +2 tensioner springs because a glue or spring mistake scraps them). `shopping_list.md` says what you already have.\n\n")
        f.write("| ☐ | Sub-assembly | Item | Spec | Need | Order |\n|---|---|---|---|---|---|\n")
        for sa, item, spec, q, u in vend:
            spare = 0 if u == 0 else 2 if u < 0.5 else int(q * 0.1)       # cheap small parts get lost; +10 % otherwise;
            # free items (rod offcuts, ballast) need no spares (m1final K17)
            spare += next((n_ for pat, n_ in SPARE_BY_RISK if pat in spec), 0)   # a glue or spring mistake scraps it (m1final K9)
            order = q + spare
            f.write(f"| ☐ | {sa} | {item} | {spec} | {q} | {order} |\n")
    tot_v = sum(q * u for _, _, _, q, u in vend)
    tot_g, tot_h = print_list(data["printed"], os.path.join(ORDERS, "module1_print.md"), "Module 1 print list", "hardware/1_base",
                              "module1_bom_v4.py", r"_\d$")
    print(f"module 1 v4.2: {len(data['printed'])} printed parts/tools {tot_g:.0f} g (~{tot_h:.0f} h), "
          f"{len(vend)} purchased rows {tot_v:.2f} EUR")


PRINT_NOTE = """Print settings for every part: PETG, 0.4 mm nozzle, textured PEI plate with glue stick, 0.2 mm layers,
at least 4 walls, 25–40 % gyroid infill. Print the fit coupon (`hardware/test_print/`) first. Never scale a part in the
slicer: the fits are in the CAD. Add supports only where this list names them (tree supports, only in the given height
band above the bed). If the slicer wants supports anywhere else, the part lies the wrong way. Turn off ironing and fuzzy
skin. Put the seam on a flat face, away from bores.
"""


def print_list(printed, path, title, cad_dir, script, copy_suffix):
    """Markdown print list: identical copies as one row "x n"; returns total grams and hours."""
    seen, rows, tot_g, tot_h = {}, [], 0.0, 0.0
    for p_ in printed:
        seen.setdefault(re.sub(copy_suffix, "", p_["name"]), []).append(p_)
    for base, ps in seen.items():
        p_, n = ps[0], len(ps)
        g = sum(q["grams"] for q in ps)
        h = g / PRINT_G_PER_H
        tot_g, tot_h = tot_g + g, tot_h + h
        sup = (f"tree, Z {p_['supports'][0]:.0f}–{p_['supports'][1]:.0f}" if isinstance(p_["supports"], (list, tuple)) and p_["supports"]
               else "tree" if p_["supports"] else "none")
        nm = base.replace("_", " ") + (f" × {n}" if n > 1 else "") + (" (tool)" if p_["tool"] else "")
        rows.append(f"| ☐ | {nm} | {p_['orient']} | {sup} | {max(g, 1):.0f} | {h:.1f} |")
    with open(path, "w") as f:
        f.write(f"# {title} (generated)\n\nGenerated by `tools/docgen/{script}` from the CAD (`{cad_dir}/parts.json`); the STL "
                f"files are in `{cad_dir}/stl/`. Do not edit by hand. Hours are a rough estimate at {PRINT_G_PER_H:.0f} g/h.\n\n"
                + PRINT_NOTE + "\n| ☐ | Part | Orientation | Supports | g | h |\n|---|---|---|---|---|---|\n" + "\n".join(rows)
                + f"\n| | **Total** | | | **{tot_g:.0f}** | **{tot_h:.0f}** |\n")
    return tot_g, tot_h

if __name__ == "__main__":
    main()
