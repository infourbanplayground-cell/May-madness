#!/usr/bin/env python3
"""EP.08's group film: THE DEPARTURE BOARD. One split-flap board, 21 x 22 cells: it opens as the night's painting, flips to
each group (faces included), to all 32 players, to DOUBLE POINTS, and back to the painting with the logo. No render farm.
  python3 ops/heist-groups-board.py <work> frames [n,n,..]   then  ... mix out.mp4
<work>: st.json (/state), stand.json (season table from the app's engine), portraits dir beside it, c.ttf w.ttf (Archivo cuts),
mus/132.mp3 (Mixkit, 120 bpm, lifts at 15 s), ck/*.mp3 (Mixkit clicks), ../w/sfx."""
import json, os, subprocess, sys
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/brand/heist/"; WK = sys.argv[1]; FPS = 30
C, Rw, CW, CH = 21, 22, 78, 132; BW, BH = C * CW, Rw * CH                      # the board at 1.5x
T = [-9, 2.0, 5.0, 8.0, 11.0, 14.0, 16.0, 18.0]; DUR = 21.0; N = int(DUR * FPS)
INK, PINK, ORG, NAVY = (246, 234, 211), (255, 45, 120), (255, 150, 50), (17, 20, 31)
d = json.load(open(f"{WK}/st.json"))["state"]; PL = {p["id"]: p["name"] for p in d["players"]}
S = [x for x in d["sessions"] if x["date"] == "2026-12-28"][0]
TB = json.load(open(f"{WK}/stand.json")); TB = TB.get("table") or TB.get("standings") or next(v for v in TB.values() if isinstance(v, list) and v and isinstance(v[0], dict) and "pts" in v[0])
RANK = {r["id"]: i + 1 for i, r in enumerate(TB[:5])}; assert len(RANK) == 5
FACE = dict(e6ele=(98, 45), h8dcr=(80, 40), p7qv5=(89, 65), wx7=(69, 45), k664v=(98, 45), ump5=(95, 42), r3xw=(93, 50), hp51i=(86, 50), h6gy7=(62, 55), xek=(93, 50), seau4=(93, 50), c5m4y=(79, 60),
    d553=(84, 55), klp6c=(80, 60), otdue=(100, 55), luyvq=(89, 75), powz=(83, 85), q9xn7=(98, 65), ixqzu=(92, 50), oyp2j=(97, 55), iznki=(92, 60), g7bid=(85, 95), c1ag6=(73, 50), n0pyz=(121, 50), hdcr=(80, 40),
    d4oq=(90, 40), ip3wd=(87, 37), i856m=(93, 68), whje2=(73, 66), qplbv=(89, 38), cz3=(94, 41), sb1x2=(84, 48))
SHORT = {"Ali Safwan": "ALI S", "Khamis Q": "KHAMIS Q", "Ahmed H": "AHMED H", "Zak S": "ZAK S", "Hamood B": "HAMOOD"}
nm = lambda i: SHORT.get(PL[i], "".join(c for c in PL[i] if c.isascii()).split()[0]).upper()
ft = lambda f, s: ImageFont.truetype(f"{WK}/{f}.ttf", s)


FACE["1715o"] = (92, 37)


def face(i, w, h, zoom=150):
    p = f"{WK}/../portraits/{i}.jpg"
    if not os.path.exists(p): im = Image.open(R + "heist-noface.jpg").convert("RGB"); fx, fy = 100, 34
    else: im = Image.open(p).convert("RGB"); fx, fy = next(v for k, v in FACE.items() if i.endswith(k)); zoom = 184 if i.endswith(("i856m", "whje2")) else zoom
    k = im.width / 184; cw = zoom * k; ch = cw * h / w; x = min(max(fx * k - cw / 2, 0), im.width - cw); y = min(max((fy + 5) * k - ch / 2, 0), im.height - ch)
    return im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((w, h), Image.LANCZOS)
