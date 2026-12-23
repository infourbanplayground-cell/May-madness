"""Lens and film for the club renders: glow round the lamps, contrast, vignette, a little grain. python3.13 ops/club3d-grade.py in.png out.jpg [glow]"""
import sys, numpy as np
from PIL import Image, ImageFilter
def grade(im, glow=.55, seed=1):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255; h, w, _ = a.shape; k = max(w, h) / 1600; hot = np.clip((a.max(2, keepdims=True) - .82) / .18, 0, 1) * a
    H = Image.fromarray((np.clip(hot, 0, 1) * 255).astype("uint8")); b = sum(np.asarray(H.filter(ImageFilter.GaussianBlur(r * k))).astype(np.float32) / 255 * q for r, q in ((5, .5), (18, .7), (60, 1.1)))
    a = 1 - (1 - a) * (1 - np.clip(b * glow, 0, 1)); a = a + .10 * (a - .45) * (1 - np.abs(a - .5) * 1.2); y, x = np.mgrid[0:h, 0:w]; d = ((x / w - .5) ** 2 + (y / h - .5) ** 2) / .5; a *= (1 - .30 * d ** 1.4)[..., None]
    a += np.random.default_rng(seed).normal(0, .010, (h, w, 1)); return Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))
if __name__ == "__main__": grade(Image.open(sys.argv[1]), float(sys.argv[3]) if len(sys.argv) > 3 else .55).save(sys.argv[2], quality=93)
