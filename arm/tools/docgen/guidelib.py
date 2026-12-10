"""Shared pieces of the generated HTML assembly guides (base_guide.py, elbow_guide.py): page style (from head_guide.py),
done-checkbox script, to-scale screw drawings, chips, figures, stack diagrams, step cards, publishing to docs/guides/."""
import os
import shutil
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_src = open(os.path.join(ROOT, "tools", "docgen", "head_guide.py")).read()
CSS = _src[_src.index("<style>"):_src.index("</style>") + 8].replace("{{", "{").replace("}}", "}")
EXTRA_CSS = """<style>
.badge { font: 600 12px/1 var(--f-mono); color: var(--fg); background: var(--panel); border: 1px dashed var(--muted); border-radius: 999px; padding: 6px 10px; white-space: nowrap; }
.step.tube { border-left: 4px solid var(--steel); }
nav.steps a.t { border-style: dashed; }
.warn { font-size: 14.5px; border-left: 3px solid #c0392b; padding: 4px 0 4px 12px; font-weight: 600; }
.split { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 16px 20px; display: grid; gap: 8px; }
@media (max-width: 560px) { .step header { flex-wrap: wrap; } }
</style>"""
FONTS = ('<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600&family=Space+Grotesk:wght@500;700&display=swap">')


def script(key):
    return _src[_src.index("<script>"):_src.index("</script>") + 9].replace("{{", "{").replace("}}", "}").replace("cum-guide-done", key)


HEAD = {("button", 2): (3.5, 1.1, 1.3), ("button", 3): (5.7, 1.65, 2.0), ("button", 4): (7.6, 2.2, 2.5),
        ("socket", 3): (5.5, 3.0, 2.5), ("flanged", 4): (9.4, 2.2, 2.5)}
PITCH = {2: 0.4, 3: 0.5, 4: 0.7}
KIND = {"button": "button head (ISO 7380)", "socket": "socket head (ISO 4762)", "flanged": "flanged button head (ISO 7380-2)"}

def screw_svg(kind, m, L, scale=6.0, max_len=22.0):
    """Side view to scale: head on the left, shank with thread lines, length (under the head) dimensioned."""
    dk, k, key = HEAD[(kind, m)]
    pad = 10
    w = (k + max_len) * scale + 2 * pad + 4
    h = dk * scale + 34
    cy = pad + dk * scale / 2
    x0, hx1, r = pad, pad + k * scale, dk * scale / 2
    p = []
    if kind == "socket":
        p.append(f'<rect class="sc-head" x="{x0}" y="{cy - r:.1f}" width="{k * scale:.1f}" height="{2 * r:.1f}" rx="2"/>')
    elif kind == "flanged":
        bh = 7.6 * scale / 2
        p.append(f'<rect class="sc-head" x="{hx1 - 0.6 * scale:.1f}" y="{cy - r:.1f}" width="{0.6 * scale:.1f}" height="{2 * r:.1f}" rx="1"/>')
        p.append(f'<path class="sc-head" d="M{hx1 - 0.6 * scale:.1f},{cy - bh:.1f} L{hx1 - 0.6 * scale:.1f},{cy + bh:.1f} '
                 f'Q{x0 - 0.2 * k * scale:.1f},{cy + bh:.1f} {x0:.1f},{cy:.1f} Q{x0 - 0.2 * k * scale:.1f},{cy - bh:.1f} {hx1 - 0.6 * scale:.1f},{cy - bh:.1f} Z"/>')
    else:
        p.append(f'<path class="sc-head" d="M{hx1:.1f},{cy - r:.1f} L{hx1:.1f},{cy + r:.1f} Q{x0 - 0.2 * k * scale:.1f},{cy + r:.1f} {x0:.1f},{cy:.1f} '
                 f'Q{x0 - 0.2 * k * scale:.1f},{cy - r:.1f} {hx1:.1f},{cy - r:.1f} Z"/>')
    p.append(f'<rect class="sc-key" x="{x0 + 0.1 * k * scale:.1f}" y="{cy - key * scale / 2:.1f}" width="{0.55 * k * scale:.1f}" height="{key * scale:.1f}" rx="1"/>')
    sx1, rr = hx1 + L * scale, m * scale / 2
    p.append(f'<rect class="sc-shank" x="{hx1:.1f}" y="{cy - rr:.1f}" width="{L * scale:.1f}" height="{2 * rr:.1f}" rx="1.2"/>')
    x = hx1 + 0.6 * scale
    while x < sx1 - 2:
        p.append(f'<line class="sc-thread" x1="{x:.1f}" y1="{cy - rr:.1f}" x2="{x + PITCH[m] * scale * 0.5:.1f}" y2="{cy + rr:.1f}"/>')
        x += PITCH[m] * scale * 1.6
    yd = cy + r + 12
    p.append(f'<line class="sc-dim" x1="{hx1:.1f}" y1="{yd:.1f}" x2="{sx1:.1f}" y2="{yd:.1f}"/>')
    for xx in (hx1, sx1):
        p.append(f'<line class="sc-dim" x1="{xx:.1f}" y1="{yd - 5:.1f}" x2="{xx:.1f}" y2="{yd + 5:.1f}"/>')
    p.append(f'<text class="sc-dimtxt" x="{(hx1 + sx1) / 2:.1f}" y="{yd + 15:.1f}">{L:g} mm</text>')
    return (f'<svg class="screw" viewBox="0 0 {w:.0f} {h + 6:.0f}" width="{w:.0f}" role="img" aria-label="M{m} × {L:g} {KIND[kind]}">'
            + "".join(p) + "</svg>")


