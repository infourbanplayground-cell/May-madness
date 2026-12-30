"""Painted parts for the night 7-9 mock-ups: the pinball playfield, the dusk sky, the film grain. python3.13 ops/mock-headliners-nights789-paint.py <dir>"""
from PIL import Image, ImageDraw, ImageFilter; import numpy as np, sys
D = sys.argv[1]; K = 5; W, H = 416 * K, 740 * K; rg = np.random.default_rng(3)
im = Image.new("RGB", (W, H), "#E8680C"); d = ImageDraw.Draw(im)
e = lambda x, y, r, c: d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=c)
for r, c in ((330, "#5A2410"), (306, "#F6E3BC"), (282, "#F5A80F"), (252, "#E8680C"), (222, "#127C7A"), (198, "#F6E3BC"), (174, "#F5A80F"), (146, "#5A2410")): e(208, 130, r, c)
for r, c in ((190, "#5A2410"), (170, "#F6E3BC"), (150, "#F5A80F"), (124, "#127C7A"), (98, "#5A2410")): e(208, 742, r, c)
for x in (30, 212):
    for y in (212, 394):
        for g, c in ((0, "#5A2410"), (3.5, "#F9EBCB")): d.rounded_rectangle([(x + g) * K, (y + g) * K, (x + 174 - g) * K, (y + 172 - g) * K], (16 - g) * K, fill=c)
        d.rounded_rectangle([(x + 3.5) * K, (y + 3.5) * K, (x + 170.5) * K, (y + 32) * K], 12 * K, fill="#127C7A"); d.rectangle([(x + 3.5) * K, (y + 22) * K, (x + 170.5) * K, (y + 32) * K], fill="#127C7A")
a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6))).astype(float); n = lambda s, m: np.asarray(Image.fromarray((rg.random((H // s + 2, W // s + 2)) * 255).astype("uint8")).resize((W, H), 3)).astype(float)[..., None] / 255 * m - m / 2
Image.fromarray((a * (1 + n(9, .07) + n(160, .12))).clip(0, 255).astype("uint8")).save(D + "/field.png")
y = np.linspace(0, 1, H)[:, None]; st = [(0, (14, 34, 70)), (.35, (40, 82, 128)), (.62, (150, 140, 160)), (.8, (250, 176, 112)), (1, (255, 206, 140))]
sky = np.stack([np.interp(y[:, 0], [s[0] for s in st], [s[1][i] for s in st]) for i in range(3)], -1)[:, None].repeat(W, 1)
cl = sum(np.asarray(Image.fromarray((rg.random((H // s * 3 + 2, W // s + 2)) * 255).astype("uint8")).resize((W, H), 3)).astype(float) / 255 * m for s, m in ((900, .5), (420, .3), (180, .14), (80, .06))); sky += (np.clip(cl - .5, 0, 1)[..., None] * np.array([255, 150, 110]) * .9 * y[..., None])
s = Image.fromarray(sky.clip(0, 255).astype("uint8")); q = ImageDraw.Draw(s); st_ = lambda x: 652 + 26 * np.cos((x - 208) / 208 * 1.2) * -1 + 20
q.polygon([(x * K, st_(x) * K) for x in range(0, 417, 4)] + [(W, H), (0, H)], fill="#101A2C")
for i in range(5200):
    x = rg.uniform(0, 416); t = rg.uniform(0, 1); yy = st_(x) + 4 + t * 90; r = rg.uniform(.35, .95) * (1 + .5 * t) * K; c = [(255, 214, 150), (150, 178, 215), (90, 108, 140), (60, 76, 104), (45, 58, 84)][min(4, int(rg.exponential(1.0) * -1 + 4.9)) if rg.random() > .06 else 0]; q.ellipse([x * K - r, yy * K - r, x * K + r, yy * K + r], fill=c)
s.filter(ImageFilter.GaussianBlur(3)).save(D + "/sky.png")
Image.fromarray((128 + rg.normal(0, 26, (960, 540))).clip(0, 255).astype("uint8")).resize((1080, 1920), 3).save(D + "/grain.png")
