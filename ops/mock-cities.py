# -*- coding: utf-8 -*-
"""DESTINATIONS — ten travel posters, the club as a different city each night.
Proposal mockup (22 Dec 2026). Scenes are drawn here in flat shapes; players are
screen-printed in each city's own inks. No place of worship is drawn.

  python3.13 ops/mock-cities.py && node ops/render-headliners.mjs cities
"""
import importlib.util
import math
import os

import numpy as np
from shapely.geometry import MultiPoint, box
from shapely.ops import voronoi_diagram

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("pos", os.path.join(HERE, "ops", "mock-posters.py"))
p = importlib.util.module_from_spec(_s); _s.loader.exec_module(p)
c, art, cut, SV, BG, T, img, short = p.c, p.art, p.cut, p.SV, p.BG, p.T, p.img, p.short
CITIES = [("Tokyo", "HND", ("Hamed Amri", "Hamza")), ("Rio", "GIG", ("Omer Al Rusheidi", "A10")), ("Marrakech", "RAK", ("Majdi", "Basil")), ("Mexico City", "MEX", ("amjad", "Zak")), ("Istanbul", "IST", ("Jamal Hasni", "Anas")),
          ("New York", "JFK", ("Qusai", "Said Habsi")), ("Buenos Aires", "EZE", ("Nawaf Wahaibi", "Faris Namaani")), ("Cairo", "CAI", ("Talal Hasni", "Sulieman")), ("Barcelona", "BCN", ("Aamir Al Saadi", "Saif Bahlani")), ("Muscat", "MCT", ("Hassan Salhi", "Mutaz Zadjali"))]
COS, SIN = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))


def people(i, pal, y=470, hh=300, x=(265, 560), g=.85):
    a, b = CITIES[i][2]
    return img(c.steps(art((b, x[1], y + 50, hh * .86), (a, x[0], y, hh)), pal, g))


def plate(i, bg, ink, extra=""):
    """The series' one constant: the name on a band at the foot."""
    n = CITIES[i][0]
    return (SV(f'<rect y="930" width="800" height="270" fill="{bg}"/>') + extra + T(n, f"left:0;right:0;top:960px;text-align:center;white-space:nowrap;font:{150 if len(n) < 9 else (122 if len(n) < 11 else 112)}px/1 Right;color:{ink};letter-spacing:-.02em")
            + T(f"{short(CITIES[i][2][0])} &amp; {short(CITIES[i][2][1])}", f"left:0;right:0;top:1112px;text-align:center;font:44px/1 Right;color:{ink}"))


def tokyo():
    sc = "".join("".join(f'<circle cx="{x * 100 + (r % 2) * 50 - 50}" cy="{820 + r * 28}" r="{k}" fill="{f}"/>' for k, f in ((50, "#F6EBD8"), (43, "#20386F"), (32, "#F6EBD8"), (25, "#20386F"), (14, "#F6EBD8"))) for r in range(6) for x in range(10))
    r = np.random.default_rng(3); bl = "".join(f'<circle cx="{560 + 250 * r.random():.0f}" cy="{20 + 190 * r.random():.0f}" r="{r.uniform(9, 20):.0f}" fill="{"#F4A6B5" if r.random() < .7 else "#E8748C"}"/>' for _ in range(46))
    return BG("#F6EBD8") + SV('<circle cx="400" cy="420" r="300" fill="#E0342B"/><path d="M-60 860 L250 470 Q290 440 330 470 L700 860Z" fill="#6F8CC2"/><path d="M180 558 L250 470 Q290 440 330 470 L414 560 L370 545 L338 580 L300 546 L262 584 L226 548Z" fill="#fff"/><path d="M820 30 Q700 60 560 170" stroke="#4A2A22" stroke-width="12" fill="none"/>' + bl) + people(0, ["#141F47", "#20386F", "#C9493E", "#F3B59A", "#FFF6E6"]) + SV(sc) + plate(0, "#20386F", "#F6EBD8")


