# -*- coding: utf-8 -*-
"""HEADLINERS press portraits: the grown-up version (owner, 22 Dec 2026, on the neon rockstar: "looks childish").
Band photography, not effects: a tight crop, ONE light, one colour a night, grain, hardly any type. No props, no glow, no sparks.
The light is worked out on a simple head-and-shoulders form and multiplied into the player's own photo; the face is never redrawn.
  EYES=x1,y1,x2,y2 python3.13 ops/headliners-press.py <cutout.png> <out dir> [night ...]   then  node ops/render-headliners.mjs press
SHOWS THE SECRET GENRES by colour and title: private until each reveal."""
import importlib.util, math, os, sys
import cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1350; EX, EYY, EDP = 540, 560, 252
E = [float(v) for v in os.environ.get("EYES", "504,421,665,416").split(",")]; ED = math.hypot(E[2] - E[0], E[3] - E[1]); K = EDP / ED; G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); m3 = lambda a: a[..., None]; C = lambda *v: np.array(v, np.float32)
hx = lambda h: C(*[(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
def noise(sc, sd):
    q = np.random.default_rng(sd); o = np.zeros((H, W), np.float32)
    for i in range(5): o += cv2.resize(q.random((max(2, H // (sc >> i)), max(2, W // (sc >> i)))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .5 ** i
    return (o - o.min()) / (o.max() - o.min())
def load():
    s = Image.open(sys.argv[1]).convert("RGBA"); s = s.rotate(math.degrees(math.atan2(E[3] - E[1], E[2] - E[0])), Image.BICUBIC, center=((E[0] + E[2]) / 2, (E[1] + E[3]) / 2)); im = s.resize((round(s.width * K), round(s.height * K)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 70, 2)); P = Image.new("RGBA", (W, H)); P.paste(im, (round(EX - (E[0] + E[2]) / 2 * K), round(EYY - (E[1] + E[3]) / 2 * K)), im); p = np.asarray(P).astype(np.float32) / 255
    a = G(cv2.erode(np.clip((p[..., 3] - .16) * 1.25, 0, 1), np.ones((3, 3))), .9); l = p[..., :3] ** 2.2; l[..., 1] *= .955; return a, l
A, LIN = load(); AL = m3(A); LUM = (LIN * C(.3, .59, .11)).sum(2); u = EDP / 100.
# the photo's own flat light, taken out broadly so a new one can go in: keep skin tone and detail, divide by the blurred shading
SK = (np.hypot((xx - EX) / (118 * u), (yy - EYY - 42 * u) / (150 * u)) < .8) & (LUM > .08); TONE = np.median(LUM[SK]); BL = G(LUM * A, 70) / (G(A, 70) + 1e-3); FLAT = LIN * m3(np.clip((TONE / (BL + .30 * TONE)), .4, 1.7) ** .42)
# a simple form: skull, nose, brow, cheeks, neck, shoulders
d = lambda x0, y0, a, b: np.sqrt(np.clip(1 - ((xx - EX - x0 * u) / (a * u)) ** 2 - ((yy - EYY - y0 * u) / (b * u)) ** 2, 0, None)); bump = lambda x0, y0, sx, sy, h: h * u * np.exp(-((xx - EX - x0 * u) / (sx * u)) ** 2 - ((yy - EYY - y0 * u) / (sy * u)) ** 2)
Z = 100 * u * d(0, 26, 112, 172); Z = np.maximum(Z, 62 * u * np.sqrt(np.clip(1 - ((xx - EX) / (74 * u)) ** 2, 0, None)) * (yy > EYY + 90 * u) - 26 * u); Zb = 74 * u * np.clip(1 - np.abs((xx - EX) / (250 * u)) ** 2.4, 0, None) ** .5 * np.clip((yy - EYY - 178 * u) / (70 * u), 0, 1) ** .6 - 30 * u; Z = np.maximum(Z, Zb); Z = G(Z.astype(np.float32), 5 * u)
Z += bump(0, 34, 13, 34, 17) + bump(0, 58, 19, 13, 15) + bump(-46, -26, 34, 11, 6) + bump(46, -26, 34, 11, 6) - bump(-50, 0, 24, 14, 7) - bump(50, 0, 24, 14, 7) + bump(-58, 48, 30, 26, 7) + bump(58, 48, 30, 26, 7) + bump(0, 108, 34, 12, 6) + bump(0, 146, 30, 18, 8)
Z += np.clip((np.log(LUM + .01) - G(np.log(LUM + .01), 5 * u)), -.6, .6) * 3.0 * u; gx, gy = cv2.Sobel(Z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(Z, cv2.CV_32F, 0, 1, ksize=3) / 8; gx, gy = G(gx, 1.6 * u), G(gy, 1.6 * u); nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); NX, NY = -gx * nz, -gy * nz
DI = cv2.distanceTransform((A > .5).astype(np.uint8), cv2.DIST_L2, 5)
def light(az, el, soft=.18, wrap=.0):
    """One lamp: az degrees from the camera (negative = from the left), el above. Lambert with a hard edge, and the nose's shadow."""
    a, e = math.radians(az), math.radians(el); lx, ly, lz = math.sin(a) * math.cos(e), -math.sin(e), math.cos(a) * math.cos(e); nl = NX * lx + NY * ly + nz * lz; s = np.ones_like(nl); st = 5 * u / 2.5; Zs = Z.copy()
    for i in range(1, 16):       # march towards the lamp: what stands in the way?
        dx, dy = lx * st * i, ly * st * i; M = np.float32([[1, 0, -dx], [0, 1, -dy]]); q = cv2.warpAffine(Zs, M, (W, H), borderMode=cv2.BORDER_REPLICATE); s = np.minimum(s, np.clip(1 - (q - Z - lz * st * i) / (6 * u), 0, 1))
    return np.clip((nl + wrap) / (1 + wrap), 0, 1) ** (1 + soft) * (.12 + .88 * G(s, 1.4 * u))
def film(x, name, tint=None, sat=1., expo=1., con=.5, gr=.030, black=0., soft=.10):
    """Exposure, a curve, one tint, halation kept tiny, silver grain that sits in the mid-tones."""
    x = x * expo; x = x * (1 - soft) + G(x, 16) * soft; y = 1 - np.exp(-np.clip(x, 0, None)); y = y ** (1 / 2.2); y = np.clip((y - black) / (1 - black), 0, 1); y = y * (1 - con) + y * y * (3 - 2 * y) * con; l = (y * C(.3, .59, .11)).sum(2, keepdims=True)
    y = l + (y - l) * sat if tint is None else np.stack([np.interp(l[..., 0], np.linspace(0, 1, len(tint)), [t[c] for t in tint]) for c in range(3)], 2)
    r = np.random.default_rng(int(name) + 40); g = G(r.normal(0, 1, (H, W)).astype(np.float32), .85) * 1.9; g = g + G(r.normal(0, 1, (H, W)).astype(np.float32), 2.2) * 2.2; y = y + m3(g * gr * (.35 + 1.3 * np.sqrt(np.clip(l[..., 0] * (1 - l[..., 0]), 0, 1)))); os.makedirs(sys.argv[2], exist_ok=True); Image.fromarray((np.clip(y, 0, 1) * 255).astype(np.uint8)).save(f"{sys.argv[2]}/press-{name}.png")
sr = lambda *hs: [np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for h in hs]; on = lambda bg, f: bg * (1 - AL) + f * AL; mono = lambda x: m3((x * C(.38, .52, .10)).sum(2)) * np.ones(3, np.float32); wall = lambda x0, y0, s, k: m3(np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / s ** 2) * k * (.9 + .2 * noise(260, 7))) * np.ones(3, np.float32)


def n1(): L = light(-62, 26) * 3.1 + .035; film(on(wall(60, 300, 520, .012), mono(FLAT) * m3(L)), "1", sr("#060606", "#7d7a76", "#f4f1ea"), con=.72, gr=.042, black=.02)
def n2():
    r = np.random.default_rng(6); sp = np.zeros((H, W), np.float32)
    for j in range(17):
        for i in range(13): X, Y = i * 92 + (j % 2) * 46 - 20 + 16 * math.sin(j * .9), j * 84 + 10 * math.sin(i) - 10; cv2.ellipse(sp, (int(X), int(Y)), (int(15 + 4 * r.random()), int(10 + 3 * r.random())), -24 + 5 * math.sin(i * .7), 0, 360, float(.55 + .75 * r.random()), -1, cv2.LINE_AA)
    sh = cv2.warpAffine(G(sp, 2.4), np.float32([[1, 0, 0], [0, 1, 0]]), (W, H)); L = light(34, 30, wrap=.15) * (.40 + 2.6 * sh) + .05; film(on(m3(.020 + .20 * G(sp, 3.2)) * C(1, .16, .13) * .8 + C(.030, .002, .006), FLAT * m3(L) * C(1.2, .80, .62)), "2", None, 1.05, 1.15, .55, .028)
def n3(): L = light(-14, 46) * 2.6 + light(60, 10) * .35 + .05; film(on(wall(540, 180, 520, .030), mono(FLAT) * m3(L)), "3", sr("#050403", "#4b3110", "#b98435", "#fbe6b4"), con=.62, gr=.030, black=.02)
def n4():
    q = np.zeros((H, W), np.uint8); s = 176
    for j in range(-1, 11):
        for i in range(-1, 9):
            X, Y = i * s + (s // 2) * (j % 2), j * s * .5 * 1.72; pts = [(X + (80 if k % 2 == 0 else 50) * math.cos(k * math.pi / 8 + math.pi / 8), Y + (80 if k % 2 == 0 else 50) * math.sin(k * math.pi / 8 + math.pi / 8)) for k in range(16)]; cv2.fillPoly(q, [np.int32(pts)], 255, cv2.LINE_AA); cv2.circle(q, (int(X), int(Y)), 17, 0, -1, cv2.LINE_AA)
    M = cv2.getRotationMatrix2D((540, 700), -9, 1.06); M[0, 1] += .16; q = cv2.warpAffine(q, M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255; f = cv2.remap(q, xx + (Z * .22).astype(np.float32), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); L = light(-40, 24, wrap=.2) * (.50 + 1.95 * G(f, 3.4)) + .05
    film(on(m3(.030 + .36 * G(q, 4.5) * (.35 + .65 * np.exp(-((xx - 160) ** 2 + (yy - 420) ** 2) / 760 ** 2))) * C(1, .50, .20), FLAT * m3(L) * C(1.18, .90, .66)), "4", None, .95, 1.12, .55, .026)
def n5(): L = light(78, 6) * 2.6 + light(-78, 6) * 1.5 + .02; y = on(wall(540, 700, 900, .010), mono(FLAT) * m3(L)); b = ((yy // 9) % 2 == 0).astype(np.float32); y = y * m3(.80 + .20 * b); film(y, "5", sr("#020504", "#0b4a3c", "#4fd6a4", "#eefff6"), con=.6, gr=.026, black=.02)
def n6(): s = noise(520, 12) ** 1.5; L = light(-28, 52) * 2.7 + .03; sm = m3(s * np.clip(1.15 - np.abs(xx - 300 - yy * .22) / 420, 0, 1) * .17) * np.ones(3, np.float32); film(on(sm, mono(FLAT) * m3(L)) + sm * .12, "6", sr("#03060f", "#16357c", "#7f9fd8", "#f3f3ee"), con=.55, gr=.034, black=.01)
def n7(): sh = G(np.roll(np.roll(A, 74, 1), 40, 0), 20); L = light(-22, 26, wrap=.4) * 1.55 + .42; bg = np.ones((H, W, 3), np.float32) * hx("#F2557F") * 1.75 * m3(1 - .62 * sh); film(on(bg, FLAT * m3(L) * C(1.12, .93, .82) * .92), "7", None, 1.08, 1.12, .30, .018)
def n8(): sh = G(cv2.warpAffine(A, np.float32([[1.12, 0, 60], [0, 1.12, -120]]), (W, H)), 5); L = light(-46, 20) * 2.7 + .10; bg = np.ones((H, W, 3), np.float32) * hx("#E8671B") * 1.7 * m3((1 - .90 * sh) * (1.05 - .45 * xx / W)); film(on(bg, FLAT * m3(L) * C(1.2, .84, .60)), "8", None, 1.05, 1.05, .5, .028)
def n9(): rim = np.exp(-DI / 9.) * 2.4 + np.exp(-DI / 46.) * .42; hz = np.exp(-((xx - 540) ** 2 + (yy - 330) ** 2) / 520 ** 2); L = light(0, 20) * .30; film(on(m3(.10 + 1.7 * hz * (.75 + .5 * noise(420, 6))) * C(.80, .90, 1), mono(FLAT) * m3(L) * 1.1 + m3(rim * (.25 + 2.2 * LUM ** .5) * np.clip(1.15 - yy / 1500, 0, 1)) * C(.9, .95, 1)), "9", sr("#05070b", "#4a5a70", "#b9c7d6", "#ffffff"), con=.5, gr=.036)
def n10(): L = light(-36, 34) * 2.6 + light(70, 20) * .5 + .04; film(on(wall(760, 300, 620, .10), mono(FLAT) * m3(L)), "10", sr("#0a0502", "#6a3a10", "#d9a24a", "#fff3d0"), con=.6, gr=.028, black=.01)


TT = ["No Let", "Golden Point", "Off the Glass", "ليالي مسقط", "Vibora", "The Slow Lob", "Bandeja!", "Chiquita", "Out of the Cage", "One More Set"]; NM = os.environ.get("NAME", "")
def go(n): globals()["n" + n](); return n
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: print(list(ex.map(go, sys.argv[3:] or [str(i) for i in range(1, 11)])))
    s = importlib.util.spec_from_file_location("C", HERE + "/ops/mock-headliners-covers.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); lg = m.b64(Image.open(HERE + "/brand/headliners/logo.webp").convert("RGBA")); h = ""
    for i, t in enumerate(TT):
        if os.path.exists(f"{sys.argv[2]}/press-{i + 1}.png"): h += (f'<div class="cv" id="press-{i + 1}"><img src="file://{os.path.abspath(sys.argv[2])}/press-{i + 1}.png" style="position:absolute;inset:0"><div class="f" style="background:linear-gradient(transparent 78%,rgba(0,0,0,.42))"></div><div class="t" style="left:56px;bottom:52px;width:196px;height:62px;background:#fff;-webkit-mask:url({lg}) left center/contain no-repeat"></div>'
                f'<div class="t" style="right:56px;bottom:54px;text-align:right;color:#fff;font:{"400 46px/1 Lalezar" if i == 3 else "600 36px/1 Fam"}">{t}</div></div>')
    open(m.SP + "/headliners-press.html", "w").write(f"<!doctype html><meta charset='utf-8'><style>{m.CSS}.cv{{width:{W}px;height:{H}px}}</style>{h}")
