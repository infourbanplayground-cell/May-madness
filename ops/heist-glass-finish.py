#!/usr/bin/env python3
"""The Last Glass: grade, words and sound on the frames of ops/heist-glass-film.py.   python3 ops/heist-glass-finish.py <work> <3D frames> <out dir> TONIGHT|WEDNESDAY [n,n] ; ... mix out.mp4
<work>: c.ttf w.ttf, ../mus/76.mp3 (Mixkit "Epic Games"), ../gs/759.mp3 (Mixkit "Glass break with hammer thud"), 172.mp3 ("Sweeping glass debris"), 2936.mp3 ("Wine glass clink")"""
import os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(1)
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; exec(open(R + "ops/heist_glass_cut.py").read()); WK, IN, OUT, DAY = sys.argv[1:5]; W, H = 1080, 1920; CREAM, GOLD = (250, 242, 228), (255, 204, 98); f32 = np.float32; NF = int(FILM * FPS)
PAIRS = ["HASSAN & AAMIR", "OMER & QUSAI", "MAHDI & HUSAM", "HASSAN & MOHAMMED", "ALMUNTASER & SAID", "KHALIL & MAHDI", "HASSAN & AHMED", "AAMIR & NABEEL"]; NUM = "ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT".split(); ss = lambda x: (lambda v: v * v * (3 - 2 * v))(np.clip(x, 0, 1))
def words(L, maxw=900):
    """Set once at full size with its shadow, then only moved: premultiplied BGRA."""
    t = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(t)
    for s, f, z, y, col, tr in L:
        while 1:
            q = ImageFont.truetype(f"{WK}/{f}.ttf", z); w = sum(q.getlength(c) + tr * z for c in s) - tr * z
            if w <= maxw: break
            z -= 2
        x = (W - w) / 2
        for c in s: g.text((x, y), c, col, q, anchor="lm"); x += q.getlength(c) + tr * z
    a = np.asarray(t).astype(f32); al = a[..., 3] / 255; sh = np.clip(cv2.GaussianBlur(al, (0, 0), 18) * 1.5, 0, .82); A = al + sh * (1 - al); return np.dstack([a[..., 2::-1] * al[..., None], A]).astype(f32)
def put(im, p, a, dy=0.):
    if a <= 0: return im
    if dy: p = cv2.warpAffine(p, f32([[1, 0, 0], [0, 1, dy]]), (W, H))
    return im * (1 - p[..., 3:] * a) + p[..., :3] * a
