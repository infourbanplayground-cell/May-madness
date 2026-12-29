# -*- coding: utf-8 -*-
"""FORTS — a season theme for Vol.11 (22 Dec 2026: "we need to top this
season" -> "show me forts"). Four houses, each named for an Omani fort, fight
over a map of Oman; individual points and prizes carry on underneath.

THE WAR IS SIMULATED BY RULE, NOT TYPED: 52 territories, four of them the
houses' own forts, 48 to win. A night pays 4 (3 to the house with the best
average points per player, 1 to the runner-up); the last two nights pay 8, so
the last two nights decide a third of the map. NIGHTS below is six invented
results; every count on every board is read back off the resulting map.

The coastline is Natural Earth 1:10m. The territory LINES ARE OURS — nearest
town, not wilayat boundaries — and the forts are drawn here, not photographed.
Faces are the players' Heist portraits cut out. Results are ILLUSTRATIVE.

  python3.13 ops/mock-forts.py && FACE=Rakkas OUT=brand/themes-vol11/forts \
  IDS=ft-houses,ft-draft,ft-map,ft-courts,ft-taken,ft-home node ops/render-mock-showdown.mjs
"""
import base64
import io
import json
import math
import os

from PIL import Image, ImageFilter
from shapely.geometry import MultiPoint, Point, Polygon, box
from shapely.ops import unary_union, voronoi_diagram

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V11 = os.path.join(HERE, "brand", "themes-vol11")
SP = os.environ.get("SC", "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")   # SC=<scratchpad> in a new container
R = {n: p for p, n in json.load(open(os.path.join(SP, "showdown", "roster.json")))}

HOUSES = {  # colour, dark, light, arabic, line
    "NIZWA": ("#C9402F", "#4A1510", "#F08A6E", "نزوى", "The round tower"),
    "BAHLA": ("#DFA12F", "#4B330B", "#F7D27E", "بهلاء", "The long wall"),
    "JABRIN": ("#2F86AE", "#0E3042", "#83C6E2", "جبرين", "The painted palace"),
    "NAKHAL": ("#4C9B58", "#163A1F", "#9BD39A", "نخل", "The rock and the palms"),
}
SQUAD = {"NIZWA": ["Hassan Salhi", "Majdi", "Anas", "Zak", "Said Habsi"],
         "BAHLA": ["Aamir Al Saadi", "amjad", "Basil", "Talal Hasni", "Saif Bahlani"],
         "JABRIN": ["Hamed Amri", "Nawaf Wahaibi", "Sulieman", "Faris Namaani", "A10"],
         "NAKHAL": ["Qusai", "Omer Al Rusheidi", "Hamza", "Mutaz Zadjali", "Jamal Hasni"]}
HOUSE_OF = {n: h for h, ns in SQUAD.items() for n in ns}

# ---- the map ---------------------------------------------------------------
TOWNS = {
    "Khasab": (56.25, 26.18), "Dibba": (56.26, 25.62), "Shinas": (56.47, 24.74), "Liwa": (56.56, 24.53), "Sohar": (56.71, 24.35),
    "Saham": (56.89, 24.17), "Khabourah": (57.09, 23.98), "Suwaiq": (57.44, 23.85), "Barka": (57.89, 23.69), "Rustaq": (57.42, 23.39),
    "Nakhal": (57.83, 23.39), "Seeb": (58.19, 23.67), "Muscat": (58.57, 23.61), "Qurayyat": (58.92, 23.26), "Buraimi": (55.79, 24.25),
    "Ibri": (56.51, 23.23), "Yanqul": (56.54, 23.59), "Dhank": (56.26, 23.55), "Nizwa": (57.53, 22.93), "Bahla": (57.15, 23.02),
    "Jabrin": (57.22, 22.78), "Adam": (57.53, 22.38), "Izki": (57.80, 22.93), "Samail": (57.98, 23.30), "Manah": (57.62, 22.70),
    "Ibra": (58.53, 22.69), "Bidiyah": (58.80, 22.45), "Sinaw": (58.03, 22.51), "Sur": (59.40, 22.57), "Al Kamil": (59.20, 22.22),
    "Jaalan": (59.36, 21.98), "Ras al Hadd": (59.78, 22.45), "Masirah": (58.80, 20.40), "Mahout": (58.10, 21.10), "Hayma": (56.28, 19.96),
    "Duqm": (57.60, 19.66), "Al Jazir": (56.85, 18.75), "Shalim": (55.90, 18.15), "Thumrait": (54.02, 17.75), "Salalah": (54.09, 17.02),
    "Mirbat": (54.69, 17.05), "Hasik": (55.20, 17.45), "Dhalkut": (53.25, 16.75), "Mazyunah": (52.75, 17.75), "Muqshin": (54.89, 19.45),
    "Marmul": (55.10, 18.35), "Fahud": (56.49, 22.31), "Ghaba": (57.25, 21.38), "Al Khaluf": (57.75, 20.45), "Umm as Samim": (55.80, 21.55),
    "Shisr": (53.65, 18.40), "Habarut": (52.60, 18.60)}
