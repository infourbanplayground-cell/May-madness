# -*- coding: utf-8 -*-
"""THE NEEDLE: the how-it-works finish with its own words, and "Cat Walk" (Mixkit 371) faint until the needle is down, then its own drop on the cut.
  python3.13 ops/headliners-needle-finish.py <work> <frames> <out.mp4> [step]"""
import glob, importlib.util, os, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n): sp = importlib.util.spec_from_file_location(n.replace("-", "_"), f"{ROOT}/ops/{n}.py"); m = importlib.util.module_from_spec(sp); sys.modules[sp.name] = m; sp.loader.exec_module(m); return m
F, X = load("headliners-how-finish"), load("headliners-needle3d"); F.SAY = [(.15, X.CUT1 - .02, "Urban Playground presents", 64, 1560, F.WT), (X.CUT1 + .02, X.CUT2 - .02, "Turn it up.", 128, 1560, F.WT), (X.CUT2 + X.B, 99, "Monday 4 January", 104, 1330, F.WT), (X.CUT2 + 2 * X.B, 99, "5:30 PM, Al Hail North", 64, 1432, F.WT)]
if __name__ == "__main__":
    WK, src, dst = sys.argv[1:4]; st = int(sys.argv[4]) if len(sys.argv) > 4 else 1; F.FAM = src.rstrip("/") + "-tex/fam.ttf"
    from fontTools.ttLib import TTFont
    f = TTFont(ROOT + "/brand/headliners/fonts/FamiljenGrotesk-latin.woff2"); f.flavor = None; f.save(F.FAM); yy, xx = np.mgrid[0:F.H, 0:F.W].astype(np.float32); F.VIG = np.clip(((xx / F.W - .5) ** 2 + (yy / F.H - .5) ** 2) * 2.2, 0, 1)[..., None]
    fs = sorted(glob.glob(src + "/*.png")); no = [int(os.path.basename(f)[:4]) for f in fs]; assert no == list(range(0, X.N, st)), (len(no), X.N); tmp = src.rstrip("/") + "-fin"; os.makedirs(tmp, exist_ok=True); [os.remove(f) for f in glob.glob(tmp + "/*.jpg")]; cv2.setNumThreads(1)
    with Pool(4) as ex: ex.map(F.one, [(f, f"{tmp}/{i:04d}.jpg", n / 24) for i, (f, n) in enumerate(zip(fs, no))], chunksize=4)
    D = X.N / 24; C = X.CUT1; T = X.TOUCH; wav = src.rstrip("/") + ".wav"; at = 29.54 - C; m = WK + "/mus/371.mp3"
    fc = f"[0]asplit[a][b];[a]lowpass=f=420,volume='if(lt(t,{T:.3f}),0.10+0.10*t,0.42)*lt(t,{C - .01:.3f})':eval=frame[l];[b]volume='gte(t,{C - .01:.3f})':eval=frame[h];[l][h]amix=2:normalize=0,afade=t=in:d=0.15,afade=t=out:st={D - 1.0:.2f}:d=1.0"
    g = lambda extra, *o: subprocess.run(["ffmpeg", "-y", "-ss", f"{at:.4f}", "-t", f"{D:.4f}", "-i", m, "-filter_complex", fc + extra, "-ar", "48000", *o], capture_output=True, text=True).stderr
    i = float(g(",ebur128", "-f", "null", "-").rsplit("I:", 1)[1].split()[0]); g(f",volume={-15 - i:.2f}dB,alimiter=limit=0.84:level=false", wav)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", f"24/{st}", "-i", tmp + "/%04d.jpg", "-i", wav, "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "14M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-t", f"{D:.3f}", "-movflags", "+faststart", dst], check=True); print(dst, os.path.getsize(dst) // 1024, "KB", i)
