#!/usr/bin/env python3
"""docs/guides/4_head/index.html: the head (module 4) assembly guide (generated, do not edit by hand).

Screw types, lengths, counts and the lengths that also work come from hardware/4_head/assembly_hardware.json
(build_assembly.py); the pictures from hardware/4_head/render_assembly_steps.py. Re-run after either:
    python3 tools/docgen/head_guide.py
"""
import json
import os
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HW = json.load(open(os.path.join(ROOT, "hardware", "4_head", "assembly_hardware.json")))
OUT = os.path.join(ROOT, "docs", "guides", "4_head", "index.html")

BUTTON = {2: (3.5, 1.1, 1.3, 0.4), 3: (5.7, 1.65, 2.0, 0.5), 5: (9.5, 2.75, 3.0, 0.8)}   # head Ø, height, hex key, pitch
WASH = {3: (7.0, 0.5), 5: (10.0, 1.0)}
NOW_STEPS = range(1, 9)

# ------------------------------------------------------------------ screw groups (type, length, washers) from the CAD
groups = OrderedDict()
for s in HW["screws"]:
    k = (s["m"], s["L"], s["washers"], s["step"] >= 9)
    g = groups.setdefault(k, dict(m=s["m"], L=s["L"], washers=s["washers"], later=s["step"] >= 9, n=0, where=s["where"],
                                  ok=s["ok_lengths"], eng=s["eng"], note=s["note"], steps=set()))
    g["n"] += 1
    g["steps"].add(s["step"])
order = sorted(groups.values(), key=lambda g: (g["later"], g["m"], g["L"]))


def screw_svg(m, L, washers=0, scale=6.0, max_len=30.0):
    """Side view to scale: button head on the left, shank with thread lines, length dimension under the shank."""
    dk, k, key, pitch = BUTTON[m]
    wod, wt = WASH.get(m, (0, 0))
    pad = 10
    w = (k + washers * wt + max_len) * scale + 2 * pad + 4
    h = max(dk, wod if washers else 0) * scale + 34
    cy = pad + max(dk, wod if washers else 0) * scale / 2
    x0 = pad
    parts = []
    # head: dome (button head)
    hx1 = x0 + k * scale
    r = dk * scale / 2
    parts.append(f'<path class="sc-head" d="M{hx1:.1f},{cy - r:.1f} L{hx1:.1f},{cy + r:.1f} '
                 f'Q{x0 - 0.2 * k * scale:.1f},{cy + r:.1f} {x0:.1f},{cy:.1f} Q{x0 - 0.2 * k * scale:.1f},{cy - r:.1f} {hx1:.1f},{cy - r:.1f} Z"/>')
    parts.append(f'<rect class="sc-key" x="{x0 + 0.1 * k * scale:.1f}" y="{cy - key * scale / 2:.1f}" width="{0.55 * k * scale:.1f}" '
                 f'height="{key * scale:.1f}" rx="1"/>')
    xs = hx1
    for _ in range(washers):
        parts.append(f'<rect class="sc-washer" x="{xs:.1f}" y="{cy - wod * scale / 2:.1f}" width="{wt * scale:.1f}" height="{wod * scale:.1f}" rx="0.6"/>')
        xs += wt * scale
    sx0, sx1 = hx1, hx1 + L * scale
    rr = m * scale / 2
    parts.append(f'<rect class="sc-shank" x="{sx0:.1f}" y="{cy - rr:.1f}" width="{L * scale:.1f}" height="{2 * rr:.1f}" rx="1.2"/>')
    x = sx0 + (washers * wt + 0.6) * scale
    while x < sx1 - 2:
        parts.append(f'<line class="sc-thread" x1="{x:.1f}" y1="{cy - rr:.1f}" x2="{x + pitch * scale * 0.5:.1f}" y2="{cy + rr:.1f}"/>')
        x += pitch * scale * 1.6
    yd = cy + max(dk, wod if washers else 0) * scale / 2 + 12
    parts.append(f'<line class="sc-dim" x1="{sx0:.1f}" y1="{yd:.1f}" x2="{sx1:.1f}" y2="{yd:.1f}"/>')
    for xx in (sx0, sx1):
        parts.append(f'<line class="sc-dim" x1="{xx:.1f}" y1="{yd - 5:.1f}" x2="{xx:.1f}" y2="{yd + 5:.1f}"/>')
    parts.append(f'<text class="sc-dimtxt" x="{(sx0 + sx1) / 2:.1f}" y="{yd + 15:.1f}">{L:g} mm</text>')
    return (f'<svg class="screw" viewBox="0 0 {w:.0f} {h + 6:.0f}" width="{w:.0f}" role="img" '
            f'aria-label="M{m} × {L:g} button head{", " + str(washers) + " washers" if washers else ""}">' + "".join(parts) + "</svg>")


