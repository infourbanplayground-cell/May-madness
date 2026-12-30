#!/usr/bin/env python3
"""EP.09's night films, THE BOXES: groups (16 pairs), quarter-finals (8), each semi-final (4), the final (2). Faces and names from /state go into ops/heist-boxes3d.py's see-through boxes: about a minute a film.
python3 ops/heist-boxes.py <work> <state.json> <3D dir> groups|qf|semi1|semi2|final <out.mp4> [n,n = stills only]   DEMO=<YYYY-MM-DD> = another night's teams, to build it before tonight's draw
<work>: c.ttf w.ttf, cut/<id>.png (ops/heist-cutouts.py; missing = the masked "?" card), ../v2/door/in + v2/k for the way in. Music: Kevin MacLeod (incompetech.com), CC BY 4.0: THE CREDIT GOES IN THE CAPTION."""
import json, math, os, subprocess, sys
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; sys.path.insert(0, R + "ops"); from heist_chair_cut import inn, depth, NIN
WK, STATE, B3, KIND, OUTF = sys.argv[1:6]; ONLY = [int(v) for v in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
W, H, FPS, f32 = 1080, 1920, 24, np.float32; ss = lambda x: float(np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))); CREAM, GOLD, INK = (250, 242, 228), (255, 204, 98), (26, 14, 4)
MUS = dict(groups=("Spy_Groove", .02 + 4 * .5217 * 0, 1), qf=("RetroFuture_Clean", .655, 1), semi1=("Covert_Affair", .045, 1), semi2=("Covert_Affair", .045, 1), final=("Undaunted", 0, 1))
MODE = dict(groups="GROUP", qf="QF", final="FINAL").get(KIND, "SEMI"); DIR = f"{B3}/{MODE}"; MAP = json.load(open(f"{DIR}/map.json")); NF, PERIOD = MAP["nf"], MAP["nf"] / FPS
d = json.load(open(STATE)); d = d.get("state", d); PL = {p["id"]: p for p in d["players"]}; DAY = os.environ.get("DEMO", "2026-12-30"); S = next(x for x in d["sessions"] if x["date"] == DAY); TM = {t["id"]: t for t in S["teams"]}
pids = lambda t: [TM[t]["p1Id"], TM[t]["p2Id"]]
def short(i):
    n = PL[i]["name"].strip(); w = n.split()
    if len(n) <= 6: return n.upper()      # "big K" is a name, not a surname
    same = [p for p in LIVE if p != i and PL[p]["name"].split()[0].lower() == w[0].lower()]; return (w[0] if not same or len(w) == 1 else w[0] + " " + w[-1][0]).upper()
LIVE = [p for t in TM for p in pids(t)]; label = lambda t: " & ".join(short(p) for p in pids(t)); BR = S.get("bracket") or {}
rnd = lambda k: sorted(BR.get(k) or [], key=lambda m: m.get("slot", 0))
if KIND == "groups":
    G = sorted({t["group"] for t in S["teams"] if t.get("group")}); SETS = [[t["id"] for t in S["teams"] if t.get("group") == g] for g in G]; HEADS = [f"GROUP  {g}" for g in G] + ["8 GO THROUGH"]; assert all(len(x) == 4 for x in SETS), "groups are not four pairs each"
elif KIND == "qf": SETS = [[m["team1Id"], m["team2Id"]] for m in rnd("qf")]; HEADS = [f"QUARTER-FINAL {i + 1}" for i in range(4)] + ["4 GO THROUGH"]; assert len(SETS) == 4 and all(a in TM and b in TM for a, b in SETS), "quarter-finals not drawn"
elif KIND == "final": m = rnd("final") if isinstance(BR.get("final"), list) else [BR["final"]]; SETS = [[m[0]["team1Id"], m[0]["team2Id"]]]; HEADS = []
else: m = rnd("sf")[int(KIND[-1]) - 1]; SETS = [[m["team1Id"], m["team2Id"]]]; HEADS = []
TITLE = dict(groups=["16 PAIRS.", "16 BOXES."], qf=["8 BOXES", "LEFT."], semi1=["SEMI-FINAL 1"], semi2=["SEMI-FINAL 2"], final=["THE FINAL"])[KIND]
LINE = dict(groups="", qf="", semi1="WINNER PLAYS THE FINAL", semi2="WINNER PLAYS THE FINAL", final="LAST TWO BOXES. ONE TAKES THE NIGHT.")[KIND]
LOOP = MODE in ("GROUP", "QF"); T0 = 1.565 if KIND == "groups" else .66 if KIND == "qf" else .2; SPD = dict(groups=1.331, qf=2.0).get(KIND, 1.)      # a pair every beat and a half; "too long" (owner) at 1
BODY = PERIOD * len(SETS) / SPD if LOOP else 6.2; CARD = T0 + BODY + .3; END = CARD + 2.0; N = int(END * FPS)
font = lambda f, z: ImageFont.truetype(f"{WK}/{f}.ttf", z)
def fit(s, f, z, mw):
    while True:
        ft = font(f, z); b = ft.getbbox(s)
        if b[2] - b[0] <= mw or z < 12: return ft, b
        z -= 2
