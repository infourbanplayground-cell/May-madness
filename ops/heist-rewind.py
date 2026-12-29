#!/usr/bin/env python3
"""EP.09, REWIND: a real smash stops in the air; the season's real rallies run backwards to the night the two leaders were partners and level at 30; then it plays forward, hit by hit, the lead changing hands, to the same ball. Tonight somebody finishes it.
python3 ops/heist-rewind.py <work> <out dir> [frame,frame] ; ... mix out.mp4
<work>/../rw/c = ops/heist-tape-cuts.py; <work>/../sw = paintings with depth maps (ops/heist-lastlamp-depth.py). Points: heist-standings.mjs "race". No name is ever put over a court clip: they do not say who is playing. Aamir (a minor) only as his existing artwork, moved and framed."""
import os, sys, math, json
_Q = os.path.dirname(os.path.abspath(__file__)); _m = __name__; __name__ = "lib2"; exec(open(_Q + "/heist-turn.py").read()); __name__ = _m
BT = 60 / 103.5; B = lambda b: b * BT; END = B(54); NF = int(END * FPS); SW, RC = WK + "/../sw/", WK + "/../rw/c/"; INFO = json.load(open(RC + "info.json"))
HERO = "2510579_2.40"; HF = 45.0      # the frame where the ball meets the racket
#   court: clip, first beat, last beat, beat of the hit, night
BACK = [("2531102_4.49", 4, 5.5, "28 DEC"), ("2509437_3.75", 5.5, 6.75, "23 DEC"), ("2499540_5.80", 6.75, 7.75, "21 DEC"), ("2475917_1.86", 7.75, 8.5, "16 DEC"), ("2467115_2.01", 8.5, 9.25, "14 DEC"), ("2441408_6.67", 9.25, 10, "9 DEC"), ("2433969_3.86", 10, 10.5, "7 DEC"), ("2409594_7.46", 10.5, 11, "2 DEC")]
PLAY = [("2409593_7.61", 17, 17.6, 17, "2 DEC"), ("2433969_2.19", 17.6, 18.6, 18, "7 DEC"), ("2433969_3.86", 18.6, 19.5, 19, "7 DEC"), ("2441768_7.39", 21.5, 22.5, 22, "9 DEC"), ("2441415_2.54", 22.5, 23.5, 23, "9 DEC"), ("2466351_8.57", 25.5, 26.5, 26, "14 DEC"), ("2467115_2.01", 26.5, 27.5, 27, "14 DEC"), ("2475917_1.86", 29, 29.6, 29, "16 DEC"), ("2475892_3.92", 29.6, 30.6, 30, "16 DEC"), ("2499540_5.80", 30.6, 31.5, 31, "21 DEC"), ("2509437_3.75", 33, 33.6, 33, "23 DEC"), ("2510579_5.32", 33.6, 34.5, 34, "23 DEC"), ("2530706_6.56", 36, 36.6, 36, "28 DEC"), ("2531102_4.49", 36.6, 37.5, 37, "28 DEC")]
#   painting: picture, beats, head in it, size, who leads, from, to, the other, his points
FACE = [("aamir", 19.5, 21.5, (560, 270), 1.62, "AAMIR LEADS", 48, 52, "HASSAN  48"), ("l1h", 23.5, 25.5, (580, 260), 1.62, "HASSAN LEADS", 59, 63, "AAMIR  59"), ("l4", 27.5, 29, (520, 300), 1.60, "HASSAN PULLS AWAY", 85, 96, "AAMIR  85"), ("e8f", 31.5, 33, (692, 452), 2.45, "AAMIR LEADS", 118, 124, "HASSAN  122"), ("l7", 34.5, 36, (620, 680), 1.48, "HASSAN LEADS", 135, 153, "AAMIR  135"), ("e8", 37.5, 39.3, (440, 460), 1.72, "AAMIR LEADS", 185, 189, "HASSAN  187")]
TRIO = [("almuntaser", 39.3, 39.9, (450, 1100), 1.95, "ALMUNTASER", 161), ("qusai", 39.9, 40.5, (457, 1240), 1.95, "QUSAI", 153), ("hamed", 40.5, 41.1, (468, 780), 1.62, "HAMED", 149)]
start2 = start
def start():
    global PIC, TX, DG, FL
    start2(); n = lambda s, z, y, c=CREAM, f="c", tr=0: (s, f, z, y, c, tr); from functools import lru_cache
    PIC = {k: (cv2.imread(f"{SW}{k}.jpg").astype(f32) / 255, cv2.GaussianBlur(np.load(f"{SW}{k}.npy").astype(f32).clip(0, 1), (0, 0), 6)) for k in ("duo", "aamir", "l1h", "l4", "e8f", "l7", "e8", "almuntaser", "qusai", "hamed")}
    DG = lru_cache(60)(lambda v: words([n(str(v), 360, 1330, GOLD)])); TX = {"D" + d: words([n(d, 200, 1480)]) for d in {b[3] for b in BACK} | {p[4] for p in PLAY}}
    TX |= {f[0]: words([n(f[5], 120, 1130), n(f[8], 74, 1530)]) for f in FACE} | {f[0] + "3": words([n(f[5], 120, 1130)]) for f in TRIO}
    TX |= {"two": words([n("TWO POINTS.", 190, 1330)]), "one": words([n("ONE NIGHT LEFT.", 150, 1500, GOLD)]), "rew": words([n("REWIND", 96, 300, GOLD, tr=.12)]), "won": words([n("THEY WON NIGHT ONE", 92, 1330), n("TOGETHER.", 190, 1460)]), "lev": words([n("30 – 30", 300, 1370, GOLD), n("LEVEL.", 130, 1560)]), "who": words([n("WHO FINISHES IT?", 170, 1400)]), "ton": words([n("TONIGHT", 230, 560, GOLD)]), "e1": words([n("THE BIG SCORE", 130, 735)]), "e2": words([n("LAST NIGHT  ·  DOUBLE POINTS", 48, 850, f="w", tr=.05), n("5:30 PM", 64, 935, GOLD, "w", .05)])}