def chip(m, L, n, washers=0, later=False):
    return (f'<span class="chip{" later" if later else ""}"><b>{n} ×</b> M{m} × {L:g}'
            + (f' <i>+ {n * washers} washers</i>' if washers else "") + "</span>")


def chips_for(step):
    out = []
    for g in order:
        if step in g["steps"]:
            n = sum(1 for s in HW["screws"] if s["step"] == step and s["m"] == g["m"] and s["L"] == g["L"])
            out.append(chip(g["m"], g["L"], n, g["washers"]))
    return "".join(out)


def fig(*imgs, cls=""):
    cells = "".join(f'<figure><img src="img/{f}" alt="{a}" loading="lazy" width="1400" height="1050"><figcaption>{a}</figcaption></figure>'
                    for f, a in imgs)
    return f'<div class="figs {cls}">{cells}</div>'


def stack_svg(layers, title):
    """Cross-section stack along a screw: list of (label, thickness mm, class)."""
    scale = 9.0
    x = 14
    rects, labels = [], []
    for i, (lab, t, c) in enumerate(layers):
        wpx = max(t * scale, 6)
        rects.append(f'<rect class="{c}" x="{x:.1f}" y="26" width="{wpx:.1f}" height="64" rx="2"/>')
        ly = 108 + (i % 2) * 18
        labels.append(f'<line class="sc-dim" x1="{x + wpx / 2:.1f}" y1="90" x2="{x + wpx / 2:.1f}" y2="{ly - 11:.1f}"/>'
                      f'<text class="lbl" x="{x + wpx / 2:.1f}" y="{ly:.1f}">{lab}</text>')
        x += wpx
    return (f'<svg class="stack" viewBox="0 0 {x + 60:.0f} 140" role="img" aria-label="{title}"><text class="lbl t" x="14" y="16">{title}</text>'
            + "".join(rects) + "".join(labels) + "</svg>")


BELT_SVG = """<svg class="diagram" viewBox="0 0 360 330" role="img" aria-label="Belt path seen from the side">
<text class="lbl t" x="12" y="18">Belt path, seen from the side (motor on top)</text>
<circle class="d-pulley" cx="150" cy="60" r="22"/><text class="lbl" x="186" y="58" text-anchor="start">pulley on the motor</text>
<circle class="d-pulley" cx="150" cy="282" r="22"/><text class="lbl" x="186" y="290" text-anchor="start">idler (M5 bolt)</text>
<path class="d-belt" d="M128,60 L128,282"/>
<path class="d-belt" d="M128,60 A22,22 0 0 1 172,60"/>
<path class="d-belt" d="M128,282 A22,22 0 0 0 172,282"/>
<path class="d-belt" d="M172,60 L172,176"/><path class="d-belt" d="M172,184 L172,282"/>
<rect class="d-clamp" x="176" y="150" width="20" height="60" rx="3"/>
<rect class="d-slider" x="196" y="130" width="70" height="100" rx="4"/>
<text class="lbl" x="231" y="184">slider</text>
<text class="lbl" x="186" y="140" text-anchor="end">clamp</text>
<path class="d-arrow" d="M300,150 L300,110 M292,120 L300,108 L308,120"/><text class="lbl" x="300" y="100">up</text>
<text class="lbl s" x="172" y="246" text-anchor="start">  both belt ends meet in the clamp</text>
<text class="lbl s" x="12" y="316" text-anchor="start">Teeth face the pulley and the idler; in the clamp they face the H03 plate.</text>
</svg>"""


