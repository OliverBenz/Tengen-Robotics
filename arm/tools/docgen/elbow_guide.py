#!/usr/bin/env python3
"""docs/guides/2_elbow/index.html: the elbow (module 2: L1 + J2 + tail drive) assembly guide (generated, do not edit by hand).

Screws, inserts, thread lengths and the lengths that also work come from hardware/2_elbow/assembly_hardware.json
(build_assembly.py), the pictures from hardware/2_elbow/render_assembly_steps.py, the procedure and its numbers from the
key numbers in tools/docgen/generated/m2_values.json (module2_bom.py). Re-run after any of them:
    python3 tools/docgen/elbow_guide.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guidelib import (ROOT, CSS, EXTRA_CSS, FONTS, script, groups_of, chips_for as _chips, screw_cards, chip, fig, stack_svg,  # noqa: E402
                      step as _step, publish)

HW = json.load(open(os.path.join(ROOT, "hardware", "2_elbow", "assembly_hardware.json")))
M = json.load(open(os.path.join(ROOT, "tools", "docgen", "generated", "m2_values.json")))   # module2_bom.py
TUBE_FROM = 8                                      # steps from here on need the aluminium tubes (Ø20 spars, Ø25 J2 tube)
order = groups_of(HW["screws"])
n_screws = sum(g["n"] for g in order)
ins = HW["inserts"]
n_ins = sum(ins.values())


def chips_for(no):
    return _chips(order, no)


def step(no, *a, **k):
    return _step(no, *a, tube=no >= TUBE_FROM, **k)


ins_rows = "".join(f"<tr><td>{p}</td><td>{ins[k]} × M3</td><td>{w}</td></tr>" for k, p, w in [
    ("Q01", "Q01 hub tail", "the row on the tail top (L1 rail)"),
    ("Q09", "Q09 sled", "2 in the leg tops (bridge); 5 in the through holes in a row (M2 rail). For these, lay the "
     "sled on a steel ruler or a tile covered with baking paper, so the hole is closed underneath, and stop flush"),
    ("Q12", "Q12 M2 base plate", "2 in the pads (bracket legs)"),
    ("Q05", "Q05 J2 rotor", "3 in the top flange (cap)"),
    ("Q02", "Q02 J2 floor block", "4 on top (stop posts), 2 on top (switch bracket), 2 underneath (duct), 2 underneath (lower tie)")])
jack = {v["m"]: v["L"] for v in HW["jack_screws"].values()}

S = []
S.append(step(1, "Heat-set inserts", f"""<p>All {n_ins} inserts are M3. Use the soldering iron with the insert tip at
about 230 °C, as in module 1.</p><ol>
<li>Let each insert sink in under light pressure. Stop when it is flush.</li>
<li>Press it level for a few seconds while it cools.</li></ol>
<div class="tablewrap"><table><thead><tr><th>Part</th><th>Inserts</th><th>Where</th></tr></thead><tbody>{ins_rows}</tbody></table></div>""",
              fig(("01_inserts_Q01.png", "Q01: 5 for the L1 rail"), ("01_inserts_Q02.png", "Q02: 10 (top and bottom)"),
                  ("01_inserts_Q09_Q12.png", "Q09 sled and Q12 base plate: 9"), ("01_inserts_Q05.png", "Q05 rotor: 3 for the cap"), cls="four")))
S.append(step(2, "Springs", f"""<ol><li>Test the six J2 preload springs on the kitchen-scale stand, as for the J1
springs. Each must hold {M['MiiSpringG']} g at the marked length; use only springs that pass.</li>
<li>Weigh the two tensioner springs at the fill weights of step 18 (stage 1 {M['MiiFillA']} g, stage 2 {M['MiiFillB']}
g).</li>
<li>Write the fork step on each tensioner spring with the paint pen.</li></ol>"""))
S.append(step(3, "Rotor: sand the bore, glue the lower ring", """<p><b>Sand</b> the rotor's upper bore until a 6807
bearing slides in without rocking. This is the same sand-to-fit as in module 1: warm water, 400 grit, try again.</p>
<p><b>Glue (session G4):</b> glue the lower 6807's outer ring onto the rotor's lip, as a thin film on the entry half.
Wipe the seals, turn the ring, and cure overnight.</p>
<p>The glue rules are the same as in module 1: paste epoxy, degrease first, glue on the entry half only, and wipe both
seals after every joint.</p>""",
              fig(("03_rotor_ring.png", "Lower 6807 on the rotor lip (from below)"))))
S.append(step(4, "Pulley pair on the bench (glue G3)", """<ol><li>Glue the lower 608 bearing's <b>inner</b> ring onto
the Ø8 shaft.</li>
<li>Glue the upper 608 into the bridge Q10.</li>
<li>Cure overnight.</li></ol>
<p>The lower 608's outer ring is <b>not</b> glued: it is sanded into its sled seat later (step 11).</p>""",
              fig(("04_pair_bench.png", "Shaft, pulley pair Q11, both 608s, bridge Q10")),
              tip="Steps 3 and 4 are small bench jobs. Do them on the same evening so they cure together."))
