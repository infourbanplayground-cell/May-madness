#!/usr/bin/env python3
"""EP.09, THE VAULT part 2, THE CHAIR (second cut): one move through the vault door to a chair with its back to us; it turns, nobody; the five who want it, a bar each, then their eyes, faster; quiet; one sits down;
and we are thrown back out, the door slams on the track's last hits: the rest get locked out.  python3 ops/heist-chair.py <work> <clips> <door frames> <out dir> [n,n] ; ... mix out.mp4
<clips>/1..5/%04d.png = the owner's five moving clips (24 fps); <door>/in, /out = ops/heist-chair-door.py (see-through); pictures in brand/heist/nights/ep09/vault-part-2/art. Aamir (a minor) is the owner's picture unchanged, only the camera moves.
Music: "Achilles", Kevin MacLeod (incompetech.com), CC BY 4.0: THE CREDIT GOES IN THE CAPTION."""
import os, subprocess, sys, math
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; sys.path.insert(0, R + "ops"); from heist_chair_cut import *
WK, CL, DOOR, DST = sys.argv[1:5]; W, H, FPS = 1080, 1920, 24; f32 = np.float32; BT = .526
ART = R + "brand/heist/nights/ep09/vault-part-2/art/"; CREAM, GOLD = (250, 242, 228), (255, 204, 98); ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); C = lambda r, g, b: f32((b, g, r))
M0 = 19.45; TURN = 88; T1 = 27.21 - M0; T0 = T1 - TURN / FPS; BAR = lambda n: T1 + n * 4 * BT      # the drop: the chair faces us
MEN = [("HAMED", 149, "2", 44), ("QUSAI", 153, "3", 60), ("ALMUNTASER", 161, "4", 56), ("HASSAN", 187, "5", 24), ("AAMIR", 189, None, 0)]
EYES = [("03-hamed", 686, 780), ("04-qusai", 456, 852), ("05-almuntaser", 411, 936), ("06-hassan", 538, 800), ("08-vault-man", 401, 852)]; EB = [0, 1, 2, 3, 5, 8]      # beats
E0 = BAR(6); Q0 = E0 + 8 * BT; YANK = Q0 + 2.55; HIT, BOLTS = YANK + SLAM, YANK + BOLT; CARD = BOLTS + 1.75; END = CARD + 3.5; NF = int(END * FPS)
yy, xx = np.mgrid[0:H, 0:W].astype(f32); VIG = (1 - .28 * np.clip(((xx - W / 2) / W * 1.2) ** 2 + ((yy - H / 2) / H * 1.1) ** 2, 0, 1))[..., None]
def words(rows, mw=950):
    c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32)
    for s, f, z, y, col in rows:
        while True:
            ft = ImageFont.truetype(f"{WK}/{f}.ttf", z); b = ft.getbbox(s)
            if b[2] - b[0] <= mw: break
            z -= 2
        im = Image.new("L", (W, H)); ImageDraw.Draw(im).text(((W - b[2] - b[0]) / 2, y - (b[1] + b[3]) / 2), s, font=ft, fill=255); m = np.asarray(im, f32) / 255; a = np.maximum(a, m); c = c * (1 - m[..., None]) + f32(col[::-1]) / 255 * m[..., None]
    return c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 16) * 1.2, 0, 1)
def put(o, w, k, dy=0.):
    if k <= .003: return o
    c, a, sh = w
    if dy: M = f32([[1, 0, 0], [0, 1, dy]]); c, a, sh = (cv2.warpAffine(v, M, (W, H)) for v in (c, a, sh))
    return (o * (1 - .6 * k * sh)[..., None]) * (1 - k * a)[..., None] + c * k
def rd(p):
    a = cv2.imread(p); up = a.shape[1] < W; a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4 if up else cv2.INTER_AREA).astype(f32) / 255
    return np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), 2.2)) * (.55 if up else .15), 0, 1)
