# -*- coding: utf-8 -*-
"""56 National Series (Vol.9) medal inserts — circular cut-outs, 1st to 3rd.

The volume's own disc, not Blackout's re-coloured:

  - the volume's red with the khanjar tile, an IVORY ring and an ivory hairline
    inside it — the handoff's double-line ring, which is how this volume does
    depth (no shadows)
  - THE PLACEMENT NUMERAL IS SET THE WAY THE "56" IS: Archivo wide italic
    black, white, an ink keyline and a hard green offset under an ink one. A
    medal reads as this series from across a table because its number looks
    like the series' number.
  - the series name round the top, the placement round the foot, both reading
    left to right; at 50mm the finale's landmark (Al Alam Palace, night 9's)
    sits over the numeral and the Arabic placement under it
  - GREEN IS THE WINNER'S EDGE: only the champion's disc carries the green
    ring inside the ivory one
  - 25mm is not the 50mm scaled: the landmark and the Arabic go (they would
    print under 1.5mm), the two arcs stay, so every size still says its place
    in words

Two files per medal, as Blackout's:
  *-disc.png    the cut-out, transparent outside the circle
  *-bleed.png   square, trim + 3mm bleed, red to the edge, for the printer

  python3 build-national-medals.py
  node render-national-medals.mjs && python3.13 pack-national-medal-pdfs.py
"""
import argparse, base64, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle as font_bundle          # noqa: E402

BRAND = os.path.join(HERE, "brand", "national")
OUT = os.path.join(HERE, "brand", "medals-national")
S = json.load(open(os.path.join(HERE, "national-season.json")))
P = S["palette"]
RED, DEEP, IVORY, INK, GREEN = P["bg"], P["deep"], P["ivory"], P["ink"], P["green"]
BLEED_MM = 3.0
SERIES = {1: ("1", "ST"), 2: ("2", "ND"), 3: ("3", "RD")}


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


def kufi_guard(strings):
    cov = set(open(os.path.join(HERE, "brand", "fonts", "kufi-coverage.txt"), encoding="utf-8").read())
    miss = sorted({c for s in strings for c in s if "؀" <= c <= "ۿ" and c not in cov})
    if miss:
        raise SystemExit(f"Kufi subset cannot draw {' '.join(miss)} — run ops/vendor-fonts.py")


def finale_landmark():
    i = len(S["nights"]) - 1
    return S["landmarks"][i % len(S["landmarks"])]


