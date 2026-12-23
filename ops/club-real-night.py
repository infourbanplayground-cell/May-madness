"""Day to night on the owner's REAL photo (p6774, from the roof): lights off, then the courts, the lamps and the sign on, and a name
hung on the real banner. A test of 'real footage plus effects' against the 3D club. python3.13 ops/club-real-night.py photo.jpg name.png outdir"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, name, out = sys.argv[1:4]; im = Image.open(src).convert("RGB"); W0, H0 = im.size; k = 2000 / H0; im = im.resize((round(W0 * k), 2000), 3); W, H = im.size
A = (np.asarray(im).astype(np.float32) / 255) ** 2.2; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); lum = (A @ np.array([.21, .72, .07], np.float32))[..., None]
blur = lambda m, r: np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
def poly(p, r=0): m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(p, fill=255); m = np.asarray(m).astype(np.float32) / 255; return blur(m, r) if r else m
a8 = np.asarray(im).astype(np.float32); sky = ((a8[..., 2] - a8[..., 0] > 38) & (yy < 1165) & (a8[..., 2] > 120)).astype(np.float32); sky = blur(np.minimum(1, blur(sky, 1.2) * 1.15), .8)[..., None]
# soften the hard sun: lift its shadows, hold its highlights
loc = blur(np.clip(lum[..., 0] ** .45, 0, 1), 46)[..., None] ** (1 / .45); flat = A * (np.clip(loc, .03, 1) / np.clip(lum, .012, 1)) ** .28
g = np.clip((yy[..., None] - 500) / 640, 0, 1); night_sky = np.array([.0016, .0026, .011]) * (1 - g) + np.array([.014, .012, .032]) * g + np.array([.060, .022, .014]) * np.clip((yy[..., None] - 960) / 170, 0, 1) ** 2
LAMPS = [(104, 1047), (160, 1057), (213, 1048), (389, 1054), (479, 1063), (598, 1040), (800, 1048)]
def shot(courts, sign, hang):
    amb = flat * np.array([.019, .026, .052]) + lum * np.array([.004, .006, .014]); o = amb
    if courts:
        # light that falls on the courts, then spills over the seats and fades towards the parking
        c = blur(poly([(0, 1195), (735, 1185), (735, 1330), (470, 1362), (0, 1290)]), 16); wall = blur(poly([(0, 1120), (780, 1140), (740, 1210), (0, 1210)]), 22); sp = np.exp(-np.clip(yy - 1320, 0, 9e9) / 125) * np.exp(-np.clip(xx - 720, 0, 9e9) / 150) * (yy > 1190); house = blur(poly([(440, 940), (860, 940), (900, 1130), (440, 1130)]), 30)
        o = o + flat * (c * 1.75 + wall * .42 + sp * .24 * (1 - c) + house * .035)[..., None] * np.array([.94, 1.0, 1.04])
    if sign:
        s = np.clip((a8.min(2) - 150) / 60, 0, 1); box = poly([(828, 1212), (1050, 1212), (1050, 1275), (828, 1275)]); ov = poly([(757, 1198), (832, 1198), (832, 1290), (757, 1290)]); red = np.clip((a8[..., 0] - a8[..., 2] - 25) / 50, 0, 1) * (a8[..., 0] > 130)
        L = (s * box + s * ov); o = o + L[..., None] * np.array([1.0, .96, .88]) + (red * ov)[..., None] * np.array([1.0, .16, .04]); gl = blur(L, 16) * .55 + blur(red * ov, 14) * .3; o = o + flat * gl[..., None] * 1.6 + gl[..., None] * np.array([.05, .05, .055])
        d = poly([(850, 1272), (1016, 1275), (1016, 1430), (815, 1408)], 1.2); o = o + (flat * 2.6 + .035) * d[..., None] * np.array([1.0, .82, .58]) * .9; o = o + flat * (blur(poly([(800, 1425), (1040, 1435), (1080, 1560), (700, 1540)]), 30) * .16)[..., None] * np.array([1, .8, .55])
    for x, y in ((574, 1001), (574, 1069), (722, 1069), (764, 1001), (524, 1068), (172, 1077), (888, 1072)): w = blur(poly([(x - 8, y - 13), (x + 8, y - 13), (x + 8, y + 14), (x - 8, y + 14)]), 1.6); o = o + (flat * .9 + .10) * w[..., None] * np.array([1.0, .62, .26])
    o = o * (1 - sky) + night_sky * sky
    if hang:
        n = Image.open(name).convert("RGB").resize((800, 88), 1); q = [(88, 1134), (470, 1140), (470, 1192), (88, 1183)]; w, h = n.size; M, B = [], []
        for (x, y), (u, v) in zip(q, ((0, 0), (w, 0), (w, h), (0, h))): M += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
        P = np.asarray(n.transform((W, H), Image.PERSPECTIVE, np.linalg.solve(np.array(M, float), np.array(B, float)), 3)).astype(np.float32) / 255; m = poly(q, .7)[..., None]; fold = (lum / np.clip(blur(np.clip(lum[..., 0], 0, 1), 14)[..., None], .02, 1)) ** .22; o = o * (1 - m) + (P ** 2.2 * 1.3 + .004) * np.clip(fold, .6, 1.4) * m; o = o + blur((P ** 2.2).max(2) * m[..., 0], 15)[..., None] * np.array([.10, .07, .09])
    if courts:
        for x, y in LAMPS: r = np.hypot((xx - x) / 1.6, yy - y); o = o + np.exp(-(r / 5.5) ** 2)[..., None] * 1.6 + (np.exp(-r / 16) * .20 + np.exp(-r / 60) * .014)[..., None] * np.array([.86, .95, 1.0])
    o = 1 - np.exp(-o * 1.75); o = np.clip(o, 0, 1) ** (1 / 2.2); o += np.random.default_rng(2).normal(0, .008, (H, W, 1)); return Image.fromarray((np.clip(o, 0, 1) * 255).astype("uint8"))
c = (0, 560, W, 1760); S_ = [im, shot(0, 0, 0), shot(1, 1, 1)]
for i, s in enumerate(S_): s.crop(c).save(f"{out}/real-{i}.jpg", quality=93)
q = Image.new("RGB", (3 * W + 40, c[3] - c[1]), "white"); [q.paste(s.crop(c), (i * (W + 20), 0)) for i, s in enumerate(S_)]; q.save(f"{out}/real-night.jpg", quality=92)
