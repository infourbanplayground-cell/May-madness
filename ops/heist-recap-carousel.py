#!/usr/bin/env python3
"""The season as a swipe post of nine short VIDEOS (1080x1350): cards in the vault. One room runs behind slides 2 to 8 and medals hang across the slide edges, so a swipe is a camera move; what crosses an edge
NEVER MOVES or the seam breaks. Every card is face down on frame 0 (what people see while swiping) and flips on the beat. The last slide: the empty chair turns, the light dies, the champion is in it.
python3 ops/heist-recap-carousel.py <scratch> <state.json> <standings.json> <outdir> [all | 1,2,..] [frames: stills only]
<scratch>: rc/ (night pictures n1..n9.jpg, m-s.png m-b.png), md/f/0109.png (gold medal), g8/c.ttf w.ttf, mus3/m400.mp3 (Mixkit 400, the owner's pick). Figures come from the table."""
import json, math, os, subprocess, sys
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; ART = R + "brand/heist/nights/ep09/carousel/art/"; SC, ST, TB, OUT = sys.argv[1:5]
WHICH = list(range(1, 10)) if len(sys.argv) < 6 or sys.argv[5] == "all" else [int(v) for v in sys.argv[5].split(",")]; STILL = [int(v) for v in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
W, H, FPS, f32 = 1080, 1350, 30, np.float32; BAR, DROP = 2.474, 13.86; CREAM, GOLD, PINK = (250, 242, 228), (255, 204, 98), (255, 72, 136); B = BAR / 4
LEN = {1: 2 * BAR, 6: 3 * BAR, 9: 11.4}; LEN = {k: LEN.get(k, 3 * BAR if k in (3, 4) else 2.5 * BAR) for k in range(1, 10)}; MUS = {1: DROP, 2: DROP + 2 * BAR, 3: DROP + 4 * BAR, 4: DROP + 7 * BAR, 5: DROP + 10 * BAR, 6: DROP + 12 * BAR, 7: DROP + 4 * BAR, 8: DROP + 8 * BAR, 9: DROP - 4.0}
ss = lambda x: float(np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))); out3 = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
d = json.load(open(ST)); d = d.get("state", d); NS = {p["id"]: p["name"].strip() for p in d["players"]}; SS = [s for s in d["sessions"] if s["teams"]]; J = json.load(open(TB)); TAB = J["table"]; NP = J["playersIn"]; assert len(SS) == 9
def champs(s): f = s["bracket"]["final"]; assert f and f.get("winner"), "the last final has no winner yet"; t = next(t for t in s["teams"] if t["id"] == f[f["winner"] + "Id"]); return " & ".join(NS[t[k]].split()[0].upper() for k in ("p1Id", "p2Id"))
CH = [champs(s) for s in SS]; P1, P2, P3 = TAB[:3]; HA, AA = "p_mptqpbkf_p7qv5", "p_mqf8rb1i_seau4"; assert [p["id"] for p in (P1, P2, P3)] == [AA, HA, "p_mvpa1bm9_klp6c"] and P1["pts"] > P2["pts"] > P3["pts"]
RC = {r["id"]: r["pts"][:8] for r in J["race"]}; GAP = [a - b for a, b in zip(RC[AA], RC[HA])] + [P1["pts"] - P2["pts"]]; sg = [g > 0 for g in GAP if g]; TURNS = sum(a != b for a, b in zip(sg, sg[1:])); NUM = {4: "4 TIMES"}[TURNS]
font = lambda f, z: ImageFont.truetype(f"{SC}/g8/{f}.ttf", z)
def fnt(f, z, s, mw):
    while font(f, z).getlength(s) > mw: z -= 1
    return font(f, z)
def text(rows, mw=960):
    im = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(im)
    for s, f, z, x, y, col, an in rows: dr.text((x, y), s, font=fnt(f, z, s, mw), fill=col, anchor=an)
    a = np.asarray(im, f32) / 255; return a[..., 2::-1].copy(), a[..., 3].copy(), np.clip(cv2.GaussianBlur(a[..., 3], (0, 0), 18) * 1.3, 0, 1)
