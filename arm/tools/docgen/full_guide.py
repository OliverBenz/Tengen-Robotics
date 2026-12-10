"""The whole-robot assembly guide in one page: docs/guides/full/index.html.
Run: python3 tools/docgen/full_guide.py. Regenerates each module guide (base, elbow, L2 tubes, head, tray), then takes each
one's body as a chapter: ids, step links and done-boxes get a module prefix, pictures point at the module's own img/ folder
(../<module>/img/). Hero pictures from hardware/system/render_assembly.py."""
import os
import re
import runpy
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from guidelib import ROOT, CSS, EXTRA_CSS, FONTS  # noqa: E402

CHAPTERS = [  # key, guide folder, generator, title, one line
    ("m1", "1_base", "base_guide.py", "Base and J1", "Shell, plate, J1 joint and the drive deck below the plate."),
    ("m5", "5_electronics", "tray_guide.py", "Electronics tray", "Controller, power boards and vacuum parts in the base's right bay."),
    ("m2", "2_elbow", "elbow_guide.py", "L1 and the J2 elbow", "The first link, the J2 joint and its drive on the J1 rotor."),
    ("m4", "4_head", "head_guide.py", "Z head (CUM)", "Rail, pancake motor, belt and the spring-buffered cup."),
    ("m3", "3_forearm", "l2_guide.py", "L2 tubes", "Two glued tubes join the head to the elbow."),
]


def chapter(no, key, folder, title, line, public):
    src = open(os.path.join(ROOT, "docs", "guides", folder, "index.html")).read()
    body = src[src.index('<div class="wrap">') + len('<div class="wrap">'):src.rindex("</div>", 0, src.index("<script>"))]
    body = re.sub(r'id="(step|chk)-(\d+)"', rf'id="{key}-\1-\2"', body)
    body = body.replace('href="#step-', f'href="#{key}-step-')
    body = re.sub(r'data-step="(\d+)"', rf'data-step="{key}-step-\1"', body)
    body = body.replace('src="img/', f'src="../{folder}/img/')
    body = re.sub(r"<h1>.*?</h1>", f'<h2 class="ch">Chapter {no} · {title}</h2>', body, count=1, flags=re.S)
    body = body.replace('<footer>', '<p class="chfoot">').replace('</footer>', '</p>')
    return f'<section class="chapter" id="{key}">{body}<p class="chfoot"><a href="#top">↑ contents</a> · standalone page: <a href="../{folder}/index.html">{folder}</a></p></section>'


EXTRA = """<style>
.chapter { display: grid; gap: 28px; padding-top: 40px; border-top: 2px solid var(--line); }
h2.ch { font: 700 clamp(28px, 5vw, 44px)/1.1 var(--f-head); margin: 0; }
.toc { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 12px; }
.toc a { display: grid; gap: 4px; padding: 14px 16px; border: 1px solid var(--line); border-radius: 12px; background: var(--panel); color: var(--fg); text-decoration: none; }
.toc a b { font: 600 13px/1 var(--f-mono); color: var(--accent); }
.toc a:hover { border-color: var(--accent); }
.chfoot { font-size: 13px; color: var(--muted); }
.order { font-size: 15px; }
</style>"""
SCRIPT = """<script>
(function () {
  var KEY = "goarm-guide-done", state = {};
  try { state = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { state = {}; }
  function mark() { document.querySelectorAll("nav.steps a").forEach(function (a) { a.classList.toggle("ok", !!state[a.getAttribute("href").slice(1)]); }); }
  document.querySelectorAll(".done input").forEach(function (box) {
    box.checked = !!state[box.dataset.step];
    box.addEventListener("change", function () { state[box.dataset.step] = box.checked; try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} mark(); });
  });
  mark();
})();
</script>"""


def page(public):
    toc = "".join(f'<a href="#{k}"><b>Chapter {i} · module {k[1]}</b><span>{t}</span><small>{ln}</small></a>'
                  for i, (k, f, g, t, ln) in enumerate(CHAPTERS, 1))
    chs = "".join(chapter(i, k, f, t, ln, public) for i, (k, f, g, t, ln) in enumerate(CHAPTERS, 1))
    img = "img/system/"
    return f"""<title>GoArm Assembly Guide</title>
{FONTS}
{CSS}
{EXTRA_CSS}
{EXTRA}
<div class="wrap" id="top">
<header class="hero">
  <span class="eyebrow">GoArm · the whole robot</span>
  <h1>Assembly guide</h1>
  <p class="lead">Every module in build order. Each step shows its screws drawn to scale and pictures from the CAD. Every
  screw, washer, nut and insert in these pictures sits in one assembly model, checked for thread length and clearance,
  and every module was checked against the others.</p>
</header>
<div class="figs"><figure><img src="{img}hero_iso.png" alt="The robot at the board with trays and bins" width="1600" height="1200"><figcaption>At the board, with the stone trays and bins</figcaption></figure>
<figure><img src="{img}hero_robot.png" alt="The robot" width="1600" height="1200"><figcaption>Base green, elbow blue, head orange</figcaption></figure></div>
<div class="figs four"><figure><img src="{img}hero_side.png" alt="Side view" loading="lazy" width="1600" height="1200"><figcaption>From the side</figcaption></figure>
<figure><img src="{img}hero_top.png" alt="Top view" loading="lazy" width="1600" height="1200"><figcaption>From above</figcaption></figure>
<figure><img src="{img}detail_elbow.png" alt="J2 elbow" loading="lazy" width="1600" height="1200"><figcaption>J2 elbow</figcaption></figure>
<figure><img src="{img}detail_tail.png" alt="J2 drive" loading="lazy" width="1600" height="1200"><figcaption>J2 drive on L1's tail</figcaption></figure>
<figure><img src="{img}detail_head.png" alt="Head" loading="lazy" width="1600" height="1200"><figcaption>Z head</figcaption></figure>
<figure><img src="{img}detail_base_xray.png" alt="Base see-through" loading="lazy" width="1600" height="1200"><figcaption>Base, see-through: deck and tray</figcaption></figure></div>
<section class="sectionhead"><span class="eyebrow">Contents</span><h2>Five chapters</h2>
<p class="order">Build the chapters in this order. You can build the head (chapter 4) any time on the bench. The L2
tubes (chapter 5) are glued last, once the elbow stands on the base. The stone trays (module 6) follow in a later
release.</p></section>
<nav class="toc">{toc}</nav>
{chs}
<footer>Generated from the CAD: hardware/system/build_assembly.py (whole robot) and each module's build_*_assembly.py.</footer>
</div>
{SCRIPT}
"""


for k, f, g, t, ln in CHAPTERS:
    runpy.run_path(os.path.join(HERE, g), run_name="__main__")
out = os.path.join(ROOT, "docs", "guides", "full")
os.makedirs(os.path.join(out, "img"), exist_ok=True)
open(os.path.join(out, "index.html"), "w").write(page(True))
print("docs/guides/full written:", os.path.getsize(os.path.join(out, "index.html")) // 1024, "kB")
