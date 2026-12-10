#!/usr/bin/env python3
"""docs/guides/1_base/index.html: the base (module 1, J1 + drive deck) assembly guide (generated, do not edit by hand).

Screws, counts, thread lengths and the lengths that also work come from hardware/1_base/assembly_hardware.json
(build_assembly.py), which parts may go on before the Ø25 tube from the same file; the pictures from
hardware/1_base/render_assembly_steps.py.
The page style is shared with the head guide (read from head_guide.py). Re-run after any of them:
    python3 tools/docgen/base_guide.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guidelib import (ROOT, CSS, EXTRA_CSS, FONTS, script, groups_of, chips_for as _chips, screw_cards, chip, fig, stack_svg,  # noqa: E402
                      step as _step, publish)

HW = json.load(open(os.path.join(ROOT, "hardware", "1_base", "assembly_hardware.json")))
TUBE_FROM = 12                                     # steps from here on need the Ø25 aluminium tube

order = groups_of(HW["screws"])


def chips_for(step_no):
    return _chips(order, step_no)


def step(no, *a, **k):
    return _step(no, *a, tube=no >= TUBE_FROM, **k)


ins = HW["inserts"]
n_ins = sum(sum(d.values()) for d in ins.values())
ins_rows = "".join(f'<tr><td>{p}</td><td>{", ".join(f"{n} × {m}" for m, n in sorted(d.items()))}</td><td>{w}</td></tr>' for p, d, w in [
    ("P01 top plate", ins["P01"], "3 × M4 from the top, round the big hole (housing). 7 × M3 from the underside, in a row (rail)"),
    ("P02 base shell", ins["P02"], "9 × M4 in the tops of the posts (plate screws)"),
    ("P16 stop block", ins["P16"], "2 × M4 in the top face of the two ears, 2 × M3 in the bottom of the anchor ear"),
    ("P05b cage", ins["P05b"], "2 × M3 in the wall where the foot goes"),
    ("P07 switch bracket", ins["P07"], "2 × M3 in its top face")])
leg_h, tube_L = HW["leg_h"], HW["tube_L"]
pre = ", ".join(HW["before_tube"])

n_screws = sum(g["n"] for g in order)

S = []
S.append(step(1, "Heat-set inserts", f"""<p>Fit all {n_ins} brass inserts first, while the parts are still bare. A
heat-set insert is a small threaded brass sleeve that you melt into a printed hole. Use a soldering iron with an insert
tip at about 230 °C (M4: 240 °C).</p><ol>
<li>Set the insert on the hole.</li><li>Let it sink under its own weight plus a light push. Stop when it is flush.</li>
<li>Press it level with a flat tool for a few seconds while it cools.</li></ol>
<div class="tablewrap"><table><thead><tr><th>Part</th><th>Inserts</th><th>Where</th></tr></thead><tbody>{ins_rows}</tbody></table></div>""",
              fig(("01_inserts_P01_top.png", "P01 from the top: 3 × M4 for the housing"), ("01_inserts_P01_below.png", "P01 from below: 7 × M3 for the rail"),
                  ("01_inserts_P02.png", "P02: 9 × M4 in the post tops"), ("01_inserts_small.png", "P16, P05b, P07 (seen from below)"), cls="four"),
              tip="Insert went in crooked? Heat it again and pull it out with the iron. Or leave it: "
                  "the screw still finds its way in."))
S.append(step(2, "Housing into the plate", """<ol><li>Push the three short brass sleeves (5 mm) into the holes of the
housing flange.</li>
<li>Put the housing P10 into the top plate from above. It only fits one way round.</li>
<li>Screw it down with 3 flanged M4 × 12, a washer under each, into the plate's M4 inserts. Tighten them snug only:
firm, not hard.</li></ol>""",
              fig(("02_housing.png", "Housing in the plate, 3 screws through the sleeves")), chips_for(2) + chip("brass sleeve 5 mm", 3),
              tip="The sleeves carry the clamping force, so the plastic flange is not squeezed. "
                  "They should sit flush with the flange top or a hair below it."))
S.append(step(3, "Sand the rotor's upper band warm", """<p>The rotor P03 prints its upper bearing band (the plain one,
above the thread) slightly too big on purpose. You sand it down until the upper 6807 bearing ring just fits.</p><ol>
<li>Dip the rotor in warm tap water (about 35 °C) for 2 minutes.</li>
<li>Within 20 s, try the upper 6807 ring on the band.</li>
<li>Sand the band evenly with 400 grit. Turn the rotor, not the paper.</li>
<li>Dip and try again.</li></ol>
<p>Stop when the ring <b>just slides on by hand and does not rock</b>. This takes about 25 minutes. Because you sanded
it warm, the ring will still slide on in a cold room instead of locking.</p>""",
              fig(("03_rotor.png", "Rotor P03: sand the plain band just above the thread")),
              tip="You only need the printed rotor and one 6807 for this. The tube is not needed yet."))
S.append(step(4, "Spring cassette", """<ol><li>Push the 3 square nuts (DIN 562 M3) into the side slots of the pusher
ring P17.</li>
<li>Stand the 10 preload springs in its pockets.</li>
<li>Lay the spring plate P19 on top. It is keyed and only fits one way.</li>
<li>Put the 3 split clips P22 between plate and pusher. Pull the stack down onto them with the 3 M3 × 16 screws, a
little at a time on each.</li></ol>
<p>The cassette is now one piece and the springs cannot fall out. Keep it in a bag until step 13.</p>""",
              fig(("04_cassette.png", "Spring cassette: pusher, springs, spring plate")),
              chip("M3 × 16", 3, "temporary, kept for J2") + chip("DIN 562 M3 square nut", 3) + chip("P22 split clip", 3)))
S.append(step(5, "Tension knobs", """<ol><li>Drop an M4 hex nut into the hex pocket of each knob P23.</li>
<li>Screw an M4 rod (55 mm) in until its end is flush with the knob's outer face.</li>
<li>Put a drop of epoxy on the nut. Lay both knobs flat to cure.</li></ol>""",
              fig(("05_knob.png", "Knob with its nut and the 55 mm rod")), chip("M4 rod 55 mm", 2) + chip("M4 hex nut", 2),
              tip="Without the glue the knob spins on the rod and cannot pull."))
S.append(step(6, "Upper outer ring (glue evening 1)", """<ol><li>Stand the plate upright on two blocks about 100 mm
high.</li>
<li>Put a thin film of epoxy on the <b>entry half</b> of the housing's upper bore (the half the bearing enters
first).</li>
<li>Put the upper 6807 in. Press it down evenly with a finger until it sits on the web (the ledge inside the bore).</li>
<li>Check both seals and wipe them clean with isopropanol. Turn the ring a few times.</li></ol>
<p><b>Glue rules, for every glue joint in this guide:</b></p><ul>
<li>Use 2-part structural paste epoxy: non-sag, with a pot life (working time) of 60 min or more.</li>
<li>Degrease both faces with isopropanol first.</li>
<li>Glue goes only on the entry half, as a thin film.</li>
<li>Wipe the bearing seals after every joint. A glued seal ruins the bearing, and because the ring is glued in, the part
too.</li></ul>""",
              fig(("06_upper_ring.png", "Upper 6807 in the housing (plate upright)"))))
S.append(step(7, "Deck glue (same evening)", """<ol><li>Glue the upper 608 bearing into the bore of the cage arm (P05b),
and the lower 608 into the foot (P05c). Glue on the entry half; press each ring onto its shoulder.</li>
<li>Lay the cage <b>upside down</b> (posts down) while it cures, so the ring rests on its shoulder. Wipe the seals.</li>
<li>Put a strip of packing tape over the rim of the setting cup P24. Stand the Ø8 shaft in the cup.</li>
<li>Put glue on the top 3 mm of the pulley pair's bore only. Slide the pair down the shaft until it sits on the taped
rim.</li>
<li>Wipe the shaft below the pair clean. Cure overnight.</li></ol>""",
              fig(("07_deck_glue.png", "Cage and foot with their 608s, pulley pair on the shaft"))))
S.append(step(8, "Lower outer ring (glue evening 2)", """<ol><li>Turn the plate upside down on the blocks.</li>
<li>Put glue on the entry half of the housing's lower bore.</li>
<li>Put the lower 6807 in and press it evenly onto the web.</li>
<li>Wipe the seals, turn the ring, and let it cure overnight.</li></ol>
<p>This is why the two rings take two evenings: each ring must rest on the web while it cures. So the plate is upright
for one ring and upside down for the other.</p>""",
              fig(("08_lower_ring.png", "Lower 6807 from below (plate upside down)"))))
S.append(step(9, "Stop block and rubber pads", f"""<ol><li>Lay the plate the right way up on the blocks.</li>
<li>Hold the stop block P16 under the plate. Screw it on from above with 2 × M4 × 20, a washer under each, into its M4
inserts.</li>
<li>Rubber pads: push each pin 7 mm into the pad's back face. The 5 mm that stay out go into the hole in the pocket
floor.</li>
<li>Press the pads into their pockets on both stop faces.</li></ol>""",
              fig(("09_stops.png", "Stop block with its two pads under the plate (seen from below)")), chips_for(9),
              tip="It is safe to fit the stop block before the rotor: "
                  "the CAD checked that the rotor still goes up past it in step 13."))
S.append(step(10, "Rail and motor hanger", """<p>Lay the plate upside down on the blocks. All deck work happens on its
underside.</p>
<p><b>Rail:</b> lay the MGN9 linear rail on the row of M3 inserts. Screw it down with 7 × M3 × 8, sliding the carriages
along to reach each hole. Snug, not tight.</p>
<p><b>Motor hanger:</b> screw the hanger P06 onto the carriage <b>farther from the J1 hole</b> with 4 × M3 × 5 socket
heads. The cage goes on the other carriage later (step 15).</p>""",
              fig(("10_rail_hanger.png", "Rail, both carriages, motor hanger (from below)")), chips_for(10),
              warn="The carriages must never leave the rail. "
                   "A carriage that slides off its rail drops its balls and is scrap. "
                   "Keep a piece of tape across both rail ends.",
              tip="Use the 5 mm screws on the carriages. Their threads are only about 3 mm deep, "
                  "so a longer screw hits bottom before it clamps."))
S.append(step(11, "Clamp lugs on the shell", """<ol><li>Push the 4 short brass sleeves (3 mm) into the lug holes of the
shell wall P02.</li>
<li>Hold a lug P08 against the outside of the shell.</li>
<li>Each screw gets a small washer (DIN 125) under the head, then goes through lug and wall. Inside the shell, add a
wide washer (DIN 9021) and a nylock nut (a lock nut with a nylon ring).</li>
<li>Tighten until the lug sits firm.</li></ol>
<div class="diagrams">""" + stack_svg([("head", 2.2, "d-screw"), ("washer", 0.8, "d-washer"), ("lug 6", 6.0, "d-printed"), ("wall + sleeve", 3.2, "d-printed"),
                                       ("wide washer", 1.0, "d-washer"), ("nylock", 5.0, "d-screw")], "One lug screw, cut through") + "</div>",
              fig(("11_lugs.png", "Shell with both lugs")), chips_for(11) + chip("brass sleeve 3 mm", 4) + chip("DIN 985 M4 nylock", 4),
              tip="You can do the shell any time. It waits for the plate until step 18."))
S.append(step(12, "Tube into the rotor (glue evening 3)", f"""<ol><li>Hold the rotor hub end up.</li>
<li>Put glue only on the last 30 mm of the {tube_L:g} mm tube (the end that goes in last).</li>
<li>Push the tube in from the hub end, dry end first, until the glued end is flush with the hub face. This way the glue
only passes through the pulley band and never through the sanded upper band.</li>
<li>Stand the rotor hub down on a piece of packing tape. Wipe off any glue at the hub. Cure overnight.</li></ol>""",
              fig(("12_tube_rotor.png", "The Ø25 tube in the rotor"))))
S.append(step(13, "Rotor in, cassette and collar nut (glue evening 4)", f"""<ol>
<li>Stand the rotor hub-down on the table. <b>Loop the 310 belt (15 mm wide) round its 120T band now.</b> It cannot go
on later.</li>
<li>Stand the three legs P28 ({leg_h:g} mm) around it, about where the plate corners will be.</li>
<li>Lightly grease the bore of the upper 6807's inner ring. That ring floats (it is not glued).</li>
<li>Epoxy on the entry half of the rotor's <b>lower</b> band only. Keep the sanded upper band clean.</li>
<li>Turn the rotor so its dog (the stop lug on the rotor) points away from the stop block.</li>
<li>Lower the plate, with the stop block, rail and hanger on it, straight down over the rotor until it rests on the
legs. The legs are 1 mm short, so the plate's weight seats the lower bearing on the hub.</li>
<li>Within the pot life, drop the spring cassette over the collar.</li>
<li>Grease the thread and screw the collar nut P20 on by hand <b>until it touches the spring plate</b>. Stop there.</li>
<li>Loosen the 3 cassette screws <b>half a turn each in turn</b> until they are slack, then take screws and clips
out.</li>
<li>Turn the nut the last quarter turn or so until it is <b>flush with the collar top</b>. Use the spanner P21 if
needed, with at most a firm hand. The nut's position sets the preload, not the force you use.</li>
<li>Draw a paint-pen line across nut and collar. Turn the rotor a few times. Let it cure overnight with the plate on the
legs.</li></ol>""",
              fig(("13_rotor_in.png", "Rotor up into the housing, 310 belt on its pulley"), ("13_nut.png", "Cassette and collar nut on top")),
              tip="Check: the rotor turns smoothly and does not rock, the nut is flush and marked, "
                  "the 310 belt is on, and the seals are clean."))
S.append(step(14, "Home switch and bundle anchor", """<ol><li>Take the plate off the legs and lay it the right way up on
the blocks.</li>
<li>Screw the micro switch to its bracket P07 with 2 × M2 × 12. They cut their own thread in the bracket.</li>
<li>Hold the bracket under the plate and screw it on from above with 2 × M3 × 20.</li>
<li>Turn the plate upside down. Screw the bundle anchor P18 onto the stop block with 2 × M3 × 8.</li></ol>""",
              fig(("14_switch_anchor.png", "Switch bracket and bundle anchor (from below)")), chips_for(14),
              tip="These two parts hang lower than the rotor or sit in its path, "
                  "so they go on only after the rotor is in."))
S.append(step(15, "Cage and motor", """<ol><li>Screw the cage P05b, with its glued 608, onto the carriage nearer the J1
hole: 4 × M3 × 5 socket heads.</li>
<li>Put the motor into the hanger, connector toward the plug bay. Screw it on with 4 × M3 × 6 socket heads.</li>
<li>Slide the 20T pulley on, <b>hub toward the motor</b>, until its outer face is flush with the shaft end.</li>
<li>Tighten the set screw on the flat of the shaft, with a drop of medium thread locker.</li></ol>""",
              fig(("15_cage_motor.png", "Cage on the near carriage, motor in the hanger")), chips_for(15)))
S.append(step(16, "Pulley pair, belts and foot (glue evening 5)", """<ol>
<li>Take the shaft with its glued pulley pair. Put the 310 loop coming from the rotor onto the 30T band, and the 240
belt onto the 90T band.</li>
<li>Put glue on the top 3 mm of the shaft only. Push the shaft into the cage's upper 608 until the pair's small spacer
touches the bearing's inner ring.</li>
<li>Put the M8 washer on the free shaft end.</li>
<li>Slide the foot P05c, with its 608, onto the free shaft end and screw it to the cage wall with 2 × M3 × 10.</li>
<li>Turn the pair a few times by hand; it must turn freely. Cure overnight.</li></ol>""",
              fig(("16_shaft_belts_foot.png", "Pulley pair between the cage and the foot, both belts")), chips_for(16)))
S.append(step(17, "Tension the belts", """<ol>
<li>Lay the plate the right way up. For each slide: put a DIN 562 M4 square nut into the slide's post. Put the wide
washer and the tension spring on the knob's rod. Screw the rod through the plate into the nut. Leave the springs loose
for now.</li>
<li><b>240 belt onto the motor pulley:</b> push the hanger to its slack end. Lay the belt on the 20T's edge and turn the
motor shaft by hand, so the belt walks over the flange. Never pry it on with a screwdriver.</li>
<li><b>Set the tension:</b> each spring has a step pair written on its tape. Turn the knob until step <i>n</i> slips
between the washer and the spring seat and step <i>n+1</i> does not. Do stage 1 (hanger, 240 belt) first, then stage 2
(cage, 310 belt), then check stage 1 again.</li>
<li>Look along the 240 belt: it must run centred on both pulleys. If not, move the motor pulley on its
shaft.</li></ol>""",
              fig(("17_tension.png", "Knobs, springs and square nuts on both slides")),
              chip("DIN 562 M4 square nut", 2) + chip("DIN 9021 M4 washer", 2) + chip("tension spring", 2)))
S.append(step(18, "Close the base", """<ol>
<li>Ballast: lay about 1 kg of steel offcuts flat on the shell floor, away from the area under the deck. Fix them with
tape or hot glue.</li>
<li>Push the 9 long brass sleeves (15 mm) into the plate's corner holes.</li>
<li>Lower the plate with everything on it onto the shell. Screw it down with 9 × M4 × 20 and wide washers into the shell
inserts. Tighten crosswise, snug.</li>
<li>Plug the motor cable in from above: reach into the plug bay beside the motor and push the plug sideways onto the
connector.</li>
<li>Clamp the base to the table with the two C-clamps on the lugs. Keep 21 cm free behind the base at arm
height.</li></ol>""",
              fig(("18_closed.png", "The finished base")), chips_for(18) + chip("brass sleeve 15 mm", 9),
              tip="To service it later, "
                  "take out the 9 plate screws and lift the plate off with the joint and the deck."))

nav = "".join(f'<a href="#step-{i}"{" class=t" if i >= TUBE_FROM else ""}>{i}</a>' for i in range(1, 19))
HTML = f"""<title>Base Assembly Guide</title>
{FONTS}
{CSS}
{EXTRA_CSS}
<div class="wrap">
<header class="hero">
  <span class="eyebrow">GoArm · module 1 · base and J1</span>
  <h1>Base assembly guide</h1>
  <p class="lead">The base holds the J1 joint (the shoulder) and the drive deck below the plate. 18 steps over about six
  evenings; most of the waiting is glue curing overnight.</p>
  <div class="legend"><span style="--c: var(--printed)">printed part, new in this step</span><span style="--c: var(--steel)">bought part, new</span>
  <span style="--c: var(--accent)">screws, washers, nuts, new</span><span style="--c: var(--brass)">heat-set inserts and brass sleeves</span><span style="--c: #c9c9c9">already mounted</span></div>
