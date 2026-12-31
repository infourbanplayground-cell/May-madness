"""HEADLINERS, night 1: the GROUP and SEMI-FINAL films, one for each, made from the wall pictures (headliners-wall3d.py) and the night's own names.
  python3.13 ops/headliners-wall.py <scratch> state.json group A out.mp4        python3.13 ops/headliners-wall.py <scratch> state.json semi 1 out.mp4
<scratch>/wg = the group plates, <scratch>/ws = the semi plates. NIGHT=<session number, default the last>  POSTERS=1 = only the posters, as one picture.  TRACK=, AT=, BPM= = music, where it starts, its beat (default: Chipper, the owner's pick)."""
import os, OpenEXR      # pip install OpenEXR
import cv2, glob, json, subprocess, sys, datetime, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1); E = os.environ.get; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WK, STATE, KIND, KEY, OUT = sys.argv[1:6]; SRC = WK + ("/wg" if KIND == "group" else "/ws"); PRN = H + "/brand/headliners/looks/n1/p/"
HEADS = json.load(open(H + "/brand/headliners/heads.json")); f32 = np.float32; exr = lambda f: (lambda c: c["RGB"].pixels if "RGB" in c else c["RGBA"].pixels[..., :3])(OpenEXR.File(f).channels()).astype(np.float32)
PW, PH = 1200, 1800
RED, BONE, INK = (222, 38, 28), (238, 230, 210), (18, 16, 16); COL = {"A": RED, "B": (236, 168, 28), "C": (52, 140, 182), "D": (226, 104, 146), "E": (54, 132, 88)}
def font(f, s): return ImageFont.truetype({"r": WK + "/fnt/ProtestRevolution.ttf", "m": WK + "/fnt/PermanentMarker.ttf"}[f], int(s))
def text(im, s, box, f="r", fill=INK, size=400, rot=0, al="c"):
    """as large as its box allows; box = x0, y0, x1, y1"""
    x0, y0, x1, y1 = box
    while size > 12:
        b = font(f, size).getbbox(s)
        if b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0: break
        size *= .97
    w, h = b[2] - b[0], b[3] - b[1]; L = Image.new("L", (int(w) + 40, int(h) + 40), 0); ImageDraw.Draw(L).text((20 - b[0], 20 - b[1]), s, font=font(f, size), fill=255); a = np.asarray(L).astype(f32); a *= np.clip(NOISE[:a.shape[0], :a.shape[1]] * 9 + 7.4, .25, 1) if min(a.shape) and a.shape[0] <= PH and a.shape[1] <= PW * 2 else 1      # dry ink
    L = Image.fromarray(a.clip(0, 255).astype("uint8")).rotate(rot, Image.BICUBIC, True); cx = {"c": (x0 + x1) / 2, "l": x0 + w / 2, "r": x1 - w / 2}[al]; im.paste(Image.new("RGB", L.size, fill), (int(cx - L.width / 2), int((y0 + y1) / 2 - L.height / 2)), L)