HOME = {"NIZWA": "Nizwa", "BAHLA": "Bahla", "JABRIN": "Jabrin", "NAKHAL": "Nakhal"}
CROWN = "Muscat"                                    # not on the table until the last night
assert len(TOWNS) == 52, len(TOWNS)
NIGHTS = [("NIZWA", "BAHLA"), ("NAKHAL", "NIZWA"), ("JABRIN", "NAKHAL"), ("NIZWA", "JABRIN"), ("BAHLA", "NAKHAL"), ("NAKHAL", "BAHLA")]
TOTAL_NIGHTS, DOUBLES = 11, 1

KX = math.cos(math.radians(21.5))


def proj(lon, lat, k=128.0):
    return ((lon - 51.9) * KX * k, (26.75 - lat) * k)


G = json.load(open(os.path.join(V11, "forts", "oman.json")))
LAND = unary_union([Polygon([proj(*c) for c in p[0]]).buffer(0) for p in G["oman"]])
PT = {n: Point(proj(*c)) for n, c in TOWNS.items()}
MW, MH = proj(60.1, 16.4)
CELLS = {}
for g in voronoi_diagram(MultiPoint(list(PT.values())), envelope=box(-200, -200, MW + 200, MH + 200)).geoms:
    for n, p in PT.items():
        if g.contains(p):
            CELLS[n] = g
assert len(CELLS) == 52


def war():
    """Play NIGHTS out: a winner takes the nearest free land to what it already holds."""
    own = {t: h for h, t in HOME.items()}
    log = []
    for first, second in NIGHTS:
        for h, k in ((first, 3), (second, 1)):
            for _ in range(k):
                held = [PT[t] for t, o in own.items() if o == h]
                free = [t for t in TOWNS if t not in own and t != CROWN]
                # nearest to the house's land, with its OWN fort counting half: fronts, not blobs
                t = min(free, key=lambda t: min(PT[t].distance(p) for p in held) + .35 * PT[t].distance(PT[HOME[h]]))
                own[t] = h
                log.append((len(log), t, h))
    return own, log


OWN, LOG = war()
COUNT = {h: sum(o == h for o in OWN.values()) for h in HOUSES}
ORDER = sorted(HOUSES, key=lambda h: -COUNT[h])
FREE = 52 - len(OWN)
NEXT = len(NIGHTS) + 1
LEAD = COUNT[ORDER[0]] - COUNT[ORDER[1]]


