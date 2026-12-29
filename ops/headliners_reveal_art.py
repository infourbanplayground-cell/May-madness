"""HEADLINERS: what a real photo turns into on each night, for ops/headliners-reveal-film.py. The face is never redrawn: only its tones are printed in the night's inks.
Each entry: art(photo, matte) -> picture; the word's font, colour, size, y; the panel's hand font, colour and edge."""
import os, math
import cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/brand/headliners/looks/"; W, H = 1080, 1920; f32 = np.float32; yy, xx = np.mgrid[0:H, 0:W].astype(f32); C = lambda r, g, b: f32((b, g, r)) / 255; Gs = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(np.clip(v, 0, 1))
def img(p): return cv2.resize(cv2.imread(R + p), (W, H), interpolation=cv2.INTER_CUBIC).astype(f32) / 255
def tone(a, al, gam=.72, lo=3, hi=98.5, cl=1.8):
    L = a @ f32((.14, .5, .36)); m = al > .5; q = cv2.createCLAHE(cl, (5, 7)).apply((np.clip(L / np.percentile(L[m], 99.5), 0, 1) * 255).astype(np.uint8)).astype(f32) / 255; q = .5 * q + .5 * np.clip(L / np.percentile(L[m], 99.5), 0, 1); p, z = np.percentile(q[m], (lo, hi)); return (np.clip((q - p) / (z - p), 0, 1) ** gam).astype(f32)
def duo(t, d, l): return d + (l - d) * t[..., None]
def over(bg, man, al, rim=0, rc=None, sh=.5, off=(22, 30)):
    if sh: s = Gs(cv2.warpAffine(al, f32([[1, 0, off[0]], [0, 1, off[1]]]), (W, H)), 22)[..., None]; bg = bg * (1 - sh * s)
    if rim: r = Gs(cv2.dilate(al, cv2.getStructuringElement(2, (rim * 2 + 1,) * 2)), 1.2)[..., None]; bg = bg * (1 - r) + rc * r
    e = Gs(al, 1.1)[..., None]; return np.clip(bg * (1 - e) + man * e, 0, 1)
def head(al): ys, xs = np.where(al > .6); y = np.percentile(ys, .3); m = (ys < y + 150); return float(xs[m].mean()), float(y)
def groove(a, al):
    INK = [C(59, 13, 26), C(140, 24, 56), C(224, 72, 42), C(255, 178, 62), C(255, 233, 194)]; t = cv2.bilateralFilter(tone(a, al, .62), 9, .12, 7); man = np.zeros((H, W, 3), f32) + INK[0]
    for k, th in enumerate((.17, .36, .56, .77)): m = ss((t - th) / .035 + .5)[..., None]; man = man * (1 - m) + INK[k + 1] * m
    x, y = head(al); d = np.hypot(xx - x, yy - (y + 330)); bg = np.zeros((H, W, 3), f32) + C(255, 233, 194)
    for r, c in ((860, C(255, 160, 30)), (700, C(240, 86, 28)), (540, C(218, 30, 92)), (390, C(122, 16, 50))): m = np.clip((r - d) / 1.6 + .5, 0, 1)[..., None]; bg = bg * (1 - m) + c * m
    p = img("n2/stripes.webp").mean(2, keepdims=True); return over(bg * (p / p.mean()) ** 1.2, man, al, sh=.35)
def hiphop(a, al): t = tone(a, al, .78); t = .5 * t + .5 * t * t * (3 - 2 * t); return over(img("n3/brick.webp") * .92, duo(t, C(18, 15, 14), C(255, 247, 234)), al, 9, C(250, 244, 232), .6)
def khaliji(a, al): t = tone(a, al, .74); g = np.clip(a / np.percentile(a[al > .5], 99), 0, 1) ** .72; man = .55 * g * C(255, 214, 150) + .45 * duo(t, C(52, 12, 8), C(255, 200, 118)); return over(img("n4/drumwall.webp"), man, al, sh=.6)
def electronic(a, al):
    bg = np.zeros((H, W, 3), f32) + C(24, 60, 220) * (1.1 - .45 * yy / H)[..., None]; r = np.random.default_rng(5); n = 9; w = W // n
    for i in range(n): h = 420 + 620 * r.random() * (1 - abs(i - 4) / 9); k = np.floor((H - yy) / 44); m = ((xx // w == i) & ((xx % w) > 12) & (((H - yy) % 44) > 9) & (H - yy < h + 330))[..., None]; hot = np.clip((k * 44 - h + 60) / 400, 0, 1)[..., None]; bg = np.where(m, C(255, 96, 56) * (1 - hot) + C(255, 236, 210) * hot, bg)
    dots = (.82 + .18 * np.clip(np.cos(xx * math.pi / 4.5) * np.cos(yy * math.pi / 4.5) + .6, 0, 1))[..., None]; o = over(bg * dots, duo(tone(a, al, .70), C(13, 20, 78), C(255, 243, 228)), al, 0, None, .45)
    s = cv2.resize(cv2.imread(R + "n5/stage5.webp"), (W, H)).astype(f32) / 255; lum = Gs(s.max(2), 1)[1500:1800]; m = ss((.15 - lum) / .05); solid = ss((np.arange(300)[:, None] - 170) / 60); m = np.maximum(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7))) * ss((np.arange(300)[:, None] - 30) / 40), solid)[..., None]; y0 = 1480; o[y0:y0 + 300] = o[y0:y0 + 300] * (1 - m) + C(6, 9, 34) * m; o[y0 + 300:] = C(6, 9, 34); return o
