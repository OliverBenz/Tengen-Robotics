#!/usr/bin/env python3
"""One order list for the whole robot: docs/guides/orders/shopping_list.md (generated, do not edit by hand).

Reads the generated module BOMs (module1_shopping.csv, module2_shopping.csv), maps every row onto a shop line (LINES),
adds the items no module BOM carries yet (coupon, electronics, screw and insert kits), and
writes one table per section with a copy-paste search term (German shops first, English for AliExpress) and search links.
An unmapped BOM row stops the script (no silent omissions, lesson F8). Re-run after any BOM change:
    python3 tools/docgen/order_list.py
"""
import csv, math, os, re, sys, urllib.parse
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOMS = [("M1", "docs/guides/orders/module1_shopping.csv"), ("M2", "docs/guides/orders/module2_shopping.csv"), ("M3/M4", "docs/guides/orders/module4_shopping.csv")]
OUT = "docs/guides/orders/shopping_list.md"

# ------------------------------------------------------------------ shop lines
# key: (section, what, de search, en search, check on the product page, pack rule, est. € for the buy qty)
#   section: buy / kit (from the screw or insert kit) / home (household)
#   pack rule: function need -> buy text (spares included)
def n_plus(k):
    return lambda n: f"{n + k} pcs"
def fixed(txt):
    return lambda n: txt
L = {}
def line(key, section, what, de, en, check, pack, eur):
    L[key] = dict(section=section, what=what, de=de, en=en, check=check, pack=pack, eur=eur)

line("tube25", "buy", "Aluminium round tube **Ø25 × 2** (× 1.5 also fine), any alloy", "Alu Rundrohr 25 x 2 mm 1 m", "aluminium round tube 25mm x 2mm",
     "outside Ø 24.6–25.4; 1 m, or ≥ 3 pieces of 120 mm. Cuts: 106.5 (J1), 65.5 (J2), offcut for the coupon", fixed("1 m"), 6)
line("tube20", "buy", "Aluminium round tube **Ø20 × 1.5**", "Alu Rundrohr 20 x 1,5 mm 1 m", "aluminium round tube 20mm x 1.5mm",
     "wall 1.5 (not 1.0: too soft, m2pre L15); 1 m gives both L1 spars", fixed("1 m"), 5)
line("tube16", "buy", "Aluminium round tube **Ø16 × 1**", "Alu Rundrohr 16 x 1 mm 1 m", "aluminium round tube 16mm x 1mm",
     "the L2 spars (module 3) and an offcut for the coupon S1/S2", fixed("1 m"), 5)
line("flatbar", "buy", "Aluminium flat bar **40 × 5**", "Alu Flachstange 40 x 5 mm 500 mm", "aluminium flat bar 40x5mm",
     "0.5 m (cut to 350). In the shop, lay it on a flat surface: it must not rock", fixed("0.5 m"), 3)
line("brass6", "buy", "Brass tube **Ø6 × 0.5** (ID 5)", "Messingrohr 6 x 0,5 mm", "brass tube 6mm OD 0.5mm wall",
     "outside 6.0, wall 0.5; 1 m (or 2 × 500 mm). Cut into the metal sleeves under bolted joints", fixed("1 m"), 4)
line("sp07", "buy", "Compression spring **wire 0.8, outside Ø7.0, length 20**", "Druckfeder 0,8 x 7 x 20 mm", "compression spring 0.8 x 7 x 20mm",
     "wire 0.8, **outside** Ø 7.0 (not inside), free length 20; spring steel preferred, stainless OK. Sets of 10 or 20",
     lambda n: f"{n + 2} pcs (→ a 20-pack)", 6)
line("sp10", "buy", "Compression spring **music wire 1.0, outside Ø8, length 25, ends ground**", "Druckfeder 1,0 x 8 x 25 mm Federstahl geschliffen",
     "compression spring 1.0 x 8 x 25mm music wire ground ends",
     "**spring steel / music wire (Federstahldraht DIN EN 10270-1), not stainless**; ends closed and ground (flat)", n_plus(1), 4)
line("belt240", "buy", "GT2 **closed** belt **240 mm, 9 or 10 mm wide**", "GT2 Zahnriemen geschlossen 240 mm 10 mm", "GT2 closed loop belt 240mm 10mm",
     "GT2 = 2 mm pitch; closed loop (endless), 120 teeth; 9 **or** 10 mm wide", fixed("1 pc"), 4)