def cell(ch, bg=NAVY, fg=INK):
    im = Image.new("RGB", (CW, CH), bg); f = ft("c", 118); g = ImageDraw.Draw(im)
    if ch.strip():
        b = f.getbbox(ch); w = b[2] - b[0]; m = Image.new("L", (w + 8, CH), 0); ImageDraw.Draw(m).text((4 - b[0], CH / 2), ch, 255, f, anchor="lm")
        if w > CW - 14: m = m.resize((CW - 6, CH))
        im.paste(fg, ((CW - m.width) // 2, 0), m)
    return im
def line(im, r, s, c0=None, bg=NAVY, fg=INK):
    c0 = (C - len(s)) // 2 if c0 is None else c0; assert 0 <= c0 and c0 + len(s) <= C, s
    for k, ch in enumerate(s): im.paste(cell(ch, bg, fg), ((c0 + k) * CW, r * CH))
def big(im, r, rows, s, fg=INK, shade=False, pad=60):
    """One word across the whole board, drawn once and cut by the flaps."""
    h = rows * CH; f = ft("w", 400); b = f.getbbox(s); k = min((BW - 2 * pad) / (b[2] - b[0]), (h - 36) / (b[3] - b[1])); f = ft("w", int(400 * k)); b = f.getbbox(s)
    x = (BW - b[2] - b[0]) / 2; y = r * CH + (h - b[3] - b[1]) / 2
    if shade: m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((x + 6, y + 10), s, 230, f); im.paste((12, 6, 22), (0, 0), m.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).text((x, y), s, fg, f)
def art(n, fx, dark):
    a = Image.open(R + f"art/{n}.jpg").convert("RGB"); w = a.height * BW / BH; x = min(max(fx * a.width - w / 2, 0), a.width - w); a = a.crop((int(x), 0, int(x + w), a.height)).resize((BW, BH), Image.LANCZOS)
    v = np.asarray(a, np.float32); y = np.linspace(0, 1, BH)[:, None, None]; return Image.fromarray(np.clip(v * dark(y), 0, 255).astype(np.uint8))
def screens():
    out = []; new = lambda bg=NAVY: Image.new("RGB", (BW, BH), bg); order = []
    a = art("art-ep08-crew", .60, lambda y: .50 + .55 * np.clip((y - .30) / .2, 0, 1) - .5 * np.clip((y - .78) / .15, 0, 1)); big(a, 3, 3, "NO WAY", shade=True); big(a, 6, 3, "BACK", PINK, True); line(a, 17, "THE GROUPS ARE IN"); line(a, 18, "MUSCAT HEIST EP.08"); out.append(a)
    for g in "ABCD":
        im = new(); line(im, 1, "SEASON TOP 5 IN PINK"); big(im, 2, 2, f"GROUP {g}", ORG); ts = [t for t in S["teams"] if t["group"] == g]; assert len(ts) == 4
        ts.sort(key=lambda t: min(RANK.get(t["p1Id"], 99), RANK.get(t["p2Id"], 99)))
        for k, t in enumerate(ts):
            r = 4 + 4 * k
            for j, i in enumerate((t["p1Id"], t["p2Id"])):
                order.append(i); im.paste(face(i, 10 * CW, 3 * CH), (j * 11 * CW, r * CH)); s = nm(i); assert len(s) <= 10, s; lead = i in RANK
                line(im, r + 3, s.center(10), j * 11)
                if lead: line(im, r + 2, ["", "1ST", "2ND", "3RD", "4TH", "5TH"][RANK[i]], 0 if j == 0 else 18, PINK, (255, 255, 255))
            line(im, r + 3, "&", 10, fg=ORG)
        line(im, 20, "TOP TWO GO THROUGH", fg=ORG); out.append(im)
    im = new(); assert len(set(order)) == 32
    w = BW // 4
    for k, i in enumerate(order): im.paste(face(i, w, 2 * CH, 128), (k % 4 * w, (1 + k // 4 * 2) * CH))
    big(im, 17, 2, "16 PAIRS"); big(im, 19, 2, "8 GO THROUGH", PINK); out.append(im)
    im = new(PINK); big(im, 3, 7, "2X", (20, 8, 26)); big(im, 10, 3, "DOUBLE", (255, 255, 255)); big(im, 13, 3, "POINTS", (255, 255, 255)); line(im, 17, " TONIGHT ", bg=(20, 8, 26)); out.append(im)
    a = art("art-ep08-crew", .60, lambda y: .42 + .55 * np.clip((y - .38) / .15, 0, 1) - .55 * np.clip((y - .72) / .12, 0, 1)); lg = Image.open(R + "heist-logo.png").convert("RGBA"); lw = int(BW * .80); lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS); a.paste(lg, ((BW - lw) // 2, int(2.1 * CH)), lg)
    line(a, 16, " LIVE NOW ", bg=PINK, fg=(255, 255, 255)); line(a, 17, "AL HAIL NORTH"); line(a, 18, "URBAN PLAYGROUND"); out.append(a)
    return [np.asarray(x)[:, :, ::-1].copy() for x in out]


rng = np.random.default_rng(8); ABC = "ABCDEFGHKLMNOPRSTUWYZ0123456789"
def plan(sc):
    """When each cell starts turning into screen k, and how many flaps it takes."""
    P = []
    for k in range(1, len(T)):
        st = np.zeros((Rw, C)); nf = np.zeros((Rw, C), int)
        for r in range(Rw):
            for c in range(C):
                a, b = [sc[q][r * CH:(r + 1) * CH, c * CW:(c + 1) * CW] for q in (k - 1, k)]
                st[r, c] = T[k] - .10 + r * .013 + abs(c - 10) * .006 + rng.random() * .10; pic = b.std() > 30 and len(np.unique(b.reshape(-1, 3), axis=0)) > 900
                nf[r, c] = 0 if (a == b).all() else (3 if pic else rng.integers(4, 9))
        P.append((st, nf))
    return P
FL = .072                                                                      # one flap, seconds
SC = G = PL_ = None
def init():
    global PIC, SC, G, PL_, MASK, LINE, WARP; cv2.setNumThreads(1)
    SC = screens(); G = [np.asarray(cell(c))[:, :, ::-1] for c in ABC]; PL_ = plan(SC)
    PIC = [cv2.resize(np.array([[float(s[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW].reshape(-1, 3).std(0).max() > 4 and len(np.unique(s[r * CH:(r + 1) * CH:3, c * CW:(c + 1) * CW:3].reshape(-1, 3), axis=0)) > 500) for c in range(C)] for r in range(Rw)], np.float32), (BW, BH), interpolation=cv2.INTER_NEAREST)[..., None] for s in SC]
    y, x = np.mgrid[0:CH, 0:CW].astype(np.float32); edge = np.minimum(np.minimum(x, CW - 1 - x), np.minimum(y, CH - 1 - y)); m = np.clip(edge / 2.5, 0, 1)
    sh = np.where(y < CH / 2, 1.05 - .10 * y / (CH / 2), .93 + .06 * (y - CH / 2) / (CH / 2)); sp = np.clip(np.abs(y - CH / 2) / 2.2, .12, 1); hi = np.exp(-((y - CH / 2 - 4) / 2) ** 2) * 10
    MASK = np.tile(m * sh * sp, (Rw, C))[..., None]; LINE = np.tile(hi * m, (Rw, C))[..., None]
def tile(k, n, c, r, nf):                                                      # what a cell shows after n flaps on the way to screen k
    if n <= 0: return SC[k - 1][r * CH:(r + 1) * CH, c * CW:(c + 1) * CW]
    if n >= nf: return SC[k][r * CH:(r + 1) * CH, c * CW:(c + 1) * CW]
    return G[(r * 7 + c * 13 + n * 5 + k * 3) % len(G)]
H2 = CH // 2
def one(f):
    t = f / FPS; k = max(i for i in range(len(T)) if t >= T[i] - .12); B = SC[k - 1 if k else 0].copy(); fl = np.ones((BH, BW, 1), np.float32)
    if k:
        st, nf = PL_[k - 1]
        for r in range(Rw):
            for c in range(C):
                q = (t - st[r, c]) / FL; m = nf[r, c]
                if m == 0 or q <= 0: continue
                y, x = r * CH, c * CW; n = int(q); p = q - n; a = tile(k, n, c, r, m); D = B[y:y + CH, x:x + CW]
                if n >= m: D[:] = a; continue
                b = tile(k, n + 1, c, r, m); D[:H2] = b[:H2]; D[H2:] = a[H2:]; q = np.cos(np.pi * p)
                if q > .03: h = max(1, int(H2 * q)); D[H2 - h:H2] = cv2.resize(a[:H2], (CW, h), interpolation=cv2.INTER_AREA); fl[y + H2 - h:y + H2, x:x + CW] = .55 + .45 * q
                elif q < -.03: h = max(1, int(-H2 * q)); D[H2:H2 + h] = cv2.resize(b[H2:], (CW, h), interpolation=cv2.INTER_AREA); fl[y + H2:y + H2 + h, x:x + CW] = .75 - .45 * q; fl[y + H2 + h:y + CH, x:x + CW] = .6
    soft = PIC[k] * (np.clip((t - T[k] - .45) / .3, 0, 1) if k else 1) * .62; im = B.astype(np.float32) / 255 * (MASK * (1 - soft) + soft) * fl + LINE / 255 * .5
    # the camera: one slow push a screen, a very small lean, the housing just in view
    i = max(j for j in range(len(T)) if t >= T[j]); L = (T[i + 1] if i + 1 < len(T) else DUR) - max(0, T[i]); u = (t - max(0, T[i])) / L; g = sum(1 - np.exp(-max(0, t - T[j]) * 5) if t > T[j] else 0 for j in range(1, len(T)))
    z = .638 * (1 + .012 * u + .010 * np.exp(-max(0, t - max(0, T[i])) * 6) * (i > 0)); lean = .012 * np.sin(t * .55)
    w, h = BW * z / 2, BH * z / 2; cx, cy = 540, 960; src = np.float32([[0, 0], [BW, 0], [BW, BH], [0, BH]]); dst = np.float32([[cx - w * (1 - lean), cy - h * (1 - lean)], [cx + w * (1 - lean), cy - h * (1 + lean)], [cx + w * (1 + lean), cy + h * (1 + lean)], [cx - w * (1 + lean), cy + h * (1 - lean)]])
    o = cv2.warpPerspective(cv2.GaussianBlur(im, (0, 0), .55), cv2.getPerspectiveTransform(src, dst), (1080, 1920), flags=cv2.INTER_LINEAR, borderValue=(.035, .025, .022))
    Y, X = np.mgrid[0:1920, 0:1080].astype(np.float32); s = (X + Y * .35) / 1700 - ((t * .16) % 1.5) + .2; o = o + (np.exp(-(s / .10) ** 2) * .030)[..., None]
    bl = cv2.resize(o, (270, 480), interpolation=cv2.INTER_AREA); bl = cv2.GaussianBlur(np.clip(bl - .62, 0, 1), (0, 0), 9); o += cv2.resize(bl, (1080, 1920)) * .45
    o *= (1.04 - .26 * (((X - 540) / 760) ** 2 + ((Y - 900) / 1250) ** 2) ** 1.3)[..., None]; r = np.random.default_rng(f); o += cv2.resize(r.normal(0, .011, (960, 540)).astype(np.float32), (1080, 1920))[..., None]
    if t > DUR - .35: o *= max(0, (DUR - t) / .35)
    cv2.imwrite(f"{WK}/f/{f:04d}.jpg", (np.clip(o, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
def mix(out):
    SR = 48000; n = int(DUR * SR); rd = lambda p, a=0: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    LIFT = float(os.environ["LIFT"]); m = rd(f"{WK}/mus/132.mp3", LIFT - 14.0)[:n].copy(); m[-SR * 2:] *= np.linspace(1, 0, SR * 2)[:, None]; ck = []
    for q in ("1119", "1125", "1117", "2568"): x = rd(f"{WK}/ck/{q}.mp3"); a = int(np.abs(x).max(1).argmax()); x = x[max(0, a - 200):a + 2600].copy(); x /= np.abs(x).max(); x *= np.exp(-np.arange(len(x)) / 700)[:, None]; ck.append(x)
    init(); r = np.random.default_rng(3); cl = np.zeros((n + SR, 2), np.float32)
    for st, nf in PL_:
        for (y, x), k in np.ndenumerate(nf):
            if r.random() > .30: continue
            for j in range(k):
                a = int((st[y, x] + (j + 1) * FL) * SR); s = ck[r.integers(4)]; pan = x / 20
                if 0 <= a < n: cl[a:a + len(s)] += s * r.uniform(.4, 1) * np.array([1 - pan * .7, .3 + pan * .7])
    cl = cl[:n]; cl *= .22 / np.abs(cl).max(); hit = rd(f"{WK}/../w/sfx/n1466.mp3"); hit = hit / np.abs(hit).max(); m *= .5 / np.abs(m).max(); m += cl
    for t in (14, 16, 18): a = int(np.abs(hit).max(1).argmax()); i = int(t * SR) - a; h = hit[max(0, -i):][:n - max(0, i)]; m[max(0, i):max(0, i) + len(h)] += h * .22
    raw = f"{WK}/raw.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=m.astype(np.float32).tobytes(), check=True)
    lu = float(subprocess.run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("I:", 1)[1].split("LUFS")[0])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", f"{WK}/f/%04d.jpg", "-i", raw, "-af", f"volume={-15 - lu:.2f}dB,alimiter=limit=.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-maxrate", "12M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], check=True)
if __name__ == "__main__":
    if sys.argv[2] == "mix": mix(sys.argv[3]); sys.exit()
    os.makedirs(f"{WK}/f", exist_ok=True); fr = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(N)
    with Pool(4, init) as p: list(p.imap_unordered(one, fr, chunksize=6 if len(sys.argv) <= 3 else 1))
