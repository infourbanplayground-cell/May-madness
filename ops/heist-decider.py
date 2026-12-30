#!/usr/bin/env python3
"""EP.09's second semi-final, THE DECIDER (owner on the first cut: "make it cooler, better music"): first plays second, two points apart, and they won night one TOGETHER. Their night-one painting, alive through its depth map; the lamp dies in the track's own silence; the drop blows both doors.
python3 ops/heist-decider.py <work> <state.json> <boxes 3D dir> semi2 <out.mp4> [n,n = stills]      Also semi1 and final. Music: Mixkit 400 (free licence, no credit needed), the owner's pick out of four: quiet, then the drop at 13.86 s.
Only true while the winner of this match is champion whatever happens after: worked out with ops/heist-standings.mjs before it was made."""
import os, sys
R1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
exec(compile(open(R1 + "ops/heist-ko-rows.py").read().split("\ndef one(i):")[0], "ko", "exec"))
import json as _j
PTS = _j.load(open(os.environ["TABLE"]))["table"]; BYID = {p["id"]: (i + 1, p["pts"]) for i, p in enumerate(PTS)}; HA, AA = "p_mptqpbkf_p7qv5", "p_mqf8rb1i_seau4"; S1 = KN in ("semi1", "final"); FIN = KN == "final"; assert S1 or {BYID[HA][0], BYID[AA][0]} == {1, 2}; GAP = abs(BYID[HA][1] - BYID[AA][1]); assert S1 or HA in pids(SETS[0][0]) and AA in pids(SETS[0][1])
DROP, BAR = 4.0, 1.447 if FIN else 1.383; HIT = (1., 1. + BAR / BT); END = DROP + 6 * BAR - .75; N = int(END * FPS); MUS[KN] = ("../mus3/m400", 13.86 - DROP, 1); BK = DROP + 3 * BAR; FD = f"{B39}/f-decider" + ("F" if FIN else "1" if S1 else "")
FACE_ = dict(qusai=(453, 1275), almuntaser=(445, 1070), hassan=(440, 960), aamir=(540, 384)); WHO = ("qusai", "almuntaser")
if FIN: WHO = ("qusai", "hassan" if HA in pids(SETS[0][0]) + pids(SETS[0][1]) else "aamir")
_st = start; ORD = {1: "1ST", 2: "2ND"}
def start():
    global DU, DP, STRIPS, T1, T2, T3, EM
    _st(); DU = cv2.imread(f"{WK9}/../sw/duo.jpg").astype(f32) / 255; DP = cv2.GaussianBlur(np.load(f"{WK9}/../sw/duo.npy").astype(f32), (0, 0), 3)
    tl = lambda s, p=60: tile(s, 1080, 122, 118, pad=p)[..., None]; STRIPS = [tl(f"{ORD[BYID[HA][0]]}: HASSAN, {BYID[HA][1]}", 135), tl(f"{ORD[BYID[HA][0]]} V {ORD[BYID[AA][0]]}"), tl("SEMI-FINAL 2")]
    T1 = words([("NIGHT ONE.", "c", 190, 1390, CREAM), ("THEY WON IT TOGETHER.", "c", 100, 1535, GOLD)]); T2 = words([("TONIGHT", "c", 210, 960, CREAM)]); T3 = words([(f"{GAP} POINTS APART.", "c", 84, 1572, CREAM), ("WINNER TAKES THE SEASON.", "c", 104, 1678, GOLD)], 980)
    if S1:      # semi-final 1: their fifth semi-final against each other this season; no score on it (owner)
        global SC1
        SC1 = {k: (cv2.imread(f"{WK9}/../sw/{k}.jpg").astype(f32) / 255, cv2.GaussianBlur(np.load(f"{WK9}/../sw/{k}.npy").astype(f32), (0, 0), 3)) for k in WHO}
        if "aamir" in WHO: SC1["aamir"] = tuple(cv2.resize(v, (1536, 1920), interpolation=cv2.INTER_CUBIC)[:, 282:1362] for v in SC1["aamir"])      # his picture is 4:5: fill the frame, his face in the middle
        T1 = [words([("4 SEMI-FINALS.", "c", 170, 420, CREAM), ("QUSAI BEAT ALMUNTASER ONCE.", "c", 112, 560, GOLD)]), words([("4 SEMI-FINALS.", "c", 170, 420, CREAM), ("ALMUNTASER BEAT QUSAI 3 TIMES.", "c", 112, 560, GOLD)])]; T2 = words([("TONIGHT", "c", 210, 870, CREAM), ("NUMBER FIVE", "c", 130, 1050, GOLD)]); STRIPS = [tl("NUMBER FIVE"), tl("NUMBER FIVE"), tl("SEMI-FINAL 1")]; T3 = words([("THEIR FIFTH SEMI-FINAL.", "c", 84, 1572, CREAM), ("WINNER PLAYS THE FINAL.", "c", 104, 1678, GOLD)], 980)
    if FIN: T1 = [words([("16 PAIRS", "c", 210, 400, CREAM), ("STARTED TONIGHT.", "c", 112, 560, GOLD)]), words([("2 PAIRS", "c", 210, 1400 if "aamir" in WHO else 400, CREAM), ("ARE LEFT.", "c", 112, 1560 if "aamir" in WHO else 560, GOLD)])]; T2 = words([("LAST MATCH", "c", 190, 870, CREAM), ("OF THE SEASON", "c", 130, 1050, GOLD)]); STRIPS = [tl("THE FINAL")] * 3; T3 = words([("LAST TWO BOXES.", "c", 84, 1572, CREAM), ("WINNERS TAKE THE NIGHT.", "c", 104, 1678, GOLD)], 980)
    r = np.random.default_rng(5); EM = [(r.uniform(0, W), r.uniform(0, H), r.uniform(60, 330), r.uniform(-60, 60), r.uniform(0, 6.3), r.uniform(.8, 3.4)) for _ in range(95)]