def chip(txt, n, extra=""):
    return f'<span class="chip"><b>{n} ×</b> {txt}' + (f' <i>{extra}</i>' if extra else "") + "</span>"


def groups_of(screws):
    """Screws grouped by (kind, size, length, use), sorted by step."""
    groups = OrderedDict()
    for s in screws:
        g = groups.setdefault((s["kind"], s["m"], s["L"], s["grp"]), dict(s, n=0))
        g["n"] += 1
    return sorted(groups.values(), key=lambda g: (g["step"], g["m"], g["L"]))


def chips_for(order, step):
    return "".join(chip(f"M{g['m']} × {g['L']:g}", g["n"], g["washers"] and f"+ {g['washers']}") for g in order if g["step"] == step)


def screw_cards(order):
    out = ""
    for g in order:
        alt = [L for L in g["ok_lengths"] if L != g["L"]]
        also = f"Also fits: {' / '.join(f'{L:g}' for L in alt)} mm." if alt else "Use exactly this length."
        src = "from your kit" if g["kit"] else "bought separately (shopping list)"
        out += (f'<article class="sc"><div class="sc-top"><h3>M{g["m"]} × {g["L"]:g}</h3><span class="qty">{g["n"]}×</span></div>'
                f'<div class="sc-draw">{screw_svg(g["kind"], g["m"], g["L"])}</div>'
                f'<p class="sc-where">{g["where"][0].upper() + g["where"][1:]}.'
                + (f'<br>Washer: {g["washers"]}.' if g["washers"] else "") + "</p>"
                f'<p class="sc-meta">Step {g["step"]} · {KIND[g["kind"]]}, {src} · {HEAD[(g["kind"], g["m"])][2]:g} mm hex key · '
                f'{g["eng"]:.1f} mm of thread in the {g["target"]} · {also}</p></article>')
    return out


def fig(*imgs, cls=""):
    cells = "".join(f'<figure><img src="img/{f}" alt="{a}" loading="lazy" width="1400" height="1050"><figcaption>{a}</figcaption></figure>'
                    for f, a in imgs)
    return f'<div class="figs {cls}">{cells}</div>'


def stack_svg(layers, title):
    scale = 6.0
    x, rects, labels = 14, [], []
    for i, (lab, t, c) in enumerate(layers):
        wpx = max(t * scale, 6)
        rects.append(f'<rect class="{c}" x="{x:.1f}" y="26" width="{wpx:.1f}" height="64" rx="2"/>')
        ly = 108 + (i % 2) * 18
        labels.append(f'<line class="sc-dim" x1="{x + wpx / 2:.1f}" y1="90" x2="{x + wpx / 2:.1f}" y2="{ly - 11:.1f}"/>'
                      f'<text class="lbl" x="{x + wpx / 2:.1f}" y="{ly:.1f}">{lab}</text>')
        x += wpx
    return (f'<svg class="stack" viewBox="0 0 {x + 70:.0f} 140" role="img" aria-label="{title}"><text class="lbl t" x="14" y="16">{title}</text>'
            + "".join(rects) + "".join(labels) + "</svg>")


def step(no, title, body, img_html="", chips="", tip="", warn="", tube=False):
    return (f'<section class="step{" tube" if tube else ""}" id="step-{no}"><header><span class="no">{no}</span><h2>{title}</h2>'
            + ('<span class="badge">needs the tube</span>' if tube else "")
            + f'<label class="done"><input type="checkbox" id="chk-{no}" data-step="{no}"> done</label></header>'
            + (f'<div class="chips">{chips}</div>' if chips else "") + f'<div class="body">{body}</div>'
            + (f'<p class="warn">{warn}</p>' if warn else "") + (f'<p class="tip">{tip}</p>' if tip else "") + img_html + "</section>")


FOLDER = {"base_assembly": "1_base", "elbow_assembly": "2_elbow", "l2_assembly": "3_forearm", "head_assembly": "4_head",
          "tray_assembly": "5_electronics"}


def publish(name, html, public):
    """Write docs/guides/<module>/index.html with the public wording; the pictures are rendered into its img/."""
    for a_, b_ in public:
        assert a_ in html, a_
        html = html.replace(a_, b_)
    out = os.path.join(ROOT, "docs", "guides", FOLDER[name])
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w").write(html)
    return os.path.join(out, "index.html")
