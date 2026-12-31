#!/usr/bin/env python3
"""HEADLINERS: a night's reveal film, and its "Guess the sound" story.
python3 ops/headliners-reveal-film.py reveal|guess <night> <work> <out.mp4> [photo.jpg matte.png]        STILLS=0.5,3 = only those seconds, to <work>/st
The set is the taped speaker (ops/headliners-speaker3d.py, states in <work>/sp/f), the cone is moved by the night's own track (ops/headliners-music.py, <work>/hm). The tape comes off on the drop; the sound reaches a real player and he turns into that night's print.
GUESS NAMES NO GENRE. A reveal goes out at noon the day before its night, never earlier."""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datetime import date
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1); R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; f32 = np.float32; W, H, FPS, SR = 1080, 1920, 30, 48000
KIND, N, WK, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; SEA = json.load(open(R + "headliners-season.json")); G = next(g for g in SEA["genres"] if g["night"] == N); D8 = date.fromisoformat(G["date"]); DAY = f"{D8:%a} {D8.day} {D8:%b}"; SP = os.environ.get("SPK", WK + "/sp/day"); TMP = f"{WK}/rf-{KIND}{N}"; os.makedirs(TMP, exist_ok=True)
#          bpm of the track, seconds where its fullest stretch starts (ops/headliners-music.py best.json)
BPM = {1: 116.98, 2: 115, 3: 86, 4: 100, 5: 123, 6: 190, 7: 110, 8: 115, 9: 90, 10: 128}; BEAT = 60 / BPM[N] * (2 if BPM[N] > 140 else 1); START = json.load(open(WK + "/hm/best.json"))[str(N)]
DROP, MEET, END = 5.0, 5.0 + 2 * BEAT, 13.2
if KIND == "guess": END = 9.0
LIFT = ([5.0, 5.35, 6.55, 6.65], [0, 1, 1, 0]); INKC = f32((16, 14, 15)) / 255; NF = int(END * FPS); yy, xx = np.mgrid[0:H, 0:W].astype(f32); C = lambda r, g, b: f32((b, g, r)); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(np.clip(v, 0, 1)); Gs = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
def font(name):
    p = f"{TMP}/{name}.ttf"
    if not os.path.exists(p): from fontTools.ttLib import TTFont; f = TTFont(next(R + d + name + ".woff2" for d in ("brand/headliners/fonts/", f"brand/headliners/looks/n{N}/") if os.path.exists(R + d + name + ".woff2"))); [f["fvar"] and __import__("fontTools.varLib.instancer", fromlist=["x"]).instantiateVariableFont(f, {a.axisTag: a.maxValue if a.axisTag == "wght" else a.defaultValue for a in f["fvar"].axes}, inplace=True)] if "fvar" in f else 0; f.flavor = None; f.save(p)
    return p
# ---------------------------------------------------------------- sound
def sound():
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", f"{WK}/hm/n{N}.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2); n = int(END * SR); lead = DROP if KIND == "reveal" else 2.4; a = int((START - lead) * SR); a = a if a >= 0 else 0; m = x[a:a + n].copy()
    from scipy.signal import butter, sosfilt
    lo = sosfilt(butter(4, 300, output="sos", fs=SR), m, axis=0) * 1.5; mid = sosfilt(butter(3, 1500, output="sos", fs=SR), m, axis=0); t = np.arange(len(m)) / SR
    if KIND == "reveal": k = np.clip((t - DROP) / .03, 0, 1); lo *= (1 - .85 * ss((t - DROP + .32) / .1))[:, None]; m = lo * (1 - k[:, None]) + m * k[:, None]
    else: k = ss((t - 2.4) / .5); m = lo * (1 - k[:, None]) + mid * 1.1 * k[:, None]; op = np.interp(t, *LIFT)[:, None]; m = m * (1 - op) + x[a:a + n] * .95 * op      # the tape is lifted: a second of the real thing
    m = m / (np.sqrt((m[int((DROP if KIND == "reveal" else 2.4) * SR):] ** 2).mean()) + 1e-6) * .16; m *= (np.clip(t / .25, 0, 1) * (1 - ss((t - END + 1.1) / 1.05)))[:, None]; m = np.tanh(m); q = sosfilt(butter(3, [35, 170], "band", output="sos", fs=SR), m.mean(1)); h = SR // FPS; e = np.array([np.sqrt((q[i * h:i * h + h] ** 2).mean() + 1e-12) for i in range(min(NF, len(q) // h))]); e = np.concatenate([e, np.zeros(NF - len(e))]); p = np.array([np.percentile(e[max(0, i - 25):i + 26], 96) for i in range(NF)]) + 1e-5; return m, np.clip(e / p, 0, 1) ** 1.6
