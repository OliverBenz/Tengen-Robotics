"""Module 3 (L2 spars) assembly guide: docs/guides/3_forearm/index.html. Run: python3 tools/docgen/l2_guide.py
Spar length from hardware/4_head/parts.json (build_parts.py cuts it from both sockets); pictures from
hardware/system/render_assembly.py (Assembly.FCStd, whose check [1b] puts the spars on both socket axes and clear of the
J2 cap screws). Module 3 has no fasteners: two glued tubes."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guidelib import ROOT, CSS, EXTRA_CSS, FONTS, script, chip, fig, step, publish  # noqa: E402

L = json.load(open(os.path.join(ROOT, "hardware", "4_head", "parts.json")))["spar_L"]
S = [
    step(1, "Cut the two tubes", f"""<ol><li>Mark <b>2 × {L:g} mm</b> on the Ø16 × 1 aluminium tube.</li>
<li>Cut with a hacksaw. ±1 mm is fine: the sockets leave 1 mm of end play.</li>
<li>File the burr (the sharp cut edge) off, inside and outside, until the tube end slides into a socket without
catching.</li></ol>""",
         fig(("00_l2_overview.png", "The two L2 tubes (in colour) between the elbow and the head")), chip("Al tube Ø16 × 1", 2, f"{L:g} mm")),
    step(2, "Dry fit", """<ol><li>Push each tube into a J2 root socket on the elbow rotor (30 mm deep).</li>
<li>Push its other end into an H01 socket on the head (25 mm deep).</li>
<li>Both ends must slide in by hand. Pull the tubes out again.</li></ol>""",
         fig(("02_root_sockets.png", "Root sockets on the J2 rotor, clear of the cap screws"), ("03_head_sockets.png", "Head sockets in H01"))),
    step(3, "Glue (after module 2 stands on the base)", """<ol>
<li>Roughen the last 30 mm of each tube end with sandpaper and wipe them with isopropanol.</li>
<li>Put epoxy into the two H01 sockets. Push the tubes in to the bottom.</li>
<li>Put epoxy into the two root sockets. Push the head, with its tubes, onto them.</li>
<li>Turn the arm so the head is over the table. Put the <b>H08 glue stand</b> under the head plate, so the plate sits
flat on it.</li>
<li>Leave it for 24 h.</li></ol>""",
         fig(("04_glued.png", "Elbow, L2 tubes and head as one rigid link")), chip("H08 glue stand (printed tool)", 1),
         tip="The stand sets the head level and the sockets set the distance, so there is nothing to measure."),
]
nav = "".join(f'<a href="#step-{i}">{i}</a>' for i in range(1, len(S) + 1))
HTML = f"""<title>L2 Tubes Guide</title>
{FONTS}
{CSS}
{EXTRA_CSS}
<div class="wrap">
<header class="hero">
  <span class="eyebrow">GoArm · module 3 · L2 link</span>
  <h1>L2 tubes</h1>
  <p class="lead">Two aluminium tubes glued between the elbow rotor and the head. No screws. Half an hour of work and one night of curing.</p>
  <div class="legend"><span style="--c: var(--steel)">tubes, new</span><span style="--c: #c9c9c9">already mounted</span></div>
</header>
<section class="sectionhead"><span class="eyebrow">Before you start</span><h2>Tools and supplies</h2></section>
<ul class="tools"><li>Hacksaw, file, 400 grit sandpaper</li><li>Slow 2-part epoxy, isopropanol</li><li>Printed tool H08 (glue stand)</li></ul>
<nav class="steps" aria-label="Steps">{nav}</nav>
{"".join(S)}
<footer>Generated from the CAD (tube length cut from both sockets in hardware/4_head/build_parts.py; seating checked in
hardware/system/build_assembly.py). Something does not fit? Send a photo and the part name; reprints are fine.</footer>
</div>
{script('l2-guide-done')}
"""
publish("l2_assembly", HTML, [("Send a photo and the part name; reprints are fine.", "Open an issue with a photo and the part name; reprinting a part is cheap.")])
print(f"docs/guides/3_forearm/index.html: {len(HTML) // 1024} kB")
