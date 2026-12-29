# -*- coding: utf-8 -*-
"""EP.09 "IT'S NOT OVER": colour, the few words, the end card and the sound over ops/heist-ball3d.py's frames.
  python3 ops/heist-ball.py <frames dir> <work> still <n ...>   |   python3 ops/heist-ball.py <frames dir> <work> film <out.mp4>
Work folder: g8/c.ttf, g8/w.ttf, mus/76.mp3 (Mixkit), rw/c/*.wav (racket hits from the club's own clips)."""
import sys, os, subprocess, runpy, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC, WK = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 24
M = runpy.run_path(ROOT + "/ops/heist-ball3d.py", run_name="x"); CLK, NOUT, RUN = M["CLK"], M["NOUT"], M["RUN"]; at = lambda q: next(i for i, v in enumerate(CLK) if v >= q) / FPS
BT = 60 / 103.5; HIT = M["HITF"] / FPS; SLOW = HIT + 24 * BT; CARD = NOUT / FPS; HOLE = .42; END = CARD + HOLE + 4.5; NF = int(END * FPS); f32 = np.float32; EDGE = [0] + [c[1] / FPS for c in M["CUTS"]]
CREAM, PINK, GOLD = (246, 234, 211), (255, 79, 139), (255, 196, 92); ss = lambda x: (lambda c: c * c * (3 - 2 * c))(min(1, max(0, x)))
C = {}
def word(s, size, col, wide=False, mw=960):
    k = (s, size, col, wide)
    if k not in C:
        while True:
            f = ImageFont.truetype(f"{WK}/g8/{'w' if wide else 'c'}.ttf", size); b = f.getbbox(s)
            if b[2] - b[0] <= mw: break
            size -= 2
        im = Image.new("L", (b[2] - b[0] + 60, b[3] - b[1] + 60)); ImageDraw.Draw(im).text((30 - b[0], 30 - b[1]), s, font=f, fill=255); a = np.asarray(im, f32) / 255; C[k] = (np.dstack([a * c for c in col[::-1]]) , a, np.clip(cv2.GaussianBlur(a, (0, 0), 14) * 1.1, 0, 1))
    return C[k]
def put(im, w, cx, cy, k, left=False):
    if k <= .003: return
    c, a, sh = w; h, l = a.shape; x, y = int(cx - (30 if left else l / 2)), int(cy - h / 2); r = im[y:y + h, x:x + l]; r *= (1 - .60 * k * sh)[..., None]; r *= (1 - k * a)[..., None]; r += c * k
# a name belongs to a runner: it stands above his head and goes where he goes (moved by parts of a pixel, never re-set)
NAMES = [r[0] for r in M["RUN"]]
def spot(k, n):
    n = min(n, NOUT - 1); (sh, u), q = M["SHOT"][n], M["CLK"][n]; E, e, psi = M["view"](sh, q, u)[:3]; x, y = M["runner"](k, q)[:2]; d = (x - E[0], y - E[1], 2.02 - E[2]); f = W / 2 / math.tan(math.radians(M["LENS"][M["LN"](sh)][0]) / 2)
    a = d[0] * math.cos(psi) - d[1] * math.sin(psi); b = d[0] * math.sin(psi) + d[1] * math.cos(psi); z = b * math.sin(e) - d[2] * math.cos(e); v = b * math.cos(e) + d[2] * math.sin(e); return W / 2 + f * a / z, H / 2 - f * v / z
def tag(im, w, x, y, k):
    c, a, sh = w; h, l = a.shape; T = np.float32([[1, 0, x - l / 2], [0, 1, y - h / 2]]); g = lambda v: cv2.warpAffine(v, T, (W, H), flags=cv2.INTER_LINEAR); im *= (1 - .75 * k * g(sh))[..., None]; im *= (1 - k * g(a))[..., None]; im += g(c) * k