</header>
{fig(("00_overview_top.png", "Finished base from above"), ("00_overview_below.png", "Plate, joint and deck from below"))}

<section class="split"><span class="eyebrow">Tube still on its way?</span>
<p><b>Steps 1–11 need no aluminium tube.</b> They include both bearing rings, the deck glue, the stop block, the rail
with the motor hanger and the clamp lugs. The CAD checked which parts may go on before the rotor: {pre}. Everything else
either sits in the rotor's path or hangs below the rotor's bottom while the plate rests on its legs in step 13.</p>
<p>Steps 12–18 (marked "needs the tube") follow when the Ø25 × 2 tube arrives. Cut it to {tube_L:g} mm.</p></section>

<section class="sectionhead"><span class="eyebrow">Parts tray</span><h2>Screws, drawn to scale</h2>
<p class="lead">{n_screws} screws. Lengths are measured under the head. Each card says how much thread grips and which
other lengths also fit. All of this was checked in the CAD.</p></section>
<div class="tray">{screw_cards(order)}</div>

<section class="sectionhead"><span class="eyebrow">Before you start</span><h2>Tools and supplies</h2></section>
<ul class="tools">
<li>Soldering iron with the insert tip</li><li>Hex keys 1.3, 2, 2.5 mm</li><li>2-part paste epoxy, isopropanol, cloth</li>
<li>400 grit sandpaper, warm water</li><li>Two blocks about 100 mm high</li><li>Packing tape, paint pen</li>
<li>Medium thread locker</li><li>{n_ins} heat-set inserts ({sum(d.get('M3', 0) for d in ins.values())} × M3, {sum(d.get('M4', 0) for d in ins.values())} × M4)</li>
<li>Brass tube 6 × 0.5 cut to sleeves: 3 × 5 mm, 4 × 3 mm, 9 × 15 mm</li></ul>