def embers(o, t, k):
    """sparks still in the air: they rise, sway and are out of focus when they are near"""
    im = np.zeros((H // 2, W // 2, 3), f32)
    for x, y, v, dx, ph, z in EM:
        q = lambda s: ((x + dx * s + 22 * math.sin(ph + s * 1.7)) % W / 2, (y - v * s) % H / 2); a, b = q(t), q(t - .02); g = .5 + .5 * math.sin(ph * 3 + t * 5)
        if abs(a[1] - b[1]) > 60 or abs(a[0] - b[0]) > 60: continue
        cv2.line(im, tuple(int(c * 8) for c in b), tuple(int(c * 8) for c in a), (.16 * g, .50 * g, 1. * g), max(1, int(z)), cv2.LINE_AA, 3)
    b = cv2.resize(im, (W, H)); return o + (b * .9 + cv2.GaussianBlur(b, (0, 0), 7) * 1.6) * k
def paint(t):
    """into the painting: near things grow faster than far ones, so it is a place and not a picture"""
    e = t / DROP; z = 1.24 + .30 * e; fx, fy = 545, 330; cx, cy = 560, 548 - 92 * ss(e * 1.05); yy, xx = np.mgrid[0:H, 0:W].astype(f32); s = 1440 / H / z * 1.12; X, Y = cx + (xx - W / 2) * s, cy + (yy - H / 2 + 120) * s
    amp = (e - .35) * .16; sw = 26 * math.sin(e * 2.6 - 1.1)
    X0, Y0 = X, Y
    for _ in range(4): d = cv2.remap(DP, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .45; X = X0 - (X0 - fx) * d * amp - d * sw; Y = Y0 - (Y0 - fy) * d * amp
    o = cv2.remap(DU, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); d = cv2.remap(DP, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[..., None]
    lx = -200 + 1500 * ss(e * 1.15); lt = np.exp(-(((xx - lx - yy * .18) / 330) ** 2))[..., None]; o = o * (.80 + .20 * d) * (.92 + .55 * lt * d); f = ss(t / .22) * (1 - .97 * ss((t - 3.02) / .22)); return o * f
def paint1(t):
    """Qusai alone, then AlMuntaser: into each picture, and past the foreground"""
    k = 0 if t < 1.62 else 1; u = t - 1.62 * k; e = u / 1.6; I, D = SC1[WHO[k]]; fx, fy = FACE_[WHO[k]]; z = 1.06 + .34 * e; yy, xx = np.mgrid[0:H, 0:W].astype(f32); cx, cy = 540 + (fx + 40 - 540) * e * .8, 960 + (fy - 1000) * e * .55; cx, cy = float(np.clip(cx, 540 / z, 1080 - 540 / z)), float(np.clip(cy, 960 / z, 1920 - 960 / z)); X0, Y0 = cx + (xx - 540) / z, cy + (yy - 960) / z; X, Y = X0, Y0; a = e * .22; sw = (30, -30)[k] * (e - .5)
    for _ in range(4): d = cv2.remap(D, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .45; X = X0 - (X0 - fx) * d * a - d * sw; Y = Y0 - (Y0 - fy) * d * a
    o = cv2.remap(I, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); d = cv2.remap(D, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[..., None]; lx = -300 + 1700 * ss(e); lt = np.exp(-(((xx - lx - yy * .18) / 330) ** 2))[..., None]
    return o * (.90 + .20 * d) * (.98 + .45 * lt * d) * ss(t / .2) * (1 - .97 * ss((t - 3.02) / .22)) * (1 - .75 * math.exp(-(((t - 1.62) / .07) ** 2)))
def cover(t):
    """seconds after the drop: closed doors, box one, box two, both"""
    global ZM, DY
    x = t - DROP; u = 1 + x / BT; k = s5((x - BAR + .28) / .42); e = s5((t - BK) / .8); pump = .02 * math.exp(-((x % BAR) * 4.5)) if x > 0 else 0; z1 = 1.20 + .05 * max(0, x) / BAR; ZM = (z1 * (1 - k) + (1.0 + .02 * max(0, x - BAR)) * k) * (1 - e) + .70 * e + pump; DY = 330 * (1 - k) * (1 - e) - 58 * e
    j = 0 if x < BAR - .02 else 1 if t < BK - .1 else 2; STB[0] = STRIPS[j]; o = scene(0, min(u, 1 + x / BT)); return o
def one(i):
    global ZM, DY
    t = i / FPS; x = t - DROP
    if t < DROP - .10:
        o = paint1(t) if S1 else paint(t); o = put(o, T1[t >= 1.62] if S1 else T1, (1 if t > 1 and S1 else ss((t - .30) / .16)) * (1 - ss((t - 2.98) / .16))); o = put(o, T2, ss((t - 3.26) / .10) * (1 - ss((t - DROP + .22) / .1)))
    else:
        mv = -.12 < x < .5 or abs(x - BAR) < .45 or 0 < t - BK < .8; n = 5 if mv else 1; o = sum(cover(t + (q - n // 2) / n * .6 / FPS) for q in range(n)) / n
        for at in (0, BAR, 3 * BAR):
            z = x - at + .04
            if 0 <= z < .6: k = 17 * math.exp(-z * 8); o = cv2.warpAffine(o, f32([[1.02, 0, -11 + k * math.sin(z * 55)], [0, 1.02, -19 + k * math.cos(z * 47)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        o = embers(o, x, ss(x / .3)); g = f32((.05, .16, .36)) * .30 * math.exp(-(max(0, x) % BAR) * 3) * ss(x / .05 + 1); yy = np.linspace(0, 1, H)[:, None, None].astype(f32); o = o + g * yy ** 2 * (x > 0); o = put(o, LOGOS, ss((t - BK - .66) / .2)); o = put(o, T3, ss((t - BK - .70) / .2)); o = o * ss((x + .10) / .08)
    o = o * (1 - ss((t - END + .3) / .27)); o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{FD}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
if __name__ == "__main__":
    os.makedirs(FD, exist_ok=True); print([[label(t) for t in s] for s in SETS], GAP, BYID[HA], BYID[AA], N, round(END, 2))
    if not ONLY_: [os.remove(f"{FD}/{f}") for f in os.listdir(FD)]
    with Pool(4, start) as p: list(p.imap_unordered(one, ONLY_ or range(N), chunksize=1 if ONLY_ else 4))
    if not ONLY_ or os.environ.get("MIX"): mix()