r = np.random.default_rng(5); NOISE = cv2.GaussianBlur(r.standard_normal((PH, PW * 2)).astype(f32), (0, 0), 2.2) + cv2.resize(cv2.GaussianBlur(r.standard_normal((PH // 8, PW // 4)).astype(f32), (0, 0), 3), (PW * 2, PH)) * 2; NOISE /= NOISE.std() * 3
def band(im, y0, y1, fill, rot=0, x0=-60, x1=PW + 60):
    """a torn brush of ink across the poster"""
    m = np.zeros((PH, PW), f32); x = np.arange(PW); q = np.interp(x, np.linspace(0, PW, 90), np.random.default_rng(abs(int(y0))).uniform(-9, 9, 90)); yy = np.arange(PH)[:, None]; t = (x - PW / 2) * np.tan(np.radians(-rot)); m = ((yy > y0 + q + t) & (yy < y1 - q[::-1] + t) & (x > x0) & (x < x1)).astype(f32); im.paste(Image.new("RGB", im.size, fill), (0, 0), Image.fromarray((cv2.GaussianBlur(m, (0, 0), 1) * 255).astype("uint8")))
def player(im, pid, x, y, h, flip=False, clip=None):
    p = PRN + pid + ".webp"
    if not os.path.exists(p) or pid not in HEADS: text(im, "?", (x - h * .5, y - h * .6, x + h * .5, y + h * .6), fill=INK); return
    a = Image.open(p).convert("RGBA"); hx, hy, hh = HEADS[pid]; k = max(h / hh, (clip + 12 - y) / (a.getbbox()[3] - hy) if clip else 0)      # the shoulders always reach the name
    if flip: a = a.transpose(Image.FLIP_LEFT_RIGHT); hx = 1000 - hx
    a = a.resize((int(a.width * k), int(a.height * k)), Image.LANCZOS); L = Image.new("RGBA", im.size, (0, 0, 0, 0)); L.paste(a, (int(x - hx * k), int(y - hy * k)), a)
    if clip: q = np.asarray(L).copy(); q[int(clip):, :, 3] = 0; L = Image.fromarray(q)
    im.paste(L, (0, 0), L)
def foot(im, ink, y=1716):
    lg = Image.open(H + "/brand/headliners/logo/headliners-logo-for-" + ("white" if ink == INK else "black") + ".png").convert("RGBA"); lg = lg.crop(lg.getbbox()); lg = lg.resize((330, int(lg.height * 330 / lg.width)), Image.LANCZOS); im.paste(lg, (70, y - lg.height // 2), lg); text(im, DATE + ", Al Hail North", (520, y - 28, PW - 70, y + 28), "m", ink, 44, 0, "r")
def duo(im, a, b, y, h, base):
    """two heads at one height, bodies running down to the name"""
    q = [(b, PW * .705, y + h * .10, h * .95), (a, PW * .315, y, h)]
    def hides(f, g):      # how much of g's face f's arm or shoulder would cover
        L = Image.new("L", im.size, 0); T_ = Image.new("RGB", im.size, 0); player(T_, *f, False, base); return (np.asarray(T_).max(2) > 0)[int(g[2] - g[3] * .4):int(g[2] + g[3] * .4), int(g[1] - g[3] * .3):int(g[1] + g[3] * .3)].mean()
    if all(os.path.exists(PRN + v[0] + ".webp") for v in q) and hides(q[1], q[0]) > hides(q[0], q[1]) + .03: q = q[::-1]
    [player(im, *v, False, base) for v in q]
def poster(pair, i, col, tag):
    a, b = pair; A, B = NM[a], NM[b]; ground, ink, nb, ni = [(col, INK, INK, BONE), (BONE, INK, col, INK), (INK, BONE, BONE, INK), (BONE, INK, INK, BONE)][i % 4]; im = Image.new("RGB", (PW, PH), ground)
    if i % 4 == 1: band(im, -40, 520, col, -4)
    if i % 4 == 2: ImageDraw.Draw(im).ellipse((60, 130, PW - 60, 1210), fill=col)
    if i % 4 == 3: [ImageDraw.Draw(im).polygon([(PW / 2, 760), (PW / 2 + 1900 * np.cos(t), 760 + 1900 * np.sin(t)), (PW / 2 + 1900 * np.cos(t + .13), 760 + 1900 * np.sin(t + .13))], fill=col) for t in np.arange(0, 6.28, .2618)]; ImageDraw.Draw(im).rectangle((0, 0, PW, 170), fill=BONE); ImageDraw.Draw(im).rectangle((0, 1600, PW, PH), fill=BONE)
    text(im, tag, (70, 56, 700, 124), "m", ink, 66, 0, "l"); text(im, "Live", (800, 56, PW - 70, 124), "m", ink, 66, 0, "r"); duo(im, a, b, 560, 560, 1180); band(im, 1130, 1628, nb, 1.4); text(im, A, (70, 1165, PW - 70, 1385), "r", ni, 330, 1.4); text(im, "& " + B, (70, 1400, PW - 70, 1604), "r", ni, 330, 1.4); foot(im, ink, 1728); return im
def strip(s, ground, ink, w=1500, h=300):
    im = Image.new("RGB", (w, h), ground); text(im, s, (60, 40, w - 60, h - 40), "r", ink, 260); return im
def paperise(im):
    a = np.asarray(im).astype(f32) / 255; h, w = a.shape[:2]; p = cv2.resize(cv2.imread(H + "/brand/headliners/looks/n1/paper.webp").astype(f32).mean(2), (w, h)); p /= np.percentile(p, 80); n = cv2.resize(NOISE, (w, h)); a = a * np.clip(p, .75, 1.05)[..., None] + (np.clip(n * 1.4 - .62, 0, .5))[..., None] * (np.array(BONE) / 255 - a) * .7; return np.clip(a, 0, 1).astype(f32) ** 2.2 / .82

os.makedirs(WK + "/fnt", exist_ok=True)
for q in ("ProtestRevolution", "PermanentMarker"):
    if not os.path.exists(f"{WK}/fnt/{q}.ttf"): from fontTools.ttLib import TTFont; t = TTFont(f"{H}/brand/headliners/looks/n1/{q}.woff2"); t.flavor = None; t.save(f"{WK}/fnt/{q}.ttf")
D = json.load(open(STATE)); D = D.get("state", D); S = D["sessions"][int(E("NIGHT", 0)) - 1]; NM = {p["id"]: p["name"].strip() for p in D["players"]}; TM = {t["id"]: t for t in S["teams"]}; ids = lambda t: [q["id"] if isinstance(q, dict) else q for q in (t.get("players") or t.get("playerIds") or [t["p1Id"], t["p2Id"]])]
dt = datetime.date(*map(int, S["date"][:10].split("-"))); DATE = dt.strftime("%a ") + str(dt.day) + dt.strftime(" %b"); DATE = E("DATE_", DATE)
if KIND == "group":
    col = COL[KEY]; P = [ids(t) for t in S["teams"] if t.get("group") == KEY][:4]; TEX = {i + 1: poster(p, i, col, "Group " + KEY) for i, p in enumerate(P)}; TEX[5] = strip("Group " + KEY, INK, BONE, 1500, 317)
else:
    M = sorted(S["bracket"]["sf"], key=lambda m: m.get("slot", 0))[int(KEY) - 1]; (a1, a2), (b1, b2) = [ids(TM[M[k]]) for k in ("team1Id", "team2Id")]; col = RED if KEY == "1" else COL["B"]
    up = Image.new("RGB", (PW, PH), col); text(up, "Semi-final " + KEY, (70, 50, 760, 122), "m", INK, 70, 0, "l"); text(up, "Live", (800, 50, PW - 70, 122), "m", INK, 70, 0, "r"); duo(up, a1, a2, 365, 370, 700); band(up, 640, 830, INK, 1.2); text(up, NM[a1] + " & " + NM[a2], (50, 660, PW - 50, 812), "r", BONE, 260, 1.2)
    text(up, "Tonight", (70, 930, PW - 70, 1230), "r", INK, 420, 1.5); text(up, "One night only", (90, 1290, PW - 90, 1450), "m", INK, 200, 1.5); foot(up, INK, 1700)
    lo = Image.new("RGB", (PW, PH), BONE); text(lo, "Semi-final " + KEY, (70, 50, 760, 122), "m", INK, 70, 0, "l"); duo(lo, b1, b2, 1130, 440, 1460); band(lo, 1430, 1620, col, 1.2); text(lo, NM[b1] + " & " + NM[b2], (50, 1448, PW - 50, 1602), "r", BONE if col == RED else INK, 260, 1.2); foot(lo, INK, 1712); TEX = {1: up, 3: up, 2: lo, 5: strip("One of them plays the final", INK, BONE, 1620, 298)}
if E("POSTERS"):
    b = Image.new("RGB", (620 * len(TEX), 900), "#555"); [b.paste(t.resize((600, 600 * t.height // t.width)), (i * 620, 0)) for i, t in enumerate(TEX.values())]; b.save(OUT); sys.exit()
TX = {k: paperise(v) for k, v in TEX.items()}; TX = {k: [t, cv2.resize(t, None, fx=.4, fy=.4, interpolation=cv2.INTER_AREA)] for k, t in TX.items()}
def ink(f, wide):
    u = exr(f); I = np.floor(u[..., 2] + .02); fr = (u[..., 2] - I) < .25; out = np.ones(u.shape, f32)      # the back of a sheet is bare paper
    for k, ts in TX.items():
        m = (I == k) & fr
        if m.any(): t = ts[wide]; h, w = t.shape[:2]; c = cv2.remap(t, (u[..., 0] * (w - 1)).astype(f32), ((1 - u[..., 1]) * (h - 1)).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); out[m] = c[m]
    return out
FS = sorted(glob.glob(SRC + "/l*.exr")); W_, H_ = 1080, 1920; yy, xx = np.mgrid[0:H_, 0:W_].astype(f32); VG = 1 - .20 * np.clip((xx / W_ - .5) ** 2 * 2 + (yy / H_ - .5) ** 2 * 1.6, 0, 1)[..., None]; EXPO = float(E("EXPO", 1.0))
def tone(x):      # a film curve: soft shoulder, a little lift in the blacks
    x = x * EXPO; x = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); return np.clip(x, 0, 1) ** (1 / 2.2)
def one(f):
    n = int(os.path.basename(f)[1:5]); L = exr(f); L = cv2.resize(L, (W_, H_), interpolation=cv2.INTER_CUBIC).clip(0); us = sorted(glob.glob(f"{SRC}/u{n:04d}_?.exr")); wide = 1 if KIND == "group" and n > 140 else 0; K = sum(ink(u, wide) for u in us) / len(us); K = cv2.resize(K, (W_, H_), interpolation=cv2.INTER_AREA) if K.shape[1] != W_ else cv2.GaussianBlur(K, (0, 0), .45)
    x = tone(L * K) * VG; g = np.random.default_rng(n).standard_normal((H_, W_, 1)).astype(f32); g = cv2.GaussianBlur(g, (0, 0), .7)[..., None]; x = x + g * .020; return (x.clip(0, 1) * 255 + .5).astype("uint8")
if E("FRAME"): Image.fromarray(np.hstack([one(FS[int(i)])[::2, ::2] for i in E("FRAME").split(",")])).save(OUT); sys.exit()
RATE = float(E("BPM", "116.98")) / 4; T = len(FS) / RATE; trk = E("TRACK", WK + "/rk/Chipper.mp3"); at = E("AT", "43.34");  # 15 frames = one beat
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", f"{RATE:.4f}", "-i", "-", "-ss", at, "-t", f"{T:.3f}", "-i", trk, "-af", f"afade=t=in:d=0.04,afade=t=out:st={T - .5:.2f}:d=0.5,volume={E('GAIN', '-1.7')}dB,alimiter=limit=0.8:level=0", "-ar", "48000", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for i in range(0, len(FS), 24): [ff.stdin.write(a.tobytes()) for a in ex.map(one, FS[i:i + 24])]
ff.stdin.close(); ff.wait(); print(OUT, len(FS))