# ---------------------------------------------------------------- night 1's print: black dots on cream, red above a torn edge
def ht(L, cell, ang, sh): t = math.radians(ang); u = (xx * math.cos(t) + yy * math.sin(t)) * math.pi / cell; v = (-xx * math.sin(t) + yy * math.cos(t)) * math.pi / cell; return np.clip(((np.cos(u) * np.cos(v) + 1) / 2 * .92 + .04 - L) * sh + .5, 0, 1)[..., None]
def torn(y, amp, seed):
    r = np.random.default_rng(seed); e = np.zeros(W, f32)
    for k, a in ((9, 1), (40, .6), (150, .5), (500, .45)): e += np.interp(np.arange(W), np.linspace(0, W, k), r.normal(0, a, k))
    d = yy - (y + e[None] * amp - .05 * (xx - W / 2)); fl = cv2.resize(Gs(r.random((H // 2, W // 3)).astype(f32), 1.1), (W, H)); return np.clip((d + (fl - .5) * 240 * np.exp(-(d / 60) ** 2)) / 3, 0, 1)[..., None]
def rock(a, al):
    RED, CR, INK = C(226, 38, 28) / 255, C(233, 226, 210) / 255, C(11, 11, 12) / 255; L = a @ f32((.12, .5, .38)); c = cv2.createCLAHE(2.2, (5, 7)); m = al > .5; lm = c.apply((np.clip(L / np.percentile(L[m], 99.5), 0, 1) * 255).astype(np.uint8)).astype(f32) / 255; lo, hi = np.percentile(lm[m], (6, 97)); lm = np.clip((lm - lo) / (hi - lo), 0, 1) ** .60; lb = c.apply((np.clip(L / np.percentile(L[al < .1], 98), 0, 1) * 255).astype(np.uint8)).astype(f32) / 255; b = ht(.42 + .58 * lb, 12, 20, 5) * .5; bg = CR * (1 - b) + INK * b; red = 1 - torn(1040, 15, 3); bg = bg * (1 - red) + RED * red
    hl = Gs(cv2.dilate(al, np.ones((9, 9))), 1.5)[..., None]; bg = bg * (1 - hl) + CR * hl; p = ht(lm * .95 + .02, 6.2, 32, 5); e = Gs(al, 1.2)[..., None]; g = cv2.resize(cv2.imread(R + "brand/headliners/looks/n1/grain.webp", 0), (W, H)).astype(f32)[..., None]; return np.clip((bg * (1 - e) + (CR * (1 - p) + INK * p) * e) * (1 + .16 * (g / g.mean() - 1)), 0, 1)
import headliners_reveal_art as RA
ART = {1: (rock, "ProtestRevolution", C(11, 11, 12) / 255, 520, 330, 4, "PermanentMarker", C(14, 13, 13) / 255, C(246, 236, 214) / 255, "torn", None), **RA.ART}
def words(s, path, z, y, col, tr=0, rot=0., mx=940):
    F = ImageFont.truetype(path, z * 2)
    while F.getlength(s) + tr * 2 * (len(s) - 1) > mx * 2: z -= 2; F = ImageFont.truetype(path, z * 2)
    im = Image.new("L", (W * 2, z * 6)); d = ImageDraw.Draw(im); x = W - (F.getlength(s) + tr * 2 * (len(s) - 1)) / 2
    for ch in s if tr else [s]: d.text((x, z * 3), ch, font=F, fill=255, anchor="lm"); x += F.getlength(ch) + tr * 2
    if rot: im = im.rotate(rot, resample=3)
    return np.asarray(im.resize((W, z * 3), 1)).astype(f32)[..., None] / 255, int(y - z * 1.5), col
def put(o, w, k, dy=0., sh=.6):
    a, y, col = w
    if k <= 0: return o
    y0 = int(y + round(dy)); h = a.shape[0]; s, e = max(0, y0), min(H, y0 + h)
    if e <= s: return o
    q = a[s - y0:e - y0] * k
    if getattr(col, "ndim", 1) == 3: col = col[s - y0:e - y0]
    if sh: b = Gs(a, 9)[..., None][s - y0:e - y0] * k; o[s:e] *= 1 - sh * b
    o[s:e] = o[s:e] * (1 - q) + col * q; return o
def start():
    global SPK, T, MAN, LOGO, UP, EX, VIG, GR, PAN
    EX = np.load(TMP + "/ex.npy"); rd = lambda p: cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_CUBIC).astype(f32) / 255; SPK = {k[:-4]: p for k in sorted(os.listdir(SP)) if len(k) == 7 for p in [SP + "/" + k]}; VIG = (1 - .22 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2))[..., None]; GR = [np.random.default_rng(j).normal(0, 1.7, (H, W, 1)).astype(f32) for j in range(5)]; CREAM = C(246, 236, 214) / 255; A_, F_ = font("Anton-latin"), font("FamiljenGrotesk-latin")
    def pic(kind, w, y): l = Image.open(f"{R}brand/headliners/logo/headliners-logo-for-{kind}.png").convert("RGBA"); l = l.crop(l.getchannel("A").getbbox()); l = l.resize((w, round(l.height * w / l.width)), 1); h = l.height; q = np.zeros((h, W, 1), f32); c = np.zeros((h, W, 3), f32); x = (W - w) // 2; A = np.asarray(l, f32) / 255; q[:, x:x + w, 0] = A[..., 3]; c[:, x:x + w] = A[..., 2::-1]; return q, y, c      # the logo in its own colours, with the club's line
    T = {"night": words(f"NIGHT {WORDS[N].upper()}", A_, 150, 330, INKC, 6), "q": words("What does it sound like?", F_, 64, 466, INKC), "guess": words("GUESS THE SOUND", A_, 138, 330, INKC, 4), "gd": words(f"Night {WORDS[N]}, {DAY}", F_, 60, 456, INKC), "place": words("Al Hail North", F_, 48, 1722, CREAM)}; LOGO = pic("orange" if KIND == "guess" else "black", 430 if KIND == "guess" else 270 if N == 4 else 330, 1566 if N == 4 else 1548)
    if KIND == "reveal":
        m_ = cv2.imread(sys.argv[6], -1); m_ = m_[..., 3] if m_.ndim == 3 else m_; r = rd(sys.argv[5]); al = np.clip((cv2.resize(m_, (W, H)).astype(f32) / 255 - .4) / .35, 0, 1)
        nc, lb, stt, _ = cv2.connectedComponentsWithStats((al > .1).astype(np.uint8)); al = al * (lb == 1 + stt[1:, 4].argmax()); hx, hy = RA.head(al); z = float(np.clip((H - 700) / (H - hy), 1, 1.75)); M_ = f32([[z, 0, np.clip(480 - hx * z, W - W * z, 0)], [0, z, H - H * z]]); r, al = (cv2.warpAffine(q, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for q in (r, al)); al = np.clip(al, 0, 1)
        fn, wf, wc, wz, wy, wr, sf, pc, pi, ed, st = ART[N]; PAN = (pc, ed, RA.strip(st)); art = fn(r, al); dk = np.clip(r * np.clip(.36 / r.mean(), .8, 1.7), 0, 1); e = Gs(al, 1.2)[..., None]; w = words(G["genre"], font(wf), wz, wy, wc, 0, wr, 560 if N == 4 else 930); base = np.zeros((H, W, 1), f32); base[max(0, w[1]):w[1] + w[0].shape[0]] = w[0][max(0, -w[1]):]; MAN = (dk, art, base * (1 - e), wc)
        T["d1"] = words(f"{D8:%A} {D8.day} {D8:%B}", font(sf), 88, 1395 + 24 * bool(st), pi); T["d2"] = words("5:30 PM. Bring a partner.", F_, 54, 1487 + 16 * bool(st) + 10 * (N == 4), pi); T["place"] = (T["place"][0], T["place"][1], pi); LOGO = LOGO
HX = [0., 0.]
def cam(o, z, cx, cy): return cv2.warpAffine(o, f32([[z, 0, cx * (1 - z) + HX[0]], [0, z, cy * (1 - z) + HX[1]]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def spk(st, z=1., warm=1.): o = cv2.resize(cv2.imread(SPK[st]), (W, H), interpolation=cv2.INTER_CUBIC).astype(f32) / 255; return cam(o, z, 540, 960)
def panel(o, y0):
    a = np.clip((yy - RA.edge(PAN[1], y0)[None]) / 2, 0, 1)[..., None]; o = o * (1 - a) + PAN[0] * a
    if PAN[2] is not None and y0 < H: k = cv2.resize(PAN[2], (W, 66)); h = min(66, H - int(y0)); o[int(y0):int(y0) + h] = k[:h]
    return o
def one(i):
    HX[:] = [5 * math.sin(i * .037 + 1) + 3 * math.sin(i * .09 + 2), 5 * math.sin(i * .031 + 4) + 3 * math.sin(i * .101)]      # held by hand
    t = i / FPS; e = float(EX[i]); st = lambda p: f"{p}{int(round(e * 11)):02d}"; on = lambda a, b: float(ss((t - a) / .16) * (1 - ss((t - b) / .12))); rise = lambda a: 10 * (1 - float(ss((t - a) / .5)))
    if KIND == "guess":
        k = np.interp(t, [4.95, 5.4, 6.0, 6.45, 6.6], [-1, 4, 5, 4.6, -1]); o = spk(f"p{int(round(k)):02d}" if k >= 0 else st("t"), 1.02 + .05 * t / END); o = put(o, T["guess"], on(.25, 99), rise(.25), 0); o = put(o, T["gd"], on(.6, 99), rise(.6), 0); o = put(o, LOGO, on(.9, 99), 0, 0)
    elif t < 2.3: o = spk(st("t"), 1.02 + .03 * t); o = put(o, T["night"], on(.25, 2.2), rise(.25), 0); o = put(o, T["q"], on(.7, 2.2), rise(.7), 0)
    elif t < 4.05: o = cam(MAN[0], 1.03 + .035 * (t - 2.3), 540, 1000)
    elif t < DROP: k = min(25, int((t - 4.12) * FPS)); o = spk(f"p{k:02d}" if k >= 0 else st("t"), 1.08 + .05 * (t - 4.05), .4)
    elif t < MEET: o = spk(st("o"), 1.12 + .03 * e + .06 * (t - DROP), 1.4 * e)
    else:
        u = t - MEET; d, art, w, wc = MAN; D = np.hypot(xx - 540, (yy - 2050) * .9); rad = 2900 * float(ss(u / 1.0)); m = ss((rad - D) / 260)[..., None]; ed = np.exp(-((D - rad + 120) / 110) ** 2)[..., None] * (1 - float(ss((u - .7) / .4))); o = d * (1 - m) + art * m; k = float(ss((u - .95) / .12)); o = o * (1 - w * k) + wc * w * k; zz = 1.42 - .42 * float(ss((u - .75) / .9)); o = cam(o, zz + .012 * e * (u < 4.5) + .02 * u / 6, 420, 1000)
        b = MEET + 3.0; q = float(ss((t - b) / .35))
        if q > 0: dy = 640 * (1 - q); o = panel(o, 1290 + dy); [o := put(o, x, q, dy, 0) for x in (T["d1"], T["d2"], LOGO, T["place"])]
    o = o * VIG; o = np.where(o > .9, .9 + .1 * (1 - np.exp(-(o - .9) / .15)), np.maximum(o, 0)); o *= float(ss((t + .1) / .3)) * (1 - float(ss((t - END + .4) / .38))); cv2.imwrite(f"{TMP}/{i:04d}.jpg", np.clip(o * 255 + GR[i % 5], 0, 255).astype(np.uint8), [1, 95])
def gain(m): q = subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=m.astype(f32).tobytes(), capture_output=True).stderr.decode(); return -15 - float(q.rsplit("I:", 1)[1].split()[0])
if __name__ == "__main__":
    [font(k) for k in (["Anton-latin", "FamiljenGrotesk-latin"] + ([ART[N][1], ART[N][6]] if KIND == "reveal" else []))]      # a face that cannot load stops here, not in every worker for ever
    m, ex = sound(); np.save(TMP + "/ex.npy", ex); st = os.environ.get("STILLS"); fr = [int(float(v) * FPS) for v in st.split(",")] if st else range(NF)
    with Pool(int(os.environ.get("NP", 4)), start) as p: list(p.imap_unordered(one, fr, chunksize=1 if st else 8))
    if st: sys.exit()
    c = f"{'x'}"; r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", TMP + "/%04d.jpg", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-af", f"volume={gain(m):.2f}dB,alimiter=limit=0.84:level=false", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "19", "-maxrate", "9M", "-bufsize", "16M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{NF / FPS:.3f}", "-movflags", "+faststart", OUT], input=m.astype(f32).tobytes()); print(OUT, r.returncode, "ok")