def path(geom):
    gs = geom.geoms if hasattr(geom, "geoms") else [geom]
    return " ".join("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in p.exterior.coords) + "Z" for p in gs)


NEAR = " ".join("M" + " ".join("%.1f,%.1f" % proj(*c) for c in p[0]) + "Z" for p in G["near"])
LANDP = path(LAND)


def war_map(uid, w, labels=(), front=(), crests=True):
    """The map as raised plaster: neighbours faint, land lifted off the sea, territories inked."""
    cells = "".join(f'<path d="{path(CELLS[t])}" fill="{HOUSES[OWN[t]][0] if t in OWN else "#3A4644"}" stroke="#10191B" stroke-width="3.4"/>' for t in TOWNS)
    weave = "".join(f'<path d="{path(CELLS[t])}" fill="url(#w{uid}{OWN[t]})"/>' for t in OWN)
    glow = "".join(f'<path d="{path(CELLS[t])}" fill="#FFC765" fill-opacity=".30" stroke="#FFD98A" stroke-width="7"/>' for t in front)
    near = f'<path d="{NEAR}" fill="#152427" stroke="#22373A" stroke-width="2"/>' if crests else ""
    pats = "".join(f'<pattern id="w{uid}{h}" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate({r})">'
                   f'<path d="M0 9 L9 0 L18 9 L9 18Z" fill="none" stroke="{HOUSES[h][1]}" stroke-width="2" opacity=".34"/></pattern>'
                   for h, r in zip(HOUSES, (0, 45, 20, 65)))
    lab = ""
    for t, dx, dy, a in labels:
        x, y = PT[t].x, PT[t].y
        lab += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="#FFF4DC" stroke="#10191B" stroke-width="3"/>'
                f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{a}" class="ml">{t}</text>')
    cr = ""
    if crests:
        for h, (dx, dy) in {"NIZWA": (296, 300), "BAHLA": (-330, 20), "JABRIN": (-400, 150), "NAKHAL": (250, -178)}.items():
            p = PT[HOME[h]]
            x, y = p.x + dx, p.y + dy
            cr += (f'<path d="M{p.x:.0f} {p.y:.0f} L{x:.0f} {y:.0f}" stroke="{HOUSES[h][2]}" stroke-width="4"/>'
                   f'<circle cx="{p.x:.0f}" cy="{p.y:.0f}" r="9" fill="#FFF4DC" stroke="{HOUSES[h][1]}" stroke-width="4"/>'
                   f'<g transform="translate({x - 46:.0f} {y - 58:.0f})">{shield(h)}</g>')
    return f"""<svg viewBox="0 0 {MW:.0f} {MH:.0f}" width="{w}" style="display:block;overflow:visible" xmlns="http://www.w3.org/2000/svg">
<defs><clipPath id="c{uid}"><path d="{LANDP}"/></clipPath>{pats}
<filter id="wob{uid}" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="3" seed="7"/><feDisplacementMap in="SourceGraphic" scale="26"/></filter></defs>
{near}
<path d="{LANDP}" transform="translate(9 17)" fill="#04090A"/><path d="{LANDP}" transform="translate(5 9)" fill="#6B5A3E"/>
<g clip-path="url(#c{uid})"><g filter="url(#wob{uid})">{cells}{weave}{glow}</g></g>
<path d="{LANDP}" fill="none" stroke="#F3E3C0" stroke-width="3.5"/>{lab}{cr}</svg>"""


# ---- forts and crests ------------------------------------------------------
def cren(x, y, w, n, h, f):
    s = w / (2 * n - 1)
    return "".join(f'<path d="M{x + 2 * i * s:.1f} {y} v{-h * .6:.1f} q{s / 2:.1f} {-h * .8:.1f} {s:.1f} 0 v{h * .6:.1f}z" fill="{f}"/>' for i in range(n))


def block(x, y, w, h, n, lit, dark, ch=20, taper=0):
    """One plaster mass: lit face, shaded right third, crenels."""
    return (cren(x, y + 1, w, n, ch, lit) + f'<path d="M{x} {y} h{w} l{taper} {h} h{-w - 2 * taper}z" fill="{lit}"/>'
            f'<path d="M{x + w * .62:.1f} {y} h{w * .38:.1f} l{taper} {h} h{-w * (.3 if w < 420 else .38) - taper:.1f}z" fill="{dark}" opacity=".55"/>')


def palm(k, ink, trunk):
    """A date palm standing on 0,0: a bent trunk and nine tapering, drooping fronds."""
    lv = ""
    for d in (-1, 1):
        for reach, lift, drop in ((74, 14, 40), (70, 34, 10), (52, 52, -18), (24, 60, -44)):
            lv += f'<path d="M0 0 Q{d * reach * .45:.0f} {-lift - 14} {d * reach} {drop - 6} Q{d * reach * .42:.0f} {-lift + 12} 0 6Z" fill="{ink}"/>'
    return (f'<g transform="scale({k})"><path d="M-6 0 Q-12 -60 0 -118 L7 -118 Q0 -60 7 0Z" fill="{trunk}"/><g transform="translate(3 -118)">{lv}</g></g>')


def slit(x, y, w=12, h=34):
    return f'<path d="M{x} {y + h} v{-h + w / 2} a{w / 2} {w / 2} 0 0 1 {w} 0 v{h - w / 2}z" fill="#FFCB6B"/>'


def fort(h):
    """640x360, ground at the bottom. Each keeps the one thing that makes it that fort."""
    c, dk, lt = HOUSES[h][:3]
    b2 = dk
    if h == "NIZWA":      # one enormous drum tower over a low wall
        s = block(20, 250, 600, 120, 22, c, b2) + block(170, 74, 300, 290, 9, lt, c, 26, 16)
        s += "".join(slit(x, 150) for x in (214, 262, 310, 358)) + "".join(slit(x, 292, 14, 30) for x in (60, 110, 520, 570))
        s += '<path d="M318 60 V-6" stroke="#FFF4DC" stroke-width="5"/><path d="M320 -6 h64 l-14 17 14 17 h-64z" fill="#FFF4DC"/>'
    elif h == "BAHLA":    # a wall that never ends, towers stepping up it
        s = block(-30, 236, 700, 140, 26, c, b2) + block(60, 176, 96, 190, 4, lt, c, 18, 6) + block(250, 120, 130, 250, 5, lt, c, 20, 8)
        s += block(290, 52, 54, 80, 3, lt, c, 16) + block(470, 160, 104, 210, 4, lt, c, 18, 6)
        s += slit(98, 220) + slit(286, 170) + slit(324, 170) + slit(512, 206) + "".join(slit(x, 288, 12, 26) for x in (20, 196, 416, 620))
    elif h == "JABRIN":   # a tall square palace, rows of arched windows, two round towers
        s = block(110, 88, 420, 280, 15, lt, c, 20) + block(60, 150, 120, 220, 5, c, b2, 20, 6) + block(464, 126, 126, 244, 5, c, b2, 20, 6)
        s += "".join(slit(x, y, 24, 46) for y in (136, 216) for x in (212, 268, 324, 380, 426)) + slit(302, 296, 44, 74)
    else:                 # NAKHAL: the fort grown out of a rock, palms at its feet
        s = block(210, 92, 110, 120, 4, lt, c, 18, 4) + block(318, 46, 96, 160, 4, lt, c, 18, 4) + block(420, 120, 120, 100, 5, c, b2, 18, 4)
        s += slit(256, 128) + slit(358, 88) + slit(470, 152)
        s += f'<path d="M60 372 L150 250 L196 214 L250 196 L330 206 L420 192 L548 206 L590 268 L650 372Z" fill="{b2}"/><path d="M150 250 L196 214 L250 196 L300 372 L190 372Z" fill="{c}" opacity=".45"/>'
        for x, y, k in ((40, 372, 1.0), (118, 376, .8), (566, 376, .9), (630, 372, 1.1)):
            s += f'<g transform="translate({x} {y})">{palm(k * 1.15, c, dk)}</g>'
    return s


def glyph(h):
    """The same feature at crest size, one ink, 92x92."""
    i = "#FFF4DC"
    if h == "NIZWA":
        return cren(24, 26, 44, 4, 9, i) + f'<path d="M24 26 h44 l5 46 h-54z M12 60 h8 v12 h-8z M72 60 h8 v12 h-8z" fill="{i}"/>'
    if h == "BAHLA":
        return cren(6, 54, 80, 7, 7, i) + f'<path d="M6 54 h80 v18 h-80z" fill="{i}"/>' + cren(36, 28, 20, 2, 8, i) + f'<path d="M36 28 h20 v28 h-20z" fill="{i}"/>' + cren(12, 42, 14, 2, 6, i) + cren(66, 42, 14, 2, 6, i) + f'<path d="M12 42h14v14h-14z M66 42h14v14h-14z" fill="{i}"/>'
    if h == "JABRIN":
        return cren(20, 24, 52, 5, 8, i) + f'<path fill-rule="evenodd" d="M20 24 h52 v48 h-52z M36 72 v-22 a10 10 0 0 1 20 0 v22z M27 42 v-6 a3 3 0 0 1 6 0 v6z M59 42 v-6 a3 3 0 0 1 6 0 v6z" fill="{i}"/>'
    return f'<g transform="translate(46 78)">{palm(.40, i, i)}</g><path d="M22 80 h48 l-24 7z" fill="{i}"/>'


def shield(h):
    c, dk, lt = HOUSES[h][:3]
    return (f'<path d="M0 0 h92 v78 l-46 34 -46 -34z" fill="{dk}" transform="translate(0 6)"/><path d="M0 0 h92 v78 l-46 34 -46 -34z" fill="{c}"/>'
            f'<path d="M7 7 h78 v67 l-39 29 -39 -29z" fill="none" stroke="{lt}" stroke-width="2.5"/>{glyph(h)}')


def crest(h, w):
    return f'<svg viewBox="0 0 92 120" width="{w}" style="display:block;flex:none">{shield(h)}</svg>'


# ---- people ----------------------------------------------------------------
def cutout(name, w):
    im = Image.open(os.path.join(SP, "showdown", "cut", R[name] + ".png")).convert("RGBA")
    im = im.crop((0, 0, im.width, int(im.height * .84)))
    a = im.getchannel("A").point(lambda v: 0 if v < 40 else min(255, int((v - 40) * 1.25)))
    a = a.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1))
    im.putalpha(a)
    im = im.crop(a.getbbox())
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "WEBP", quality=88)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