S.append(step(5, "J2 spring cassette", """<ol><li>Stand the six preload springs in the pockets of the pusher Q06.</li>
<li>Hold them compressed with the three clips T01 in the skirt windows and 3 temporary M3 × 20 screwed into square
nuts.</li></ol>
<p>This is the same idea as the J1 cassette: the springs cannot jump out while you work on the joint. Keep it in a bag
until step 13.</p>""",
              fig(("05_cassette.png", "Pusher Q06 with its six springs")), chip("M3 × 20", 3, "temporary") + chip("DIN 562 M3 square nut", 3)
              + chip("T01 clip", 3)))
S.append(step(6, "Motor on the upper bracket", """<ol><li>Stand the motor on the upper bracket Q13, shaft down through
the big hole.</li>
<li>Screw it on from below with 4 × M3 × 6 socket heads.</li>
<li>Slide the 20T pulley onto the shaft under the bracket. Tighten its set screw on the flat of the shaft, with a drop
of medium thread locker.</li></ol>""",
              fig(("06_motor.png", "Motor under the upper bracket (seen from below)")), chips_for(6)))
S.append(step(7, "L1 rail on the hub tail", """<p>Screw the MGN9 rail onto the tail of Q01 with 5 × M3 × 8 into the
inserts. Slide the carriage along to reach each hole. Snug, not tight.</p>""",
              fig(("07_rail_L1.png", "L1 rail with its carriage on Q01")), chips_for(7),
              warn="The carriage must never leave the rail: it would drop its balls. Tape both rail ends.",
              tip="The rail is light and stays out of the way of the gluing in steps 8 and 9. "
                  "Everything heavier on the tail waits until after step 9."))
S.append(step(8, "L1 frame (glue G1)", f"""<ol><li>Cut the Ø20 × 1.5 tube into two spars of <b>{M['MiiSpar']} mm</b>.
One 1 m bar gives both.</li>
<li>File the ends square and deburr them (remove the sharp edge).</li>
<li>Glue both spars into the sockets of Q01 and Q02, with L1 lying flat on the table. No jig is needed: the J2 tube in
step 9 is glued with enough play to correct any tilt.</li>
<li>Wipe off glue that squeezes out under the sled area. Cure overnight.</li></ol>""",
              fig(("08_frame.png", "Q01, the two spars, Q02"))))