line("belt310", "buy", "GT2 **closed** belt **310 mm, 15 mm wide**", "GT2 Zahnriemen geschlossen 310 mm 15 mm", "GT2 closed loop belt 310mm 15mm",
     "2 mm pitch, closed, 155 teeth, **15 mm** wide", fixed("1 pc"), 6)
line("belt202", "buy", "GT2 **closed** belt **202 mm, 6 mm wide**", "GT2 Zahnriemen geschlossen 202 mm 6 mm", "GT2 closed loop belt 202mm 6mm",
     "2 mm pitch, closed, 101 teeth, 6 mm wide. Often sold in packs of 2–5", fixed("1 pc"), 3)
line("belt900", "buy", "GT2 **closed** belt **900 mm, 10 mm wide**", "GT2 Zahnriemen geschlossen 900 mm 10 mm", "GT2 closed loop belt 900mm 10mm",
     "2 mm pitch, closed, 450 teeth, **10 mm** wide (9 mm also fits)", fixed("1 pc"), 8)
line("pul20w", "buy", "GT2 pulley **20 teeth, 5 mm bore, for 10 mm belt**", "GT2 Riemenscheibe 20 Zähne 5 mm Bohrung 10 mm Riemen",
     "GT2 pulley 20 teeth 5mm bore 10mm width", "bore **5 mm**, belt width **10 mm** (the GT2 kit pulleys are for 6 mm), with set screws", fixed("1 pc"), 3)
line("gt2kit", "buy", "**GT2 kit:** 5 m open belt 6 mm + 20T pulleys and 20T idlers, 5 mm bore", "GT2 Zahnriemen Set 5m Riemenscheibe 20 Zähne Umlenkrolle",
     "GT2 belt kit 5m 20T pulley idler 5mm bore", "6 mm belt; pulleys **and** toothless or toothed idlers, both with a **5 mm** bore", fixed("1 kit"), 12)
line("mgn9_150", "buy", "Linear rail **MGN9, 150 mm, with 2 × MGN9H carriages** on the rail", "MGN9 Linearführung 150 mm 2 MGN9H Wagen",
     "MGN9 linear rail 150mm 2 MGN9H", "rail **9 mm** (MGN9, not MGN7/12), length 150, **H** = long carriage, **2 carriages on one rail** (seller option)", fixed("1 set"), 15)
line("mgn9_100", "buy", "Linear rail **MGN9, 100 mm, with 1 × MGN9C carriage**", "MGN9C Linearführung 100 mm", "MGN9C linear rail 100mm",
     "rail 9 mm, 100 mm, **C** = short carriage. Never slide a carriage off its rail", fixed("2 sets"), 20)
line("shaft8", "buy", "Linear shaft **Ø8 g6, hardened, cut to 60 mm and 40 mm**", "Präzisionswelle 8 mm gehärtet Zuschnitt", "8mm linear shaft hardened cut to length",
     "Ø8, hardened (\"gehärtet, geschliffen\"), tolerance **g6** or h6; seller cuts 60 + 40, ends chamfered. A 100 mm piece and a hacksaw also work",
     fixed("60 mm + 40 mm"), 4)
line("rod_m4", "buy", "Threaded rod **M4**, steel, 1 m", "Gewindestange M4 1 m DIN 976", "M4 threaded rod 1m", "M4, galvanised steel", fixed("1 pc"), 2)
line("sqnut", "buy", "Square nuts **DIN 562** (thin) M3 and M4", "Vierkantmutter DIN 562 M3 / M4", "square nut DIN 562 M3 / M4",
     "**DIN 562** = thin (M3: 5.5 × 1.8; M4: 7 × 2.2), **not DIN 557** (thick)", None, 2)
line("w9021", "buy", "Wide washers **DIN 9021** M3 and M4", "Karosseriescheibe DIN 9021 M3 / M4", "fender washer DIN 9021 M3 / M4",
     "M3: Ø9 outside; M4: Ø12 outside", None, 2)
