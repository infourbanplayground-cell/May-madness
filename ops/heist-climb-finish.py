"""The Climb: glow, grain, the words and the music.  python3 ops/heist-climb-finish.py <work> <frames> <out.mp4> [every nth frame]"""
import cv2, numpy as np, os, sys, subprocess, glob
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1); WK, FR, OUTV = sys.argv[1:4]; ST = int(sys.argv[4]) if len(sys.argv) > 4 else 1; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; W, H = 1080, 1920; f32 = np.float32; END = 18.4; CREAM, GOLD = (250, 242, 228), (255, 204, 98); ss = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1)); G0, D0 = 20.62, 6.4; BT = 60 / 103.5
def words(L, k=.75):
    t = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(t)
    for s, z, y, c, f, tr in L:
        F = ImageFont.truetype(f"{WK}/{f}.ttf", z); w = sum(F.getlength(q) for q in s) + tr * z * (len(s) - 1); x = 540 - w / 2
        if tr: 
            for q in s: g.text((x, y), q, c, F, anchor="lm"); x += F.getlength(q) + tr * z
        else: g.text((540, y), s, c, F, anchor="mm")
    a = np.asarray(t).astype(f32); al = a[..., 3] / 255; sh = np.clip(cv2.GaussianBlur(al, (0, 0), 18) * 1.4, 0, k); return np.dstack([a[..., 2::-1] * al[..., None], al + sh * (1 - al)])
def put(o, w, a, dy=0): 
    if a <= .003: return o
    w = cv2.warpAffine(w, f32([[1, 0, 0], [0, 1, dy]]), (W, H)) if dy else w; return o * (1 - w[..., 3:] * a) + w[..., :3] * a
T2 = words([("TWO POINTS.", 160, 265, CREAM, "c", 0)]); TN = words([("TONIGHT", 225, 452, GOLD, "c", 0)]); E1 = words([("THE BIG SCORE", 130, 1610, CREAM, "c", 0), ("LAST NIGHT  ·  DOUBLE POINTS  ·  5:30 PM", 40, 1705, GOLD, "w", .04)], .6); E2 = words([("URBAN PLAYGROUND, AL HAIL NORTH", 32, 1765, CREAM, "w", .06)], .5)
lo = Image.open(R + "brand/heist/heist-logo.png").convert("RGBA"); lo = lo.resize((280, int(280 * lo.height / lo.width)), Image.LANCZOS); c_ = Image.new("RGBA", (W, H)); c_.paste(lo, (400, 128)); a_ = np.asarray(c_).astype(f32); LOGO = np.dstack([a_[..., 2::-1] * a_[..., 3:] / 255, a_[..., 3:] / 255])
yy, xx = np.mgrid[0:H, 0:W].astype(f32); VIG = (1 - .42 * (((xx - 540) / W) ** 2 + ((yy - 960) / H) ** 2))[..., None]; GR = [np.random.default_rng(j).normal(0, 2.2, (H, W, 1)).astype(f32) for j in range(6)]; MO = np.random.default_rng(3).random((70, 5))
def one(i):
    t = i / 30; o = cv2.resize(cv2.imread(f"{FR}/{i:04d}.png"), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(f32); o = np.clip(o * 1.35 - cv2.GaussianBlur(o, (0, 0), 1.6) * .35, 0, 255); q = cv2.resize(o, (270, 480), interpolation=cv2.INTER_AREA); hi = np.clip(q - 170, 0, 120); o = o + cv2.resize(sum(cv2.GaussianBlur(hi, (0, 0), e) * k for e, k in ((2, .20), (8, .20), (26, .16))), (W, H)); m = np.zeros((H, W), f32)
    for a, b, c, d, e in MO: cv2.circle(m, (int((a * 1200 + 26 * np.sin(t * (.4 + d) + 9 * b) - 60) * 8), int(((b * 2000 - (18 + 60 * c) * t) % 2000 - 40) * 8)), int((1.2 + 3.2 * e ** 3) * 8), float(.25 + .55 * c), -1, cv2.LINE_AA, 3)
    o = (o + cv2.GaussianBlur(m, (0, 0), 1.3)[..., None] * f32((70, 130, 190))) * VIG; on = lambda x, y=99: float(ss((t - x) / .16) * (1 - ss((t - y) / .2))); up = lambda x: 14 * (1 - float(ss((t - x) / .5)))
    e = D0 + 14 * BT; o = put(o, T2, on(D0 + 6 * BT, 11.5), up(D0 + 6 * BT)); o = put(o, TN, on(e), up(e)); o = put(o, LOGO, on(e + BT)); o = put(o, E1, on(e + BT), up(e + BT)); o = put(o, E2, on(e + 2 * BT)); o = (o + GR[i % 6]) * float(ss((t + .15) / .35)) * (1 - float(ss((t - END + .35) / .33))); cv2.imwrite(f"{FR}-x/{i:04d}.jpg", np.clip(o, 0, 255).astype(np.uint8), [1, 95])
def sound():
    SR = 48000; N = int(END * SR); mu = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", f"{WK}/../mus/76.mp3", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).astype(np.float64); x = np.zeros((N, 2)); F = int(.03 * SR); t = np.arange(N) / SR
    def seg(a, b, m):
        i, j = max(0, int(a * SR) - F), min(N, int(b * SR) + F); n = j - i; m = int(m * SR) - (int(a * SR) - i); w = np.ones(n); w[:F] = np.linspace(0, 1, F); w[-F:] = np.linspace(1, 0, F); x[i:j] += mu[m:m + n] * w[:, None]
    e = D0 + 14 * BT; seg(0, D0, G0 - D0); seg(D0, D0 + 4 * BT, G0); seg(D0 + 4 * BT, e, G0 + 40 * BT); seg(e, END, 91.43); x *= (np.clip(t / .4, 0, 1) * (1 - ss((t - END + .6) / .55)))[:, None]; raw = f"{WK}/raw-climb.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); return raw
if __name__ == "__main__":
    os.makedirs(FR + "-x", exist_ok=True); fr = list(range(0, int(END * 30), ST))
    with Pool(4) as p: list(p.imap_unordered(one, fr, chunksize=8))
    raw = sound(); lu = float(subprocess.run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("I:", 1)[1].split("LUFS")[0]); print("raw", lu); L = f"{WK}/climb-list.txt"; open(L, "w").write("".join(f"file '{os.path.abspath(FR)}-x/{i:04d}.jpg'\nduration {ST / 30:.6f}\n" for i in fr))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", L, "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.82:level=false", "-vf", f"fps={30 // ST},scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "22M", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{END}", OUTV], check=True)