S.append(step(9, "J2 tube and sleeve in the fixture (glue G2)", f"""<p>Cut the Ø25 tube to <b>{M['MiiTube']} mm</b>.
This step makes the J2 axis parallel to J1. Nothing else in the module needs to be this accurate.</p><ol>
<li>Lay the bar at the table edge, its end {M['MiiFxOver']} cm over the edge, and stand the square block T02 on it, pads
up.</li>
<li>Dry run (no glue yet): put the tube in the Q02 socket and the sleeve Q03 on the tube. Slide the spacer Q04 and both
6807 <b>dry</b> onto the sleeve bands.</li>
<li>Lower L1 so T02's three pads touch the ring face under the hub. Push the V-block T03 in from the side until both
bearings sit in the V, and clamp its foot to the bar.</li>
<li>Hang the 0.5 l bottle on a string through the jack-screw hole in the tail wall, so it hangs free beside the table.
Fill it with water until L1 stands on all three pads: a strip of paper is then pinched under each pad
({M['MiiFxLo']}–{M['MiiFxHi']} g with the bottle). A rubber band pulls the bearings into the V.</li>
<li>Take the tube out. Put epoxy into the floor socket and onto the sleeve's bore. Put everything back exactly as in the
dry run. Cure overnight without touching it.</li>
<li>Slide the two dry bearings and the spacer off upward and clean the sleeve bands.</li></ol>""",
              fig(("09_fixture.png", "Tube, sleeve and dry bearings, held by the fixture"))))
S.append(step(10, "Sled, M2 rail, base plate and motor", """<ol>
<li>Screw the sled Q09 onto the L1 carriage: 4 × M3 × 5 socket heads into the counterbores.</li>
<li>Screw the M2 rail onto the sled with 5 × M3 × 8. Slide its carriage to reach each hole.</li>
<li>Screw the base plate Q12 onto the M2 carriage with 4 × M3 × 5.</li>
<li>Put the motor and bracket from step 6 onto the base plate: 2 × M3 × 16 down through the bracket legs.</li></ol>""",
              fig(("10_sled_plate.png", "Sled, M2 rail, base plate, motor bracket")), chips_for(10),
              tip="Fit the rail screws first, then the part on the carriage: "
                  "two of the M2 rail screws end up under the base plate."))
S.append(step(11, "Pulley pair, belts and bridge", """<ol><li>Sand the sled's lower 608 seat until the pair's lower
bearing slides in without play.</li>
<li>Put the 202 belt and the 900 belt on the pulley pair Q11.</li>
<li>Slide the pair in between the sled legs, shaft from above.</li>
<li>Put the bridge Q10 on: 2 × M3 × 12.</li></ol>
<p>The 900 belt's far end hangs free for now. It goes round the J2 rotor in step 13.</p>""",
              fig(("11_pair_belts.png", "Pulley pair between the sled legs, bridge on top")), chips_for(11)))
S.append(step(12, "Jack screws", f"""<p>A jack screw moves a part along its rail to tension a belt.</p><ul>
<li>Stage 1: M3 × {jack[3]:g} through the sled wall into a DIN 562 M3 square nut in the base plate's boss.</li>
<li>Stage 2: M4 × {jack[4]:g} through the tail wall into a DIN 562 M4 square nut in the sled boss.</li></ul>
<p>Each gets its DIN 9021 washer and tension spring under the head. Leave both loose.</p>""",
              fig(("12_jack.png", "Both jack screws with washer and spring")),
              chip(f"M3 × {jack[3]:g}", 1, "stage 1") + chip(f"M4 × {jack[4]:g}", 1, "stage 2") + chip("DIN 562 square nut", 2, "M3 + M4")
              + chip("DIN 9021 washer", 2) + chip("tension spring", 2)))