def rio():
    w = "".join(f'<path d="M-20 {860 + k * 40} q50 -44 100 0 t100 0 t100 0 t100 0 t100 0 t100 0 t100 0 t100 0 t100 0 v20 q-50 -44 -100 0 t-100 0 t-100 0 t-100 0 t-100 0 t-100 0 t-100 0 t-100 0 t-100 0z" fill="#15140F"/>' for k in range(9))
    return BG("linear-gradient(#FFD23F,#FF9F45 60%)") + SV('<circle cx="590" cy="230" r="120" fill="#FFF3C4"/><path d="M-20 760 Q90 420 230 640 Q300 200 430 560 Q470 660 560 650 Q640 480 820 600 V860 H-20Z" fill="#1F8A5B"/><path d="M-20 790 Q160 560 330 730 T820 700 V880 H-20Z" fill="#0F5C46"/><path d="M365 372 L800 300" stroke="#15140F" stroke-width="4"/><rect x="560" y="334" width="56" height="34" rx="8" fill="#E8412C"/><rect y="770" width="800" height="100" fill="#19A7B8"/>') + people(1, ["#0C2B25", "#0F5C46", "#E8412C", "#FFB04A", "#FFF3C4"]) + SV('<rect y="838" width="800" height="380" fill="#FFF8E6"/>' + w) + SV('<rect x="40" y="945" width="720" height="225" rx="30" fill="#E8412C"/>') + T("Rio", "left:0;right:0;top:948px;text-align:center;font:160px/1 Right;color:#FFF3C4") + T("Omer &amp; A10", "left:0;right:0;top:1106px;text-align:center;font:44px/1 Right;color:#FFF3C4")


def marrakech():
    st = lambda x, y, r, f: f'<polygon points="{" ".join(f"{x + (r if k % 2 == 0 else r * .62) * COS(k * 22.5):.1f},{y + (r if k % 2 == 0 else r * .62) * SIN(k * 22.5):.1f}" for k in range(16))}" fill="{f}"/>'
    z = "".join(st(x * 100, y * 100, 50, ["#0E6E8C", "#1F9E8F", "#E9B44C"][(x + y) % 3]) + st(x * 100, y * 100, 22, "#FBEBD0") + st(x * 100 + 50, y * 100 + 50, 20, "#B8402A") for x in range(9) for y in range(13))
    a = 'M150 960 V470 C70 380 110 150 400 130 C690 150 730 380 650 470 V960Z'
    return BG("#FBEBD0") + SV(z + f'<path d="{a}" fill="#B8402A" stroke="#FBEBD0" stroke-width="54"/><path d="{a}" fill="#F0A04B" stroke="#7A2417" stroke-width="16"/><circle cx="400" cy="330" r="120" fill="#FFE1A0"/>') + f'<div class="f" style="clip-path:path(\'{a}\')">{people(2, ["#2E0E0A", "#7A2417", "#D8602F", "#F7B765", "#FFF1D2"], 500, 270, (300, 520))}</div>' + plate(2, "#B8402A", "#FBEBD0")


def mexico():
    cl = ["#FFC400", "#00A6A6", "#FF5D2A", "#7AC142", "#E6007E"]
    fl = ""
    for r in range(3):
        for k in range(6):
            x, y, f = k * 140 - 20 + r * 40 % 70, 20 + r * 150, cl[(k * 2 + r) % 5]
            fl += f'<path fill-rule="evenodd" d="M{x} {y} h124 v104 q-15 24 -31 0 q-15 24 -31 0 q-15 24 -31 0 q-15 24 -31 0z M{x + 62} {y + 20} l16 24 -16 24 -16 -24z M{x + 20} {y + 32} a10 10 0 1 0 .1 0z M{x + 104} {y + 32} a10 10 0 1 0 .1 0z M{x + 26} {y + 78} h20 v12 h-20z M{x + 78} {y + 78} h20 v12 h-20z" fill="{f}"/>'
        fl += f'<path d="M-10 {20 + r * 150} H810" stroke="#4A0A3A" stroke-width="4"/>'
    step = "".join(f'<rect x="{60 + k * 60}" y="{900 - k * 62}" width="{680 - k * 120}" height="64" fill="{"#7A0F55" if k % 2 else "#8F1566"}"/>' for k in range(5))
    cac = lambda x, h: f'<path d="M{x} 940 V{940 - h}" stroke="#0B6B4F" stroke-width="44" stroke-linecap="round"/><path d="M{x - 64} {940 - h * .75} V{940 - h * .5} H{x}" stroke="#0B6B4F" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    return BG("#E6007E") + SV('<circle cx="400" cy="520" r="280" fill="#FF7A1A"/><circle cx="400" cy="520" r="210" fill="#FFC400"/>' + step + fl) + people(3, ["#2B0620", "#8F1566", "#FF5D2A", "#FFC400", "#FFF4CF"], 560, 290, (290, 575)) + SV(cac(50, 300) + cac(765, 240)) + plate(3, "#00A6A6", "#FFF4CF")