def cam(a, z, cx, cy): return cv2.warpAffine(a, f32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def start():
    global T, LOGO, P1, P2, P8, GR, EY
    cv2.setNumThreads(1); P1, P2, P8 = (rd(ART + n) for n in ("01-chair-from-behind.jpg", "02-chair-from-front-empty.jpg", "08-vault-man.jpg")); g = np.random.default_rng(9); GR = [cv2.GaussianBlur(cv2.resize(g.normal(0, 1, (H * 2 // 3, W * 2 // 3)).astype(f32), (W, H)), (0, 0), .7)[..., None] * .015 for _ in range(7)]
    EY = [cv2.imread(ART + n + ".jpg").astype(f32) / 255 for n, _, _ in EYES]; T = {n: words([(n, "c", 210, 245, CREAM), (f"{p} POINTS", "c", 96, 392, GOLD)], 880) for n, p, *_ in MEN}
    T.update(who=words([("WHO'S IN THE CHAIR?", "c", 150, 360, CREAM)]), no=words([("NOBODY. YET.", "c", 190, 360, CREAM)]), two=words([("2 POINTS APART.", "c", 190, 300, CREAM)]), one=words([("ONE SITS DOWN.", "c", 200, 400, CREAM)]), rest=words([("THE REST GET", "c", 170, 260, CREAM), ("LOCKED OUT.", "c", 230, 425, GOLD)]))
    T["e1"] = words([("THE BIG SCORE", "c", 190, 1330, CREAM), ("LAST NIGHT. DOUBLE POINTS.", "c", 78, 1465, CREAM)]); T["e2"] = words([("TONIGHT, 5:30 PM", "c", 130, 1590, GOLD), ("URBAN PLAYGROUND, AL HAIL NORTH", "w", 36, 1690, CREAM)])
    L = cv2.imread(R + "brand/heist/heist-logo.png", -1).astype(f32) / 255; L = cv2.resize(L, (620, int(620 * L.shape[0] / L.shape[1])), interpolation=cv2.INTER_AREA); c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32); h = L.shape[0]; c[200:200 + h, 230:850], a[200:200 + h, 230:850] = L[..., :3] * L[..., 3:], L[..., 3]; LOGO = (c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 16), 0, 1))
def room(d, k, n, a, t, dim=1.):
    """the 3D door frame over the painted room, both seen by the same camera"""
    y = (inn if d == "in" else out)(t)[0]; z = depth(y); b = cv2.warpAffine(a, f32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    q = cv2.imread(f"{DOOR}/{d}/{min(n - 1, k):04d}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; q = np.clip(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); s = np.clip(q[..., :3] + (q[..., :3] - cv2.GaussianBlur(q[..., :3], (0, 0), 1.6)) * .45, 0, 1); return s + b * dim * (1 - q[..., 3:])
# ---- THE FLIGHT (third cut, owner: "the zoom image changing is too shallow"): chair, five men, five faces are eleven stations down ONE line. Each is a person a step ahead of his room; the camera never stops,
# drifts closer while the name is up, then steps round him and flies on, and the next one is already there, small and dark, deeper in the vault.
ARR = [BAR(1 + j) for j in range(5)] + [E0 + b * BT for b in EB[:5]]; DUR = [.86] + [.80] * 4 + [.62] + [.42] * 4; ENDS = [a + (.14 if j < 5 else .09) for j, a in enumerate(ARR)]; RATE, LEN, NEAR = .17, 2.9, 3.0; VPY = 620; FLY = ENDS[0] - DUR[0]
pos = lambda t: RATE * t + sum(LEN * s5((t - e + d) / d) for e, d in zip(ENDS, DUR)); ST = [pos(FLY)] + [pos(e) - .02 for e in ENDS]; OWN = [(540, 1100), (690, 330), (470, 830), (430, 960), (540, 900), (430, 830)] + [(540, 1000)] * 5; SIDE = [1, 1, -1, 1, -1, 1, 1, -1, 1, -1, 1]; MT = os.environ.get("MATTES", f"{CL}/../m")
def matte(k): m = cv2.imread(f"{MT}/{k}.png", 0).astype(f32) / 255; return m
_c = {}
def station(j, t):
    """picture, person's cut-out and the room without him, as station j looks at time t"""
    if j == 0: c, k = "1", min(120, int(round((t - T0) * FPS)) + 1); key = (0, min(k, 120))
    elif j < 6: c, f0 = MEN[j - 1][2:]; k = min(120 if c != "2" else 112, max(f0 - 13 if c else 0, f0 + int(round((t - ARR[j - 1]) * FPS)) + 1)) if c else 0; key = (j, k)
    else: key = (j, 0)
    if key in _c: return _c[key]
    if j == 0: a = rd(f"{CL}/1/{k:04d}.png"); m = matte(f"1-{max(119, k):04d}"); q = cv2.morphologyEx((m > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8)); cs, _ = cv2.findContours(q, 0, 2); q = cv2.drawContours(np.zeros_like(q), [max(cs, key=cv2.contourArea)], -1, 1, -1); m = cv2.GaussianBlur(q.astype(f32), (0, 0), 1.2)
    elif j < 6 and c: a = rd(f"{CL}/{c}/{k:04d}.png"); m = matte(f"{c}-{k:04d}")
    elif j == 5: a, m = P8, matte("08-vault-man")
    else:
        n, x, y = EYES[j - 6]; q = 1152 / 1080; s_ = W / (1152 / (2.35 if j == 6 else 3.45)); A = f32([[s_, 0, 540 - x * q * s_], [0, s_, (965 if j == 10 else 900) - y * q * s_]]); a = cv2.warpAffine(EY[j - 6], A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); a = np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), 2.4)) * .45, 0, 1); e = EY[j - 6].shape; m = cv2.warpAffine(cv2.resize(matte(n), (e[1], e[0]), interpolation=cv2.INTER_CUBIC), A, (W, H), borderMode=cv2.BORDER_REPLICATE)
    if j == 0 or j == 5 : z, cx, cy = (1 + .045 + .13 * float(ss((FLY - T1) / 2.4)), 540, 1180) if j == 0 else (1.08, 470, 760)
    else: z = 1
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC) if m.shape != (H, W) else m
    if z != 1: a, m = cam(a, z, cx, cy), cam(m, z, cx, cy)
    m = np.clip((m - .12) / .8, 0, 1); q = cv2.resize(m, (216, 384), interpolation=cv2.INTER_AREA); q = cv2.copyMakeBorder(q, 60, 60, 60, 60, cv2.BORDER_REPLICATE); q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))[60:-60, 60:-60]; m = np.maximum(m, cv2.resize(cv2.GaussianBlur(cv2.erode(q, np.ones((3, 3))), (0, 0), 1), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)); w, h = 180, 320; hole = cv2.dilate((cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA) > .04).astype(np.uint8), np.ones((9, 9), np.uint8)); sm = (np.clip(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA), 0, 1) * 255).astype(np.uint8); f = cv2.GaussianBlur(cv2.inpaint(sm, hole, 4, cv2.INPAINT_TELEA).astype(f32) / 255, (0, 0), 2.2); f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC); hm = np.clip(cv2.GaussianBlur(cv2.resize(hole.astype(f32), (W, H)), (0, 0), 9) * 1.25, 0, 1)[..., None]
    if len(_c) > 5: _c.pop(next(iter(_c)))
    _c[key] = (np.clip(a, 0, 1) * m[..., None], m, a * (1 - hm) + f * hm * (.42 if j < 6 else .75), a); return _c[key]
