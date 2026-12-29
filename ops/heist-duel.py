#!/usr/bin/env python3
"""EP.09, LIGHTS ON, version 3, THE LAST LAMP: the same pictures as version 2, now a fight. One number climbs through every player, each sooner than the last; then the two at the top push the light back and forth and it stops dead in the middle; the power goes; one lamp comes back.
python3 ops/heist-duel.py <work> <out dir> [frame,frame] ; ... mix out.mp4        TONIGHT=0 = the wording for another day
Aamir (a minor) appears only as his existing artwork: it is moved, cropped and lit, never changed."""
import os, sys
_Q = os.path.dirname(os.path.abspath(__file__)); _m = __name__; __name__ = "lib2"; exec(open(_Q + "/heist-turn.py").read()); __name__ = _m
BT = 60 / 103.5; B = lambda b: b * BT; TN = os.environ.get("TONIGHT", "1") == "1"
CUT = [("hook", 0, 4), (0, 4, 9), (1, 9, 13), (2, 13, 17), (3, 17, 20), ("aamir", 20, 24), ("won", 24, 28), ("duel", 28, 42), ("dark", 42, 46), ("end", 46, 54)]; END = B(54); NF = int(END * FPS); ON = {0: 1.5, 1: 1, 2: 1, 3: .5, "aamir": .5}; PTS = {0: (0, 149), 1: (149, 153), 2: (153, 161), 3: (161, 187), "aamir": (187, 189)}
#        beat of the duel, where the light's front goes (small = Aamir has the screen, large = Hassan has it)
PUSH = [(0, 1290), (2, 620), (4, 1330), (6, 590), (7, 1290), (8, 640), (9, 1190), (10, 740), (11, 1070), (11.5, 960)]
start2 = start
def start():
    global DG, TX, NOI, DU, MO
    start2(); n = lambda s, z, y, c=CREAM, f="c", tr=0: (s, f, z, y, c, tr)
    from functools import lru_cache
    DG = lru_cache(40)(lambda v: words([n(str(v), 300, 300, GOLD)]))
    TX = {"h1": words([n("FIVE PLAYERS.", 165, 330)]), "h2": words([n("ONE LAMP STAYS ON.", 165, 490, GOLD)]), 0: words([n("HAMED", 130, 500)]), 1: words([n("QUSAI", 130, 500)]), 2: words([n("ALMUNTASER", 130, 500)]), 3: words([n("HASSAN", 130, 500)]), "aamir": words([n("AAMIR", 130, 500)]), "dH": words([n("HASSAN  187", 118, 960)]), "dA": words([n("AAMIR  189", 118, 960)]), "two": words([n("TWO POINTS.", 210, 960)]), "dark": words([n("ONE STAYS ON.", 190, 400)]), "ton": words([n("TONIGHT", 210, 500, GOLD)]) if TN else T["e1"], "e1": words([n("THE BIG SCORE", 120, 660)]) if TN else words([n(" ", 40, 660)]), "e2": words([n("LAST NIGHT  ·  DOUBLE POINTS", 46, 760, f="w", tr=.05), n("5:30 PM" if TN else "WED 30 DEC  ·  5:30 PM", 60, 836, GOLD, "w", .05)])}
    r = np.random.default_rng(2); NOI = [np.interp(np.arange(4000), np.arange(0, 4000 + k, k)[:4000 // k + 2], r.normal(0, 1, 4000 // k + 2)).astype(f32) for k in (180, 46, 13)]; MO = r.random((90, 5))
    DU = (A[3][1], stand(PL[1].copy(), KU["aam"], .98, 560, 0, 1., -1, 1.))
def punch(u, L, D):
    """in the dark it creeps; on the lamp it drops back and settles; at the end it rushes into the next"""
    z = 1.17 + .035 * min(u, L) / max(L, .01); z -= .165 * (1 - math.exp(-max(0, u - L) * 5.5)); z += .02 * max(0, u - L); x = max(0, (u - D + .20) / .20); return z * (1 + .30 * x ** 2.4), x
import math
def rush(o, x, cx, cy):
    if x <= .02: return o
    a = o.copy()
    for k in range(1, 6): a += cam(o, 1 + .035 * k * x, cx, cy)
    return a / 6 * (1 - .62 * x ** 1.5)
def motes(o, t, k):
    """dust in the lamplight"""
    if k <= .01: return o
    q = np.zeros((H // 2, W // 2), f32)
    for a, b, c, d, e in MO: x = (a * 640 + 14 * math.sin(t * (.5 + d) + 9 * b) + 26 * t * (d - .4)) % 640 - 50; y = (b * 1060 - (10 + 34 * c) * t) % 1060 - 50; cv2.circle(q, (int(x * 8), int(y * 8)), int((.7 + 1.9 * e ** 3) * 8), float(.25 + .6 * c), -1, cv2.LINE_AA, 3)
    return o + cv2.resize(G(q, 1.1), (W, H))[..., None] * C(1., .84, .62) * .55 * k
def front(bt):
    """where the light's edge is, at a beat of the duel: thrown, then caught"""
    y = 960.
    for b, to in PUSH:
        if bt >= b: y = y + (to - y) * (1 - math.exp(-(bt - b) * 6.0) * math.cos((bt - b) * 5.2))
    return y
def spr(o, w, dy, a):
    if a <= 0: return o
    return put(o, w, a, dy)
def duel(u):
    b = u / BT; s = front(b); sp = front(b - .06) - s; j = int(u * FPS); x = np.arange(W); r = lambda k, v: NOI[k][(x + int(v)) % 3900]; hot = min(1, abs(sp) / 60); e = s + .13 * (x - 540) + 9 * r(0, j * 23) + (4 + 9 * hot) * r(1, j * 61) + (2 + 5 * hot) * r(2, j * 131); d = yy - e[None]; sh = s / H
    def lay(p, z, fx, fy, tx, ty): return cv2.warpAffine(p, f32([[z, 0, tx - fx * z], [0, z, ty - fy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    kick = .05 * sum(math.exp(-(b - q) * 4.5) for q, _ in PUSH if b >= q); zh = 1.40 + .24 * sh + kick; za = 1.30 + .16 * (1 - sh) + kick; a_ = lay(DU[0], zh, 520, 925, 560, min(s * .50, s - 330)); b_ = lay(DU[1], za, 545, 890, 560, s + (H - s) * .44 + 60)
    xh, xa = .42 + .72 * float(ss((sh - .28) / .40)), .42 + .72 * float(ss((.72 - sh) / .40)); m = np.clip(d / 5 + .5, 0, 1)[..., None]; o = a_ * xh * (1 - m) + b_ * xa * m
    o += (np.exp(-(d / (5 + 5 * hot)) ** 2) * 1.5 + np.exp(-np.abs(d) / 30) * .55 + np.exp(-np.abs(d) / 150) * (.24 + .20 * hot))[..., None] * C(1, .84, .56); return o, s
def one(i):
    t = i / FPS; k, b0, b1 = next(c for c in reversed(CUT) if t >= B(c[1]) - 1e-6); u = t - B(b0); D = B(b1) - B(b0); on = lambda x, y: float(ss((u - x) / .13) * (1 - ss((u - y + .02) / .12))); rise = lambda x: 12 * (1 - float(ss((u - x) / .4))); tx = []; bl = 0
    fin = lambda o: np.where(o > .86, .86 + .14 * (1 - np.exp(-(o - .86) / .22)), np.maximum(o, 0)) * 255 * VIG
    if k in PTS:
        L = ON[k] * BT; z, x = punch(u, L, D); v = u - L; lit = float(ss(v / .5))
        if k == "aamir":
            m, ed, gl = wave([(74, 584), (978, 578)], v * 1.35); f = lambda q: cam(np.repeat(q, 3, 2) if q.shape[2] == 1 else q, z, 540, 900); mm = f(m)[..., :1]; o = f(PL[0]) * (1 - mm) + f(DU[1]) * mm; o = o * (1 + .7 * f(ed) * C(1, .86, .66)) + f(gl) * C(1, .86, .62); cx, cy = 540, 900
        else: r, p, _ = A[k]; cx, cy = MEN[k][4], (900, 1230, 1100, 900)[k]; m, ed, gl = wave(MEN[k][3], v * 1.35); o = cam((r * (1 - m) + p * m) * (1 + .7 * ed * C(1, .86, .66)) + gl * C(1, .86, .62), z, cx, cy)
        o = fin(rush(motes(o, t, lit), x, cx, cy)); p0, p1 = PTS[k]; w = 1 - (1 - min(1, max(0, v / (.95 if k == 0 else .5)))) ** 3; val = int(round(p0 + (p1 - p0) * w)); av = 1. if val else 0.; av = av * (.45 + .55 * float(ss(v / .12))) * (1 - .0 * x); o *= 1 - (.30 * lit * np.exp(-((yy - 370) / 240) ** 2))[..., None]
        if val: o = put(o, DG(val), av)
        o = put(o, TX[k], on(L + .12, D), rise(L + .12))
    elif k == "won": x = max(0, (u - D + .20) / .20); o = fin(rush(cam(WON, 1.12 - .09 * (1 - math.exp(-u * 4)) + .03 * u / D + .25 * x ** 2.4, 540, 640), x, 540, 700)); o *= (1 - .78 * ss((yy - 1180) / 260))[..., None]; o = put(o, T2["won"], on(.10, D), rise(.10))
    elif k == "duel":
        o, s = duel(u); b = u / BT; o = fin(motes(o, t, .6)); q = 1 - float(ss((b - 11.5) / .25)); o = put(o, TX["dH"], q, s - 960 - 120); o = put(o, TX["dA"], q, s - 960 + 130); z = float(ss((b - 11.6) / .3))
        if z: o *= 1 - (.45 * z * np.exp(-((yy - 960) / 190) ** 2))[..., None]; o = put(o, TX["two"], z)
        o *= 1 - float(ss((u - D + .10) / .08))
    else:
        a, p, LP = clip6766(u if k == "hook" else u + (0 if k == "dark" else B(4))); x, y = LP[0]; t0 = .12 if k == "hook" else .62 if k == "dark" else -9; g = np.hypot(xx - x, yy - y); m0 = np.exp(-(g / (330 * (1 + .03 * np.sin(t * 5)))) ** 2)[..., None] * float(ss((u - t0) / .5)); glow = (np.exp(-(g / 24) ** 2) * .9 + np.exp(-g / 80) * .40)[..., None] * float(ss((u - t0 + .05) / .3)); m, ed, gl = wave(LP, u * 1.2 if k == "end" else -1) if k == "end" else (0., 0., 0.); m = np.maximum(m, m0); o = (a * (.82 if k != "dark" else .82 * float(ss(u / 1.2)) + .0) * (1 - m) + p * m) * (1 + .6 * ed * C(1, .86, .66)) + np.maximum(glow, gl) * C(1, .86, .62)
        if k == "hook": e = max(0, (u - D + .20) / .20); o = rush(cam(o, 1 + .05 * u / D + .3 * e ** 2.4, x, y), e, x, y)
        o = fin(motes(o, t, .5 if k == "end" else .15))
        if k == "hook": o = put(o, TX["h1"], on(.10, D), rise(.10)); o = put(o, TX["h2"], on(2 * BT - .1, D), rise(2 * BT - .1))
        elif k == "dark": o = put(o, TX["dark"], on(.85, D), rise(.85))
        else: o *= 1 - (.55 * ss((yy - 1330) / 300))[..., None] * float(ss(u / .5)); o *= 1 - (.30 * float(ss((u - .3) / .3)) * np.exp(-((yy - 600) / 330) ** 2))[..., None]; o = put(o, TX["ton"], on(.20, 99), rise(.20)); o = put(o, TX["e1"], on(.20 + BT, 99)); o = put(o, LOGO, on(.20 + BT, 99)); o = put(o, TX["e2"], on(.2 + 2 * BT, 99)); o = put(o, T["e3"], on(.2 + 2 * BT, 99)); o *= 1 - float(ss((t - END + .45) / .42))
    o = o + GR[i % 6] * .8; o *= float(ss((t + .22) / .25)); cv2.imwrite(f"{DST}/{i:04d}.jpg", np.clip(o, 0, 255).astype(np.uint8), [1, 95])
if __name__ == "__main__":
    if len(sys.argv) > 4 and sys.argv[3] == "mix": exec(open(R + "ops/heist_duel_mix.py").read()); mix(sys.argv[4]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [i for i in range(NF) if not os.path.exists(f"{DST}/{i:04d}.jpg")]
    start(); print("tools ok", flush=True)       # fails here, not in every worker for ever
    import multiprocessing as mp
    with mp.get_context("fork").Pool(int(os.environ.get("NP", 4))) as p: list(p.imap_unordered(one, fr, chunksize=1 if len(sys.argv) > 3 else 6))
