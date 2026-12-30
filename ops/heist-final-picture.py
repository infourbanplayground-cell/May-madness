#!/usr/bin/env python3
"""EP.09's final from the owner's own painting of the four finalists, unchanged, alive through its depth map: Qusai needs a win for third, two are in the way, then the drop opens the whole picture.
python3 ops/heist-final-picture.py <work> <state.json> <boxes 3D dir> final <out.mp4> [n,n = stills; MIX=1 = then mux]     TABLE=<standings json>   Needs <work>/../sw/f9.jpg + f9.npy (Depth Anything). Music: Mixkit 400, free."""
import os, sys
R2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
exec(compile(open(R2 + "ops/heist-decider.py").read().split("\ndef paint(t):")[0], "dec", "exec"))
B2 = 8.34; END = 12.2; N = int(END * FPS); FD = f"{B39}/f-finalpic"; _s2 = start
def start():
    global PI_, DE, X1, X2, X3, X4, X5, EDGE
    _s2(); a = cv2.imread(f"{WK9}/../sw/f9.jpg").astype(f32) / 255; PI_ = np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), 1.6)) * .35, 0, 1); DE = cv2.GaussianBlur(np.load(f"{WK9}/../sw/f9.npy").astype(f32), (0, 0), 3)
    X1 = words([("QUSAI", "c", 230, 1400, CREAM), ("NEEDS A WIN FOR 3RD.", "c", 116, 1575, GOLD)]); X2 = words([("TWO IN THE WAY:", "c", 150, 1420, CREAM), ("AAMIR & YAHYA.", "c", 132, 1575, GOLD)]); X3 = words([("THE FINAL", "c", 230, 960, CREAM)])
    X4 = words([("WIN = 3RD PLACE FOR QUSAI", "c", 92, 1690, GOLD)], 980); X5 = words([("QUSAI & MUNTHER V AAMIR & YAHYA", "c", 72, 1600, CREAM), ("WINNERS TAKE THE NIGHT.", "c", 104, 1694, GOLD)], 980)
    EDGE = None
YY, XX = np.mgrid[0:H, 0:W].astype(f32)
def view(cx, cy, z, sy, a, sw):
    """the painting with its near things nearer: (cx, cy) of the picture stands at (540, sy) on the screen"""
    X0, Y0 = cx + (XX - 540) / z, cy + (YY - sy) / z; X, Y = X0, Y0
    for _ in range(4): d = cv2.remap(DE, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .45; X = X0 - (X0 - cx) * d * a - d * sw; Y = Y0 - (Y0 - cy) * d * a
    o = cv2.remap(PI_, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); d = cv2.remap(DE, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]; e = np.clip((Y + 4) / 90, 0, 1) * np.clip((1444 - Y) / 130, 0, 1); return o * e[..., None], d
def pic(t):
    x = t - DROP
    if t < 1.62: e = t / 1.62; o, d = view(326 - 18 * e, 700 - 12 * e, 1.80 + .26 * e, 860, .10 + .16 * e, 26 * (e - .5)); l = .80 + .5 * np.exp(-(((XX - (-300 + 1700 * ss(e)) - YY * .18) / 330) ** 2))[..., None] * d
    elif t < DROP - .1: e = (t - 1.62) / 1.45; o, d = view(792 + 10 * e, 640 + 8 * e, 1.80 + .26 * e, 800, .10 + .16 * e, -26 * (e - .5)); l = .80 + .5 * np.exp(-(((XX - (1400 - 1700 * ss(e)) - YY * .18) / 330) ** 2))[..., None] * d
    else:
        k = s5((x + .06) / .62); m = s5((x - BAR + .12) / .7); y = max(0, x); z = 3.0 * (1 - k) + (1.40 - .025 * y) * k; z = z * (1 - m) + (1.0 + .012 * max(0, x - BAR)) * m; pump = .018 * math.exp(-((x - BAR) % 1.447) * 4.5) if x > BAR else 0; sy = 930 * (1 - m) + 880 * m
        o, d = view(540, (430 * (1 - k) + 712 * k) * (1 - m) + 720 * m, z + pump, sy, .20 * (1 - m) + .05 * m + .03 * math.sin(y * .8), 14 * math.sin(y * 1.1)); g = .5 + .5 * math.sin(y * 1.9); far = np.clip(1 - d * 1.6, 0, 1); side = np.clip((XX - 540) / 540, -1, 1)[..., None]
        l = .96 + .10 * math.sin(y * 2.4); o = o * (1 + .55 * math.exp(-y * 3.2)) + far * (f32((.50, .10, .06)) * np.clip(-side, 0, 1) * g + f32((.10, .04, .46)) * np.clip(side, 0, 1) * (1 - g)) * .30 * ss(y / .5)      # the police light turns, slowly
    return o * l
def one(i):
    t = i / FPS; x = t - DROP
    if t < DROP - .10:
        o = pic(t) * ss(t / .2) * (1 - .985 * ss((t - 3.04) / .2)) * (1 - .8 * math.exp(-(((t - 1.62) / .06) ** 2))); o = o * (1 - .45 * np.clip((YY - 1150) / 500, 0, 1))[..., None]
        o = put(o, X1, ss((t - .22) / .14) * (t < 1.62)); o = put(o, X2, (t >= 1.62) * ss((t - 1.66) / .1) * (1 - ss((t - 3.0) / .14))); o = put(o, X3, ss((t - 3.26) / .1) * (1 - ss((t - DROP + .22) / .1)))
    else:
        mv = x < .6 or abs(x - BAR - .2) < .45; n = (11 if x < .5 else 7) if mv else 1; o = sum(pic(max(DROP - .1, t + (q - n // 2) / n * .6 / FPS)) for q in range(n)) / n
        for at in (0, BAR, B2 - DROP):
            z = x - at + .04
            if 0 <= z < .6: k = 15 * math.exp(-z * 8); o = cv2.warpAffine(o, f32([[1.02, 0, -11 + k * math.sin(z * 55)], [0, 1.02, -19 + k * math.cos(z * 47)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        o = embers(o, x, .8 * ss(x / .3)); o = put(o, X4, ss((x - BAR - .5) / .16) * (1 - ss((t - B2 + .1) / .12))); o = put(o, X5, ss((t - B2 - .02) / .14)); o = put(o, LOGOS, ss((t - B2 - .3) / .25)); o = o * ss((x + .10) / .08)
    o = o * (1 - ss((t - END + .3) / .27)); br = np.clip(o - .85, 0, 1); o = o + cv2.GaussianBlur(br, (0, 0), 16) * .5; o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{FD}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
if __name__ == "__main__":
    os.makedirs(FD, exist_ok=True)
    if not ONLY_: [os.remove(f"{FD}/{f}") for f in os.listdir(FD)]
    with Pool(4, start) as p: list(p.imap_unordered(one, ONLY_ or range(N), chunksize=1 if ONLY_ else 4))
    if not ONLY_ or os.environ.get("MIX"): mix()
