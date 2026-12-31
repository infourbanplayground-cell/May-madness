# -*- coding: utf-8 -*-
"""HEADLINERS, THE DIAL: the grade, the words and the sound over the frames of headliners-dial3d.py (same clock).
  python3 ops/headliners-dial-finish.py <work> <frames dir> <out.mp4> [step]     <work> holds mus/371.mp3 and sfx/*.mp3
Music: "Cat Walk", Mixkit 371 (free licence), 130 bpm. The knob really is its volume: muffled and small at 5, wide open at 10, and
the track's own drop is the moment it reaches 11. Effects: Mixkit."""
import importlib.util, glob, json, os, subprocess, sys, wave
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sp = importlib.util.spec_from_file_location("d3", ROOT + "/ops/headliners-dial3d.py"); X = importlib.util.module_from_spec(sp); sp.loader.exec_module(X)
B, FPS, DUR, SLAM, TAPES, END, CLICK = X.B, X.FPS, X.DUR, X.SLAM, X.TAPES, X.END, X.CLICK; W, H = 1080, 1920; S = X.SEASON
bk = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1)); sm = lambda v: v * v * (3 - 2 * v); out = lambda v: 1 - (1 - v) ** 4
WT, OR = (244, 243, 240), (255, 96, 38)
assert S["nights"][0] == "2027-01-04" and S["time"] == "17:30", "the film says Monday 4 January, 5:30 PM"
GLOW = float(os.environ.get('GLOW', .16))                               # owner, 31 Dec: "it still has that AI glow effect". A lens gives a little; the rest was ours
CAP = 1480                                                              # captions: above what Instagram prints at the foot
#        from, to, text, size, y, colour
SAY = [(X.IN + .10, CLICK[2] - .05, "Every month, we turned it up.", 74, CAP, WT),
       (CLICK[4] + .25, X.LOOK + .15, "The dial stops at 10.", 74, CAP, WT), (X.STICK, SLAM - .06, "So we added one.", 74, CAP + 82, WT),
       (SLAM + .35, TAPES - .05, "Ten padel nights. Ten sounds.", 74, CAP, WT),
       (TAPES + .45, END - .05, "Each one is a secret", 78, CAP - 92, WT), (TAPES + .45, END - .05, "until the day before.", 78, CAP, WT),
       (END + .30, DUR + 9, "Starts Monday 4 January", 88, 1130, WT), (END + .55, DUR + 9, "Mon & Wed, 5:30 PM, Al Hail North", 59, 1232, WT), (END + 1.0, DUR + 9, "Bring a partner. Message us to book.", 55, 1372, WT), (END + 1.0, DUR + 9, S["host"], 55, 1456, (255, 178, 120))]


def ink(s, px):
    f = ImageFont.truetype(FAM, px * 2); f.set_variation_by_axes([650]) if VAR else 0; im = Image.new("L", (W * 2, px * 4), 0); assert f.getlength(s) < 1960, s; ImageDraw.Draw(im).text((W, px * 2), s, font=f, fill=255, anchor="mm"); return np.asarray(im, np.float32) / 255