S.append(step(13, "J2 joint (glue G5)", """<p>Do all of this in one session, within the pot life of the epoxy:</p><ol>
<li>Put glue on the lower sleeve band. Put the 900 belt round the rotor's 100T pulley. Then lower the rotor, lower
bearing first, onto the boss.</li>
<li>Put the spacer ring on dry. Put glue on the upper band and slide the upper bearing on. Its outer ring floats in the
sanded bore.</li>
<li>Glue the collar Q08 onto the tube top with epoxy.</li>
<li>Put the spring cassette on, then the cap Q07: 3 × M3 × 10 into the rotor inserts, tightened in two passes.</li>
<li>Pull out the clips and the temporary screws. Wipe the seals, turn the joint by hand, and cure
overnight.</li></ol>""",
              fig(("13_joint.png", "Rotor, bearings, collar, springs and cap on the J2 tube")), chips_for(13)))
S.append(step(14, "Stop posts", """<p>Screw the two stop posts Q14, with their 3 mm rubber pads, onto Q02: 2 × M3 × 8
each. Do this after the belt is on.</p>""",
              fig(("14_posts.png", "Both stop posts on Q02")), chips_for(14)))
S.append(step(15, "Home switch", """<ol><li>Screw the switch bracket Q15 onto Q02 with 2 × M3 × 10.</li>
<li>Lay the KW11 switch flat on top and fix it with 2 × M2 × 12. They go through the switch and cut their own thread in
the bracket, so turn them in slowly.</li></ol>""",
              fig(("15_switch.png", "Bracket and switch beside the rotor")), chips_for(15),
              tip="Use M2 × 12, not 8: the switch body is 6.4 mm thick, so an 8 mm screw grips only 1.6 mm."))
S.append(step(16, "Cable path", """<ol><li>Tie the cable bundle to the lower tie Q20 <b>below</b> Q02. Push the tie up
into the passage and screw it from below: 2 × M3 × 8. The bundle then goes up through the J2 tube to the cap.</li>
<li>Lay the bundle along the duct Q16 and screw the duct under Q02 from below: 2 × M3 × 12. Leave the hub end of the
bundle <b>loose</b>. The tie block, lid and hub cover follow after step 17.</li>
<li>Run the J2 motor cable along the outer edge of the sled, outside the bridge posts, into the hub chamber. Leave about
15 mm slack and tie it to the bundle. It must not touch either belt.</li></ol>""",
              fig(("16_cable.png", "Lower tie and duct under Q02 (seen from below)")), chips_for(16)))
S.append(step(17, "L1 onto J1 (glue G6)", f"""<p>Needs the finished base (module 1).</p><ol>
<li>Wrap the bare wire ends and the hose end into one slim bundle with masking tape. Feed it down through the hole in
the Q01 socket and down the J1 tube. Crimp the connectors only after this step.</li>
<li>Turn J1 by hand counter-clockwise (seen from above) until it stops on its pad, and tape it there.</li>
<li>Put epoxy on the lower half of the Q01 socket only. Put Q01 onto the J1 tube with the engraved line on the hub over
the arrow on the top plate.</li>
<li>Place one jig pad under the L1 centre line towards J2, and the other two at the thirds.</li>
<li>Counterweight: fill a freezer bag with coins, {M['MiiCwLo']}–{M['MiiCwHi']} g, rolled to at most {M['MiiBagH']} cm
tall. Hang it on a 3 cm string loop round the stage-2 jack screw's head. Adjust until a strip of paper is pinched under
each pad. Cure overnight.</li>
<li>Next day: tie the bundle in the tie block Q18 in the hub chamber. Then fit the duct lid Q17 and the hub cover
Q19.</li></ol>""",
              fig(("17_hub.png", "The finished L1 with lid and hub cover"))))
S.append(step(18, "Tension and first test", f"""<ol>
<li>Tension each stage with its fork T04 (handle S1 or S2). Push the tine whose number you wrote on that spring down
over it. Turn the jack screw until that tine just slides in and the next one does not. Do stage 1 first, then stage 2,
then stage 1 again.</li>
<li>Turn J2 by hand through its whole range: no rubbing, the belts stay on their pulleys, both stops land on their
pads.</li>
<li>The home switch clicks near the low stop (J2 between 10 and 19°) and nowhere else.</li>
<li>Run the first powered test with the firmware current limit. Never do a stall test.</li></ol>""",
              fig(("00_tail.png", "Tail drive: both jack screws at the tail"))))

