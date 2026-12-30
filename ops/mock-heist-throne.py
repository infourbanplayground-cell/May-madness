#!/usr/bin/env python3
"""Mock-up: the chair turns and the champion's EXISTING seated artwork is in it (cut out, only placed and shaded, never redrawn). python3 ops/mock-heist-throne.py <scratch> <out.jpg>"""
import sys, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
SC, OUT = sys.argv[1:3]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/brand/heist/nights/ep09/vault-part-2/art/"
room, back = (cv2.imread(R + f).astype(np.float32) / 255 for f in ("02-chair-from-front-empty.jpg", "01-chair-from-behind.jpg")); z = np.load(SC + "/rc/cut_ir8.npz"); a, m = z["a"].astype(np.float32) / 255, np.clip((z["m"] - .12) / .34, 0, 1).astype(np.float32)
u = lambda P: np.array([((x - 1166) * 1.875, y * 1.875) for x, y in P], np.int32)
k = np.ones(m.shape, np.uint8); cv2.fillPoly(k, [u([(1597, 326), (1690, 326), (1760, 300), (1760, 730), (1660, 730), (1652, 600), (1640, 575), (1592, 545), (1600, 500), (1578, 420)])], 0); cv2.fillPoly(k, [u([(1160, 0), (1400, 0), (1400, 110), (1160, 200)])], 0); m = m * cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.5)
c, l, st, _ = cv2.connectedComponentsWithStats((m > .4).astype(np.uint8)); b = 1 + int(np.argmax(st[1:, 4])); m = m * cv2.dilate((l == b).astype(np.uint8), np.ones((5, 5), np.uint8)); m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))), (0, 0), .8)
H, W = room.shape[:2]; s = .74; hx, hy = 632, 885; T = np.float32([[s, 0, 606 - hx * s], [0, s, 1500 - hy * s]]); A, M = cv2.warpAffine(a, T, (W, H), flags=cv2.INTER_AREA), cv2.warpAffine(m, T, (W, H)); A = A * np.float32((.74, .92, 1.06)); yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
sh = cv2.GaussianBlur(cv2.warpAffine(M, np.float32([[1, 0, 14], [0, 1, 24]]), (W, H)), (0, 0), 20); o = room * (1 - .75 * sh)[..., None]; o = o * (1 - M[..., None]) + A * M[..., None]
def slide(i): return cv2.resize(i[640:2048, 13:1139], (1080, 1350), interpolation=cv2.INTER_AREA)
f = slide(back); g = slide(o); yy = np.mgrid[0:1350, 0:1080][0]; g = g * (1 - .93 * np.clip((yy - 930) / 210, 0, 1))[..., None]
im = Image.fromarray((np.clip(np.hstack([f, g]), 0, 1) * 255).astype(np.uint8)[..., ::-1]); d = ImageDraw.Draw(im); F = lambda n, q: ImageFont.truetype(f"{SC}/g8/{n}.ttf", q)
d.text((540, 110), "WHO TOOK IT ALL?", font=F("c", 120), fill=(250, 242, 228), anchor="mm"); d.text((1620, 1080), "CHAMPION", font=F("c", 78), fill=(255, 204, 98), anchor="mm"); d.text((1620, 1185), "AAMIR AL SAADI", font=F("c", 150), fill=(250, 242, 228), anchor="mm"); im.save(OUT, quality=93)