def step(no, title, body, img_html, chips="", tip="", later=False):
    return (f'<section class="step{" later" if later else ""}" id="step-{no}"><header><span class="no">{no}</span><h2>{title}</h2>'
            f'<label class="done"><input type="checkbox" id="chk-{no}" data-step="{no}"> done</label></header>'
            + (f'<div class="chips">{chips}</div>' if chips else "") + f'<div class="body">{body}</div>'
            + (f'<p class="tip">{tip}</p>' if tip else "") + img_html + "</section>")


ins = HW["inserts"]
ins_rows = "".join(f'<tr><td>{p}</td><td>{", ".join(f"{n} × {m}" for m, n in sorted(d.items()))}</td><td>{w}</td></tr>' for p, d, w in [
    ("H01 head frame", ins["H01"], "10 × M2 in the row on the rail face, 2 × M3 below the row (end stop)"),
    ("H02 slider", ins["H02"], "2 × M3 in the belt arm (clamp), 2 × M3 in the cage side walls at the front"),
    ("H04 idler sled", ins["H04"], "1 × M3 in the bottom face (pull screw). The big hole has no insert: the M5 cuts its own thread"),
    ("H07 front plate", ins["H07"], "1 × M3 in the round standoff (opto board, later)")])
n_ins = sum(sum(d.values()) for d in ins.values())

screw_cards = ""
for g in order:
    wtxt = f" + {g['washers']} washers each (M{g['m']}, DIN 125)" if g["washers"] else ""
    alt = [L for L in g["ok"] if L != g["L"]]
    also = f"Also fits: M{g['m']} × {' / '.join(f'{L:g}' for L in alt)}." if alt else "Use exactly this length."
    screw_cards += (f'<article class="sc{" later" if g["later"] else ""}"><div class="sc-top"><h3>M{g["m"]} × {g["L"]:g}</h3>'
                    f'<span class="qty">{g["n"]}×{wtxt and " +" + str(g["n"] * g["washers"]) + " washers"}</span></div>'
                    f'<div class="sc-draw">{screw_svg(g["m"], g["L"], g["washers"])}</div>'
                    f'<p class="sc-where">{g["where"]}{"" if not wtxt else "<br>" + wtxt}.</p>'
                    f'<p class="sc-meta">Step {", ".join(str(s) for s in sorted(g["steps"]))} · {BUTTON[g["m"]][2]:g} mm hex key · {also}'
                    + (f' {g["note"][0].upper() + g["note"][1:]}.' if g["note"] and "17–21" not in g["note"] else "")
                    + ("" if not g["later"] else " <b>Later</b> (cup and sensor parts).") + "</p></article>")

