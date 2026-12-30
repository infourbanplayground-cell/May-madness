#!/usr/bin/env python3
"""EP.09's quarter-finals in the same wall as The Bang's groups: each quarter-final fills the screen, a door bursts open on the beat and the pair LEANS OUT of its box at the camera (owner: "make it cooler"), each pair still in its GROUP's colour; then all four on the wall.
python3 ops/heist-qf-rows.py <work> <state.json> <boxes 3D dir> <out.mp4> [n,n = stills]     DEMO=<date>; SAMPLE=1 writes SAMPLE on it.   Music: "RetroFuture Clean", Kevin MacLeod, CC BY 4.0 (credit in the caption)"""
import os, sys, math
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK_, ST_, B3_, OUT = sys.argv[1:5]; ONLY_ = [int(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
sys.argv = ["x", WK_, ST_, B3_, "qf", OUT]; exec(compile(open(R + "ops/heist-boxes.py").read().split("FD = f\"{B3}")[0].replace("os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", "R[:-1]"), "boxes", "exec"))
from heist_chair_cut import s5
BT = PERIOD / 8; T0 = .66; ROW = 4 * BT; ALL = T0 + 4 * ROW; END = ALL + 4.1; N = int(END * FPS); FD = f"{B3}/f-qfrows"; CARD = ALL + .9
CW, CH, RH, PH_ = 540, 292, 500, 90; HX = {g: f32(c[::-1]) / 255 for g, c in dict(A=(255, 196, 70), B=(255, 58, 128), C=(72, 190, 255), D=(172, 118, 255)).items()}; PX, PY, PWW, PHH = 65, 40, 410, 283; COLS = [HX[TM[a]["group"]] for st in SETS for a in st]
_start = start
def start():
    global SPR, STEEL, PLT, NMT, STR, LOGOS, E2, VS, SMP
    _start(); SPR = []; P3 = f"{B3}/GROUP"; MP = json.load(open(f"{P3}/map.json"))["frames"]
    for f in range(42, 63):
        q = cv2.imread(f"{P3}/{f:04d}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; c = next(c for c in MP[f]["cells"] if c["g"] == 0 and c["i"] == 2); sc = lambda k: f32([[x * q.shape[1] / W, y * q.shape[0] / H] for x, y in c[k]]); SPR.append(cv2.warpPerspective(q, cv2.getPerspectiveTransform(sc("pic"), f32([[PX, PY], [PX + PWW, PY], [PX + PWW, PY + PHH], [PX, PY + PHH]])), (CW, CH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).clip(0, 1))
        if f == 62: PLT = cv2.warpPerspective(q[..., :3], cv2.getPerspectiveTransform(sc("plate"), f32([[0, 0], [490, 0], [490, PH_], [0, PH_]])), (490, PH_)).clip(0, 1)
    r = np.random.default_rng(2); n = cv2.GaussianBlur(cv2.resize(r.normal(0, 1, (125, 135)).astype(f32), (CW, RH), interpolation=cv2.INTER_CUBIC), (0, 0), 2.5); n = n / n.std(); STEEL = (f32((.125, .092, .080)) * (1 + .16 * n)[..., None]).clip(0, 1)
    NMT = {t: tile(label(t), 490, PH_, 60, pad=16)[..., None] for st in SETS for t in st}; STR = [tile(f"QUARTER-FINAL {k + 1}", 900, 92, 84, pad=20) for k in range(4)]; VS = tile("V", 96, 96, 62, pad=4)[..., None]
    global NMB; NMB = {t: tile(label(t), 980, 118, 92, pad=40)[..., None] for st in SETS for t in st}; sc_start()
    L = cv2.imread(R + "brand/heist/heist-logo.png", -1).astype(f32) / 255; L = cv2.resize(L, (330, int(330 * L.shape[0] / L.shape[1])), interpolation=cv2.INTER_AREA); c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32); h = L.shape[0]; c[100:100 + h, 375:705], a[100:100 + h, 375:705] = L[..., :3] * L[..., 3:], L[..., 3]; LOGOS = (c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 16), 0, 1)); E2 = words([("8 PAIRS. 4 GO THROUGH.", "c", 92, 1604, GOLD), ("LIVE NOW AT URBAN PLAYGROUND, AL HAIL NORTH", "w", 34, 1684, CREAM)]); SMP = words([("SAMPLE, NOT THE REAL DRAW", "w", 34, 1850, (255, 120, 120))])
