# -*- coding: utf-8 -*-
"""Cuts the 2 x 2 answers of headliners-portrait-batches.py into portraits, 1080 x 1350.
  python3.13 -I ops/headliners-portrait-cut.py <dir with batch-NN-*.jpg> <out dir> <old portraits dir> <compare.jpg>"""
import glob, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw
SRC, OUT, OLD, CMP = sys.argv[1:5]; B = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand/headliners/portraits/batches.json"))); os.makedirs(OUT, exist_ok=True); done = []
def seam(g, ax):
    """the line where one portrait ends and the next starts, near the middle"""
    d = np.abs(np.diff(g, axis=ax)).mean(1 - ax); n = len(d); a, b = int(n * .47), int(n * .53); return a + int(np.argmax(d[a:b])) + 1
for f in sorted(glob.glob(SRC + "/*batch-*.*")):
    n = int(re.search(r"batch-(\d+)", os.path.basename(f))[1]); im = Image.open(f).convert("RGB"); g = np.asarray(im.convert("L"), float); W, H = im.size; x = seam(g, 1); ys = [seam(g[:, :x], 0), seam(g[:, x:], 0)]; print(n, im.size, "seams", x, ys)
    for i, p in enumerate(B[n - 1]):
        y = ys[i % 2]; c = im.crop((0 if i % 2 == 0 else x, 0 if i < 2 else y, x if i % 2 == 0 else W, y if i < 2 else H)); c = c.crop((3, 3, c.width - 3, c.height - 3))
        if (np.asarray(c.convert("L")) < 45).mean() < .08:      # no black shirt: a square left empty for a skipped player
            print("   empty:", p["name"]); continue
        w = min(c.width, c.height * 4 / 5); h = w * 5 / 4; c = c.crop((int((c.width - w) / 2), 0, int((c.width + w) / 2), int(h))).resize((1080, 1350), Image.LANCZOS); c.save(f"{OUT}/{p['id']}.jpg", quality=92); done.append(p)
C = 8; w, h = 220, 275; o = Image.new("RGB", (C * (w * 2 + 12) // 2, -(-len(done) * 2 // C) * (h + 26)), "white"); d = ImageDraw.Draw(o)
for k, p in enumerate(done):
    X, Y = k % (C // 2) * (w * 2 + 12), k // (C // 2) * (h + 26); [o.paste(Image.open(f"{q}/{p['id']}.jpg").convert("RGB").resize((w, h)), (X + j * w, Y + 24)) for j, q in enumerate((OLD, OUT))]; d.text((X + 6, Y + 4), p["name"].encode("latin-1", "ignore").decode(), fill="black", font_size=16)
o.save(CMP, quality=90); print(len(done), "portraits", o.size)
