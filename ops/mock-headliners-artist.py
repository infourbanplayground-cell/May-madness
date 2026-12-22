# -*- coding: utf-8 -*-
"""HEADLINERS, the ARTIST PHOTO test (owner, 22 Dec 2026: "especially all player portraits", with one phone photo from the
car park): one real photo, cut out, put through the first four nights' print processes. Nothing about the person is redrawn.
  python3.13 ops/mock-headliners-artist.py <cutout.png> && node ops/render-headliners.mjs artist
Head place in the cut-out: HEAD=cx,cy,height as shares of it."""
import importlib.util, os, sys
import cv2, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
s = importlib.util.spec_from_file_location("C", os.path.join(os.path.dirname(os.path.abspath(__file__)), "mock-headliners-covers.py")); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
W, H = 1080, 1350; SRC = Image.open(sys.argv[1]).convert("RGBA"); FX, FY, FH = [float(v) for v in os.environ.get("HEAD", ".50,.27,.37").split(",")]
a = SRC.getchannel("A").point(lambda v: 0 if v < 40 else min(255, int((v - 40) * 1.3))).filter(ImageFilter.MinFilter(3)); x = np.asarray(SRC.convert("RGB")).astype(np.float32); m = np.asarray(a) > 128
# phone light is flat and a little green: take the green down and lift LOCAL contrast, but keep the person's own overall lightness,
# so nobody's skin comes out paler (or darker) than it is
x[..., 1] *= .965; lab = cv2.cvtColor(x.clip(0, 255).astype("uint8"), cv2.COLOR_RGB2LAB).astype(np.float32); L0 = lab[..., 0].copy(); L1 = cv2.createCLAHE(1.6, (5, 5)).apply(L0.astype("uint8")).astype(np.float32)
lab[..., 0] = np.clip(L1 - cv2.GaussianBlur(L1, (0, 0), 60) + cv2.GaussianBlur(L0, (0, 0), 60), 0, 255); SRC = Image.fromarray(cv2.cvtColor(lab.astype("uint8"), cv2.COLOR_LAB2RGB)); SRC.putalpha(a)

def put(cx, cy, hh, rot=0, size=(W, H)):
    k = hh / (FH * SRC.height); im = SRC.resize((round(SRC.width * k), round(SRC.height * k)), Image.LANCZOS); cv = Image.new("RGBA", size, (0, 0, 0, 0)); cv.paste(im, (round(cx - FX * im.width), round(cy - FY * im.height)), im); return cv.rotate(rot, Image.BICUBIC, center=(cx, cy)) if rot else cv
def img(im, st=""): return f'<img src="{C.b64(im, "WEBP", quality=93)}" style="position:absolute;left:0;top:0;width:{im.width}px;height:{im.height}px;{st}">'
T = C.T; rgb, out = C.rgb, C.out


def rock():
    p = put(540, 560, 640); r = np.random.default_rng(5); h = C.halftone(p, 8, "#0C0B0A", 32, .80, "#E9E3D2"); big = C.halftone(put(566, 520, 800), 10, "#0C0B0A", 32, .85, "#E9E3D2")
    def rip(y, amp, sd): q = np.random.default_rng(sd); v = np.cumsum(q.normal(0, 1, 70)); v = (v - v.mean()) / v.std() * amp + q.normal(0, 5, 70); return [(i * (W + 40) / 69 - 20, y + v[i]) for i in range(70)]
    e = rip(800, 26, 8); pts = " ".join(f"{a:.0f}px {b:.0f}px," for a, b in e); pl = " ".join(f"{a:.0f},{b:.0f}" for a, b in e)
    return ('<div class="f" style="background:#E1261C"></div>' + img(big, "filter:contrast(1.1);mix-blend-mode:multiply")
            + f'<svg class="f" viewBox="0 0 {W} {H}"><polygon points="{pl} {W + 20},{H + 20} -20,{H + 20}" transform="translate(0 -17)" fill="#fff"/></svg><div class="f" style="clip-path:polygon({pts} 1120px 1400px, -20px 1400px);background:#E9E3D2">' + img(C.halftone(put(520, 566, 800, 3), 10, "#0C0B0A", 32, .80, "#E9E3D2")) + "</div>"
            + T("No Let", "left:0;right:0;top:985px;text-align:center;font:330px/.9 Protest;color:#E1261C;transform:rotate(-5deg);text-shadow:8px 8px 0 #0C0B0A;white-space:nowrap"), "#0C0B0A")


