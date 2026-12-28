#!/usr/bin/env python3
"""EP.08's final film: THE INKING. The owner's final artwork starts as a pen drawing on paper, one pair and then the other; when the track lifts the
colour floods out from the net over the whole picture. The picture itself is never altered: the drawing is a filter of it, laid over and taken away.
  python3 ops/heist-ink.py <work> <art.png> frames [n,n,..] | mix out.mp4
<work>: now.json (/state), c.ttf w.ttf, a Mixkit track in TRACK (music only: the owner disliked track 521 and the added clicks). LIFT = where the track lifts, in seconds: ../mus/76.mp3 20.62, ../mus/371.mp3 29.54."""
import json, os, subprocess, sys
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)                                                                # before any fork, or the workers hang
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK, ART = sys.argv[1:3]; FPS = 30
TB, L, DUR = 3.2, 6.5, 13.6; N = int(DUR * FPS); W, H = 1080, 1920; PLAIN = os.environ.get("PLAIN"); OUT = f"{WK}/" + ("plain" if PLAIN else "ink")      # PLAIN=1: the picture itself from the first frame, film titles, no drawing (what the owner wanted)
CH = PLAIN and os.environ.get("CHAMPS")                                                 # with PLAIN: the champions' picture; from the cup, up to the faces, out to everything
if PLAIN: TB, L, DUR = (1.4, 3.9, 11.2) if CH else (3.3, 6.6, 13.4); OUT += "-ch" if CH else ""; N = int(DUR * FPS)
d = json.load(open(f"{WK}/now.json"))["state"]; PL = {p["id"]: p["name"] for p in d["players"]}; S = next(x for x in d["sessions"] if x["date"] == "2026-12-28"); TM = {t["id"]: t for t in S["teams"]}; B = S["bracket"]
nm = lambda i: PL[i].split()[0].upper(); pair = lambda t: f"{nm(TM[t]['p1Id'])} & {nm(TM[t]['p2Id'])}"
def road(t):
    o = []
    for r in ("qf", "sf"):
        m = next(m for m in B[r] if t in (m["team1Id"], m["team2Id"])); a, b = m["score"]["t1"], m["score"]["t2"]; o.append(f"{max(a, b)}–{min(a, b)}"); assert m["winner"] == ("team1" if m["team1Id"] == t else "team2")
    return f"QUARTER {o[0]}   ·   SEMI {o[1]}"
