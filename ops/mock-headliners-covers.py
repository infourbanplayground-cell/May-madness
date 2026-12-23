# -*- coding: utf-8 -*-
"""HEADLINERS (Vol.11 proposal) — ten album covers, one per night, one genre each.

The owner, 22 Dec 2026: "show me headliners, think of something extremely
attractive and cool". The season is a music tour and a night's champions become
the artists on that night's album, so the covers ARE the idea: each has its own
type, palette and PRINT PROCESS, computed here from the player's cut-out —
halftone, contour lines grown out of the silhouette, line engraving, slit
glitch, duotone, screen-print. Genre conventions only; no real artist, label,
logo or cover is quoted.

  python3.13 ops/mock-headliners-covers.py && node ops/render-headliners.mjs covers
Pairs and titles are ILLUSTRATIVE.
"""
import base64
import importlib.util
import io
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V11 = os.path.join(HERE, "brand", "themes-vol11")
_s = importlib.util.spec_from_file_location("forts", os.path.join(HERE, "ops", "mock-forts.py"))
forts = importlib.util.module_from_spec(_s); _s.loader.exec_module(forts)
SP, R, FACE = forts.SP, forts.R, forts.FACE
S = 1000

NIGHTS = [  # genre, title, pair, date
    ("Rock", "No Let", ("Hassan Salhi", "Zak"), "Mon 4 Jan"),
    ("Disco", "Golden Point", ("Omer Al Rusheidi", "Jamal Hasni"), "Wed 6 Jan"),
    ("Hip-hop", "Off the Glass", ("Qusai", "A10"), "Mon 11 Jan"),
    ("Khaliji", "ليالي مسقط", ("Talal Hasni", "amjad"), "Wed 13 Jan"),
    ("Electronic", "Vibora", ("Hamed Amri", "Nawaf Wahaibi"), "Mon 18 Jan"),
    ("Jazz", "The Slow Lob", ("Aamir Al Saadi", "Basil"), "Wed 20 Jan"),
    ("Pop", "Bandeja!", ("Majdi", "Faris Namaani"), "Mon 25 Jan"),
    ("Funk", "Chiquita", ("Hamza", "Saif Bahlani"), "Wed 27 Jan"),
    ("Stadium", "Out of the Cage", ("Anas", "Said Habsi"), "Mon 1 Feb"),
    ("Encore", "One More Set", ("Mutaz Zadjali", "Sulieman"), "Wed 3 Feb"),
]
short = forts.short


def b64(im, fmt="PNG", **k):
    b = io.BytesIO(); im.save(b, fmt, **k)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()


def fonts():
    fam = {"Anton": "Anton", "Fam": "FamiljenGrotesk", "Protest": "ProtestRevolution", "Fraktur": "UnifrakturCook", "Shrik": "Shrikhand", "Lalezar": "Lalezar",
           "Mich": "Michroma", "Jost": "Jost", "Bagel": "BagelFatOne", "Bodoni": "BodoniModa-italic", "Marker": "PermanentMarker", "Aref": "ArefRuqaa", "ArchX": "ArchivoBlackX", "Sedg": "SedgwickAveDisplay", "Press": "PressStart2P"}
    out = ""
    for f, n in fam.items():
        for sub, rng in (("latin", "U+0000-00FF,U+2000-206F,U+2190-21FF,U+2212"), ("arabic", "U+0600-06FF,U+FB50-FDFF,U+FE70-FEFF")):
            p = os.path.join(V11, "fonts", f"{n}-{sub}.woff2")
            if os.path.exists(p):
                d = base64.b64encode(open(p, "rb").read()).decode()
                wt = "font-weight:400 800;" if f in ("Fam", "Jost") else ""
                out += f"@font-face{{font-family:'{f}';{wt}src:url(data:font/woff2;base64,{d}) format('woff2');unicode-range:{rng}}}"
    return out