def svg(place, size_mm, bleed, tile, sil):
    """Units are 0.1mm, so a 50mm disc is 500 across."""
    b = BLEED_MM if bleed else 0.0
    U = (size_mm + 2 * b) * 10
    c = U / 2
    R = size_mm * 10 / 2
    big = size_mm >= 40
    num, suf = SERIES[place]
    champ = place == 1
    last = datetime.date.fromisoformat(S["finalsDate"])
    k = f"{place}{int(size_mm)}{'b' if bleed else 'd'}"
    p = []
    if bleed:
        p.append(f'<rect width="{U}" height="{U}" fill="{RED}"/>')
    p.append(f'<circle cx="{c}" cy="{c}" r="{R}" fill="{RED}"/>')
    # the khanjar tile, faint, inside the inner ring
    t = R * (0.62 if big else 0.9)
    p.append(f'<defs><clipPath id="in{k}"><circle cx="{c}" cy="{c}" r="{R*0.70:.1f}"/></clipPath>'
             f'<pattern id="kh{k}" width="{t:.1f}" height="{t:.1f}" patternUnits="userSpaceOnUse" x="{c - t/2:.1f}" y="{c - t/2:.1f}">'
             f'<image href="data:image/png;base64,{tile}" width="{t:.1f}" height="{t:.1f}"/></pattern></defs>'
             f'<rect width="{U}" height="{U}" fill="url(#kh{k})" opacity=".22" clip-path="url(#in{k})"/>')
    # the ring band carries the type on the deep red
    p.append(f'<circle cx="{c}" cy="{c}" r="{R*0.81:.1f}" fill="none" stroke="{DEEP}" stroke-width="{R*0.22:.1f}"/>')
    p.append(f'<circle cx="{c}" cy="{c}" r="{R*0.94:.1f}" fill="none" stroke="{IVORY}" stroke-width="{R*0.05:.1f}"/>')
    if champ:
        p.append(f'<circle cx="{c}" cy="{c}" r="{R*0.892:.1f}" fill="none" stroke="{GREEN}" stroke-width="{R*0.03:.1f}"/>')
    p.append(f'<circle cx="{c}" cy="{c}" r="{R*0.70:.1f}" fill="none" stroke="{IVORY}" stroke-width="{R*0.014:.1f}"/>')

    fs = R * (0.088 if big else 0.112)
    tr = R * (0.030 if big else 0.024)
    rt, rb = R * 0.772, R * 0.842          # top baseline sits low (glyphs rise outward), bottom high
    top_txt = f"{S['name']} · {S['volume']}" if big else S["name"]
    bot_txt = f"{num}{suf} PLACE · {S['monthUpper'][:3]} {last.year}" if big else f"{num}{suf} PLACE"
    p.append(f'<defs><path id="tp{k}" d="M {c-rt:.1f} {c} A {rt:.1f} {rt:.1f} 0 0 1 {c+rt:.1f} {c}"/>'
             f'<path id="bp{k}" d="M {c-rb:.1f} {c} A {rb:.1f} {rb:.1f} 0 0 0 {c+rb:.1f} {c}"/></defs>')
    for pid, txt in ((f"tp{k}", top_txt), (f"bp{k}", bot_txt)):
        p.append(f'<text class="arc" font-family="JetBrains Mono, monospace" font-weight="700" font-size="{fs:.1f}" '
                 f'letter-spacing="{tr:.2f}" fill="{IVORY}"><textPath href="#{pid}" startOffset="50%" '
                 f'text-anchor="middle">{txt}</textPath></text>')
    # two diamonds where the arcs meet, the masar's own motif
    for sx in (-1, 1):
        x, d = c + sx * R * 0.807, R * 0.032
        p.append(f'<path d="M {x:.1f} {c-d:.1f} L {x+d:.1f} {c} L {x:.1f} {c+d:.1f} L {x-d:.1f} {c} Z" fill="{GREEN if champ else IVORY}"/>')

    # the numeral, set like the 56: green offset, ink offset, white with an ink keyline
    ns = R * (0.60 if big else 0.78)
    ss = ns * 0.34
    o1, o2 = ns * 0.035, ns * 0.062
    def layer(dx, fill, stroke):
        st = f' stroke="{INK}" stroke-width="{ns*0.018:.2f}" stroke-linejoin="round" paint-order="stroke fill"' if stroke else ""
        return (f'<text x="{c+dx:.1f}" y="{c+dx:.1f}" font-family="Archivo" font-style="italic" font-size="{ns:.1f}" '
                f'class="disp" fill="{fill}"{st}>{num}</text>'
                f'<text x="{c+dx:.1f}" y="{c+dx:.1f}" font-family="Archivo" font-style="italic" font-size="{ss:.1f}" '
                f'class="disp suf" fill="{fill}"{st}>{suf}</text>')
    lock = ['<g id="lock">']
    if big:
        sw = R * 0.30
        lock.append(f'<image id="sil" href="data:image/png;base64,{sil}" x="{c - sw/2:.1f}" y="0" width="{sw:.1f}" height="{sw:.1f}"/>')
    lock.append(f'<g id="numg">{layer(o2, GREEN, False)}{layer(o1, INK, False)}{layer(0, "#FFFFFF", True)}</g>')
    if big:
        ar = S["arabic"]["places"][place - 1]
        lock.append(f'<text id="ar" x="{c:.1f}" y="0" text-anchor="middle" font-family="Noto Kufi Arabic" font-weight="700" '
                    f'font-size="{R*0.095:.1f}" fill="{IVORY}" direction="rtl">{ar}</text>')
    lock.append("</g>")
    p += lock

    clip, g = "", "<g>"
    if not bleed:
        clip = f'<defs><clipPath id="disc{k}"><circle cx="{c}" cy="{c}" r="{R}"/></clipPath></defs>'
        g = f'<g clip-path="url(#disc{k})">'
    art = size_mm + 2 * b
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {U} {U}" width="{art}mm" height="{art}mm" '
            f'data-c="{c}" data-r="{R}" data-gap="{R*0.05:.1f}" data-ns="{ns:.1f}">{clip}{g}' + "".join(p) + "</g></svg>")


