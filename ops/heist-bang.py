#!/usr/bin/env python3
"""EP.09, last night: GO OUT WITH A BANG. Eight nights' champions fly past, one a beat; the music stops dead: one door left; the vault is blown open and tonight's groups are inside, a pair a beat.
python3 ops/heist-bang.py <work> <state.json> <boxes 3D dir> <bang dir: f/ = heist-bang3d.py, p/1..8.jpg = the nights' champion paintings, m/ = their cut-outs> <out.mp4> [n,n]      DEMO=<date>
Music: "Clenched Teeth", Kevin MacLeod (incompetech.com), CC BY 4.0: THE CREDIT GOES IN THE CAPTION."""
import os, sys, math, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK_, ST_, B3_, BG, OUT = sys.argv[1:6]; ONLY_ = [int(v) for v in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
sys.argv = ["x", WK_, ST_, B3_, "groups", OUT]; exec(compile(open(R + "ops/heist-boxes.py").read().split("def one(i):")[0].replace("os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", "R[:-1]"), "boxes", "exec")); from heist_bang_cut import *
MU, M0, BT = "Clenched_Teeth", 27.40, .4974; T1 = .33; QUIET = 32.55 - M0; BANG = 34.90 - M0; INS = BANG + NB / FPS; G0 = INS - .10; SP2 = PERIOD / (4 * BT); GB = PERIOD * len(SETS) / SP2; CARD = G0 + GB + .15; END = CARD + 2.3; N = int(END * FPS); FD = f"{B3_}/f-bang"
s5v = lambda v: s5(v); NGT = [("HASSAN & AAMIR", 1), ("OMER & QUSAI", 2), ("MAHDI & HUSAM", 3), ("HASSAN & MOHAMMED", 4), ("ALMUNTASER & SAID", 5), ("KHALIL & MAHDI", 6), ("HASSAN & AHMED", 7), ("AAMIR & NABEEL", 8)]
ARR = [T1 - .40 + k * 1.17 * BT for k in range(8)]; DUR = .40; LEN = 2.9; RATE = .55; pos = lambda t: RATE * t + sum(LEN * s5((t - a + DUR) / DUR) for a in ARR[1:]); VY = 980
_start = start
def start():
    global NP, W8, WQ, WO, NOI, FEA
    _start(); NP = []; yy, xx = np.mgrid[0:H, 0:W].astype(f32); FEA = np.clip((1.02 - np.sqrt(((xx - 540) / 560) ** 2 + ((yy - VY) / 980) ** 2)) / .42, 0, 1) ** 1.3
    for n in range(1, 9):
        a = cv2.imread(f"{BG}/p/{n}.jpg").astype(f32) / 255; m = cv2.imread(f"{BG}/m/{n}.png", -1)[..., 3].astype(f32) / 255; y0 = 440; hole = cv2.dilate((cv2.resize(m, (180, 240), interpolation=cv2.INTER_AREA) > .05).astype(np.uint8), np.ones((7, 7), np.uint8)); sm = (cv2.resize(a, (180, 240), interpolation=cv2.INTER_AREA).clip(0, 1) * 255).astype(np.uint8); f = cv2.GaussianBlur(cv2.inpaint(sm, hole, 4, cv2.INPAINT_TELEA).astype(f32) / 255, (0, 0), 1.6); hm = np.clip(cv2.GaussianBlur(cv2.resize(hole.astype(f32), (1080, 1440)), (0, 0), 8) * 1.2, 0, 1)[..., None]; b = a * (1 - hm) + cv2.resize(f, (1080, 1440), interpolation=cv2.INTER_CUBIC) * hm * .6
        def full(v, bd): return cv2.copyMakeBorder(v, y0, H - 1440 - y0, 0, 0, bd)
        sky = cv2.GaussianBlur(full(b, cv2.BORDER_REFLECT), (0, 0), 34); q = np.clip((yy - y0 + 6) / 46, 0, 1)[..., None]; fl, fb = (full(v, cv2.BORDER_REFLECT) * q + sky * (1 - q) for v in (a, b));      # above the painting: its own sky, out of focus
        fade = np.clip((H - 60 - yy) / 330, 0, 1)[..., None]; e = np.clip((y0 + 1440 - yy) / 160, 0, 1); m = full(m, cv2.BORDER_CONSTANT); m = m * e; NP.append((fl * m[..., None], m, fb * fade, fl * fade))
    W8 = [words([(f"NIGHT {k}", "c", 230, 285, GOLD), (nm, "c", 104, 445, CREAM)]) for nm, k in NGT]; WQ = words([("ONE DOOR LEFT.", "c", 190, 300, CREAM)]); WO = words([("TONIGHT", "c", 260, 330, GOLD)])
    r = np.random.default_rng(4); NOI = [cv2.GaussianBlur(np.tile(r.normal(0, 1, (512, 512)).astype(f32), (3, 3)), (0, 0), s)[512:1024, 512:1024] for s in (22, 11, 5.5, 2.8)]; NOI = [v / v.std() for v in NOI]
def flight(t):
    P = pos(t); o = np.zeros((H, W, 3), f32); ST = [pos(ARR[0]) - .0] + [pos(a) - .03 for a in ARR[1:]]; live = [j for j in range(8) if -2.95 < P - ST[j] < 2.8]; L = lambda v, s, dx, bd: cv2.warpAffine(v, f32([[s, 0, 540 * (1 - s) + dx], [0, s, VY * (1 - s)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=bd)
    X = sum((1 if j % 2 else -1) * 420 * ss((P - ST[j] - .30) / .55) * (1 - ss((P - ST[j] - 1.0) / 1.2)) for j in live if j < 7)
    for j in live:
        c = P - ST[j]; fg, m, bg, a0 = NP[j]; g = ss((c - .02) / .13); sb = 3 / (3 - c); f = .40 + .68 * ss((c + 2.0) / 1.9); im = a0 if g <= 0 else bg if g >= 1 else a0 * (1 - g) + bg * g; k = 1 - ss((c + .75) / .5) if j else 0; a = 1 if k <= 0 else (1 - k * (1 - L(FEA, sb, X / (3 - c), cv2.BORDER_CONSTANT)))[..., None]; a = a * ss((c + 2.95) / .5) if j else a; o = o * (1 - a) + L(im, sb, X / (3 - c), cv2.BORDER_REFLECT) * f * a
    for j in reversed(live):
        c = P - ST[j]
        if 0 < c < .9: s = 1 / (1 - c); fg, m, *_ = NP[j]; k = ss((c - .02) / .03) * (1 - ss((c - .62) / .26)); dx = X / (1 - c); o = o * (1 - k * L(m, s, dx, cv2.BORDER_CONSTANT))[..., None] + L(fg, s, dx, cv2.BORDER_CONSTANT) * 1.08 * k
    return o
def fire(u, amp=1.):
    """a burning cloud rolling out of the hole; warm, no white flash"""
    h, w = 480, 270; yy, xx = np.mgrid[0:h, 0:w].astype(f32); dx, dy = xx - w / 2, yy - h * .47; r = np.hypot(dx, dy) / 100; th = np.arctan2(dy, dx); z = 1 / (.35 + 1.5 * u); v = 0
    for k, n in enumerate(NOI): q = z * (1 + .15 * k); mx = (dx * q * 1.6 + 60 * u * (k + 1) + 37 * k) % 511; my = (dy * q * 1.6 + 95 * u * (k + 1) + 91 * k) % 511; v = v + cv2.remap(n, mx.astype(f32), my.astype(f32), cv2.INTER_LINEAR) * (.62, .36, .13, .05)[k]
    R0 = .75 + 3.4 * (1 - math.exp(-u * 4.2)); d = np.clip(1.15 * (1 - (r / R0) ** 1.6) + .55 * v, 0, 1.6); heat = d * math.exp(-u * 2.3) * amp; c = np.dstack([np.clip(heat * 1.5 - .95, 0, 1) * .75, np.clip(heat * 1.25 - .28, 0, 1) * .86, np.clip(heat * 1.7, 0, 1.1)]); sm = np.clip(d, 0, 1) * math.exp(-max(0, u - .3) * 2.6) * min(1, u / .12)
    return cv2.resize(c.astype(f32), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1.2), cv2.resize(sm.astype(f32), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None]
def sparks(o, u):
    r = np.random.default_rng(8); im = np.zeros((H // 2, W // 2, 3), f32)
    for _ in range(260):
        a = r.uniform(0, 6.283); v = r.uniform(250, 1500); s0 = r.uniform(20, 170); g = r.uniform(.4, 1.3); q0, q1 = max(0, u - .035), u; life = math.exp(-u * r.uniform(1.5, 4))
        if life < .06: continue
        P = lambda q: (270 + math.cos(a) * (s0 + v * (1 - math.exp(-q * 2.6)) / 2.6), 450 + math.sin(a) * (s0 + v * (1 - math.exp(-q * 2.6)) / 2.6) + 330 * g * q * q); p, z = P(q0), P(q1); cv2.line(im, tuple(int(k * 8) for k in p), tuple(int(k * 8) for k in z), (.25 * life, .62 * life, 1. * life), 1 if v < 900 else 2, cv2.LINE_AA, 3)
    b = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); return o + b * 1.1 + cv2.GaussianBlur(b, (0, 0), 7) * 1.2
def door(f): q = cv2.imread(f"{BG}/f2/{min(NB - 1, f):04d}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; q = np.clip(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); o = np.clip(q[..., :3] + (q[..., :3] - cv2.GaussianBlur(q[..., :3], (0, 0), 1.6)) * .45, 0, 1); lum = np.clip((o.min(2, keepdims=True) - .42) / .5, 0, 1); return o * (1 - lum * f32((.70, .42, .14))), q[..., 3:]      # what the blast lights is hot, never white
Z = lambda a, z, bd=cv2.BORDER_REFLECT: cv2.warpAffine(a, f32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=bd)
def one(i):
    t = i / FPS; nr = lambda d, p, k=7: (p * math.exp(-d * k) * math.sin(d * 58), p * math.exp(-d * k) * math.cos(d * 47)); sh = (0., 0.)
    if t < QUIET:
        d = abs(pos(t + .5 / FPS) - pos(t - .5 / FPS)); n = 1 if d < .03 else int(np.clip(d * 120, 5, 19)); o = sum(flight(t + (q - (n - 1) / 2) / n * .6 / FPS) for q in range(n)) / n; j = max([k for k in range(8) if t >= ARR[k] - .06] or [0]); nx = ARR[j + 1] if j < 7 else QUIET; o = put(o, W8[j], ss((t - ARR[j] + .06) / .10) * (1 - ss((t - nx + .20) / .10)) if j else 1 - ss((t - nx + .20) / .10)); o = o * (1 - ss((t - QUIET + .16) / .16))
    elif t < BANG:      # silence: the last door, a slow push, light gathering behind it
        u = t - QUIET; D = BANG - QUIET; s, a = door(0); g = ss((u - .7) / (D - .7)) ** 1.6; o = s * (.62 * ss(u / .35) - .18 * g); q = 1.0 + .05 * u / D; yy, xx = np.mgrid[0:H, 0:W].astype(f32); r = np.hypot(xx - 560, yy - 895); rim = np.exp(-((r - 372) / 13) ** 2) * (.7 + .3 * np.sin(np.arctan2(yy - 895, xx - 560) * 9 + 1)); o = o + (rim * g)[..., None] * f32((.16, .52, 1.)) * 1.3 + (cv2.GaussianBlur(rim, (0, 0), 26) * g)[..., None] * f32((.10, .38, .95)) * 1.6; o = Z(o, q); sh = (2.4 * g * math.sin(u * 71), 2.4 * g * math.cos(u * 63)); o = put(o, WQ, ss((u - .30) / .12) * (1 - ss((u - D + .22) / .12)))
    elif t < INS:
        w = t - BANG; k = int(round(w * FPS)); u = slow(w); s, a = door(k); z = depth(cam_at(u)[1]); b = Z(wall(0) * (.25 + .75 * ss((u - .4) / .7)), 1 - (1 - z) * .55); c, m = fire(u); b = b * (1 - .75 * m) + c; o = s + b * (1 - a); c2, m2 = fire(u * .9, .85 * (1 - ss((u - .15) / .5))); o = o * (1 - .30 * m2 * (1 - ss((u - .2) / .5))) + c2 * .62 * (1 - ss((u - .10) / .55)); o = sparks(o, u); sh = nr(w, 30, 3.2); o = put(o, WO, ss((w - .95) / .10) * (1 - ss((w - 1.72) / .12)))
    else: x = t - G0; o = wall(min(x, GB) * SP2); hit = (x % BT); sh = nr(hit, 2.2, 14) if x < GB else sh
    if BANG < t < BANG + 2.6 and t >= INS: o = sparks(o, slow(t - BANG))
    if sh != (0., 0.): o = cv2.warpAffine(o, f32([[1.03, 0, -16.2 + sh[0]], [0, 1.03, -28.8 + sh[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    elif t >= INS: o = Z(o, 1.03)
    e = ss((t - CARD) / .3); o = o * (1 - .88 * e); o = put(o, LOGO, ss((t - CARD) / .15)); o = put(o, E1, ss((t - CARD - .18) / .15)); o = o * (1 - ss((t - END + .35) / .3)); o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{FD}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
def mixb():
    SR = 48000; run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-ss", str(M0), "-i", f"{WK_}/../mus2/{MU}.mp3", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2)[:int(END * SR)].astype(float).copy(); t = np.arange(len(x)) / SR
    x *= np.where(t < BANG - .05, .70, 1.)[:, None]
    for f, at, g in ((os.environ.get("SFX", ""), BANG - .02, 1.7),):
        if f: y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", f, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2); a = int(at * SR); y = y[:len(x) - a]; x[a:a + len(y)] += y * g * np.abs(x[a:a + SR]).max() / np.abs(y).max()
    x *= (np.clip(t / .02, 0, 1) * (1 - np.clip((t - END + .9) / .85, 0, 1) ** 1.5))[:, None]; raw = f"{B3_}/bang.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0])
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{FD}/%04d.jpg", "-i", raw, "-af", f"volume={-14 - lu:.2f}dB,alimiter=limit=0.82:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "14M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{N / FPS:.3f}", OUT]); print(OUT, N, round(END, 2), "s")
if __name__ == "__main__":
    os.makedirs(FD, exist_ok=True); print("bang at", round(BANG, 2), "groups", round(G0, 2), "card", round(CARD, 2))
    if not ONLY_: [os.remove(f"{FD}/{f}") for f in os.listdir(FD)]
    with Pool(4, start) as p: list(p.imap_unordered(one, ONLY_ or range(N), chunksize=1 if ONLY_ else 5))
    if not ONLY_: mixb()
