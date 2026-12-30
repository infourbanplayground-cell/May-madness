#!/usr/bin/env python3
"""EP.09, last night: GO OUT WITH A BANG. Eight nights' champions fly past, one a beat; the music stops dead: one door left; the vault is blown open and tonight's groups are inside, a pair a beat.
python3 ops/heist-bang.py <work> <state.json> <boxes 3D dir> <bang dir: f/ = heist-bang3d.py, p/1..8.jpg = the nights' champion paintings, m/ = their cut-outs> <out.mp4> [n,n]      DEMO=<date>
Music: "Clenched Teeth", Kevin MacLeod (incompetech.com), CC BY 4.0: THE CREDIT GOES IN THE CAPTION."""
import os, sys, math, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK_, ST_, B3_, BG, OUT = sys.argv[1:6]; ONLY_ = [int(v) for v in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
sys.argv = ["x", WK_, ST_, B3_, "groups", OUT]; exec(compile(open(R + "ops/heist-boxes.py").read().split("def one(i):")[0].replace("os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", "R[:-1]"), "boxes", "exec")); from heist_bang_cut import *
MU, M0, BT = "Clenched_Teeth", 27.40, .4974; T1 = .33; QUIET = 32.55 - M0; BANG = 34.90 - M0; INS = BANG + NB / FPS; G0 = INS - .10; SP2 = PERIOD / (4 * BT); GB = PERIOD * len(SETS) / SP2; CARD = G0 + GB + .45; END = CARD + 3.1; N = int(END * FPS); FD = f"{B3_}/f-bang"
s5v = lambda v: s5(v); NGT = [("HASSAN & AAMIR", 1), ("OMER & QUSAI", 2), ("MAHDI & HUSAM", 3), ("HASSAN & MOHAMMED", 4), ("ALMUNTASER & SAID", 5), ("KHALIL & MAHDI", 6), ("HASSAN & AHMED", 7), ("AAMIR & NABEEL", 8)]
ARR = [T1 - .40 + k * 1.17 * BT for k in range(8)]; DUR = .40; LEN = 2.9; RATE = .55; pos = lambda t: RATE * t + sum(LEN * s5((t - a + DUR) / DUR) for a in ARR[1:]); VY = 980
_start = start
def start():
    global NP, W8, WQ, WO, NOI, FEA
    _start(); NP = []; yy, xx = np.mgrid[0:H, 0:W].astype(f32); FEA = np.clip((1.02 - np.sqrt(((xx - 540) / 560) ** 2 + ((yy - VY) / 980) ** 2)) / .42, 0, 1) ** 1.3
    for n in range(1, 9):
        a = cv2.imread(f"{BG}/p/{n}.jpg").astype(f32) / 255; m = cv2.imread(f"{BG}/m/{n}.png", -1)[..., 3].astype(f32) / 255; y0 = 440; hole = cv2.dilate((cv2.resize(m, (180, 240), interpolation=cv2.INTER_AREA) > .05).astype(np.uint8), np.ones((7, 7), np.uint8)); sm = (cv2.resize(a, (180, 240), interpolation=cv2.INTER_AREA).clip(0, 1) * 255).astype(np.uint8); f = cv2.GaussianBlur(cv2.inpaint(sm, hole, 4, cv2.INPAINT_TELEA).astype(f32) / 255, (0, 0), 1.6); hm = np.clip(cv2.GaussianBlur(cv2.resize(hole.astype(f32), (1080, 1440)), (0, 0), 8) * 1.2, 0, 1)[..., None]; b = a * (1 - hm) + cv2.resize(f, (1080, 1440), interpolation=cv2.INTER_CUBIC) * hm * .6
        def full(v, bd): return cv2.copyMakeBorder(v, y0, H - 1440 - y0, 0, 0, bd)
        sky = cv2.GaussianBlur(full(b, cv2.BORDER_REFLECT), (0, 0), 34); q = np.clip((yy - y0 + 6) / 46, 0, 1)[..., None]; fl, fb = (full(v, cv2.BORDER_REFLECT) * q + sky * (1 - q) for v in (a, b));      # above the painting: its own sky, out of focus
        fade = np.clip((H - 60 - yy) / 330, 0, 1)[..., None]; e = np.clip((y0 + 1440 - yy) / 160, 0, 1); m = full(m, cv2.BORDER_CONSTANT); m = m * e; NP.append((fl * m[..., None], m, fb * fade, fl * fade))
    W8 = [words([(f"NIGHT {k}", "c", 230, 285, GOLD), (nm, "c", 104, 445, CREAM)]) for nm, k in NGT]; WQ = words([("ONE DOOR LEFT.", "c", 190, 300, CREAM)]); WO = words([("TONIGHT", "c", 260, 330, GOLD)])
    rows_start(); global LOGOS, E2; L = cv2.imread(R + "brand/heist/heist-logo.png", -1).astype(f32) / 255; L = cv2.resize(L, (330, int(330 * L.shape[0] / L.shape[1])), interpolation=cv2.INTER_AREA); c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32); h = L.shape[0]; c[100:100 + h, 375:705], a[100:100 + h, 375:705] = L[..., :3] * L[..., 3:], L[..., 3]; LOGOS = (c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 16), 0, 1)); E2 = words([("LIVE NOW. DOUBLE POINTS.", "c", 84, 1600, GOLD), ("URBAN PLAYGROUND, AL HAIL NORTH", "w", 34, 1672, CREAM)])
    r = np.random.default_rng(4); NOI = [cv2.GaussianBlur(np.tile(r.normal(0, 1, (512, 512)).astype(f32), (3, 3)), (0, 0), s)[512:1024, 512:1024] for s in (22, 11, 5.5, 2.8)]; NOI = [v / v.std() for v in NOI]
