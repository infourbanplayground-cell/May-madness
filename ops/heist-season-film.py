#!/usr/bin/env python3
"""THE VAULT part 3, the season film (9:16, about 21 s): in through the vault door to the chair's back; third with the bronze, second with the silver; the chair turns, empty; the lamp dies; on the drop the champion is in it;
then heist-medal-end.py: thrown out, the door slams and turns into the medal.  NAME=.. POINTS=.. python3 ops/heist-season-film.py <work> <clips> <door frames> <medal dir> <out dir> [n,n] ; ... mix out.mp4
Pictures and the turning chair: brand/heist/nights/ep09/carousel/art (the owner's). Music "Achilles", Kevin MacLeod, CC BY 4.0: CREDIT IN THE CAPTION. Standings: TABLE=<heist-standings json>."""
import importlib.util, json, math, os, subprocess, sys
import cv2, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); A_ = sys.argv[1:]; REST = A_[5:]; DST = A_[4]; sys.path.insert(0, HERE); sys.argv = ["x"] + A_[:4] + [A_[4] + "/end"]
q = importlib.util.spec_from_file_location("mend", HERE + "/heist-medal-end.py"); me = importlib.util.module_from_spec(q); q.loader.exec_module(me); ch = me.ch
W, H, FPS, f32, ss, put, words, CREAM, GOLD = ch.W, ch.H, 24, np.float32, ch.ss, ch.put, ch.words, ch.CREAM, ch.GOLD; ART = ch.R + "brand/heist/nights/ep09/carousel/art/"; WK, MD = A_[0], A_[3]
BT = .526; M0 = 19.45; T1 = 7.76; b = lambda n: T1 + n * BT; C3, C2, CH, DK, CU, OUT = b(-10), b(-7), b(-4), b(-.75), b(4), b(8); NP = round(OUT * FPS); NF = NP + me.NF; TOP = 170; SC_ = 1.22
T = json.load(open(os.environ["TABLE"]))["table"]; assert T[0]["name"].upper() == me.NAME and str(T[0]["pts"]) == me.PTS
def fit(a, up=1.):
    """a 4:5 picture in a 9:16 frame: a little larger, the dark ceiling and floor carried on"""
    a = cv2.resize(a, (1080, 1350), interpolation=cv2.INTER_CUBIC) if a.shape[1] != 1080 else a; o = cv2.warpAffine(a, f32([[SC_, 0, 540 * (1 - SC_)], [0, SC_, TOP]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); f = np.clip((ch.yy - (TOP - 210)) / 260, 0, 1) * np.clip((TOP + 1350 * SC_ + 60 - ch.yy) / 200, 0, 1); return np.clip(o + (o - cv2.GaussianBlur(o, (0, 0), 2)) * .35 * up, 0, 1) * f[..., None]
def start():
    global PIC, DEP, SEQ, TX
    me.start(); PIC, DEP = {}, {}
    for n in ("05-hassan-silver", "06-qusai-bronze", "08-champion-in-chair", "09-champion-close-up"): PIC[n] = fit(cv2.imread(ART + n + ".jpg").astype(f32) / 255); DEP[n] = cv2.GaussianBlur(cv2.warpAffine(np.load(f"{WK}/../rc/{n[:2]}d.npy").astype(f32), f32([[SC_, 0, 540 * (1 - SC_)], [0, SC_, TOP]]), (W, H), borderMode=cv2.BORDER_REPLICATE), (0, 0), 4)
    v = cv2.VideoCapture(ART + "video-2-chair-turns-empty.mp4"); SEQ = []; ok, x = v.read()
    while ok: SEQ.append(x); ok, x = v.read()
    ch.P1 = fit(SEQ[0].astype(f32) / 255); ch.P2 = PIC["08-champion-in-chair"]
    TX = {"q": words([("WHO TOOK", "c", 190, 330, CREAM), ("IT ALL?", "c", 190, 505, CREAM)], 900), "3": words([("3RD", "c", 92, 1412, GOLD), (T[2]["name"].upper(), "c", 200, 1548, CREAM), (f"{T[2]['pts']} POINTS", "c", 96, 1690, GOLD)], 900), "2": words([("2ND", "c", 92, 1412, GOLD), (T[1]["name"].upper(), "c", 200, 1548, CREAM), (f"{T[1]['pts']} POINTS", "c", 96, 1690, GOLD)], 900), "1": words([("CHAMPION OF MUSCAT HEIST", "c", 80, 1420, GOLD), (me.NAME, "c", 230, 1550, CREAM), (f"{me.PTS} POINTS", "c", 96, 1690, GOLD)], 900)}
def view(n, cx, cy, z, sx=0., dim=1.):
    """a camera in front of a painting that has depth: near things move more"""
    I, D = PIC[n], DEP[n]; y0 = 960 + (cy - 960) * min(1, (z - 1) * 1.6); x0 = 540 + (cx - 540) * min(1, (z - 1) * 1.6); X0, Y0 = x0 + (ch.xx - 540) / z, y0 + (ch.yy - 960) / z; X, Y = X0, Y0
    for _ in range(3): d = cv2.remap(D, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .5; X = X0 - (X0 - 540) * d * .10 * (z - 1) - d * sx; Y = Y0 - (Y0 - cy) * d * .10 * (z - 1)
    return cv2.remap(I, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * dim
def medalfirst(n, mx, my, fx, fy, u, D):
    """close on the medal, then out to the person, still drifting"""
    e = float(ss((u - .16) / .55)); z = 2.5 - 1.36 * e + .05 * u / D; return view(n, mx + (fx - mx) * e, my + (fy - my) * e, z, 16 * (u / D - .5))
P = lambda x, y: (540 + (x - 540) * SC_, TOP + y * SC_)
def confetti(o, t, n=190):
    r = np.random.default_rng(8); im = np.zeros((H, W, 4), f32)
    for _ in range(n):
        x, y, v, s, ph = r.uniform(0, W), r.uniform(-H * .6, H * .5), r.uniform(330, 640), r.uniform(6, 15), r.uniform(0, 6.3); yy = (y + v * t) % (H + 60) - 30; w = abs(math.cos(ph + t * 5)); c = .4 + .6 * w; cv2.ellipse(im, (int(x + 30 * math.sin(ph + t * 2)), int(yy)), (max(1, int(s * w)), int(s * .55) + 1), ph * 57 + t * 90, 0, 360, (.25 * c, .72 * c, c, 1), -1, cv2.LINE_AA)
    a = im[..., 3:] * .92 * (.35 + .65 * np.clip(1 - np.exp(-(((ch.xx - 540) / 260) ** 2 + ((ch.yy - 760) / 360) ** 2)), 0, 1))[..., None]; return o * (1 - a) + im[..., :3] * a
def scene(t):
    if t < C3: k = t * ch.TIN / (C3 - .02); o = ch.room("in", int(k * 24), ch.NIN, ch.P1, min(k, ch.TIN), .85) * float(ss((t + .15) / .3)); return put(o, TX["q"], float(ss((t - 1.35) / .2)), 10 * (1 - float(ss((t - 1.35) / .4))))
    if t < CH:
        a = t < C2; u = t - (C3 if a else C2); n, m, f, w = ("06-qusai-bronze", P(541, 933), P(540, 1100), TX["3"]) if a else ("05-hassan-silver", P(563, 886), P(545, 1100), TX["2"]); o = medalfirst(n, *m, *f, u, 3 * BT); o = o * (1 + .5 * math.exp(-u * 9)); o = o * (1 - .92 * np.clip((ch.yy - 1220) / 190, 0, 1))[..., None]; return put(o, w, float(ss((u - .34) / .14)), 24 * (1 - float(ss((u - .34) / .4))))
    if t < T1:
        u = t - CH; p = min(3.35, u / (DK - CH) * 3.5) * 24 * 1.27; p = min(len(SEQ) - 1.001, p); i = int(p); v = p - i; o = fit((SEQ[i].astype(f32) * (1 - v) + SEQ[i + 1].astype(f32) * v) / 255); z = 1.02 + .07 * u; o = ch.cam(o, z, 540, 1000); return o * (1 - .985 * float(ss((t - DK) / .16)))
    u = t - T1
    if t < CU: D = CU - T1; e = float(ss(u / D)); o = view("08-champion-in-chair", *P(540, 640), 1.03 + .36 * e, 26 * (e - .5)); o = o * (1 + .6 * math.exp(-u * 5)); return confetti(o, u + .6)
    v = t - CU; D = OUT - CU; e = float(ss((v - .12) / .62)); m, f = P(442, 886), P(540, 560); z = 2.2 - 1.12 * e + .05 * v / D; o = view("09-champion-close-up", m[0] + (f[0] - m[0]) * e, m[1] + (f[1] - m[1]) * e, z, 14 * (v / D - .5)); o = confetti(o * (1 + .4 * math.exp(-v * 8)), u + .6); o = o * (1 - .92 * np.clip((ch.yy - 1235) / 170, 0, 1))[..., None]; return put(o, TX["1"], float(ss((v - .5) / .14)), 24 * (1 - float(ss((v - .5) / .4))))
def one(i):
    if i >= NP: me.DST = f"{DST}/end"; return me.one(i - NP)
    t = i / FPS; fast = any(0 <= t - c - .1 < .62 for c in (C3, C2, CU)); o = sum(scene(t + (j - 2) * .55 / 5 / FPS) for j in range(5)) / 5 if fast else scene(t)
    for c, p in ((C3, 8), (C2, 8), (T1, 17), (CU, 8)):
        d = t - c
        if 0 <= d < .7: g = p * math.exp(-d * 7); z = 1 + .02 * (1 - float(ss((d - .3) / .4))); o = cv2.warpAffine(o, f32([[z, 0, 540 * (1 - z) + g * math.sin(d * 58)], [0, z, 960 * (1 - z) + g * math.cos(d * 47)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    br = np.clip(o - .85, 0, 1); o = o + cv2.GaussianBlur(br, (0, 0), 14) * .4; o = np.clip(o * ch.VIG + ch.GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{DST}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mix(out_):
    SR = 48000; run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; me.DST = f"{DST}/end"; me.mix(f"{DST}/end.mp4"); src = f"{WK}/../mus2/Achilles.mp3"; rd = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", f, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2); end, mu = rd(f"{MD}/raw.wav"), rd(src); n0 = int(NP / FPS * SR); fd = int(.05 * SR); x = mu[int(M0 * SR):][:n0 + fd].copy(); r = np.linspace(0, 1, fd)[:, None]; x[:SR // 20] *= np.linspace(0, 1, SR // 20)[:, None]; x[-fd:] *= 1 - r; x = np.vstack([x, np.zeros((len(end) - fd, 2), f32)]); x[n0:n0 + len(end)] += end; raw = f"{DST}/raw.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", raw], input=x.astype(f32).tobytes(), check=True); lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0]); print("raw", lu, "length", NF / FPS)
    lst = f"{DST}/list.txt"; open(lst, "w").write("".join(f"file '{DST}/{f}'\nduration {1 / FPS:.6f}\n" for f in [f"{i:04d}.jpg" for i in range(NP)] + [f"end/{i:04d}.jpg" for i in range(me.NF)]))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-r", str(FPS), "-i", lst, "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-r", str(FPS), "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out_])
if __name__ == "__main__":
    if REST[:1] == ["mix"]: mix(REST[1]); sys.exit()
    os.makedirs(f"{DST}/end", exist_ok=True); fr = [int(float(v) * FPS) for v in REST[0].split(",")] if REST else range(NF); print(NP / FPS, NF / FPS, C3, C2, CH, T1, CU)
    with Pool(4, start) as p: list(p.imap_unordered(one, fr, chunksize=1 if REST else 6))