line("w125m8", "buy", "Washers **DIN 125 M8** (8.4 × 16 × 1.6)", "Unterlegscheibe DIN 125 M8", "M8 flat washer DIN 125", "screw kits usually stop at M5", None, 1)
line("nyl_m4", "buy", "Lock nuts **DIN 985 M4** (nylon insert)", "Sicherungsmutter DIN 985 M4", "M4 nylock nut DIN 985", "", None, 1)
line("m8bolt", "buy", "Hex bolt **M8 × 40** + 2 nuts (coupon sanding mandrel)", "Sechskantschraube M8 x 40 mit Mutter", "M8 x 40 hex bolt with nuts",
     "any M8 bolt 30–60 mm long; screw kits usually stop at M5", fixed("1 bolt + 2 nuts"), 1)
line("flange_m4x12", "buy", "Flanged button head **ISO 7380-2 M4 × 12**", "Linsenkopfschraube mit Flansch ISO 7380-2 M4 x 12", "M4 x 12 flanged button head ISO 7380-2",
     "**with flange** (the J1 housing; plain button heads are in the screw kit)", None, 2)
line("long_m3_45", "buy", "Socket head screw **M3 × 45** (jack screw)", "Zylinderschraube ISO 4762 M3 x 45", "M3 x 45 socket head screw", "full thread preferred", None, 1)
line("long_m4_40", "buy", "Socket head screw **M4 × 40** (jack screw)", "Zylinderschraube ISO 4762 M4 x 40", "M4 x 40 socket head screw", "full thread preferred", None, 1)
line("m3x5", "buy", "Screws **M3 × 5** (carriage screws: 6 is too long)", "Zylinderschraube ISO 4762 M3 x 5", "M3 x 5 socket head screw",
     "**5 mm**: a longer screw hits the rail under the carriage. Skip if the screw kit has M3 × 5", None, 2)
line("m3x6", "buy", "Screws **M3 × 6** (motor screws)", "Zylinderschraube ISO 4762 M3 x 6", "M3 x 6 socket head screw",
     "kits often lack this short size; button head is fine", None, 2)
line("pin2", "buy", "Cylindrical pins **Ø2 × 12** (steel)", "Zylinderstift 2 x 12 mm", "2 x 12mm dowel pin", "Ø2, 12 long (cores of the J1 stop pads)", n_plus(2), 1)
line("rub15", "buy", "Rubber sheet **15 mm thick, Shore A 70** (NBR/EPDM)", "Gummiplatte 15 mm NBR 70 Shore", "rubber sheet 15mm 70 shore",
     "**15 mm** thick, hardness 60–70 Shore A (medium-hard rubber); a 50 × 50 mm piece is enough", fixed("≥ 40 × 40 mm"), 3)
line("rub3", "buy", "Rubber sheet **3 mm thick, Shore A 70**", "Gummiplatte 3 mm NBR 70 Shore", "rubber sheet 3mm 70 shore", "3 mm, 60–70 Shore A", fixed("≥ 50 × 50 mm"), 2)
line("epoxy", "buy", "**2-part paste epoxy, working time ≥ 60 min**", "2K Epoxidkleber endfest 90 min", "slow cure epoxy paste 90 minutes",
     "\"Verarbeitungszeit\" **≥ 60 min** (e.g. UHU plus endfest 90 min). **Not** a 5-min / Minutenkleber", fixed("1 pack"), 8)
line("grease", "buy", "Bearing grease (lithium or PTFE), small tube", "Kugellagerfett Lithium Tube", "bearing grease lithium small tube", "", fixed("1"), 3)
line("ipa", "buy", "Isopropanol + lint-free cloth", "Isopropanol 99 %", "isopropyl alcohol 99%", "", fixed("1 bottle"), 4)
line("paint", "buy", "Paint marker, any colour", "Lackmalstift", "paint marker pen", "", fixed("1"), 2)
line("sand", "buy", "Sandpaper **240 and 400 grit**", "Schleifpapier Körnung 240 400 Set", "sandpaper 240 400 grit",
     "240 (coupon mandrel, J2 bore), 400 (the J1 band); one sheet each", fixed("1 sheet each"), 2)
line("loctite", "buy", "Thread locker, medium (blue)", "Schraubensicherung mittelfest blau", "threadlocker medium strength blue", "", fixed("1"), 4)
line("clamp", "buy", "**F-clamps**, opening ≥ 80 mm", "Schraubzwinge 150 x 50", "F clamp 150mm",
     "clamping range **≥ 80 mm** (desk 51 mm + base foot 8 mm + pads), throat ≥ 40 mm", fixed("2 pcs"), 8)