# ---- the players, placed by the head ---------------------------------------
def place(cv, name, cx, cy, hh, flip=False):
    """Paste a cut-out so its head is centred on cx,cy and hh tall. The painted name banner is cropped off."""
    im = Image.open(os.path.join(SP, "showdown", "cut", R[name] + ".png")).convert("RGBA")
    fx, fy, fh = FACE[name]
    W, H = im.size
    im = im.crop((0, 0, W, int(H * .82)))
    a = im.getchannel("A").point(lambda v: 0 if v < 60 else min(255, int((v - 60) * 1.4))).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1))
    im.putalpha(a)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT); fx = 1 - fx
    k = hh / (fh * H)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    cv.alpha_composite(im, (0, 0)) if False else cv.paste(Image.alpha_composite(cv.crop((int(cx - fx * W * k), int(cy - fy * H * k), int(cx - fx * W * k) + im.width, int(cy - fy * H * k) + im.height)), im), (int(cx - fx * W * k), int(cy - fy * H * k)))
    return cv


def pair(a, b, pa, pb, front="a", size=S):
    cv = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    seq = [(b, pb), (a, pa)] if front == "a" else [(a, pa), (b, pb)]
    for n, p in seq:
        place(cv, n, *p)
    return cv


def lum(im, lo=2, hi=98, g=1.0):
    """Luminance 0..1 with contrast stretched over the person, alpha apart."""
    x = np.asarray(im).astype(np.float32); al = x[..., 3] / 255
    L = (x[..., 0] * .30 + x[..., 1] * .59 + x[..., 2] * .11)
    v = L[al > .5]; p, q = np.percentile(v, (lo, hi))
    return np.clip((L - p) / (q - p), 0, 1) ** g, al


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def out(col, al):
    return Image.fromarray(np.dstack([col, al * 255]).clip(0, 255).astype("uint8"))


def halftone(im, cell=9, ink="#111111", ang=30, g=.8, fill=None):
    L, al = lum(im, g=g)
    y, x = np.mgrid[0:im.height, 0:im.width].astype(np.float32)
    t = math.radians(ang); u = (x * math.cos(t) + y * math.sin(t)) * math.pi / cell; v = (-x * math.sin(t) + y * math.cos(t)) * math.pi / cell
    scr = (np.cos(u) * np.cos(v) + 1) / 2
    a = np.clip((scr * .92 + .04 - L) * 9 + .5, 0, 1)
    if fill:
        c = rgb(fill)[None, None] * (1 - a[..., None]) + rgb(ink)[None, None] * a[..., None]
        return out(c, al)
    return out(np.ones((*L.shape, 3)) * rgb(ink), a * al)


def steps(im, cols, g=1.0):
    """Screen-print: flat inks from dark to light."""
    im = im.filter(ImageFilter.MedianFilter(5))
    L, al = lum(im, g=g); n = len(cols)
    ix = np.clip((L * n).astype(int), 0, n - 1)
    return out(np.stack([rgb(c) for c in cols])[ix], al)


def duo(im, dark, light, g=1.0):
    L, al = lum(im, g=g)
    return out(rgb(dark) * (1 - L[..., None]) + rgb(light) * L[..., None], al)


def engrave(im, ink, pitch=9, ang=0, amp=7):
    """Lines whose thickness is the shadow, bent by the form."""
    L, al = lum(im, g=.85)
    Ls = cv2.GaussianBlur(L, (0, 0), 7)
    y, x = np.mgrid[0:im.height, 0:im.width].astype(np.float32)
    ph = (y + x * math.tan(math.radians(ang)) + Ls * amp * 3) % pitch / pitch
    d = np.abs(ph - .5) * 2
    a = np.clip(((1 - L) * 1.05 - d) * 5 + .5, 0, 1)
    return out(np.ones((*L.shape, 3)) * rgb(ink), a * al)