def cam(x):
    b = max(0, x) / BT; k = min(3, int(b / 4)); u = b - 4 * k; Y = k * RH + RH * .5; s = 1.0 + .035 * ss(u / 4) * (1 - ss((u - 3.35) / .65))
    if k < 3 and u > 3.35: Y += RH * s5((u - 3.35) / .8)
    if k > 0 and u < .15: Y -= RH * (1 - s5((u + .65) / .8))
    e = s5((x - 4 * ROW + .1) / 1.0); return Y + (RH * 2 + 60 - Y) * e, math.exp(math.log(s) * (1 - e) + math.log(.60) * e), e
def board(x):
    cy, sc, e = cam(x); o = np.zeros((RH * 8, CW * 4, 3), f32); b = x / BT; y0, y1 = (cy + v / sc for v in (-(H / 2 + 60), H / 2 + 60))
    for r in range(-2, 6):
        Y = (r + 2) * RH; on = 0 <= r < 4
        if (r + 1) * RH < y0 or r * RH > y1: continue
        act = max(e, ss((b - 4 * r + .5) / .5) * (1 - ss((b - 4 * r - 3.6) / .5) * .62)) if on else 0; lit = .46 + .54 * act
        for i in range(4):
            j = i - 1; t = SETS[r][j] if on and j in (0, 1) else None; c = COLS[r * 2 + j] if t else None; cell = STEEL.copy(); p = float(np.clip((b - 4 * r - (.0, .95)[j]) / .85, 0, 1)) if t else 0; q = SPR[int(round(p * 20))]; al = q[..., 3:]; bg = np.zeros((CH, CW, 3), f32)
            if t: bg[PY:, PX:PX + PWW] = cv2.resize(PIC[t], (PWW, PHH), interpolation=cv2.INTER_AREA)[:CH - PY] * (.3 + .75 * p)
            cell[100:100 + CH] = np.clip(q[..., :3] * 1.05 + bg * (1 - al), 0, 1); v = ss((p - .4) / .4); lum = PLT.mean(2, keepdims=True); pl = PLT * .22
            if t: pl = pl * (1 - v) + np.clip((c * .5 + .52) * (.74 + .5 * lum), 0, 1) * v; pl = pl * (1 - NMT[t] * v * .96) + f32(INK[::-1]) / 255 * NMT[t] * v * .96; cell = cell + c * .13 * act * np.exp(-(((np.arange(RH) - 240) / 260) ** 2))[:, None, None].astype(f32)
            cell[396:396 + PH_, 25:515] = np.clip(pl, 0, 1); o[Y:Y + RH, i * CW:i * CW + CW] = cell * (lit if t else .50)
        if on:
            sh = (.80 + .30 * np.linspace(1, 0, 92))[:, None, None].astype(f32); st = np.ones((92, CW * 4, 3), f32) * f32((.80, .93, .97)) * sh; st[-5:] *= .55; w = STR[r].shape[1]; xx = CW * 2 - w // 2; a = STR[r][..., None]; st[:, xx:xx + w] = st[:, xx:xx + w] * (1 - a * .96) + f32(INK[::-1]) / 255 * a * .96; o[Y + 4:Y + 96] = np.clip(st, 0, 1) * (.34 + .66 * act)
            k = ss((b - 4 * r - 1.7) / .25)
            if k > 0: d = np.zeros((96, 96), f32); cv2.circle(d, (48, 48), 44, 1, -1, cv2.LINE_AA); d = d[..., None] * k; s_ = (slice(Y + 205, Y + 301), slice(CW * 2 - 48, CW * 2 + 48)); o[s_] = o[s_] * (1 - d) + (f32(GOLD[::-1]) / 255 * (1 - VS * .95) + f32(INK[::-1]) / 255 * VS * .95) * d * lit
    M = f32([[sc, 0, 540 - 2 * CW * sc], [0, sc, 960 - (cy + 2 * RH) * sc]]); v = cv2.warpAffine(cv2.GaussianBlur(o, (0, 0), .55 / sc - .42) if sc < .9 else o, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); br = np.clip(v - .80, 0, 1); return v + cv2.GaussianBlur(br, (0, 0), 14) * .5
