#!/usr/bin/env python3
"""THE VAULT part 3, the last 9 seconds: thrown out of the vault, the door slams and bolts, comes off its wall, turns over like a coin and is the season's medal. Gold light from inside the vault stands behind it.
python3 ops/heist-medal-end.py <work> <clips> <door frames> <medal dir with f/ and wall/> <out dir> [NAME POINTS] ; ... mix out.mp4 (NAME env / POINTS env)
Needs ops/heist-medal-turn.py's frames. Music: the last 14 s of "Achilles" (Kevin MacLeod, CC BY 4.0): its two last hits are the medal facing us and the ribbon."""
import importlib.util, os, sys, math, subprocess
import cv2, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); WK, CL, DOOR, MD, DST = sys.argv[1:6]; REST = sys.argv[6:]; sys.path.insert(0, HERE); sys.argv = [sys.argv[0], WK, CL, DOOR, DST]
q = importlib.util.spec_from_file_location("chair", HERE + "/heist-chair.py"); ch = importlib.util.module_from_spec(q); q.loader.exec_module(ch)
import heist_medal_cut as mc
from heist_chair_cut import TOUT, SLAM, BOLT, NOUT
W, H, FPS, f32, ss, put, words, CREAM, GOLD = ch.W, ch.H, ch.FPS, np.float32, ch.ss, ch.put, ch.words, ch.CREAM, ch.GOLD; NAME, PTS = os.environ.get("NAME", "").upper(), os.environ.get("POINTS", "")
A = NOUT / FPS; SHOW = A + mc.RIB + .16; END = 9.2; NF = int(END * FPS); C = lambda r, g, b: f32((b, g, r)); gr = lambda s: cv2.GaussianBlur
def start():
    global WL, TX, SUB, HOLE
    ch.start(); w = cv2.imread(f"{MD}/wall/0000.png", -1).astype(f32) / 255; w[..., :3] *= w[..., 3:]; WL = w
    ch.LAMP = .80
    TX = words([("THE CHAMPION", "c", 74, 1452, GOLD), (NAME, "c", 190, 1570, CREAM)] if NAME else [("SEASON CLOSED.", "c", 190, 1520, CREAM)], 940)
    SUB = words([(f"{PTS} POINTS. SEASON CLOSED.", "c", 74, 1695, GOLD)] if NAME else [("MUSCAT HEIST, URBAN PLAYGROUND", "w", 40, 1650, GOLD)], 900)