FC = {}
def fr(c, x):
    """a frame of a clip at any time, the movement between two frames worked out, so slow motion stays smooth"""
    n = INFO[c]["n"]; x = min(n - 1.001, max(0, x)); j = int(x); u = x - j; R_ = lambda q: cv2.imread(f"{RC}{c}/{q:03d}.jpg"); a = R_(j)
    if u < .06: return a.astype(f32) / 255
    b = R_(j + 1)
    if u > .94: return b.astype(f32) / 255
    g = [cv2.cvtColor(cv2.resize(v, (360, 640), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for v in (a, b)]; D = cv2.DISOpticalFlow_create(1); f, h = D.calc(g[0], g[1], None), D.calc(g[1], g[0], None); up = lambda q: cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.5), (W, H)) * 3; w = lambda im, fl, k: cv2.remap(im, xx + fl[..., 0] * k, yy + fl[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(f32)
    return (w(a, up(f), -u) * (1 - u) + w(b, up(h), -(1 - u)) * u) / 255
def look(a, s=1.):
    """the court at night, as the players' paintings see it: flat brushed colour, hot light, violet shadow"""
    p = paint(np.clip(a, 0, 1).astype(f32)); L = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY)[..., None]; p = np.clip(L + (p - L) * 1.22, 0, 1.4); k = ss(L / .55); p = (p ** 1.30) * (C(.92, .70, 1.10) * (1 - k) + C(1.10, .98, .92) * k) * 1.10 + C(.030, .008, .060) * (1 - k); q = np.exp(-(((xx - 540) / 640) ** 2 + ((yy - 860) / 900) ** 2) ** 1.6)[..., None]; return p * (.34 + .74 * q)
def zoom(o, z, cx=540, cy=860, dx=0., dy=0.): return cv2.warpAffine(o, f32([[z, 0, cx * (1 - z) + dx], [0, z, cy * (1 - z) + dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def pic(k, hx, hy, z, sx, sy, ty=None):
    a, d = PIC[k]; ty = max(640, min(700, hy * z)) if ty is None else ty; ty = min(ty, hy * z) if hy * z < 860 else ty; tx = 540; iw = a.shape[1]; tx = min(hx * z, max(W - (iw - hx) * z, tx)); M = f32([[z, 0, tx - hx * z], [0, z, ty - hy * z]]); p = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); e = cv2.warpAffine(d, M, (W, H), borderMode=cv2.BORDER_REFLECT); return cv2.remap(p, xx + (e - .5) * sx, yy + (e - .5) * sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).clip(0, 1.2)
def one(i):
    t = i / FPS; b = t / BT; on = lambda x, y: float(ss((b - x) / .20) * (1 - ss((b - y + .02) / .16))); rise = lambda x: 12 * (1 - float(ss((b - x) / .7))); fin = lambda o: np.where(o > .84, .84 + .16 * (1 - np.exp(-(o - .84) / .28)), np.maximum(o, 0)) * 255 * VIG; low = lambda o, k, y0=1080: o * (1 - (k * ss((yy - y0) / 260)))[..., None]
    if b < 4 or 41.1 <= b < 54:
        h = 2.4 if b < 4 else 42.; g = (b - h) * BT        # the smash: real time, then slower and slower, then it hangs there
        if b >= 46: x = HF + (b - 46) * BT * 30 * 1.0; z = 1.32 - .30 * float(ss((b - 46) / .8)); s = 1 - .80 * float(ss((b - 46.5) / 1.2))
        else: x = HF + (g * 30 if g < -.35 else -10.5 * (max(0, -g) / .35) ** 1.9) + .25 * max(0, min(1, g / 2)); z = 1.04 + (.10 * float(ss((g + .4) / .5)) + .055 * max(0, g)) * 1.; s = 1.
        o = look(fr(HERO, x)); o = zoom(o, z, 560, 640); 
        if g > 0 and b < 46: d = np.exp(-(np.hypot(xx - 540, yy - 620) / 620) ** 2)[..., None]; k = float(ss(g / .5)); o = o * (1 - .62 * k * (1 - d))
        o = fin(o * s) if b < 46 else fin(o * s)
        if b < 4: o = low(o, .5, 1150); o = put(o, TX["two"], on(.35, 4), rise(.35)); o = put(o, TX["one"], on(2.0, 4), rise(2.0))
        elif b < 46: o = low(o, .5, 1200) if b > 42.6 else o; o = put(o, TX["who"], on(43.0, 45.9), rise(43.0)) if b > 42.9 else o
        else:
            if b > 47.2: a, p, LP = clip6766(min(3.2, (b - 47.2) * BT * .8) + B(4)); m = float(ss((b - 47.2) / .8)); o = o * (1 - m) + fin(p * .62) * m
            o = low(o, .45, 1250); o = put(o, TX["ton"], on(47, 99), rise(47)); o = put(o, LOGO, on(48, 99)); o = put(o, TX["e1"], on(48, 99)); o = put(o, TX["e2"], on(49, 99)); o = put(o, T["e3"], on(49, 99)); o *= 1 - float(ss((t - END + .45) / .42))
    elif b < 11:
        c, b0, b1, d = next(q for q in reversed(BACK) if b >= q[1]); u = (b - b0) / (b1 - b0); be = INFO[c]["be"] * 30; span = 30 * (b1 - b0) * BT * (1.5 + .16 * (b - 4)); x = be + 8 - span * (u - .45); o = sum(fr(c, x + k * .55) for k in (-1.5, -.5, .5, 1.5)) / 4      # backwards, and faster and faster
        o = look(o); r = np.random.default_rng(i); w = 26 + 5 * (b - 4); y0 = (1 - (b * .83) % 1) * 2300 - 190; band = np.exp(-((yy[:, 0] - y0) / 95) ** 2); sh = band * w * 2.2 + r.normal(0, 1.1, H).astype(f32); o = cv2.remap(o, xx + sh[:, None], yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); o = o + (band[:, None] * r.random((H, 1)).astype(f32) ** 6 * .5)[..., None] * C(.8, .8, 1)        # one soft band of tape noise rolling up
        o = low(fin(zoom(o, 1.05 + .03 * u)), .5, 1250); o = put(o, TX["D" + d], 1.); o = put(o, TX["rew"], .55 + .45 * math.cos((b - 4) * math.pi * 1) ** 2)
    elif b < 17: u = (b - 11) / 6; e = 1 - math.exp(-(b - 11) * 2.2); o = pic("duo", 522, 330, 1.52 - .16 * e + .05 * u, 70 * (u - .5), 10, 520); o = low(fin(o * (.55 + .45 * e)), .82, 1130); o = put(o, TX["won"], on(11.5, 14.4), rise(11.5)); o = put(o, TX["lev"], on(14.6, 17), rise(14.6))
    else:
        q = next((p for p in PLAY if p[1] <= b < p[2]), None)
        if q:
            c, b0, b1, hb, d = q; g = (b - hb) * BT; be = INFO[c]["be"] * 30; x = be + math.copysign(min(abs(g), .12) * 30 * .55 + max(0, abs(g) - .12) * 30 * 1.5, g); o = look(fr(c, x)); k = math.exp(-max(0, g) * 9) if g >= 0 else 0; o = zoom(o, 1.03 + .10 * (b - b0) / (b1 - b0) + .045 * k); o = low(fin(o * (1 + .16 * k)), .5, 1250); o = put(o, TX["D" + d], 1.)
        else:
            f = next((p for p in FACE if p[1] <= b < p[2]), None)
            if f:
                k, b0, b1, (hx, hy), z, _, p0, p1, _ = f; g = b - b0; e = math.exp(-g * 2.6); sd = 1 if FACE.index(f) % 2 else -1; o = pic(k, hx, hy, z * (1 + .16 * e + .02 * g), sd * (95 * e - 22 * g), 14 * e); o = low(fin(o * (1 + .25 * math.exp(-g * 6))), .86, 1010); w = min(1, g / .8) ** .8; o = put(o, DG(int(round(p0 + (p1 - p0) * w))), 1.); o = put(o, TX[k], on(b0 - .05, b1 + .3))
            else: k, b0, b1, (hx, hy), z, _, p1 = next(p for p in TRIO if p[1] <= b < p[2]); g = b - b0; e = math.exp(-g * 4); o = pic(k, hx, hy, z * (1 + .12 * e + .03 * g), 60 * e - 20 * g, 0, 700); o = low(fin(o), .86, 1010); o = put(o, DG(p1), 1.); o = put(o, TX[k + "3"], 1.)
    o = o + GR[i % 6] * .9; o *= float(ss((t + .3) / .3)); cv2.imwrite(f"{DST}/{i:04d}.jpg", np.clip(o, 0, 255).astype(np.uint8), [1, 95])
if __name__ == "__main__":
    if len(sys.argv) > 4 and sys.argv[3] == "mix": exec(open(R + "ops/heist_rewind_mix.py").read()); mix(sys.argv[4]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr_ = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [i for i in range(NF) if not os.path.exists(f"{DST}/{i:04d}.jpg")]
    start(); print("tools ok", flush=True)
    import multiprocessing as mp
    with mp.get_context("fork").Pool(int(os.environ.get("NP", 4))) as p: list(p.imap_unordered(one, fr_, chunksize=1 if len(sys.argv) > 3 else 6))