def put(o, w, k, dy=0.):
    if k <= .003: return o
    c, a, s = w
    if abs(dy) > .05: M = f32([[1, 0, 0], [0, 1, dy]]); c, a, s = (cv2.warpAffine(v, M, (W, H)) for v in (c, a, s))
    return (o * (1 - .75 * k * s)[..., None]) * (1 - k * a)[..., None] + c * (k * a)[..., None]
def over(o, im, x, y):
    """a still RGBA picture, premultiplied, at a whole-pixel place, with its shadow"""
    h, w = im.shape[:2]; a = np.zeros((H, W), f32); c = np.zeros((H, W, 3), f32); x0, x1, y0, y1 = max(0, x), min(W, x + w), max(0, y), min(H, y + h)
    if x1 > x0: a[y0:y1, x0:x1] = im[y0 - y:y1 - y, x0 - x:x1 - x, 3]; c[y0:y1, x0:x1] = im[y0 - y:y1 - y, x0 - x:x1 - x, :3]
    pad = np.zeros((H + 200, W + 600), f32); X0, X1, Y0, Y1 = max(0, x + 300), min(W + 600, x + 300 + w), max(0, y + 100), min(H + 200, y + 100 + h)
    if X1 > X0: pad[Y0:Y1, X0:X1] = im[Y0 - y - 100:Y1 - y - 100, X0 - x - 300:X1 - x - 300, 3]
    s = cv2.GaussianBlur(pad, (0, 0), 24)[100 - 18:100 - 18 + H, 300 - 8:300 - 8 + W]; return (o * (1 - .7 * s)[..., None]) * (1 - a)[..., None] + c
def medal(kind, k):
    im = cv2.imread({"g": f"{SC}/md/f/0109.png", "s": f"{SC}/rc/m-s.png", "b": f"{SC}/rc/m-b.png"}[kind], -1).astype(f32) / 255; im[..., :3] *= im[..., 3:]; return cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
