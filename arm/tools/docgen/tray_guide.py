"""Module 5 (electronics tray) assembly guide: docs/guides/5_electronics/index.html.
Run: python3 tools/docgen/tray_guide.py. Layout from hardware/5_electronics/build_parts.py (component boxes checked clear of
module 1 with all its hardware, D69); pictures from hardware/system/render_assembly.py. No screws: tape and cable ties."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guidelib import CSS, EXTRA_CSS, FONTS, script, chip, fig, step, publish  # noqa: E402

S = [
    step(1, "Tray into the base", """<ol><li>Take the base plate off (or do this before step 18 of the base guide).</li>
<li>Put two strips of double-sided tape under the tray <b>E01</b>.</li>
<li>Put E01 into the right-hand bay: the partition on one side, the outer wall on the other, its two notches around the
screw posts.</li></ol>""",
         fig(("01_tray_in_bay.png", "E01 in the right-hand bay of the base shell")),
         chip("double-sided tape strip", 2)),
    step(2, "Boards on the tray", """<p>Every board is held by cable ties through the slot grid, so the exact board
sizes don't matter. Lay them out as in the picture:</p><ul>
<li><b>along the partition, rear:</b> perfboard with the Pico 2 (USB end to the rear wall port) and the 3 TMC2209 in
female headers;</li>
<li><b>middle column:</b> the two LM2596 boards, in front of the lug screw tips;</li>
<li><b>along the outer wall:</b> the two MOSFET boards (pump, valve);</li>
<li><b>front:</b> vacuum sensor and vent valve, then the pump.</li></ul>""",
         fig(("02_layout.png", "Layout on the tray"), ("03_layout_top.png", "From above")), chip("cable tie 2.5 × 100", 16),
         warn="Before you connect anything, set the LM2596 boards (step-down power converters) to 12.0 V (pump) "
              "and 5.0 V (Pico, valve, opto) using their displays."),
    step(3, "Hose", """<p>Connect the pump to a T piece (pump → T): one leg to the vent valve, one to the sensor (second
T), one up to the head. Cables and hose leave through the notch at the partition.</p>""",
         tip="The wiring plan (which pin goes where) comes with the firmware. Until then, connect nothing to power."),
]
nav = "".join(f'<a href="#step-{i}">{i}</a>' for i in range(1, len(S) + 1))
HTML = f"""<title>Electronics Tray Guide</title>
{FONTS}
{CSS}
{EXTRA_CSS}
<div class="wrap">
<header class="hero">
  <span class="eyebrow">GoArm · module 5 · electronics</span>
  <h1>Electronics tray</h1>
  <p class="lead">One printed tray in the base's right-hand bay carries the controller, the power boards and the vacuum parts.
  Tape and cable ties only; about one evening.</p>
  <div class="legend"><span style="--c: var(--printed)">tray</span><span style="--c: var(--steel)">boards and vacuum parts (typical sizes)</span><span style="--c: #c9c9c9">base shell</span></div>
</header>
<nav class="steps" aria-label="Steps">{nav}</nav>
{"".join(S)}
<footer>Generated from the CAD (hardware/5_electronics/build_parts.py: tray and boards checked clear of every module 1 part,
screw and nut). Something does not fit? Send a photo and the part name; reprints are fine.</footer>
</div>
{script('tray-guide-done')}
"""
publish("tray_assembly", HTML, [("Send a photo and the part name; reprints are fine.", "Open an issue with a photo and the part name; reprinting a part is cheap.")])
print(f"docs/guides/5_electronics/index.html: {len(HTML) // 1024} kB")