HEAD = {}
FACE = {  # head centre x (of width), centre y and height (of height) on the 1080x1350 portrait, read off by eye
    "Hassan Salhi": (.53, .285, .25), "Majdi": (.51, .24, .30), "Anas": (.50, .22, .32), "Zak": (.42, .33, .23), "Said Habsi": (.52, .19, .31),
    "Aamir Al Saadi": (.50, .19, .30), "amjad": (.49, .20, .30), "Basil": (.53, .23, .31), "Talal Hasni": (.48, .33, .39), "Saif Bahlani": (.47, .31, .36),
    "Hamed Amri": (.51, .20, .30), "Nawaf Wahaibi": (.53, .23, .34), "Sulieman": (.50, .23, .31), "Faris Namaani": (.46, .17, .25), "A10": (.48, .22, .33),
    "Qusai": (.45, .22, .37), "Omer Al Rusheidi": (.55, .21, .31), "Hamza": (.50, .23, .32), "Mutaz Zadjali": (.29, .20, .24), "Jamal Hasni": (.50, .30, .37)}


def head(name, s, ring=True):
    """A square of the head on the house colour."""
    if name not in HEAD:
        im = Image.open(os.path.join(SP, "showdown", "cut", R[name] + ".png")).convert("RGBA")
        fx, fy, fh = FACE[name]
        w = int(fh * im.height * 1.30)
        q = Image.new("RGBA", (w, w)); q.paste(im, (int(w / 2 - fx * im.width), int(w * .52 - fy * im.height)))
        b = io.BytesIO(); q.resize((220, 220), Image.LANCZOS).save(b, "WEBP", quality=88)
        HEAD[name] = "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
    c, dk, lt = HOUSES[HOUSE_OF[name]][:3]
    return f'<span class="hd" style="width:{s}px;height:{s}px;background:{c};{f"box-shadow:0 0 0 {max(3, s // 26)}px {lt}" if ring else ""}"><img src="{HEAD[name]}"></span>'


def ink(h):
    return "#2A1C04" if h == "BAHLA" else "#FFF4DC"


def short(n):
    return {"Said Habsi": "Said", "A10": "A10", "amjad": "Amjad"}.get(n, n.split()[0])