total_now = sum(g["n"] for g in order if not g["later"])
STEPS = [
    step(1, "Heat-set inserts", f"""<p>Fit all {n_ins} brass inserts first, while the parts are still empty. A heat-set
insert is a small threaded brass sleeve that you melt into a printed hole. Use a soldering iron with an insert tip at
about 230 °C.</p><ol>
<li>Set the insert on the hole.</li><li>Let it sink in under its own weight plus a light push. Stop when it is
flush.</li>
<li>Press it level with a flat tool for a few seconds while it cools.</li></ol>
<div class="tablewrap"><table><thead><tr><th>Part</th><th>Inserts</th><th>Where</th></tr></thead><tbody>{ins_rows}</tbody></table></div>""",
         fig(("01_inserts_H01.png", "H01: 10 × M2 on the rail face, 2 × M3 for the end stop"),
             ("01_inserts_H02.png", "H02: 2 × M3 belt clamp, 2 × M3 front plate"),
             ("01_inserts_H04.png", "H04: 1 × M3 in the bottom"), ("01_inserts_H07.png", "H07: 1 × M3 in the standoff (later)"), cls="four"),
         tip="Insert went in crooked? Heat it again and pull it out with the iron. "
             "Or leave it: the screw still finds its way in."),
    step(2, "Rail on the head frame", """<p>Lay the MGN7 linear rail on the H01 rail face, over the row of M2 inserts.
Screw it down with the 10 button heads. Start in the middle and work out to both ends. Tighten snug only: M2 screws
strip the brass easily.</p>
<p><b>Leave the carriage on the rail.</b> If it slides off the end, its little balls fall out.</p>""",
         fig(("02_rail.png", "Rail on H01, carriage on the rail")), chips_for(2),
         tip="Slide the carriage from end to end. It should run smoothly with no rough spot."),
    step(3, "End stop with rubber pads", """<ol><li>Put H06 below the bottom end of the rail and screw it into the two
M3 inserts.</li>
<li>Glue two small pieces of 3 mm rubber on its top face, one on each side of the rail. The carriage lands on them at
the bottom of its travel.</li></ol>""",
         fig(("03_end_stop.png", "H06 under the rail end, pads on top")), chips_for(3),
         tip="No rubber yet? Skip the pads for the hand test. Any 2–4 mm rubber, cork or felt works later."),
    step(4, "Motor and pulley", f"""<ol><li>Push the motor into the pocket on the back of H01, cable pointing <b>up</b>.
Its round collar sits in the big hole and the shaft comes out at the front.</li>
<li>From the front, screw the motor on with the 4 × M3 × 6, <b>no washers</b>. Tighten crosswise.</li>
<li>Slide the 20T pulley onto the shaft with its hub facing you. Turn it so a set screw faces the flat side of the
shaft. Tighten it lightly for now; you line it up with the belt in step 7.</li></ol>
<div class="diagrams">{stack_svg([("head", 1.65, "d-screw"), ("H01 wall 3 mm", 3.0, "d-printed"),
                                   ("pancake (4 mm thread)", 6.0, "d-motor")], "One motor screw, cut through")}</div>""",
         fig(("04_motor_back.png", "From the back: motor in its pocket"), ("04_motor_front.png", "From the front: 4 screws, pulley")),
         chips_for(4),
         tip="Motor still wiggles after the screws are tight? A screw has hit the bottom of its hole: "
             "put one M3 washer under that head. Never use M3 × 8 here without two washers; "
             "it hits the bottom of the pancake motor's 4 mm thread."),
    step(5, "Idler and tension sled", f"""<p><b>a. Sled.</b> Hold H04 behind the plate, insert facing down, so it sits
over the slot near the bottom. Push the M3 × 20 up through the hole in the ledge below it into the sled's insert. Give
it 3–4 turns only.</p>
<p><b>b. Idler.</b> The idler is the free-turning wheel the belt runs round at the bottom. From the front, slide the
M5 × 30 through the idler, then through <b>one</b> M5 washer, then through the slot into the big hole of the sled. The
screw cuts its own thread in the plastic, so turn it in slowly. Once it is snug, back it off a quarter turn so the sled
can still slide.</p>
<div class="diagrams">{stack_svg([("head", 2.75, "d-screw"), ("idler", 8.5, "d-motor"), ("1 washer", 1.0, "d-washer"), ("H01 slot", 8.0, "d-printed"),
                                   ("H04 sled", 10.0, "d-printed")], "Idler bolt, cut through")}</div>""",
         fig(("05_idler_back.png", "From the back, below: sled, pull screw from below"), ("05_idler_front.png", "From the front: idler, washer, M5 bolt")),
         chips_for(5) + '<span class="chip"><b>1 ×</b> M5 washer</span>',
         tip="Use exactly one washer: two push the idler off the belt line. "
             "An idler narrower than 10 mm also works with M5 × 25."),
    step(6, "Slider on the carriage", """<p>Put H02 on the carriage, with the belt arm toward the belt side. The 4 deep
holes on its front line up with the carriage's threads. Screw in the 4 × M2 × 8 from the front with a long 1.3 mm
key.</p>""",
         fig(("06_slider.png", "H02 on the carriage, 4 screws from the front")), chips_for(6),
         tip="Use exactly 8 mm here. A longer screw goes through the carriage and scrapes the rail."),
    step(7, "Belt, clamp and tension", f"""<ol><li>Cut about <b>{HW['belt_mm']} mm</b> of the 6 mm belt (a little longer
is fine).</li>
<li>Lay one end into the clamp on the slider's belt arm, teeth facing out.</li>
<li>Run the belt up and over the pulley, down and round the idler, and back up into the clamp. The two ends should
almost meet.</li>
<li>Put the H03 plate over the belt ends, grooves on the teeth. Screw it on with 2 × M3 × 10, <b>snug only</b>; tighter
tilts the plate.</li>
<li><b>Tension:</b> turn the pull screw (from below) until the long belt strand twangs with a low note when you pluck
it.</li>
<li><b>Tighten the M5 idler bolt</b>: it locks the sled.</li>
<li>Line up the pulley with the belt and tighten both set screws.</li></ol>
<div class="diagrams">{BELT_SVG}</div>""",
         fig(("07_belt.png", "Belt round the pulley and the idler"), ("07_clamp.png", "H03 clamp plate on the belt ends")), chips_for(7)),
    step(8, "Check: turn it by hand", """<p>Turn the pulley slowly by hand. The slider must run the full height, about
100 mm, without rubbing, and land softly on the pads at the bottom. The belt must run centred on the pulley and the
idler.</p>
<ul><li>Belt climbs a flange? Move the pulley on its shaft until the belt runs straight, then retighten.</li>
<li>Belt slips on the pulley? Pull screw one more turn, then lock the M5 again.</li>
<li>Slider rubs the motor screws at the top? A washer crept under a motor screw: take it out.</li></ul>""",
         fig(("08_bench_done.png", "Done for now: the Z axis moves by hand"))),
]
LATER = [
    step(9, "Cup stack (when the cup parts arrive)", """<ol>
<li>Screw the suction cup into the bottom of the spring plunger.</li>
<li>Turn the <b>upper nut</b> to the very end of the plunger's thread, so it is flush.</li>
<li>Put the H05 fin collar on the plunger's top.</li>
<li>Wrap PTFE tape on the thread of the PC6-M5 push-in fitting. Screw it through the collar into the plunger: finger
tight plus a quarter turn.</li>
<li>Slide the whole stack into the cage <b>from the front</b>, fin pointing forward. The upper nut sits on the cage
floor between the walls.</li>
<li>Tighten the <b>lower nut</b> from below. The walls stop the upper nut from turning.</li></ol>""", "", later=True),
    step(10, "Front plate and opto sensor (later)", """<ol><li>Screw H07 onto the cage front with 2 × M3 × 8. The fin
must slide freely in its slot when you push the cup up.</li>
<li>Screw the opto board (the light-gate sensor) onto the standoff with 1 × M3 × 6, its fork around the fin path. Bend
the pin header 90° if it points at the plate.</li></ol>
<p><b>Set the trigger (once, with power on):</b> with the cup hanging free, the LED is off. It must turn on when you
push the cup up 3–5 mm. Turns on too late? Loosen the lower nut, turn the upper nut one turn down, then tighten the
lower nut again.</p>""",
         fig(("09_cup_later.png", "Later: cup stack, front plate, opto, hose")),
         chip(3, 8, 2, later=True) + chip(3, 6, 1, later=True), later=True),
    step(11, "Hose (later)", """<p>Push the 4/6 mm hose down through the hole in the slider into the fitting until it
clicks. Tie it to the head frame with about 12 cm of slack, so it never pulls the cup up.</p>""", "", later=True),
]