def shutter(src, im, t):
    """the frames have no motion blur; the two camera moves get one, half a frame long, along the real motion between neighbours"""
    n = int(os.path.basename(src)[:4]); q = f"{os.path.dirname(src)}/{n + 1:04d}.png"
    if not (X.LOOK < t < X.LOOK + 1.1 or TAPES + .05 < t < TAPES + 1.15) or not os.path.exists(q): return im
    g = lambda x: cv2.cvtColor((x * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY); fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g(im), g(cv2.imread(q).astype(np.float32) / 255), None); fl = cv2.GaussianBlur(fl, (0, 0), 9); h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return np.mean([cv2.remap(im, xx - fl[..., 0] * k, yy - fl[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k in map(float, np.linspace(-.25, .25, 9))], 0).astype(np.float32)


def one(a):
    src, dst, t = a; im = cv2.imread(src).astype(np.float32) / 255; h0 = im.shape[0]; im = shutter(src, im, t); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4 if h0 < H else cv2.INTER_AREA); im = np.clip(im, 0, 1); im = im + (im - cv2.GaussianBlur(im, (0, 0), 1.6)) * .45
    red = np.clip((im[..., 2] - np.maximum(im[..., 1] * 1.25, im[..., 0]) - .14) * 2.6, 0, 1); im[..., 1] = np.clip(im[..., 1] * (1 + .24 * red), 0, 1); im[..., 0] *= 1 - .45 * red      # our orange, not coral
    sat = im.max(2) - im.min(2); hot = np.clip(im - .62, 0, 1) * (.25 + 1.5 * sat)[..., None]; s = cv2.resize(hot, (W // 4, H // 4), interpolation=cv2.INTER_AREA); gl = cv2.GaussianBlur(s, (0, 0), 6) * .7 + cv2.GaussianBlur(s, (0, 0), 28) * .9; im = im + cv2.resize(gl, (W, H)) * GLOW * (1.1 if t < SLAM else .85 + 1.2 * np.exp(-(t - SLAM) * 5))
    im = im * (1 - .30 * VIG); kc = sm(bk(t, X.IN, X.IN + .2)) if t < END else .6; im = im * (1 - .62 * kc * np.clip((np.arange(H) - 1200) / 380, 0, 1) ** 1.3)[:, None, None].astype(np.float32)
    if SLAM <= t < SLAM + .3: im = im * (1 + .7 * (1 - bk(t, SLAM, SLAM + .3)) ** 2)
    lay = np.zeros((H, W), np.float32); col = np.zeros((H, W, 3), np.float32)
    for a_, z, s_, px, y, c in SAY:
        k = sm(bk(t, a_, a_ + .22)) * (1 - sm(bk(t, z - .12, z)))
        if k <= 0: continue
        m = ink(s_, px); q = .5; yy = y + 14 * (1 - out(bk(t, a_, a_ + .4))); m = cv2.warpAffine(m, np.float32([[q, 0, 0], [0, q, yy - px]]), (W, H), flags=cv2.INTER_AREA) * k; col[m > 0] = c[::-1]; lay = np.maximum(lay, m)
    if lay.max() > 0:
        sh = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H)); im = im * (1 - np.clip(sh * 1.7, 0, .78))[..., None]; im = im * (1 - lay[..., None]) + col / 255 * lay[..., None]
    im = im + np.random.default_rng(int(t * 1000)).normal(0, .016, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32) * (.35 + .65 * np.clip(im.mean(2, keepdims=True), 0, 1)); cv2.imwrite(dst, (np.clip(im, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); return dst


DROP = float(os.environ.get("DROP", 29.54))                             # where the track's own drop is


def sound(dst):
    SR = 48000; n = int(SR * DUR); mix = np.zeros((n, 2), np.float32); tt = np.arange(n) / SR
    ff = lambda p, *a, af="anull": np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", *a, "-i", p, "-af", af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    src = f"{WK}/mus/371.mp3"; at = ["-ss", f"{DROP - SLAM:.4f}", "-t", f"{DUR + .1:.3f}"]; full = ff(src, *at)[:n]; lows = [ff(src, *at, af=f"lowpass=f={f}:p=2,lowpass=f={f}:p=2")[:n] for f in (260, 700, 2200)]
    p = np.array([X.pos(x) for x in np.arange(0, DUR, .01)]); p = np.interp(tt, np.arange(0, DUR, .01), p); p = np.where(tt >= SLAM, 11, p)
    g = lambda q, a: np.interp(q, *a)[:, None].astype(np.float32)          # how much of each version, by where the knob is
    mus = lows[0] * g(p, ([5, 6, 7, 8], [.30, .25, .12, 0])) + lows[1] * g(p, ([5, 6, 7, 8, 9], [.18, .35, .5, .35, 0])) + lows[2] * g(p, ([5, 6, 7, 8, 9.5], [.16, .28, .5, .5, 0])) + full * g(p, ([7, 8, 9, 10, 11], [0, .15, .65, 1.35, 1.12]))
    gate = np.interp(tt, [0, X.PUSH - .25, X.PUSH, SLAM - .012, SLAM, TAPES, TAPES + .5, END - .02, END, DUR - 1.3, DUR], [1, 1, .10, .06, 1, 1, .56, .56, .95, .95, .0]).astype(np.float32); mix += mus * gate[:, None]
    def hit(k, at_, gn, ln=2., af="anull"):
        x = ff(f"{WK}/sfx/{k}.mp3", af=af); x = x / (np.abs(x).max() + 1e-6); e = np.abs(x).max(1); a = int(np.argmax(e > .5)); s = max(0, a - int(.05 * SR)); x = x[s:s + int(ln * SR)] * gn; x[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]; i = int(at_ * SR) - (a - s); x = x[max(0, -i):]; i = max(0, i); j = min(n, i + len(x)); mix[i:j] += x[:j - i]
    for c in CLICK: hit(FX["click"], c, .42, .25)
    hit(FX["click"], CLICK[4] + 1.15, .13, .2); hit(FX["click"], CLICK[4] + 1.75, .16, .2)
    hit(FX["click"], .03, .45, .3); hit(FX["stick"], X.STICK, .5, .5); hit(FX["whoosh"], SLAM - .02, .30, 1.2); hit(FX["click"], X.LAND, .6, .35); hit(FX["stick"], X.SNAP, .42, .4); hit(FX["boom"], SLAM, .55, 2.6); hit(FX["peel"], TAPES + 3.6 * B, .30, 1.3); hit(FX["boom"], END, .22, 2.)
    mix = np.tanh(mix * .92); tmp = dst + ".raw.wav"
    with wave.open(tmp, "w") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).clip(-32767, 32767).astype("<i2").tobytes())
    q = subprocess.run(["ffmpeg", "-i", tmp, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; i = float(q.rsplit("I:", 1)[1].split()[0]); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", f"volume={-14.5 - i:.2f}dB,alimiter=limit=0.84:level=false", dst], check=True); print("sound: was", i, "LUFS, one gain to -14.5")


FX = json.loads(os.environ.get("FX", '{"click": 498, "stick": 2908, "whoosh": 166, "boom": 2901, "peel": 166}'))
if __name__ == "__main__":
    WK, src, dst = sys.argv[1:4]; st = int(sys.argv[4]) if len(sys.argv) > 4 else 1; FAM = src.rstrip("/") + "-tex/fam.ttf"
    if dst.endswith(".wav"): sound(dst); sys.exit()
    try: ImageFont.truetype(FAM, 20).get_variation_axes(); VAR = True
    except OSError: VAR = False
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = np.clip(((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2.2, 0, 1)[..., None]
    fs = sorted(glob.glob(src + "/*.png")); no = [int(os.path.basename(f)[:4]) for f in fs]; assert no == list(range(0, X.N, st)), ("frames missing", len(no), X.N)
    tmp = src.rstrip("/") + "-fin"; os.makedirs(tmp, exist_ok=True); [os.remove(f) for f in glob.glob(tmp + "/*.jpg")]; cv2.setNumThreads(1)
    with Pool(4) as ex: ex.map(one, [(f, f"{tmp}/{i:04d}.jpg", k / FPS + 1e-4) for i, (f, k) in enumerate(zip(fs, no))], chunksize=4)
    wav = src.rstrip("/") + ".wav"; sound(wav)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", f"{FPS}/{st}", "-i", tmp + "/%04d.jpg", "-i", wav, "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "14M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-t", f"{X.N / FPS:.3f}", "-movflags", "+faststart", dst], check=True); print(dst, os.path.getsize(dst) // 1024, "KB")
