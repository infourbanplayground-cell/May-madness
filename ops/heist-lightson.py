#!/usr/bin/env python3
"""EP.09, LIGHTS ON: the owner's own daytime clips of the club, graded into the painted dusk of the players' artwork, lamps switched on one by one, the five leaders standing in it.
python3 ops/heist-lightson.py <work> <out dir> [n,n] ; ... mix out.mp4
<work>: c.ttf w.ttf; ../lon/c<clip>/NNNN.jpg (the clips, 60 fps), H<clip>.npy (camera moves, ops/heist-lightson-track.py), cut/ (portraits cut out, ops/heist-cutouts.py); ../mus/695.mp3 (Mixkit, licensed); ../v9/snd (CC0)
The points are typed in WHO: check them against the table before every build. Aamir is a minor: his artwork is only cut out and lit, never changed."""
import glob, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(1)
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; exec(open(R + "ops/heist_lightson_cut.py").read()); WK, DST = sys.argv[1:3]; LN = WK + "/../lon/"; W, H = 1080, 1920; CREAM, GOLD = (250, 242, 228), (255, 204, 98); f32 = np.float32; NF = int(END * FPS)
src = open(R + "ops/heist-glass-finish.py").read(); exec(src[src.index("ss = lambda x"):src.index("def start()")])
C = lambda r, g, b: f32((b, g, r)); G = lambda a, s: cv2.GaussianBlur(a.astype(f32), (0, 0), s); yy, xx = np.mgrid[0:H, 0:W].astype(f32)
WHO = {3: ("HAMED", 149, "p_mptqpbkf_ixqzu", 1.13, 566, 0), 4: ("QUSAI", 153, "p_mvpa1bm9_klp6c", 1.10, 500, 0), 5: ("ALMUNTASER", 161, "p_mptqpbkf_q9xn7", 1.13, 520, 0), 6: ("HASSAN", 187, "has", 1.20, 520, 60), 7: ("AAMIR", 189, "aam", 1.16, 555, 40)}
# lamps where the reference frame has them (clip: frame, horizon, lamps)
REF = {"6771": (20, 990, []), "6763": (150, 1215, []), "6767": (10, 860, [(75, 682), (350, 775), (600, 752), (715, 822), (925, 845)]), "6768": (60, 760, [(815, 170), (750, 465)]), "6765": (60, 1000, [(285, 660)]), "6772": (60, 300, [(340, 287), (915, 224)]), "6764": (60, 890, [(260, 662), (373, 762)]), "6769": (60, 860, [(85, 565), (355, 540)]), "p6783": (1, 860, [(74, 584), (978, 578)]), "6766": (120, 900, [(45, 705), (1000, 702)])}
NOSKY = {"6763": [(640, 1222), (1400, 1165), (1400, 2100), (-300, 2100), (-300, 1235)], "6766": [(-300, 838), (1400, 832), (1400, 2100), (-300, 2100)], "p6783": [(-300, 930), (1400, 930), (1400, 2100), (-300, 2100)], "6769": [(-300, 960), (1400, 960), (1400, 2100), (-300, 2100)], "6767": [(-300, 1000), (1400, 1000), (1400, 2100), (-300, 2100)], "6772": [(-900, -900), (2000, -900), (2000, 2900), (-900, 2900)]}
def ramp(g, st): o = np.zeros(g.shape + (3,), f32); [o.__setitem__((..., i), np.interp(g, [s[0] for s in st], [s[1][i] for s in st])) for i in range(3)]; return o
def skyplate(seed, w=2300, h=1500):
    """violet to magenta to orange, long brushed streaks of cloud"""
    y = np.mgrid[0:h, 0:w][0].astype(f32) / h; r = np.random.default_rng(seed); o = ramp(y, [(0, C(.10, .055, .28)), (.35, C(.27, .10, .46)), (.62, C(.62, .16, .50)), (.82, C(.93, .32, .36)), (1, C(1., .57, .25))]); n = np.zeros((h, w), f32)
    for s, a in ((220, 1.), (90, .7), (34, .45), (12, .22)): q = cv2.GaussianBlur(r.normal(0, 1, (h // 4, w // 4)).astype(f32), (0, 0), sigmaX=s * .715, sigmaY=max(.6, s * .07)); n += a * cv2.resize(q / q.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    n = cv2.warpAffine(n, cv2.getRotationMatrix2D((w / 2, h / 2), 13, 1.35), (w, h), borderMode=cv2.BORDER_REFLECT); n /= n.std(); lit = (ss((n - .25) / .55) * .75)[..., None]; ed = (ss((n - .75) / .5) * .35)[..., None]; cl = ramp(y, [(0, C(.32, .12, .50)), (.35, C(.64, .17, .57)), (.62, C(.98, .36, .45)), (.85, C(1., .62, .36)), (1, C(1., .76, .42))]); o = o * (1 - lit) + cl * lit; return o * (1 - ed) + np.minimum(1, cl * 1.18) * ed
def skymask(a, X, hz):
    b, r = a[..., 0], a[..., 2]; s = ((b - r > .17) & (b > .42) & (a[..., 1] > .18)); s &= X < .5; n, l, st, _ = cv2.connectedComponentsWithStats(s.astype(np.uint8), connectivity=4); k = np.zeros(n, bool); k[1:] = ((st[1:, 1] < 60) & (st[1:, 4] > 20000)) | ((st[1:, 1] + st[1:, 3] < hz * .93) & (st[1:, 4] > 500)); base = k[l]; big = cv2.dilate(base.astype(np.uint8), np.ones((5, 5))) > 0
    return np.maximum(base, np.clip((b - r - .08) / .14, 0, 1) * big * (X < .5)).astype(f32)[..., None]
def paint(a):
    s = cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    for q in (.10, .08): s = cv2.bilateralFilter(s, 7, q, 5)
    return np.clip(cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC) + (a - G(a, 2.2)) * .75, 0, 1)
def grade(p, on):
    L = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY)[..., None]; s = np.clip(L + (p - L) * 1.15, 0, 2); on = np.asarray(on, f32); on = on[..., None] if on.ndim == 2 else on
    return (s ** 1.45 * C(.52, .34, .66) * .52 + C(.040, .016, .075)) * (1 - on) + (s ** 1.14 * C(1.04, .82, .95) + C(.03, .01, .05) + L * C(.08, .02, 0)) * on
def lamp(o, x, y, k, z=1.):
    """the lamp itself, its halo, and the light it throws in the air"""
    if k <= .01: return o
    d = np.hypot((xx - x) / 1.3, yy - y) / z; c = np.exp(-(d / 13) ** 2) * 2.6 + np.exp(-d / 30) * .75 + np.exp(-d / 130) * .20; c += np.exp(-np.abs(yy - y) / (2.4 * z)) * np.exp(-np.abs(xx - x) / (170 * z)) * .55; dy = np.clip(yy - y, 1, None); c += np.exp(-((xx - x) / (18 + dy * .42)) ** 2 * 2) * np.exp(-dy / (520 * z)) * (yy > y) * .10
    return o + (c * k)[..., None] * C(1., .90, .82)
def flick(t, t0): u = t - t0; return 0. if u < 0 else float(np.interp(u, (0, .07, .13, .22, 9), (.30, .62, .55, 1.12, 1.12)) - .12 * ss((u - .22) / .6))      # a lamp warming up: one soft step, never a strobe
def cutout(n):
    a = cv2.imread(f"{LN}cut/{n}.png", -1).astype(f32) / 255
    if n == "has": a[:512, 815:, 3] = 0
    if n == "aam":      # the model lost his leg and the crates he sits on: put them back, as painted
        a[:330, 880:, 3] = 0; a[..., 3] = np.ascontiguousarray(a[..., 3]); q = a[..., 3].copy(); cv2.fillPoly(q, [np.int32([(865, 600), (1000, 582), (1036, 612), (1030, 680), (1012, 800), (1004, 940), (965, 965), (1080, 962), (1080, 1350), (60, 1350), (92, 1250), (92, 1043), (300, 1043), (330, 1060), (640, 1040), (800, 1020), (850, 840)])], 1); a[..., 3] = q
    al = np.clip((a[..., 3] - .45) / .4, 0, 1); al = np.minimum(G(al, .8), cv2.erode(al, np.ones((3, 3)))); return np.dstack([a[..., :3] * al[..., None], al])
def stand(o, K, k, cx, dy, on, side, z):
    """a player in the light of his lamp: dark first, then lit, with an edge of light from the lamp's side"""
    h, w = K.shape[:2]; k = k * z; M = f32([[k, 0, cx - k * w / 2], [0, k, H + 26 + dy - k * h]]); q = cv2.warpAffine(K, M, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); q = np.clip(q, 0, 1); al = q[..., 3]; rim = np.clip(al - cv2.warpAffine(al, f32([[1, 0, -side * 7], [0, 1, 7]]), (W, H)), 0, 1); on1 = min(on, 1.); q3 = q[..., :3] * (C(.17, .10, .24) * (1 - on1) + C(1.05, .98, .98) * on); sh = np.clip(G(al, 26) * .55, 0, .5) * (1 - al); o = o * (1 - sh)[..., None]
    return o * (1 - al)[..., None] + q3 + (G(rim, 1.2) * al)[..., None] * (C(1., .82, .60) * .75 * on + C(.75, .25, .55) * .30 * (1 - on1))
def start():
    global T, GR, VIG, LOGO, SKY, HM, KU
    n = lambda s, z, y, c=CREAM, f="c", tr=0: (s, f, z, y, c, tr); T = {"0": words([n("ONE NIGHT LEFT.", 150, 420)]), "1": words([n("FIVE NAMES.", 160, 420)]), "2": words([n("LIGHTS ON.", 190, 420)]), "8": words([n("TWO POINTS APART.", 150, 400)]), "n8": words([n("189", 1, 1, CREAM)])}
    for k, (nm, p, *_) in WHO.items(): T[str(k)] = words([n(nm, 210, 1395), n(f"{p} POINTS", 92, 1530, GOLD)], 940)
    t = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(t)
    for x, p, nm in ((292, 187, "HASSAN"), (800, 189, "AAMIR")): g.text((x, 1430), str(p), CREAM, ImageFont.truetype(f"{WK}/c.ttf", 230), anchor="mm"); g.text((x, 1570), nm, GOLD, ImageFont.truetype(f"{WK}/c.ttf", 74), anchor="mm")
    a = np.asarray(t).astype(f32); al = a[..., 3] / 255; sh = np.clip(cv2.GaussianBlur(al, (0, 0), 18) * 1.5, 0, .82); T["n8"] = np.dstack([a[..., 2::-1] * al[..., None], al + sh * (1 - al)])
    T["e1"] = words([n("THE BIG SCORE", 168, 500)], 940); T["e2"] = words([n("LAST NIGHT  ·  DOUBLE POINTS", 46, 617, f="w", tr=.05), n("WED 30 DEC  ·  5:30 PM", 46, 684, GOLD, "w", .05)]); T["e3"] = words([n("URBAN PLAYGROUND, AL HAIL NORTH", 36, 1560, f="w", tr=.06)])
    lo = Image.open(R + "brand/heist/heist-logo.png").convert("RGBA"); lo = lo.resize((360, int(360 * lo.height / lo.width)), Image.LANCZOS); c = Image.new("RGBA", (W, H)); c.paste(lo, ((W - 360) // 2, 150)); a = np.asarray(c).astype(f32); al = a[..., 3:] / 255; LOGO = np.dstack([a[..., 2::-1] * al, al])
    VIG = (1 - .50 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2))[..., None]; GR = [np.random.default_rng(j).normal(0, 2.4, (H, W, 1)).astype(f32) for j in range(6)]; SKY = [skyplate(s) for s in (3, 11, 8)]; HM = {os.path.basename(p)[1:-4]: np.load(p) for p in glob.glob(LN + "H*.npy")}; KU = {n: cutout(n) for n in [v[2] for v in WHO.values()] + ["p_mptqpbkf_p7qv5", "p_mqf8rb1i_seau4"]}
def one(i):
    t = i / FPS; s = next(k for k in range(len(SHOTS) - 1, -1, -1) if t >= B(SHOTS[k][3]) - 1e-6); c, f0, st, b0, b1 = SHOTS[s]; u = t - B(b0); D = B(b1) - B(b0); rf, hz, LP = REF[c]
    if c[0] == "p": a = cv2.resize(cv2.imread(R + "brand/club-3d/ref/" + c + ".jpg"), (W, H), interpolation=cv2.INTER_CUBIC); z = 1.02 + .055 * u / D; M = np.array([[z, 0, 525 * (1 - z)], [0, z, 990 * (1 - z)], [0, 0, 1]]); a = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    else:
        n = len(HM[c]); k = min(n, f0 + round(u * FPS) * st); a = cv2.imread(f"{LN}c{c}/{k:04d}.jpg"); M = HM[c][k - 1] @ np.linalg.inv(HM[c][rf - 1])
        if st > 1 and k < n: a = cv2.addWeighted(a, .5, cv2.imread(f"{LN}c{c}/{k + 1:04d}.jpg"), .5, 0)
    a = a.astype(f32) / 255; P = lambda x, y: (lambda q: (q[0] / q[2], q[1] / q[2]))(M @ (x, y, 1.)); X = np.zeros((H, W), f32)
    if c in NOSKY: cv2.fillPoly(X, [np.int32([P(*q) for q in NOSKY[c]])], 1)
    m = skymask(a, X, hz); sk = SKY[s % 3]; ph = max(hz, 760) * 1.30; Q = np.array([[2000 / 2300, 0, -460 - 14 * t], [0, ph / 1500, hz + 50 - ph], [0, 0, 1]]); sky = cv2.warpPerspective(sk, M @ Q, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    p = paint(a); lt = [0.]
    if s == 0: o = grade(p, .75 * (1 - ss((u - 2.6) / 1.8))); so = .95 - .25 * ss((u - 2.6) / 1.8)
    elif s == 1: o = grade(p, .05); so = .62
    elif s == 2: lt = [flick(u, .0 + .5 * BT * j) for j in range(5)]; o = grade(p, min(1., .30 + .16 * sum(lt[:5]))); so = .85
    elif s == 8: v = flick(u, 0) * (1 - ss((u - D + .16) / .05)); lt = [v, v]; o = grade(p, min(1, .92 * v)); so = .60 + .25 * min(v, 1)
    elif s == 9: lt = [flick(u, 2 * BT), flick(u, 3 * BT)]; o = grade(p, min(1, .50 * sum(lt))); so = .55 + .15 * sum(min(v, 1) for v in lt)
    else: v = flick(u, BT); lt = [v] * max(1, len(LP)); o = grade(p, min(1, .95 * v)); so = .55 + .32 * min(v, 1)
    o = o * (1 - m) + sky * so * m
    if s == 0: w = ss((u - .75) * 1500 / 420 - (yy - 200) / 700)[..., None]; o = a * (1 - w) + o * w      # the day drains out of the picture from the sky down
    if s == 1:
        v = flick(u, 2 * BT)
        if v:
            q = np.zeros((H, W), f32); cv2.fillPoly(q, [np.int32([P(*e) for e in ((655, 1225), (745, 1225), (1035, 1250), (1035, 1345), (740, 1345), (740, 1400), (655, 1400))])], 1); g = G(np.clip((a.min(2) - .42) / .2, 0, 1) * q, .8) * v; o = o + g[..., None] * C(1., .93, .80) * 1.1 + G(g, 14)[..., None] * C(1., .6, .35) * .9 + G(g, 70)[..., None] * C(1., .45, .35) * 1.1; dr = np.zeros((H, W), f32); cv2.fillPoly(dr, [np.int32([P(*e) for e in ((775, 1365), (955, 1365), (1000, 1690), (735, 1690))])], 1); dr = G(dr, 5) * v; o = o + (p * C(1.15, .72, .40) * 1.1 + C(.13, .07, .02)) * dr[..., None] + p * (G(dr, 90) * .9)[..., None] * C(1., .55, .35)
    for (x, y), v in zip(LP, lt): x, y = P(x, y); o = lamp(o, x, y, v, 1.0 if s != 2 else .62)
    if s in WHO: nm, pt, cu, k, cx, dy = WHO[s]; o = stand(o, KU[cu], k, cx + (14 if s % 2 else -14) * (u / D - .5) * 2, dy, lt[0], 1 if (LP and P(*LP[0])[0] > 540) else -1, 1 + .045 * u / D)
    if s == 8: z = 1 + .05 * u / D; o = stand(o, KU["p_mptqpbkf_p7qv5"], .84, 262 - 6 * u, -30, lt[0], -1, z); o = stand(o, KU["p_mqf8rb1i_seau4"], .80, 815 + 6 * u, -30, lt[0], 1, z)
    o = o * 255; q = cv2.resize(o, (270, 480), interpolation=cv2.INTER_AREA); hi = np.clip(q - 185, 0, 120); o = o + cv2.resize(sum(cv2.GaussianBlur(hi, (0, 0), e) * k for e, k in ((1.6, .16), (7, .16), (24, .14))), (W, H)); o = o * VIG
    on = lambda x, y: ss((u - x) / .16) * (1 - ss((u - y + .02) / .12)); rise = lambda x: 9 * (1 - ss((u - x) / .5))
    if s in WHO or s == 8: o *= 1 - (.72 * ss((yy - 1180) / 330) * (.35 + .65 * min(lt[0], 1)))[..., None]
    if s == 0: v = on(2.5, D); o *= 1 - (.25 * v * np.exp(-((yy - 420) / 200) ** 2))[..., None]; o = put(o, T["0"], v, rise(2.5))
    elif s == 1: o = put(o, T["1"], on(.35, D), rise(.35))
    elif s == 2: o = put(o, T["2"], on(.04, D), rise(.04))
    elif s in WHO: o = put(o, T[str(s)], on(BT + .04, D + .2), rise(BT + .04))
    elif s == 8: v = on(.05, D - .1); o = put(o, T["8"], v, rise(.05)); o = put(o, T["n8"], v, rise(.05))
    elif s == 9: x = 4 * BT; o *= 1 - (.55 * ss((yy - 1330) / 300) * ss((u - x) / .6))[..., None]; o *= 1 - (.22 * ss((u - x) / .3) * np.exp(-((yy - 560) / 260) ** 2))[..., None]; o = put(o, LOGO, ss((u - x - BT) / .3)); o = put(o, T["e1"], ss((u - x) / .12), 9 * (1 - ss((u - x) / .5))); o = put(o, T["e2"], ss((u - x - BT) / .25)); o = put(o, T["e3"], ss((u - x - 2 * BT) / .25)); o *= 1 - ss((t - END + .45) / .42)
    o = np.where(o > 215, 215 + 40 * (1 - np.exp(-(o - 215) / 55)), o) + GR[i % 6]; o *= ss((t + .2) / .3); cv2.imwrite(f"{DST}/{i:04d}.jpg", np.clip(o, 0, 255).astype(np.uint8), [1, 95])
if __name__ == "__main__":
    if len(sys.argv) > 4 and sys.argv[3] == "mix": exec(open(R + "ops/heist_lightson_mix.py").read()); mix(sys.argv[4]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [i for i in range(NF) if not os.path.exists(f"{DST}/{i:04d}.jpg")]
    with Pool(int(os.environ.get("NP", 3)), start) as p: list(p.imap_unordered(one, fr, chunksize=1 if len(sys.argv) > 3 else 6))