line("ctie", "buy", "Cable ties **2.5 × 100 mm**", "Kabelbinder 2,5 x 100 mm", "cable ties 2.5 x 100mm", "", fixed("1 bag"), 1)
line("mgn7", "buy", "Linear rail **MGN7, 150 mm, with 1 × MGN7H carriage**", "MGN7H Linearführung 150 mm", "MGN7H linear rail 150mm",
     "rail **7 mm** (MGN7), 150 mm, **H** = long carriage", fixed("1 set"), 10)
line("pancake", "buy", "Stepper **NEMA 17 pancake** (body 20–25 mm)", "NEMA 17 Schrittmotor 23 mm flach", "NEMA 17 pancake stepper 23mm",
     "body 20–25 mm long, 5 mm shaft, ≥ 1 A; 4-wire", fixed("1 pc"), 9)
line("plunger", "buy", "**Spring plunger for vacuum cups M10×1**, M5 female both ends, 10 mm stroke", "Federstößel Vakuumsauger M10x1 M5 10 mm Hub",
     "vacuum suction cup spring buffer M10 M5 10mm stroke", "thread **M10×1**, M5 **female** at both ends, stroke 10 mm; with 2 **thin** nuts (4–5 mm high)", fixed("1 pc"), 6)
line("pc6m5", "buy", "Push-in fitting **PC6-M5**, straight", "Steckverschraubung gerade 6 mm M5", "PC6-M5 push in fitting",
     "6 mm tube, M5 male thread; packs of 5–10 are cheapest", fixed("1 pack"), 3)
line("cup10", "buy", "**Bellows suction cup Ø10**, M5 male thread", "Faltenbalgsauger 10 mm M5", "bellows suction cup 10mm M5 male",
     "Ø10, **bellows** (1.5 folds), M5 male; buy 2–3 (spares)", fixed("3 pcs"), 4)
line("opto", "buy", "**Slotted opto module LM393** (5 mm slot)", "Gabellichtschranke LM393 Modul", "LM393 slotted optocoupler module",
     "5 mm slot, board with 1 mounting hole; right-angle pins if offered (else bend them); packs of 3–5", fixed("1 pack"), 3)
line("b6807", "buy", "Ball bearing **6807-2RS** (61807), 35 × 47 × 7", "Kugellager 6807 2RS", "6807-2RS bearing 35x47x7",
     "35 × 47 × 7, sealed (2RS); a glue mistake scraps one, so the count includes a spare", n_plus(1), 18)
line("b608", "buy", "Ball bearing **608** (8 × 22 × 7)", "Kugellager 608 2RS 10 Stück", "608 2RS bearing 10 pcs",
     "608-2RS or 608ZZ; a 10-pack is cheapest", fixed("1 × 10-pack"), 5)
line("nema", "buy", "Stepper **NEMA 17, 38–48 mm, ≈ 0.4 N·m**", "NEMA 17 Schrittmotor 42Ncm 1,5A", "NEMA 17 stepper 42Ncm 1.5A",
     "≈ 0.4 N·m holding torque, 1.5 A, 5 mm shaft; 4-wire", n_plus(0), 20)
line("kw11", "buy", "Roller-lever micro switch **KW11**", "Mikroschalter KW11 Rollenhebel", "KW11 roller lever micro switch",
     "KW11 size (20 × 10 mm body), roller lever; packs of 5–10", fixed("1 pack"), 3)
line("ballast", "home", "Ballast ≈ 1 kg", "", "", "", None, 0)
line("screws", "kit", "Screws, nuts, washers from an M2–M5 screw kit", "", "", "", None, 0)
line("inserts", "kit", "Heat-set inserts from an M2–M5 insert kit", "", "", "", None, 0)
line("home", "home", "Household", "", "", "", None, 0)

