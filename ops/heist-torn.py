#!/usr/bin/env python3
"""THE BIG SCORE (EP.09): TORN IN TWO. First and second in the table won night one together. Their champions picture fills the frame; the points run night by
night and it rips a little further on every beat; on the hit it tears in half: gold light, then REAL rallies off the court cameras (they open the film too). The three chasers slam in, then the last walk.
  python3 ops/heist-torn.py <work> frames [n,n,..] | mix out.mp4
<work>: foot/ (ops/heist-court-cuts.py), st.json (ops/heist-standings.mjs), c.ttf w.ttf, bs/ (ep01-champions, l5-*, qus, ham, walk .jpg; walk.png = its cut-out), ../mus/76.mp3 (Mixkit)"""
import json, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(1)
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK = sys.argv[1]; FPS = 30; W, H = 1080, 1920; OUT = f"{WK}/torn"; BT = .57971
b = lambda k: k * BT; PS, C0, RIP, FT, CH, END = b(8), b(12), b(20), b(24), b(28), b(36); DUR = b(46) + .1; N = int(DUR * FPS); T0 = 20.62 - RIP
D = json.load(open(f"{WK}/st.json")); TB = D["table"]; RC = {r["name"]: r["pts"] for r in D["race"]}; AA, HH = RC["Aamir Al Saadi"], RC["Hassan Salhi"]
assert D["remaining"] == ["2026-12-30"] and [r["name"] for r in TB[:5]] == ["Aamir Al Saadi", "Hassan Salhi", "AlMuntaser", "Qusai", "Hamed Amri"] and AA[-1] - HH[-1] == 2, "the table moved: rewrite the film"
SHOT = [(0, 2, 2441410, 17, "8", "NIGHTS"), (2, 2, 2409112, 18, "93", "PLAYERS"), (4, 2, 2441315, 14, "264", "MATCHES"), (6, 2.2, 2409089, 10, "1", "NIGHT LEFT"), (23.5, 2.5, 2434048, 3, "DOUBLE", "POINTS"), (26, 2.6, 2409592, 16, "THREE MORE", "ARE COMING"), (28.6, 4, 2409081, 6, " ", " ")]    # start beat, beats, clip, first frame, words: real play off the court cameras (ops/heist-court-cuts.py -> foot/)
CHASE = [("l5-p_mptqpbkf_q9xn7", "ALMUNTASER", TB[2]["pts"], 96), ("qus", "QUSAI", TB[3]["pts"], 40), ("ham", "HAMED", TB[4]["pts"], 62)]; f32 = np.float32
ss = lambda x: (lambda v: v * v * (3 - 2 * v))(np.clip(x, 0, 1)); eo = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 4
CREAM, GOLD, DARK = (250, 242, 228), (255, 204, 98), (44, 20, 14)
def text(s, f, z, col=CREAM, tr=0, maxw=960):
    while 1:
        q = ImageFont.truetype(f"{WK}/{f}.ttf", z); w = sum(q.getlength(c) + tr * z for c in s) - tr * z
        if w <= maxw: break
        z -= 2
    im = Image.new("RGBA", (int(w) + 80, int(z * 1.5)), tuple(col) + (0,)); g = ImageDraw.Draw(im); x = 40
    for c in s: g.text((x, z * .75), c, tuple(col) + (255,), q, anchor="lm"); x += q.getlength(c) + tr * z
    return np.asarray(im).astype(f32)
def jag(n, seed, amp):
    r = np.random.default_rng(seed); o = np.zeros(n, f32)
    for c, a in ((120, 1), (38, .55), (11, .34), (3, .16)): o += np.interp(np.arange(n), np.arange(0, n + c, c), r.uniform(-1, 1, len(np.arange(0, n + c, c)))).astype(f32) * a
    return o * amp
