# -*- coding: utf-8 -*-
"""Portrait looks that do not read as AI: black and white, dots. python3.13 ops/mock-portrait-looks.py <studio dir> <real dir> <out.jpg>"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ST, RE, OUT = sys.argv[1:4]
P = [("p_mptqpbkf_h6gy7", "Mutaz"), ("p_mptqpbkf_q9xn7", "AlMuntaser"), ("p_mptqpbkf_p7qv5", "Hassan"), ("p_mpv748m8_4l1n7", "KB7")]
W, H = 480, 600; rng = np.random.default_rng(3)
def load(f): 
    a = Image.open(f).convert("RGB"); w = min(a.width, a.height * 4 / 5); h = w * 5 / 4; x = (a.width - w) / 2; return a.crop((int(x), 0, int(x + w), int(h))).resize((W, H), Image.LANCZOS)
def tone(im, lo=3, hi=97):
    g = np.asarray(im.convert("L"), np.float32); c = cv2.createCLAHE(1.6, (4, 4)).apply(g.astype(np.uint8)).astype(np.float32); g = .5 * g + .5 * c; a, b = np.percentile(g, (lo, hi)); return np.clip((g - a) / (b - a), 0, 1)
def bw(im):
    g = np.asarray(im.convert("L"), np.float32) / 255; g = np.clip(g + .55 * (g - cv2.GaussianBlur(g, (0, 0), 14)), 0, 1); g = np.clip((g - .04) * 1.06, 0, 1) ** 1.06;      # no stretch to white: everybody keeps their own skin tone
    n = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8); g = np.clip(g + n * .075 * (1 - abs(g - .45)), 0, 1); v = g * 255; return Image.fromarray(np.stack([v * .985 + 4, v * .97 + 5, v * .935 + 8], -1).clip(0, 255).astype(np.uint8))
def dots(im, pitch=5.6, ink=(20, 17, 15), paper=(232, 96, 44), ss=3):
    g = np.asarray(im.convert("L"), np.float32) / 255; g = g + .8 * (g - cv2.GaussianBlur(g, (0, 0), 12)) + .9 * (g - cv2.GaussianBlur(g, (0, 0), 2.5)); g = np.clip((g - .05) * 1.3, 0, 1); big = cv2.resize(g, (W * ss, H * ss), interpolation=cv2.INTER_CUBIC); y, x = np.mgrid[0:H * ss, 0:W * ss].astype(np.float32) / ss; t = np.deg2rad(45); u = (x * np.cos(t) + y * np.sin(t)) / pitch; v = (-x * np.sin(t) + y * np.cos(t)) / pitch
    th = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) / 4 + .5; m = np.clip(((1 - big) - (1 - th)) * 9 + .5, 0, 1); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)[..., None]; return Image.fromarray((np.array(paper) * (1 - m) + np.array(ink) * m).astype(np.uint8))
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34); R = [("NOW", lambda i: i), ("BLACK AND WHITE", bw), ("DOTS", dots)]
o = Image.new("RGB", (4 * W + 100, 3 * (H + 70) + 20), "white"); d = ImageDraw.Draw(o)
for r, (t, fn) in enumerate(R):
    d.text((20, r * (H + 70) + 16), t, fill="black", font=f)
    for c, (i, n) in enumerate(P): o.paste(fn(load(f"{ST}/{i}.jpg")), (20 + c * (W + 20), r * (H + 70) + 64))
o.save(OUT, quality=90)
Q = [("p_mptqpbkf_h6gy7", "MUTAZ"), ("p_mptqpbkf_ebmbk", "AIMEN"), ("p_mpv748m8_o5iva", "HMOD")]; B = {"p_mptqpbkf_h6gy7": (60, 18, 72), "p_mptqpbkf_ebmbk": (64, -8, 82), "p_mpv748m8_o5iva": (66, 6, 74)}
o = Image.new("RGB", (3 * W + 80, 3 * (H + 70) + 20), "white"); d = ImageDraw.Draw(o)
for c, (i, n) in enumerate(Q):
    a = Image.open(f"{RE}/{i}-jh.jpg").convert("RGB"); x, y, w = B[i]; w = int(w * 1.15); b = Image.new("RGB", (w, int(w * 1.25)), a.getpixel((100, 2))); b.paste(a.crop((x, max(y, 0), x + w, y + int(w * 1.25))), (0, max(-y, 0))); b = b.resize((W, H), Image.BICUBIC)
    for r, (t, fn) in enumerate((("REAL PHOTO FROM JULY", lambda z: z), ("REAL, BLACK AND WHITE", bw), ("REAL, DOTS", dots))):
        d.text((20, r * (H + 70) + 16), t, fill="black", font=f); o.paste(fn(b), (20 + c * (W + 20), r * (H + 70) + 64))
o.save(OUT.replace(".jpg", "-real.jpg"), quality=90)