def istanbul():
    tl = lambda x, y, k, f: f'<g transform="translate({x} {y}) scale({k})"><path d="M0 0 V170" stroke="#0F5F57" stroke-width="11"/><path d="M0 150 Q-60 110 -54 30 Q-14 70 0 150 Q14 80 52 44 Q56 118 0 150Z" fill="#148274"/><path d="M-46 -14 Q-52 -86 -24 -112 L-8 -76 L0 -122 L8 -76 L24 -112 Q52 -86 46 -14 Q0 26 -46 -14Z" fill="{f}"/></g>'
    wv = "".join(f'<path d="M{-40 + (k % 2) * 40} {740 + k * 26} q20 -14 40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0" stroke="#BFE6E2" stroke-width="4" fill="none"/>' for k in range(7))
    tower = '<path d="M590 720 V330 H716 V720Z" fill="#E7C9A0"/><path d="M670 720 V330 H716 V720Z" fill="#C79C6B"/><path d="M574 330 H732 V300 H574Z" fill="#8A4B2F"/><path d="M653 120 L728 300 H578Z" fill="#2B5C8A"/><path d="M653 120 L728 300 H653Z" fill="#1D4266"/><path d="M653 120 V78" stroke="#1D4266" stroke-width="7"/>' + "".join(f'<rect x="{x}" y="{y}" width="17" height="34" rx="8" fill="#6B3A25"/>' for x in (610, 644, 680) for y in (366, 450, 534))
    fer = '<path d="M40 730 H400 L370 790 H76Z" fill="#fff"/><rect x="92" y="690" width="250" height="42" fill="#fff"/><rect x="190" y="620" width="40" height="70" fill="#E8412C"/><path d="M92 706 H342" stroke="#1D4266" stroke-width="12" stroke-dasharray="20 12"/>'
    return BG("linear-gradient(#F9B7A1,#FCE3C5 60%)") + SV('<path d="M0 720 L0 600 L90 560 L190 610 L300 550 L430 600 L560 560 L800 610 V720Z" fill="#D98A7A"/>' + tower + '<rect y="716" width="800" height="230" fill="#159A9C"/>' + wv) + people(4, ["#122B45", "#1D4266", "#D9573F", "#F7BE95", "#FFF4E2"], 470, 290, (270, 545)) + SV("".join(tl(x, y, k, f) for x, y, k, f in ((60, 830, 1.05, "#E8412C"), (190, 870, .85, "#F7A21B"), (610, 870, .85, "#F7A21B"), (740, 830, 1.05, "#E8412C"), (400, 890, .75, "#E8412C")))) + plate(4, "#1D4266", "#FCE3C5")


