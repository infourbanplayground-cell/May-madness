"""The two pictures ops/headliners-post-sets.py needs from PIL: python3.13 ops/headliners-post-tex.py <dir>  (spruce, the rug's weave) and grain.png"""
import sys, numpy as np; from PIL import Image, ImageFilter
D = sys.argv[1]; r = np.random.default_rng(6); up = lambda h, w, a, b: np.asarray(Image.fromarray((r.random((max(2, h // a), max(2, w // b))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
w, h = 1100, 1920; x = np.arange(w)[None] + up(h, w, 700, 300) * 34 + up(h, w, 300, 90) * 5; sp = up(4, w, 4, 7)[:1]; d = np.cumsum(.35 + 1.5 * np.asarray(Image.fromarray((r.random((1, 40)) * 255).astype('uint8')).resize((w, 1), Image.BICUBIC), float) / 255); ring = .5 + .5 * np.sin(np.interp(x.clip(0, w - 1), np.arange(w), d) * .5); g = np.clip(ring ** 7 * (.18 + .4 * up(h, w, 1900, 40)) + .2 * up(h, w, 190, 3) + .4 * up(h, w, 900, 130) - .08, 0, 1)[..., None]
Image.fromarray((np.array([226, 172, 104.]) * (1 - g) + np.array([164, 100, 46.]) * g).clip(0, 255).astype("uint8")).save(D + "/spruce.png")
st = 5; nx, ny = 1080 // st, 1920 // st; u, v = np.meshgrid(np.arange(nx), np.arange(ny)); c = {k: np.array([int(q[i:i + 2], 16) for i in (1, 3, 5)], float) for k, q in dict(r="#A81F1C", k="#191314", w="#EBDCB6", o="#DE8420").items()}; A = np.zeros((ny, nx, 3)); A[:] = c["r"]
def band(y0, hh, g, ink, half=11):
    q = (v >= y0) & (v < y0 + hh); A[q] = c[g]; s = abs(u % (2 * half) - half) * hh / (2 * half) + abs(v - (y0 + (hh - 1) / 2))
    for lim, k in ((hh * .5, ink), (hh * .34, g), (hh * .2, "o"), (hh * .08, "k")): A[q & (s < lim)] = c[k]
    for e, k in ((y0 - 1, "w"), (y0 - 2, "k"), (y0 - 3, "o"), (y0 + hh, "w"), (y0 + hh + 1, "k"), (y0 + hh + 2, "o")): A[(v == e)] = c["w"]; A[(v == e) & ((u // 2) % 2 == 0)] = c[k]
band(196, 13, "k", "w"); band(363, 13, "k", "w")
for y0 in (46, 216, 352): A[(v == y0) | (v == y0 + 2)] = c["k"]; A[v == y0 + 1] = c["w"]
yy, xx = np.mgrid[:1920, :1080]; z = (np.abs(np.sin(xx * np.pi / st)) ** .6) * .6 + (np.abs(np.sin((yy + (xx // st % 2) * st / 2) * np.pi / st)) ** .6) * .4; col = np.repeat(np.repeat(A, st, 0), st, 1) * (.76 + .2 * z + .12 * up(1920, 1080, 200, 200) + r.normal(0, .035, z.shape))[..., None]
Image.fromarray(col.clip(0, 255).astype("uint8")).save(D + "/weave.png"); Image.fromarray((z * 255).astype("uint8")).save(D + "/weave-h.png")
n = r.normal(0, 1, (740, 416)); n = n * .6 + np.asarray(Image.fromarray((r.random((740, 416)) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1)), float) / 60 - 2.1; o = np.zeros((740, 416, 4), "uint8"); o[..., :3] = np.where(n[..., None] > 0, 255, 0); o[..., 3] = np.clip(np.abs(n) * 9, 0, 34); Image.fromarray(o).save(D + "/grain.png")
