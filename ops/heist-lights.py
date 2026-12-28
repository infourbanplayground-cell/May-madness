#!/usr/bin/env python3
"""EP.08's quarter-final film: LIGHTS OUT. A tower at night, a pair in each of its sixteen windows. Eight windows go dark; every floor
still lit is a quarter-final. One camera: out, down, then up floor by floor to the roof sign. Pairs come from /state's drawn bracket.
  python3 ops/heist-lights.py <work> tex | frames [n,n,..] | mix out.mp4        DEMO=1 = stand-in bracket, for building it before the draw
PART=2 = the semi-finals, starting on part one's last picture: four of the eight lights go out, each semi is two floors. Needs all four quarter-final results.
<work>: now.json (/state), cut/<id>.png (heist-cutouts.py), tw/full/{a,l}.png (heist-tower3d.py), c.ttf w.ttf, mus/243.mp3 (Mixkit), ck, ../w/sfx"""
import json, os, subprocess, sys
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK = sys.argv[1]; FPS = 30
L = 7.8; Q = 3.6; END = L + 4 * Q; DUR = END + 4.2; N = int(DUR * FPS)             # the track lifts at L; a quarter-final is six beats
OFF = [2.4, 3.0, 3.6, 4.2, 4.65, 5.1, 5.55, 6.0]                                    # the eight lights going out
d = json.load(open(f"{WK}/now.json"))["state"]; PL = {p["id"]: p["name"] for p in d["players"]}; S = next(x for x in d["sessions"] if x["date"] == "2026-12-28"); TM = {t["id"]: t for t in S["teams"]}
if os.environ.get("DEMO"): g = {k: [t["id"] for t in S["teams"] if t["group"] == k] for k in "ABCD"}; QF = [(g["A"][0], g["D"][1]), (g["B"][0], g["C"][1]), (g["C"][0], g["B"][1]), (g["D"][0], g["A"][1])]
else: q = sorted((S.get("bracket") or {}).get("qf") or [], key=lambda m: m["slot"]); QF = [(m["team1Id"], m["team2Id"]) for m in q]; assert len(QF) == 4 and all(a and b for a, b in QF), "quarter-finals not drawn yet"
IN = [t for q in QF for t in q]; OUT = [t for t in TM if t not in IN]; assert len(set(IN)) == 8 and len(OUT) == 8
FLOOR = [6, 4, 2, 0]                                                                # quarter-final k sits on this floor (0 = top): the film climbs
SLOT = {}
for k, (a, b) in enumerate(QF): SLOT[a] = FLOOR[k] * 2; SLOT[b] = FLOOR[k] * 2 + 1
for t, s in zip(OUT, [n for r in (1, 3, 5, 7) for n in (2 * r, 2 * r + 1)]): SLOT[t] = s
WIN = [(50 + 500 * (n % 2), 170 + 440 * (n // 2)) for n in range(16)]; TEAM = {s: t for t, s in SLOT.items()}
P2 = os.environ.get("PART") == "2"; LF = "lf2" if P2 else "lf"
ORDER = [SLOT[t] for t in OUT]; ORDER = [ORDER[i] for i in (3, 6, 0, 5, 2, 7, 1, 4)]; OFFT = dict(zip(ORDER, OFF))
if P2:
    L = 5.4; Q = 4.8; END = L + 2 * Q; DUR = END + 4.2; N = int(DUR * FPS); OFF = [2.1, 2.9, 3.6, 4.2]
    W = [0, 0, 0, 0] if os.environ.get("DEMO") else [{"team1": 0, "team2": 1}[m["winner"]] for m in q]; OFFT = {s: -9 for s in ORDER} | {SLOT[QF[k][1 - W[k]]]: OFF[j] for j, k in enumerate((2, 0, 3, 1))}
    SF = [(SLOT[QF[a][W[a]]], SLOT[QF[b][W[b]]]) for a, b in ((0, 1), (2, 3))]
    for m in ((S.get("bracket") or {}).get("sf") or []) if not os.environ.get("DEMO") else []: assert {SLOT[m["team1Id"]], SLOT[m["team2Id"]]} == set(SF[m["slot"] - 1]), "the drawn semi is not these two winners"
SHORT = {"Ali Safwan": "ALI S", "Khamis Q": "KHAMIS Q", "Ahmed H": "AHMED H", "Zak S": "ZAK S", "Hamood B": "HAMOOD"}
nm = lambda i: SHORT.get(PL[i], "".join(c for c in PL[i] if c.isascii()).split()[0]).upper()
ft = lambda f, s: ImageFont.truetype(f"{WK}/{f}.ttf", s)
INK, PINK, ORG = (246, 234, 211), (255, 45, 120), (255, 150, 50)


def person(i):
    """A cut-out scaled so every face is the same size; returns the picture and where its face is."""
    im = Image.open(f"{WK}/cut/{i}.png").convert("RGBA"); im.putalpha(im.getchannel("A").point(lambda v: int(min(255, max(0, (v - 95) * 2.1))))); a = np.asarray(im.convert("RGB"))[:, :, ::-1].copy(); det = cv2.FaceDetectorYN.create(R + "ops/models/face_detection_yunet_2023mar.onnx", "", (im.width, im.height), .5, .3, 50); _, f = det.detect(a)
    x, y, w, h = max(f, key=lambda v: v[2] * v[3])[:4]; k = 178 / ((w * h * .78) ** .5); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); return im, (x + w / 2) * k, (y + h / 2) * k
def room(s):
    """What is behind the glass: a warm room, two players, their name on the sign below. 960 x 600."""
    r = np.random.default_rng(s + 40); W, H = 960, 600; y, x = np.mgrid[0:H, 0:W].astype(np.float32); A = np.float32([(255, 170, 84), (255, 120, 96), (255, 190, 110), (250, 110, 150)][s % 4])
    lx = 480 + r.uniform(-90, 90); g = np.exp(-(((x - lx) / 420) ** 2 + ((y - 90) / 330) ** 2)) * .95 + .24; im = A[None, None] * g[..., None] * np.float32([1, .93, .86])
    im *= (1 - .10 * (np.sin(x / 46 + s) > .92))[..., None]; m = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(m)
    sx = int(r.choice([90, 760])); [dr.rectangle((sx - 60, 190 + j * 96, sx + 170, 200 + j * 96), fill=(92, 48, 40)) for j in range(3)]
    for j in range(3):
        px = sx - 50
        while px < sx + 150: w = int(r.integers(12, 26)); h = int(r.integers(44, 80)); dr.rectangle((px, 190 + j * 96 - h, px + w - 3, 190 + j * 96), fill=tuple(int(v) for v in r.integers(50, 170, 3) * np.array([1, .6, .55]))); px += w
    dr.line((lx, 0, lx, 46), fill=(60, 30, 26), width=4); dr.polygon([(lx - 70, 84), (lx + 70, 84), (lx + 34, 40), (lx - 34, 40)], fill=(255, 236, 190)); m = m.filter(ImageFilter.GaussianBlur(3.2)).convert("RGBA")
    t = TM[TEAM[s]]
    for i, cx in ((t["p2Id"], 700), (t["p1Id"], 262)):
        p, fx, fy = person(i); pos = (int(cx - fx), int(262 - fy)); al = p.getchannel("A"); assert pos[1] + p.height >= 596, (PL[i], pos, p.size)
        sh = Image.new("RGBA", m.size, (40, 10, 20, 0)); sh.paste((40, 10, 20, 150), (pos[0] + 16, pos[1] + 14), al); m = Image.alpha_composite(m, sh.filter(ImageFilter.GaussianBlur(16)))
        l = Image.new("RGBA", m.size); l.paste(p, pos, al); m = Image.alpha_composite(m, l)
    v = np.asarray(m.convert("RGB"), np.float32); cu = np.clip((np.minimum(x, W - x) - 8) / 60, 0, 1); f = .5 + .5 * np.sin(x / 7.5); v = v * (.42 + .58 * cu)[..., None] + (1 - cu)[..., None] * f[..., None] * np.float32([70, 26, 30]); v *= (1.06 - .22 * (y / H) ** 2)[..., None]
    n = Image.new("L", (928, 140), 0); txt = f"{nm(t['p1Id'])} & {nm(t['p2Id'])}"; z = 126
    while ft("c", z).getlength(txt) > 896: z -= 2
    ImageDraw.Draw(n).text((464, 70), txt, 255, ft("c", z), anchor="mm"); return np.clip(v, 0, 255).astype(np.uint8)[:, :, ::-1], np.asarray(n)
def tex():
    os.makedirs(f"{WK}/tx", exist_ok=True)
    with Pool(4) as p: o = p.map(room, range(16))
    for s, (a, n) in enumerate(o): cv2.imwrite(f"{WK}/tx/r{s}.png", a); cv2.imwrite(f"{WK}/tx/n{s}.png", n)
    cv2.imwrite(f"{WK}/tx/sheet.jpg", np.vstack([np.hstack([cv2.resize(np.vstack([o[r * 4 + c][0], np.repeat(cv2.copyMakeBorder(o[r * 4 + c][1], 0, 0, 16, 16, 0)[..., None], 3, 2)]), (480, 370), interpolation=3) for c in range(4)]) for r in range(4)]))


def words(lines):
    """A title set once at full size, as an alpha map and a colour map, ready to be faded and nudged."""
    im = Image.new("RGBA", (1080, 1920)); g = ImageDraw.Draw(im)
    for s, f, z, y, c in lines:
        while ft(f, z).getlength(s) > 960: z -= 2
        g.text((540, y), s, c, ft(f, z), anchor="mm")
    a = np.asarray(im, np.float32) / 255; return a[:, :, 2::-1] * a[:, :, 3:], a[:, :, 3], cv2.GaussianBlur(a[:, :, 3], (0, 0), 22)
def city():
    r = np.random.default_rng(5); W, H = 3200, 2400; im = np.zeros((H, W, 4), np.float32); x = 0
    while x < W:
        w = int(r.integers(90, 230)); h = int(r.integers(420, 1250)); y = H - h; w = min(w, W - x)
        if w < 60: break
        im[y:, x:x + w, :3] = np.float32([.055, .028, .036]) * r.uniform(.7, 1.5); im[y:, x:x + w, 3] = 1
        for yy in range(y + 24, H - 20, 34):
            for xx in range(x + 14, x + w - 22, 30):
                if r.random() < .26: im[yy:yy + 16, xx:xx + 13, :3] = np.float32([(.22, .50, .85), (.35, .45, .75), (.55, .35, .60)][r.integers(3)]) * r.uniform(.35, 1)
        x += w + int(r.integers(-6, 26))
    return cv2.GaussianBlur(im, (0, 0), 2.6)
ease = lambda u: (lambda v: v * v * v * (v * (6 * v - 15) + 10))(np.clip(u, 0, 1))
def keys():
    """(time, x, y, log zoom): the camera's stops; between two stops it eases, and it never quite stops drifting."""
    if P2:
        K = [(0, 540, 222, .80), (.7, 540, 224, .79), (2.0, 540, 1240, .365), (4.6, 540, 1240, .372)]; at = lambda s: (300 + 480 * (s % 2), 360 + 440 * (s // 2))
        for k, (a, b) in enumerate(SF):
            t = L + k * Q; (ax, ay), (bx, by) = at(a), at(b); K += [(t + .10, ax, ay, 1.86), (t + 1.35, ax + 6, ay, 1.91), (t + 2.0, bx, by, 1.87), (t + 3.1, bx + 6, by, 1.91), (t + 3.6, 540, (ay + by) / 2, .98), (t + Q - .22, 540, (ay + by) / 2, 1.0)]
        return K + [(END + .85, 540, 226, .78), (DUR, 540, 222, .80)]
    K = [(0, 540, 3000, .92), (2.3, 540, 1240, .365), (6.3, 540, 1240, .372)]
    for k, r in enumerate(FLOOR):
        t = L + k * Q; y = 170 + 440 * r + 190; K += [(t + .10, 300, y, 1.86), (t + .95, 306, y, 1.91), (t + 1.55, 780, y, 1.87), (t + 2.2, 786, y, 1.91), (t + 2.68, 540, y, 1.0), (t + Q - .22, 540, y, 1.02)]
    return K + [(END + .85, 540, 226, .78), (DUR, 540, 222, .80)]
KEY = keys()
def cam(t):
    i = max(j for j in range(len(KEY)) if t >= KEY[j][0]); a = KEY[i]; b = KEY[min(i + 1, len(KEY) - 1)]; u = ease((t - a[0]) / max(b[0] - a[0], 1e-6)); m = [p + (q - p) * u for p, q in zip(a[1:3], b[1:3])]; z = np.exp(np.log(a[3]) + (np.log(b[3]) - np.log(a[3])) * u)
    return m[0] + 5 * np.sin(t * .9) / z, m[1] + 4 * np.sin(t * .7 + 1) / z, z
PLATE = os.environ.get("PLATE", "tw/full")
PX = 1.3                                                                            # plate pixels per film unit
def init():
    global A, AL, LT, TX, NM, LM, SKY, CT, LOGO, LOGL, TT, GM; cv2.setNumThreads(1); cv2.ocl.setUseOpenCL(False)
    a = cv2.imread(f"{WK}/{PLATE}/a.png", -1).astype(np.float32) / 65535; l = cv2.imread(f"{WK}/{PLATE}/l.png", -1).astype(np.float32) / 65535; h, w = a.shape[:2]; k = w / 2160
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); X = x / k - 540; Y = y / k - 900; al = a[:, :, 3] * ((X > -42) & (X < 1122) | (Y > 3700)); A = a[:, :, :3] * al[..., None] * np.float32([1.05, .95, .98]) * .62; AL = al
    LT = l[:, :, :3] * al[..., None]; TX = [cv2.imread(f"{WK}/tx/r{s}.png").astype(np.float32) / 255 for s in range(16)]; NM = [cv2.imread(f"{WK}/tx/n{s}.png", 0).astype(np.float32) / 255 for s in range(16)]
    global K; K = k; LM = []                                                       # each window's own light on the wall round it, at 1/8 plate size
    for wx, wy in WIN:
        m = np.zeros((h // 8, w // 8), np.float32); q = lambda v, o: int((v + o) * k / 8); m[q(wy, 900):q(wy + 300, 900), q(wx, 540):q(wx + 480, 540)] = 1; LM.append(cv2.GaussianBlur(m, (0, 0), 7) * .75 + cv2.GaussianBlur(m, (0, 0), 24) * .55)
    y = np.linspace(0, 1, 1920, dtype=np.float32)[:, None, None]; SKY = lambda v: np.float32([.115, .035, .030]) * (1 - v) + np.float32([.20, .085, .26]) * v
    CT = city(); lg = Image.open(R + "brand/heist/heist-logo.png").convert("RGBA"); lg = lg.resize((1400, int(lg.height * 1400 / lg.width)), Image.LANCZOS); a = np.asarray(lg, np.float32) / 255; LOGO = np.dstack([a[:, :, 2::-1] * a[:, :, 3:], a[:, :, 3]])
    top = lambda a, b, c=INK: words([(a, "w", 150, 250, c), (b, "c", 74, 366, INK)])
    TT = {f"n{n}": words([(str(n), "w", 250, 232, INK if n > 8 else PINK), ("PAIRS IN" if n > 8 else "PAIRS LEFT", "c", 92, 384, INK)]) for n in range(8, 17)}
    for k_, r in enumerate(FLOOR): TT[f"q{k_}"] = words([("QUARTER-FINAL", "c", 104, 352, INK), (str(k_ + 1), "w", 170, 482, ORG)])
    TT["vs"] = words([("V", "w", 128, 1030, PINK)]); TT["end"] = words([("ONE PAIR KEEPS", "c", 118, 1330, INK), ("THE LIGHTS ON", "c", 118, 1436, ORG), ("LIVE NOW · AL HAIL NORTH", "c", 58, 1540, INK)])
    if P2:
        TT.update({f"n{n}": words([(str(n), "w", 250, 232, INK if n > 4 else PINK), ("PAIRS LEFT", "c", 92, 384, INK)]) for n in range(4, 9)})
        for k_ in (0, 1): TT[f"q{k_}"] = words([("SEMI-FINAL", "c", 104, 352, INK), (str(k_ + 1), "w", 170, 482, ORG)]); TT[f"v{k_}"] = words([(f"SEMI-FINAL {k_ + 1}", "c", 96, 868, INK), ("V", "w", 170, 1000, PINK)])
        TT["end"] = words([("ONLY TWO LIGHTS", "c", 118, 1330, INK), ("REACH THE FINAL", "c", 118, 1436, ORG), ("TONIGHT · AL HAIL NORTH", "c", 58, 1540, INK)])
    st = np.random.default_rng(2); global STAR; STAR = (st.uniform(0, 1080, 260), st.uniform(0, 1500, 260), st.uniform(.1, .8, 260), st.uniform(0, 6, 260))
def power(s, t):
    if s not in OFFT:
        if P2: k = next(k for k, v in enumerate(SF) if s in v); a = L + k * Q + 1.9 * SF[k].index(s); return .92 + .024 * np.sin(t * 1.3 + s) + .12 * np.exp(-max(0, t - a) * 3) * (t > a)
        r = SLOT and next((k for k, f in enumerate(FLOOR) if f == s // 2), 0); a = L + r * Q; return .92 + .08 * np.sin(t * 1.3 + s) * .3 + .12 * np.exp(-max(0, t - a) * 3) * (t > a)
    u = t - OFFT[s]
    if u < 0: return .95
    return [1.25, .25, .8, .1, .0][min(int(u * FPS / 2), 4)] if u < .34 else 0
def put(o, t, key, a, dy=0, dark=.55):
    if a <= 0: return
    c, m, s = TT[key]
    if abs(dy) > .01: M = np.float32([[1, 0, 0], [0, 1, dy]]); c, m, s = [cv2.warpAffine(v, M, (1080, 1920)) for v in (c, m, s)]
    o *= 1 - (s * dark * a)[..., None]; o *= 1 - (m * a)[..., None]; o += c * a * .97
def one(f):
    t = f / FPS; o = 0; n = 1; ca, cb = cam(max(0, t - 1 / 60)), cam(t + 1 / 60); vx, vy = [(q_ - p_) * cam(t)[2] * .6 for p_, q_ in zip(ca[:2], cb[:2])]
    P = [power(s, t) for s in range(16)]; lm = sum(p * m for p, m in zip(P, LM))
    for j in range(n):
        x, y, z = cam(t + (j / n - .35) * .55 / FPS if n > 1 else t); W2A = lambda px, ox, oy: np.float32([[z / px, 0, 540 - (x - ox) * z], [0, z / px, 960 - (y - oy) * z]])
        v = np.clip((np.arange(1920, dtype=np.float32)[:, None, None] - 960 + y * z * .35) / 1900 + .1, 0, 1); im = np.repeat(SKY(v), 1080, 1).astype(np.float32)
        sx, sy, sb, sp = STAR
        for a, b, c, e in zip(sx, sy, sb, sp):
            q = int(b - (y - 1330) * z * .12 - 100)
            if 0 <= q < 1100: im[q, int(a)] += c * (.6 + .4 * np.sin(t * 2 + e))
        cz = .55 + .35 * z; M = np.float32([[cz, 0, 540 - (1600 + (x - 540) * .25) * cz], [0, cz, 960 + (3760 - y) * z * .82 - 1900 * cz]]); c = cv2.warpAffine(CT, M, (1080, 1920), flags=cv2.INTER_AREA if cz < 1 else cv2.INTER_LINEAR); im = im * (1 - c[:, :, 3:]) + c[:, :, :3]
        gy = int(np.clip(960 + (3900 - y) * z, 0, 1920)); im[gy:] = np.float32([.020, .014, .016])
        g = W2A(K, -540, -900); fl = cv2.INTER_AREA if z / K < .8 else cv2.INTER_CUBIC; src = (A, AL)
        if z / K < .8: g2 = g.copy(); g2[:, :2] *= 2; A2, AL2, LT2 = SMALL(); wl = cv2.warpAffine(A2, g2, (1080, 1920)); al = cv2.warpAffine(AL2, g2, (1080, 1920)); lt = cv2.warpAffine(LT2, g2, (1080, 1920))
        else: wl = cv2.warpAffine(A, g, (1080, 1920), flags=cv2.INTER_CUBIC if n == 1 else cv2.INTER_LINEAR); al = cv2.warpAffine(AL, g, (1080, 1920)); lt = cv2.warpAffine(LT, g, (1080, 1920))
        g8 = g.copy(); g8[:, :2] *= 8; li = cv2.warpAffine(lm, g8, (1080, 1920)); im = im * (1 - al[..., None]) + wl * (1 + li[..., None] * np.float32([1.2, 2.6, 4.2])) + np.minimum(lt, .5) * np.clip(li * 1.3, 0, 1)[..., None] * .55
        for s, (wx, wy) in enumerate(WIN):
            X0, Y0 = 540 + (wx - x) * z, 960 + (wy - y) * z
            if Y0 > 1960 or Y0 + 420 * z < -40 or X0 > 1100 or X0 + 480 * z < -20: continue
            p = P[s]; px = np.clip((wx + 240 - x) * .022, -14, 14); M = np.float32([[z / 2, 0, X0 + px * z], [0, z / 2, Y0]]); T_, NN = TX[s], NM[s]
            if z < .8: T_, NN = TS[s], NS[s]; M[:, :2] *= 4
            bx = [int(v) for v in (max(0, X0 - 2), max(0, Y0 - 2), min(1080, X0 + 480 * z + 3), min(1920, Y0 + 400 * z + 3))]
            if bx[2] <= bx[0] or bx[3] <= bx[1]: continue
            Mo = M - np.float32([[0, 0, bx[0]], [0, 0, bx[1]]]); sz = (bx[2] - bx[0], bx[3] - bx[1]); rm = cv2.warpAffine(T_, Mo, sz, flags=cv2.INTER_LINEAR if z < 1.4 or n > 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            yy, xx = np.mgrid[bx[1]:bx[3], bx[0]:bx[2]].astype(np.float32); u = (xx - X0) / z; w = (yy - Y0) / z; e = lambda a, b, q: np.clip((q - a) * z + .5, 0, 1) * np.clip((b - q) * z + .5, 0, 1); gl = (e(9, 234, u) + e(246, 471, u)) * e(9, 291, w)
            D = im[bx[1]:bx[3], bx[0]:bx[2]]; ref = np.clip(1 - np.abs((u * .8 + w - 330 + x * .1) / 46), 0, 1) * .035; dim = rm.mean(2, keepdims=True) * np.float32([.075, .050, .048]) + .012
            D[:] = D * (1 - gl[..., None]) + gl[..., None] * (np.maximum(rm, 0) ** 1.08 * p * 1.06 + dim * (1 - min(p, 1)) + ref[..., None])
            sg = (e(6, 474, u) * e(319, 397, w))[..., None]; D[:] = D * (1 - sg) + sg * np.float32([.030, .022, .020]) * (1 + min(p, 1))
            Mn = np.float32([[M[0, 0], 0, X0 + 8 * z - bx[0]], [0, M[1, 1], Y0 + 322 * z - bx[1]]]); na = cv2.warpAffine(NN, Mn, sz); on = min(p, 1.2); col = np.float32([.62, .84, 1.0]) if s not in OFFT or t < OFFT[s] else np.float32([.2, .16, .15])
            D[:] = D * (1 - na[..., None]) + na[..., None] * col * (.16 + .92 * on); gw = cv2.GaussianBlur(na, (0, 0), max(2, 11 * z)); D += gw[..., None] * np.float32([.10, .30, .62]) * on * .55
        lz = z * 760 / 1400; Y1 = -178 - LOGO.shape[0] * 760 / 1400; M = np.float32([[lz, 0, 540 + (160 - x) * z], [0, lz, 960 + (Y1 - y) * z]])
        if M[1, 2] + LOGO.shape[0] * lz > 0 and M[1, 2] < 1920:
            vis = t > END or P2 and t < 1.6; on = ([1.05, .3, .8, .15, 0][min(max(0, int((t - .9) * 15)), 4)]) if P2 and t < 1.6 else 0 if t < END else [.0, .9, .2, .7, 1.1][min(int((t - END - .55) * 15), 4)] if t > END + .55 else 0; a = cv2.warpAffine(LOGO, M, (1080, 1920), flags=cv2.INTER_AREA); q = max(on, .16 * vis * (1 if t > END else min(1, max(0, (1.6 - t) / .4)))); im = im * (1 - a[:, :, 3:] * vis * (1 if t > END else min(1, max(0, (1.6 - t) / .4)))) + a[:, :, :3] * q
            if on: im += cv2.resize(cv2.GaussianBlur(cv2.resize(a[:, :, :3], (270, 480)), (0, 0), 16), (1080, 1920)) * .38 * on
        o = im
    ln = np.hypot(vx, vy)
    if ln > 2.5:                                                                  # a fast move smears along its own direction
        h = int(ln / 2 + 2); kn = np.zeros((2 * h + 1, 2 * h + 1), np.float32); cv2.line(kn, (int(round((h - vx / 2) * 256)), int(round((h - vy / 2) * 256))), (int(round((h + vx / 2) * 256)), int(round((h + vy / 2) * 256))), 1, 1, cv2.LINE_AA, 8); o = cv2.filter2D(o.astype(np.float32), -1, kn / kn.sum(), borderType=cv2.BORDER_REPLICATE)
    b = cv2.resize(o, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32); b = np.clip(b - .55, 0, 2); o = o + cv2.resize(cv2.GaussianBlur(b, (0, 0), 5) * .22 + cv2.GaussianBlur(b, (0, 0), 20) * .28, (1080, 1920))
    Y, X = VG; o = o * (1.05 - .34 * (((X - 540) / 720) ** 2 + ((Y - 930) / 1200) ** 2) ** 1.4)[..., None]; o = np.where(o > .8, .8 + .2 * np.tanh((o - .8) / .2), np.maximum(o, 0)).astype(np.float32)
    fade = lambda a, b, i=.22, u=.2: float(np.clip((t - a) / i, 0, 1) * np.clip((b - t) / u, 0, 1))
    if P2:
        if 1.7 < t < 5: put(o, t, f"n{8 - sum(t >= v for v in OFF)}", fade(1.7, 4.95), 14 * (1 - ease((t - 1.7) / .4)))
        for k in (0, 1):
            a = L + k * Q
            if a - .05 < t < a + Q: put(o, t, f"q{k}", fade(a - .05, a + 3.3, .16, .14)); put(o, t, f"v{k}", fade(a + 3.5, a + Q - .2, .1, .14))
    elif 1.3 < t < 7.2: put(o, t, f"n{16 - sum(t >= v for v in OFF)}", fade(1.3, 6.75), 14 * (1 - ease((t - 1.3) / .4)))
    for k in range(0 if P2 else 4):
        a = L + k * Q
        if a - .05 < t < a + Q: put(o, t, f"q{k}", fade(a - .05, a + Q - .2, .16, .14)); put(o, t, "vs", fade(a + 2.5, a + Q - .2, .1, .14))
    if t > END + .8: put(o, t, "end", fade(END + .8, 99), 16 * (1 - ease((t - END - .8) / .5)))
    r = np.random.default_rng(f); o += cv2.resize(r.normal(0, .012, (960, 540)).astype(np.float32), (1080, 1920))[..., None]
    o *= min(1, t / .3 + .05) * min(1, (DUR - t) / .45); cv2.imwrite(f"{WK}/{LF}/{f:04d}.jpg", (np.clip(o, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
def SMALL(): return A_S
def start():
    init(); global A_S, TS, NS, VG; hf = lambda v: cv2.resize(v, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); A_S = hf(A), hf(AL), hf(LT); qf = lambda v: cv2.resize(v, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); TS = [qf(v) for v in TX]; NS = [qf(v) for v in NM]; VG = np.mgrid[0:1920, 0:1080].astype(np.float32)
def mix(out):
    SR = 48000; n = int(DUR * SR); rd = lambda p, a=0: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    m = rd(f"{WK}/mus/243.mp3", float(os.environ["LIFT"]) - L)[:n].copy(); m *= .5 / np.abs(m).max(); m[-int(SR * 1.8):] *= np.linspace(1, 0, int(SR * 1.8))[:, None] ** 1.3
    def add(p, t, g, tail=1.6):
        s = rd(p); s = s / np.abs(s).max(); a = int(np.abs(s).max(1).argmax()); i = int(t * SR) - a; h = s[max(0, -i):int(a + tail * SR)][:n - max(0, i)]; m[max(0, i):max(0, i) + len(h)] += h * g
    for v in OFF: add(f"{WK}/ck/1119.mp3", v, .20, .3); add(f"{WK}/../w/sfx/n1466.mp3", v, .11, .5)
    add(f"{WK}/../w/sfx/n1466.mp3", L, .24); add(f"{WK}/../w/sfx/n1466.mp3", END + .75, .2); raw = f"{WK}/raw2.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=m.astype(np.float32).tobytes(), check=True)
    lu = float(subprocess.run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("I:", 1)[1].split("LUFS")[0])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", f"{WK}/{LF}/%04d.jpg", "-i", raw, "-af", f"volume={-15 - lu:.2f}dB,alimiter=limit=.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-maxrate", "12M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], check=True)
if __name__ == "__main__":
    if sys.argv[2] == "tex": tex(); sys.exit()
    if sys.argv[2] == "mix": mix(sys.argv[3]); sys.exit()
    os.makedirs(f"{WK}/{LF}", exist_ok=True); fr = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(N)
    with Pool(int(os.environ.get("P", 4)), start) as p: list(p.imap_unordered(one, fr, chunksize=6 if len(sys.argv) <= 3 else 1))
