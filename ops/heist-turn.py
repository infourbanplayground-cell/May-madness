#!/usr/bin/env python3
"""EP.09, LIGHTS ON, version 2: each man stands in the dark as a real photograph; his lamp comes on and he becomes the Heist artwork; then the lamps go out one by one and one stays on.
python3 ops/heist-turn.py <work> <out dir> [n,n] ; ... mix out.mp4      (work as in ops/heist-lightson.py, whose look and tools it uses)
Pictures: brand/heist/nights/ep09/lights-art/<name>-a.jpg (photo, lamps off) and -b.jpg (artwork, lamps on), made as a matching pair. Aamir (a minor) appears only as his existing champion artwork."""
import os, sys
_R = os.path.dirname(os.path.abspath(__file__)); _n = __name__; __name__ = "lib"; exec(open(_R + "/heist-lightson.py").read()); __name__ = _n
ART = R + "brand/heist/nights/ep09/lights-art/"; NB = 54; END = 34.1; NF = int(END * FPS)
MEN = [("hamed", "HAMED", 149, [(805, 440), (35, 462), (757, 697)], 500), ("qusai", "QUSAI", 153, [(255, 652)], 480), ("almuntaser", "ALMUNTASER", 161, [(272, 693)], 560), ("hassan", "HASSAN", 187, [(1044, 860), (33, 870)], 500)]
#       kind, from beat, to beat
CUT = [("roof", 0, 6), (0, 6, 11), (1, 11, 16), (2, 16, 21), (3, 21, 26), ("aamir", 26, 32), ("won", 32, 36), ("out0", 36, 37), ("out1", 37, 38), ("out2", 38, 39), ("out3", 39, 40), ("outA", 40, 41), ("last", 41, NB)]
def dusk(a, m, hz, M=None):
    """the owner's day picture an hour after sunset, as a photograph"""
    L = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)[..., None]; s = np.clip(L + (a - L) * .85, 0, 1); o = s ** 1.25 * C(.42, .46, .60) + C(.012, .018, .035); g = np.clip(yy / hz, 0, 1.1); sky = ramp(g, [(0, C(.13, .22, .38)), (.6, C(.27, .36, .50)), (.86, C(.50, .45, .47)), (1, C(.66, .47, .36))]); return o * (1 - m) + sky * .78 * m