def glitch(im, seed=4):
    """Slit-scan: bands of the picture slide sideways, some stretched to threads."""
    r = np.random.default_rng(seed); x = np.asarray(im).copy(); y = 0
    while y < im.height:
        h = int(r.integers(6, 70)); k = r.random()
        if y > 90 and k < .42:
            x[y:y + h] = np.roll(x[y:y + h], int(r.normal(0, 95)), axis=1)
        if y > 330 and k > .90:
            c = int(r.integers(300, 700)); w = int(r.integers(160, 420)); x[y:y + h // 2, c:c + w] = x[y:y + h // 2, c:c + 1]
        y += h
    return Image.fromarray(x)


def contours(im, cols, w=27):
    """Bands that grow outward from the silhouette, wobbling as they go."""
    al = (np.asarray(im)[..., 3] > 128).astype(np.uint8)
    d = cv2.distanceTransform(1 - al, cv2.DIST_L2, 5)
    y, x = np.mgrid[0:im.height, 0:im.width].astype(np.float32)
    d = cv2.GaussianBlur(d, (0, 0), 5) + 16 * np.sin(x / 74 + d / 95) * np.clip(d / 160, 0, 1) + 13 * np.cos(y / 61 - d / 120) * np.clip(d / 160, 0, 1)
    ix = (d / w).astype(int) % len(cols)
    c = np.stack([rgb(k) for k in cols])[ix]
    return Image.fromarray(cv2.GaussianBlur(c, (0, 0), .7).clip(0, 255).astype("uint8"))


def sticker(im, w=13, col="#FFFFFF"):
    al = np.asarray(im)[..., 3]
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * w + 1,) * 2)
    b = out(np.ones((*al.shape, 3)) * rgb(col), cv2.GaussianBlur(cv2.dilate(al, k), (0, 0), 1) / 255.)
    return Image.alpha_composite(b, im)


def sil(im, col):
    return out(np.ones((im.height, im.width, 3)) * rgb(col), np.asarray(im)[..., 3] / 255.)


def img(im, st="", fmt="WEBP"):
    return f'<img src="{b64(im, fmt, quality=92)}" style="position:absolute;left:0;top:0;width:100%;height:100%;{st}">'


def T(txt, st):
    return f'<div class="t" style="{st}">{txt}</div>'


# ---- the ten ----------------------------------------------------------------
def c_rock():
    p = pair("Hassan Salhi", "Zak", (330, 400, 400), (735, 430, 330))
    rough = "".join(f'<path d="M{-40} {y} L{1040} {y - 60} L1040 {y + 30} L-40 {y + 96}Z" fill="#E1261C"/>' for y in (300, 400, 500))
    return (f'<div style="background:#E9E3D2" class="f"></div><svg class="f" viewBox="0 0 1000 1000"><filter id="rg"><feTurbulence baseFrequency=".035 .12" numOctaves="3" seed="3"/><feDisplacementMap in="SourceGraphic" scale="60"/></filter><g filter="url(#rg)">{rough}</g></svg>'
            + img(halftone(p, 8, "#0C0B0A", 32, .72, "#E9E3D2"))
            + T("No Let", "left:0;right:0;top:640px;text-align:center;font:330px/.9 Protest;color:#E1261C;transform:rotate(-5deg);text-shadow:7px 7px 0 #0C0B0A;white-space:nowrap")
            + '<div style="position:absolute;left:52px;top:44px;width:250px;height:58px;background:#0C0B0A;transform:rotate(-3deg)"></div>' + T("Hassan &amp; Zak", "left:72px;top:54px;font:34px Marker;color:#E9E3D2;transform:rotate(-3deg)"), "#0C0B0A")


def c_disco():
    p = pair("Omer Al Rusheidi", "Jamal Hasni", (350, 370, 330), (690, 420, 330), "b")
    cols = ["#FFE9C2", "#FF9A1F", "#F2541B", "#D81E5B", "#7A1033"]
    rings = "".join(f'<circle cx="500" cy="1010" r="{980 - i * 62}" fill="{cols[i % 5]}"/>' for i in range(11))
    return (f'<div class="f" style="background:#3B0D1A"></div><svg class="f" viewBox="0 0 1000 1000">{rings}</svg>'
            + img(steps(p, ["#3B0D1A", "#8C1838", "#E0482A", "#FFB23E", "#FFE9C2"], .85))
            + '<div class="f" style="background:linear-gradient(transparent 60%,#3B0D1A 88%)"></div>'
            + T("Golden<br>Point", "left:0;right:0;top:676px;text-align:center;font:172px/.84 Shrik;color:#FFE9C2;text-shadow:0 5px 0 #FF9A1F,0 10px 0 #F2541B,0 15px 0 #D81E5B")
            + T("Omer &amp; Jamal", "left:0;right:0;top:36px;text-align:center;font:44px Shrik;color:#FFE9C2"), "#3B0D1A")


