"""Cut the owner's NEW Muscat Heist logo (1 Dec 2026: pink script, orange
paddle) out of the poster it was supplied on, to a transparent PNG/WebP.

The lockup is drawn with a thick dark OUTLINE round every letter, and that
outline is what separates logo from sky. So: the dark pixels (dilated a little
to close hairline gaps) are a wall; the sky is everything a flood fill from the
crop's edge reaches without crossing the wall; the logo is everything else.
That keeps the letters' own outline, which is what lets the cut-out read on
any ground (the same reason the first cut dilated the cores INSIDE the outline).

Counters (the holes in a, b, d, o, p, g) are enclosed by outline too, so they
come out filled with whatever is in them — on this poster that is the
outline's own dark fill, which is right.

  python3.13 ops/cut-heist-logo-v2.py      -> brand/heist/logo-v2/heist-logo.{png,webp} + PROOF.png
"""
import os
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(HERE, "brand/heist/logo-v2")
src = Image.open(os.path.join(D, "source-poster.webp")).convert("RGB")
BOX = (300, 215, 1270, 790)                    # the lockup, with a margin of sky all round
im = src.crop(BOX)
a = np.asarray(im).astype(int)
lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
dark = lum < float(os.environ.get("DARK", 70))
wall = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0

h, w = wall.shape
sky = np.zeros_like(wall)
q = deque()
for x in range(w):
    for y in (0, h - 1):
        if not wall[y, x]:
            sky[y, x] = True; q.append((y, x))
for y in range(h):
    for x in (0, w - 1):
        if not wall[y, x] and not sky[y, x]:
            sky[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ny, nx = y + dy, x + dx
        if 0 <= ny < h and 0 <= nx < w and not sky[ny, nx] and not wall[ny, nx]:
            sky[ny, nx] = True; q.append((ny, nx))

logo = ~sky
# the dilation pushed the wall 2px into the sky: take those pixels back where
# they are not themselves dark, then soften the edge by one pixel
logo &= ~(~dark & np.asarray(Image.fromarray((sky * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))).astype(bool) & ~np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(bool))
# palm fronds and lamp posts are dark too, so they come through as "logo":
# keep only the largest connected shape, which is the lockup
seen = np.zeros_like(logo); best = None
for sy in range(0, h, 4):
    for sx in range(0, w, 4):
        if logo[sy, sx] and not seen[sy, sx]:
            comp = []; q = deque([(sy, sx)]); seen[sy, sx] = True
            while q:
                y, x = q.popleft(); comp.append((y, x))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and logo[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True; q.append((ny, nx))
            if best is None or len(comp) > len(best):
                best = comp
keep = np.zeros_like(logo)
ys, xs = zip(*best); keep[list(ys), list(xs)] = True
logo = keep
alpha = Image.fromarray((logo * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA"); out.putalpha(alpha)
bb = out.getbbox()
out = out.crop((max(0, bb[0] - 6), max(0, bb[1] - 6), min(w, bb[2] + 6), min(h, bb[3] + 6)))
cover = (np.asarray(out)[..., 3] > 128).mean()
assert 0.25 < cover < 0.9, f"cut covers {cover:.0%} of its box — the wall leaked or the fill failed"
out.save(os.path.join(D, "heist-logo.png"))
out.save(os.path.join(D, "heist-logo.webp"), quality=92)

grounds = [(15, 27, 43), (255, 255, 255), (246, 234, 211), (255, 45, 120), (40, 40, 40)]
W, H = out.size
sheet = Image.new("RGB", (W * len(grounds), H))
for i, g in enumerate(grounds):
    tile = Image.new("RGB", (W, H), g); tile.paste(out, (0, 0), out); sheet.paste(tile, (i * W, 0))
sheet.save(os.path.join(D, "PROOF.png"))
print(f"{W}x{H}, ink covers {cover:.0%} -> {D}/heist-logo.png, PROOF.png")