# ---- one quarter-final, full screen: the wall, the pair a hand's width in front of it, the plate in front of them
BOX = (300, 1000); FO = 2300.
def sc_start():
    global BIG, WL, POP, PLB, STB, VB, TORCH
    BIG = [cv2.resize(q, (1080, 584), interpolation=cv2.INTER_CUBIC).clip(0, 1) for q in SPR]; BIG = [np.dstack([np.clip(q[..., :3] + (q[..., :3] - cv2.GaussianBlur(q[..., :3], (0, 0), 2)) * .5, 0, 1), q[..., 3]]) for q in BIG]; w = np.tile(cv2.resize(STEEL, (810, 750), interpolation=cv2.INTER_CUBIC), (4, 3, 1)); WL = w[:2400, :1720] * 1.25
    PLB = cv2.resize(PLT, (980, 118), interpolation=cv2.INTER_CUBIC); STB = [tile(f"QUARTER-FINAL {k + 1}", 1080, 122, 118, pad=60)[..., None] for k in range(4)]; VB = tile("V", 130, 130, 88, pad=4)[..., None]; POP = {}
    for st in SETS:
        for t in st:
            c, a = np.zeros((640, 1080, 3), f32), np.zeros((640, 1080), f32); Z = .70      # the opening is 130..950 wide; they are wider than it
            for i, x in list(zip(pids(t), (335, 745)))[::-1]:
                p, top, cx = person(i); M = f32([[Z, 0, x - cx * Z], [0, Z, 46 - top * Z]]); q = cv2.warpAffine(p[..., :3] * p[..., 3:], M, (1080, 640), flags=cv2.INTER_AREA); m = cv2.warpAffine(p[..., 3], M, (1080, 640), flags=cv2.INTER_AREA); n = np.arange(1080); m2 = np.clip(np.minimum(n - 6, 1074 - n) / 70, 0, 1)[None].astype(f32); q, m = q * m2[..., None], m * m2
                rim = np.clip(m - cv2.GaussianBlur(np.roll(m, 8, 0), (0, 0), 5), 0, 1)[..., None] * m[..., None]; sh = cv2.GaussianBlur(np.roll(m, 12, 1), (0, 0), 18)[..., None]; c = c * (1 - .45 * sh); c = q * 1.08 + rim * HX[TM[t]["group"]] * .8 + c * (1 - m[..., None]); a = np.maximum(a, m)
            POP[t] = np.dstack([c, a])
    yy, xx = np.mgrid[0:H, 0:W].astype(f32); TORCH = lambda x, y, r_: np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * r_ * r_)))[..., None]
def hom(yaw, pit, z, dx=0., dy=0., zm=1.):
    """a wall point (x, y) lifted z towards the camera -> the screen"""
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pit), math.sin(pit); out = []
    for X, Y in ((0, 0), (1080, 0), (1080, 1920), (0, 1920)): a, b = X - 540, Y - 960; x1, z1 = a * cy + z * sy, -a * sy + z * cy; y1, z2 = b * cp - z1 * sp, b * sp + z1 * cp; k = FO / (FO - z2) * zm; out.append((540 + dx + x1 * k, 960 + dy + y1 * k))
    return cv2.getPerspectiveTransform(f32([[0, 0], [1080, 0], [1080, 1920], [0, 1920]]), f32(out))
