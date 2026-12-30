#!/usr/bin/env python3
"""EP.09, THE VAULT part 2, THE CHAIR: the open door, a chair with its back to us, it turns and it is empty; then the five who want it, one a bar; one sits down tonight.
python3 ops/heist-chair.py <work> <clips> <vault frames> <out dir> [n,n] ; ... mix out.mp4
<clips>/1..5/%04d.png = the owner's five moving clips (24 fps, shown one for one); pictures in brand/heist/nights/ep09/vault-part-2/art. Aamir (a minor) is the owner's picture unchanged, only the camera moves."""
import os, subprocess, sys
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK, CL, VF, DST = sys.argv[1:5]; W, H, FPS = 1080, 1920, 24; f32 = np.float32; BT = 60 / 103.5; B = lambda b: b * BT
ART = R + "brand/heist/nights/ep09/vault-part-2/art/"; CREAM, GOLD = (250, 242, 228), (255, 204, 98); ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); C = lambda r, g, b: f32((b, g, r))
TURN = 88; T0 = B(12) - TURN / FPS          # the chair faces us on the first drum
MEN = [("HAMED", 149, "2", 44), ("QUSAI", 153, "3", 52), ("ALMUNTASER", 161, "4", 46), ("HASSAN", 187, "5", 20), ("AAMIR", 189, None, 0)]; OUT = B(36); CARD = B(41); END = CARD + 4.7; NF = int(END * FPS)
yy, xx = np.mgrid[0:H, 0:W].astype(f32); VIG = (1 - .28 * np.clip(((xx - W / 2) / W * 1.2) ** 2 + ((yy - H / 2) / H * 1.1) ** 2, 0, 1))[..., None]
def words(rows, mw=950):
    c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32)
    for s, f, z, y, col in rows:
        while True:
            ft = ImageFont.truetype(f"{WK}/{f}.ttf", z); b = ft.getbbox(s)
            if b[2] - b[0] <= mw: break
            z -= 2
        im = Image.new("L", (W, H)); ImageDraw.Draw(im).text(((W - b[2] - b[0]) / 2, y - (b[1] + b[3]) / 2), s, font=ft, fill=255); m = np.asarray(im, f32) / 255; a = np.maximum(a, m); c = c * (1 - m[..., None]) + f32(col[::-1]) / 255 * m[..., None]
    return c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 16) * 1.2, 0, 1)
def put(o, w, k, dy=0.):
    if k <= .003: return o
    c, a, sh = w
    if dy: M = f32([[1, 0, 0], [0, 1, dy]]); c, a, sh = (cv2.warpAffine(v, M, (W, H)) for v in (c, a, sh))
    return (o * (1 - .6 * k * sh)[..., None]) * (1 - k * a)[..., None] + c * k
def rd(p):
    a = cv2.imread(p); up = a.shape[1] < W; a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4 if up else cv2.INTER_AREA).astype(f32) / 255
    return np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), 2.2)) * (.55 if up else .15), 0, 1)
