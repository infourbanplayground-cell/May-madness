#!/usr/bin/env python3
"""Grade and titles for the mock-up stills of ops/heist-glass3d.py:  python3 ops/heist-glass-stills.py <work> <in dir> <out dir>   (<work>: c.ttf, w.ttf)"""
import os, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK, IN, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); W, H = 1080, 1920; CREAM, GOLD = (250, 242, 228), (255, 204, 98)
def grade(n):
    a = cv2.resize(cv2.imread(f"{IN}/{n}.png"), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); hi = np.clip(a - 150, 0, 105) * 1.6; a += sum(cv2.GaussianBlur(hi, (0, 0), s) * k for s, k in ((6, .26), (28, .26), (90, .30))); a = 255 * np.clip(a / 255, 0, 1) ** .94; y, x = np.mgrid[0:H, 0:W]; a *= (1 - .30 * (((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2) * 2)[..., None]; a += np.random.default_rng(1).normal(0, 3, (H, W, 1)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[..., ::-1])
def put(im, L):
    t = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(t)
    for s, f, z, y, col, tr in L:
        while 1:
            q = ImageFont.truetype(f"{WK}/{f}.ttf", z); w = sum(q.getlength(c) + tr * z for c in s) - tr * z
            if w <= 900: break
            z -= 2
        x = (W - w) / 2
        for c in s: g.text((x, y), c, col, q, anchor="lm"); x += q.getlength(c) + tr * z
    sh = t.getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(200, int(v * 1.5))); im = Image.composite(Image.new("RGB", (W, H), (10, 4, 14)), im, sh); im.paste(t, (0, 0), t); return im
T = {"hit": ("1", []), "first": ("2", [("NIGHT ONE", "w", 40, 1650, GOLD, .14), ("HASSAN & AAMIR", "c", 104, 1735, CREAM, 0)]), "smash": ("3", [("NIGHT THREE", "w", 40, 1650, GOLD, .14), ("MAHDI & HUSAM", "c", 104, 1735, CREAM, 0)]), "row": ("4", []), "last": ("5", [("WHOSE PICTURE", "c", 88, 735, CREAM, 0), ("GOES HERE?", "c", 88, 825, CREAM, 0)])}
for n, (k, L) in T.items():
    if os.path.exists(f"{IN}/{n}.png"): put(grade(n), L).save(f"{OUT}/{k}-{n}.jpg", quality=93)
if os.path.exists(f"{IN}/last.png"):
    im = grade("last").point(lambda v: int(v * .42)); lo = Image.open(R + "brand/heist/heist-logo.png").convert("RGBA"); lo = lo.resize((330, int(330 * lo.height / lo.width)), Image.LANCZOS); im = put(im, [("TONIGHT", "c", 250, 760, CREAM, 0), ("EP.09  ·  THE BIG SCORE", "w", 50, 930, GOLD, .06), ("WED 30 DEC  ·  5:30 PM", "w", 50, 1010, CREAM, .06), ("AL HAIL NORTH", "w", 36, 1090, CREAM, .14)]); im.paste(lo, ((W - 330) // 2, 330), lo); im.save(f"{OUT}/6-tonight.jpg", quality=93)