F = B["final"]; RIGHT = next(t for t in (F["team1Id"], F["team2Id"]) if "p_my657xvc_sb1x2" in (TM[t]["p1Id"], TM[t]["p2Id"])); LEFT = next(t for t in (F["team1Id"], F["team2Id"]) if t != RIGHT)
V = json.load(open(R + "heist-season.json")); ft = lambda f, s: ImageFont.truetype(f"{WK}/{f}.ttf", s)
PAPER = np.float32([205, 226, 240]); INK = np.float32([44, 18, 26]); ss = lambda x: (lambda v: v * v * (3 - 2 * v))(np.clip(x, 0, 1))
UP, DN, K = 300, 480, 2                                                              # the page carries on above and below the picture
def noise(h, w, cell, seed):
    return cv2.resize(np.random.default_rng(seed).random((h // cell + 2, w // cell + 2), np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
def title(rows):
    im = Image.new("RGBA", (936, 440)); q = ImageDraw.Draw(im); y = 0
    for s, f, z, c, tr in rows:
        while sum(ft(f, z).getlength(k) + tr * z for k in s) > 930: z -= 2
        w = sum(ft(f, z).getlength(k) + tr * z for k in s) - tr * z; x = (936 - w) / 2
        for k in s: q.text((x, y + z * .6), k, c + (255,), ft(f, z), anchor="lm"); x += ft(f, z).getlength(k) + tr * z
        y += int(z * 1.18)
    a = np.asarray(im).astype(np.float32); a[..., :3] = np.where(a[..., 3:] > 0, a[..., :3], 246); return a
def start():
    global COL, DRW, ORD, FLO, BOX, LOGO, EMB, GLOW
    cv2.setNumThreads(1); a = cv2.imread(ART); h, w = a.shape[:2]
    a = a.astype(np.float32); T, Z = np.float32([62, 22, 44]), np.float32([46, 16, 22]); y = np.arange(h, dtype=np.float32)[:, None, None]      # the edges melt into the page colour, so no smear
    k = ss(y / 90); a = a * k + T * (1 - k); k = ss((h - y) / 120); a = a * k + Z * (1 - k); top = np.ones((UP, w, 1), np.float32) * T; bot = np.ones((DN, w, 1), np.float32) * Z
    full = np.clip(np.vstack([top, a.astype(np.float32), bot]), 0, 255).astype(np.uint8); hh = full.shape[0]
    COL = cv2.resize(full, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4); s = cv2.GaussianBlur(COL, (0, 0), 1.6); COL = cv2.addWeighted(COL, 1.45, s, -.45, 0)
    G = cv2.cvtColor(COL, cv2.COLOR_BGR2GRAY).astype(np.float32); e = cv2.GaussianBlur(G, (0, 0), 1.7) - .965 * cv2.GaussianBlur(G, (0, 0), 4.6)
    line = np.clip(-(e - 1.5) / 5, 0, 1); black = np.clip((50 - cv2.GaussianBlur(G, (0, 0), 1.6)) / 14, 0, 1)
    yy, xx = np.mgrid[0:G.shape[0], 0:G.shape[1]].astype(np.float32); u = (xx + yy) / 5.5; dots = np.sin(u) ; tone = np.clip((112 - cv2.GaussianBlur(G, (0, 0), 5)) / 62, 0, 1)
    hatch = np.clip((dots - (1 - 1.5 * tone)) * 2.4, 0, 1) * .36 * (tone > .03)
    page = np.clip(np.minimum(yy - UP * K + 0, (UP + h) * K - yy) / 60, 0, 1); DRW = [(v * page * 255).astype(np.uint8) for v in (line, black, hatch)]
    n = .6 * noise(hh, w, 90, 3) + .4 * noise(hh, w, 26, 4); y, x = np.mgrid[0:hh, 0:w].astype(np.float32); net = 545.
    # the pen goes from the feet up, each half on its own clock
    o = 1 - (y - UP) / h; ORD = cv2.resize((-.62 + (TB + .27) * ss((x - net + 90 * (n - .5)) / 70 + .5)) + (o * .9 + n * .75) * 1.25, None, fx=K, fy=K)
    FLO = cv2.resize(np.abs(x - net) / 560 * .75 + np.abs(y - UP - 1000) / 1000 * .35 + n * .55, None, fx=K, fy=K)
    GLOW = np.zeros((hh, w), np.float32)
    for gx, gy in (((880, 300), (900, 700)) if CH else ((66, 158), (1050, 250))): GLOW += np.exp(-(((x - gx) ** 2 + (y - UP - gy) ** 2) / 150 ** 2))
    GLOW = cv2.resize(GLOW, None, fx=K, fy=K)
    BOX = [box(pair(LEFT), road(LEFT)), box(pair(RIGHT), road(RIGHT)), box("THE FINAL", "TONIGHT   ·   URBAN PLAYGROUND   ·   AL HAIL NORTH", 1), box("WINNERS TAKE THE SCORE", f"{V['voucher']} OMR VOUCHER EACH   ·   HEIST.URBANPADEL.OM", 1)]
    if PLAIN:
        C, O = (248, 240, 226), (255, 178, 96); BOX = [title([(pair(LEFT), "c", 128, C, 0), (road(LEFT), "w", 40, O, .08)]), title([(pair(RIGHT), "c", 128, C, 0), (road(RIGHT), "w", 40, O, .08)]), title([("THE FINAL", "c", 200, C, 0), ("EPISODE 8  ·  NO WAY BACK", "w", 40, O, .1)])]
    if CH:
        G = (255, 208, 100); hi, lw = max(F["score"].values()), min(F["score"].values()); wn = F["team1Id"] if F["winner"] == "team1" else F["team2Id"]; BOX = [title([("CHAMPIONS", "c", 180, G, 0), (pair(wn), "c", 96, C, 0), (f"{hi}–{lw} IN THE FINAL", "w", 38, O, .1)])]
    lo = Image.open(R + "brand/heist/heist-logo.png").convert("RGBA"); LOGO = np.asarray(lo.resize((270, int(270 * lo.height / lo.width)), Image.LANCZOS)).astype(np.float32)
    r = np.random.default_rng(8); EMB = np.c_[r.random(70) * W, r.random(70) * H, 26 + r.random(70) * 80, 1.2 + r.random(70) * 2.6, r.random(70) * 6.3]
def box(big, small, hot=0):
    """A comic caption box, drawn once."""
    w, h = 936, 214; im = Image.new("RGBA", (w + 16, h + 16)); q = ImageDraw.Draw(im); q.rectangle((14, 14, w + 14, h + 14), fill=(26, 18, 44, 255)); q.rectangle((0, 0, w, h), fill=((255, 45, 120) if hot else (246, 234, 211)) + (255,), outline=(26, 18, 44, 255), width=7)
    c = (255, 250, 238) if hot else (26, 18, 44); z = 150
    while ft("c", z).getlength(big) > w - 76: z -= 2
    y = 34; zz = 40
    while ft("w", zz).getlength(small) > w - 76: zz -= 1
    q.text((w / 2, 88), big, c + (255,), ft("c", z), anchor="mm"); q.text((w / 2, 175), small, c + (255,), ft("w", zz), anchor="mm"); return np.asarray(im).astype(np.float32)
def put(im, p, x, y, a=1.):
    h, w = p.shape[:2]; M = np.float32([[1, 0, x], [0, 1, y]]); al = cv2.warpAffine(p[..., 3], M, (W, H)) / 255 * a; rgb = cv2.warpAffine(p[..., 2::-1] * (p[..., 3:] / 255), M, (W, H)); sh = np.clip(cv2.GaussianBlur(al, (0, 0), 16) * 1.9, 0, .86 * a) if PLAIN and w > 900 else al; im *= (1 - np.maximum(al, sh))[..., None]; im += rgb * a
def cam(t):
    """Centre and width of the view in the picture's own pixels: one continuous move."""
    if CH:
        A = np.float32([846, 760 - 10 * t, 470 - 14 * t]); Bc = np.float32([600, 560 - 5 * (t - TB), 730 - 9 * (t - TB)]); C = np.float32([543, 860, 1080 - 5 * (t - L)]); v = A + (Bc - A) * ss((t - TB + .5) / 1.5); return v + (C - v) * ss((t - L + .12) / 1.5)
    A = np.float32([300, 800 - 16 * t, 594 - 6 * t]); Bc = np.float32([786, 790 - 12 * (t - TB), 590 - 6 * (t - TB)]); u = t - L; C = np.float32([543, 830, 1080 - 5 * u])
    v = A + (Bc - A) * ss((t - TB + .45) / 1.15); return v + (C - v) * ss((t - L + .12) / 1.5)
def one(i):
    t = i / FPS; cx, cy, vw = cam(t); s = W / vw / K; M = np.float32([[s, 0, W / 2 - cx * K * s], [0, s, H / 2 - (cy + UP) * K * s]]); wp = lambda a, bv=0: cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=bv)
    f = t - L; im = np.zeros((H, W, 3), np.float32); fl = np.clip((f * 1.25 - wp(FLO, 9)) / .05, 0, 1) if f > 0 else np.zeros((H, W), np.float32)
    if PLAIN: fl = np.ones((H, W), np.float32)
    if fl.min() < 1:
        o = wp(ORD, 99); im[:] = PAPER; im *= PG[..., None]; k = np.zeros((H, W), np.float32)
        for l, dl in zip(DRW, (0, .28, .5)): k = np.maximum(k, wp(l).astype(np.float32) / 255 * np.clip((t - o - dl) / .16, 0, 1))
        im = im * (1 - k[..., None]) + INK * k[..., None]
    if fl.max() > 0:
        c = wp(COL).astype(np.float32); g = wp(GLOW); c += g[..., None] * np.float32([90, 150, 235]) * (.16 + .05 * np.sin(t * 3.1) + .5 * np.exp(-max(0, f - (0 if PLAIN else .5)) * 2.2) * (f > 0 or not PLAIN)); im = im * (1 - fl[..., None]) + c * fl[..., None]
        if PLAIN: c = im; im = im * (1 + .35 * np.exp(-max(0, f) * 5) * (f > 0))
        rim = 0 * g if PLAIN else np.exp(-((f * 1.25 - wp(FLO, 9) - .02) / .045) ** 2); im += rim[..., None] * np.float32([70, 150, 255]) * .9 * (f < 2)
        a = 1 if PLAIN else ss((f - .8) / 1)
        if a > 0:
            e = np.zeros((H, W, 3), np.uint8)
            for x, y, v, r, p in EMB:
                yy = (y - v * t) % H; b = (.5 + .5 * np.sin(t * 2.2 + p)) * a * np.clip((yy - 150) / 300, 0, 1); cv2.circle(e, (int((x + 26 * np.sin(t * .8 + p)) * 8), int(yy * 8)), int(r * 8), (60 * b, 150 * b, 255 * b), -1, cv2.LINE_AA, 3)
            im += cv2.GaussianBlur(e, (0, 0), 1.3).astype(np.float32) * 1.1
    if PLAIN: yy = np.arange(H, dtype=np.float32)[:, None, None]; im *= 1 - (0 if CH else .82) * ss((yy - 1130) / 330) * (1 - ss((f + .1) / .7)) - (.94 * ss((yy - 1110) / 250) * ss((f + .1) / .7) if CH else .35) * ss((yy - 1430) / 200) * ss((f - .3) / .7)
    for b, a, z in ((0, L + .5, 99),) if CH else ((0, .5, TB - .2), (1, TB + .75, L - .15), (2, L + .7, 99)) if PLAIN else ((0, .75, TB - .2), (1, TB + .85, L - .05), (2, L + 1.5, L + 4.2), (3, L + 4.25, 99)):
        if a <= t < z: u = ss((t - a) / .28); q = 1 - ss((t - z + .16) / .16); put(im, BOX[b], 72, (1336 if CH else 1478 if b > 1 else 1330) + (0 if PLAIN else 46 * (1 - u)), u * q)
    if f > 1.2: put(im, LOGO, 405, 178, ss((f - 1.2) / .5))
    if PLAIN: im *= ss(t / .35)
    if t > DUR - .3: im *= ss((DUR - t) / .3)
    cv2.imwrite(f"{OUT}/{i:04d}.jpg", np.clip(im, 0, 255).astype(np.uint8), [1, 95])
PG = 1 - .06 * noise(H, W, 6, 9) - .05 * noise(H, W, 200, 10)
def mix(out):
    SR = 48000; n = int(DUR * SR); rd = lambda p, a=0: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    m = rd(f"{WK}/{os.environ["TRACK"]}", float(os.environ["LIFT"]) - L)[:n].copy(); m *= .5 / np.abs(m).max(); m[-int(SR * 1.8):] *= np.linspace(1, 0, int(SR * 1.8))[:, None] ** 1.3
    m[:9600] *= np.linspace(0, 1, 9600)[:, None]
    def add(p, t, g, tail=1.6):
        s = rd(p); s = s / np.abs(s).max(); a = int(np.abs(s).max(1).argmax()); i = int(t * SR) - a; h = s[max(0, -i):int(a + tail * SR)][:n - max(0, i)]; m[max(0, i):max(0, i) + len(h)] += h * g
    raw = f"{WK}/raw-{os.path.basename(OUT)}.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=m.astype(np.float32).tobytes(), check=True)
    lu = float(subprocess.run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("I:", 1)[1].split("LUFS")[0])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", f"{OUT}/%04d.jpg", "-i", raw, "-af", f"volume={-15 - lu:.2f}dB,alimiter=limit=.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-maxrate", "12M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], check=True)
if __name__ == "__main__":
    if sys.argv[3] == "mix": mix(sys.argv[4]); sys.exit()
    os.makedirs(OUT, exist_ok=True); fr = [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else range(N)
    with Pool(int(os.environ.get("P", 4)), start) as p: list(p.imap_unordered(one, fr, chunksize=6 if len(sys.argv) <= 4 else 1))