def newyork():
    b = ""
    for x, w, h, f in ((-10, 120, 520, "#1C2C5B"), (100, 110, 660, "#25407E"), (205, 90, 440, "#1C2C5B"), (520, 100, 520, "#25407E"), (612, 130, 700, "#1C2C5B"), (735, 90, 480, "#25407E")):
        b += f'<rect x="{x}" y="{960 - h}" width="{w}" height="{h}" fill="{f}"/>' + "".join(f'<rect x="{x + 14 + i * 24}" y="{960 - h + 26 + j * 38}" width="11" height="20" fill="#FFCE3A" opacity="{.95 if (i * 7 + j * 5 + x) % 3 else .15}"/>' for i in range(int((w - 16) / 24)) for j in range(int(h / 38) - 1))
    b += '<path d="M290 960 V420 H320 V320 H350 V240 H378 V160 H394 V40 H406 V160 H422 V240 H450 V320 H480 V420 H510 V960Z" fill="#F4E3BC"/><path d="M400 40 V960 H510 V420 H480 V320 H450 V240 H422 V160 H406 V40Z" fill="#D8B878"/>' + "".join(f'<path d="M{x} 440 V960" stroke="#8C6A35" stroke-width="6"/>' for x in range(312, 500, 24))
    beam = '<path d="M120 960 L-60 0 H90Z M700 960 L620 0 H800Z M400 700 L230 0 H330Z" fill="#FFE9A8" opacity=".26"/>'
    ck = "".join(f'<rect x="{k * 40}" y="{930 + (k % 2) * 20}" width="40" height="20" fill="#111"/>' for k in range(20))
    return BG("linear-gradient(#101B3F,#3B4E9A 55%,#F2784B)") + SV(beam + b) + people(5, ["#0B1230", "#25407E", "#E0573A", "#FFCE3A", "#FFF6DC"]) + plate(5, "#FFCE3A", "#111", SV(ck))


def buenos():
    f = ["#0B7FC1", "#FFC72C", "#E63946", "#2A9D5C", "#F77F00", "#7B4FBF", "#FFC72C", "#0B7FC1"]
    h = ""
    for i, (x, w, y) in enumerate(((0, 170, 170), (170, 150, 60), (320, 170, 220), (490, 150, 90), (640, 160, 190))):
        k = f[i]; h += f'<rect x="{x}" y="{y}" width="{w}" height="900" fill="{k}"/>' + "".join(f'<path d="M{x + q} {y} V960" stroke="#000" stroke-opacity=".13" stroke-width="5"/>' for q in range(8, w, 15)) + f'<path d="M{x - 6} {y} h{w + 12} v-20 h{-w - 12}z" fill="{f[i + 2]}"/>'
        for j in range(4):
            yy = y + 50 + j * 175; g = f[(i + j + 3) % 8]
            h += f'<rect x="{x + 34}" y="{yy}" width="{w - 68}" height="104" fill="#14213D"/><path d="M{x + 12} {yy - 6} h28 v116 h-28z M{x + w - 40} {yy - 6} h28 v116 h-28z" fill="{g}"/><path d="M{x + 8} {yy + 112} h{w - 16}" stroke="#14213D" stroke-width="9"/>'
    return BG("#8ED1F0") + SV(h) + people(6, ["#14213D", "#0B4F86", "#E63946", "#FFC72C", "#FFF7DE"], 500, 300) + plate(6, "#14213D", "#FFC72C")


def cairo():
    r = np.random.default_rng(8); st = "".join(f'<circle cx="{r.uniform(0, 800):.0f}" cy="{r.uniform(0, 420):.0f}" r="{r.uniform(1.4, 4):.1f}" fill="#FFF1C2"/>' for _ in range(70))
    py = lambda x, y, s, a, b: f'<path d="M{x} {y} L{x - s} {y + s * .92} H{x + s * .35}Z" fill="{a}"/><path d="M{x} {y} L{x + s * .35} {y + s * .92} H{x + s}Z" fill="{b}"/>'
    sail = lambda x, y, k: f'<g transform="translate({x} {y}) scale({k})"><path d="M0 0 Q90 -120 40 -230 Q-20 -120 -60 0Z" fill="#FFF1C2"/><path d="M-80 6 H90 L60 40 H-50Z" fill="#7A3B12"/></g>'
    return BG("linear-gradient(#152A66,#4A4FA3 40%,#F08A5D 72%)") + SV(st + '<circle cx="640" cy="180" r="72" fill="#FFF1C2"/><circle cx="668" cy="164" r="66" fill="#22357A"/>' + py(560, 330, 420, "#F7C873", "#C9772F") + py(170, 430, 340, "#FFDB94", "#D98A3D") ) + people(7, ["#1B1238", "#6B2E4E", "#E0703F", "#FFC46B", "#FFF3CF"]) + SV('<rect y="830" width="800" height="170" fill="#1C5D8C"/>' + "".join(f'<path d="M{(k * 137) % 700} {848 + k * 13} h110" stroke="#6FB4D6" stroke-width="5"/>' for k in range(8)) + sail(90, 890, .9) + sail(720, 900, .8)) + plate(7, "#C9772F", "#FFF1C2")


