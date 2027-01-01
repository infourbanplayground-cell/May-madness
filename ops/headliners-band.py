# -*- coding: utf-8 -*-
"""The players as the band: real portraits (untouched) and headliners-band3d.py's instruments, printed together in one ink.
  python3.13 ops/headliners-band.py <dir with the cut-outs and mic/drums/keys.png> -> brand/headliners/art/band.png  (2400 wide, transparent)"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = sys.argv[1]; W, H = 2400, 900; INK, CRM = np.array((11, 11, 12.)), np.array((255, 241, 220.)); CELL = 7.4
page = np.zeros((H, W, 3)); page[:] = (255, 74, 20); cover = np.zeros((H, W))
yy, xx = np.mgrid[0:H, 0:W].astype(float); t = math.radians(30); scr = (np.cos((xx * math.cos(t) + yy * math.sin(t)) * math.pi / CELL) * np.cos((-xx * math.sin(t) + yy * math.cos(t)) * math.pi / CELL) + 1) / 2
def put(name, x, y, w, crop=1., gamma=.8, rim=7, edit=None, lo=2, hi=97, flip=False):
    """x = centre, y = top, w = width"""
    global page, cover
    im = Image.open(f"{D}/{name}.png").convert("RGBA"); im = im.crop((0, 0, im.width, int(im.height * crop)))
    if edit: im = edit(im)
    if flip: im = im.transpose(0)
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); lay = Image.new("RGBA", (W, H)); lay.paste(im, (x - w // 2, y)); a = np.asarray(lay, float); al = np.clip((a[..., 3] / 255 - .45) * 5, 0, 1)
    L = np.asarray(Image.fromarray(a.astype(np.uint8)).convert("RGB").filter(ImageFilter.UnsharpMask(3, 90, 2)).convert("L"), float); p, q = np.percentile(L[al > .9], (lo, hi)); L = np.clip((L - p) / (q - p), 0, 1) ** gamma
    k = np.clip((scr * .80 + .10 - L) * 6 + .5, 0, 1)[..., None]; col = CRM * (1 - k) + INK * k
    R = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(rim * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2)), float)[..., None] / 255
    page = page * (1 - R) + INK * R; page = page * (1 - al[..., None]) + col * al[..., None]; cover = np.maximum(cover, R[..., 0])
def stick(im):
    """Zak keeps the handle he is holding; above his hand it is a drumstick, and his name banner is cut away"""
    a = np.asarray(im).copy(); a[:200, :330][..., 3] = np.where(np.hypot(*(np.mgrid[0:200, 0:330] - np.array([205, 150])[:, None, None])) < 92, a[:200, :330][..., 3], 0); im = Image.fromarray(a); big = Image.new("RGBA", (im.width, im.height + 260)); big.paste(im, (0, 260)); lay = Image.new("RGBA", big.size); d = ImageDraw.Draw(lay); p, q = np.array(PT[0], float), np.array(PT[1], float); q[1] += 0; n = np.array([-(q - p)[1], (q - p)[0]]) / np.hypot(*(q - p))
    d.polygon([tuple(v) for v in (p + n * 13, q + n * 8, q - n * 8, p - n * 13)], fill=(222, 196, 150, 255)); d.ellipse((q[0] - 17, q[1] - 17, q[0] + 17, q[1] + 17), fill=(222, 196, 150, 255)); lay.alpha_composite(big); return lay
PT = ((150, 545), (345, 175))
put("mptqpbkf_ixqzu", 330, 110, 690)
put("mptqpbkf_q9xn7", 745, 60, 690)
put("mptqpbkf_ayrmy", 2120, 90, 660)
put("mpu7wekz_t83o5", 1215, -100, 790, .80, edit=stick)
put("mptqpbkf_p7qv5", 1700, 0, 760)
put("drums", 1215, 430, 840, gamma=.9)
put("keys", 300, 560, 860, gamma=.9)
put("mic", 1775, 330, 420, gamma=.9)
im = np.dstack([page, cover * 255]).clip(0, 255).astype(np.uint8); Image.fromarray(im).save(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand/headliners/art/band.png"), optimize=True)