def cam(a, z, cx, cy): return cv2.warpAffine(a, f32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def start():
    global T, LOGO, P2, P8, GR
    cv2.setNumThreads(1); P2, P8 = rd(ART + "02-chair-from-front-empty.jpg"), rd(ART + "08-vault-man.jpg"); g = np.random.default_rng(9); GR = [cv2.GaussianBlur(cv2.resize(g.normal(0, 1, (H * 2 // 3, W * 2 // 3)).astype(f32), (W, H)), (0, 0), .7)[..., None] * .015 for _ in range(7)]
    T = {n: words([(n, "c", 220, 262, CREAM), (f"{p} POINTS", "c", 92, 420, GOLD)]) for n, p, *_ in MEN}
    T.update(open=words([("THE VAULT IS OPEN.", "c", 150, 330, CREAM)]), who=words([("WHO'S IN THE CHAIR?", "c", 150, 360, CREAM)]), no=words([("NOBODY. YET.", "c", 190, 360, CREAM)]), one=words([("ONE SITS DOWN", "c", 170, 290, CREAM), ("TONIGHT.", "c", 230, 470, GOLD)]))
    T["e1"] = words([("THE BIG SCORE", "c", 190, 800, CREAM), ("LAST NIGHT. DOUBLE POINTS.", "c", 78, 935, CREAM)]); T["e2"] = words([("TONIGHT, 5:30 PM", "c", 120, 1070, GOLD), ("URBAN PLAYGROUND, AL HAIL NORTH", "w", 38, 1190, CREAM)])
    L = cv2.imread(R + "brand/heist/heist-logo.png", -1).astype(f32) / 255; L = cv2.resize(L, (560, int(560 * L.shape[0] / L.shape[1])), interpolation=cv2.INTER_AREA); c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32); h = L.shape[0]; c[270:270 + h, 260:820], a[270:270 + h, 260:820] = L[..., :3] * L[..., 3:], L[..., 3]; LOGO = (c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 16), 0, 1))
def one(i):
    t = i / FPS; on = lambda a, b: float(ss((t - a) / .16) * (1 - ss((t - b + .10) / .10))); rise = lambda a: 9 * (1 - float(ss((t - a) / .45)))
    if t < T0:                                    # part 1's own last shot: the door swings open and the camera goes in
        u = t / T0; k = min(719, 640 + int(i * 1.6)); a = rd(f"{VF}/{k:04d}.png"); z = 1.0 + .12 * u + 3.4 * float(ss((u - .52) / .55)) ** 2.0; o = cam(a, z, 455, 860); o = o * (1 - float(ss((t - T0 + .42) / .40))) * float(ss((t + .25) / .3)); o = put(o, T["open"], on(.25, T0 - .92), rise(.25))
    elif t < B(16):
        u = t - T0; k = min(119, int(round(u * FPS))); a = rd(f"{CL}/1/{k + 1:04d}.png"); q = float(ss((t - B(12) + .15) / 1.2)); a = a * (1 - float(ss((k - 105) / 14))) + P2 * float(ss((k - 105) / 14)); o = cam(a, 1 + .03 * u / 6 + .10 * float(ss((t - B(12)) / 2.6)), 540, 1230)
        o = o * (float(ss(u / .7)) * (.62 + .48 * q)); a0 = T0 + .75; o = put(o, T["who"], on(a0, B(11.3)), rise(a0)); o = put(o, T["no"], on(B(12) + .06, B(16)), rise(B(12) + .06))
    elif t < OUT:
        j = min(4, int((t + 1e-6 - B(16)) / B(4))); n, p, c, f0 = MEN[j]; u = t - B(16 + 4 * j); L = float(ss(u / .30)); m = int(round(u * FPS))
        o = rd(f"{CL}/{c}/{min(120, f0 + m + 1):04d}.png") if c else cam(P8, 1.10 + .13 * u / B(4), 470, 760); o = o * (.10 + .98 * L) + np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 500) / 500) ** 2))[..., None] * C(1, .62, .22) * .10 * L * (1 - float(ss((u - .15) / .8))); o = put(o, T[n], on(B(16 + 4 * j) + .16, B(20 + 4 * j)), rise(B(16 + 4 * j) + .16))
    else:                                         # all dark, only the chair and its lamp are left
        u = t - OUT; m = np.exp(-(((xx - 545) / 330) ** 2 + ((yy - 1080) / 560) ** 2) * .9)[..., None]; e = float(ss((t - CARD) / .5)); o = cam(P2, 1.13 + .02 * u, 540, 1230); q = float(ss((u - .30) / .7)); o = o * (m * q * (1 - .45 * e) + .30 * e * (1 - m) * 1.0); o = put(o, T["one"], on(B(37) + .05, CARD), rise(B(37) + .05))
        o = put(o, LOGO, float(ss((t - CARD) / .16))); o = put(o, T["e1"], float(ss((t - CARD) / .16)), 9 * (1 - float(ss((t - CARD) / .5)))); o = put(o, T["e2"], float(ss((t - B(43)) / .2))); o = o * (1 - float(ss((t - END + .45) / .4)))
    o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{DST}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mix(out):
    """Mixkit 76: its quiet opening under the door and the turning chair, drums when the chair is empty, the big bars on Hassan, silence, the last hits under the logo."""
    SR = 48000; mu = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", f"{WK}/../mus/76.mp3", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).astype(np.float64); N = int(END * SR); x = np.zeros((N, 2)); G0 = 20.62; t = np.arange(N) / SR
    def seg(t0, t1, m0, g=1., fi=.02, fo=.02): a, e = int(t0 * SR), min(N, int(t1 * SR)); q = mu[int(m0 * SR):][:e - a].copy(); n = len(q); w = np.ones(n); i, o = int(fi * SR), int(fo * SR); w[:i] *= np.linspace(0, 1, i); w[-o:] *= np.linspace(1, 0, o); x[a:a + n] += q * w[:, None] * g
    seg(0, B(12), G0 - B(12), 1.15, .3); seg(B(12), B(28), G0); seg(B(28), OUT, G0 + B(40), 1., .02, .05); seg(OUT + .3, CARD, G0 - (CARD - OUT - .3), 1.15, .5); seg(CARD, END, 91.43); x *= (1 - ss((t - END + 1.) / .95))[:, None]
    raw = f"{WK}/raw-chair.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0]); print("raw", lu, [round(float(20 * np.log10(np.sqrt((x[int(B(a) * SR):int(B(a + 4) * SR)] ** 2).mean()) + 1e-9)), 1) for a in range(0, 48, 4)])
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{DST}/%04d.jpg", "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out])
if __name__ == "__main__":
    if len(sys.argv) > 6 and sys.argv[5] == "mix": mix(sys.argv[6]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr = [int(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(NF)
    with Pool(4, start) as p: list(p.imap_unordered(one, fr, chunksize=1 if len(sys.argv) > 5 else 6))
