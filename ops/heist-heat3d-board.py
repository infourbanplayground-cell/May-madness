# -*- coding: utf-8 -*-
"""The EP.07 mock-up: four moments with their words. python3.13 ops/heist-heat3d-board.py <frames dir> <out.jpg>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1920
B, T = (lambda s: ImageFont.truetype(SP + "/archc.ttf", s)), (lambda s: ImageFont.truetype(SP + "/archt.ttf", s)); WT, OG = (246, 234, 211), (255, 122, 60)
LOGO = Image.open(HERE + "/brand/heist/heist-logo.png").convert("RGBA")
yy, xx = np.mgrid[0:H, 0:W]; VIG = 1 - .55 * np.clip((xx / W - .5) ** 2 * 1.6 + (yy / H - .48) ** 2 * 1.5, 0, 1)[..., None]


def finish(fn, words, logo=None, foot=None):
    x = np.asarray(Image.open(fn).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.8, 60, 2))).astype(np.float32) / 255
    g = np.asarray(Image.fromarray((np.clip((x - .6) / .4, 0, 1) * 255).astype(np.uint8)).resize((180, 320)).filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    x = 1 - (1 - x) * (1 - .45 * g); x = np.clip(x * 1.12, 0, 1); x = .5 * x + .5 * x * x * (3 - 2 * x); x *= VIG; x[1180:] *= np.linspace(1, .42, H - 1180)[:, None, None]
    n = np.random.default_rng(1).normal(0, 1, (H // 2, W // 2)); x += np.kron(n, np.ones((2, 2)))[..., None] * .012
    im = Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
    for s, f, y, col in words:
        while d.textlength(s, font=f) > W - 110: f = f.font_variant(size=f.size - 4)
        sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).text((W / 2, y + 6), s, font=f, fill=(0, 0, 0, 190), anchor="ma"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d.text((W / 2, y), s, font=f, fill=col, anchor="ma")
    if logo: l = LOGO.resize((logo, round(LOGO.height * logo / LOGO.width)), Image.LANCZOS); im.alpha_composite(l, ((W - logo) // 2, 222))
    return im.convert("RGB")


if __name__ == "__main__":
    s, o = sys.argv[1:3]
    P = [finish(f"{s}/wide.png", [("NIGHT ONE.", B(150), 1360, WT), ("They won it together.", T(66), 1530, WT)]), finish(f"{s}/string.png", [("THEN IT GOT HOT.", B(128), 1530, OG)]),
         finish(f"{s}/count.png", [("TWO POINTS.", B(190), 1290, WT), ("Aamir 124. Hassan 122. Three nights left.", T(46), 1500, WT)]), finish(f"{s}/end.png", [("THE HEAT", B(200), 1368, OG), ("EP.07. Tomorrow, 5:30 PM, Al Hail North", T(48), 1566, WT)], 380)]
    b = Image.new("RGB", (4 * 540 + 60, 960), (0, 0, 0))
    for i, p in enumerate(P): b.paste(p.resize((540, 960), Image.LANCZOS), (i * 560, 0))
    b.save(o, quality=93)