# ------------------------------------------------------------------ BOM row -> line (first match wins)
RULES = [
    ("tube25", r"round tube.*Ø25"), ("tube16", r"round tube.*Ø16"), ("mgn7", r"MGN7,"), ("pancake", r"pancake"), ("gt2kit", r"GT2 idler"), ("gt2kit", r"open belt"), ("plunger", r"Spring plunger"), ("pc6m5", r"PC6-M5"), ("cup10", r"suction cup"), ("opto", r"opto module"), ("tube20", r"round tube.*Ø20"), ("flatbar", r"flat bar"),
    ("brass6", r"Compression sleeve"), ("sp07", r"Compression spring.*wire 0\.8"), ("sp10", r"Compression spring.*1\.0 × Ø8"),
    ("belt240", r"belt.*240 mm"), ("belt310", r"belt.*310 mm"), ("belt202", r"belt.*202 mm"), ("belt900", r"belt.*900 mm"),
    ("pul20w", r"pulley.*9/10 mm"), ("gt2kit", r"pulley.*6 mm belt"),
    ("mgn9_150", r"MGN9, 150"), ("mgn9_100", r"MGN9, 100"), ("shaft8", r"Linear shaft"), ("rod_m4", r"Threaded rod"),
    ("sqnut", r"Square nut"), ("w9021", r"DIN 9021"), ("w125m8", r"DIN 125 M8"), ("screws", r"DIN 125 M4"), ("nyl_m4", r"DIN 985"),
    ("flange_m4x12", r"ISO 7380-2 M4 × 12"), ("long_m3_45", r"M3 × 45"), ("long_m4_40", r"M4 × 40"), ("m3x5", r"ISO 4762 M3 × 5\b"), ("m3x6", r"ISO 4762 M3 × 6\b"),
    ("pin2", r"Cylindrical pin"), ("rub15", r"15 mm sheet"), ("rub3", r"3 mm sheet"),
    ("epoxy", r"^2-part structural epoxy"), ("grease", r"^Bearing grease"), ("ipa", r"Isopropanol"), ("paint", r"Paint pen"), ("sand", r"Sandpaper"),
    ("loctite", r"Thread locker"), ("clamp", r"^C-clamp"), ("ctie", r"Cable tie"),
    ("b6807", r"6807"), ("b608", r"608-2RS"), ("nema", r"Stepper motor"), ("kw11", r"^Roller-lever micro switch"), ("ballast", r"Ballast"),
    ("inserts", r"Heat-set insert"),
    ("screws", r"(Socket head|Button head|Self-tapping) screw|Screw \+ nut|Hex nut"),
    ("home", r"Packing tape|Rubber band|Water bottle|Freezer bag"),
]

# items no module BOM carries yet: (line key, qty, where)
EXTRA = [("tube16", 1, "coupon S1/S2 offcut, L2 spars (M3)"), ("sand", 1, "coupon"), ("m8bolt", 1, "coupon mandrel")]

