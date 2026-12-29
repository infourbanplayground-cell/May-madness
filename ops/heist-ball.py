# -*- coding: utf-8 -*-
"""EP.09 "IT'S NOT OVER": colour, the few words, the end card and the sound over ops/heist-ball3d.py's frames.
  python3 ops/heist-ball.py <frames dir> <work> still <n ...>   |   python3 ops/heist-ball.py <frames dir> <work> film <out.mp4>
Work folder: g8/c.ttf, g8/w.ttf, mus/76.mp3 (Mixkit), rw/c/*.wav (racket hits from the club's own clips)."""
import sys, os, subprocess, runpy, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC, WK = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 24
M = runpy.run_path(ROOT + "/ops/heist-ball3d.py", run_name="x"); CLK, NOUT, RUN = M["CLK"], M["NOUT"], M["RUN"]; at = lambda q: next(i for i, v in enumerate(CLK) if v >= q) / FPS
BT = 60 / 103.5; HIT = at(1.0); SLOW = HIT + 18 * BT; CARD = NOUT / FPS; END = CARD + 4.6; NF = int(END * FPS); f32 = np.float32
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
def put(im, w, cx, cy, k):
    if k <= .003: return
    c, a, sh = w; h, l = a.shape; x, y = int(cx - l / 2), int(cy - h / 2); r = im[y:y + h, x:x + l]; r *= (1 - .55 * k * sh)[..., None]; r *= (1 - k * a)[..., None]; r += c * k
fade = lambda t, a, b, d=.28: ss((t - a) / d) * (1 - ss((t - b) / d))
T_ = {n: v for n, v in (("fly", HIT + 1.05), ("hamed", at(4.65)), ("qusai", at(5.6)), ("mun", at(6.55)), ("gap", at(7.7)), ("has", at(9.0)), ("aam", at(10.1)), ("out", at(11.2)))}
LINES = [(.15, HIT - .1, "TONIGHT", "THE LAST NIGHT OF MUSCAT HEIST"), (T_["fly"], T_["hamed"] - .35, "IT LEFT THE COURT.", "IN PADEL, YOU CAN STILL RUN FOR IT."), (T_["hamed"], T_["qusai"] - .1, "HAMED", "149 POINTS"), (T_["qusai"], T_["mun"] - .1, "QUSAI", "153 POINTS"), (T_["mun"], T_["gap"], "ALMUNTASER", "161 POINTS"), (T_["has"], T_["aam"] - .1, "HASSAN", "187 POINTS"), (T_["aam"], T_["out"], "AAMIR", "189 POINTS"), (SLOW + .5, SLOW + 2.6, "TWO POINTS APART", "ONE NIGHT LEFT"), (SLOW + 3.0, CARD + 9, "WHO GETS THERE FIRST?", "")]
yy, xx = np.mgrid[0:H, 0:W].astype(f32); VIG = (1 - .30 * np.clip(((xx - W / 2) / W * 1.25) ** 2 + ((yy - H / 2) / H * 1.1) ** 2, 0, 1) ** 1.1)[..., None]; TOP = (.40 * np.exp(-((yy - 330) / 190) ** 2))[..., None]
def base(n):
    im = cv2.imread(f"{SRC}/{min(n, NOUT - 1):04d}.png"); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(f32); im += .45 * (im - cv2.GaussianBlur(im, (0, 0), 1.6)); x = np.clip(im / 255, 0, 1)
    s = cv2.resize(np.clip(x - .62, 0, 1), (W // 4, H // 4), interpolation=cv2.INTER_AREA); x += cv2.resize(cv2.GaussianBlur(s, (0, 0), 5) * .5 + cv2.GaussianBlur(s, (0, 0), 26) * .9, (W, H)) * np.array((.55, .78, 1.1), f32)      # light spills off what is bright
    l = x.mean(2, keepdims=True); x = l + (x - l) * 1.05; x = x * (1 + (l - .45) * np.array((-.16, -.01, .13), f32)); x = np.clip(x, 0, None); return x ** 1.10 * 1.04 * VIG
def frame(n, tl=None):
    t = n / FPS if tl is None else tl; x = base(n); k = max([fade(t, a, b) for a, b, *_ in LINES[:-1]] + [fade(t, *LINES[-1][:2])]); e = ss((t - CARD) / .5); x *= 1 - TOP * k * (1 - e)
    if e: x = cv2.GaussianBlur(x, (0, 0), .1 + 9 * e) * (1 - .66 * e)
    im = np.clip(x, 0, 1) * 255
    for a, b, big, sm in LINES:
        q = fade(t, a, b) * (1 - ss((t - CARD + .02) / .2))
        if q > .003: put(im, word(big, 128, CREAM), W / 2, 330, q); sm and put(im, word(sm, 58, GOLD), W / 2, 436, q)
    if e:
        L = C.setdefault("logo", cv2.resize(cv2.imread(ROOT + "/brand/heist/heist-logo.png", -1).astype(f32), (640, int(640 * 491 / 715)), interpolation=cv2.INTER_AREA)); h, w = L.shape[:2]; k = ss((t - CARD - .1) / .4); a = L[..., 3:] / 255 * k; r = im[380:380 + h, 220:220 + w]; r *= 1 - a; r += L[..., :3] * a
        for i, (s, z, c, y) in enumerate((("TONIGHT 5:30 PM", 150, CREAM, 980), ("THE BIG SCORE. DOUBLE POINTS.", 78, PINK, 1110), ("URBAN PLAYGROUND, AL HAIL NORTH", 54, CREAM, 1240), ("heist.urbanpadel.om", 48, CREAM, 1316), ("Map data: OpenStreetMap contributors, Microsoft", 26, CREAM, 1470))): put(im, word(s, z, c), W / 2, y, ss((t - CARD - .35 - .16 * i) / .35) * (.55 if i == 4 else 1))
    im *= 1 - ss((t - END + .55) / .5); g = np.random.default_rng(n).normal(0, 2.6, (H // 2, W // 2, 1)).astype(f32); return np.clip(im + cv2.resize(g, (W, H))[..., None], 0, 255).astype(np.uint8)
def job(n): cv2.imwrite(f"{WK}/bl/f/{n:04d}.jpg", frame(n), [1, 95])
def mix(out):
    SR = 48000; ld = lambda p, af="": np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", p, "-af", f"aresample={SR}" + af, "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).astype(np.float64); N = int(END * SR); mu = ld(f"{WK}/mus/76.mp3"); x = np.zeros((N, 2)); G0 = 20.62
    def seg(t0, t1, m0, g=1., fi=.03, fo=.03): a, e = int(max(0, t0) * SR), min(N, int(t1 * SR)); n = e - a; q = mu[int((m0 + max(0, t0) - t0) * SR):][:n].copy(); n = len(q); w = np.ones(n); i, o = int(fi * SR), int(fo * SR); w[:i] *= np.linspace(0, 1, i); w[-o:] *= np.linspace(1, 0, o); x[a:a + n] += q * w[:, None] * g
    seg(0, HIT, G0 - HIT, 1.1, .25); seg(HIT, SLOW, G0 + 40 * BT, 1.); seg(SLOW, CARD, G0 - (CARD - SLOW), 1.35, .5, .05); seg(CARD, END, 91.43, 1.)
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