def tile(s, w, h, z, f="c", pad=30): im = Image.new("L", (w, h)); ft, b = fit(s, f, z, w - 2 * pad); ImageDraw.Draw(im).text(((w - b[0] - b[2]) / 2, (h - b[1] - b[3]) / 2), s, font=ft, fill=255); return np.asarray(im, f32) / 255
def words(rows, mw=940):
    c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32)
    for s, f, z, y, col in rows: im = Image.new("L", (W, H)); ft, b = fit(s, f, z, mw); ImageDraw.Draw(im).text(((W - b[2] - b[0]) / 2, y - (b[1] + b[3]) / 2), s, font=ft, fill=255); m = np.asarray(im, f32) / 255; a = np.maximum(a, m); c = c * (1 - m[..., None]) + f32(col[::-1]) / 255 * m[..., None]
    return c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 18) * 1.25, 0, 1)
def put(o, w, k): 
    if k <= .003: return o
    c, a, sh = w; return (o * (1 - .72 * k * sh)[..., None]) * (1 - k * a)[..., None] + c * k
PW, PH = 1152, 800
def person(i):
    f = f"{WK}/cut/{i}.png"
    if os.path.exists(f): a = cv2.imread(f, -1)
    else:
        a = cv2.imread(R + "brand/heist/heist-noface-cut.png", -1)      # no portrait yet: the masked one, cut out like everybody else
    a = a.astype(f32) / 255; al = a[..., 3]; n = np.arange(al.shape[1]); al = a[..., 3] = al * np.clip(np.minimum(n, n[::-1]) / 60, 0, 1);      # an arm the portrait cuts off fades out
    r = np.where((al > .6).sum(1) > 30)[0]; top = int(r[0]) if len(r) else 0; c = np.where((al[top:top + 330] > .6).any(0))[0]; cx = float((al[top + 40:top + 300] > .6).sum(0) @ np.arange(al.shape[1]) / max(1, (al[top + 40:top + 300] > .6).sum())); return a, top, cx
def pair(t):
    """a lit shadow box: the night's painting far back and out of focus, the two of them in front of it"""
    b = cv2.imread(ART[sum(map(ord, t)) % len(ART)]).astype(f32) / 255; s = max(PW / b.shape[1], PH / b.shape[0]) * 1.12; b = cv2.resize(b, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); y0, x0 = (b.shape[0] - PH) // 2, (b.shape[1] - PW) // 2; b = cv2.GaussianBlur(b[y0:y0 + PH, x0:x0 + PW], (0, 0), 11) * .62
    yy, xx = np.mgrid[0:PH, 0:PW].astype(f32); b += np.exp(-(((xx - PW / 2) / 430) ** 2 + ((yy - 250) / 300) ** 2))[..., None] * f32((.10, .30, .62)) * .62; Z = .86
    for i, x in list(zip(pids(t), (.315, .685)))[::-1]:
        a, top, cx = person(i); M = f32([[Z, 0, PW * x - cx * Z], [0, Z, 74 - top * Z]]); q = cv2.warpAffine(a[..., :3] * a[..., 3:], M, (PW, PH), flags=cv2.INTER_AREA); m = cv2.warpAffine(a[..., 3], M, (PW, PH), flags=cv2.INTER_AREA)[..., None]
        sh = cv2.GaussianBlur(np.roll(m[..., 0], (18, 14), (0, 1)), (0, 0), 24)[..., None]; b = b * (1 - .62 * sh); rim = np.clip(m[..., 0] - cv2.GaussianBlur(np.roll(m[..., 0], 7, 0), (0, 0), 5), 0, 1)[..., None]; b = q * 1.06 + rim * f32((.35, .62, 1.)) * .45 * m + b * (1 - m)
    b *= (1 - .42 * np.clip((yy - 420) / 380, 0, 1) ** 1.6)[..., None]; e = np.minimum(np.minimum(xx, PW - xx) / 70, np.minimum(yy + 10, PH - yy) / 70); return np.clip(b * (.35 + .65 * np.clip(e, 0, 1))[..., None], 0, 1.2)
