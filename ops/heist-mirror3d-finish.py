# -*- coding: utf-8 -*-
"""Finish for heist-mirror3d.py: headlight glare, grade, the closing words over the sky, sound (Mixkit 32, 100 bpm, one gain).
  python3 ops/heist-mirror3d-finish.py <work: mus/ sfx/> <frames dir> <out.mp4 | out.wav> [step]"""
import glob, importlib.util, os, subprocess, sys, wave
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sp = importlib.util.spec_from_file_location("x", HERE + "/heist-mirror3d.py"); X = importlib.util.module_from_spec(sp); sp.loader.exec_module(X)
W, H, FPS, DUR, END, PASS = 1080, 1920, X.FPS, X.DUR, X.END, X.PASS; ss, cl = X.ss, X.cl
LIFT = float(os.environ.get("LIFT", 38.545))                     # where the track opens up: it lands on the pair's sign
def card():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = Image.open(ROOT + "/brand/heist/heist-logo.png").convert("RGBA"); g = g.resize((720, 720 * g.height // g.width), Image.LANCZOS); im.alpha_composite(g, ((W - 720) // 2, 230)); d = ImageDraw.Draw(im); y = 230 + g.height
    def l(s, y, sz, c, wd=80, wt=900): f = ImageFont.truetype(FONT, sz); f.set_variation_by_axes([wd if "idth" in str(a["name"]) else wt for a in f.get_variation_axes()]); assert f.getlength(s) < 960, s; d.text((W / 2, y), s, font=f, fill=c, anchor="mm")
    l("TONIGHT, 5:30 PM", y + 88, 104, (246, 234, 211, 255)); l("DOUBLE POINTS", y + 184, 78, (255, 138, 40, 255)); l("Al Hail North · heist.urbanpadel.om", y + 262, 40, (246, 234, 211, 255), 100, 700); return np.asarray(im).astype(np.float32) / 255
def one(a):
    src, dst, t = a; im = cv2.imread(src).astype(np.float32) / 255; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = np.clip(im, 0, 1); im += (im - cv2.GaussianBlur(im, (0, 0), 1.5)) * .5
    s = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hot = np.clip(s.min(2, keepdims=True) - .86, 0, 1) * s * 6.5                 # only what is nearly white: the lamps
    fl = cv2.GaussianBlur(hot, (0, 0), 5) * .9 + cv2.GaussianBlur(hot, (0, 0), 20) * 1.1 + cv2.blur(hot, (91, 1)) * .55; soft = cv2.GaussianBlur(np.clip(s - .45, 0, 1), (0, 0), 14) * .30; im = im + cv2.resize(fl + soft, (W, H))
    im = np.clip(im, 0, None); L = im.mean(2, keepdims=True); im = L + (im - L) * 1.05; im = im / (1 + np.clip(im - .8, 0, None) * .8); im = im * (1 - .34 * VIG)
    im = im * (.25 + .75 * cl(t / .3))
    if t > END - .15:
        k = ss((t - END + .15) / .7); sh = np.clip(1.15 - np.abs(np.arange(H) - 600) / 620, 0, 1)[:, None, None] * .72 * k; im = im * (1 - sh); q = ss((t - END - .05) / .5); C = CARD if q >= 1 else cv2.warpAffine(CARD, np.float32([[1, 0, 0], [0, 1, 16 * (1 - q)]]), (W, H)); A = C[..., 3:] * q; im = im * (1 - A) + C[..., 2::-1] * A
    im += np.random.default_rng(int(t * 1000)).normal(0, .013, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32); im *= 1 - ss((t - DUR + .5) / .5) * .9; cv2.imwrite(dst, (np.clip(im, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return dst
def sound(dst):
    SR = 48000; n = int(SR * DUR); tt = np.arange(n) / SR
    ff = lambda p, *a, af="anull": np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", *a, "-i", p, "-af", af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    m = ff(f"{WK}/mus/32.mp3", "-ss", f"{LIFT - PASS[3]:.4f}", "-t", f"{DUR + .1:.3f}")[:n]; mix = m * np.interp(tt, [0, .3, PASS[3] - .5, PASS[3], DUR - 1.4, DUR], [0, 1.15, 1.15, 1, 1, 0])[:, None].astype(np.float32)
    def hit(k, at, g, ln): x = ff(f"{WK}/sfx/{k}.mp3"); x = x / np.abs(x).max(); e = np.abs(x).max(1); a = int(np.argmax(e)); s = max(0, a - int(.6 * SR)); x = x[s:s + int(ln * SR)] * g; x[-2400:] *= np.linspace(1, 0, 2400)[:, None]; i = int(at * SR) - (a - s); x = x[max(0, -i):]; i = max(0, i); j = min(n, i + len(x)); mix[i:j] += x[:j - i]
    for p in PASS: hit(166, p + .02, .20, 1.4)
    hit(2901, END, .30, 2.6); mix = np.tanh(mix * .9); raw = dst + ".raw.wav"
    with wave.open(raw, "w") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).clip(-32767, 32767).astype("<i2").tobytes())
    q = subprocess.run(["ffmpeg", "-i", raw, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; i = float(q.rsplit("I:", 1)[1].split()[0]); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"volume={-15 - i:.2f}dB,alimiter=limit=0.84:level=false", dst], check=True); print("sound was", i, "LUFS, now -15")
if __name__ == "__main__":
    WK, src, dst = sys.argv[1:4]; st = int(sys.argv[4]) if len(sys.argv) > 4 else 1; FONT = src.rstrip("/") + "-tex/archivo.ttf"
    if dst.endswith(".wav"): sound(dst); sys.exit()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = np.clip(((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2.2, 0, 1)[..., None]; CARD = card(); cv2.setNumThreads(1)
    fs = sorted(glob.glob(src + "/*.png")); no = [int(os.path.basename(f)[:4]) for f in fs]; tmp = src.rstrip("/") + "-fin"; os.makedirs(tmp, exist_ok=True); [os.remove(f) for f in glob.glob(tmp + "/*.jpg")]
    assert dst.endswith(".jpgs") or no == list(range(0, X.N, st)), ("frames missing", len(no), X.N)
    with Pool(4) as ex: ex.map(one, [(f, f"{tmp}/{i:04d}.jpg", k / FPS + 1e-4) for i, (f, k) in enumerate(zip(fs, no))], chunksize=4)
    if dst.endswith(".jpgs"): sys.exit()
    wav = src.rstrip("/") + ".wav"; sound(wav)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", f"{FPS}/{st}", "-i", tmp + "/%04d.jpg", "-i", wav, "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "256k", "-t", f"{X.N / FPS:.3f}", "-movflags", "+faststart", dst], check=True); print(dst, os.path.getsize(dst) // 1024, "KB")