FEA = None
def flight(t):
    global FEA
    if FEA is None: FEA = (1 - ss((np.sqrt(((xx - 540) / 540) ** 2 + ((yy - 960) / 960) ** 2) - .50) / .50)).astype(f32)
    P = pos(t); X = 0.; o = np.zeros((H, W, 3), f32); live = [j for j in range(11) if -2.95 < P - ST[j] < 2.85]
    for j in live: c = P - ST[j]; X += SIDE[j] * 330 * float(ss((c - .22) / .5) * (1 - ss((c - .95) / 1.2))) * (j < 10)
    def lay(img, s, dx, br, dy=0.): return cv2.warpAffine(img, f32([[s, 0, 540 * (1 - s) + dx], [0, s, VPY * (1 - s) + dy]]), (W, H), flags=cv2.INTER_LINEAR if s < 1.02 else cv2.INTER_CUBIC, borderMode=br)
    for j in live:                                   # nearest station first in the list: its room, then the deeper picture inside it; people last, far to near
        c = P - ST[j]; pic, m, bg, a0 = station(j, t); g = float(ss((c - .30) / .16)); bg = a0 if g <= 0 else bg if g >= 1 else a0 * (1 - g) + bg * g; sb = 1.04 * NEAR / (NEAR - c) if j else NEAR / (NEAR - c); f = float((lo := .34 if j < 6 else .62) + (1.10 - lo) * ss((c + 2.0) / 1.9)) if j else 1.10; b = lay(bg, sb, X / (NEAR - c), cv2.BORDER_REFLECT) * f; k = float(1 - ss((c + .75) / .5)) if j else 0
        a = 1 if k <= 0 else 1 - k * (1 - cv2.warpAffine(FEA, f32([[sb, 0, 540 * (1 - sb) + X / (NEAR - c)], [0, sb, VPY * (1 - sb)]]), (W, H)))[..., None]; a = a * float(ss((c + 2.95) / .5)) if j else a; o = o * (1 - a) + b * a
    for j in reversed(live):
        c = P - ST[j]
        if 1 <= j < 6 and -.6 < c < .8: w = T[MEN[j - 1][0]]; s = 1 / (1 - c / 3.2); q = float(ss((c + .55) / .35) * (1 - ss((c - .42) / .3))); C_, A_, S_ = (cv2.warpAffine(v, f32([[s, 0, 540 * (1 - s)], [0, s, 340 * (1 - s)]]), (W, H)) for v in w); o = (o * (1 - .78 * q * np.clip(S_ * 1.5, 0, 1))[..., None]) * (1 - q * A_)[..., None] + C_ * q
        if c > .9: continue
        if c <= 0: continue                         # still far: he and his room are one picture
        pic, m, bg, a0 = station(j, t); b_ = (1.04 if j else 1) * NEAR / (NEAR - c); g = (1 / (1 - c)) / (NEAR / (NEAR - c)); u_, v_ = OWN[j]; s = b_ * g; ex, ey = b_ * u_ * (1 - g), b_ * v_ * (1 - g) + VPY * (1 - b_) - VPY * (1 - s); ex += 540 * (1 - b_) - 540 * (1 - s); f = float((lo := .34 if j < 6 else .62) + (1.10 - lo) * ss((c + 2.0) / 1.9)) if j else 1.10; k = float(ss((c + 2.95) / .5) * (1 - ss((c - .66) / .22))); dx = X / (1 - c) + ex; o = o * (1 - k * lay(m, s, dx, cv2.BORDER_CONSTANT, ey))[..., None] + lay(pic, s, dx, cv2.BORDER_CONSTANT, ey) * f * k
    return o