# ---- style -----------------------------------------------------------------
def face_css():
    out = ""
    for f, rng in (("Rakkas-latin.woff2", "U+0000-00FF,U+2013-2014,U+2018-201D,U+00D7,U+2212"), ("Rakkas-arabic.woff2", "U+0600-06FF")):
        d = base64.b64encode(open(os.path.join(V11, "fonts", f), "rb").read()).decode()
        out += f"@font-face{{font-family:'Rakkas';src:url(data:font/woff2;base64,{d}) format('woff2');unicode-range:{rng}}}"
    for wt in (600, 700):
        d = base64.b64encode(open(os.path.join(HERE, "brand/heist/fonts", f"BarlowSemiCondensed-normal-{wt}-latin.woff2"), "rb").read()).decode()
        out += f"@font-face{{font-family:'BarlowSC';font-weight:{wt};src:url(data:font/woff2;base64,{d}) format('woff2')}}"
    return out


GRAIN = "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.75' numOctaves='3' stitchTiles='stitch'/></filter><rect width='240' height='240' filter='url(%23n)'/></svg>\")"
CSS = face_css() + """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#000}
.board{position:relative;width:1080px;height:1920px;overflow:hidden;color:#FFF4DC;font-family:'BarlowSC',sans-serif;font-weight:600;background:#0B1719}
.board::after{content:"";position:absolute;inset:0;z-index:95;pointer-events:none;opacity:.13;mix-blend-mode:overlay;background:GRAIN}
.a{position:absolute}
.K{font-family:'Rakkas',serif;font-weight:400;line-height:.92}
.tag{position:absolute;right:24px;top:14px;z-index:99;font-size:17px;color:rgba(255,244,220,.5)}
.row{display:flex;align-items:center}
.mut{color:#A9B7AE}.gd{color:#FFC765}
.hd{display:inline-block;border-radius:50%;overflow:hidden;flex:none}
.hd img{display:block;width:100%;height:100%}
.ml{font:700 27px 'BarlowSC';fill:#FFF4DC;paint-order:stroke;stroke:#0B1719;stroke-width:7px;stroke-linejoin:round}
.torch{position:absolute;border-radius:50%;background:radial-gradient(closest-side,rgba(255,176,72,.55),rgba(255,140,40,.16) 55%,transparent)}
""".replace("GRAIN", GRAIN)


def banner(h, w, hh, inner, st=""):
    c, dk, lt = HOUSES[h][:3]
    return (f'<div class="a" style="width:{w}px;height:{hh}px;{st}"><svg class="a" style="inset:0" viewBox="0 0 {w} {hh}" width="{w}" height="{hh}">'
            f'<path d="M0 0 H{w} V{hh} L{w / 2} {hh - w * .22:.0f} L0 {hh}Z" fill="{c}"/><path d="M{w * .72:.0f} 0 H{w} V{hh} L{w * .72:.0f} {hh - w * .12:.0f}Z" fill="{dk}" opacity=".28"/>'
            f'<path d="M10 0 V{hh - 18} L{w / 2} {hh - w * .22 - 14:.0f} L{w - 10} {hh - 18} V0" fill="none" stroke="{lt}" stroke-width="3"/></svg><div style="position:relative">{inner}</div></div>')


# ---- 1 · the houses ---------------------------------------------------------
def houses():
    bands = ""
    for i, h in enumerate(HOUSES):
        c, dk, lt, ar, line = HOUSES[h]
        flip = i % 2
        side = "right:-20px" if not flip else "left:-20px"
        txt = "left:56px" if not flip else "right:56px;text-align:right"
        bands += (f'<div class="a" style="left:0;right:0;top:{440 + i * 370}px;height:370px;overflow:hidden;background:linear-gradient({100 if not flip else 260}deg,{dk},#0B1719 130%)">'
                  f'<div class="torch" style="{"right:60px" if not flip else "left:60px"};top:-60px;width:620px;height:520px"></div>'
                  f'<svg class="a" style="{side};bottom:-2px" viewBox="-20 -20 680 392" width="640" height="369">{fort(h)}</svg>'
                  f'<div class="a" style="{txt};top:54px;z-index:3"><div class="K" style="font-size:132px;color:{lt};text-shadow:0 6px 0 {dk}">{h.title()}</div>'
                  f'<div style="font-size:34px;margin-top:14px">{line}</div><div class="K" style="font-size:66px;color:{c};margin-top:10px;color:{lt}">{ar}</div></div></div>')
    return f"""<div class="board" id="ft-houses">
  <div class="a" style="left:56px;top:70px;z-index:5"><div class="K" style="font-size:268px;letter-spacing:.01em;color:#FFF4DC;text-shadow:0 10px 0 #7A5A2A">Forts</div>
  </div><div class="a" style="right:60px;top:128px;text-align:right;z-index:5;font-size:36px;line-height:1.22">Four houses.<br>One map of Oman.<br><span class="gd">One month to take it.</span></div>
  <div class="a" style="left:60px;top:352px;font-size:31px;z-index:5" ><span class="mut">Urban Playground, Ramadan 2027. One house for the whole month.</span></div>
  {bands}<div class="tag">Mockup</div></div>"""