# words: one place, low on the left, on with the cut and off with the cut. A player is a name over a number; the rest is one short line.
_b = lambda i, n: EDGE[i] + n * BT
LINES = [(.30, HIT - .02, "", "THE LAST NIGHT."), (_b(1, .35), _b(1, 2), "", "IT LEFT THE COURT."), (_b(1, 2), _b(1, 4), "", "YOU CAN STILL RUN FOR IT."), (_b(2, .5), _b(2, 4), "", "FIVE PLAYERS. ONE BALL."), (_b(3, 0), _b(3, 2), "HAMED", "149"), (_b(3, 2), _b(3, 4), "QUSAI", "153"), (_b(3, 4), _b(3, 6), "ALMUNTASER", "161"), (_b(4, 0), _b(4, 2), "HASSAN", "187"), (_b(4, 2), _b(4, 4), "AAMIR", "189"), (_b(5, .35), _b(5, 4), "", "TWO POINTS APART."), (_b(6, 2.6), CARD, "", "WHO GETS THERE FIRST?")]
yy, xx = np.mgrid[0:H, 0:W].astype(f32); VIG = (1 - .30 * np.clip(((xx - W / 2) / W * 1.25) ** 2 + ((yy - H / 2) / H * 1.1) ** 2, 0, 1) ** 1.1)[..., None]; TOP = (.40 * np.exp(-((yy - 330) / 190) ** 2))[..., None]
RG = ((xx - W / 2) ** 2 + (yy - H * .46) ** 2) ** .5 / (W * .95)
def base(n):
    n = min(n, NOUT - 1); shot = M["SHOT"][n][0]; im = cv2.imread(f"{SRC}/{n:04d}.png"); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC).astype(f32) / 255
    m = np.clip((RG - .45) / .5, 0, 1)[..., None]; im = im * (1 - m) + cv2.GaussianBlur(im, (0, 0), 5) * m                                        # the edges of an old lens
    s = np.clip(im - .60, 0, 1); s = cv2.resize(s, (W // 4, H // 4), interpolation=cv2.INTER_AREA); im += cv2.resize(cv2.GaussianBlur(s, (0, 0), 4) * .30 + cv2.GaussianBlur(s, (0, 0), 30, sigmaY=7) * .55, (W, H)) * np.array((.70, .72, 1.0), f32)
    x = np.clip(im * dict(court=.80, roofs=.88, top=1.10).get(shot, .96), 0, None); l = (x * np.array((.11, .59, .30), f32)).sum(2, keepdims=True); x = l + (x - l) * dict(court=.80, roofs=.86).get(shot, .92); x = x / (1 + .10 * x) * 1.09
    x = np.clip(x, 0, 1) ** 1.22; lo = np.clip(1 - l * 2.2, 0, 1); hi = np.clip(l * 1.8 - .7, 0, 1); x = x + lo * np.array((.030, .014, -.004), f32) + hi * np.array((-.050, .004, .030), f32); return np.clip(x * VIG, 0, None)          # cool blacks, warm lights
def frame(n, tl=None):
    t = n / FPS if tl is None else tl; e = t >= CARD + HOLE - 1e-6
    if CARD - 1e-6 <= t and not e: return np.zeros((H, W, 3), np.uint8)
    x = base(n); x = cv2.GaussianBlur(x, (0, 0), 9) * .30 if e else x; im = np.clip(x, 0, 1) * 255
    for a, b, big, sm in LINES:
        if a - 1e-6 <= t < b - 1e-6 and not e:
            k = min(1, (t - a) * FPS / 3 + .34); d = (1 - k) * 16
            if big: X_, Y_ = spot(NAMES.index(big), n); N_, P_ = word(big, 70, GOLD), word(sm, 150, CREAM); hw = max(N_[1].shape[1], P_[1].shape[1]) / 2 + 24; X_ = min(max(X_, hw), W - hw); tag(im, P_, X_, Y_ - 70 + d, k); tag(im, N_, X_, Y_ - 178 + d, k)
            else: put(im, word(sm, 104, CREAM, mw=900), 84, 1450 + d, k, True)
    if e:
        q = t - CARD - HOLE; L = C.setdefault("logo", cv2.resize(cv2.imread(ROOT + "/brand/heist/heist-logo.png", -1).astype(f32), (700, int(700 * 491 / 715)), interpolation=cv2.INTER_AREA)); h, w = L.shape[:2]; a = L[..., 3:] / 255; r = im[420:420 + h, 190:190 + w]; r *= 1 - a; r += L[..., :3] * a
        for i, (s, z, c, y) in enumerate((("TONIGHT 5:30 PM", 150, CREAM, 1060), ("THE BIG SCORE. DOUBLE POINTS.", 78, GOLD, 1188), ("URBAN PLAYGROUND, AL HAIL NORTH", 54, CREAM, 1300), ("Map data: OpenStreetMap contributors, Microsoft", 26, CREAM, 1470))): q >= (2 * BT, 2 * BT, 4 * BT, 4 * BT)[i] - 1e-6 and put(im, word(s, z, c), W / 2, y, .5 if i == 3 else 1)
        im *= 1 - ss((t - END + .4) / .36)
    g = np.random.default_rng(n).normal(0, 1, (H * 2 // 3, W * 2 // 3)).astype(f32); g = cv2.GaussianBlur(cv2.resize(g, (W, H)), (0, 0), .7) * 7.5; w_ = (1 - np.abs(im.mean(2) / 255 - .35)).clip(.25, 1); return np.clip(im + (g * w_)[..., None], 0, 255).astype(np.uint8)
def job(n): cv2.imwrite(f"{WK}/bl/f/{n:04d}.jpg", frame(n), [1, 95])
def mix(out):
    SR = 48000; ld = lambda p, af="": np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", p, "-af", f"aresample={SR}" + af, "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).astype(np.float64); N = int(END * SR); mu = ld(f"{WK}/mus/76.mp3"); x = np.zeros((N, 2)); G0 = 20.62
    def seg(t0, t1, m0, g=1., fi=.03, fo=.03): a, e = int(max(0, t0) * SR), min(N, int(t1 * SR)); n = e - a; q = mu[int((m0 + max(0, t0) - t0) * SR):][:n].copy(); n = len(q); w = np.ones(n); i, o = int(fi * SR), int(fo * SR); w[:i] *= np.linspace(0, 1, i); w[-o:] *= np.linspace(1, 0, o); x[a:a + n] += q * w[:, None] * g
    seg(0, HIT, G0 - HIT, 1.0, .25); seg(HIT, SLOW, G0 + 40 * BT, 1.); seg(SLOW, CARD, G0 - (CARD - SLOW), 1.35, .4, .012); seg(CARD + HOLE, END, 91.43, 1.)       # it stops dead with the picture, a breath of nothing, then the last hit with the logo
    p = sorted(os.listdir(f"{WK}/rw/c")); p = next(f for f in p if f.endswith(".wav")); q = ld(f"{WK}/rw/c/{p}", ",highpass=f=120,lowpass=f=7000"); m = np.abs(q).max(1); j = int(np.argmax(m)); q = q[max(0, j - 480):j + int(.45 * SR)]; q = q * np.r_[np.linspace(0, 1, 240), np.exp(-np.arange(len(q) - 240) / (.14 * SR))][:, None] / m.max() * .75; i = int(HIT * SR) - 480; x[i:i + len(q)] += q
    x *= (1 - np.clip((np.arange(N) / SR - END + .7) / .68, 0, 1))[:, None]; raw = f"{WK}/bl/raw.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0]); print("raw", lu)
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{WK}/bl/f/%04d.jpg", "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.82:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out])
if __name__ == "__main__":
    cv2.setNumThreads(1); os.makedirs(f"{WK}/bl/f", exist_ok=True)
    if sys.argv[3] == "still":
        for n in sys.argv[4:]: n, _, t = n.partition(":"); cv2.imwrite(f"{WK}/bl/s{n}{t}.jpg", frame(int(n), float(t) if t else None), [1, 95])
    else:
        miss = [f for f in range(NOUT) if not os.path.exists(f"{SRC}/{f:04d}.png")]; assert not miss, f"{len(miss)} frames missing"
        with Pool(4) as P: P.map(job, range(NF), chunksize=8)
        mix(sys.argv[4]); print("ok", END)