def jazz(a, al): x, y = head(al); v = img("n6/velvet.webp"); g = np.exp(-(((xx - x) / 520) ** 2 + ((yy - y - 420) / 760) ** 2))[..., None]; return over(v * (.42 + .95 * g), duo(tone(a, al, .74), C(26, 18, 10), C(255, 232, 186)), al, sh=.65, off=(40, 26))
def orchestra(a, al): x, y = head(al); v = img("n10/plum.webp"); d = np.hypot(xx - x, (yy - y - 330) * .92); s = ss((520 - d) / 26)[..., None]; bg = v * (.30 + 1.05 * s) + C(255, 226, 170) * s * .13; return over(bg, duo(tone(a, al, .72), C(32, 10, 44), C(255, 240, 214)) * (.62 + .38 * Gs(s[..., 0], 60)[..., None]), al, sh=.55, off=(34, 24))
def edge(kind, y0):
    """the date panel's top edge, as a height per column, and an optional strip of picture along it"""
    x = np.arange(W)
    if kind == "torn": return y0 + np.interp(x, np.linspace(0, W, 90), np.random.default_rng(8).normal(0, 5, 90)) - .02 * (x - 540)
    if kind == "waves": return y0 + 26 - 52 * np.sqrt(np.clip(1 - ((x % 180) / 90 - 1) ** 2, 0, 1))
    if kind == "steps": return y0 + np.random.default_rng(3).integers(-3, 3, 27)[x // 40] * 14.
    if kind == "stage": return y0 + 70 * ((x - 540) / 540.) ** 2 - 20
    return np.full(W, float(y0))
#       art, word font, word colour, size, y, tilt, panel font, panel colour, panel ink, edge, strip
GOLD = C(255, 212, 130); CR = C(246, 236, 214)
ART = {2: (groove, "Shrikhand", C(59, 13, 26), 400, 350, 0, "Shrikhand", C(59, 13, 26), C(255, 233, 194), "waves", None),
       3: (hiphop, "RubikWetPaint", C(255, 222, 40), 420, 380, 5, "PermanentMarker", C(20, 17, 16), CR, "torn", None),
       4: (khaliji, "ArefRuqaa", C(110, 14, 12), 250, 520, 0, "ArefRuqaa", C(42, 14, 12), GOLD, "flat", "sadu"),
       5: (electronic, "Righteous", C(255, 243, 228), 330, 330, 0, "Righteous", C(10, 14, 56), C(255, 243, 228), "steps", None),
       6: (jazz, "Limelight", C(255, 206, 110), 470, 360, 0, "Limelight", C(16, 13, 11), C(255, 232, 186), "flat", "keys"),
       10: (orchestra, "BodoniModa-italic", C(255, 206, 120), 330, 340, 0, "BodoniModa-italic", C(26, 8, 36), C(255, 236, 205), "stage", None)}
def strip(kind):
    if kind == "sadu": r = cv2.resize(cv2.imread(R + "n4/rug.webp"), (W, H)).astype(f32) / 255; return r[730:826]
    if kind == "keys":
        s = np.zeros((96, W, 3), f32) + C(250, 242, 226); k = W / 18; x = np.arange(W); s[:, (x % k) < 3] = C(40, 34, 30)
        for i in range(18):
            if i % 7 not in (2, 6): c = int((i + 1) * k); s[:58, max(0, c - 17):c + 17] = C(18, 15, 14)
        return s
    return None
