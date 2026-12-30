#!/usr/bin/env python3
"""The season as a swipe post made of ten short VIDEOS (4:5, 7.4 s each): the owner's own paintings, one padel ball rolling through all ten along the same gold wire, the music carrying on from slide to slide.
python3 ops/heist-recap-carousel.py <scratch> <state.json> <standings.json> <outdir> [slide numbers 1,2,.. | all] [frames: stills only]
Refuses until the last final has a winner. <scratch>: rc/ (pictures + depth .npy), g8/c.ttf w.ttf, mus3/m400.mp3 (Mixkit 400, the owner's pick)."""
import json, math, os, subprocess, sys
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; SC, ST, TB, OUT = sys.argv[1:5]; WHICH = list(range(1, 11)) if len(sys.argv) < 6 or sys.argv[5] == "all" else [int(v) for v in sys.argv[5].split(",")]; STILL = [int(v) for v in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
W, H, FPS, f32 = 1080, 1350, 24, np.float32; BAR = 2.474; LEN = 3 * BAR; N = int(LEN * FPS); CREAM, GOLD, PINK, INK = (250, 242, 228), (255, 204, 98), (255, 72, 136), (26, 14, 4); WIRE = 1272
ss = lambda x: float(np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))); out5 = lambda x: 1 - (1 - min(1, max(0, x))) ** 5
d = json.load(open(ST)); d = d.get("state", d); NS = {p["id"]: p["name"].strip() for p in d["players"]}; SS = [s for s in d["sessions"] if s["teams"]]; TAB = json.load(open(TB))["table"]; assert len(SS) == 9
def champs(s): f = s["bracket"]["final"]; assert f and f.get("winner"), "the last final has no winner yet"; t = next(t for t in s["teams"] if t["id"] == f[f["winner"] + "Id"]); return t["p1Id"], t["p2Id"]
sh = lambda i: {"Asaad al Waili": "ASAAD", "Said Eisry": "SAID"}.get(NS[i], NS[i].split()[0].upper()); CH = [" & ".join(sh(i) for i in champs(s)) for s in SS]
RC = {}      # points after every night, by the app's own engine (ops/heist-standings.mjs)
for r in json.load(open(TB))["race"]: RC[r["id"]] = r["pts"]
HA, AA = "p_mptqpbkf_p7qv5", "p_mqf8rb1i_seau4"; P1, P2, P3 = TAB[:3]; assert P1["pts"] > P2["pts"] > P3["pts"], "level on points: ask the owner"; assert [P1["id"], P2["id"]] == [AA, HA]
A9 = (RC[AA] + [P1["pts"]])[:9]; H9 = (RC[HA] + [P2["pts"]])[:9]; A9[8], H9[8] = P1["pts"], P2["pts"]; GAP = [a - b for a, b in zip(A9, H9)]; sg = [g > 0 for g in GAP if g]; TURNS = sum(a != b for a, b in zip(sg, sg[1:])); P8 = (A9[7], H9[7])
sf = next(m for m in SS[8]["bracket"]["sf"] if m["slot"] == 2); q = sf["score"]; SFS = f"{max(q.values())}\u2013{min(q.values())}"; NP = json.load(open(TB))["playersIn"]
third = {"p_mvpa1bm9_klp6c": "t3q", "p_mptqpbkf_q9xn7": "t3a"}[P3["id"]]
stat = lambda p: f"{p['titles']} NIGHT{'S' if p['titles'] != 1 else ''} WON.  {p['finals']} FINALS."
def tl(p): T = [champs(s) for s in SS]; return sum(p["id"] in t for t in T), sum(p["id"] in {i for t in s["teams"] if t["id"] in (s["bracket"]["final"]["team1Id"], s["bracket"]["final"]["team2Id"]) for i in (t["p1Id"], t["p2Id"])} for s in SS)
def stat(p): a, b = tl(p); return f"{a} NIGHT{'S' if a != 1 else ''} WON. {b} FINALS PLAYED."
# (picture, looked-at point, small line, big line, gold line)
SL = {1: [("n4", 540, 470), ("n2", 540, 470), ("n7", 540, 620), ("n3", 540, 430), ("n6", 540, 560), ("n8", 540, 520)],
 2: [("n1", 560, 520, "NIGHT 1", "THEY WON IT TOGETHER.", "HASSAN & AAMIR")],
 3: [("n2", 540, 500, "NIGHT 2", CH[1], ""), ("n3", 540, 420, "NIGHT 3", CH[2], ""), ("n4", 540, 460, "NIGHT 4", CH[3], "")],
 4: [("n5", 540, 520, "NIGHT 5", CH[4], ""), ("n6", 540, 560, "NIGHT 6", CH[5], ""), ("n7", 560, 640, "NIGHT 7", CH[6], "")],
 5: [("n8", 520, 560, "NIGHT 8", CH[7], f"AAMIR GOES AHEAD, {P8[0]} TO {P8[1]}.")],
 6: [("hassan", 480, 1080, "NIGHT 9", "FIRST PLAYED SECOND.", "HASSAN V AAMIR, SEMI-FINAL"), ("aamir", 540, 460, "NIGHT 9", f"AAMIR WON IT, {SFS}.", "ONE GAME DECIDED THE SEASON"), ("n9", 540, 620, "NIGHT 9", CH[8], "WIN THE LAST NIGHT")],
 7: [], 8: [(third, 540, 480, "3RD", sh(P3["id"]) if P3["id"] != "p_mptqpbkf_q9xn7" else "ALMUNTASER", f"{P3['pts']} POINTS")], 9: [("l4", 540, 470, "2ND", "HASSAN SALHI", f"{P2['pts']} POINTS")], 10: [("aamir8", 540, 470, "CHAMPION OF MUSCAT HEIST", "AAMIR AL SAADI", f"{P1['pts']} POINTS")]}