def c_hiphop():
    p = pair("Qusai", "A10", (330, 420, 430), (715, 400, 390))
    gold = "background:linear-gradient(180deg,#FFF6C9 0%,#F6CE55 28%,#A86A10 50%,#FFE58A 54%,#D49A24 78%,#7A4708 100%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 4px 0 #2B1602) drop-shadow(0 12px 14px rgba(0,0,0,.65))"
    rays = "".join(f'<path d="M500 420 L{500 + 1200 * math.cos(math.radians(a)):.0f} {420 + 1200 * math.sin(math.radians(a)):.0f} L{500 + 1200 * math.cos(math.radians(a + 7.5)):.0f} {420 + 1200 * math.sin(math.radians(a + 7.5)):.0f}Z" fill="#0B3FA8"/>' for a in range(0, 360, 15))
    return (f'<div class="f" style="background:#1560E0"></div><svg class="f" viewBox="0 0 1000 1000">{rays}</svg>' + img(sticker(p, 11))
            + '<div class="f" style="background:linear-gradient(transparent 55%,rgba(3,14,48,.92) 90%)"></div>'
            + T("Off the", "left:46px;top:634px;font:150px/1 Fraktur;" + gold) + T("Glass", "left:0;right:20px;top:690px;text-align:right;font:330px/1 Fraktur;" + gold)
            + T("Qusai × A10", "left:52px;top:36px;font:46px Anton;letter-spacing:.02em;color:#fff"), "#030E30")


def sadu(y, k=1):
    """A Sadu-style woven band: diamonds between rules."""
    u = 100
    s = f'<g transform="translate(0 {y})"><rect width="1000" height="96" fill="#8E1B1B"/><rect y="0" width="1000" height="9" fill="#F4E6C3"/><rect y="87" width="1000" height="9" fill="#F4E6C3"/><rect y="13" width="1000" height="6" fill="#15110F"/><rect y="77" width="1000" height="6" fill="#15110F"/>'
    for i in range(10):
        x = i * u
        s += (f'<path d="M{x} 48 L{x + 50} 20 L{x + 100} 48 L{x + 50} 76Z" fill="#15110F"/><path d="M{x + 18} 48 L{x + 50} 30 L{x + 82} 48 L{x + 50} 66Z" fill="#F4E6C3"/><path d="M{x + 36} 48 L{x + 50} 40 L{x + 64} 48 L{x + 50} 56Z" fill="#E08A1E"/>'
              f'<path d="M{x - 14} 20 h28 l-14 13z M{x - 14} 76 h28 l-14 -13z" fill="#E08A1E"/>')
    return s + "</g>"


def c_khaliji():
    p = pair("Talal Hasni", "amjad", (320, 400, 350), (700, 390, 330), "b")
    return ('<div class="f" style="background:radial-gradient(70% 55% at 50% 40%,#FFD9A0,#F08E4B 45%,#0E8379 100%)"></div>' + img(p)
            + '<div class="f" style="background:linear-gradient(transparent 56%,rgba(6,62,58,.95) 84%)"></div>'
            + f'<svg class="f" viewBox="0 0 1000 1000">{sadu(0)}{sadu(904)}</svg>'
            + T("ليالي مسقط", "left:0;right:0;top:640px;text-align:center;white-space:nowrap;font:196px/1 Lalezar;color:#FFE14D;-webkit-text-stroke:16px #A3161A;paint-order:stroke fill;filter:drop-shadow(0 8px 0 rgba(0,0,0,.35))")
            + T("طلال وأمجد", "left:0;right:0;top:826px;text-align:center;font:58px/1 Lalezar;color:#fff"), "#063E3A")


