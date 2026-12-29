#!/usr/bin/env python3
"""EP.09, The Vault: grade, words and sound on the frames of ops/heist-vault-film.py.   python3 ops/heist-vault-finish.py <work> <3D frames> <out dir> TONIGHT|WEDNESDAY [n,n] ; ... mix out.mp4
<work>: c.ttf w.ttf, ../mus/76.mp3 (Mixkit "Epic Games"), ../v9/snd/{rpg,imp} (OpenGameArt, CC0: Kenney's RPG sounds; 100 CC0 metal and wood SFX). DRAFT=1 uses the nearest frame that exists."""
import os, subprocess, sys, glob
import cv2, numpy as np
cv2.setNumThreads(1)
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; exec(open(R + "ops/heist_vault_cut.py").read()); WK, FRD, DST, DAY = sys.argv[1:5]; W, H = 1080, 1920; CREAM, GOLD = (250, 242, 228), (255, 204, 98); f32 = np.float32; NF = int(END * FPS); DRAFT = os.environ.get("DRAFT")
src = open(R + "ops/heist-glass-finish.py").read(); exec(src[src.index("ss = lambda x"):src.index("def start()")])
# the script: (words, comes, goes, y)
TITLE = 27.45
SAY = [("a", [("EVERY NIGHT", "c", 118), ("OPENED ONE LOCK.", "c", 118)], .95, 4.0), ("b", [("ONE LEFT.", "c", 170)], 10.35, 12.2), ("k0", [("AAMIR", "c", 150)], 13.0, 14.8), ("k1", [("HASSAN", "c", 150)], 15.35, 16.95), ("k2", [("ALMUNTASER", "c", 150)], 17.3, 18.1), ("k3", [("QUSAI", "c", 150)], 18.35, 19.05), ("k4", [("HAMED", "c", 150)], 19.3, 20.0), ("n", [("NONE OF THEM FIT.", "c", 128)], 20.35, 21.6), ("w", [("THE WINNING NUMBER", "c", 118), ("ISN'T WRITTEN YET.", "c", 118)], 21.75, 24.3)]
def start():
    global T, GR, VIG, LOGO
    T = {}
    for k, L, a, b in SAY: T[k] = words([(s, f, z, (1500 if k in 'a' else 335 + (61 if len(L) > 1 else 0)) - 122 * (len(L) - 1 - i), CREAM, 0) for i, (s, f, z) in enumerate(L)], 880)
    T["day"] = words([(DAY, "c", 210, 1285, GOLD, 0)], 900); T["end"] = words([("THE BIG SCORE", "c", 118, 1420, CREAM, .01), ("LAST NIGHT  ·  DOUBLE POINTS", "w", 42, 1510, CREAM, .05), ("WED 30 DEC  ·  5:30 PM", "w", 42, 1572, GOLD, .05), ("URBAN PLAYGROUND, AL HAIL NORTH", "w", 32, 1630, CREAM, .07)])
    lo = Image.open(R + "brand/heist/heist-logo.png").convert("RGBA"); lo = lo.resize((330, int(330 * lo.height / lo.width)), Image.LANCZOS); c = Image.new("RGBA", (W, H)); c.paste(lo, ((W - 330) // 2, 185)); a = np.asarray(c).astype(f32); al = a[..., 3:] / 255; LOGO = np.dstack([a[..., 2::-1] * al, al]); y, x = np.mgrid[0:H, 0:W].astype(f32); VIG = (1 - .60 * (((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2))[..., None]; GR = [np.random.default_rng(j).normal(0, 2.6, (H, W, 1)).astype(f32) for j in range(6)]
def one(i):
    t = i / FPS; j = min(i, RENDERED - 1)
    if DRAFT: j = min((int(os.path.basename(p)[:4]) for p in glob.glob(f"{FRD}/????.png")), key=lambda q: abs(q - j))
    a = cv2.resize(cv2.imread(f"{FRD}/{j:04d}.png"), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(f32); a = np.clip(a, 0, 255); s = cv2.resize(a, (270, 480), interpolation=cv2.INTER_AREA); hi = np.clip(s - 165, 0, 90) * 1.5; a += cv2.resize(sum(cv2.GaussianBlur(hi, (0, 0), q) * k for q, k in ((1.6, .20), (7, .20), (24, .22))), (W, H)); a += (a - cv2.GaussianBlur(a, (0, 0), 1.4)) * .4
    if i >= RENDERED: z = 1 + .004 * (t - RENDERED / FPS); a = cv2.warpAffine(a, f32([[z, 0, W / 2 * (1 - z)], [0, z, 800 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    a = 255 * np.clip(a / 255, 0, 1) ** .95 * VIG
    yy = np.arange(H, dtype=f32)[:, None, None]; low = np.clip((yy - 1180) / 420, 0, 1); top = np.clip((620 - yy) / 420, 0, 1); f = lambda K: max(ss((t - x) / .25) * (1 - ss((t - y) / .25)) for k, _, x, y in SAY if (k == 'a') == K); a *= 1 - .62 * low * max(f(True), ss((t - TITLE) / .4)); a *= 1 - .60 * top * f(False)      # the floor goes dark under words
    for k, L, x, y in SAY: a = put(a, T[k], ss((t - x) / .16) * (1 - ss((t - y + .02) / .12)), 9 * (1 - ss((t - x) / .5)))
    a = put(a, T["day"], ss((t - TITLE) / .10), 8 * (1 - ss((t - TITLE) / .5))); a = put(a, T["end"], ss((t - TITLE - BT) / .25), 8 * (1 - ss((t - TITLE - BT) / .5))); a = put(a, LOGO, ss((t - TITLE - 2 * BT) / .35)); a *= 1 - ss((t - END + .35) / .33)
    a = a / (1 + np.maximum(0, a - 238) / 420) + GR[i % 6]; a *= ss((t + .02) / .5); cv2.imwrite(f"{DST}/{i:04d}.jpg", np.clip(a, 0, 255).astype(np.uint8), [1, 95])
def mix(out):
    SR = 48000; SN = f"{WK}/../v9/snd/"
    def ld(p, r=1., af=""): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", p, "-af", f"aresample={SR},asetrate={int(SR * r)},aresample={SR}" + af, "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).copy()
    def hit(p, r=1., af=""): a = ld(SN + p, r, af); e = np.abs(a).max(1); a = a[max(0, int(np.argmax(e > .12 * e.max())) - 60):]; return a / (np.sqrt((a[:SR // 5] ** 2).mean()) + 1e-6) * .12
    N = int(END * SR); mu = ld(f"{WK}/../mus/76.mp3"); m = np.zeros((N, 2), f32); fx = np.zeros((N, 2), f32); tt = np.arange(N) / SR
    def add(d, t, a, g): i = max(0, int(t * SR)); n = min(len(a), N - i); d[i:i + n] += a[:n] * g
    cut = lambda a, b: mu[int(a * SR):int(b * SR)].copy(); env = lambda a, up, dn: a * (np.clip(np.arange(len(a)) / SR / up, 0, 1) * np.clip((len(a) - np.arange(len(a))) / SR / dn, 0, 1))[:, None]
    # it climbs with the bolts and stops dead on the one that does not move; the quiet opening of the track under the keys; nothing; and the drop when the last lock goes
    add(m, 0, env(cut(DROP - ARR[8], DROP + .06), .4, .05), 1.); add(m, 12.4, env(cut(.6, 8.3), 1.2, .9), 1.25); add(m, OPEN, env(cut(DROP, DROP + END - OPEN), .004, .05), 1.)
    SL = ["imp/metal_slam_01.ogg", "imp/metal_close_01.ogg", "rpg/metalLatch.ogg"]; low = ",lowpass=f=5200,aecho=.8:.5:70|130:.22|.12"
    for k in range(8): g = .62 - .035 * k; add(fx, ARR[k] - .02, hit("imp/metal_close_01.ogg", .72 + .02 * k, low), g); add(fx, ARR[k] - .01, hit("rpg/metalLatch.ogg", .8, low), g * .8)
    add(fx, ARR[8] + .08, hit("imp/metal_slam_01.ogg", .6, low), 1.); add(fx, ARR[8] + .55, hit("imp/metal_hit_02.ogg", .55, low), .35)
    for i, (a, tn, go) in enumerate(KEYT):
        g = .5 if i < 2 else .4; add(fx, a + IN[i] * .62, hit("imp/keys_03.ogg" if i % 2 else "imp/keys_01.ogg", .95, low), g * .8); add(fx, a + IN[i] * .86, hit("rpg/metalClick.ogg", .8, low), g)
        if go: add(fx, tn + .2, hit("rpg/metalLatch.ogg", .62, low), g * 1.2); add(fx, tn + .22, hit("imp/metal_hit_04.ogg", .5, low), g * .7)
    add(fx, 24.62, hit("imp/lock_open_01.ogg", .75, low), .75); add(fx, OPEN + .5, hit("imp/metal_slam_01.ogg", .55, low), 1.1); add(fx, DOOR + .05, hit("rpg/creak1.ogg", .42, ",lowpass=f=1800,aecho=.8:.6:90|170:.3|.2"), .45)
    add(fx, 20.1, env(hit("rpg/creak2.ogg", .30, ",lowpass=f=900,aecho=.8:.7:120|260:.4|.3"), .3, .8), .16)      # the room, so the silence is not a fault
    x = m + fx * 1.5; x *= (1 - ss((tt - END + .6) / .58))[:, None]; raw = f"{WK}/raw-v.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True)
    run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0]); print("raw", lu)
    for a, b in ((0, 5), (5, 10), (10.2, 12), (12.5, 20), (20.4, 22.8), (25.1, 32)): q = x[int(a * SR):int(b * SR)]; r = 1.5 * fx[int(a * SR):int(b * SR)]; print(f"{a}-{b}: {10 * np.log10((q ** 2).mean() + 1e-9):.1f} dB, effects {10 * np.log10((r ** 2).mean() + 1e-9):.1f}")
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{DST}/%04d.jpg", "-i", raw, "-af", f"volume={-15 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "9M", "-bufsize", "16M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out])
if __name__ == "__main__":
    if len(sys.argv) > 6 and sys.argv[5] == "mix": mix(sys.argv[6]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr = [int(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(NF)
    with Pool(int(os.environ.get("NP", 4)), start) as p: list(p.imap_unordered(one, fr, chunksize=1 if len(sys.argv) > 5 else 8))