def disco():
    cols = ["#FFE9C2", "#FF9A1F", "#F2541B", "#D81E5B", "#7A1033"]; rings = "".join(f'<circle cx="540" cy="560" r="{1040 - i * 74}" fill="{cols[i % 5]}"/>' for i in range(14)); pr = C.steps(put(540, 540, 560), ["#3B0D1A", "#8C1838", "#E0482A", "#FFB23E", "#FFE9C2"], .78)
    e1 = C.sil(put(540, 540, 560), "#D81E5B"); e2 = C.sil(put(540, 540, 560), "#FF9A1F")
    return (f'<svg class="f" viewBox="0 0 {W} {H}">{rings}</svg>' + img(e1, "transform:translate(-86px,0)") + img(e1, "transform:translate(86px,0)") + img(e2, "transform:translate(-43px,0)") + img(e2, "transform:translate(43px,0)") + img(pr) + '<div class="f" style="background:linear-gradient(transparent 62%,#3B0D1A 86%)"></div>'
            + T("Golden<br>Point", "left:0;right:0;top:952px;text-align:center;font:208px/.84 Shrik;color:#FFE9C2;text-shadow:0 6px 0 #FF9A1F,0 12px 0 #F2541B,0 18px 0 #D81E5B"), "#3B0D1A")


def hiphop():
    p = put(540, 520, 620); k = p.getchannel("A").point(lambda v: 255 if v > 150 else 0).filter(ImageFilter.MedianFilter(9)); hard = p.copy(); hard.putalpha(k); gold = "background:linear-gradient(180deg,#FFF6C9 0%,#F6CE55 28%,#A86A10 50%,#FFE58A 54%,#D49A24 78%,#7A4708 100%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 5px 0 #2B1602) drop-shadow(0 14px 16px rgba(0,0,0,.65))"; import math
    rays = "".join(f'<path d="M540 520 L{540 + 1500 * math.cos(math.radians(q)):.0f} {520 + 1500 * math.sin(math.radians(q)):.0f} L{540 + 1500 * math.cos(math.radians(q + 7.5)):.0f} {520 + 1500 * math.sin(math.radians(q + 7.5)):.0f}Z" fill="#0B3FA8"/>' for q in range(0, 360, 15)); bulbs = "".join(f'<circle cx="{540 + 455 * math.cos(math.radians(q)):.0f}" cy="{520 + 455 * math.sin(math.radians(q)):.0f}" r="11" fill="#FFF6C9"/>' for q in range(0, 360, 10))
    return (f'<div class="f" style="background:#1560E0"></div><svg class="f" viewBox="0 0 {W} {H}"><defs><linearGradient id="gd" x2="0" y2="1"><stop offset="0" stop-color="#FFF0B0"/><stop offset=".5" stop-color="#C98A1C"/><stop offset="1" stop-color="#FFE07A"/></linearGradient></defs>{rays}<circle cx="540" cy="520" r="455" fill="#071C55" stroke="url(#gd)" stroke-width="58"/>{bulbs}</svg>'
            + img(C.sticker(hard, 13)) + img(p) + '<div class="f" style="background:linear-gradient(transparent 58%,rgba(3,14,48,.95) 88%)"></div>' + T("Off the", "left:70px;top:900px;font:150px/1 Fraktur;" + gold) + T("Glass", "left:0;right:40px;top:960px;text-align:right;font:350px/1 Fraktur;" + gold), "#030E30")


def khaliji():
    p = put(540, 560, 560); g = np.asarray(p).copy(); q = cv2.bilateralFilter(cv2.bilateralFilter(g[..., :3], 9, 34, 9), 9, 34, 9).astype(np.float32); L = q.mean(2, keepdims=True); q = (L + (q - L) * 1.32) * (1.05, .99, .90) + (5, 2, -4); g[..., :3] = q.clip(0, 255); p = Image.fromarray(g); import math
    u = lambda y: C.sadu(y).replace('transform="translate(0', 'transform="scale(1.08) translate(0'); star = "".join(f'<rect x="-430" y="-430" width="860" height="860" transform="translate(540 560) rotate({k})" fill="none" stroke="#FFE9BE" stroke-width="{w}" opacity="{o}"/>' for k, w, o in ((0, 12, .9), (45, 12, .9), (0, 60, .16), (45, 60, .16)))
    return (f'<div class="f" style="background:radial-gradient(60% 46% at 50% 42%,#FFD9A0,#F08E4B 46%,#0E8379 100%)"></div><svg class="f" viewBox="0 0 {W} {H}">{star}</svg>' + img(p, "filter:drop-shadow(0 10px 26px rgba(80,24,0,.45))") + '<div class="f" style="background:linear-gradient(transparent 58%,rgba(6,62,58,.96) 82%)"></div>'
            + f'<svg class="f" viewBox="0 0 {W} {H}">{u(0)}{u(1154)}</svg>' + T("ليالي مسقط", "left:0;right:0;top:962px;text-align:center;white-space:nowrap;font:236px/1 Lalezar;color:#FFE14D;-webkit-text-stroke:18px #A3161A;paint-order:stroke fill;filter:drop-shadow(0 9px 0 rgba(0,0,0,.35))"), "#063E3A")


h = "".join(f'<div class="cv" id="{f.__name__}">{f()[0]}</div>' for f in (rock, disco, hiphop, khaliji))
open(os.path.join(C.SP, "headliners-artist.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{C.CSS}.cv{{width:{W}px;height:{H}px}}</style>{h}")