# electronics for the first powered test (release plan step 6: bench bring-up on module 1). Same columns.
ELEC = [
    ("Raspberry Pi **Pico 2** (RP2350), with headers", "Raspberry Pi Pico 2 RP2350 mit Header", "Raspberry Pi Pico 2 RP2350 with headers",
     "**Pico 2** (RP2350), not the old Pico (RP2040)", "1", 6),
    ("Stepper driver **TMC2209** module (StepStick format)", "TMC2209 Schrittmotortreiber", "TMC2209 stepper driver module",
     "TMC2209 (UART), StepStick pinout; J1, J2 and Z", "3", 15),
    ("**Mini diaphragm vacuum pump 12 V**", "Mini Vakuumpumpe 12V Membran", "12V mini diaphragm vacuum pump", "12 V, ≤ 0.6 A, vacuum (suction) side with a hose nipple", "1", 6),
    ("**Solenoid valve 5 V, normally closed, 2-way**", "Magnetventil 5V NC Mini", "5V normally closed mini solenoid valve air", "5–6 V, NC, 2/2-way, for air, small hose nipples", "1", 5),
    ("**PU hose 4 × 6 mm**, 5 m + T connectors", "PU Schlauch 4x6 mm 5m", "PU tube 4mm ID 6mm OD 5m", "inside 4, outside 6, polyurethane (PVC kinks); a few 6 mm T pieces", "1 set", 6),
    ("Power supply **24 V, 4–5 A**, barrel plug 5.5 × 2.1", "Netzteil 24V 5A 5,5 x 2,1", "24V 5A power supply 5.5x2.1",
     "**24 V** (not 12), ≥ 4 A, CE mark; plus a matching panel DC jack", "1 + jack", 14),
    ("Buck converter **LM2596 with voltage display**, adjustable, input up to 40 V", "LM2596 Step Down Modul mit Anzeige", "LM2596 buck converter with voltmeter display",
     "**with the little voltage display** (you set 12.0 V and 5.0 V without a multimeter); not MP1584", "2", 6),
    ("Electrolytic capacitor **1000 µF / 35 V**, low ESR", "Elko 1000uF 35V low ESR", "1000uF 35V low ESR capacitor", "**35 V or more**", "3", 2),
    ("Blade fuse **5 A** + inline holder", "Flachsicherung 5A Halter", "5A blade fuse inline holder", "", "1 + holder", 2),
    ("Silicone wire **24, 26, 28 AWG**, 4 colours each", "Silikonkabel 24 AWG 26 AWG 28 AWG Set", "silicone wire 24 26 28 AWG kit",
     "silicone insulation, fine strands; 24 AWG 1.5 m × 4, 26 AWG 2 m × 4, 28 AWG 2 m × 4", "1 set each", 8),
    ("Vacuum pressure sensor module **XGZP6847A**, negative range (−100…0 kPa)", "XGZP6847A Drucksensor Modul -100kPa", "XGZP6847A vacuum sensor module -100kPa",
     "**negative** range (vacuum), 5 V, analog out; module with a hose nipple", "1", 6),
    ("**MOSFET switch module** (e.g. AOD4184 / IRF520-type with logic-level gate), 2 pack", "MOSFET Modul AOD4184", "AOD4184 MOSFET module",
     "logic-level (switches from 3.3 V), ≥ 3 A, 24 V; pump and vent valve", "2", 3),
    ("Perfboard **5 × 7 cm** + female pin headers 2.54 mm", "Lochrasterplatine 5x7 Buchsenleiste 2,54", "perfboard 5x7cm female header 2.54",
     "the Pico 2 and the three TMC2209 plug into the headers (no soldering onto the modules)", "1 + headers", 4),
    ("**JST-XH** connector kit 2/3/4-pin with crimps", "JST XH Stecker Set 2 3 4 polig Crimp", "JST XH connector kit 2 3 4 pin", "XH (2.54 mm), with crimp contacts", "1 kit", 6),
]


# later modules (do not buy yet): kept here so they are not lost
LATER = ["Stone trays and prisoner bins (module 6): not designed yet",
         "Only if tests ask for it: 2 × AS5600 encoder boards + magnets; 74HC595 for tray wheels"]


def links(de, en):
    a = "https://www.amazon.de/s?k=" + urllib.parse.quote_plus(de)
    e = "https://www.ebay.de/sch/i.html?_nkw=" + urllib.parse.quote_plus(de)
    x = "https://www.aliexpress.com/w/wholesale-" + urllib.parse.quote(en.replace(" ", "-")) + ".html"
    return f"[Amazon]({a}) · [eBay]({e}) · [Ali]({x})"