def c_electro():
    p = pair("Hamed Amri", "Nawaf Wahaibi", (330, 400, 390), (700, 430, 400))
    g = glitch(p)
    return ('<div class="f" style="background:#D4D9DC"></div>' + img(sil(glitch(p, 9), "#C6FF1A"), "transform:translate(26px,-8px)") + img(engrave(g, "#07090A", 8, 0, 6))
            + '<div style="position:absolute;left:0;right:0;top:788px;bottom:0;background:#07090A"></div>' + T("VIBORA", "left:0;right:0;top:810px;text-align:center;font:158px/1 Mich;color:#C6FF1A;letter-spacing:-.03em")
            + T("HAMED", "left:44px;top:42px;font:30px Mich;color:#07090A") + T("NAWAF", "right:44px;top:42px;font:30px Mich;color:#07090A"), "#07090A")


def c_jazz():
    p = Image.new("RGBA", (S, S), (0, 0, 0, 0)); place(p, "Basil", 330, 610, 300); place(p, "Aamir Al Saadi", 680, 450, 440)
    balls = "".join(f'<circle cx="{560 + (i % 5) * 88}" cy="{76 + (i // 5) * 88}" r="{[34, 34, 14, 34, 34, 34, 24, 34, 34, 14][i]}" fill="{"#FF5A1F" if i in (2, 6, 9) else "#F3EFE4"}"/>' for i in range(10))
    return ('<div class="f" style="background:#1238C8"></div>' + img(duo(p, "#07134A", "#BFD2FF", .9))
            + f'<svg class="f" viewBox="0 0 1000 1000">{balls}</svg>'
            + T("the<br>slow<br>lob", "left:34px;top:30px;font:700 124px/.80 Jost;color:#F3EFE4;letter-spacing:-.05em")
            + '<div style="position:absolute;left:0;right:0;bottom:0;height:150px;background:#F3EFE4"></div>'
            + T("aamir and basil", "left:36px;bottom:42px;font:700 64px/1 Jost;color:#1238C8;letter-spacing:-.04em") + T("live at al hail", "right:36px;bottom:46px;font:500 38px/1 Jost;color:#1238C8;letter-spacing:-.02em"), "#07134A")


def c_pop():
    quads = [("Majdi", "#FF3E8A", ["#4A0030", "#C2005E", "#FFD23F", "#FFF4C2"], 0, 0), ("Faris Namaani", "#23D5C6", ["#06305E", "#0A6BD1", "#FF8FC2", "#FFF0F6"], 500, 0),
             ("Faris Namaani", "#FFD23F", ["#5A0F8C", "#E8308C", "#FF9A3D", "#FFF7D6"], 0, 500), ("Majdi", "#5B5BFF", ["#160B52", "#FF4FA3", "#8DF7D2", "#F5FFFB"], 500, 500)]
    h = ""
    for n, bgc, cols, x, y in quads:
        q = Image.new("RGBA", (500, 500), (0, 0, 0, 0)); place(q, n, 250, 238, 330)
        h += f'<div style="position:absolute;left:{x}px;top:{y}px;width:500px;height:500px;background:{bgc};overflow:hidden">{img(steps(q, cols, .85))}</div>'
    return (h + T("Bandeja!", "left:0;right:0;top:392px;text-align:center;font:216px/1 Bagel;color:#fff;-webkit-text-stroke:30px #1A0B2E;paint-order:stroke fill;transform:rotate(-6deg)")
            + T("Majdi + Faris", "left:0;right:0;bottom:36px;text-align:center;font:50px Bagel;color:#fff;-webkit-text-stroke:14px #1A0B2E;paint-order:stroke fill"), "#1A0B2E")