# ---- 2 · draft night ----------------------------------------------------------
def draft():
    up = "Hamza"; h = HOUSE_OF[up]; c, dk, lt, ar, _ = HOUSES[h]
    cols = ""
    for i, k in enumerate(HOUSES):
        cc, d, l = HOUSES[k][:3]
        # two full rounds are done and Nakhal is on the clock for the third
        picks = SQUAD[k][:2] + ([up] if k == h else [])
        cells = "".join(f'<div style="text-align:center;margin-top:20px;color:{ink(k)}">{head(n, 112)}<div style="font-size:27px;margin-top:8px">{short(n)}{" (C)" if j == 0 else ""}</div></div>' for j, n in enumerate(picks))
        if k != h:
            cells += f'<div style="margin:20px auto 0;width:112px;height:112px;border-radius:50%;border:4px dashed {l};opacity:.55"></div>'
        cols += banner(k, 232, 672, f'<div style="padding-top:20px;text-align:center"><div class="K" style="font-size:50px;color:{ink(k)}">{k.title()}</div>{cells}</div>', f"left:{44 + i * 253}px;top:1230px;z-index:6")
    return f"""<div class="board" id="ft-draft" style="background:radial-gradient(90% 55% at 62% 38%,{c},{dk} 62%,#0B1719)">
  <svg class="a" style="left:-120px;top:120px;opacity:.20" viewBox="0 0 92 120" width="1000">{glyph(h)}</svg>
  <div class="torch" style="left:-200px;top:300px;width:700px;height:700px"></div>
  <img class="a" src="{cutout(up, 860)}" style="right:-10px;top:180px;width:760px;z-index:3">
  <div class="a" style="left:0;right:0;top:640px;bottom:0;z-index:4;background:linear-gradient(transparent,#0B1719 26%)"></div>
  <div class="a" style="left:56px;top:70px;z-index:5"><div style="font-size:36px" class="gd">Draft night, round 3</div><div class="K" style="font-size:92px;margin-top:14px">Nakhal<br>choose</div></div>
  <div class="a" style="left:56px;top:356px;z-index:5">{crest(h, 150)}</div>
  <div class="a" style="left:56px;top:930px;z-index:5"><div class="K" style="font-size:236px;text-shadow:0 10px 0 {dk}">{up}</div></div>
  <div class="a" style="left:0;right:0;top:1212px;height:24px;z-index:7;background:#7A5A2A;border-bottom:5px solid #3C2B12"></div>{cols}
  <div class="tag">Mockup</div></div>"""


# ---- 3 · the war map ------------------------------------------------------------
def tally(big=True):
    out = ""
    for h in ORDER:
        c, dk, lt = HOUSES[h][:3]
        out += (f'<div style="flex:{COUNT[h]};background:{c};padding:14px 0 12px;text-align:center;border-right:4px solid #0B1719"><div class="K" style="font-size:{62 if big else 44}px;color:{ink(h)}">{COUNT[h]}</div></div>')
    out += f'<div style="flex:{FREE};background:#3A4644;padding:14px 0 12px;text-align:center"><div class="K mut" style="font-size:{62 if big else 44}px">{FREE}</div></div>'
    return f'<div style="display:flex">{out}</div>'


def front_line():
    """Tonight's four: free land touching the two leading houses, nearest first."""
    fr = []
    for h in ORDER:
        held = [PT[t] for t in OWN if OWN[t] == h]
        free = [t for t in TOWNS if t not in OWN and t != CROWN and t not in fr]
        fr.append(min(free, key=lambda t: min(PT[t].distance(p) for p in held)))
    return fr


def wmap():
    fr = front_line()
    lab = [("Muscat", 20, -14, "start"), ("Salalah", 6, 52, "middle"), ("Khasab", 40, 10, "start"), ("Sur", 22, 0, "start"), ("Duqm", 24, 12, "start")]
    lab += [(t, 0, -18, "middle") for t in fr if t not in [x[0] for x in lab]]
    key = "".join(f'<div class="row" style="gap:14px;width:50%;margin-top:18px">{crest(h, 52)}<div><div class="K" style="font-size:46px;color:{HOUSES[h][2]}">{h.title()}</div>'
                  f'<div style="font-size:26px" class="mut">{COUNT[h]} territories</div></div></div>' for h in ORDER)
    return f"""<div class="board" id="ft-map" style="background:radial-gradient(80% 60% at 60% 40%,#15313A,#0A1517)">
  <div class="a" style="left:52px;top:56px;z-index:6"><div class="K" style="font-size:112px">The map</div>
    <div style="font-size:34px;margin-top:12px" class="gd">Before night {NEXT} of {TOTAL_NIGHTS}</div></div>
  <div class="a" style="right:52px;top:66px;text-align:right;z-index:6"><div class="K" style="font-size:66px;color:{HOUSES[ORDER[0]][2]}">{ORDER[0].title()} lead</div>
    <div style="font-size:30px;margin-top:8px">by {LEAD} {"territory" if LEAD == 1 else "territories"}</div></div>
  <div class="a" style="left:52px;top:226px;z-index:2">{war_map("m", 985, lab, fr)}</div>
  <div class="a" style="left:52px;top:300px;z-index:6;width:330px;font-size:29px;line-height:1.28"><span class="gd">Glowing land is up for grabs tonight.</span> Best house average takes three. The runner-up takes one.</div>
  <div class="a" style="left:0;right:0;bottom:0;z-index:7;background:#0B1719;padding:0 0 34px;border-top:6px solid #7A5A2A">{tally()}
    <div style="padding:6px 52px 0;display:flex;flex-wrap:wrap">{key}</div></div>
  <div class="tag">Mockup, results invented</div></div>"""


