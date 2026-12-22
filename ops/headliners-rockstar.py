# -*- coding: utf-8 -*-
"""The rockstar portrait (owner, 22 Dec 2026: "can you turn him in like a rockstar"): the player's own photo under concert
light on a made-up stage. The face is never redrawn: light, colour, smoke, and props in front of it.
  EYES=x1,y1,x2,y2 (in the cut-out) python3.13 ops/headliners-rockstar.py <cutout.png> <props dir> <out.jpg> [noglasses]"""
import glob, math, os, sys
import cv2, numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1350; rn = np.random.default_rng(4)
src = Image.open(sys.argv[1]).convert("RGBA"); PR = sys.argv[2]; EY = [float(v) for v in os.environ.get("EYES", "504,421,665,416").split(",")]; ED = math.hypot(EY[2] - EY[0], EY[3] - EY[1]); K = 176 / ED; EX, EYY = 540, 500
ex, ey = (EY[0] + EY[2]) / 2 * K, (EY[1] + EY[3]) / 2 * K; im = src.resize((round(src.width * K), round(src.height * K)), Image.LANCZOS); P = Image.new("RGBA", (W, H)); P.paste(im, (round(EX - ex), round(EYY - ey)), im); p = np.asarray(P).astype(np.float32) / 255
al = np.clip((p[..., 3] - .16) * 1.25, 0, 1); al = cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3))), (0, 0), .8)[..., None]; lin = p[..., :3] ** 2.2; lin[..., 1] *= .95
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
def noise(sc, sd): q = np.random.default_rng(sd); o = np.zeros((H, W), np.float32); a = 1; [o.__iadd__(cv2.resize(q.random((max(2, H // (sc >> i)), max(2, W // (sc >> i)))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .5 ** i) for i in range(5)]; return (o - o.min()) / (o.max() - o.min())
RED, BLU, WRM = (np.array(c, np.float32) for c in ((1, .10, .02), (.06, .28, 1), (1, .72, .46)))
# ── stage: a dark blue-black back, a bank of lamps, beams through smoke
bg = np.zeros((H, W, 3), np.float32) + np.array((.006, .004, .014)); smoke = noise(420, 3) ** 1.6
def beam(x, y, ang, col, w=.09, k=1.):
    dx, dy = xx - x, yy - y; r = np.hypot(dx, dy) + 1; d = np.arctan2(dx, dy) - math.radians(ang); return (np.exp(-(d / w) ** 2) / (1 + r / 420) * k * (.35 + .95 * smoke))[..., None] * col
for x, an, c, k in ((90, 34, RED, 1.1), (90, 8, RED, .8), (250, 20, RED, .7), (990, -34, BLU, 1.3), (990, -8, BLU, 1.), (830, -20, BLU, .8), (400, 26, WRM, .34), (680, -26, WRM, .34), (400, -14, WRM, .26), (680, 14, WRM, .26)): bg += beam(x, 60, an, c, .075, k)
for i, x in enumerate((90, 250, 400, 680, 830, 990)):
    c = RED if x < 300 else BLU if x > 760 else WRM; r2 = (xx - x) ** 2 + (yy - 60) ** 2; bg += (np.exp(-r2 / 26 ** 2) * 5)[..., None] * (c * .5 + .5) + (np.exp(-r2 / 110 ** 2) * .55)[..., None] * c; bg += (np.exp(-((yy - 60) / 5) ** 2 - ((xx - x) / 190) ** 2) * .5)[..., None] * c
halo = np.exp(-((xx - EX) ** 2 + (yy - 470) ** 2 * .8) / 400 ** 2)[..., None]; bg += halo * (np.where(xx[..., None] < EX, RED, BLU) * .0 + RED * np.clip((EX - xx) / 700 + .5, 0, 1)[..., None] + BLU * np.clip((xx - EX) / 700 + .5, 0, 1)[..., None]) * .26 * (.4 + 1.1 * smoke[..., None])
# ── light on him: the photo's own shading, a soft key kept at his skin's tone, two coloured lamps wrapping in from behind
a1 = al[..., 0]; lum = (lin * (.3, .59, .11)).sum(2); base = np.log(lum + .004); det = np.exp((base - G(base, 26)) * .55); shape = G(lum, 5)
f = G(a1, 60); gx = cv2.Sobel(f, cv2.CV_32F, 1, 0, ksize=5); mx = np.abs(gx).max(); left, right = np.clip(gx / mx, 0, 1) ** .8, np.clip(-gx / mx, 0, 1) ** .8       # turning away to the left, to the right
dist = cv2.distanceTransform((a1 > .5).astype(np.uint8), cv2.DIST_L2, 5); rim = np.exp(-dist / 8); wrap = np.exp(-dist / 74); side = np.clip((xx - EX) / 190, -1, 1); L_, R_ = np.clip(-side * .9 + .16, 0, 1), np.clip(side * .9 + .16, 0, 1); tex = .22 + 1.5 * np.clip(shape, 0, 1) ** .7
key = .74 - .46 * np.clip((yy - 640) / 500, 0, 1); body = lin * (key * det)[..., None] * (1.04, .97, .95)
hair = np.clip((.075 - G(lum, 3)) / .06, 0, 1) * np.clip((520 - yy) / 120, 0, 1); shine = .12 + 5.5 * np.clip(lum, 0, .14); soft = (1 - hair) + hair * shine; red = (left * .5 + L_ * wrap * .70) * tex * det * soft + rim * L_ * 1.15 * (.35 + .65 * soft); blu = (right * .5 + R_ * wrap * .75) * tex * det * soft + rim * R_ * 1.25 * (.35 + .65 * soft); fig = body + red[..., None] * RED * .95 + blu[..., None] * BLU * 1.15 + (rim * np.clip((560 - yy) / 260, 0, 1) * .42)[..., None] * WRM
x = bg * (1 - al) + fig * al
# ── props, then smoke in front of the lot
def lay(fn, w, cx, cy, rot=0, ax=.5, ay=.5, k=1.):
    global x; i = Image.open(f"{PR}/{fn}.png").convert("RGBA"); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); c = Image.new("RGBA", (W, H)); c.paste(i, (round(cx - i.width * ax), round(cy - i.height * ay)), i); c = c.rotate(rot, Image.BICUBIC, center=(cx, cy)); q = np.asarray(c).astype(np.float32) / 255; A = q[..., 3:]; x *= 1 - .45 * (G(np.roll(A[..., 0], 12, 0), 9)[..., None] * al * (1 - A)); x = x * (1 - A) + q[..., :3] ** 2.2 * A * k
if len(sys.argv) < 5: lay("glasses", round(ED * K * 2.74), EX, EYY + 10, -math.degrees(math.atan2(EY[3] - EY[1], EY[2] - EY[0])), .5, .5)
lay("mic", 610, 668, 905, 0, .51, .30, 1.25)
x += (noise(300, 9) ** 2.2 * np.clip((yy - 820) / 520, 0, 1) * .16)[..., None] * (RED * np.clip(1.1 - xx / W * 1.3, 0, 1)[..., None] + BLU * np.clip(xx / W * 1.3 - .2, 0, 1)[..., None] + .10)
sp = np.zeros((H, W, 3), np.float32)
for _ in range(190): px, py = rn.uniform(0, W), H - rn.gamma(2, 260); q = rn.uniform(.8, 2.6); an = rn.normal(-1.57, .5); l = rn.uniform(2, 22); near = abs(px - EX) < 190 and 260 < py < 800; col = (1, .34, .06); (near or cv2.line(sp, (int(px), int(py)), (int(px + math.cos(an) * l), int(py + math.sin(an) * l)), [float(c) * rn.uniform(.6, 2) for c in col], max(1, int(q)), cv2.LINE_AA))
x += sp + G(sp, 7) * 1.6; x *= (1 - .55 * np.clip((yy - 1010) / 340, 0, 1) ** 1.1)[..., None]; b = np.maximum(0, x - .55); x += G(b, 10) * .35 + G(b, 40) * .22
y = np.clip(x, 0, None); y = 1 - np.exp(-y * 1.12); y = np.clip(y, 0, 1) ** (1 / 2.2); y = y * .35 + y * y * (3 - 2 * y) * .65; y += rn.normal(0, .014, (H // 1, W // 1, 1)); o = Image.fromarray((np.clip(y, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
lg = Image.open(HERE + "/brand/headliners/logo.webp").convert("RGBA"); lg = lg.crop(lg.getchannel("A").getbbox()); lw = 560; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS); wh = Image.new("RGBA", lg.size, (245, 240, 232, 255)); wh.putalpha(lg.getchannel("A")); o.alpha_composite(wh, ((W - lw) // 2, H - lg.height - 62)); o.convert("RGB").save(sys.argv[3], quality=94, subsampling=0)