def start():
    global ART, PIC, NAME, NUM, HD, EMPTY, TI, LN, LOGO, E1, GR, VIG
    cv2.setNumThreads(1); import glob; ART = sorted(glob.glob(R + "brand/heist/art/art-ep0*.jpg")); PIC, NAME = {}, {}
    for s in SETS:
        for t in s: PIC[t] = pair(t); NAME[t] = tile(label(t), 1200, 135, 118)
    k = 0; NUM = {}
    for s in SETS:
        for t in s: k += 1; NUM[t] = tile(f"{k:02d}", 460, 260, 210)
    NUM[None] = tile("?", 460, 260, 210); HD = [tile(h, 1720, 460, 300, pad=170) for h in HEADS]; EMPTY = np.zeros((PH, PW, 3), f32) + f32((.02, .07, .16)); yy, xx = np.mgrid[0:H, 0:W].astype(f32); VIG = (1 - .30 * np.clip(((xx - W / 2) / W * 1.2) ** 2 + ((yy - H / 2) / H * 1.1) ** 2, 0, 1))[..., None]
    TI = words([(s, "c", 230 if len(TITLE) > 1 else 190, (330 if len(TITLE) > 1 else 235) + 205 * i, CREAM if i == 0 else GOLD) for i, s in enumerate(TITLE)]); LN = words([(LINE, "c", 62, 368, GOLD)] if LINE else [("", "c", 20, 300, GOLD)])
    L = cv2.imread(R + "brand/heist/heist-logo.png", -1).astype(f32) / 255; L = cv2.resize(L, (700, int(700 * L.shape[0] / L.shape[1])), interpolation=cv2.INTER_AREA); c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32); h = L.shape[0]; c[470:470 + h, 190:890], a[470:470 + h, 190:890] = L[..., :3] * L[..., 3:], L[..., 3]; LOGO = (c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 16), 0, 1))
    E1 = words([("THE BIG SCORE", "c", 170, 1090, CREAM), ("LAST NIGHT. DOUBLE POINTS.", "c", 78, 1222, CREAM), ("LIVE NOW", "c", 130, 1370, GOLD), ("URBAN PLAYGROUND, AL HAIL NORTH", "w", 36, 1478, CREAM)]); g = np.random.default_rng(9); GR = [cv2.GaussianBlur(cv2.resize(g.normal(0, 1, (H * 2 // 3, W * 2 // 3)).astype(f32), (W, H)), (0, 0), .7)[..., None] * .014 for _ in range(7)]
def warp(im, q, inter=cv2.INTER_AREA): h, w = im.shape[:2]; return cv2.warpPerspective(im, cv2.getPerspectiveTransform(f32([[0, 0], [w, 0], [w, h], [0, h]]), f32(q)), (W, H), flags=inter)
_c = {}
def wall(t):
    """the 3D at time t since the first header, with tonight in it"""
    n = int(t / PERIOD) if LOOP else 0; f = int(round((t - n * PERIOD) * FPS)); 
    if LOOP and f >= NF: n, f = n + 1, 0
    f = min(f, NF - 1); q = cv2.imread(f"{DIR}/{f:04d}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; q = np.clip(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); al = q[..., 3:]; o = np.clip(q[..., :3] + (q[..., :3] - cv2.GaussianBlur(q[..., :3], (0, 0), 1.6)) * .45, 0, 1); m = MAP["frames"][f]
    A, B = MAP["frames"][f], None; bg = np.zeros((H, W, 3), f32)
    for c in m["cells"]:
        g = c["g"] + n; tm = SETS[g][c["i"]] if 0 <= g < len(SETS) else None
        ys = [p[1] for p in c["pic"]]
        if max(ys) > -40 and min(ys) < H + 40 and c["k"] > .01: im = PIC[tm] if tm else EMPTY; w = warp(im, c["pic"]); bg = np.maximum(bg, w * (.25 + .85 * min(1, c["k"] * 1.15)))
        for im, qd, inv in ((NAME.get(tm), c["plate"], 1), (NUM[tm], c["num"], c["k"] < .55)):
            ys = [p[1] for p in qd]
            if im is None or not inv or max(ys) < -60 or min(ys) > H + 60: continue
            box = warp(np.ones_like(im), qd); a = warp(im, qd)[..., None]
            if im is NAME.get(tm): v = ss((c["k"] - .55) / .35); a = a * v; pl = f32((.42, .70, .93)) * v + o * (1 - v); mk = cv2.GaussianBlur(box, (0, 0), 2)[..., None] * al; o = o * (1 - .62 * mk) + pl * .62 * mk
            o = o * (1 - a * .93 * al) + f32(INK[::-1]) / 255 * a * .93 * al
    for hd in m["heads"]:
        g = hd["g"] + n
        if 0 <= g < len(HD): a = warp(HD[g], hd["q"])[..., None]; bx = cv2.GaussianBlur(warp(np.ones_like(HD[g]), hd["q"]), (0, 0), 3)[..., None]; o = o * (1 - .35 * bx) + f32((.42, .72, .95)) * .35 * bx * .9; o = o * (1 - a * .95) + f32(INK[::-1]) / 255 * a * .95
    o = o + bg * (1 - al); br = np.clip(o - .80, 0, 1); return o + cv2.GaussianBlur(br, (0, 0), 14) * .7
def one(i):
    t = i / FPS; x = t - T0
    if KIND == "groups" and x < 0:      # in through the vault door of part 2, twice as fast: the wall of boxes was inside all along
        u = t * 3.9 / T0; k = min(NIN - 1, int(round(u * FPS))); y = inn(u)[0]; z = 1 - (1 - depth(y)) * .55; b = wall(0) * (.35 + .65 * ss(u / 3)); b = cv2.warpAffine(b, f32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT); q = cv2.imread(f"{WK}/../v2/door/in/{k:04d}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; q = np.clip(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); o = q[..., :3] + b * (1 - q[..., 3:])
    else:
        o = wall(min(max(0, x), BODY) * SPD); 
        if x < 0: o = o * ss(t / .5)
        if not LOOP:      # two boxes: the wall stands lower and a little further off, so the title has its own room above the players
            k = .86; w = int(W * k) // 2 * 2; q = cv2.resize(o, (w, int(H * k)), interpolation=cv2.INTER_AREA); q = cv2.copyMakeBorder(q, 0, 0, (W - w) // 2, (W - w) // 2, cv2.BORDER_REPLICATE); q = cv2.copyMakeBorder(q, 280, max(0, H - 280 - q.shape[0]), 0, 0, cv2.BORDER_REPLICATE)[:H]; o = q * np.clip((np.arange(H) + 60) / 420, .30, 1)[:, None, None].astype(f32)
        if not LOOP and x > PERIOD: z = 1 + .012 * (x - PERIOD); o = cv2.warpAffine(o, f32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if LOOP: o = put(o, TI, ss(t / .15) * (1 - ss((t - (.72 if KIND == "groups" else T0 - .1)) / .2)))
    else: o = put(o, TI, ss((x - .1) / .15) * (1 - ss((t - CARD) / .2))); o = put(o, LN, ss((x - 3.4) / .2) * (1 - ss((t - CARD) / .2)))
    e = ss((t - CARD) / .4); o = o * (1 - .88 * e); o = put(o, LOGO, ss((t - CARD) / .2)); o = put(o, E1, ss((t - CARD - .25) / .2)); o = o * (1 - ss((t - END + .35) / .3))
    o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{FD}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mix():
    nm, m0, g = MUS[KIND]; SR = 48000; raw = f"{B3}/{KIND}.wav"; m = m0 + float(os.environ.get("M0", 0)); lead = T0 if KIND != "qf" else T0; run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-ss", f"{m}", "-i", f"{WK}/../mus2/{nm}.mp3", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2)[:int(END * SR)].astype(float); n = len(x); t = np.arange(n) / SR; x *= (np.clip(t / .02, 0, 1) * (1 - np.clip((t - END + 1.1) / 1.05, 0, 1) ** 1.5))[:, None]
    subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0])
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{FD}/%04d.jpg", "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{N / FPS:.3f}", OUTF]); print(OUTF, N, round(END, 2), "s")
FD = f"{B3}/f-{KIND}"
if __name__ == "__main__":
    os.makedirs(FD, exist_ok=True); print([[label(t) for t in s] for s in SETS])
    if not ONLY: [os.remove(f"{FD}/{f}") for f in os.listdir(FD)]
    with Pool(4, start) as p: list(p.imap_unordered(one, ONLY or range(N), chunksize=1 if ONLY else 6))
    if not ONLY: mix()
