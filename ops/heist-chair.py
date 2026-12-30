#!/usr/bin/env python3
"""EP.09, THE VAULT part 2, THE CHAIR (second cut): one move through the vault door to a chair with its back to us; it turns, nobody; the five who want it, a bar each, then their eyes, faster; quiet; one sits down;
and we are thrown back out, the door slams on the track's last hits: the rest get locked out.  python3 ops/heist-chair.py <work> <clips> <door frames> <out dir> [n,n] ; ... mix out.mp4
<clips>/1..5/%04d.png = the owner's five moving clips (24 fps); <door>/in, /out = ops/heist-chair-door.py (see-through); pictures in brand/heist/nights/ep09/vault-part-2/art. Aamir (a minor) is the owner's picture unchanged, only the camera moves.
Music: "Achilles", Kevin MacLeod (incompetech.com), CC BY 4.0: THE CREDIT GOES IN THE CAPTION."""
import os, subprocess, sys, math
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; sys.path.insert(0, R + "ops"); from heist_chair_cut import *
WK, CL, DOOR, DST = sys.argv[1:5]; W, H, FPS = 1080, 1920, 24; f32 = np.float32; BT = .526
ART = R + "brand/heist/nights/ep09/vault-part-2/art/"; CREAM, GOLD = (250, 242, 228), (255, 204, 98); ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); C = lambda r, g, b: f32((b, g, r))
M0 = 19.45; TURN = 88; T1 = 27.21 - M0; T0 = T1 - TURN / FPS; BAR = lambda n: T1 + n * 4 * BT      # the drop: the chair faces us
MEN = [("HAMED", 149, "2", 44), ("QUSAI", 153, "3", 60), ("ALMUNTASER", 161, "4", 56), ("HASSAN", 187, "5", 24), ("AAMIR", 189, None, 0)]
EYES = [("03-hamed", 686, 780), ("04-qusai", 456, 852), ("05-almuntaser", 411, 936), ("06-hassan", 538, 800), ("08-vault-man", 401, 852)]; EB = [0, 1, 2, 3, 5, 8]      # beats
E0 = BAR(6); Q0 = E0 + 8 * BT; YANK = Q0 + 2.55; HIT, BOLTS = YANK + SLAM, YANK + BOLT; CARD = BOLTS + 1.75; END = CARD + 3.5; NF = int(END * FPS)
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
    global T, LOGO, P1, P2, P8, GR, EY
    cv2.setNumThreads(1); P1, P2, P8 = (rd(ART + n) for n in ("01-chair-from-behind.jpg", "02-chair-from-front-empty.jpg", "08-vault-man.jpg")); g = np.random.default_rng(9); GR = [cv2.GaussianBlur(cv2.resize(g.normal(0, 1, (H * 2 // 3, W * 2 // 3)).astype(f32), (W, H)), (0, 0), .7)[..., None] * .015 for _ in range(7)]
    EY = [cv2.imread(ART + n + ".jpg").astype(f32) / 255 for n, _, _ in EYES]; T = {n: words([(n, "c", 220, 262, CREAM), (f"{p} POINTS", "c", 92, 420, GOLD)]) for n, p, *_ in MEN}
    T.update(who=words([("WHO'S IN THE CHAIR?", "c", 150, 360, CREAM)]), no=words([("NOBODY. YET.", "c", 190, 360, CREAM)]), two=words([("2 POINTS APART.", "c", 190, 300, CREAM)]), one=words([("ONE SITS DOWN.", "c", 200, 400, CREAM)]), rest=words([("THE REST GET", "c", 170, 260, CREAM), ("LOCKED OUT.", "c", 230, 425, GOLD)]))
    T["e1"] = words([("THE BIG SCORE", "c", 190, 1330, CREAM), ("LAST NIGHT. DOUBLE POINTS.", "c", 78, 1465, CREAM)]); T["e2"] = words([("TONIGHT, 5:30 PM", "c", 130, 1590, GOLD), ("URBAN PLAYGROUND, AL HAIL NORTH", "w", 36, 1690, CREAM)])
    L = cv2.imread(R + "brand/heist/heist-logo.png", -1).astype(f32) / 255; L = cv2.resize(L, (620, int(620 * L.shape[0] / L.shape[1])), interpolation=cv2.INTER_AREA); c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32); h = L.shape[0]; c[200:200 + h, 230:850], a[200:200 + h, 230:850] = L[..., :3] * L[..., 3:], L[..., 3]; LOGO = (c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 16), 0, 1))
def room(d, k, n, a, t, dim=1.):
    """the 3D door frame over the painted room, both seen by the same camera"""
    y = (inn if d == "in" else out)(t)[0]; z = depth(y); b = cv2.warpAffine(a, f32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    q = cv2.imread(f"{DOOR}/{d}/{min(n - 1, k):04d}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; q = np.clip(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); s = np.clip(q[..., :3] + (q[..., :3] - cv2.GaussianBlur(q[..., :3], (0, 0), 1.6)) * .45, 0, 1); return s + b * dim * (1 - q[..., 3:])
def one(i):
    t = i / FPS; on = lambda a, b: float(ss((t - a) / .16) * (1 - ss((t - b + .10) / .10))); rise = lambda a: 9 * (1 - float(ss((t - a) / .45))); LAMP = .80
    if t < TIN: o = room("in", i, NIN, P1, t, LAMP) * float(ss((t + .15) / .3))
    elif t < BAR(1):                              # in the room: the same picture goes on, then the chair turns
        k = int(round((t - T0) * FPS)); a = P1 if k < 0 else rd(f"{CL}/1/{min(119, k) + 1:04d}.png"); f = float(ss(k / 5)) if 0 <= k < 5 else 1
        if f < 1: a = P1 * (1 - f) + a * f
        q = float(ss((t - T1 + .12) / .5)); z = 1 + .045 * ss((t - TIN) / (T1 - TIN)) + .13 * float(ss((t - T1) / 2.4)); o = cam(a, z, 540, 1180) * (LAMP + .30 * q)
    elif t < E0:
        j = min(4, int((t + 1e-6 - BAR(1)) / (4 * BT))); n, p, c, f0 = MEN[j]; s = BAR(1 + j); u = t - s; L = float(ss((u + .05) / .20)); m = int(round(u * FPS)); a = rd(f"{CL}/{c}/{min(120, f0 + m + 1):04d}.png") if c else P8; z = (1 if c else 1.08) + (.05 if c else .12) * (u / (4 * BT)) ** 1.5; o = cam(a, z, *((540, 900) if c else (470, 760)))
        o = o * (.25 + .85 * L); o = put(o, T[n], on(s + .06, s + 4 * BT), rise(s + .06))
    elif t < Q0:                                  # their eyes, a beat each, the last two longer
        b = (t - E0) / BT; j = next(j for j in range(5) if b < EB[j + 1]); _, x, y = EYES[j]; r = 1152 / 1080; x, y = x * r, y * r; u = (b - EB[j]) / (EB[j + 1] - EB[j]); w = 1152 / ((2.35 if j == 0 else 3.55) * (1 + .09 * u + .02 * j)); s = W / w; A = f32([[s, 0, 540 - x * s], [0, s, 900 - y * s]]); o = cv2.warpAffine(EY[j], A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        o = np.clip(o + (o - cv2.GaussianBlur(o, (0, 0), 2.4)) * .45, 0, 1); o = o * (.62 + .46 * float(ss((b - EB[j] + .12) / .3))) * (1 - .25 * float(ss((b - 7.4) / .6))); a = E0 + 3 * BT; o = put(o, T["two"], on(a + .06, Q0), rise(a + .06)) if b >= 3 else o
    elif t < YANK:                                # quiet: the chair and its lamp
        u = t - Q0; m = np.exp(-(((xx - 545) / 380) ** 2 + ((yy - 1060) / 620) ** 2) * .8)[..., None]; q = float(ss((u - .25) / .6)); v = float(ss((t - YANK + .5) / .5)); o = cam(P2, 1.10 - .10 * float(ss(u / (YANK - Q0))), 540, 1180) * (m * (1 - v) + LAMP * v) * q; o = put(o, T["one"], on(Q0 + .75, YANK - .08), rise(Q0 + .75))
    else:                                         # thrown out, the door slams, nine bolts go home
        u = t - YANK; k = int(round(u * FPS)); o = room("out", k, NOUT, P2, u, LAMP); e = float(ss((t - CARD) / .5)); o = o if u < TOUT else cam(o, 1 + .02 * (u - TOUT), 540, 860)
        for h, p in ((HIT, 15), (BOLTS, 9)):
            d = t - h
            if 0 <= d < .7: g = p * math.exp(-d * 7); o = cv2.warpAffine(o, f32([[1.02, 0, -10.8 + g * math.sin(d * 58)], [0, 1.02, -19 + g * math.cos(d * 47)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        o = o * (1 - .62 * e); o = put(o, T["rest"], on(BOLTS + .02, CARD), rise(BOLTS)); o = put(o, LOGO, float(ss((t - CARD) / .2))); o = put(o, T["e1"], float(ss((t - CARD - .15) / .2)), 9 * (1 - float(ss((t - CARD - .15) / .5)))); o = put(o, T["e2"], float(ss((t - CARD - .6) / .2))); o = o * (1 - float(ss((t - END + .45) / .4)))
    if TIN - .3 < t < T1: a0 = TIN + .02; o = put(o, T["who"], on(a0, T1 - .25), rise(a0))
    if T1 <= t < BAR(1): o = put(o, T["no"], on(T1 + .04, BAR(1)), rise(T1 + .04))
    o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{DST}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mix(out_):
    """the build under the door and the turning chair, the drop when it is empty; it stops dead for the quiet chair, and its own last hits are the door and the bolts"""
    SR = 48000; mu = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", os.environ.get("MUS", f"{WK}/../mus2/Achilles.mp3"), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).astype(np.float64); N = int(END * SR); x = np.zeros((N, 2)); t = np.arange(N) / SR
    def seg(t0, t1, m0, g=1., fi=.01, fo=.02): a, e = int(t0 * SR), min(N, int(t1 * SR)); q = mu[int(m0 * SR):][:e - a].copy(); n = len(q); w = np.ones(n); i, o = int(fi * SR), int(fo * SR); w[:i] *= np.linspace(0, 1, i); w[-o:] *= np.linspace(1, 0, o); x[a:a + n] += q * w[:, None] * g
    seg(0, Q0 + .10, M0, 1., .05, .16); seg(YANK - .02, END, 48.22)
    # the quiet: the track's own first low note, far away, so it is held breath and not a hole
    seg(Q0 + .2, YANK + .05, 52.0, 2.2, .4, .3)
    SN = f"{WK}/../v9/snd/"; low = ",lowpass=f=5200,aecho=.8:.5:70|130:.22|.12"      # part 1's own door (CC0, OpenGameArt): one slam, one set of bolts, each on a hit of the music
    def hit(p, r, g, at, af=low): q = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", SN + p, "-af", f"aresample={SR},asetrate={int(SR * r)},aresample={SR}" + af, "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2); e = np.abs(q).max(1); q = q[max(0, int(np.argmax(e > .12 * e.max())) - 60):]; q = q / (np.sqrt((q[:SR // 5] ** 2).mean()) + 1e-6) * .12; i = int(at * SR); n = min(len(q), N - i); x[i:i + n] += q[:n] * g
    hit("rpg/creak1.ogg", .42, .30, .25, ",lowpass=f=1800,aecho=.8:.6:90|170:.3|.2"); hit("imp/metal_slam_01.ogg", .55, 1.9, HIT); hit("imp/metal_close_01.ogg", .60, 1.5, BOLTS); hit("imp/metal_slam_01.ogg", .42, 1.1, BOLTS)
    x *= (1 - ss((t - END + .8) / .75))[:, None]; raw = f"{WK}/raw-chair.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0])
    print("raw", lu, "level each second", [int(round(float(20 * np.log10(np.sqrt((x[k * SR:(k + 1) * SR] ** 2).mean()) + 1e-6)))) for k in range(int(END))], dict(T1=round(T1, 2), E0=round(E0, 2), Q0=round(Q0, 2), YANK=round(YANK, 2), HIT=round(HIT, 2), BOLTS=round(BOLTS, 2), END=round(END, 2)))
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{DST}/%04d.jpg", "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out_])
if __name__ == "__main__":
    if len(sys.argv) > 6 and sys.argv[5] == "mix": mix(sys.argv[6]); sys.exit()
    os.makedirs(DST, exist_ok=True); fr = [int(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(NF)
    with Pool(4, start) as p: list(p.imap_unordered(one, fr, chunksize=1 if len(sys.argv) > 5 else 6))
