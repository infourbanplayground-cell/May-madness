# -*- coding: utf-8 -*-
"""HEADLINERS night looks, second pass (owner, 23 Dec: "i like rock ... hip hop and khaleeji are too cartoony").
Rock's own rules for every night: ONE real surface, two inks and one accent, one typeface that belongs to the music, players as
black-and-white (or one-ink) PHOTOGRAPHS, nothing drawn as an icon: no rays, bling, cassettes, stickers, rainbows, rounded cards.
The buttons stay at the same coordinates as every other look. ILLUSTRATIVE figures.
  $S/bv/bin/python ops/headliners-walls3d.py concrete|lattice|curtain $S/wall/<name>.png   (about 80 s each)
  python3.13 ops/mock-headliners-looks2.py && node ops/render-headliners.mjs looks2"""
import importlib.util, os
import cv2, numpy as np
from PIL import Image, ImageEnhance
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("lk", os.path.join(HERE, "ops", "mock-headliners-looks.py")); L = importlib.util.module_from_spec(_s); _s.loader.exec_module(L)
c, short, C4 = L.c, L.short, L.C4


def wall(n, bright=1., sat=1., con=1.):
    im = Image.open(os.path.join(c.SP, "wall", n + ".png")).convert("RGB")
    for E, v in ((ImageEnhance.Brightness, bright), (ImageEnhance.Color, sat), (ImageEnhance.Contrast, con)): im = E(im).enhance(v)
    return c.b64(im, "JPEG", quality=92)


def photo(q, dark, light, w=470, h=232, hh=168, flip=False, g=1.05, seed=1, dy=0):
    """A pair as one photograph: heads side by side, one ink, one lamp from the outside, fading into the ground."""
    cv = Image.new("RGBA", (w, h + 60), (0, 0, 0, 0)); xs = (128, 292) if not flip else (w - 292, w - 128)
    c.place(cv, q[1], xs[1], 122 + dy, hh * .97); c.place(cv, q[0], xs[0], 118 + dy, hh); a = np.asarray(cv.crop((0, 0, w, h))).astype(np.float32); al = a[..., 3] / 255
    G = a[..., 0] * .22 + a[..., 1] * .62 + a[..., 2] * .16; G = cv2.createCLAHE(1.6, (4, 4)).apply(G.clip(0, 255).astype("uint8")).astype(np.float32)          # green-heavy: undoes the paintings' orange light
    G = cv2.bilateralFilter(G, 5, 22, 3); p, z = np.percentile(G[al > .5], (3, 98)); G = np.clip((G - p) / (z - p), 0, 1) ** g; G = G * G * (3 - 2 * G) * .55 + G * .45
    x = np.linspace(0, 1, w)[None]; x = x if not flip else 1 - x; y = np.linspace(0, 1, h)[:, None]
    G = np.clip(G * (1.1 - .32 * x) + np.random.default_rng(seed).normal(0, .035, G.shape), 0, 1); al = al * np.clip((1.02 - y) / .3, 0, 1) * np.clip(x / .05, 0, 1) * np.clip((1 - x) / .12, 0, 1)
    return c.b64(c.out(c.rgb(dark) * (1 - G[..., None]) + c.rgb(light) * G[..., None], al), "WEBP", quality=92)


def rows(ground, dark, light, ink, score, small, nm, extra="", lab=lambda i: f"Court {i}", line="", sep="-", top=312, **P):
    o = ""
    for i, (l, r, x, y) in enumerate(C4):
        t = top + i * 250
        o += (f'<div class="a" style="left:32px;right:32px;top:{t}px;height:232px;background:{ground};overflow:hidden;{extra}"><img class="a" src="{photo(l, dark, light, seed=i, **P)}" style="left:0;top:0"><img class="a" src="{photo(r, dark, light, flip=True, seed=i + 9, **P)}" style="right:0;top:0">'
              f'<div class="a" style="left:0;right:0;bottom:0;height:96px;background:linear-gradient(transparent,{dark}e6 70%)"></div>{line}'
              f'<div class="a n" style="left:26px;bottom:16px;{nm};color:{ink}">{short(l[0])} &amp; {short(l[1])}</div><div class="a n" style="right:26px;bottom:16px;{nm};color:{ink}">{short(r[0])} &amp; {short(r[1])}</div>'
              f'<div class="a n" style="left:360px;right:360px;top:{score[1]}px;text-align:center;{score[0]}">{x}{sep}{y}</div><div class="a n" style="left:360px;right:360px;top:20px;text-align:center;{small}">{lab(i + 1)}</div></div>')
    return o


def board(i, bg, ink, inner): return f'<div class="board" id="hl2-{i}" style="background:#000 url({bg}) center/cover;color:{ink}">{inner}<div class="tag" style="bottom:2px">Mockup</div></div>'


