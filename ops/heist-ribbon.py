#!/usr/bin/env python3
"""The Muscat Heist medal ribbon, print size: 900 x 25 mm (the medal's slot takes 25 mm), 2 mm bleed all round. Both halves read upright when it hangs round a neck: the second half is turned.
python3 ops/heist-ribbon.py <out dir>   -> medal-ribbon-print.pdf (900 x 25 mm trim box) and .png (600 dpi, with bleed)"""
import io, os, sys
import numpy as np
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; OUT = sys.argv[1]; MM = 72 / 25.4; L, W, BL = 900., 25., 2.
NAVY, GOLD, PINK = (18, 24, 58), (238, 176, 64), (255, 45, 120); ENDS, NECK, PITCH = 45., 50., 26.
def logo(f, w):
    """trimmed to its ink; w mm across the ribbon"""
    im = Image.open(R + f).convert("RGBA"); im = im.crop(Image.fromarray((np.asarray(im)[..., 3] > 20).astype("uint8") * 255).getbbox()); return im, w, w * im.height / im.width
UP, HE = logo("brand/heist/up-logo-tight.png", 11.6), logo("brand/heist/heist-logo.png", 17.0)
def places():
    """distance from the medal end, for one half: logos centred on PITCH steps, the two in turn"""
    a, b = ENDS, L / 2 - NECK / 2; n = int((b - a) // PITCH); s = (b - a) / n; return [(a + s * (i + .5), HE if i % 2 == 0 else UP) for i in range(n)]
P = places(); BAND = [(1.6, 1.0, GOLD), (3.0, .35, PINK)]      # stripes: how far in from the cut edge, how thick
def pdf(fn):
    c = canvas.Canvas(fn, pagesize=((L + 2 * BL) * MM, (W + 2 * BL) * MM)); c.setTitle("Muscat Heist medal ribbon, 900 x 25 mm"); c.setTrimBox((BL * MM, BL * MM, (L + BL) * MM, (W + BL) * MM)); c.setBleedBox((0, 0, (L + 2 * BL) * MM, (W + 2 * BL) * MM)); c.setFillColorRGB(*[v / 255 for v in NAVY]); c.rect(0, 0, (L + 2 * BL) * MM, (W + 2 * BL) * MM, 0, 1)
    for d, t, col in BAND:
        c.setFillColorRGB(*[v / 255 for v in col])
        for y in (BL + d, BL + W - d - t): c.rect(0, y * MM, (L + 2 * BL) * MM, t * MM, 0, 1)
    rd = {id(q): ImageReader(q[0]) for q in (UP, HE)}
    for d, q in P:      # the medal hangs at both cut ends: the bottom of every logo points to its own end
        for x, r in ((BL + d, -90), (BL + L - d, 90)): c.saveState(); c.translate(x * MM, (BL + W / 2) * MM); c.rotate(r); c.drawImage(rd[id(q)], -q[1] / 2 * MM, -q[2] / 2 * MM, q[1] * MM, q[2] * MM, mask="auto"); c.restoreState()
    c.save()
def png(fn, dpi=600):
    k = dpi / 25.4; px = lambda v: int(round(v * k)); im = Image.new("RGB", (px(L + 2 * BL), px(W + 2 * BL)), NAVY)
    for d, t, col in BAND:
        for y in (BL + d, BL + W - d - t): im.paste(col, (0, px(y), im.width, px(y) + px(t)))
    for d, q in P:
        g = q[0].resize((px(q[1]), px(q[2])), Image.LANCZOS)
        for x, r in ((BL + d, -90), (BL + L - d, 90)): z = g.rotate(r, expand=True); im.paste(z, (px(x) - z.width // 2, px(BL + W / 2) - z.height // 2), z)
    im.save(fn, dpi=(dpi, dpi)); return im
os.makedirs(OUT, exist_ok=True); pdf(f"{OUT}/medal-ribbon-print.pdf"); im = png(f"{OUT}/medal-ribbon-print.png"); print(im.size, len(P), "logos a side; sizes mm", [(round(q[1], 1), round(q[2], 1)) for q in (UP, HE)])