def main():
    need = defaultdict(lambda: defaultdict(int))      # line -> module -> qty
    detail = defaultdict(list)                         # line -> [(spec, qty, module)]
    bad = []
    for mod, path in BOMS:
        with open(os.path.join(ROOT, path), newline="") as f:
            for r in csv.DictReader(f):
                txt = f"{r['item']} | {r['spec']}"
                key = next((k for k, rx in RULES if re.search(rx, txt)), None)
                if key is None:
                    bad.append(f"{mod}: {txt}")
                    continue
                q = int(r["qty"])
                need[key][mod] += q
                detail[key].append((r["item"], r["spec"], q, mod))
    if bad:
        sys.exit("order_list.py: unmapped BOM rows (add a RULE + LINE):\n  " + "\n  ".join(bad))
    for k, q, where in EXTRA:
        need[k]["coupon/M3" if "M3" in where else "coupon"] += q

    def qty_text(k):
        return " + ".join(f"{m} {q}" for m, q in need[k].items())

    def size_split(k):
        """Pack text for lines that sum several sizes (nuts, washers, screws): count per size, + 2 spares each."""
        per = defaultdict(int)
        for item, spec, q, mod in detail[k]:
            m = re.search(r"(M\d+(?: × \d+)?)", spec)
            lab = m.group(1) if m else spec
            if item == "Hex nut":
                lab += " nut"
            elif item == "Self-tapping screw":
                lab += " self-tapping"
            elif item == "Screw + nut":
                lab += " + nut"
            per[lab] += q
        return ", ".join(f"{s} × {n + 2}" for s, n in sorted(per.items())), per

    out = ["# Order list (generated: `tools/docgen/order_list.py`, do not edit by hand)", "",
           "Everything to buy for **the whole robot**: the fit coupon (the small test print you make first) and modules 1–5 "
           "(base, arm, head, electronics). "
           "Quantities include spares. "
           "Per-module detail: `docs/guides/orders/module1_order.md`, `module2_order.md`.", "",
           "**How to use it:** copy the *Search for* text into the shop's search box, or click a link. Before you buy, read "
           "**Check**: it names the one detail that is easy to get wrong. Tick ☐ → ☑ once ordered. Prices are rough "
           "estimates.", ""]
    tot = 0.0
    out += ["## 1. Buy now: mechanics (modules 1–4, coupon)", "",
            "| ☐ | What | Buy | Search for (copy) | Links | Check before you buy | ≈ € |", "|---|---|---|---|---|---|---|"]
    order = [k for k in L if L[k]["section"] == "buy" and need[k]]
    for k in order:
        d = L[k]
        if d["pack"] is None:
            buy, _ = size_split(k)
        else:
            buy = d["pack"](sum(need[k].values()))
        tot += d["eur"]
        out.append(f"| ☐ | {d['what']} <br><sub>needed: {qty_text(k)}</sub> | {buy} | `{d['de']}` | {links(d['de'], d['en'])} | "
                   f"{d['check']} | {d['eur']} |")
    out += ["", f"Mechanics ≈ **{tot:.0f} €**.", ""]
    te = 0.0
    out += ["## 2. Buy now: electronics (whole robot)", "",
            "| ☐ | What | Buy | Search for (copy) | Links | Check before you buy | ≈ € |", "|---|---|---|---|---|---|---|"]
    for what, de, en, check, buy, eur in ELEC:
        te += eur
        out.append(f"| ☐ | {what} | {buy} | `{de}` | {links(de, en)} | {check} | {eur} |")
    out += ["", f"Electronics ≈ **{te:.0f} €**.", ""]

    out += ["## 3. Screw and insert kits", "",
            "Buy an **M2–M5 button-head screw kit** with nuts and washers (≈ 15 €, `Linsenkopfschrauben Set M2 M3 M4 M5`) and an "
            "**M2–M5 brass heat-set insert kit** (≈ 12 €, `Gewindeeinsatz Messing Set M2 M3 M4 M5`). The build uses these "
            "sizes:", "",
            "| Kit | Sizes and counts (incl. 2 spares each) |", "|---|---|"]
    s, _ = size_split("screws")
    out.append(f"| Screw kit (button head is fine where a socket head is listed) | {s}. M4 × 20 also need DIN 125 M4 washers (kit) |")
    _, per = size_split("inserts")
    ins = defaultdict(int)
    for item, spec, q, mod in detail["inserts"]:
        ins[re.search(r"M\d", spec).group(0)] += q
    out.append(f"| Insert kit | " + ", ".join(f"{m}: {n} used" for m, n in sorted(ins.items())) +
               " (the kit has plenty) |")
    out += ["", "If a size is missing from the kit, add it to the order (search `Zylinderschraube ISO 4762 M3 x <length>`).", ""]

    out += ["## 4. From the household", "", "| What | Note |", "|---|---|"]
    out.append("| Ballast ≈ 1 kg | any steel offcuts or rods |")
    out.append("| Household | packing tape, a rubber band, a 0.5 l and a 1.5 l plastic bottle with string, a small freezer bag with coins or rice |")
    out += ["", "## 5. Later", ""] + [f"- {x}" for x in LATER]
    with open(os.path.join(ROOT, OUT), "w") as f:
        f.write("\n".join(out))
    print(f"{OUT}: {len(order)} mechanics lines ≈ {tot:.0f} €, {len(ELEC)} electronics lines ≈ {te:.0f} €")


if __name__ == "__main__":
    main()