SH = lambda x, y: np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float); PW_ = lambda im, M, inter=cv2.INTER_LINEAR: cv2.warpPerspective(im, M, (W, H), flags=inter)
back = lambda u: 1 + 2.2 * (min(1, max(0, u)) - 1) ** 3 + 1.2 * (min(1, max(0, u)) - 1) ** 2      # out, a little too far, and back
HIT = (.62, 1.62)
def scene(r, u, dx=0.):
    """quarter-final r, u beats after it starts"""
    sg = 1 if r % 2 == 0 else -1; yaw = sg * (.40 * (1 - s5((u + .45) / 1.35)) - .10 * (1 if u > .9 else max(0, u / .9)) * ss((u - .3) / 3.2) - .03); pit = .05 * math.cos(u * .9 + r); zm = 1.0 + .055 * ss(u / 3.8); hh = lambda z, q=1.: hom(yaw, pit, z, dx, 0, zm); o = PW_(WL, hh(-60) @ SH(-320, -240))
    c2 = [HX[TM[t]["group"]] for t in SETS[r]]; ap = ss((u + .2) / .35); amb = .42 + .12 * ap
    o = o * amb
    for j, t in enumerate(SETS[r]):
        p = float(np.clip((u - HIT[j] + .42) / .52, 0, 1)); q = BIG[int(round(p * 20))]; y = BOX[j]; M = hh(0) @ SH(0, y); im = PW_(q, M); b = np.zeros((584, 1080, 3), f32); g = np.exp(-(((np.arange(1080) - 540) / 420) ** 2))[None, :, None].astype(f32) * np.linspace(1.1, .55, 584)[:, None, None].astype(f32); b[80:, 130:950] = (cv2.GaussianBlur(cv2.resize(PIC[t], (820, 566)), (0, 0), 40)[:504] * .45 + c2[j] * .62 * g[80:, 130:950]) * (.25 + .85 * p); bb = PW_(b, hh(-90) @ SH(0, y)); mk = PW_(np.ones((584, 1080), f32), M)[..., None]; lit = amb + (1.02 - amb) * ss((u - HIT[j] + .25) / .4)
        o = o * (1 - mk) + (im[..., :3] * 1.08 + bb * np.clip(mk - im[..., 3:], 0, 1)) * (lit if p > 0 else .62)
        v = ss((u - HIT[j] + .02) / .22); pl = PLB * .22; lum = PLB.mean(2, keepdims=True); L_ = NMB[t]; pl = pl * (1 - v) + np.clip((c2[j] * .55 + .48) * (.74 + .5 * lum), 0, 1) * v; pl = pl * (1 - L_ * v * .97) + f32(INK[::-1]) / 255 * L_ * v * .97; yp = y + 572
        k = back((u - HIT[j] + .16) / .62) if u > HIT[j] - .16 else 0
        if k > 0:      # they come out of the box
            z = 20 + 165 * k; a = ss((u - HIT[j] + .16) / .07); s_ = .86 + .14 * k; P = POP[t]; M2 = hh(z) @ SH(540, yp + 6) @ np.diag([s_, s_, 1]) @ SH(-540, -640 + 40 * (1 - k)); q = PW_(P, M2); sh = cv2.GaussianBlur(PW_(P[..., 3], hh(4) @ SH(540 + 34 * sg, yp + 26) @ np.diag([s_, s_, 1]) @ SH(-540, -640)), (0, 0), 20)[..., None]; lim = PW_(np.ones((yp + 4 + 400, 1500), f32), hh(z) @ SH(-210, -400))[..., None]; q = q * lim * a; o = o * (1 - .55 * sh * a * lim) + 0; o = q[..., :3] + o * (1 - q[..., 3:])
        zq = 30 + 175 * max(0, k); pm = PW_(np.ones((118, 980), f32), hh(zq) @ SH(50, yp))[..., None]; o = o * (1 - .5 * cv2.GaussianBlur(np.roll(pm[..., 0], 14, 0), (0, 0), 12)[..., None]); o = o * (1 - pm) + PW_(pl, hh(zq) @ SH(50, yp)) * (max(lit, .5) if p > 0 else .7)
        w = u - HIT[j]
        if -.05 < w < 1.5: o = spark(o, w * BT, y + 330, r * 2 + j, c2[j]); o = o + c2[j] * TORCH(540, y + 330, 420) * .42 * math.exp(-max(0, w) * 3.2) * ss((w + .05) / .06)
    kk = ss((u - .02) / .2) if r == 0 else 1; ms = hh(60) @ SH(0, 164); sm = PW_(np.ones((122, 1080), f32), ms)[..., None] * kk; st = f32((.80, .93, .97)) * (1 - STB[r] * .97) + f32(INK[::-1]) / 255 * STB[r] * .97; st = st * np.linspace(1.06, .82, 122)[:, None, None].astype(f32); o = o * (1 - .5 * cv2.GaussianBlur(sm[..., 0], (0, 0), 16)[..., None]) * (1 - sm) + PW_(st, ms) * (.45 + .55 * ap) * kk
    kv = back((u - HIT[1] - .25) / .4) if u > HIT[1] + .25 else 0
    if kv > 0: d = np.zeros((130, 130), f32); cv2.circle(d, (65, 65), 62, 1, -1, cv2.LINE_AA); M = hh(250) @ SH(540, 1072) @ np.diag([kv, kv, 1]) @ SH(-65, -65); d3 = f32(GOLD[::-1]) / 255 * (1 - VB) + f32(INK[::-1]) / 255 * VB; m = PW_(d, M)[..., None]; o = o * (1 - m) + PW_(d3, M) * m
    return o