font = lambda f, z: ImageFont.truetype(f"{SC}/g8/{f}.ttf", z)
def text(rows, mw=960):
    a = np.zeros((H, W), f32); c = np.zeros((H, W, 3), f32)
    for s, f, z, y, col in rows:
        if not s: continue
        while font(f, z).getlength(s) > mw: z -= 2
        im = Image.new("L", (W, H)); ft = font(f, z); b = ft.getbbox(s); ImageDraw.Draw(im).text(((W - b[0] - b[2]) / 2, y - (b[1] + b[3]) / 2), s, font=ft, fill=255); m = np.asarray(im, f32) / 255; a = np.maximum(a, m); c = c * (1 - m[..., None]) + f32(col[::-1]) / 255 * m[..., None]
    return c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 20) * 1.35, 0, 1)
def put(o, w, k, dy=0):
    if k <= .003: return o
    c, a, s = w
    if dy: M = f32([[1, 0, 0], [0, 1, dy]]); c, a, s = (cv2.warpAffine(v, M, (W, H)) for v in (c, a, s))
    return (o * (1 - .72 * k * s)[..., None]) * (1 - k * a)[..., None] + c * k
def pic(k):
    global CA
    if k not in CA:
        a = cv2.imread(f"{SC}/rc/{k}.jpg").astype(f32) / 255; dp = np.load(f"{SC}/rc/{k}.npy").astype(f32); h = int(1080 * a.shape[0] / a.shape[1])
        if a.shape[1] != 1080: a, dp = cv2.resize(a, (1080, h)), cv2.resize(dp, (1080, h))
        CA[k] = (np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), 1.5)) * .3, 0, 1), cv2.GaussianBlur(dp, (0, 0), 3))
    return CA[k]