def hiphop():
    K, B, Y = "#0B0B0B", "#EDEAE3", "#F2B21B"
    o = rows(K, K, "#F1EEE8", B, (f"font:900 128px/1 ArchX;letter-spacing:-.07em;color:{B}", 62), f"font:900 25px/1 ArchX;color:{Y}", "font:700 34px/1 Fam", "box-shadow:0 3px 0 rgba(0,0,0,.35),0 16px 26px rgba(0,0,0,.35)", hh=222, dy=6)
    return board("hiphop", wall("concrete", 1.06, .5, 1.06), K, f'<div class="a n" style="left:26px;top:4px;font:900 200px/1 ArchX;letter-spacing:-.085em;mix-blend-mode:multiply;opacity:.94">Hip-hop</div>'
        f'<div class="a n" style="left:36px;top:256px;font:700 34px/1 Fam">Night 3. Tap your court to add a score.</div><div class="a n" style="right:36px;top:250px;font:900 44px/1 ArchX;letter-spacing:-.04em">18:42</div>{o}'
        + L.nxt(K, B, "ArchX", "Next up", 0, "#4A4843", 44) + L.dock(K, Y, K, B, K, B, K, B, "ArchX", 0, 46))


def khaliji():
    D, SA, BR = "#07130F", "#EBDDBF", "#C9994E"; AR = "٠١٢٣٤٥٦٧٨٩"
    ln = f'<div class="a" style="left:0;right:0;top:0;height:2px;background:{BR}"></div><div class="a" style="left:0;right:0;bottom:0;height:2px;background:{BR}"></div>'
    o = rows(D + "F2", D, "#F0DDB8", SA, (f"font:700 122px/1 Aref;color:{SA}", 70), f"font:700 33px/1 Aref;color:{BR}", "font:700 34px/1 Fam", "box-shadow:0 18px 34px rgba(0,0,0,.55)", lambda i: f"ملعب {AR[i]}", ln)
    return board("khaliji", wall("lattice", 1.22, .9, 1.04), SA, f'<div class="a" style="left:0;right:0;top:0;height:330px;background:linear-gradient(200deg,transparent 10%,{D}b8 75%)"></div><div class="a n" dir="rtl" style="right:40px;top:18px;font:700 176px/1.25 Aref;color:{SA};text-shadow:0 3px 14px rgba(0,0,0,.75)">ليلة خليجية</div>'
        f'<div class="a n" style="left:40px;top:84px;font:700 62px/1 Aref;text-shadow:0 2px 10px #000">18:42</div><div class="a n" style="left:40px;top:250px;font:700 34px/1 Fam;text-shadow:0 2px 10px #000">Night 4. Tap your court.</div>{o}'
        + L.nxt(D, SA, "Aref", 'Next on stage <span style="float:right" dir="rtl">الأغنية القادمة</span>', 0, "#4B4027", 46) + L.dock(D, BR, D, SA, D, SA, "#040B09", SA, "Aref", 0, 58))


def disco():
    D, CR, OR = "#16040A", "#FBE8D3", "#FF6B2C"
    o = rows(D + "EB", D, "#FFE3CF", CR, (f"font:900 132px/1 Bodoni;font-style:italic;letter-spacing:-.04em;color:{CR}", 62), f"font:700 28px/1 Fam;color:{OR}", "font:700 34px/1 Fam", "box-shadow:0 18px 34px rgba(0,0,0,.5)", sep='<span style="font:700 84px/1 Fam;vertical-align:14px;margin:0 10px">-</span>')
    return board("disco", wall("curtain", 1.45, .82, 1.0), CR, f'<div class="a n" style="left:30px;top:6px;font:900 236px/1 Bodoni;font-style:italic;letter-spacing:-.055em;text-shadow:0 4px 18px rgba(0,0,0,.6)">Disco</div>'
        f'<div class="a n" style="left:42px;top:250px;font:700 34px/1 Fam;text-shadow:0 2px 10px #000">Night 2. Tap your court to add a score.</div><div class="a n" style="right:40px;top:56px;font:700 52px/1 Fam;text-shadow:0 2px 12px #000">18:42</div>{o}'
        + L.nxt(D, CR, "Bodoni", '<i style="font-weight:900">Next on stage</i>', 0, "#57202B", 50) + L.dock(D, OR, D, CR, D, CR, "#0C0206", CR, "Bodoni", 0, 60, ex="font-style:italic;font-weight:900"))


if __name__ == "__main__":
    open(os.path.join(c.SP, "headliners-looks2.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{L.k.CSS}</style>" + disco() + hiphop() + khaliji()); print("looks2 written")