def start():
    global T, GR, VIG, LOGO
    T = {"o": words([("EIGHT NIGHTS", "c", 128, 1500, CREAM, 0)]), "q1": words([("WHOSE PICTURE", "c", 104, 610, CREAM, 0)], 640), "q2": words([("GOES HERE?", "c", 104, 715, CREAM, 0)], 640)}
    for k in range(8): T[k] = words([("NIGHT " + NUM[k], "w", 42, 1452, GOLD, .14), (PAIRS[k], "c", 112, 1540, CREAM, 0)])
    T["day"] = words([(DAY, "c", 260, 800, CREAM, 0)], 920); T["end"] = words([("EP.09  ·  THE BIG SCORE", "w", 54, 985, GOLD, .05), ("THE LAST NIGHT  ·  DOUBLE POINTS", "w", 44, 1070, CREAM, .05), ("WED 30 DEC  ·  5:30 PM", "w", 54, 1165, CREAM, .05), ("URBAN PLAYGROUND, AL HAIL NORTH", "w", 38, 1245, CREAM, .08)])
    lo = Image.open(R + "brand/heist/heist-logo.png").convert("RGBA"); lo = lo.resize((400, int(400 * lo.height / lo.width)), Image.LANCZOS); c = Image.new("RGBA", (W, H)); c.paste(lo, ((W - 400) // 2, 330)); a = np.asarray(c).astype(f32); al = a[..., 3:] / 255; LOGO = np.dstack([a[..., 2::-1] * al, al]); y, x = np.mgrid[0:H, 0:W].astype(f32); VIG = (1 - .60 * (((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2))[..., None]; GR = [np.random.default_rng(j).normal(0, 2.6, (H, W, 1)).astype(f32) for j in range(6)]
def one(i):
    t = i / FPS; j = min(i, N3D - 1); a = cv2.resize(cv2.imread(f"{IN}/{j:04d}.png"), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(f32); a = np.clip(a, 0, 255); s = cv2.resize(a, (270, 480), interpolation=cv2.INTER_AREA); hi = np.clip(s - 150, 0, 105) * 1.6; a += cv2.resize(sum(cv2.GaussianBlur(hi, (0, 0), q) * k for q, k in ((1.6, .22), (7, .24), (24, .28))), (W, H)); a += (a - cv2.GaussianBlur(a, (0, 0), 1.4)) * .35; a = 255 * np.clip(a / 255, 0, 1) ** .93 * VIG
    if t < END:
        a = put(a, T["o"], ss((t - .12) / .25) * (1 - ss((t - HIT[0] + .12) / .12)), 8 * (1 - ss(t / 1.2)))
        for k in range(8): t0 = HIT[k] + ((1.0 if k == 0 else .60 if k == 3 else .34)); a = put(a, T[k], ss((t - t0) / .16) * (1 - ss((t - HIT[k + 1] + .02) / .09)), 9 * (1 - ss((t - t0) / .5)))
        a = put(a, T["q1"], ss((t - HIT[8] - 1.1) / .4)); a = put(a, T["q2"], ss((t - HIT[8] - 1.75) / .4))
    else:
        u = t - END; z = 1.02 + .010 * u; a = cv2.warpAffine(cv2.GaussianBlur(a, (0, 0), 3), f32([[z, 0, W / 2 * (1 - z)], [0, z, 1150 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE) * .34; a = put(a, LOGO, ss(u / .25)); a = put(a, T["day"], ss((u + .05) / .08)); a = put(a, T["end"], ss((u - BT * .8) / .25), 8 * (1 - ss((u - BT * .8) / .5))); a *= 1 - ss((t - FILM + .35) / .33)
    a = a / (1 + np.maximum(0, a - 238) / 420) + GR[i % 6]; a *= ss((t + .05) / .15); cv2.imwrite(f"{OUT}/{i:04d}.jpg", np.clip(a, 0, 255).astype(np.uint8), [1, 95])
def mix(out):
    SR = 48000; ld = lambda p, r=1.: np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", p, "-af", f"aresample={SR},asetrate={int(SR * r)},aresample={SR}", "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).copy()
    N = int(FILM * SR); mu = ld(f"{WK}/../mus/76.mp3"); m = np.zeros((N, 2), f32); fx = np.zeros((N, 2), f32); tt = np.arange(N) / SR
    def add(d, t, a, g): i = int(t * SR); n = min(len(a), N - i); d[i:i + n] += a[:n] * g
    off = 20.62 - HIT[3]; a = mu[int(off * SR):][:int(28 * BT * SR)].copy(); q = np.arange(len(a)) / SR; a *= (np.clip(q / .08, 0, 1) * (1 - ss((q - HIT[8] - .55) / .75)))[:, None]; add(m, 0, a, 1.); add(m, END, mu[int(92.50 * SR):], 1.)
    GL = [ld(f"{WK}/../gs/759.mp3", r) for r in (1., .93, .86, 1.05, .97, 1.08, .92, .84)]; [add(fx, HIT[k + 1] - .02, GL[k], .20 + .012 * k) for k in range(8)]; de = ld(f"{WK}/../gs/172.mp3"); add(fx, HIT[8] + .75, de, .16); add(fx, TOUCH - .01, ld(f"{WK}/../gs/2936.mp3"), .42); add(fx, TOUCH + .02, ld(f"{WK}/../gs/172.mp3", 1.5)[:int(.5 * SR)], .22)
    if os.path.exists(f"{WK}/../gs/racket.mp3"): add(fx, HIT[0] - .01, ld(f"{WK}/../gs/racket.mp3"), .5)
    x = m + fx; x *= (1 - ss((tt - FILM + .5) / .48))[:, None]; raw = f"{WK}/raw-lg.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True)
    run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0])
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{OUT}/%04d.jpg", "-i", raw, "-af", f"volume={-15 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "9M", "-bufsize", "16M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out])
if __name__ == "__main__":
    if len(sys.argv) > 6 and sys.argv[5] == "mix": mix(sys.argv[6]); sys.exit()
    os.makedirs(OUT, exist_ok=True); fr = [int(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(NF)
    with Pool(4, start) as p: list(p.imap_unordered(one, fr, chunksize=1 if len(sys.argv) > 5 else 8))