nav = "".join(f'<a href="#step-{i}"{" class=t" if i >= TUBE_FROM else ""}>{i}</a>' for i in range(1, 19))
HTML = f"""<title>Elbow Assembly Guide</title>
{FONTS}
{CSS}
{EXTRA_CSS}
<div class="wrap">
<header class="hero">
  <span class="eyebrow">GoArm · module 2 · L1 and J2</span>
  <h1>Elbow assembly guide</h1>
  <p class="lead">The upper arm L1, the elbow joint J2, and the tail drive behind J1 that turns J2. 18 steps with six
  glue sessions; each needs a night to cure.</p>
  <div class="legend"><span style="--c: var(--printed)">printed part, new in this step</span><span style="--c: var(--steel)">bought part, new</span>
  <span style="--c: var(--accent)">screws, new</span><span style="--c: var(--brass)">heat-set inserts</span><span style="--c: #c9c9c9">already mounted</span></div>
</header>
{fig(("00_overview.png", "Finished module 2"), ("00_tail.png", "The tail drive behind J1"))}

<section class="split"><span class="eyebrow">Tubes still on their way?</span>
<p><b>Steps 1–7 need no aluminium tube:</b> inserts, springs, the rotor's lower ring, the pulley pair on the bench, the
spring cassette, the motor on its bracket and the L1 rail. Everything heavier waits until the J2 axis is glued in the
fixture (step 9), so the frame balances the way the fixture expects.</p>
<p>Steps 8–18 (marked "needs the tube") need the Ø20 × 1.5 tube (two spars of {M['MiiSpar']} mm) and the Ø25 × 2 tube
({M['MiiTube']} mm). Step 17 also needs the finished base.</p></section>

<section class="sectionhead"><span class="eyebrow">Parts tray</span><h2>Screws, drawn to scale</h2>
<p class="lead">{n_screws} screws, plus the two jack screws and the temporary cassette screws listed in their steps.
Lengths are measured under the head. Each card says how much thread grips and which other lengths also fit, all checked
in the CAD.</p></section>
<div class="tray">{screw_cards(order)}</div>

<section class="sectionhead"><span class="eyebrow">Before you start</span><h2>Tools and supplies</h2></section>
<ul class="tools">
<li>Soldering iron with the insert tip</li><li>Hex keys 1.3, 2, 2.5 mm</li><li>2-part paste epoxy, isopropanol, cloth</li>
<li>400 grit sandpaper, warm water</li><li>Kitchen scale, 0.5 l bottle, string, freezer bag, coins</li><li>Fixture T02, T03 and the 40 × 5 bar; forks T04</li>
<li>Masking tape, paint pen, rubber band</li><li>Medium thread locker</li><li>{n_ins} × M3 heat-set inserts</li></ul>

<nav class="steps" aria-label="Steps">{nav}</nav>
{"".join(S[:TUBE_FROM - 1])}
<section class="sectionhead"><span class="eyebrow">Needs the tubes</span><h2>When the aluminium tubes have arrived</h2></section>
{"".join(S[TUBE_FROM - 1:])}
<footer>Generated from the CAD (hardware/2_elbow/build_assembly.py: every screw checked for thread length, fit and clearance
over the J2 range). Something does not fit? Send a photo and the part name; reprints are fine.</footer>
</div>
{script('elbow-guide-done')}
"""
publish("elbow_assembly", HTML, [("Send a photo and the part name; reprints are fine.",
                                  "Open an issue with a photo and the part name; reprinting a part is cheap."),
                                 ("from your kit", "from a button-head assortment")])
print(f"docs/guides/2_elbow/index.html: {len(HTML) // 1024} kB, {len(order)} screw types, {n_screws} screws")