# ---- 4 · the courts ---------------------------------------------------------------
def courts():
    ms = [(1, ["Hassan Salhi", "Majdi"], ["Hamza", "Omer Al Rusheidi"], 5, 4), (2, ["Aamir Al Saadi", "Nawaf Wahaibi"], ["Qusai", "Anas"], 3, 3),
          (3, ["Hamed Amri", "Sulieman"], ["amjad", "Basil"], 2, 5), (4, ["Zak", "Talal Hasni"], ["Mutaz Zadjali", "Faris Namaani"], 0, 1)]
    out = ""
    for no, l, r, x, y in ms:
        def side(p, rt):
            hs = [HOUSE_OF[n] for n in p]
            bg = f"linear-gradient(90deg,{HOUSES[hs[0]][0]} 50%,{HOUSES[hs[1]][0]} 50%)"
            f = "".join(f'<div style="text-align:center;width:150px;color:{ink(HOUSE_OF[n])}">{head(n, 118)}<div style="font-size:29px;margin-top:9px;white-space:nowrap">{short(n)}</div></div>' for n in p)
            return f'<div class="a" style="{"right" if rt else "left"}:0;top:0;width:392px;height:234px;background:{bg}"><div class="row" style="justify-content:center;gap:30px;padding-top:32px">{f}</div></div>'
        out += (f'<div style="position:relative;height:234px;margin-bottom:20px;background:#13272A">{side(l, 0)}{side(r, 1)}'
                f'<div class="a" style="left:392px;right:392px;top:26px;text-align:center"><div style="font-size:27px" class="mut">Court {no}</div><div class="K" style="font-size:104px;margin-top:14px;white-space:nowrap">{x}<span class="gd" style="font-size:60px;padding:0 12px">:</span>{y}</div></div></div>')
    av = {"NAKHAL": 8.4, "NIZWA": 8.1, "BAHLA": 6.9, "JABRIN": 5.2}
    race = "".join(f'<div class="row" style="margin-top:16px"><div class="K" style="width:190px;font-size:46px;color:{HOUSES[h][2]}">{h.title()}</div>'
                   f'<div style="flex:1;height:44px;background:#1B3135"><div style="width:{v * 10:.0f}%;height:100%;background:{HOUSES[h][0]}"></div></div><div class="K" style="width:104px;text-align:right;font-size:46px">{v}</div>'
                   f'<div style="width:112px;text-align:right;font-size:28px" class="gd">{["+3 land", "+1 land", "", ""][i]}</div></div>' for i, (h, v) in enumerate(av.items()))
    return f"""<div class="board" id="ft-courts" style="background:#0B1719">
  <div class="a" style="left:0;right:0;top:0;height:300px;overflow:hidden;background:linear-gradient(#1B3A44,#0B1719)"><div class="torch" style="right:120px;top:-80px;width:600px;height:460px"></div>
    <svg class="a" style="right:-10px;bottom:-60px;opacity:.95" viewBox="-20 -20 680 392" width="560">{fort("NAKHAL")}</svg></div>
  <div class="a" style="left:52px;top:58px"><div class="K" style="font-size:112px">Night {NEXT}</div><div style="font-size:34px;margin-top:12px" class="gd">Every face wears its house</div></div>
  <div class="a" style="left:40px;right:40px;top:322px">{out}</div>
  <div class="a" style="left:0;right:0;top:1356px;bottom:0;background:#0F2023;border-top:6px solid #7A5A2A;padding:34px 52px"><div class="row" style="justify-content:space-between;align-items:baseline"><div class="K" style="font-size:70px">Tonight's battle</div>
    <div style="font-size:29px" class="mut">Average points per player</div></div><div style="margin-top:22px">{race}</div>
    <div style="font-size:29px;margin-top:30px;line-height:1.3" class="mut">It is an average, so a bigger house gets no advantage.</div></div>
  <div class="tag">Mockup, results invented</div></div>"""