def shake(o, t):
    for h, p in ((SLAM, 15), (BOLT, 9)):
        d = t - h
        if 0 <= d < .7: g = p * math.exp(-d * 7); z = 1 + .02 * (1 - float(ss((d - .3) / .4))); o = cv2.warpAffine(o, f32([[z, 0, 540 * (1 - z) + g * math.sin(d * 58)], [0, z, 960 * (1 - z) + g * math.cos(d * 47)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return o
def one(i):
    t = i / FPS
    if i < NOUT: o = ch.room("out", i, NOUT, ch.P2, t, ch.LAMP)
    else:
        u = t - A; k = min(mc.NM - 1, i - NOUT); v = k / FPS; q = cv2.imread(f"{MD}/f/{k:04d}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; q = np.clip(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); q[..., :3] = np.clip(q[..., :3] + (q[..., :3] - cv2.GaussianBlur(q[..., :3], (0, 0), 1.6)) * .45, 0, 1)
        y, z0 = mc.camera(v, -5.0535, -.12); far = 7.1; z = far / -y; lift = float(1 - ss((u - .15) / 1.2)); h, w = WL.shape[:2]; s = z * W / w; px = 1080 * 34 / 24      # the wall: one picture, scaled as the camera backs off
        cx, cy = 540, 960 + 0 * px; oy = (z0 - .18) / -y * px; b = cv2.warpAffine(WL, f32([[s, 0, cx - w / 2 * s], [0, s, cy + oy - h / 2 * s]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        g = float(ss((u - .06) / .55)); hy = 960 + z0 / -y * px; r = np.hypot(ch.xx - 540, ch.yy - hy) / (1.13 / -y * px)      # what comes through the hole
        glow = np.exp(-(r / 1.05) ** 2 * .9)[..., None] * C(1., .56, .17) * 1.9 * g; halo = np.exp(-np.maximum(r - .8, 0) * 1.35)[..., None] * C(1., .42, .11) * .62 * g * (b[..., 3:])
        o = b[..., :3] * (.26 + .74 * lift) + glow * (1 - b[..., 3:]) + halo
        rays = (.5 + .5 * np.sin(np.arctan2(ch.yy - hy, ch.xx - 540) * 9 + u * .35)) ** 2; o = o + (rays * np.exp(-np.maximum(r - .9, 0) * 1.1) * np.clip((r - .9) * 3, 0, 1))[..., None] * C(1., .52, .16) * .26 * g
        dk = float(ss((u - mc.RIB + .2) / .7)); o = o * (1 - .42 * dk); o = cv2.GaussianBlur(o, (0, 0), 1 + 5 * float(ss((u - .3) / 1.4)))
        sh = cv2.GaussianBlur(np.roll(q[..., 3], 26, 0), (0, 0), 34)[..., None] * .35 * g; o = o * (1 - sh); o = q[..., :3] + o * (1 - q[..., 3:])
        if u < .5: old = ch.room('out', NOUT - 1, NOUT, ch.P2, TOUT, ch.LAMP); m = (np.clip((ch.yy - 1462) / 14, 0, 1) * float(1 - ss(u / .45)))[..., None]; o = o * (1 - m) + old * m      # the door's shine on the floor leaves with it
        br = np.clip(q[..., :3] - .78, 0, 1); o = o + cv2.GaussianBlur(br, (0, 0), 18) * 1.1
        z = 1 + .022 * max(0, u - mc.RIB); o = ch.cam(o, z, 540, 1000) if z > 1 else o
    o = shake(o, t)
    o = put(o, TX, float(ss((t - SHOW) / .12)), 10 * (1 - float(ss((t - SHOW) / .4)))); o = put(o, SUB, float(ss((t - SHOW - .5) / .25))); o = o * (1 - float(ss((t - END + .55) / .5)))
    o = np.clip(o * ch.VIG + ch.GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{DST}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mix(out_):
    SR = 48000; N = int(END * SR); x = np.zeros((N, 2)); t = np.arange(N) / SR; rd = lambda p, af="anull": np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", p, "-af", af, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2)
    mu = rd(f"{WK}/../mus2/Achilles.mp3"); m0 = 49.29 - (A + 1.806); q = mu[int(m0 * SR):][:N].astype(float); x[:len(q)] = q; x[:SR // 50] *= np.linspace(0, 1, SR // 50)[:, None]
    low = f",lowpass=f=5200,aecho=.8:.5:70|130:.22|.12"
    def hit(p, r, g, at): q = rd(f"{WK}/../v9/snd/{p}", f"aresample={SR},asetrate={int(SR * r)},aresample={SR}" + low); e = np.abs(q).max(1); q = q[max(0, int(np.argmax(e > .12 * e.max())) - 60):]; q = q / (np.sqrt((q[:SR // 5] ** 2).mean()) + 1e-6) * .12; i = int(at * SR); n = min(len(q), N - i); x[i:i + n] += q[:n] * g
    hit("imp/metal_slam_01.ogg", .55, 1.9, SLAM); hit("imp/metal_close_01.ogg", .60, 1.4, BOLT)
    x *= (1 - ss((t - END + .9) / .85))[:, None]; raw = f"{MD}/raw.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0]); print("raw", lu, [int(round(float(20 * np.log10(np.sqrt((x[k * SR // 2:(k + 1) * SR // 2] ** 2).mean()) + 1e-6)))) for k in range(int(END * 2))])
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{DST}/%04d.jpg", "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out_])
if __name__ == "__main__":
    if REST[:1] == ["mix"]: mix(REST[1]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr = [int(v) for v in REST[0].split(",")] if REST else range(NF)
    with Pool(4, start) as p: list(p.imap_unordered(one, fr, chunksize=1 if REST else 6))