nav = "".join(f'<a href="#step-{i}">{i}</a>' for i in range(1, 12))
HTML = f"""<title>CUM Assembly Guide</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600&family=Space+Grotesk:wght@500;700&display=swap">
<style>
/* layout: one reading column of numbered build steps; screws as a parts tray up front; pictures beside each step */
:root {{
  --bg: #f3f4f2; --panel: #ffffff; --fg: #1d2125; --muted: #5c646c; --line: #d6dad9;
  --accent: #d9661a; --accent-soft: #fbe6d6; --printed: #4f9a5f; --steel: #7b8794; --brass: #c08a2a; --belt: #222;
  --later: #8a93a0;
  --f-display: "Space Grotesk", "Segoe UI", system-ui, sans-serif;
  --f-body: "IBM Plex Sans", "Segoe UI", system-ui, sans-serif;
  --f-mono: "IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --bg: #15181b; --panel: #1e2226; --fg: #e8eaec; --muted: #9aa3ab; --line: #343a40;
  --accent: #f08a3c; --accent-soft: #3a2616; --printed: #6dbb7d; --steel: #9aa7b4; --brass: #d9a443; --belt: #cfd3d6; --later: #77808b;
  color-scheme: dark }} }}
:root[data-theme="dark"] {{
  --bg: #15181b; --panel: #1e2226; --fg: #e8eaec; --muted: #9aa3ab; --line: #343a40;
  --accent: #f08a3c; --accent-soft: #3a2616; --printed: #6dbb7d; --steel: #9aa7b4; --brass: #d9a443; --belt: #cfd3d6; --later: #77808b;
  color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font: 16px/1.55 var(--f-body); }}
.wrap {{ max-width: 920px; margin: 0 auto; padding-block: 28px 64px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); display: grid; gap: 28px; }}
h1, h2, h3 {{ font-family: var(--f-display); text-wrap: balance; margin: 0; }}
h1 {{ font-size: clamp(30px, 5vw, 44px); line-height: 1.1; }}
h2 {{ font-size: 22px; }}
p {{ margin: 0; max-width: 68ch; }}
.lead {{ color: var(--muted); font-size: 17px; }}
.eyebrow {{ font: 600 12px/1 var(--f-mono); letter-spacing: .08em; text-transform: uppercase; color: var(--accent); }}
.hero {{ display: grid; gap: 14px; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 8px 18px; font-size: 14px; color: var(--muted); }}
.legend span::before {{ content: ""; display: inline-block; width: 11px; height: 11px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; background: var(--c); }}
nav.steps {{ position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5; background: var(--bg); display: flex; flex-wrap: wrap; gap: 6px;
  padding-block: 10px; border-bottom: 1px solid var(--line); }}
nav.steps a {{ font: 600 14px/1 var(--f-mono); color: var(--fg); text-decoration: none; border: 1px solid var(--line); border-radius: 6px; padding: 7px 10px; background: var(--panel); }}
nav.steps a.ok {{ background: var(--accent-soft); border-color: var(--accent); }}
nav.steps a:focus-visible, input:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
.figs {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }}
.figs.four {{ grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); }}
figure {{ margin: 0; background: #f4f3ef; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; }}
figure img {{ display: block; width: 100%; height: auto; }}
figcaption {{ font-size: 13px; color: #4b535b; padding: 6px 10px 8px; background: #f4f3ef; }}
.tray {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 12px; }}
.sc {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 14px; display: grid; gap: 8px; min-width: 0; }}
.sc.later {{ opacity: .72; }}
.sc-top {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
.sc-top h3 {{ font: 600 20px/1.1 var(--f-mono); }}
.qty {{ font: 600 15px/1 var(--f-mono); color: var(--accent); white-space: nowrap; }}
.sc-draw {{ overflow-x: auto; }}
.sc-where {{ font-size: 14.5px; }}
.sc-meta {{ font-size: 13px; color: var(--muted); }}
svg.screw {{ max-width: 100%; height: auto; display: block; }}
.sc-head, .d-screw {{ fill: var(--accent); }}
.sc-key {{ fill: var(--bg); }}
.sc-washer, .d-washer {{ fill: var(--steel); }}
.sc-shank {{ fill: var(--accent); opacity: .85; }}
.sc-thread {{ stroke: var(--bg); stroke-width: 1; opacity: .55; }}
.sc-dim {{ stroke: var(--muted); stroke-width: 1; }}
.sc-dimtxt, .lbl {{ fill: var(--muted); font: 12px var(--f-mono); text-anchor: middle; }}
.lbl.t {{ fill: var(--fg); font-weight: 600; text-anchor: start; }}
.lbl.s {{ font-size: 11px; }}
.d-printed {{ fill: var(--printed); }} .d-motor {{ fill: var(--steel); opacity: .65; }}
.d-pulley {{ fill: var(--panel); stroke: var(--steel); stroke-width: 3; }}
.d-belt {{ fill: none; stroke: var(--belt); stroke-width: 4; }}
.d-clamp {{ fill: var(--printed); }} .d-slider {{ fill: var(--printed); opacity: .45; }}
.d-arrow {{ fill: none; stroke: var(--muted); stroke-width: 2; }}
.diagrams {{ overflow-x: auto; }}
.diagrams svg {{ max-width: 100%; height: auto; display: block; }}
svg.stack {{ width: 420px; }} svg.diagram {{ width: 360px; }}
.step {{ background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 20px; display: grid; gap: 14px; scroll-margin-top: 64px; }}
.step.later {{ border-style: dashed; }}
.step header {{ display: flex; align-items: center; gap: 12px; }}
.step .no {{ font: 700 15px/1 var(--f-mono); color: var(--panel); background: var(--fg); border-radius: 8px; padding: 8px 10px; min-width: 2.4em; text-align: center; }}
.step.later .no {{ background: var(--later); }}
.step h2 {{ flex: 1; min-width: 0; }}
.done {{ font-size: 14px; color: var(--muted); display: flex; gap: 6px; align-items: center; cursor: pointer; }}
.done input {{ width: 18px; height: 18px; accent-color: var(--accent); }}
.body {{ display: grid; gap: 10px; }}
.body ul, .body ol {{ margin: 0; padding-left: 22px; display: grid; gap: 4px; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 8px; }}
.chip {{ font: 14px/1 var(--f-mono); background: var(--accent-soft); color: var(--fg); border: 1px solid var(--accent); border-radius: 999px; padding: 6px 11px; }}
.chip i {{ font-style: normal; color: var(--muted); }}
.chip.later {{ background: transparent; border-color: var(--later); }}
.tip {{ font-size: 14.5px; border-left: 3px solid var(--accent); padding: 4px 0 4px 12px; color: var(--fg); }}
.tablewrap {{ overflow-x: auto; }}
table {{ border-collapse: collapse; font-size: 14.5px; width: 100%; }}
th, td {{ text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }}
th {{ font: 600 12px/1.2 var(--f-mono); letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }}
td:nth-child(2) {{ font-family: var(--f-mono); white-space: nowrap; }}
.tools {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 6px 24px; padding: 0; margin: 0; list-style: none; font-size: 15px; }}
.tools li::before {{ content: "·"; color: var(--accent); font-weight: 700; margin-right: 8px; }}
.sectionhead {{ display: grid; gap: 6px; }}
footer {{ font-size: 13px; color: var(--muted); }}
@media (prefers-reduced-motion: no-preference) {{ html {{ scroll-behavior: smooth; }} }}
</style>
<div class="wrap">
<header class="hero">
  <span class="eyebrow">GoArm · module 4 · Z head</span>
  <h1>CUM assembly guide</h1>
  <p class="lead">The carriage-utility mechanism (CUM) is the head that lifts and lowers the suction cup. First build it
  as a Z axis you move by hand: rail, motor, belt and slider. Steps 1–8 need only what you have now. Steps 9–11 follow
  when the cup, plunger and opto sensor arrive.</p>
  <div class="legend"><span style="--c: var(--printed)">printed part, new in this step</span><span style="--c: var(--steel)">bought part, new</span>
  <span style="--c: var(--accent)">screws and washers, new</span><span style="--c: var(--brass)">heat-set inserts</span><span style="--c: #c9c9c9">already mounted</span></div>
</header>
{fig(("00_overview_front.png", "Finished head from the front (rail side)"), ("00_overview_back.png", "From the back (motor side)"))}

<section class="sectionhead"><span class="eyebrow">Parts tray</span><h2>Screws: all button head (ISO 7380), from your kit</h2>
<p class="lead">{total_now} screws for steps 1–8, drawn to scale. Lengths are measured under the head. If your kit lacks
a length, the card says which other lengths fit (checked in the CAD).</p></section>
<div class="tray">{screw_cards}</div>

<section class="sectionhead"><span class="eyebrow">Before you start</span><h2>Tools and parts</h2></section>
<ul class="tools">
<li>Soldering iron with the insert tip</li><li>Hex keys 1.3, 2 and 3 mm (button heads)</li><li>The small key from the belt kit (pulley set screws)</li>
<li>Scissors or side cutters for the belt</li><li>Superglue for the rubber pads</li>
<li>Printed: H01, H02, H03, H04, H06 (H05, H07 later)</li><li>MGN7 150 mm rail + carriage, NEMA 17 pancake (20–25 mm body)</li>
<li>From the belt kit: 20T pulley, 20T idler, belt</li><li>{sum(d.get('M2', 0) for d in ins.values())} × M2 and {sum(d.get('M3', 0) for d in ins.values())} × M3 heat-set inserts</li></ul>

<nav class="steps" aria-label="Steps">{nav}</nav>
{"".join(STEPS)}
<section class="sectionhead"><span class="eyebrow">Later</span><h2>When the cup parts and the sensor arrive</h2></section>
{"".join(LATER)}
<footer>Generated from the CAD (hardware/4_head/build_assembly.py: every screw checked for thread length, fit and clearance
over the full stroke). Something does not fit? Send a photo and the part name; reprints are fine.</footer>
</div>
<script>
(function () {{
  var KEY = "cum-guide-done";
  var state = {{}};
  try {{ state = JSON.parse(localStorage.getItem(KEY) || "{{}}"); }} catch (e) {{ state = {{}}; }}
  function mark() {{
    document.querySelectorAll("nav.steps a").forEach(function (a) {{
      a.classList.toggle("ok", !!state[a.getAttribute("href").slice(6)]);
    }});
  }}
  document.querySelectorAll(".done input").forEach(function (box) {{
    box.checked = !!state[box.dataset.step];
    box.addEventListener("change", function () {{
      state[box.dataset.step] = box.checked;
      try {{ localStorage.setItem(KEY, JSON.stringify(state)); }} catch (e) {{}}
      mark();
    }});
  }});
  mark();
}})();
</script>
"""
# builder-neutral wording
PUBLIC = [("need only what you have now", "need no cup parts and no electronics"),
          ("Send a photo and the part name; reprints are fine.", "Open an issue with a photo and the part name; reprinting a part is cheap.")]
for a_, b_ in PUBLIC:
    assert a_ in HTML, a_
    HTML = HTML.replace(a_, b_)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w").write(HTML)
print(f"{os.path.relpath(OUT, ROOT)}: {len(HTML) // 1024} kB, {len(order)} screw types, {total_now} screws now")
