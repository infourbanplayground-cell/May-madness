# -*- coding: utf-8 -*-
"""HOW IT WORKS: words, a film grade WITHOUT any glow, and the music, over headliners-how3d.py's frames.
  python3.13 ops/headliners-how-finish.py <work> <frames> <out.mp4> [step]      music: "Cat Walk", Mixkit 371 (free licence), from its own drop"""
import glob, importlib.util, os, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sp = importlib.util.spec_from_file_location("h3", ROOT + "/ops/headliners-how3d.py"); X = importlib.util.module_from_spec(sp); sp.loader.exec_module(X); S = X.SEASON; W, H = 1080, 1920
assert S["nights"][0] == "2027-01-04" and S["time"] == "17:30" and S["voucher"] == 14
WT, OR = (247, 241, 230), (255, 150, 96); fee = S.get("entry", S.get("fee", 7)); assert float(fee) == 7
SAY = [(.12, X.SINGLE - .12, "Bring a partner.", 92, 1560, WT), (.9, X.SINGLE - .12, "Group matches, then the knockouts.", 58, 1655, WT), (X.SINGLE - .02, X.ALBUM - .12, "Every pair gets a single.", 84, 1560, WT), (X.ALBUM + .05, X.VOU[0] - .16, "Win the night, get the album.", 76, 1560, WT), (X.VOU[0] - .04, X.CLEAR + .10, "Plus a 14 OMR voucher each.", 76, 1560, WT),
       (X.POOL + .25, X.GONE - .25, "%d, %d and %d OMR cash" % tuple(S["seasonPrizes"]), 84, 1480, WT), (X.POOL + .4, X.GONE - .25, "for the season's top three", 64, 1570, WT),
       (X.GONE, 99, "Mondays and Wednesdays", 78, 1150, WT), (X.GONE + .2, 99, "From 4 January, 5:30 PM", 60, 1244, WT), (X.GONE + .3, 99, "Al Hail North, 7 OMR per player", 60, 1324, WT), (X.GONE + .5, 99, S["host"], 60, 1436, OR)]
bk = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1)); sm = lambda v: v * v * (3 - 2 * v)


def one(a):
    src, dst, t = a; im = cv2.imread(src).astype(np.float32) / 255; im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); red = np.clip((im[..., 2] - np.maximum(im[..., 1] * 1.6, im[..., 0]) - .10) * 3, 0, 1); im[..., 1] *= 1 + .20 * red; im[..., 0] *= 1 - .40 * red; im = im * 1.24; im = np.where(im > .8, .8 + .2 * np.tanh((im - .8) / .2), im); im = im * (1 - .22 * VIG)      # our orange, a third of a stop up, soft whites; no bloom
    im = im * (1 - .34 * np.clip((np.arange(H) - 1380) / 240, 0, 1) * (t < X.FLIP))[:, None, None].astype(np.float32); L = np.zeros((H, W), np.float32); C = np.zeros((H, W, 3), np.float32)
    for a_, z, s_, px, y, c in SAY:
        k = sm(bk(t, a_, a_ + .2)) * (1 - sm(bk(t, z - .1, z)))
        if k <= 0: continue
        f = ImageFont.truetype(FAM, px); f.set_variation_by_axes([650]); assert f.getlength(s_) < 1000, s_; m = Image.new("L", (W, H)); ImageDraw.Draw(m).text((W / 2, y), s_, font=f, fill=255, anchor="mm"); m = np.asarray(m, np.float32) / 255 * k; C[m > 0] = np.array(c[::-1]) / 255; L = np.maximum(L, m)
    if L.max(): sh = cv2.resize(cv2.GaussianBlur(cv2.resize(L, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5), (W, H)); im = im * (1 - np.clip(sh, 0, .5))[..., None]; im = im * (1 - L[..., None]) + C * L[..., None]
    g = cv2.GaussianBlur(np.random.default_rng(int(t * 1000)).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .9) * 1.9; im = im + (g * .017 * (1 - .5 * im.mean(2)))[..., None]; cv2.imwrite(dst, (im.clip(0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return dst


if __name__ == "__main__":
    WK, src, dst = sys.argv[1:4]; st = int(sys.argv[4]) if len(sys.argv) > 4 else 1; FAM = src.rstrip("/") + "-tex/fam.ttf"
    from fontTools.ttLib import TTFont
    f = TTFont(ROOT + "/brand/headliners/fonts/FamiljenGrotesk-latin.woff2"); f.flavor = None; f.save(FAM)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = np.clip(((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2.2, 0, 1)[..., None]; fs = sorted(glob.glob(src + "/*.png")); no = [int(os.path.basename(f)[:4]) for f in fs]; assert no == list(range(0, X.N, st)), (len(no), X.N)
    tmp = src.rstrip("/") + "-fin"; os.makedirs(tmp, exist_ok=True); [os.remove(f) for f in glob.glob(tmp + "/*.jpg")]; cv2.setNumThreads(1)
    with Pool(4) as ex: ex.map(one, [(f, f"{tmp}/{i:04d}.jpg", n / 24) for i, (f, n) in enumerate(zip(fs, no))], chunksize=4)
    wav = src.rstrip("/") + ".wav"; D = X.N / 24; at = float(os.environ.get("AT", 29.54)); q = subprocess.run(["ffmpeg", "-ss", str(at), "-t", str(D), "-i", WK + "/mus/371.mp3", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; i = float(q.rsplit("I:", 1)[1].split()[0])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(at), "-t", str(D), "-i", WK + "/mus/371.mp3", "-af", f"volume={-15 - i:.2f}dB,alimiter=limit=0.84:level=false,afade=t=in:d=0.03,afade=t=out:st={D - 1.1:.2f}:d=1.1", "-ar", "48000", wav], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", f"{24}/{st}", "-i", tmp + "/%04d.jpg", "-i", wav, "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "14M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-t", f"{D:.3f}", "-movflags", "+faststart", dst], check=True); print(dst, os.path.getsize(dst) // 1024, "KB")