def c_funk():
    p = pair("Hamza", "Saif Bahlani", (330, 470, 330), (690, 500, 330))
    return (img(contours(p, ["#FF5A1F", "#FFE3A3", "#E61E6E", "#FFB400", "#0A7D5A", "#FFE3A3"])) + img(steps(p, ["#2A0A2E", "#8A1550", "#F0582B", "#FFC247", "#FFF0CF"], .9))
            + T("Chiquita", "left:0;right:0;top:744px;text-align:center;font:196px/1 Shrik;color:#FFE3A3;-webkit-text-stroke:24px #2A0A2E;paint-order:stroke fill;transform:rotate(-4deg)")
            + T("Hamza &amp; Saif", "left:0;right:0;top:30px;text-align:center;font:54px Shrik;color:#FFF0CF;-webkit-text-stroke:18px #2A0A2E;paint-order:stroke fill"), "#2A0A2E")


def c_stadium():
    p = pair("Anas", "Said Habsi", (320, 470, 290), (690, 470, 290))
    r = np.random.default_rng(2)
    beams = "".join(f'<path d="M{x} -20 L{x + a - 95} 1000 L{x + a + 95} 1000Z" fill="url(#bm)"/>' for x, a in ((120, 260), (300, 60), (430, 230), (570, -230), (700, -60), (880, -260)))
    crowd = "".join(f'<circle cx="{r.uniform(0, 1000):.0f}" cy="{690 + 300 * r.random() ** .7:.0f}" r="{r.uniform(1.2, 4.4):.1f}" fill="#fff" opacity="{r.uniform(.35, 1):.2f}"/>' for _ in range(420))
    rim = Image.alpha_composite(sil(p, "#05070C"), out(np.asarray(p)[..., :3].astype(np.float32) * .34, np.asarray(p)[..., 3] / 255. * .9))
    return ('<div class="f" style="background:radial-gradient(60% 50% at 50% 36%,#DCEBFF,#3E7BFF 38%,#071A4A 78%)"></div><svg class="f" viewBox="0 0 1000 1000"><defs><linearGradient id="bm" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            f'{beams}</svg>' + img(rim, "filter:drop-shadow(0 0 14px rgba(255,255,255,.95))") + f'<div class="f" style="background:linear-gradient(transparent 62%,#030814 82%)"></div><svg class="f" viewBox="0 0 1000 1000">{crowd}</svg>'
            + T("OUT OF THE CAGE", "left:36px;right:36px;top:748px;text-align:center;font:146px/1 Anton;color:#fff;white-space:nowrap;letter-spacing:-.01em") + T("Anas &amp; Said", "left:0;right:0;top:912px;text-align:center;font:50px Anton;color:#fff;letter-spacing:.02em"), "#030814")


def c_encore():
    p = pair("Mutaz Zadjali", "Sulieman", (330, 410, 340), (690, 430, 360))
    return ('<div class="f" style="background:linear-gradient(118deg,#8F6414,#F7DE8E 22%,#C6922B 38%,#FFF1B8 52%,#B67F1E 68%,#F2D27A 84%,#8A5D10)"></div>' + img(engrave(p, "#1B1003", 7, 14, 6))
            + '<div style="position:absolute;inset:26px;border:4px solid #1B1003"></div>'
            + '<div style="position:absolute;left:26px;right:26px;bottom:26px;height:262px;background:#1B1003"></div>'
            + T("One More Set", "left:0;right:0;top:744px;text-align:center;font:900 140px/1 Bodoni;font-style:italic;color:#F5D98A;letter-spacing:-.03em;white-space:nowrap") + T("Mutaz &amp; Sulieman", "left:0;right:0;top:896px;text-align:center;font:900 44px/1 Bodoni;font-style:italic;color:#F5D98A"), "#1B1003")


COVERS = [c_rock, c_disco, c_hiphop, c_khaliji, c_electro, c_jazz, c_pop, c_funk, c_stadium, c_encore]
CSS = fonts() + """*{margin:0;padding:0;box-sizing:border-box}body{background:#222}
.cv{position:relative;width:1000px;height:1000px;overflow:hidden}.f{position:absolute;inset:0;width:100%;height:100%}.t{position:absolute}"""

if __name__ == "__main__":
    h = "".join(f'<div class="cv" id="c{i + 1}">{f()[0]}</div>' for i, f in enumerate(COVERS))
    open(os.path.join(SP, "headliners-covers.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>{h}")
    print("covers page written")