def spark(o, u, cy_, seed, col):
    """what the lock throws out: hot metal, both ways, falling"""
    if u < 0: return o
    r = np.random.default_rng(20 + seed); im = np.zeros((H // 2, W // 2, 3), f32)
    for _ in range(110):
        a = r.uniform(-.6, .6) + (0 if r.random() < .5 else math.pi); v = r.uniform(300, 1500); x0 = r.uniform(300, 480); g = r.uniform(.6, 1.6); life = math.exp(-u * r.uniform(2.5, 6))
        if life < .06: continue
        P = lambda q: (x0 + math.cos(a) * v * (1 - math.exp(-q * 3)) / 3, cy_ / 2 - 40 + math.sin(a) * v * (1 - math.exp(-q * 3)) / 3 + 420 * g * q * q); p, z = P(max(0, u - .03)), P(u); cv2.line(im, tuple(int(k * 8) for k in p), tuple(int(k * 8) for k in z), (.30 * life, .66 * life, 1. * life), 1, cv2.LINE_AA, 3)
    b = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); return o + b * 1.2 + cv2.GaussianBlur(b, (0, 0), 6) * 1.3
def show(x):
    """x seconds: quarter-final by quarter-final, a whip between them, then the wall with all four"""
    b = x / BT; k = min(3, max(0, int(b / 4))); u = b - 4 * k; W_ = .42
    if b > 16 - .25:      # out of the last one, back to the wall
        e = s5((b - 15.75) / 1.1); bo = board(max(x, 4 * ROW - .1)); 
        if e > .995: return bo
        z = 1.55 - .55 * e; bo = cv2.warpAffine(bo, f32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE); q = 1 - .42 * e; a = scene(3, u); a = cv2.warpAffine(a, f32([[q, 0, 540 * (1 - q)], [0, q, 960 * (1 - q)]]), (W, H), borderMode=cv2.BORDER_REPLICATE); m = ss((e - .25) / .5); return a * (1 - m) + bo * m
    sg = 1 if k % 2 == 0 else -1
    if k < 3 and u > 4 - W_ : e = s5((u - 4 + W_) / (2 * W_)); return scene(k, u, -sg * 1180 * e) if e < .5 else scene(k + 1, u - 4, sg * 1180 * (1 - e))
    if k > 0 and u < W_: e = s5((u + W_) / (2 * W_)); return scene(k, u, -sg * 1180 * (1 - e))
    return scene(k, u)
def one(i):
    t = i / FPS; x = t - T0; b = x / BT; fr = b % 4; mv = 0 < b < 15.5 and (fr > 3.55 and b < 15 or fr < .45 and b > 1); n = 9 if mv else 3 if 15.7 < b < 16.6 else 1; o = sum(show(x + (q - (n - 1) / 2) / n * .6 / FPS) for q in range(n)) / n; h = b % 4
    if 0 <= b < 16:
        for at in HIT:
            u = (h - at + .05) * BT
            if 0 <= u < .5: k = 9 * math.exp(-u * 11); o = cv2.warpAffine(o, f32([[1.012, 0, -6 + k * math.sin(u * 60)], [0, 1.012, -11 + k * math.cos(u * 52)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    if x < 0: o = o * ss(t / .3) * .8
    o = put(o, TI, ss(t / .12) * (1 - ss((t - T0 + .14) / .14))); e = ss((t - CARD) / .3); o = put(o, LOGOS, e); o = put(o, E2, ss((t - CARD - .15) / .25))
    if os.environ.get("SAMPLE"): o = put(o, SMP, 1)
    o = o * (1 - ss((t - END + .35) / .3)); o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{FD}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
if __name__ == "__main__":
    os.makedirs(FD, exist_ok=True); print([[label(t) for t in s] for s in SETS])
    if not ONLY_: [os.remove(f"{FD}/{f}") for f in os.listdir(FD)]
    with Pool(4, start) as p: list(p.imap_unordered(one, ONLY_ or range(N), chunksize=1 if ONLY_ else 5))
    if not ONLY_ or os.environ.get("MIX"): mix()