def fly(t):
    d = abs(pos(t + .5 / FPS) - pos(t - .5 / FPS)); n = 1 if d < .02 else int(np.clip(d * 170, 7, 33)); o = sum(flight(t + (q - (n - 1) / 2) / n * .62 / FPS) for q in range(n)) / n
    a = E0 + 3 * BT; return put(o * (1 - .25 * float(ss((t - Q0 + .32) / .3))), T["two"], float(ss((t - a - .06) / .16)), 9 * (1 - float(ss((t - a - .06) / .45)))) if t > a else o
def one(i):
    t = i / FPS; on = lambda a, b: float(ss((t - a) / .16) * (1 - ss((t - b + .10) / .10))); rise = lambda a: 9 * (1 - float(ss((t - a) / .45))); LAMP = .80
    if t < TIN: o = room("in", i, NIN, P1, t, LAMP) * float(ss((t + .15) / .3))
    elif t < FLY:                              # in the room: the same picture goes on, then the chair turns
        k = int(round((t - T0) * FPS)); a = P1 if k < 0 else rd(f"{CL}/1/{min(119, k) + 1:04d}.png"); f = float(ss(k / 5)) if 0 <= k < 5 else 1
        if f < 1: a = P1 * (1 - f) + a * f
        q = float(ss((t - T1 + .12) / .5)); z = 1 + .045 * ss((t - TIN) / (T1 - TIN)) + .13 * float(ss((t - T1) / 2.4)); o = cam(a, z, 540, 1180) * (LAMP + .30 * q)
    elif t < Q0: o = fly(t)                       # past the chair, past the five, then their faces
    elif t < YANK:                                # quiet: the chair and its lamp
        u = t - Q0; m = np.exp(-(((xx - 545) / 380) ** 2 + ((yy - 1060) / 620) ** 2) * .8)[..., None]; q = float(ss((u - .25) / .6)); v = float(ss((t - YANK + .5) / .5)); o = cam(P2, 1.10 - .10 * float(ss(u / (YANK - Q0))), 540, 1180) * (m * (1 - v) + LAMP * v) * q; o = put(o, T["one"], on(Q0 + .75, YANK - .08), rise(Q0 + .75))
    else:                                         # thrown out, the door slams, nine bolts go home
        u = t - YANK; k = int(round(u * FPS)); o = room("out", k, NOUT, P2, u, LAMP); e = float(ss((t - CARD) / .5)); o = o if u < TOUT else cam(o, 1 + .02 * (u - TOUT), 540, 860)
        for h, p in ((HIT, 15), (BOLTS, 9)):
            d = t - h
            if 0 <= d < .7: g = p * math.exp(-d * 7); o = cv2.warpAffine(o, f32([[1.02, 0, -10.8 + g * math.sin(d * 58)], [0, 1.02, -19 + g * math.cos(d * 47)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        o = o * (1 - .62 * e); o = put(o, T["rest"], on(BOLTS + .02, CARD), rise(BOLTS)); o = put(o, LOGO, float(ss((t - CARD) / .2))); o = put(o, T["e1"], float(ss((t - CARD - .15) / .2)), 9 * (1 - float(ss((t - CARD - .15) / .5)))); o = put(o, T["e2"], float(ss((t - CARD - .6) / .2))); o = o * (1 - float(ss((t - END + .45) / .4)))
    if TIN - .3 < t < T1: a0 = TIN + .02; o = put(o, T["who"], on(a0, T1 - .25), rise(a0))
    if T1 <= t < BAR(1): o = put(o, T["no"], on(T1 + .04, FLY + .22), rise(T1 + .04))
    o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{DST}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mix(out_):
    """the build under the door and the turning chair, the drop when it is empty; it stops dead for the quiet chair, and its own last hits are the door and the bolts"""
    SR = 48000; mu = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", os.environ.get("MUS", f"{WK}/../mus2/Achilles.mp3"), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).astype(np.float64); N = int(END * SR); x = np.zeros((N, 2)); t = np.arange(N) / SR
    def seg(t0, t1, m0, g=1., fi=.01, fo=.02): a, e = int(t0 * SR), min(N, int(t1 * SR)); q = mu[int(m0 * SR):][:e - a].copy(); n = len(q); w = np.ones(n); i, o = int(fi * SR), int(fo * SR); w[:i] *= np.linspace(0, 1, i); w[-o:] *= np.linspace(1, 0, o); x[a:a + n] += q * w[:, None] * g
    seg(0, Q0 + .10, M0, 1., .05, .16); seg(YANK - .02, END, 48.22)
    # the quiet: the track's own first low note, far away, so it is held breath and not a hole
    seg(Q0 + .2, YANK + .05, 52.0, 2.2, .4, .3)
    SN = f"{WK}/../v9/snd/"; low = ",lowpass=f=5200,aecho=.8:.5:70|130:.22|.12"      # part 1's own door (CC0, OpenGameArt): one slam, one set of bolts, each on a hit of the music
    def hit(p, r, g, at, af=low): q = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", SN + p, "-af", f"aresample={SR},asetrate={int(SR * r)},aresample={SR}" + af, "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2); e = np.abs(q).max(1); q = q[max(0, int(np.argmax(e > .12 * e.max())) - 60):]; q = q / (np.sqrt((q[:SR // 5] ** 2).mean()) + 1e-6) * .12; i = int(at * SR); n = min(len(q), N - i); x[i:i + n] += q[:n] * g
    hit("rpg/creak1.ogg", .42, .30, .25, ",lowpass=f=1800,aecho=.8:.6:90|170:.3|.2"); hit("imp/metal_slam_01.ogg", .55, 1.9, HIT); hit("imp/metal_close_01.ogg", .60, 1.5, BOLTS); hit("imp/metal_slam_01.ogg", .42, 1.1, BOLTS)
    x *= (1 - ss((t - END + .8) / .75))[:, None]; raw = f"{WK}/raw-chair.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0])
    print("raw", lu, "level each second", [int(round(float(20 * np.log10(np.sqrt((x[k * SR:(k + 1) * SR] ** 2).mean()) + 1e-6)))) for k in range(int(END))], dict(T1=round(T1, 2), E0=round(E0, 2), Q0=round(Q0, 2), YANK=round(YANK, 2), HIT=round(HIT, 2), BOLTS=round(BOLTS, 2), END=round(END, 2)))
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{DST}/%04d.jpg", "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out_])
if __name__ == "__main__":
    if len(sys.argv) > 6 and sys.argv[5] == "mix": mix(sys.argv[6]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr = [int(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(NF)
    with Pool(4, start) as p: list(p.imap_unordered(one, fr, chunksize=1 if len(sys.argv) > 5 else 6))