# ---- 5 · a territory falls -----------------------------------------------------------
def taken():
    t, h = next((t, h) for _, t, h in reversed(LOG) if h == ORDER[0])
    c, dk, lt, ar, _ = HOUSES[h]
    cell = CELLS[t].intersection(LAND)
    x0, y0, x1, y1 = cell.bounds
    k = min(980 / (x1 - x0), 900 / (y1 - y0))
    shape = path(cell)
    a, b = SQUAD[h][0], SQUAD[h][1]
    return f"""<div class="board" id="ft-taken" style="background:radial-gradient(90% 60% at 50% 45%,{c},{dk} 70%,#0B1719)">
  <svg class="a" style="left:50px;top:210px" viewBox="{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}" width="980" height="900"><path d="{shape}" transform="translate({6 / k:.2f} {16 / k:.2f})" fill="#0B1719" opacity=".6"/><path d="{shape}" fill="{lt}" stroke="#FFF4DC" stroke-width="{7 / k:.2f}"/></svg>
  <div class="a" style="left:0;right:0;top:92px;text-align:center;z-index:6;font-size:42px">The territory of</div>
  <div class="K a" style="left:0;right:0;top:140px;text-align:center;font-size:{250 if len(t) < 7 else 190}px;z-index:6;text-shadow:0 10px 0 {dk}">{t}</div>
  <img class="a" src="{cutout(b, 760)}" style="right:-60px;top:560px;width:660px;z-index:3"><img class="a" src="{cutout(a, 760)}" style="left:-40px;top:620px;width:700px;z-index:4">
  <div class="a" style="left:0;right:0;top:1060px;bottom:0;z-index:5;background:linear-gradient(transparent,#0B1719 30%)"></div>
  <div class="a" style="left:0;right:0;top:1290px;z-index:7;text-align:center"><div style="font-size:52px">falls to</div><div class="K" style="font-size:262px;color:{lt};text-shadow:0 10px 0 {dk}">{h.title()}</div></div>
  <div class="a row" style="left:60px;right:60px;top:1652px;z-index:7;justify-content:center;gap:30px">{crest(h, 104)}<div><div class="K" style="font-size:70px">{COUNT[h] - 1} to {COUNT[h]} territories</div>
    <div style="font-size:34px;margin-top:8px" class="gd">{short(a)} and {short(b)} led the house tonight</div></div></div>
  <div class="tag">Mockup, results invented</div></div>"""


# ---- 6 · the phone --------------------------------------------------------------------
def phone():
    me = "Majdi"; h = HOUSE_OF[me]; c, dk, lt, ar, _ = HOUSES[h]
    pts = {"Hassan Salhi": 41, "Majdi": 33, "Zak": 24, "Anas": 19, "Said Habsi": 12}
    mates = "".join(f'<div class="row" style="padding:6px 0;border-top:2px solid #21393C"><div style="width:52px;font-size:32px" class="mut">{i + 1}</div>{head(n, 62)}<div style="flex:1;font-size:36px;padding-left:22px;{"color:#FFC765" if n == me else ""}">{short(n)}{" (you)" if n == me else ""}</div><div class="K" style="font-size:48px">{p}</div></div>'
                    for i, (n, p) in enumerate(pts.items()))
    return f"""<div class="board" id="ft-home">
  <div class="a" style="left:0;right:0;top:0;height:760px;overflow:hidden;background:radial-gradient(90% 90% at 70% 40%,{c},{dk})">
    <svg class="a" style="left:-60px;bottom:-30px;opacity:.55" viewBox="-20 -20 680 392" width="900">{fort(h)}</svg>
    <img class="a" src="{cutout(me, 700)}" style="right:-50px;top:110px;width:680px"></div>
  <div class="a" style="left:0;right:0;top:470px;height:292px;background:linear-gradient(transparent,#0B1719)"></div>
  <div class="a" style="left:50px;top:70px">{crest(h, 128)}</div>
  <div class="a" style="left:50px;top:520px"><div style="font-size:36px;color:{lt}">House of {h.title()}</div><div class="K" style="font-size:170px;text-shadow:0 8px 0 {dk}">{me}</div></div>
  <div class="a" style="left:50px;right:50px;top:742px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:4px;background:#0B1719">
    {''.join(f'<div style="background:#13272A;padding:22px 24px"><div class="K" style="font-size:76px">{v}</div><div style="font-size:28px;margin-top:4px" class="mut">{n}</div></div>' for v, n in ((pts[me], "your points"), ("2nd", "in your house"), (COUNT[h], "Nizwa territories")))}</div>
  <div class="a" style="left:50px;top:924px;width:356px">{war_map("p", 356, crests=False)}</div>
  <div class="a" style="left:490px;right:50px;top:958px"><div class="K" style="font-size:58px;line-height:1.05">Night {NEXT}<br>Monday 22 February</div><div style="font-size:32px;line-height:1.32;margin-top:20px"><span class="mut">{ORDER[0].title()} lead by {LEAD}. Win the night and {h.title()} go in front.</span></div>
    <div style="margin-top:26px;background:#FFC765;color:#0B1719;font-weight:700;font-size:38px;text-align:center;padding:24px 0">I'm playing</div>
    <div style="font-size:29px;margin-top:18px" class="mut">Check in by 6 PM for +2</div></div>
  <div class="a" style="left:50px;right:50px;top:1432px"><div class="K" style="font-size:50px;margin-bottom:10px">Your house</div>{mates}</div>
  <div class="tag">Mockup, results invented</div></div>"""


if __name__ == "__main__":
    # what the phone promises has to be true of the map: three to the winner puts Nizwa in front
    assert COUNT["NIZWA"] + 3 > COUNT[ORDER[0]] + 1, COUNT
    html = "<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>" + houses() + draft() + wmap() + courts() + taken() + phone() + "</body></html>"
    open(os.path.join(SP, "showdown", "showdown-mock.html"), "w").write(html)
    print("war after", len(NIGHTS), "nights:", COUNT, "free", FREE, "| tonight:", front_line())