def flight(t):
    P = pos(t); o = np.zeros((H, W, 3), f32); ST = [pos(ARR[0]) - .0] + [pos(a) - .03 for a in ARR[1:]]; live = [j for j in range(8) if -2.95 < P - ST[j] < 2.8]; L = lambda v, s, dx, bd: cv2.warpAffine(v, f32([[s, 0, 540 * (1 - s) + dx], [0, s, VY * (1 - s)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=bd)
    X = sum((1 if j % 2 else -1) * 420 * ss((P - ST[j] - .30) / .55) * (1 - ss((P - ST[j] - 1.0) / 1.2)) for j in live if j < 7)
    for j in live:
        c = P - ST[j]; fg, m, bg, a0 = NP[j]; g = ss((c - .02) / .13); sb = 3 / (3 - c); f = .40 + .68 * ss((c + 2.0) / 1.9); im = a0 if g <= 0 else bg if g >= 1 else a0 * (1 - g) + bg * g; k = 1 - ss((c + .75) / .5) if j else 0; a = 1 if k <= 0 else (1 - k * (1 - L(FEA, sb, X / (3 - c), cv2.BORDER_CONSTANT)))[..., None]; a = a * ss((c + 2.95) / .5) if j else a; o = o * (1 - a) + L(im, sb, X / (3 - c), cv2.BORDER_REFLECT) * f * a
    for j in reversed(live):
        c = P - ST[j]
        if 0 < c < .9: s = 1 / (1 - c); fg, m, *_ = NP[j]; k = ss((c - .02) / .03) * (1 - ss((c - .62) / .26)); dx = X / (1 - c); o = o * (1 - k * L(m, s, dx, cv2.BORDER_CONSTANT))[..., None] + L(fg, s, dx, cv2.BORDER_CONSTANT) * 1.08 * k
    return o
def fire(u, amp=1.):
    """a burning cloud rolling out of the hole; warm, no white flash"""
    h, w = 480, 270; yy, xx = np.mgrid[0:h, 0:w].astype(f32); dx, dy = xx - w / 2, yy - h * .47; r = np.hypot(dx, dy) / 100; th = np.arctan2(dy, dx); z = 1 / (.35 + 1.5 * u); v = 0
    for k, n in enumerate(NOI): q = z * (1 + .15 * k); mx = (dx * q * 1.6 + 60 * u * (k + 1) + 37 * k) % 511; my = (dy * q * 1.6 + 95 * u * (k + 1) + 91 * k) % 511; v = v + cv2.remap(n, mx.astype(f32), my.astype(f32), cv2.INTER_LINEAR) * (.62, .36, .13, .05)[k]
    R0 = .75 + 3.4 * (1 - math.exp(-u * 4.2)); d = np.clip(1.15 * (1 - (r / R0) ** 1.6) + .55 * v, 0, 1.6); heat = d * math.exp(-u * 2.3) * amp; c = np.dstack([np.clip(heat * 1.5 - .95, 0, 1) * .75, np.clip(heat * 1.25 - .28, 0, 1) * .86, np.clip(heat * 1.7, 0, 1.1)]); sm = np.clip(d, 0, 1) * math.exp(-max(0, u - .3) * 2.6) * min(1, u / .12)
    return cv2.resize(c.astype(f32), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1.2), cv2.resize(sm.astype(f32), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None]
def sparks(o, u):
    r = np.random.default_rng(8); im = np.zeros((H // 2, W // 2, 3), f32)
    for _ in range(260):
        a = r.uniform(0, 6.283); v = r.uniform(250, 1500); s0 = r.uniform(20, 170); g = r.uniform(.4, 1.3); q0, q1 = max(0, u - .035), u; life = math.exp(-u * r.uniform(1.5, 4))
        if life < .06: continue
        P = lambda q: (270 + math.cos(a) * (s0 + v * (1 - math.exp(-q * 2.6)) / 2.6), 450 + math.sin(a) * (s0 + v * (1 - math.exp(-q * 2.6)) / 2.6) + 330 * g * q * q); p, z = P(q0), P(q1); cv2.line(im, tuple(int(k * 8) for k in p), tuple(int(k * 8) for k in z), (.25 * life, .62 * life, 1. * life), 1 if v < 900 else 2, cv2.LINE_AA, 3)
    b = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); return o + b * 1.1 + cv2.GaussianBlur(b, (0, 0), 7) * 1.2
def door(f): q = cv2.imread(f"{BG}/f2/{min(NB - 1, f):04d}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; q = np.clip(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); o = np.clip(q[..., :3] + (q[..., :3] - cv2.GaussianBlur(q[..., :3], (0, 0), 1.6)) * .45, 0, 1); lum = np.clip((o.min(2, keepdims=True) - .42) / .5, 0, 1); return o * (1 - lum * f32((.70, .42, .14))), q[..., 3:]      # what the blast lights is hot, never white
Z = lambda a, z, bd=cv2.BORDER_REFLECT: cv2.warpAffine(a, f32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=bd)
# ---- THE GROUPS (owner, 30 Dec: "doesn't show the difference between the groups ... different rows and then you show all"): one row of four boxes a group, each group its own colour, then the camera pulls back to all sixteen
CW, CH, RH = 540, 292, 584; COL = [f32(c[::-1]) / 255 for c in ((255, 196, 70), (255, 58, 128), (72, 190, 255), (172, 118, 255))]; PX, PY, PWW, PHH = 65, 40, 410, 283
def rows_start():
    global SPR, STEEL, PLT, NMT, STR, ALL_
    SPR = []
    for f in range(42, 63):      # one door, filmed from the front
        q = cv2.imread(f"{DIR}/{f:04d}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; c = next(c for c in MAP["frames"][f]["cells"] if c["g"] == 0 and c["i"] == 2); k = f32([[q.shape[1] / W, 0, 0], [0, q.shape[0] / H, 0], [0, 0, 1]]); M = cv2.getPerspectiveTransform(f32(c["pic"]) * [q.shape[1] / W, q.shape[0] / H], f32([[PX, PY], [PX + PWW, PY], [PX + PWW, PY + PHH], [PX, PY + PHH]])) if 0 else cv2.getPerspectiveTransform(f32([[x * q.shape[1] / W, y * q.shape[0] / H] for x, y in c["pic"]]), f32([[PX, PY], [PX + PWW, PY], [PX + PWW, PY + PHH], [PX, PY + PHH]])); SPR.append(cv2.warpPerspective(q, M, (CW, CH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).clip(0, 1))
        if f == 62: PLT = cv2.warpPerspective(q[..., :3], cv2.getPerspectiveTransform(f32([[x * q.shape[1] / W, y * q.shape[0] / H] for x, y in c["plate"]]), f32([[0, 0], [470, 0], [470, 150], [0, 150]])), (470, 150)).clip(0, 1)
    r = np.random.default_rng(2); n = cv2.GaussianBlur(cv2.resize(r.normal(0, 1, (160, 135)).astype(f32), (CW, RH), interpolation=cv2.INTER_CUBIC), (0, 0), 2.5); n = n / n.std(); STEEL = (f32((.125, .092, .080)) * (1 + .16 * n)[..., None]).clip(0, 1)
    for x in (9, CW - 9):
        for y in range(24, RH, 86): cv2.circle(STEEL, (x, y), 5, (.05, .035, .03), -1, cv2.LINE_AA); cv2.circle(STEEL, (x - 1, y - 1), 3, (.40, .33, .30), -1, cv2.LINE_AA)
    NMT = {}
    for st in SETS:
        for t in st:
            im = Image.new("L", (470, 150)); dr = ImageDraw.Draw(im); L_ = [short(p) for p in pids(t)]; ft = min((fit(v, "c", 62, 412)[0] for v in L_), key=lambda v: v.size); h = ft.getbbox("H")
            for k, v in enumerate(L_): b = ft.getbbox(v); dr.text(((470 - b[0] - b[2]) / 2, (42 if k == 0 else 107) - (h[1] + h[3]) / 2), v, font=ft, fill=255)
            NMT[t] = np.asarray(im, f32)[..., None] / 255
    STR = [tile(f"GROUP {g}", 620, 92, 92, pad=20) for g in G]
RI = lambda k, i: i if k % 2 == 0 else 3 - i      # the camera goes along one row and back along the next
OPN = lambda k, i: max(.02, (4 * k + RI(k, i) - .55) * BT)
def cam(x):
    """x seconds since the first row: centre and scale of the view over the wall"""
    b = x / BT; k = min(3, int(b / 4)); u = b - 4 * k; a, z = (CW * .77, CW * 3.23) if k % 2 == 0 else (CW * 3.23, CW * .77); cy = lambda r: r * RH + RH * .5; q = float(np.clip((u - .45) / 2.95, 0, 1)); q = .55 * q + .45 * ss(q); X, Y = a + (z - a) * q, cy(k)
    if k < 3: Y += RH * s5((u - 3.45) / .8) if u > 3.45 else 0
    if k > 0 and u < .25: Y = cy(k) - RH * (1 - s5((u + .55) / .8))
    e = s5((x - 16.1 * BT) / (2.3 * BT)); s = 1.32; return X + (CW * 2 - X) * e, Y + (RH * 2 - 50 - Y) * e, math.exp(math.log(s) + (math.log(.478) - math.log(s)) * e), e
def board(x):
    """the wall itself: 4 x 4, plus a dark closed row above and two below"""
    cx, cy, sc, e = cam(x); o = np.zeros((RH * 8, CW * 4, 3), f32); b = x / BT
    y0, y1 = (cy + v / sc for v in (-(H / 2 + 60), H / 2 + 60))
    for r in range(-2, 6):
        Y = (r + 2) * RH
        if (r + 1) * RH < y0 or r * RH > y1: continue
        on = 0 <= r < 4; act = 0 if not on else max(e, ss((b - 4 * r + .45) / .5) * (1 - ss((b - 4 * r - 3.6) / .5) * .62)); lit = .36 + .64 * act; c = COL[r] if on else f32((.1, .1, .1))
        for i in range(4):
            X = i * CW; cell = STEEL.copy(); t = SETS[r][i] if on else None; p = float(np.clip((x - OPN(r, i)) / (.86 * BT), 0, 1)) if on else 0; f = int(round(p * 20)); q = SPR[f]; al = q[..., 3:]; box = cv2.resize(PIC[t], (PWW, PHH), interpolation=cv2.INTER_AREA) if on else np.zeros((PHH, PWW, 3), f32); bg = np.zeros((CH, CW, 3), f32); hh = CH - PY; bg[PY:, PX:PX + PWW] = box[:hh] * (.3 + .75 * p); cell[102:102 + CH] = np.clip(q[..., :3] * 1.05 + bg * (1 - al), 0, 1)
            v = ss((p - .45) / .4); pl = PLT * (.22 + .78 * v); lum = pl.mean(2, keepdims=True); pl = pl * (1 - v) + np.clip((c * .42 + .60) * (.74 + .5 * lum), 0, 1) * v if on else pl
            if on: pl = pl * (1 - NMT[t] * v * .96) + f32(INK[::-1]) / 255 * NMT[t] * v * .96
            cell[402:552, 35:505] = np.clip(pl, 0, 1)
            if on: g_ = np.exp(-(((np.arange(RH) - 150) / 330) ** 2))[:, None, None].astype(f32); cell = cell + c * .11 * act * g_
            o[Y:Y + RH, X:X + CW] = cell * lit
        if on:      # the group's own enamel strip, its name always where the camera is
            st = np.ones((92, CW * 4, 3), f32) * c; sh = (.80 + .30 * np.linspace(1, 0, 92))[:, None, None].astype(f32); st = st * sh; st[:4] *= 1.25; st[-5:] *= .55; w = STR[r].shape[1]; xx = int(np.clip(cx, w / 2, CW * 4 - w / 2) - w / 2); a = STR[r][..., None]; st[:, xx:xx + w] = st[:, xx:xx + w] * (1 - a * .96) + f32(INK[::-1]) / 255 * a * .96; o[Y + 4:Y + 96] = np.clip(st, 0, 1) * (.26 + .74 * act)
    M = f32([[sc, 0, 540 - cx * sc], [0, sc, 960 - (cy + 2 * RH) * sc]]); v = cv2.warpAffine(o, M, (W, H), flags=cv2.INTER_AREA if sc > .99 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) if sc > .75 else cv2.warpAffine(cv2.GaussianBlur(o, (0, 0), .55 / sc - .45), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    br = np.clip(v - .80, 0, 1); return v + cv2.GaussianBlur(br, (0, 0), 14) * .5
def rows(x):
    n = 1; a, b_ = cam(max(0, x - .5 / FPS)), cam(x + .5 / FPS); d = math.hypot((a[0] - b_[0]) * b_[2], (a[1] - b_[1]) * b_[2]); n = int(np.clip(d / 7, 1, 6)); return sum(board(max(0, x + (q - (n - 1) / 2) / n * .55 / FPS)) for q in range(n)) / n
def one(i):
    t = i / FPS; nr = lambda d, p, k=7: (p * math.exp(-d * k) * math.sin(d * 58), p * math.exp(-d * k) * math.cos(d * 47)); sh = (0., 0.)
    if t < QUIET:
        d = abs(pos(t + .5 / FPS) - pos(t - .5 / FPS)); n = 1 if d < .03 else int(np.clip(d * 120, 5, 19)); o = sum(flight(t + (q - (n - 1) / 2) / n * .6 / FPS) for q in range(n)) / n; j = max([k for k in range(8) if t >= ARR[k] - .06] or [0]); nx = ARR[j + 1] if j < 7 else QUIET; o = put(o, W8[j], ss((t - ARR[j] + .06) / .10) * (1 - ss((t - nx + .20) / .10)) if j else 1 - ss((t - nx + .20) / .10)); o = o * (1 - ss((t - QUIET + .16) / .16))
    elif t < BANG:      # silence: the last door, a slow push, light gathering behind it
        u = t - QUIET; D = BANG - QUIET; s, a = door(0); g = ss((u - .7) / (D - .7)) ** 1.6; o = s * (.62 * ss(u / .35) - .18 * g); q = 1.0 + .05 * u / D; yy, xx = np.mgrid[0:H, 0:W].astype(f32); r = np.hypot(xx - 560, yy - 895); rim = np.exp(-((r - 372) / 13) ** 2) * (.7 + .3 * np.sin(np.arctan2(yy - 895, xx - 560) * 9 + 1)); o = o + (rim * g)[..., None] * f32((.16, .52, 1.)) * 1.3 + (cv2.GaussianBlur(rim, (0, 0), 26) * g)[..., None] * f32((.10, .38, .95)) * 1.6; o = Z(o, q); sh = (2.4 * g * math.sin(u * 71), 2.4 * g * math.cos(u * 63)); o = put(o, WQ, ss((u - .30) / .12) * (1 - ss((u - D + .22) / .12)))
    elif t < INS:
        w = t - BANG; k = int(round(w * FPS)); u = slow(w); s, a = door(k); z = depth(cam_at(u)[1]); b = Z(rows(0) * (.25 + .75 * ss((u - .4) / .7)), 1 - (1 - z) * .55); c, m = fire(u); b = b * (1 - .75 * m) + c; o = s + b * (1 - a); c2, m2 = fire(u * .9, .85 * (1 - ss((u - .15) / .5))); o = o * (1 - .30 * m2 * (1 - ss((u - .2) / .5))) + c2 * .62 * (1 - ss((u - .10) / .55)); o = sparks(o, u); sh = nr(w, 30, 3.2); o = put(o, WO, ss((w - .95) / .10) * (1 - ss((w - 1.72) / .12)))
    else: x = t - G0; o = rows(x); hit = (x % BT); sh = nr(hit, 2.2, 14) if x < 16 * BT else sh
    if BANG < t < BANG + 2.6 and t >= INS: o = sparks(o, slow(t - BANG))
    if sh != (0., 0.): o = cv2.warpAffine(o, f32([[1.03, 0, -16.2 + sh[0]], [0, 1.03, -28.8 + sh[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    elif t >= INS: o = Z(o, 1.03)
    e = ss((t - CARD - .75) / .3); o = put(o, LOGOS, e); o = put(o, E2, ss((t - CARD - .95) / .25)); o = o * (1 - ss((t - END + .35) / .3)); o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{FD}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mixb():
    SR = 48000; run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-ss", str(M0), "-i", f"{WK_}/../mus2/{MU}.mp3", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2)[:int(END * SR)].astype(float).copy(); t = np.arange(len(x)) / SR
    x *= np.where(t < BANG - .05, .70, 1.)[:, None]
    for f, at, g in ((os.environ.get("SFX", ""), BANG - .02, 1.7),):
        if f: y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", f, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2); a = int(at * SR); y = y[:len(x) - a]; x[a:a + len(y)] += y * g * np.abs(x[a:a + SR]).max() / np.abs(y).max()
    x *= (np.clip(t / .02, 0, 1) * (1 - np.clip((t - END + .9) / .85, 0, 1) ** 1.5))[:, None]; raw = f"{B3_}/bang.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0])
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{FD}/%04d.jpg", "-i", raw, "-af", f"volume={-14 - lu:.2f}dB,alimiter=limit=0.82:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "14M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{N / FPS:.3f}", OUT]); print(OUT, N, round(END, 2), "s")
if __name__ == "__main__":
    os.makedirs(FD, exist_ok=True); print("bang at", round(BANG, 2), "groups", round(G0, 2), "card", round(CARD, 2))
    if not ONLY_: [os.remove(f"{FD}/{f}") for f in os.listdir(FD)]
    with Pool(4, start) as p: list(p.imap_unordered(one, ONLY_ or range(N), chunksize=1 if ONLY_ else 5))
    if not ONLY_: mixb()
