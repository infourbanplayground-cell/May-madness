#!/usr/bin/env python3
"""EP.09, THE LAST LAMP (Lights On, version 4): one real lamp on a cable, swinging in the dark. Every pass finds one player and his points, the last one finds the two at the top and cannot hold them both; it stops between them and goes out; then every lamp at the club comes on.
python3 ops/heist-lastlamp.py <work> <out dir> [frame,frame] ; ... mix out.mp4
<work>/../sw: lamp.png (ops/heist-swinglamp3d.py) and <name>.jpg/.npy = each painting with its depth map (Depth Anything V2, 728 px). The paintings are only lit and framed, never redrawn: Aamir (a minor) is his existing artwork."""
import os, sys, math
_Q = os.path.dirname(os.path.abspath(__file__)); _m = __name__; __name__ = "lib2"; exec(open(_Q + "/heist-turn.py").read()); __name__ = _m
BT = 60 / 103.5; B = lambda b: b * BT; END = B(54); NF = int(END * FPS); SW = WK + "/../sw/"
#       painting, beats, head in the painting, size, where the head goes, points, name, side the lamp comes from, reach
CUT = [("court", 0, 4), ("hamed", 4, 8, (468, 780), 1.62, (560, 760), 149, "HAMED", -1), ("qusai", 8, 12, (457, 1240), 1.95, (520, 800), 153, "QUSAI", 1), ("almuntaser", 12, 16, (450, 1100), 1.95, (560, 800), 161, "ALMUNTASER", -1), ("hassan", 16, 18, (440, 968), 1.95, (520, 780), 187, "HASSAN", 1), ("aamir", 18, 20, (558, 253), 1.22, (560, 690), 189, "AAMIR", -1), ("duo", 20, 42), ("dark", 42, 46), ("end", 46, 54)]
PX, PY, LL = 540, -1100, 1420      # where the cable hangs from, and its length to the bulb
h2, w2 = H // 2, W // 2; y2, x2 = np.mgrid[0:h2, 0:w2].astype(f32) * 2
start2 = start
def start():
    global LAMP, PIC, TX, MO, DUST
    start2(); n = lambda s, z, y, c=CREAM, f="c", tr=0: (s, f, z, y, c, tr); q = cv2.imread(SW + "lamp.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; LAMP = q
    PIC = {k: (cv2.imread(f"{SW}{k}.jpg").astype(f32) / 255, np.load(f"{SW}{k}.npy").astype(f32).clip(0, 1)) for k in ("hamed", "qusai", "almuntaser", "hassan", "aamir", "duo")}
    def at(items):      # words set anywhere, not only centred: (text, size, x, y, colour)
        t = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(t); [g.text((x, y), s, c, ImageFont.truetype(f"{WK}/c.ttf", z), anchor="mm") for s, z, x, y, c in items]; a = np.asarray(t).astype(f32); al = a[..., 3] / 255; sh = np.clip(cv2.GaussianBlur(al, (0, 0), 16) * 1.3, 0, .7); return np.dstack([a[..., 2::-1] * al[..., None], al + sh * (1 - al)])
    TX = {c[0]: at([(str(c[6]), 330, 540, 1330, GOLD), (c[7], 120, 540, 1520, CREAM)]) for c in CUT if len(c) > 4}
    TX |= {"h1": words([n("FIVE PLAYERS.", 165, 1180)]), "h2": words([n("ONE LIGHT.", 230, 1350, GOLD)]), "won": words([n("THEY WON NIGHT ONE", 92, 1360), n("TOGETHER.", 190, 1490)]), "L": at([("187", 270, 275, 1330, GOLD), ("HASSAN", 92, 275, 1490, CREAM)]), "R": at([("189", 270, 805, 1330, GOLD), ("AAMIR", 92, 805, 1490, CREAM)]), "two": words([n("TWO POINTS.", 210, 1400)]), "dark": words([n("WHO GETS THE LIGHT?", 150, 900)]), "ton": words([n("TONIGHT", 210, 500, GOLD)]), "e1": words([n("THE BIG SCORE", 120, 660)]), "e2": words([n("LAST NIGHT  ·  DOUBLE POINTS", 46, 760, f="w", tr=.05), n("5:30 PM", 60, 836, GOLD, "w", .05)])}
    r = np.random.default_rng(4); MO = r.random((150, 5))
def lit(k, z, hx, hy, tx, ty, th, on, lz, cx=0.):
    """a painting in the light of the lamp: dark but for what the bulb reaches, shaded by the painting's own depth"""
    a, d = PIC[k]; M = f32([[z, 0, tx - hx * z], [0, z, ty - hy * z]]); bv = 0 if k in ("aamir", "duo") else None
    dd = cv2.warpAffine(d, f32([[z / 2, 0, M[0, 2] / 2], [0, z / 2, M[1, 2] / 2]]), (w2, h2), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    p = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if cx: gx, gy = np.meshgrid(np.arange(W, dtype=f32), np.arange(H, dtype=f32)); s = cv2.resize(cv2.GaussianBlur(dd, (0, 0), 5), (W, H)); p = cv2.remap(p, gx + (s - .55) * cx, gy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    lx, ly = PX + LL * math.sin(th), PY + LL * math.cos(th); zz = cv2.GaussianBlur(dd, (0, 0), 3.2) * 560; gx = cv2.Sobel(zz, cv2.CV_32F, 1, 0, ksize=5, scale=1 / 128) / 2; gy = cv2.Sobel(zz, cv2.CV_32F, 0, 1, ksize=5, scale=1 / 128) / 2; q = 1 / np.sqrt(gx * gx * 3 + gy * gy * 3 + 1); nx, ny, nz = -gx * 1.73 * q, -gy * 1.73 * q, q
    vx, vy, vz = lx - x2, ly + 60 - y2, lz - zz; D = np.sqrt(vx * vx + vy * vy + vz * vz); lam = np.clip((nx * vx + ny * vy + nz * vz) / D, 0, 1); dy = np.maximum(0, y2 - ly); beam = np.exp(-((x2 - lx - math.tan(th) * dy * 1.1) / (165 + .30 * dy)) ** 2); I = on * beam * (.20 + 1.05 * lam) * 2.35 / (1 + (D / 760) ** 2) * (.16 + .84 * ss((dd - .10) / .22)); I = 1.12 * (1 - np.exp(-I / 1.02)); I = cv2.resize(cv2.GaussianBlur(I, (0, 0), 1.2), (W, H))[..., None]      # a soft ceiling: skin keeps its own colour under the bulb
    top = ss((yy - M[1, 2] + 60) / 260)[..., None] if bv == 0 else 1.; L = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY)[..., None]
    return (L * .55 + p * .45) * C(.050, .055, .150) * top + p * I * C(1.10, .95, .76) * top + C(.006, .006, .016)
def lampon(o, th, on, bt):
    """the lamp itself, its beam in the dusty air, and the glow of the bulb"""
    lx, ly = PX + LL * math.sin(th), PY + LL * math.cos(th); dx, dy = x2 - lx, y2 - ly; c, s = math.cos(th), math.sin(th); u = dx * c + -dy * s * -1 * -1; u = dx * c - dy * s; v = dx * s + dy * c      # along the lamp's own axis
    cone = np.exp(-(u / (120 + .52 * np.maximum(v, 0))) ** 4) * ss((v + 10) / 60) * np.exp(-np.maximum(v, 0) / 620); g = np.hypot(dx, dy); air = cone * .115 + np.exp(-g / 45) * .85 + np.exp(-g / 190) * .20; m = np.zeros((h2, w2), f32)
    for a, b, e, d, f in MO: x = (a * 1300 + 20 * math.sin(bt * (.4 + d) + 9 * b) + 30 * bt * (d - .4)) % 1300 - 110; y = (b * 2100 - (8 + 26 * e) * bt) % 2100 - 90; cv2.circle(m, (int(x * 4), int(y * 4)), int((.5 + 1.7 * f ** 3) * 8), float(.3 + .7 * e), -1, cv2.LINE_AA, 3)
    air = air + cv2.GaussianBlur(m, (0, 0), .8) * cone * .75; o = o + cv2.resize(air, (W, H))[..., None] * C(1, .80, .50) * on; z = .92; R_ = f32([[z * c, z * s, lx - z * (c * 450 + s * 600)], [-z * s, z * c, ly - z * (-s * 450 + c * 600)]]); q = cv2.warpAffine(LAMP, R_, (W, H), flags=cv2.INTER_AREA); tp = R_ @ (450, 4, 1); cb = np.zeros((H, W), f32); cv2.line(cb, (int(PX * 16), int(PY * 16)), (int(tp[0] * 16), int(tp[1] * 16)), 1., 7, cv2.LINE_AA, 4); o = o * (1 - cb[..., None]) + cb[..., None] * C(.030, .026, .032)
    q3 = np.clip(q[..., :3], 0, 1); w = (q3.max(2, keepdims=True) > .25); q3 = q3 * (on * 1.0 + (1 - on) * np.where(w, .10, .8)); return o * (1 - q[..., 3:]) + q3 + cv2.resize((np.exp(-np.hypot(dx - 0, dy - 12) / 26) * 1.0), (W, H))[..., None] * C(1, .82, .52) * on
def swing(b):
    """the lamp's angle through the two of them: wide and slow, then pushed, faster, then dying down to nothing"""
    A = float(np.interp(b, (20, 23, 26, 28, 34, 38, 40.6, 42), (.10, .085, .10, .185, .19, .13, .012, 0))); ph = float(np.interp(b, (20, 24, 28, 42), (0, 1, 2, 9))); return -A * math.sin(math.pi * (ph + .0)) if b < 28 else A * math.sin(math.pi * (ph - 2) - math.pi / 2 * 0) * -1
def one(i):
    t = i / FPS; c = next(q for q in reversed(CUT) if t >= B(q[1]) - 1e-6); k, b0, b1 = c[:3]; u = t - B(b0); D = B(b1) - B(b0); b = t / BT; on = lambda x, y: float(ss((u - x) / .13) * (1 - ss((u - y + .02) / .12))); rise = lambda x: 12 * (1 - float(ss((u - x) / .4)))
    fin = lambda o: np.where(o > .84, .84 + .16 * (1 - np.exp(-(o - .84) / .28)), np.maximum(o, 0)) * 255 * VIG
    if k == "court":
        a, p, LP = clip6766(u); v = max(0, u - .5 * BT); L = float(ss(v / .10)) * (1 - .35 * math.exp(-v * 6)); th = .16 * math.sin(v * 1.9) * (1 - math.exp(-v * 1.2)); lx, ly = PX + LL * math.sin(th), PY + LL * math.cos(th); dy = np.maximum(0, yy - ly); I = np.exp(-((xx - lx - math.tan(th) * dy) / (230 + .42 * dy)) ** 2) * ss((yy - 800) / 260) * 1.05 / (1 + (dy / 1500) ** 2); g = cv2.cvtColor(np.clip(p, 0, 1).astype(f32), cv2.COLOR_BGR2GRAY)[..., None]; o = (g * .55 + p * .45) * C(.05, .055, .15) + p * (I * L)[..., None] * C(1.1, .95, .76); o = fin(lampon(cam(o, 1.0 + .03 * u / D, 540, 900), th, L, t)); o *= 1 - (.35 * L * np.exp(-((yy - 1300) / 300) ** 2))[..., None]; o = put(o, TX["h1"], on(.42, D), rise(.42)); o = put(o, TX["h2"], on(2 * BT, D), rise(2 * BT))
    elif len(c) > 4:
        _, _, _, (hx, hy), z, (tx, ty), pt, nm, sd = c; f = u / D; th = sd * .43 * (1 - 2 * f) if False else sd * .40 * math.cos(math.pi * (f * .94 + .03)); L = 1.; e = float(ss((f - .0) / .12) * (1 - ss((f - .93) / .07))); z = z * (1 + .07 * f); o = lit(k, z, hx, hy, tx + 10 * sd * f, ty, th * .62, 1.35, 700, -sd * 26 * (f - .5)); o = fin(lampon(o, th, 1., t)); w = math.exp(-(th / .20) ** 2) if f < .5 else math.exp(-(th / .30) ** 2); o *= 1 - (.45 * w * ss((yy - 1130) / 160))[..., None]; o = put(o, TX[k], w)
    elif k == "duo":
        th = swing(b) + .30 * math.exp(-(b - 20) * 1.7); off = float(ss((b - 41.80) / .10)); L = 1 - off; f = u / D; z = 1.20 + .13 * float(ss((b - 24) / 14)); zz_ = z; o = lit("duo", zz_, 522, 330, 540, 345 + 330 * 1.2 + 45 * float(ss((b - 24) / 14)), th, 1.7 * L, 620, 110 * th); o = fin(lampon(o, th, L, t)); x = th / .10; q = float(ss((b - 40.3) / .4)); sL = float(ss(.5 - x * .8)) * (1 - q); sR = float(ss(.5 + x * .8)) * (1 - q); a = float(ss((b - 24.6) / .4)); o *= 1 - (.55 * L * ss((yy - 1130) / 170))[..., None]
        o = put(o, TX["won"], on(.12, 4.3 * BT), rise(.12)); o = put(o, TX["L"], a * (.10 + .90 * sL) * (1 - q)); o = put(o, TX["R"], a * (.10 + .90 * sR) * (1 - q)); o = put(o, TX["two"], q * L)
        if off: o *= 1 - .9 * off
    elif k == "dark": r = float(ss((u - 1.9) / .2)); o = np.zeros((H, W, 3), f32) + 2.; o = put(o, TX["dark"], on(.55, D - .12), rise(.55))
    else:
        a, p, LP = clip6766(u + B(4)); m, ed, gl = wave(LP, u * 1.25 + .1); o = a * .5 * (1 - m) + p * m; o = fin((o * (1 + .6 * ed * C(1, .86, .66)) + gl * C(1, .86, .62)) * float(ss((u + .02) / .12))); o *= 1 - (.55 * ss((yy - 1330) / 300))[..., None] * float(ss(u / .5)); o *= 1 - (.32 * float(ss((u - .1) / .3)) * np.exp(-((yy - 600) / 330) ** 2))[..., None]; o = put(o, TX["ton"], on(.15, 99), rise(.15)); o = put(o, TX["e1"], on(.2 + BT, 99)); o = put(o, LOGO, on(.2 + BT, 99)); o = put(o, TX["e2"], on(.2 + 2 * BT, 99)); o = put(o, T["e3"], on(.2 + 2 * BT, 99)); o *= 1 - float(ss((t - END + .45) / .42))
    o = o + GR[i % 6] * .8; cv2.imwrite(f"{DST}/{i:04d}.jpg", np.clip(o, 0, 255).astype(np.uint8), [1, 95])
if __name__ == "__main__":
    if len(sys.argv) > 4 and sys.argv[3] == "mix": exec(open(R + "ops/heist_duel_mix.py").read()); mix(sys.argv[4]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [i for i in range(NF) if not os.path.exists(f"{DST}/{i:04d}.jpg")]
    start(); print("tools ok", flush=True)
    import multiprocessing as mp
    with mp.get_context("fork").Pool(int(os.environ.get("NP", 4))) as p: list(p.imap_unordered(one, fr, chunksize=1 if len(sys.argv) > 3 else 6))