def frame_(w, h):
    b = max(6, w // 58); gy, gx = np.linspace(0, 1, h)[:, None], np.linspace(0, 1, w)[None]; s = .5 + .5 * np.sin((gx + gy) * 7.5); c = Image.fromarray(np.dstack([170 + 85 * s, 118 + 92 * s, 40 + 80 * s]).astype(np.uint8)); r = int(w * .055); m = Image.new("L", (w * 2, h * 2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, 2 * w - 1, 2 * h - 1), 2 * r, fill=255); m2 = Image.new("L", (2 * (w - 2 * b), 2 * (h - 2 * b))); ImageDraw.Draw(m2).rounded_rectangle((0, 0, m2.width - 1, m2.height - 1), 2 * (r - b), fill=255); o = Image.new("RGBA", (w, h)); o.paste(c, (0, 0), m.resize((w, h))); return o, b, m2.resize((w - 2 * b, h - 2 * b))
fin = lambda c: (lambda a: np.dstack([a[..., 2::-1] * a[..., 3:], a[..., 3]]))(np.asarray(c, f32) / 255)
def front(pic, w, top, name, sub, box=None):
    h = int(w * 1.42); c, b, m = frame_(w, h); p = Image.open(pic).convert("RGB"); p = p.crop(box) if box else p; iw, ih = m.size; k = max(iw / p.width, ih / p.height); p = p.resize((round(p.width * k + .5), round(p.height * k + .5)), Image.LANCZOS); ox = (p.width - iw) // 2; a = np.asarray(p.crop((ox, 0, ox + iw, ih)), float); st, sp = (.69, .13) if w > 760 else (.62, .22) if sub else (.66, .22); a = a * (1 - .95 * np.clip((np.linspace(0, 1, ih) - st) / sp, 0, 1))[:, None, None]; c.paste(Image.fromarray(a.astype(np.uint8)), (b, b), m); dr = ImageDraw.Draw(c)
    z = int(w * .062); L = font("w", z).getlength(top); dr.rounded_rectangle((w * .06, w * .06, w * .06 + L + z * 1.2, w * .06 + z * 1.8), z // 2, fill=(12, 9, 16), outline=GOLD, width=2); dr.text((w * .06 + z * .6, w * .06 + z * .9), top, font=font("w", z), fill=GOLD, anchor="lm"); y = .845 if sub else .885
    dr.text((w / 2, h * y), name, font=fnt("c", int(w * .165), name, w * .87), fill=CREAM, anchor="mm"); dr.text((w / 2, h * (y + .087)), sub, font=fnt("c", int(w * .088), sub or " ", w * .85), fill=GOLD, anchor="mm")
    return fin(c)
def back(w):
    """the back of every card: the club's medal pressed into navy leather"""
    h = int(w * 1.42); c, b, m = frame_(w, h); iw, ih = m.size; yy, xx = np.mgrid[0:ih, 0:iw]; q = iw / 9; g = (np.abs(((xx + yy) % q) / q - .5) > .47) | (np.abs(((xx - yy) % q) / q - .5) > .47); v = 1 - .55 * (((xx - iw / 2) / iw) ** 2 + ((yy - ih / 2) / ih) ** 2) * 2; a = np.dstack([(22 + 58 * g) * v, (24 + 38 * g) * v, (58 + 0 * g) * v]).astype(np.uint8); c.paste(Image.fromarray(a), (b, b), m); dr = ImageDraw.Draw(c); dr.rounded_rectangle((w * .07, w * .07, w * .93, h - w * .07), int(w * .035), outline=GOLD, width=max(2, w // 170)); im = medal("g", 1.); disc = im[402:750, 150:498]; al = disc[..., 3]; yy, xx = np.mgrid[0:348, 0:348]; al = al * (((xx - 174) ** 2 + (yy - 174) ** 2) < 174 ** 2); k = int(w * .62); rgb = np.clip(disc[..., 2::-1] / np.maximum(disc[..., 3:], .01), 0, 1); M = Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8), "RGBA").resize((k, k), Image.LANCZOS); c.alpha_composite(M, ((w - k) // 2, (h - k) // 2)); return fin(c)
def turn(o, F, K, x, y, ang, th, z=1., shine=None):
    """a card at angle th about its upright axis (pi = face down): flat on the picture plane but with real perspective"""
    im = F if math.cos(th) > 0 else K; h, w = im.shape[:2]; c, s = abs(math.cos(th)), math.sin(th) * (1 if math.cos(th) > 0 else -1); q = w * .5 * z; e = h * .5 * z; p = .11; a = math.radians(ang); P = []
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = 1 / (1 + p * u * s); X, Y = u * q * max(c, .012) * k, v * e * k; P.append((x + X * math.cos(a) + Y * math.sin(a), y - X * math.sin(a) + Y * math.cos(a)))
    P = f32(P); mm = 3; x0, y0 = np.floor(P.min(0)).astype(int) - mm; x1, y1 = np.ceil(P.max(0)).astype(int) + mm; bw, bh = int(x1 - x0), int(y1 - y0); T = cv2.getPerspectiveTransform(f32([(0, 0), (w, 0), (w, h), (0, h)]), P - f32((x0, y0))); I = cv2.warpPerspective(im, T, (bw, bh), flags=cv2.INTER_AREA if z < .9 else cv2.INTER_LINEAR)
    if shine is not None: xx = np.arange(bw)[None] / bw + np.arange(bh)[:, None] / bh * .35; I[..., :3] += (np.exp(-((xx - (shine * 2.2 - .5)) / .11) ** 2) * .34 * I[..., 3])[..., None] * f32((.72, .92, 1))
    return over(o, I, int(x0), int(y0))
SL = {2: [("n1", 720, 540, 690, -2, "NIGHT 1", CH[0], "THEY WON IT TOGETHER", None)],
 3: [("n2", 404, 232, 405, 2, "NIGHT 2", CH[1], "", None), ("n3", 404, 540, 962, -2, "NIGHT 3", CH[2], "", None), ("n4", 404, 848, 405, -2, "NIGHT 4", CH[3], "", None)],
 4: [("n5", 404, 232, 962, 2, "NIGHT 5", CH[4], "", None), ("n6", 404, 540, 405, -2, "NIGHT 6", CH[5], "", None), ("n7", 404, 848, 962, 2, "NIGHT 7", CH[6], "", None)],
 5: [("n8", 500, 280, 500, 2, "NIGHT 8", CH[7], f"AAMIR LEADS BY {GAP[7]}", None), ("n9", 500, 800, 860, -2, "NIGHT 9", CH[8], "WIN THE LAST NIGHT", (0, 30, 740, 1080))],
 7: [("@06-qusai-bronze", 790, 540, 700, 1.5, "3RD", "QUSAI", f"{P3['pts']} POINTS", (0, 135, 1080, 1350))], 8: [("@05-hassan-silver", 800, 540, 700, -1.5, "2ND", "HASSAN SALHI", f"{P2['pts']} POINTS", (0, 150, 1080, 1350))]}
FLIP = lambda k, i: {2: 1, 7: 1, 8: 1}.get(k, 1 + 2 * i) * B * (1 if k in (2, 7, 8) else 1)       # on a beat
def room():
    r = cv2.imread(R + "brand/heist/nights/ep09/vault-part-2/art/07-empty-corner.jpg").astype(f32) / 255; r = r[470:]; r = cv2.resize(r, (1080, round(r.shape[0] * 1080 / 1152)), interpolation=cv2.INTER_AREA)[-H:]; return r * .82
def start():
    global YY, XX, TX, BG, CARDS, GR, A, SEQ
    cv2.setNumThreads(1); YY, XX = np.mgrid[0:H, 0:W].astype(f32); r = room(); BG, CARDS, TX, SEQ = {}, {}, {}, {}; g = np.random.default_rng(4); GR = [g.normal(0, .010, (H, W, 1)).astype(f32) for _ in range(5)]; A = lambda n: cv2.imread(ART + n + ".jpg").astype(f32) / 255; mg, ms, mb = medal("g", .56), medal("s", .56), medal("b", .56)
    wall, beh = A("01-wall-of-medals"), A("02-chair-from-behind"); seam = {2: mg, 3: ms, 4: mb, 5: mg, 6: mb, 7: ms}                               # the medal hanging between slide k and k+1
    for k in range(2, 9):
        o = r.copy() if k % 2 == 0 else r[:, ::-1].copy()
        if k == 2: w = np.clip(1 - XX / 230, 0, 1)[..., None] ** 1.4; c = np.repeat(cv2.GaussianBlur(wall[:, -14:].mean(1, keepdims=True), (0, 0), 30, borderType=cv2.BORDER_REPLICATE), W, 1); o = o * (1 - w) + c * w
        if k == 8: w = np.clip((XX - 760) / 300, 0, 1)[..., None] ** 1.3; o = o * (1 - w) + beh[:, ::-1] * w
        o = o * (1 - .30 * np.exp(-(((XX - 540) / 520) ** 2 + ((YY - 640) / 560) ** 2)))[..., None]
        for e, X in ((k, W), (k - 1, 0)):
            if e in seam: o = over(o, seam[e], int(X - seam[e].shape[1] / 2), -34)
        BG[k] = o
    for k, L in SL.items(): CARDS[k] = [(front(ART + c[0][1:] + ".jpg" if c[0][0] == "@" else f"{SC}/rc/{c[0]}.jpg", c[1], c[5], c[6], c[7], c[8]), back(c[1])) for c in L]
    TX[1] = [text([("THE", "c", 200, 64, 520, CREAM, "lm"), ("SEASON", "c", 250, 64, 712, CREAM, "lm")]), text([(f"9 NIGHTS. {NP} PLAYERS.", "c", 78, 66, 880, GOLD, "lm"), ("1 CHAMPION.", "c", 78, 66, 966, GOLD, "lm")]), text([("SWIPE  \u203a\u203a\u203a", "w", 40, 1014, 1262, CREAM, "rm")])]
    TX[6] = [text([("THE LEAD CHANGED", "c", 122, 540, 170, CREAM, "mm"), ("HANDS", "c", 122, 540, 280, CREAM, "mm")], 770), text([(NUM, "c", 160, 540, 432, GOLD, "mm")]), text([("AAMIR IN FRONT", "w", 34, 540, 560, GOLD, "mm"), ("HASSAN IN FRONT", "w", 34, 540, 1238, PINK, "mm")])]
    TX[9] = [text([("WHO TOOK", "c", 170, 540, 130, CREAM, "mm"), ("IT ALL?", "c", 170, 540, 290, CREAM, "mm")]), text([("CHAMPION OF MUSCAT HEIST", "c", 74, 540, 1010, GOLD, "mm"), ("AAMIR AL SAADI", "c", 170, 540, 1125, CREAM, "mm"), (f"{P1['pts']} POINTS", "c", 92, 540, 1238, GOLD, "mm")], 930)]
    for f, n in (("video-1-wall-of-medals", 1), ("video-2-chair-turns-empty", 9)):
        if n in WHICH: v = cv2.VideoCapture(ART + f + ".mp4"); SEQ[n] = []; ok, q = v.read()
        while n in WHICH and ok: SEQ[n].append(q); ok, q = v.read()
def clip(n, t, sp=1.):
    """a moving clip at our rate: two neighbouring frames mixed"""
    p = min(max(0, t * 24 * sp), len(SEQ[n]) - 1.001); i = int(p); u = p - i; g = lambda j: cv2.resize(SEQ[n][j], (W, H), interpolation=cv2.INTER_CUBIC).astype(f32) / 255; o = g(i) if u < .02 else g(i) * (1 - u) + g(i + 1) * u; return np.clip(o + (o - cv2.GaussianBlur(o, (0, 0), 2)) * .35, 0, 1) if SEQ[n][0].shape[0] < 1000 else o
def dust(o, t, k, n=46):
    r = np.random.default_rng(k); im = np.zeros((H, W, 3), f32); e = lambda x: min(1, max(0, min(x, W - x) - 60) / 120)
    for _ in range(n): x, y, v, s, ph = r.uniform(0, W), r.uniform(0, H), r.uniform(8, 34), r.uniform(1., 2.8), r.uniform(0, 6.3); y = (y - v * t) % H; x += 16 * math.sin(ph + t * .7); a = e(x) * (.35 + .35 * math.sin(ph + t * 1.9)); cv2.circle(im, (int(x * 8), int(y * 8)), int(s * 8), tuple(a * q for q in (.30, .70, 1.)), -1, cv2.LINE_AA, 3)
    return o + im
def confetti(o, t, n=170):
    r = np.random.default_rng(8); im = np.zeros((H, W, 4), f32)
    for _ in range(n):
        x, y, v, s, ph = r.uniform(0, W), r.uniform(-H, 0), r.uniform(260, 520), r.uniform(5, 13), r.uniform(0, 6.3); yy = y + v * t; yy = yy if yy < H else (yy % (H + 60)) - 30
        if yy > -20: w = abs(math.cos(ph + t * 5)); c = .4 + .6 * w; cv2.ellipse(im, (int(x + 26 * math.sin(ph + t * 2)), int(yy)), (max(1, int(s * w)), int(s * .55) + 1), ph * 57 + t * 90, 0, 360, (.25 * c, .72 * c, c, 1), -1, cv2.LINE_AA)
    a = im[..., 3:] * .92 * (.35 + .65 * np.clip(1 - np.exp(-(((XX - 540) / 230) ** 2 + ((YY - 480) / 300) ** 2)), 0, 1))[..., None]; return o * (1 - a) + im[..., :3] * a
def flash(o, x, y, u, r=420):  return o + np.exp(-(((XX - x) ** 2 + (YY - y) ** 2) / (2 * r * r)))[..., None] * f32((.10, .42, .70)) * .55 * math.exp(-u * 5) if u >= 0 else o
def race(t):
    o = BG[6] * .42; e = np.clip(np.minimum(XX, W - XX) / 90, 0, 1)[..., None]; o = BG[6] * (1 - e) + o * e; X = [96 + i * 111 for i in range(9)]; mid = 850; Y = [mid - g * 15.5 for g in GAP]; p = 8 * ss((t - B) / (LEN[6] - 2.9)); im = np.zeros((H, W, 3), f32); cv2.line(im, (60, mid), (1020, mid), (.42, .42, .48), 2, cv2.LINE_AA); pts = []
    for s in np.arange(0, p + .001, .04): i = min(7, int(s)); u = s - i; pts.append((X[i] + (X[i + 1] - X[i]) * u, Y[i] + (Y[i + 1] - Y[i]) * ss(u)))
    for a, b in zip(pts, pts[1:]): c = GOLD if a[1] + b[1] < 2 * mid else PINK; cv2.line(im, tuple(int(v * 8) for v in a), tuple(int(v * 8) for v in b), tuple(v / 255 for v in c[::-1]), 10, cv2.LINE_AA, 3)
    o = np.maximum(o, im) + cv2.GaussianBlur(im, (0, 0), 14) * .9; L = Image.new("L", (W, H)); dr = ImageDraw.Draw(L)
    for i, g in enumerate(GAP):
        if p + .02 < i: break
        s = "LEVEL" if not g else f"+{abs(g)}"; f = font("c", 54 if g else 38); x = min(1046 - f.getlength(s) / 2, max(34 + f.getlength(s) / 2, X[i])); dr.text((x, Y[i] + (-50 if g >= 0 else 52)), s, font=f, fill=255, anchor="mm"); cv2.circle(o, (X[i], int(Y[i])), 13, tuple(v / 255 for v in (GOLD if g > 0 else PINK if g else CREAM)[::-1]), -1, cv2.LINE_AA)
    a = np.asarray(L, f32) / 255; o = put(o, (np.ones((H, W, 3), f32) * f32(CREAM[::-1]) / 255, a, np.clip(cv2.GaussianBlur(a, (0, 0), 9) * 1.4, 0, 1)), 1); o = flash(o, *pts[-1], 0., 60) if pts and p < 8 else o; e = t - (LEN[6] - 1.75); o = put(put(o, TX[6][0], 1), TX[6][2], 1); return put(o, TX[6][1], ss(e / .12), 26 * (1 - out3(e / .3))) if e > 0 else o
def last(t):
    a, b, c = 3.62, 4.0, 4 + 1.5 * BAR
    if t < b:
        o = clip(9, t, 1.27); z = 1 + .035 * ss(t / a); o = cv2.warpAffine(o, f32([[z, 0, 540 * (1 - z)], [0, z, 600 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); o = o * (1 - .985 * ss((t - a) / .2)); return put(o, TX[9][0], 1 - ss((t - 2.6) / .4))
    u = t - b; n, cx, cy, z0, z1 = ("08-champion-in-chair", 540, 560, 1.07, 1.30) if t < c else ("09-champion-close-up", 540, 420, 1.05, 1.11); q = u if t < c else t - c; D_ = c - b if t < c else LEN[9] - c; z = z0 + (z1 - z0) * (ss(q / D_) if t < c else out3(q / D_)); I = PIC(n); o = cv2.warpAffine(I, f32([[z, 0, 540 - cx * z], [0, z, (cy - cy * z) if t < c else (1350 - 1350 * z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); o = o * (1 + .55 * math.exp(-q * 5)); o = confetti(o, u + .9)
    if t >= c:
        o = o * (1 - .92 * np.clip((YY - 880) / 130, 0, 1))[..., None]; k = out3(q / .5); o = put(o, TX[9][1], ss(q / .14), 40 * (1 - k)); im, m = FRAME; g = ss((q - .2) / .35); o = o * (1 - m * g)[..., None] + im * (m * g)[..., None]
    return o
_P = {}
def PIC(n):
    if n not in _P: _P[n] = A(n)
    return _P[n]
def frame(k, t):
    global FRAME
    if k == 9 and "FRAME" not in globals(): c, b, m = frame_(1020, 1290); q = np.asarray(c, f32) / 255; a = q[..., 3].copy(); a[b:-b, b:-b] *= 1 - np.asarray(m, f32) / 255; im, M = np.zeros((H, W, 3), f32), np.zeros((H, W), f32); im[30:1320, 30:1050], M[30:1320, 30:1050] = q[..., 2::-1], a; FRAME = (im, M)
    if k == 9: return last(t)
    if k == 1: o = clip(1, t); o = dust(o, t, 1); [o := put(o, w, 1) for w in TX[1][:2]]; return put(o, TX[1][2], .55 + .45 * math.sin(t * 2 * math.pi / (2 * B) + 1.6) ** 2)
    if k == 6: return dust(race(t), t, 6, 26)
    o = dust(BG[k], t, k); L = SL[k]; big = len(L) == 1
    for i, c in enumerate(L):
        u = (t - FLIP(k, i)) / (.62 if big else .52); e = 1 - (1 - min(1, max(0, u))) ** 2.4; th = math.pi * (1 - e); z = 1 + .10 * math.sin(math.pi * min(1, max(0, u)))
        if u >= 1: v = t - FLIP(k, i) - .55; th = -.10 * math.sin(v * 1.25) * min(1, v / .8 + .02)
        q = (t - FLIP(k, i) - .5) / 1.1; o = turn(o, *CARDS[k][i], c[2], c[3], c[4], th, z, q if 0 < q < 1 else None); o = flash(o, c[2], c[3], t - FLIP(k, i) - .30, c[1] * .55) if t - FLIP(k, i) > .30 else o
    return o
def one(a):
    k, i = a; o = frame(k, i / FPS); b = np.clip(o - .88, 0, 1); o = o + cv2.GaussianBlur(b, (0, 0), 12) * .4; o = np.clip(o + GR[i % 5], 0, 1); cv2.imwrite(f"{SC}/rc/f/{k}-{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mux(k):
    n = int(LEN[k] * FPS); src = f"{SC}/mus3/m400.mp3"; r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", str(MUS[k]), "-t", str(LEN[k]), "-i", src, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr; g = -14.8 - float(r.rsplit(" I:", 1)[1].split("LUFS")[0]); f = f"{OUT}/recap-{k}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{SC}/rc/f/{k}-%04d.jpg", "-ss", str(MUS[k]), "-t", str(n / FPS), "-i", src, "-af", f"volume={g:.2f}dB,alimiter=limit=0.80:level=false,afade=t=in:d=0.03,afade=t=out:st={n / FPS - .25:.3f}:d=0.25", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-maxrate", "9M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", f], check=True); print(f, n / FPS, round(g, 1), flush=True)
if __name__ == "__main__":
    os.makedirs(f"{SC}/rc/f", exist_ok=True); os.makedirs(OUT, exist_ok=True); print(CH, GAP, TURNS, [(p["name"], p["pts"], p.get("titles")) for p in (P1, P2, P3)], flush=True)
    with Pool(4, start) as p: list(p.imap_unordered(one, [(k, i) for k in WHICH for i in (STILL or range(int(LEN[k] * FPS)))if i < LEN[k] * FPS], chunksize=1 if STILL else 10))
    if not STILL: [mux(k) for k in WHICH]