def ecc(r, p):
    e = lambda a: cv2.GaussianBlur(cv2.magnitude(cv2.Sobel(cv2.cvtColor(a, 6), cv2.CV_32F, 1, 0), cv2.Sobel(cv2.cvtColor(a, 6), cv2.CV_32F, 0, 1)), (0, 0), 3); q = lambda a: cv2.resize(e(a), (540, 960)); cc, M = cv2.findTransformECC(q(r), q(p), np.eye(2, 3, dtype=f32), cv2.MOTION_AFFINE, (3, 150, 1e-6), None, 5); M[:, 2] *= 2; return cc, cv2.warpAffine(p, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
start1 = start
def start():
    global A, PL, T2, WON, AS
    start1(); n = lambda s, z, y, c=CREAM, f="c", tr=0: (s, f, z, y, c, tr); rd = lambda f: cv2.imread(f).astype(f32) / 255; A = []
    for k, nm, pt, lp, _ in MEN:
        r, p = rd(ART + k + "-a.jpg"), rd(ART + k + "-b.jpg"); cc, p = ecc(r, p); r = r * np.clip(.235 / r.mean(), .6, 1.25); r = np.clip(r, 0, 1) ** 1.12 * C(.82, .88, 1.04) * 1.22
        A.append((r, p, cc))
    a = cv2.resize(cv2.imread(R + "brand/club-3d/ref/p6783.jpg"), (W, H), interpolation=cv2.INTER_CUBIC).astype(f32) / 255; X = np.zeros((H, W), f32); X[930:] = 1; m = skymask(a, X, 860); g = np.clip((yy - 420) / 500, 0, 1)[..., None] ** 1.6; AS = [np.zeros((H, W, 3), f32), None]; AS[0][:930] = cv2.resize(A[1][1][:610, ::-1], (W, 930), interpolation=cv2.INTER_CUBIC); AS[0] = AS[0] * (1 - .75 * g) + C(.98, .47, .25) * .75 * g; AS[1] = A[3][1][:600]; PL = (dusk(a, m, 860), grade(paint(a), .92) * C(.95, .80, .98) * (1 - m) + AS[0] * m)
    w = cv2.imread(f"{WK}/bs/ep01-champions.jpg").astype(f32) / 255; k = H / w.shape[0]; w = cv2.resize(w, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); x = (w.shape[1] - W) // 2; WON = w[:, x - 20:x - 20 + W]
    T2 = {i: words([n(v[1], 220, 245), n(f"{v[2]} POINTS", 88, 408, GOLD)], 930) for i, v in enumerate(MEN)}; T2["roof"] = words([n("ONE NIGHT LEFT.", 150, 400)]); T2["aamir"] = words([n("AAMIR", 220, 245), n("189 POINTS", 88, 408, GOLD)]); T2["won"] = words([n("THEY WON NIGHT ONE", 112, 1420), n("TOGETHER.", 170, 1550)], 900); T2["last"] = words([n("ONE STAYS ON.", 170, 400)])
def wave(LP, u):
    """how much of the picture the light has reached, its bright front, and the lamps' own glow"""
    m = np.zeros((H, W), f32); ed = m.copy(); gl = m.copy()
    for j, (x, y) in enumerate(LP):
        v = u - .14 * j
        if v <= 0: continue
        D = np.hypot(xx - x, yy - y); rad = 2600 * float(ss(v / 1.15)); m = np.maximum(m, ss((rad - D) / 430)); ed = np.maximum(ed, np.exp(-((D - rad + 190) / 150) ** 2) * (1 - float(ss((v - .7) / .4)))); gl += (np.exp(-(D / 26) ** 2) * 1.0 + np.exp(-D / 95) * .34) * float(ss(v / .14)) * (.45 + .55 * np.exp(-v * 2.2))
    return m[..., None], ed[..., None], gl[..., None]
def cam(o, z, cx, cy, dx=0.): return cv2.warpAffine(o, f32([[z, 0, cx * (1 - z) + dx], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC if o.ndim == 3 and o.shape[2] == 3 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def man(i, u, D, on, sg=1):
    """on: seconds since the lamp came on (or None), out: a number below zero = seconds since it went out"""
    r, p, _ = A[i]; LP, cx = MEN[i][3:]; e = u / D
    if on is None or on <= 0: k = 1 if on is None else 1 - float(ss(-on / .10)); m = np.full((H, W, 1), k if on is not None else 0., f32); ed = gl = 0
    else: m, ed, gl = wave(LP, on)
    o = (r * (1 - m) + p * m) * (1 + .7 * ed * C(1, .86, .66)) + gl * C(1, .86, .62); return cam(o, 1.015 + .055 * e, cx, 1180, sg * 6 * (e - .5))
def clip6766(u):
    k = 1 + int(round(u * FPS)); a = cv2.imread(f"{LN}c6766/{k:04d}.jpg").astype(f32) / 255; M = HM["6766"][k - 1] @ np.linalg.inv(HM["6766"][119]); P = lambda x, y: (lambda q: (q[0] / q[2], q[1] / q[2]))(M @ (x, y, 1.)); X = np.zeros((H, W), f32); cv2.fillPoly(X, [np.int32([P(*q) for q in NOSKY["6766"]])], 1); m = skymask(a, X, 900); sk = cv2.warpPerspective(AS[1], M @ np.array([[1.22, 0, -110 - 6 * u], [0, 1.65, -40], [0, 0, 1.]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); g = np.clip((yy - 480) / 440, 0, 1)[..., None] ** 1.6; sk = sk * (1 - .6 * g) + C(.98, .47, .25) * .6 * g; return dusk(a, m, 900), grade(paint(a), .95) * (1 - m) + sk * .92 * m, [P(1000, 702), P(45, 705)]
def one(i):
    t = i / FPS; k, b0, b1 = next(c for c in reversed(CUT) if t >= B(c[1]) - 1e-6); u = t - B(b0); D = B(b1) - B(b0); on = lambda x, y: float(ss((u - x) / .16) * (1 - ss((u - y + .02) / .12))); rise = lambda x: 9 * (1 - float(ss((u - x) / .5))); tx = []
    if k == "roof":
        j = 20 + int(round(u * FPS)); a = cv2.imread(f"{LN}c6771/{j:04d}.jpg").astype(f32) / 255; m = skymask(a, np.zeros((H, W), f32), 990); o = dusk(a, m, 990) * (1.18 - .30 * float(ss(u / D))); tx = [("roof", .7, D, 0)]
    elif isinstance(k, int): L = 2 * BT; o = man(k, u, D, u - L if u > L else None, 1 if k % 2 else -1); tx = [(k, L + .30, D, 0)]
    elif k == "aamir":
        L = 2 * BT; LP = [(74, 584), (978, 578)]; z = 1.02 + .05 * u / D; m, ed, gl = wave(LP, u - L); f = lambda v: cam(v, z, 525, 990); o = f(PL[0] * (1 - m) + PL[1] * m) * (1 + .6 * f(np.repeat(ed, 3, 2)) * C(1, .86, .66)) + f(np.repeat(gl, 3, 2)) * C(1, .86, .62); mm = f(np.repeat(m, 3, 2))[..., :1]
        s_ = stand(o, KU["aam"], .98, 560, 0, 1., -1, 1 + .035 * u / D); o = o * (1 - mm) + s_ * mm; o = o * (1 - .45 * ss((yy - 1450) / 420) * mm[..., 0])[..., None]; tx = [("aamir", L + .30, D, 0)]
    elif k == "won": o = cam(WON, 1.02 + .05 * u / D, 540, 700) * (1 - .78 * ss((yy - 1180) / 260))[..., None]; tx = [("won", .10, D, 0)]
    elif k == "outA": L = .30; q = 1 - float(ss((u - L) / .10)); s_ = stand(PL[1].copy(), KU["aam"], .98, 560, 0, 1., -1, 1.035); o = PL[0] * (1 - q) + s_ * q; o = cam(o, 1.05 + .01 * u / D, 525, 990)
    elif k[:3] == "out": L = .30; o = man(int(k[3]), D * 3 + u, D * 5, 9. if u < L else L - u, 1 if int(k[3]) % 2 else -1)
    else:
        a, p, LP = clip6766(u); L = 5 * BT; x, y = LP[0]; g = np.hypot(xx - x, yy - y); br = 1 + .03 * np.sin(u * 5); m0 = np.exp(-(g / (330 * br)) ** 2)[..., None] * float(ss((u - .15) / .5)); glow = (np.exp(-(g / 24) ** 2) * .9 + np.exp(-g / 80) * .40)[..., None] * float(ss((u - .1) / .3)); m, ed, gl = wave(LP, u - L); m = np.maximum(m, m0); o = (a * .82 * (1 - m) + p * m) * (1 + .6 * ed * C(1, .86, .66)) + (np.maximum(glow, gl)) * C(1, .86, .62); tx = [("last", .55, L - .05, 0)]
    o = np.where(o > .86, .86 + .14 * (1 - np.exp(-(o - .86) / .22)), np.maximum(o, 0)) * 255; o = o * VIG
    for n_, x, y, _ in tx:
        v = on(x, y)
        if n_ != "won" and v: o *= 1 - (.26 * v * np.exp(-((yy - 310) / 210) ** 2))[..., None]
        o = put(o, T2[n_], v, rise(x))
    if k == "last":
        x = 5 * BT + .35; o *= 1 - (.55 * ss((yy - 1330) / 300) * ss((u - x) / .6))[..., None]; o *= 1 - (.22 * ss((u - x) / .3) * np.exp(-((yy - 520) / 260) ** 2))[..., None]; o = put(o, T["e1"], float(ss((u - x) / .14)), 9 * (1 - float(ss((u - x) / .5)))); o = put(o, T["e2"], float(ss((u - x - BT) / .25))); o = put(o, LOGO, float(ss((u - x - BT) / .3))); o = put(o, T["e3"], float(ss((u - x - 2 * BT) / .25))); o *= 1 - float(ss((t - END + .45) / .42))
    o = o + GR[i % 6] * .8; o *= float(ss((t + .2) / .3)); cv2.imwrite(f"{DST}/{i:04d}.jpg", np.clip(o, 0, 255).astype(np.uint8), [1, 95])
if __name__ == "__main__":
    if len(sys.argv) > 4 and sys.argv[3] == "mix": exec(open(R + "ops/heist_turn_mix.py").read()); mix(sys.argv[4]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [i for i in range(NF) if not os.path.exists(f"{DST}/{i:04d}.jpg")]
    with Pool(int(os.environ.get("NP", 4)), start) as p: list(p.imap_unordered(one, fr, chunksize=1 if len(sys.argv) > 3 else 6))