def view(k, fx, fy, e, sg=1, z0=1.10, z1=1.30, dim=1.):
    """into a painting, near things faster than far ones; e 0..1"""
    I, D = pic(k); h = I.shape[0]; z = z0 + (z1 - z0) * e; cx = float(np.clip(540 + (fx - 540) * e, 540 / z + 6, 1074 - 540 / z)); cy = float(np.clip(fy + 60, 560 / z + 6, max(560 / z + 6, h - 790 / z))); X0, Y0 = cx + (XX - 540) / z, cy + (YY - 560) / z; X, Y = X0, Y0; a = .04 + .14 * e; sw = 22 * sg * (e - .5)
    for _ in range(4): dd = cv2.remap(D, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .45; X = X0 - (X0 - cx) * dd * a - dd * sw; Y = Y0 - (Y0 - cy) * dd * a
    o = cv2.remap(I, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); dd = cv2.remap(D, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[..., None]; lx = 540 + sg * (1500 * e - 850); lt = np.exp(-(((XX - lx - YY * .18) / 300) ** 2))[..., None]
    return o * (.92 + .40 * lt * dd) * dim * (1 - .80 * np.clip((YY - 760) / 480, 0, 1) ** 1.2)[..., None]
def ball(o, x, y, rot, trail=None):
    """the season's ball: lit from above left, its seam turning as it rolls"""
    r = 33; s = 4; n = (2 * r + 6) * s; yy, xx = np.mgrid[0:n, 0:n].astype(f32); u, v = (xx - n / 2) / (r * s), (yy - n / 2) / (r * s); rr = u * u + v * v; m = np.clip((1 - np.sqrt(rr)) * r * s / 3, 0, 1); zz = np.sqrt(np.clip(1 - rr, 0, 1)); li = np.clip(-.45 * u - .62 * v + .64 * zz, 0, 1); c, sn = math.cos(rot), math.sin(rot); a, b = u * c + v * sn, -u * sn + v * c; seam = np.exp(-((a * a * 1.6 + zz * .25 - .52 - b * .55) / .055) ** 2) * (zz > .05); col = f32((.10, .86, .80)) * (.28 + .86 * li)[..., None]; col = col * (1 - .75 * seam[..., None]) + f32((.95, 1, 1)) * (.4 + .6 * li)[..., None] * .75 * seam[..., None] + (li ** 14)[..., None] * .35
    col, m = cv2.resize(col * m[..., None], None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA), cv2.resize(m, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA); k = col.shape[0]; M = f32([[1, 0, x - k / 2], [0, 1, y - k / 2]]); C, A = cv2.warpAffine(col, M, (W, H)), cv2.warpAffine(m, M, (W, H)); g = np.exp(-(((XX - x) ** 2 + (YY - y) ** 2) / (2 * 75 ** 2)))[..., None]; o = o + g * f32((.10, .42, .55)) * .55; return o * (1 - A[..., None]) + C
def wire(o, x):
    im = np.zeros((H, W), f32); cv2.line(im, (0, WIRE + 34), (W, WIRE + 34), .30, 3, cv2.LINE_AA); g = np.clip(1 - (x - XX) / 520, 0, 1) * (XX < x) * .9; im = im * (1 + 2.2 * g); return o + im[..., None] * f32((.38, .80, 1.)) + cv2.GaussianBlur(im, (0, 0), 7)[..., None] * f32((.20, .55, 1.)) * 1.2
def start():
    global CA, YY, XX, TX, GR, LOGO, VIG
    cv2.setNumThreads(1); CA = {}; YY, XX = np.mgrid[0:H, 0:W].astype(f32); VIG = (1 - .28 * np.clip(((XX - 540) / W * 1.2) ** 2 + ((YY - 640) / H * 1.2) ** 2, 0, 1))[..., None]; TX = {}
    for k, L in SL.items():
        if k == 1: TX[1] = text([("THE SEASON", "c", 250, 860, CREAM), (f"9 NIGHTS. {NP} PLAYERS. 1 CHAMPION.", "c", 92, 1030, GOLD), ("SWIPE  \u203a\u203a\u203a", "w", 40, 1130, CREAM)]); continue
        TX[k] = [text([(a, "w", 46, 868, GOLD), (b, "c", 150, 985, CREAM), (c, "c", 80, 1112, GOLD)] + ([(stat({8: P3, 9: P2, 10: P1}[k]), "w", 34, 1186, CREAM)] if k in (8, 9, 10) else [])) for _, _, _, a, b, c in L]
    TX[7] = [text([("THE LEAD CHANGED HANDS", "c", 100, 150, CREAM), (f"{TURNS} TIMES.", "c", 130, 262, GOLD), ("AAMIR IN FRONT", "w", 34, 385, GOLD), ("HASSAN IN FRONT", "w", 34, 1165, PINK)]), text([(f"AAMIR WINS BY {GAP[8]}.", "c", 104, 1075, CREAM)])]
    L = cv2.imread(R + "brand/heist/heist-logo.png", -1).astype(f32) / 255; L = cv2.resize(L, (230, int(230 * L.shape[0] / L.shape[1])), interpolation=cv2.INTER_AREA); c, a = np.zeros((H, W, 3), f32), np.zeros((H, W), f32); h = L.shape[0]; c[46:46 + h, 806:1036], a[46:46 + h, 806:1036] = L[..., :3] * L[..., 3:], L[..., 3]; LOGO = (c, a, np.clip(cv2.GaussianBlur(a, (0, 0), 14), 0, 1)); g = np.random.default_rng(4); GR = [g.normal(0, .012, (H, W, 1)).astype(f32) for _ in range(6)]
def chart(t):
    """night by night, who was in front and by how much: the ball plays it"""
    o = view("n9", 540, 620, t / LEN, dim=.16); X = [110 + i * 107.5 for i in range(9)]; mid = 775; Yv = [mid - g * 13. for g in GAP]; Yv = [max(430, min(1120, y)) for y in Yv]; p = 8 * ss((t - .25) / (LEN - 2.6)); im = np.zeros((H, W, 3), f32); cv2.line(im, (70, mid), (1010, mid), (.45, .45, .5), 2, cv2.LINE_AA); pts = []
    for s in np.arange(0, p + .001, .04): i = min(7, int(s)); u = s - i; pts.append((X[i] + (X[i + 1] - X[i]) * u, Yv[i] + (Yv[i + 1] - Yv[i]) * ss(u)))
    for a, b in zip(pts, pts[1:]): c = GOLD if a[1] + b[1] < 2 * mid else PINK; cv2.line(im, tuple(int(v * 8) for v in a), tuple(int(v * 8) for v in b), tuple(float(v) / 255 for v in c[::-1]), 9, cv2.LINE_AA, 3)
    o = o + im + cv2.GaussianBlur(im, (0, 0), 12) * .9; pil = Image.new("L", (W, H)); dr = ImageDraw.Draw(pil)
    for i in range(9):
        if p + .02 < i: break
        g = GAP[i]; s = "LEVEL" if g == 0 else f"+{abs(g)}"; f = font("c", 46 if g else 34); w = f.getlength(s); y = Yv[i] - 78 if g >= 0 else Yv[i] + 26; dr.text((min(1050 - w, max(30, X[i] - w / 2)), y), s, font=f, fill=255); f = font("w", 24); w = f.getlength(str(i + 1))
        cv2.circle(o, (int(X[i]), int(Yv[i])), 11, tuple(float(v) / 255 for v in (GOLD if g > 0 else PINK if g < 0 else CREAM)[::-1]), -1, cv2.LINE_AA)
    a = (np.asarray(pil, f32) / 255)[..., None]; s = cv2.GaussianBlur(a, (0, 0), 8)[..., None]; o = o * (1 - .8 * np.clip(s * 1.5, 0, 1)); o = o * (1 - a) + f32(CREAM[::-1]) / 255 * a; x, y = pts[-1] if pts else (X[0], Yv[0]); o = ball(o, x, y, x / 33); o = put(o, TX[7][0], ss(t / .15)); 
    return put(o, TX[7][1], ss((t - LEN + 2.1) / .2)) if t > LEN - 2.2 else o
def frame(k, t):
    x = -50 + 1180 * (t / LEN)
    if k == 7: o = chart(t); o = wire(o, -60 if t < LEN else x)
    elif k == 1:
        st = 2 * BAR / 4; i = min(5, int(t / st)); u = t / st - i; n, fx, fy = SL[1][i]; o = view(n, fx, fy, .15 + .75 * u, 1 if i % 2 else -1, 1.08, 1.34); o = o * (1 + .35 * math.exp(-u * 9) * (i > 0)); o = put(o, TX[1], 1)
    else:
        L = SL[k]; n = len(L); st = LEN / n; i = min(n - 1, int(t / st)); u = t / st - i; p, fx, fy = L[i][:3]; o = view(p, fx, fy, u if n > 1 else .1 + .9 * u, 1 if (k + i) % 2 else -1, z1=1.26 if n > 1 else 1.38); o = o * (1 + .5 * math.exp(-u * st * 6) * (i > 0 or k > 1)); a = out5((u * st - .02) / .4) if i or k > 1 else 1; o = put(o, TX[k][i], max(.0, min(1, a * 1.1)) if t > .02 else 1, 34 * (1 - a) if t > .02 else 0)
    if k == 10:      # gold falls on the champion
        r = np.random.default_rng(8); im = np.zeros((H, W, 3), f32)
        for _ in range(150): a, b, v, s, ph = r.uniform(0, W), r.uniform(0, H), r.uniform(90, 240), r.uniform(5, 13), r.uniform(0, 6.3); yy = (b + v * t) % (H + 40) - 20; xx = a + 24 * math.sin(ph + t * 2); w = abs(math.cos(ph + t * 5)); cv2.ellipse(im, (int(xx), int(yy)), (max(1, int(s * w)), int(s * .55) + 1), ph * 57 + t * 90, 0, 360, tuple(float(q) * (.45 + .55 * w) for q in (.25, .72, 1.)), -1, cv2.LINE_AA)
        m = im.max(2, keepdims=True) > .05; keep = np.clip(1 - TX[10][0][1] * 3, 0, 1)[..., None]; o = np.where(m & (keep > .5), o * .15 + im * .9, o)
    if k != 7: o = wire(o, x); o = ball(o, x, WIRE, x / 33)
    o = put(o, LOGO, 1) if k != 7 else o; return o
def one(a):
    k, i = a; t = i / FPS; cuts = {1: [j * BAR / 2 for j in range(1, 6)]}.get(k, [j * LEN / max(1, len(SL[k])) for j in range(1, len(SL[k]))]); o = frame(k, t)
    for c in [0] + cuts:      # the camera is knocked by the beat
        z = t - c
        if (c or k > 1) and 0 <= z < .4: q = 9 * math.exp(-z * 10); o = cv2.warpAffine(o, f32([[1.014, 0, -7.5 + q * math.sin(z * 55)], [0, 1.014, -9 + q * math.cos(z * 47)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    b = np.clip(o - .85, 0, 1); o = o + cv2.GaussianBlur(b, (0, 0), 14) * .5; o = np.clip(o * VIG + GR[i % 6], 0, 1); cv2.imwrite(f"{SC}/rc/f/{k:02d}-{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mux(k):
    m0 = 13.86 - 2 * BAR + (k - 1) * LEN; m0 = m0 if m0 + LEN < 95 else 13.86 + (m0 - 95); src = f"{SC}/mus3/m400.mp3"; r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", str(m0), "-t", str(LEN), "-i", src, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr; g = -14.8 - float(r.rsplit(" I:", 1)[1].split("LUFS")[0]); f = f"{OUT}/recap-{k:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{SC}/rc/f/{k:02d}-%04d.jpg", "-ss", str(m0), "-t", str(N / FPS), "-i", src, "-af", f"volume={g:.2f}dB,alimiter=limit=0.80:level=false,afade=t=in:d=0.02,afade=t=out:st={N / FPS - .12:.3f}:d=0.12", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", f], check=True); print(f, flush=True)
if __name__ == "__main__":
    os.makedirs(f"{SC}/rc/f", exist_ok=True); os.makedirs(OUT, exist_ok=True); print("champions", CH, "| gap", GAP, "turns", TURNS, "| 3rd", NS[P3["id"]], P3["pts"], stat(P1), stat(P2), stat(P3), flush=True)
    with Pool(4, start) as p: list(p.imap_unordered(one, [(k, i) for k in WHICH for i in (STILL or range(N))], chunksize=1 if STILL else 8))
    if not STILL: [mux(k) for k in WHICH]