def build_html(place, size_mm, bleed, tile, sil):
    art = size_mm + (2 * BLEED_MM if bleed else 0)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{font_bundle()}
@page {{ size: {art}mm {art}mm; margin: 0; }}
*{{margin:0;padding:0}}
html,body{{width:{art}mm;height:{art}mm;background:{RED if bleed else 'transparent'};overflow:hidden;
  -webkit-print-color-adjust:exact;print-color-adjust:exact}}
svg{{display:block}}
/* font-variation-settings is a CSS property, not an SVG presentation attribute:
   written as an attribute it is silently ignored and the numeral draws at
   Archivo's default width and weight. It has to come from a rule. */
.disp{{font-family:'Archivo';font-style:italic;font-weight:900;font-stretch:125%;font-variation-settings:'wdth' 125,'wght' 900}}
</style></head><body>
{svg(place, size_mm, bleed, tile, sil)}
<script>
// Laid out from the REAL glyph boxes once the faces have loaded: an italic
// numeral's ink does not sit centred in its advance, and the fallback face is
// nothing like Archivo at wdth 125. The renderer waits for data-centred.
document.fonts.ready.then(() => {{
  const svg = document.querySelector('svg');
  const C = +svg.dataset.c, R = +svg.dataset.r, gap = +svg.dataset.gap, ns = +svg.dataset.ns;
  const numg = document.getElementById('numg');
  const texts = [...numg.querySelectorAll('text')];
  // each layer: hang the suffix off the numeral's top-right, at the numeral's offset
  for (let i = 0; i < texts.length; i += 2) {{
    const n = texts[i], s = texts[i + 1];
    const nb = n.getBBox();
    s.setAttribute('x', (nb.x + nb.width + gap * .35).toFixed(2));
    s.setAttribute('y', (nb.y + s.getBBox().height * .78).toFixed(2));
  }}
  // centre the WHITE layer (the one people read); the offsets ride with it
  const white = texts.slice(-2).map(t => t.getBBox());
  const wx0 = Math.min(...white.map(b => b.x)), wx1 = Math.max(...white.map(b => b.x + b.width));
  const dx = C - (wx0 + wx1) / 2;
  numg.setAttribute('transform', `translate(${{dx.toFixed(2)}} 0)`);
  // stack the landmark, the numeral and the Arabic, then centre the stack
  const sil = document.getElementById('sil'), ar = document.getElementById('ar');
  const wb = texts[texts.length - 2].getBBox();
  if (sil) sil.setAttribute('y', (wb.y - +sil.getAttribute('height') - gap * .5).toFixed(2));
  if (ar) ar.setAttribute('y', (wb.y + wb.height + R * .15).toFixed(2));
  const lock = document.getElementById('lock');
  const lb = lock.getBBox();
  lock.setAttribute('transform', `translate(0 ${{(C - (lb.y + lb.height / 2)).toFixed(2)}})`);
  // report where the white numeral really landed, for the renderer to check
  svg.dataset.numOff = (((wx0 + wx1) / 2 + dx - C) / R).toFixed(4);     // horizontal, as a share of the radius
  svg.dataset.lockH = (lb.height / 2 / R).toFixed(3);                   // the stack's half-height, ditto
  svg.dataset.numW = ((wx1 - wx0) / 2 / R).toFixed(3);
  svg.dataset.centred = '1';
}});
</script>
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--places", nargs="*", type=int, default=[1, 2, 3])
    ap.add_argument("--sizes", nargs="*", type=float, default=[50.0, 25.0])
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    kufi_guard(S["arabic"]["places"][:3])
    tile = b64(os.path.join(BRAND, "handoff", "assets", "khanjar-tile-red.png"))
    sil = b64(os.path.join(BRAND, "silhouettes", finale_landmark()["asset"] + "-white.png"))
    for size in a.sizes:
        for place in a.places:
            for bleed in (True, False):
                tag = "bleed" if bleed else "disc"
                h = os.path.join(OUT, f"na-medal-{int(size)}mm-{place}-{tag}.html")
                open(h, "w").write(build_html(place, size, bleed, tile, sil))
            print(f"built {int(size)}mm · {place}")
    print("\nnow render:  node render-national-medals.mjs")


if __name__ == "__main__":
    main()