def fibre(h, w, seed): r = np.random.default_rng(seed); return np.clip(cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(f32), (0, 0), 1.6) * 34 + 232, 150, 255)
SC = 1.5                                                                                     # the torn picture is kept at 1.5x its own size
def start():
    global LFT, RGT, STR, FOOT, WALK, RAY, DU, TX, LOGO, YY, XX, NS
    a = cv2.resize(cv2.imread(f"{WK}/bs/ep01-champions.jpg"), None, fx=SC, fy=SC, interpolation=cv2.INTER_LANCZOS4); h, w = a.shape[:2]; a = cv2.addWeighted(a, 1.35, cv2.GaussianBlur(a, (0, 0), 1.5), -.35, 0).astype(f32)
    ky = [0, 200, 340, 470, 560, 640, 760, 900, 1030, 1150, 1300, 1440]; kx = [560, 520, 512, 530, 590, 660, 712, 728, 706, 690, 712, 730]
    y = np.arange(h); p = np.interp(y / SC, ky, kx) * SC; p = cv2.GaussianBlur(p.astype(f32)[:, None], (1, 81), 0)[:, 0] + jag(h, 3, 9 * SC); lip = np.abs(jag(h, 8, 8 * SC)) + 5 * SC; X = np.arange(w)[None, :].astype(f32); P = p[:, None]; Q = (p + lip)[:, None]
    fb = fibre(h, w, 2)[..., None] * f32([.90, .96, 1]); aL = np.clip(Q - X, 0, 1); wL = np.clip(X - P + .5, 0, 1); aR = np.clip(X - P + 2, 0, 1); e = np.clip((X - P) / (3 * SC), 0, 1)
    L = a * (1 - wL)[..., None] + fb * wL[..., None]; LFT = np.dstack([L, aL * 255]).astype(np.uint8); RGT = np.dstack([a * (.72 + .28 * e)[..., None], aR * 255]).astype(np.uint8)
    global PIC, ALB, YS; PIC, ALB, YS = a.astype(np.uint8), (np.clip(P - X + .5, 0, 1) * 255).astype(np.uint8), np.arange(h).astype(f32)
    STR = []
    for i, (f, n, pt, y0) in enumerate(CHASE):
        q = cv2.imread(f"{WK}/bs/{f}.jpg").astype(f32); hh = 700; q = q[y0:y0 + hh]; q = cv2.resize(q, (1200, int(hh * 1200 / 1080)), interpolation=cv2.INTER_CUBIC); h2, w2 = q.shape[:2]; Y = np.arange(h2)[:, None].astype(f32)
        t0, t1, b0, b1 = 34 + jag(w2, 20 + i, 10), 0, 0, 0; t1 = t0 + 6 + np.abs(jag(w2, 30 + i, 9)); b0 = h2 - 34 + jag(w2, 40 + i, 10); b1 = b0 - 6 - np.abs(jag(w2, 50 + i, 9)); al = np.clip(Y - t0, 0, 1) * np.clip(b0 - Y, 0, 1); wh = np.maximum(np.clip(t1 - Y, 0, 1), np.clip(Y - b1, 0, 1))
        g = ss((Y - h2 * (.52 if i < 2 else .24)) / (h2 * .4)) * .82 * (1 - .25 * np.arange(w2)[None] / w2); q = q * (1 - g)[..., None]; q = q * (1 - wh)[..., None] + (fibre(h2, w2, 60 + i)[..., None] * f32([.9, .96, 1])) * wh[..., None]; STR.append(np.dstack([np.clip(q, 0, 255), al * 255]).astype(np.uint8))
    m = cv2.imread(f"{WK}/bs/walk.png", -1)[..., 3].astype(f32) / 255; m = np.clip((m - .4) * 3, 0, 1); m[:, :215] = 0; m[:, 1330:] = 0; nc, lb, sta, _ = cv2.connectedComponentsWithStats((m > .3).astype(np.uint8)); keep = [k for k in range(1, nc) if sta[k, 4] > 6000]; m *= cv2.dilate(np.isin(lb, keep).astype(np.uint8), np.ones((5, 5))); WALK = cv2.resize(m[260:, 215:1330], None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
    YY, XX = np.mgrid[0:H, 0:W].astype(f32); r = np.random.default_rng(4); RAY = [np.interp(np.linspace(0, 1, 2048), np.linspace(0, 1, k + 1), np.r_[(v := r.random(k)), v[0]]).astype(f32) for k in (46, 90, 170)]
    DU = np.c_[r.random(150) * W, r.random(150) * H, r.uniform(20, 120, 150), r.uniform(1, 3.6, 150), r.random(150) * 6.3]; NS = [r.normal(0, 3, (H // 2, W // 2, 1)).astype(f32).repeat(2, 0).repeat(2, 1) for _ in range(8)]
    TX = dict(n1=text("NIGHT ONE", "w", 46, GOLD, .14), to=text("THEY WON IT TOGETHER", "c", 104), hn=text("HASSAN", "w", 50, CREAM, .06), an=text("AAMIR", "w", 50, CREAM, .06), two=text("2", "c", 430, DARK), pts=text("POINTS", "c", 92, DARK), apa=text("APART", "c", 92, DARK),
        big=text("THE BIG", "c", 300, maxw=900), sco=text("SCORE", "c", 330, maxw=900), wed=text("WED 30 DEC  ·  5:30 PM", "w", 62, GOLD, .04), dbl=text("LAST NIGHT  ·  DOUBLE POINTS", "w", 44, CREAM, .08), hail=text("AL HAIL NORTH", "w", 34, CREAM, .14))
    for j, q in enumerate(SHOT): TX[f"s{j}"] = text(q[4], "c", 470 if j < 4 else 250, maxw=940); TX[f"u{j}"] = text(q[5], "c", 150 if j < 4 else 250, GOLD if j < 4 else CREAM, maxw=940)
    for k in range(8): TX[f"h{k}"], TX[f"a{k}"], TX[f"k{k}"] = text(str(HH[k]), "c", 250), text(str(AA[k]), "c", 250), text(f"NIGHT {k + 1}", "w", 44, GOLD, .14)
    for i, (f, n, pt, _) in enumerate(CHASE): TX[f"c{i}"] = text(n, "c", 132); TX[f"g{i}"] = text(f"{AA[-1] - pt} BEHIND", "w", 46, GOLD, .08)
    lo = Image.open(R + "brand/heist/heist-logo.png").convert("RGBA"); LOGO = np.asarray(lo.resize((280, int(280 * lo.height / lo.width)), Image.LANCZOS)).astype(f32)
def lay(im, p, M, a=1., sh=0., bright=1.):
    q = cv2.warpAffine(p, M, (W, H), flags=cv2.INTER_AREA if abs(M[0, 0]) < .8 else cv2.INTER_LINEAR); al = q[..., 3:].astype(f32) / 255 * a
    if sh: im *= 1 - sh * cv2.GaussianBlur(cv2.warpAffine(al, f32([[1, 0, 0], [0, 1, 14]]), (W, H)), (0, 0), 20)[..., None]
    im *= 1 - al; im += q[..., :3].astype(f32) * al * bright
def put(im, p, cx, cy, a=1., s=1., glow=.6):
    if a <= .004: return
    h, w = p.shape[:2]; M = f32([[s, 0, cx - w * s / 2], [0, s, cy - h * s / 2]]); al = cv2.warpAffine(p[..., 3], M, (W, H)) / 255 * a; rgb = cv2.warpAffine(p[..., 2::-1] * (p[..., 3:] / 255), M, (W, H)) * a
    k = al if not glow else np.maximum(al, np.clip(cv2.GaussianBlur(al, (0, 0), 18) * 1.5, 0, glow * a)); im *= (1 - k)[..., None]; im += rgb
def light(t, cx, cy, pw, r0=520.):
    dx, dy = XX - cx, YY - cy; r = np.sqrt(dx * dx + dy * dy); an = np.arctan2(dy, dx) / 6.28318 + .5; ry = sum(v[((an + s * t) * 2048).astype(np.int32) % 2048] * k for v, s, k in zip(RAY, (.006, -.009, .013), (.5, .3, .2)))
    core = np.exp(-(r / (r0 * .5)) ** 2); hal = np.exp(-r / r0); v = pw * (core * 1.25 + hal * (.35 + 1.15 * ry)); return np.dstack([v * 70 + core * pw * 110, v * 165 + core * pw * 50, v * 262])
def motes(im, t, pw, up=1):
    d = np.zeros((H, W, 3), np.uint8)
    for x, y, v, r, p in DU: k = pw * (.3 + .7 * np.sin(t * 2 + p) ** 2); cv2.circle(d, (int((x + 24 * np.sin(t + p)) * 8), int(((y - up * v * t) % H) * 8)), int(r * 8), (70 * k, 165 * k, 255 * k), -1, cv2.LINE_AA, 3)
    im += cv2.GaussianBlur(d, (0, 0), 1.3).astype(f32)
def real(im, t):
    """Real rallies, graded to the painting's dusk."""
    for j, (b0, bn, cl, f0, w1, w2) in enumerate(SHOT):
        q = t - b(b0)
        if not 0 <= q < b(bn): continue
        g = q - (b(.5) if j == 4 else 0); x = f0 + q * 30; k = int(x + 1e-6); F = cv2.imread(f"{WK}/foot/{cl}/{min(k, len(os.listdir(f'{WK}/foot/{cl}')) - 1):03d}.jpg"); z = 1.04 + .05 * q; F = cv2.warpAffine(F, f32([[z, 0, 540 * (1 - z)], [0, z, 1500 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR)
        F = cv2.addWeighted(F, 1.45, cv2.GaussianBlur(F, (0, 0), 2), -.45, 0).astype(f32); lu = (F @ f32([.114, .587, .299])); c = np.clip((F[..., 0] - F[..., 2]) / 160, 0, 1)[..., None]                                 # c = how blue: the floor goes to violet dusk, skin and shirts stay as they are
        D_ = np.dstack([lu * 1.12, lu * .36, lu * .92]); F = F * (1 - .72 * c) + D_ * .72 * c; F = 255 * (np.clip(F / 255, 0, 1) ** 1.22) * 1.08; sun = np.exp(-(((XX - 900) / 700) ** 2 + ((YY - 150) / 620) ** 2)); F += sun[..., None] * f32([48, 84, 190]) * .95; F *= (1 - .62 * ss((900 - YY) / 700) * (.8 if j != 4 else 1))[..., None]
        a = ss(q / .28) if j == 4 else 1; im *= 1 - a; im += F * a; o = lambda d: ss((g - d) / .10); zz = lambda d: 1.22 - .22 * eo((g - d) / .30)
        if j < 4: put(im, TX[f"s{j}"], W / 2, 500, o(0), zz(0), .5); put(im, TX[f"u{j}"], W / 2, 790, o(b(.5)), zz(b(.5)), .5)
        else: put(im, TX[f"s{j}"], W / 2, 420, o(.05), zz(.05), .5); put(im, TX[f"u{j}"], W / 2, 640, o(b(.5)), zz(b(.5)), .5)
def torn(im, t):
    """The two halves. Before the rip they hinge at the end of the tear; after it they fall apart."""
    u = ss((t - PS) / (RIP - PS)); vw = 806 - 60 * u; s = W / vw / SC; cx, cy = (532 + 14 * u) * SC, (720 - 24 * u) * SC; n = np.clip((t - C0) / BT, -1, 7); k = int(np.floor(n)) + 1 if n >= 0 else 0; pr = (max(0, k - 1) + eo((n % 1) * 3.2) if k else 0) / 7 * .82
    g = t - RIP; pg = ss(g / .16); dx = 78 * eo(g / .55) + 12 * max(0, g) if g > 0 else 0; tip0 = (150 * min(1, pr * 9) + 1290 * pr) * SC; tip = tip0; tx = 700 * SC
    if t > b(23.5): dx += 900 * ss((t - b(23.5)) / .45) ** 1.3
    lead = 0 if k == 0 else np.sign(HH[k] - AA[k]) if k < 8 else -1; mixl = 1 if k == 0 else eo((n % 1) * 4) if g <= 0 else 1; pl = np.sign(HH[k - 1] - AA[k - 1]) if k else 0; ld = pl + (lead - pl) * mixl
    n0 = int(np.clip(tip, 0, len(YS))) if g <= 0 else len(YS); open_ = np.tan(np.radians(.4 + 2.9 * pr)) * np.maximum(0, tip0 - YS) * (pr > 0)      # above the tip the paper bends open; below it is still one picture
    for p, sg in ((RGT, 1), (LFT, -1)):
        q = p
        if n0 < len(YS): q = p.copy(); q[n0:, :, :3] = PIC[n0:]; q[n0:, :, 3] = 255 if sg == 1 else ALB[n0:]
        if pr > 0: mx = np.arange(q.shape[1], dtype=f32)[None] - sg * open_[:, None]; q = cv2.remap(q, mx.astype(f32), np.repeat(YS[:, None], q.shape[1], 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if False else cv2.BORDER_CONSTANT)
        an = np.radians(3.2) * eo(g / .7) * (g > 0) * sg; c, si = np.cos(an), np.sin(an); ty = 1300 * SC; A = np.array([[c, -si, tx - c * tx + si * ty], [si, c, ty - si * tx - c * ty], [0, 0, 1]]); V = np.array([[s, 0, W / 2 - cx * s + sg * dx], [0, s, H / 2 - cy * s + 26 * eo(g) * (g > 0)], [0, 0, 1]])
        dim = 1 - .46 * np.clip(ld * sg, 0, 1) * (g <= 0) - .10 * (g > 0); lay(im, q, f32((V @ A)[:2]), 1, .5 * (pr > 0), dim)
    return k
def one(i):
    t = i / FPS; im = np.zeros((H, W, 3), f32); g = t - RIP
    if t < PS or b(23.5) <= t < b(32.6): real(im, t)
    if PS <= t < b(24.6):
        pw = (.55 + .25 * np.sin(t * 5)) if g < 0 else 1.05 + 1.5 * np.exp(-g * 5); bk = 1 - ss((t - b(23.5)) / .3); im += light(t, 600, 620 if g < 0 else 700, pw) * bk; torn(im, t)
        if g > 0: im += light(t, 600, 700, (.06 + .9 * np.exp(-g * 6)) * bk); motes(im, t, min(1, g * 4) * bk)
        if g <= 0: im *= (1 - .88 * ss((YY - 1160) / 420))[..., None]
        else: im *= (1 - .8 * bk * ss((YY - 1200) / 380) * ss((np.abs(XX - 640) - 120) / 130))[..., None]
        if t < C0: o = ss((t - PS - .15) / .3) * (1 - ss((t - C0 + .2) / .2)); put(im, TX["n1"], W / 2, 1376, o); put(im, TX["to"], W / 2, 1480, ss((t - PS - .45) / .3) * (1 - ss((t - C0 + .2) / .2)))
        else:
            k = min(7, int((t - C0) / BT + 1e-6) + 1); f = (t - C0) / BT % 1 if g < 0 else 1; z = 1 + .10 * (1 - eo(f * 3)); o = 1 - ss((t - b(23.5)) / .2); x = 250 if g < 0 else 250 - 45 * eo(g / .5)
            wn, ls = 1., .62; hw = HH[k] >= AA[k]; put(im, TX[f"h{k}"], x, 1440, o * (wn if hw else ls), z if hw else 1); put(im, TX[f"a{k}"], W - x, 1440, o * (ls if hw else wn), 1 if hw else z); put(im, TX["hn"], x, 1590, o); put(im, TX["an"], W - x, 1590, o)
            if g < 0: put(im, TX[f"k{k}"], W / 2, 1290, 1)
            else: q = ss((g - .12) / .25) * o; put(im, TX["two"], 556, 560, q, 1.25 - .25 * eo((g - .1) / .4), 0); put(im, TX["pts"], 640, 800, ss((g - .3) / .25) * o, .92, 0); put(im, TX["apa"], 706, 890, ss((g - .42) / .25) * o, .92, 0)
    if t >= CH:
        e = t - END
        if e > -.1:
            sc = 1.0 - .03 * e / 6; im += light(t, W / 2, 1290, .95 + .9 * np.exp(-max(0, e) * 3.5), 560) * (1 - .55 * ss((900 - YY) / 500))[..., None]; fl = ss((YY - 1560) / 60); im *= (1 - .55 * fl)[..., None]
            ph = e / BT; m = cv2.warpAffine(WALK, f32([[.56 * sc, 0, W / 2 - WALK.shape[1] * .28 * sc], [0, .56 * sc, 1640 - WALK.shape[0] * .56 * sc + 3.5 * abs(np.sin(ph * 3.1416))]]), (W, H)); rim = np.clip(m - cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))), (0, 0), 2.2), 0, 1); im = im * (1 - m[..., None]) + m[..., None] * f32([16, 9, 14]) + rim[..., None] * f32([70, 170, 255]) * .8
            rf = cv2.warpAffine(m, f32([[1, 0, 0], [0, -.55, 1640 * 1.55]]), (W, H)); rf = cv2.GaussianBlur(rf, (9, 41), 0) * ss((YY - 1634) / 10); im *= (1 - .7 * rf)[..., None]; motes(im, t, 1)
            im *= (1 - .55 * ss((980 - YY) / 420))[..., None]; put(im, LOGO, W / 2, 262, ss((e - 1.5) / .5), 1, 0)
            for n_, y, d in (("big", 505, .45), ("sco", 752, .45 + BT / 2)): put(im, TX[n_], W / 2, y, ss((e - d) / .18), 1.18 - .18 * eo((e - d) / .35), .7)
            for n_, y, d in (("wed", 942, 1.75), ("dbl", 1024, 2.05), ("hail", 1720, 2.35)): put(im, TX[n_], W / 2, y, ss((e - d) / .4))
        for j in range(3):
            q = t - CH - j * 2 * BT
            if q < 0: continue
            sg = (-1, 1, -1)[j]; x = sg * 1300 * (1 - eo(q / .30)) + sg * 18 * np.exp(-q * 3); o = ss((t - END - j * .07) / .42); x -= sg * 1400 * o * o; y = 640 * j - 58; rot = np.radians((-1.1, .8, -.7)[j] - sg * 6 * o); z = 1.0 + .012 * q; c, si = np.cos(rot) * z, np.sin(rot) * z; h2, w2 = STR[j].shape[:2]
            if abs(x) < 1290: lay(im, STR[j], f32([[c, -si, W / 2 + x - c * w2 / 2 + si * h2 / 2], [si, c, y + h2 / 2 - si * w2 / 2 - c * h2 / 2 + 20]]), 1, .55)
            a = 1 - ss((t - END + .12) / .14); w3 = TX[f"c{j}"].shape[1]; w4 = TX[f"g{j}"].shape[1]; yb = (470, 1110, 1606)[j]; put(im, TX[f"c{j}"], 40 + w3 / 2, yb, ss((q - .22) / .25) * a); put(im, TX[f"g{j}"], 44 + w4 / 2, yb + 86, ss((q - .42) / .25) * a)
    fl = sum(np.exp(-(t - c) / .06) * k for c, k in [(RIP, .55), (END + .12, .4), (PS, .6)] + [(b(v), .16) for v in (0, 2, 4, 6, 26)] if t >= c); im += fl * f32([120, 190, 255]); im *= (1 - .22 * (((XX - W / 2) / W) ** 2 + ((YY - H / 2) / H) ** 2) * 2)[..., None]
    hit = sum(np.exp(-(t - c) * 9) * k for c, k in [(RIP, 13), (PS, 12)] + [(b(v), 7) for v in (0, 2, 4, 6, 24, 26)] + [(CH + j * 2 * BT + .12, 6) for j in range(3)] if t >= c)
    if hit > .4: im = cv2.warpAffine(im, f32([[1.012, 0, -6.5 + hit * .5 * np.sin(t * 61)], [0, 1.012, -11.5 + hit * np.sin(t * 47)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    im = im / (1 + np.maximum(0, im - 238) / 420) + NS[i % 8]; im *= ss((t + .06) / .12) * ss((DUR - t) / .45); cv2.imwrite(f"{OUT}/{i:04d}.jpg", np.clip(im, 0, 255).astype(np.uint8), [1, 95])
def mix(out):
    raw = f"{WK}/raw-torn.wav"; run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr
    run(["ffmpeg", "-y", "-ss", f"{T0:.3f}", "-t", f"{DUR:.3f}", "-i", f"{WK}/../mus/76.mp3", "-af", f"afade=in:d=0.2,afade=out:st={DUR - 1.8:.2f}:d=1.8", "-ar", "48000", "-ac", "2", raw]); lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0])
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{OUT}/%04d.jpg", "-i", raw, "-af", f"volume={-15 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-maxrate", "8M", "-bufsize", "14M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", out])
if __name__ == "__main__":
    if sys.argv[2] == "mix": mix(sys.argv[3]); sys.exit()
    os.makedirs(OUT, exist_ok=True); fr = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(N)
    with Pool(4, start) as p: list(p.imap_unordered(one, fr, chunksize=6 if len(sys.argv) <= 3 else 1))