def barcelona():
    r = np.random.default_rng(6); pts = MultiPoint([(r.uniform(-20, 820), r.uniform(-20, 1220)) for _ in range(560)])
    m = ""
    for g in voronoi_diagram(pts, envelope=box(-60, -60, 860, 1260)).geoms:
        q = g.intersection(box(-40, -40, 840, 1240)).buffer(-3.2); x, y = g.centroid.x, g.centroid.y; d = math.hypot(x - 400, y - 440); w = 540 + 60 * math.sin(x / 70)
        pal = ["#FFD23F", "#FF9F1C", "#FFE9A8"] if d < 150 else (["#F25C3B", "#E63950", "#FF9F1C"] if d < 280 else (["#1E9AD6", "#3FC1C9", "#BDEBE8"] if y < 900 else ["#0B4F9C", "#1277B8", "#3FC1C9"]))
        if not q.is_empty and q.geom_type == "Polygon":
            m += f'<path d="M{" ".join(f"{a:.0f},{b:.0f}" for a, b in q.exterior.coords)}Z" fill="{pal[int(r.integers(3))]}"/>'
    return BG("#FFF9EA") + SV(m) + img(c.sticker(c.steps(art(("Saif Bahlani", 570, 520, 260), ("Aamir Al Saadi", 265, 470, 300)), ["#0A2A55", "#0B4F9C", "#E63950", "#FFC46B", "#FFF9EA"], .85), 9, "#FFF9EA")) + plate(8, "#FFF9EA", "#0B4F9C")


def muscat():
    mt = lambda pts, f: f'<path d="M0 960 L{pts} L800 960Z" fill="{f}"/>'
    fort = f'<g transform="translate(330 250) scale(.72)">{c.forts.fort("NAKHAL")}</g>'
    for a, b in ((c.forts.HOUSES["NAKHAL"][2], "#FFE0A6"), (c.forts.HOUSES["NAKHAL"][0], "#E89B4C"), (c.forts.HOUSES["NAKHAL"][1], "#7A2E1C")):
        fort = fort.replace(a, b)
    dh = '<g transform="translate(120 850)"><path d="M-90 0 H120 Q100 56 30 58 H-40 Q-76 40 -90 0Z" fill="#4A1C12"/><path d="M10 -6 L-30 -210 Q90 -160 116 -20Z" fill="#FFF1D0"/><path d="M8 0 V-190" stroke="#4A1C12" stroke-width="7"/></g>'
    return BG("linear-gradient(#0E6E79,#F2B35B 46%,#F0643C 70%)") + SV('<circle cx="300" cy="370" r="170" fill="#FFE9B0"/>' + mt("0 560 70 470 150 540 240 420 330 520 430 430 520 540 640 450 720 520 800 480", "#C4573A") + mt("0 650 100 580 200 660 330 590 470 680 600 600 800 660", "#8F3322") + fort + '<rect y="780" width="800" height="180" fill="#0E6E79"/>' + "".join(f'<path d="M{(k * 171) % 690} {804 + k * 16} h120" stroke="#F2B35B" stroke-width="5"/>' for k in range(9))) + people(9, ["#2B0E0A", "#7A2E1C", "#E0573A", "#FFC46B", "#FFF3D6"], 500, 290, (280, 575)) + SV(dh) + plate(9, "#A3161A", "#FFF1D0")


F = [tokyo, rio, marrakech, mexico, istanbul, newyork, buenos, cairo, barcelona, muscat]
if __name__ == "__main__":
    h = "".join(f'<div class="cv" id="d{i + 1}">{f()}</div>' for i, f in enumerate(F))
    open(os.path.join(c.SP, "headliners-cities.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{p.CSS}</style>{h}")
    print("cities written")
