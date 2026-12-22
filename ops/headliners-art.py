# -*- coding: utf-8 -*-
"""HEADLINERS (Vol.11): the tour's own artwork, and the wordmark as outlines.

Nothing here hints at a genre: ten numbered night posters and six posters of the
players printed as halftone, all in the tour's orange, black and paper. A night's
own artwork replaces its number when the genre is revealed (ops/headliners-reveal.js).

  python3.13 ops/headliners-art.py     -> brand/headliners/art/, brand/headliners/mark.json
"""
import importlib.util, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "brand", "headliners"); ART = os.path.join(OUT, "art")
ANTON = os.path.join(HERE, "brand/themes-vol11/fonts/Anton-latin.woff2")
_s = importlib.util.spec_from_file_location("cov", os.path.join(HERE, "ops", "mock-headliners-covers.py"))
c = importlib.util.module_from_spec(_s); _s.loader.exec_module(c)
OR, BK, PA = "#FF4A14", "#0B0B0C", "#F0F2F5"
W, H = 1200, 1600
LV = (.62, .86, .70, 1, .78, .54, .92, .66, 1, .74)      # each letter's level, the approved mark


def mark():
    f = TTFont(ANTON); gs, cm = f.getGlyphSet(), f.getBestCmap()
    cap = f["OS/2"].sCapHeight or 1500; x = 0; ls = []
    for ch, v in zip("HEADLINERS", LV):
        g = gs[cm[ord(ch)]]; p = SVGPathPen(gs, ntos=lambda n: str(round(n)))
        k = 1000 / cap
        g.draw(TransformPen(p, (k * .62, 0, 0, -k * v, x, 1000)))
        ls.append({"d": p.getCommands(), "v": v}); x += g.width * k * .62
    json.dump({"w": round(x), "h": 1000, "letters": ls}, open(os.path.join(OUT, "mark.json"), "w"))
    print("mark", round(x), "x 1000")


def ttf():
    p = os.path.join(c.SP, "anton.ttf")
    if not os.path.exists(p):
        f = TTFont(ANTON); f.flavor = None; f.save(p)
    return p


def save(im, name):
    im = im.convert("RGB"); im.save(os.path.join(ART, name + ".jpg"), quality=86, optimize=True)
    for w in (480, 1200, 1600):          # the widths mhSrcSet asks for; 1600 is this art's own 1200
        q = min(w, W); im.resize((q, round(H * q / W)), Image.LANCZOS).save(os.path.join(ART, f"{name}-{w}.webp"), quality=80, method=5)


def night(n):
    bg, fg = [(OR, BK), (BK, PA), (PA, BK), (BK, OR), (OR, PA)][(n - 1) % 5]
    im = Image.new("RGB", (W * 2, H * 2), bg); d = ImageDraw.Draw(im); t = str(n)
    s = 3000
    while True:
        f = ImageFont.truetype(ttf(), s); b = d.textbbox((0, 0), t, font=f)
        if b[2] - b[0] <= W * 2 * .92 and b[3] - b[1] <= H * 2 * .84: break
        s -= 40
    d.text(((W * 2 - (b[2] - b[0])) / 2 - b[0], (H * 2 - (b[3] - b[1])) / 2 - b[1]), t, font=f, fill=fg)
    save(im.resize((W, H), Image.LANCZOS), f"art-n{n:02d}")


POST = [  # name, head x, head y, head height, ink, ground
    ("Qusai", 640, 640, 700, BK, OR), ("Hamza", 560, 640, 690, PA, BK), ("Aamir Al Saadi", 640, 640, 690, OR, PA),
    ("Hassan Salhi", 600, 650, 690, BK, PA), ("Majdi", 640, 640, 690, OR, BK), ("Hamed Amri", 600, 640, 690, PA, OR)]


def poster(i):
    n, x, y, h, ink, bg = POST[i]
    q = Image.new("RGBA", (W, H + 400), (0, 0, 0, 0)); c.place(q, n, x, y, h); q = q.crop((0, 0, W, H))
    if ink != BK and bg == BK or ink == PA:      # light ink on a dark ground prints the HIGHLIGHTS
        a = np.asarray(q).copy(); a[..., :3] = 255 - a[..., :3]; q = Image.fromarray(a)
    ht = c.halftone(q, 8, ink, 30, .8)
    im = Image.new("RGBA", (W, H), bg); im.alpha_composite(ht if isinstance(ht, Image.Image) else Image.fromarray(ht))
    save(im, f"art-t{i + 1}")
    return n


if __name__ == "__main__":
    mark(); ttf()
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(night, range(1, 11))); print(list(ex.map(poster, range(len(POST)))))