<nav class="steps" aria-label="Steps">{nav}</nav>
{"".join(S[:TUBE_FROM - 1])}
<section class="sectionhead"><span class="eyebrow">Needs the tube</span><h2>When the Ø25 aluminium tube has arrived</h2></section>
{"".join(S[TUBE_FROM - 1:])}
<section class="sectionhead"><span class="eyebrow">Before the first power-up</span><h2>Checks by hand</h2>
<ul class="tools">
<li>The rotor turns by hand over its whole range, pad to pad, with an even feel and no rough spot.</li>
<li>It does not rock: hold the tube top and push sideways. You should feel nothing move.</li>
<li>Each rubber pad meets the rotor's stop dog squarely. Turning toward the −60° pad, the cam clicks the home switch before
the rotor reaches the pad.</li>
<li>The base does not move on the table when you turn the rotor hard against a pad.</li></ul>
<p class="lead">First motor run: home at 30 % motor current and at most 20°/s, so a stall on a pad cannot overload a
belt. Home ten times. The firmware learns the switch position, so never move the switch by hand to improve it. Then move
slowly to just short of each pad and back. Never stall the motor against a pad on purpose: the pads are sized for an
accident, not a habit. After the first day of running, look for black dust under the belts. It means a belt rubs on a
flange.</p></section>
<footer>Generated from the CAD (hardware/1_base/build_assembly.py: every screw checked for thread length, fit and clearance
over the full J1 range). Something does not fit? Send a photo and the part name; reprints are fine.</footer>
</div>
{script('base-guide-done')}
"""
publish("base_assembly", HTML, [("Send a photo and the part name; reprints are fine.",
                                 "Open an issue with a photo and the part name; reprinting a part is cheap."),
                                ("from your kit", "from a button-head assortment")])
print(f"docs/guides/1_base/index.html: {len(HTML) // 1024} kB, {len(order)} screw types, {n_screws} screws")
