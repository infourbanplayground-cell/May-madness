# -*- coding: utf-8 -*-
"""One phone photo, ten stars (owner, 22 Dec 2026, after the rockstar: "what about for each session?"). The same relight as
ops/headliners-rockstar.py, with each night's own stage, lamps and prop. The face is never redrawn. SHOWS THE SECRET GENRES.
  EYES=x1,y1,x2,y2 python3.13 ops/headliners-stars.py <cutout.png> <props dir> <out dir> [night ...]   then ops/render-headliners.mjs stars"""
import importlib.util, math, os, sys
import cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1350; EX, EYY = 540, 500
EY = [float(v) for v in os.environ.get("EYES", "504,421,665,416").split(",")]; ED = math.hypot(EY[2] - EY[0], EY[3] - EY[1]); K = 176 / ED; PR = sys.argv[2]
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); C = lambda *v: np.array(v, np.float32); mask = lambda a: a[..., None]
def hexc(h): return C(*[(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
def noise(sc, sd):
    q = np.random.default_rng(sd); o = np.zeros((H, W), np.float32)
    for i in range(5): o += cv2.resize(q.random((max(2, H // (sc >> i)), max(2, W // (sc >> i)))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .5 ** i
    return (o - o.min()) / (o.max() - o.min())
def figure():
    src = Image.open(sys.argv[1]).convert("RGBA"); im = src.resize((round(src.width * K), round(src.height * K)), Image.LANCZOS); P = Image.new("RGBA", (W, H)); P.paste(im, (round(EX - (EY[0] + EY[2]) / 2 * K), round(EYY - (EY[1] + EY[3]) / 2 * K)), im); p = np.asarray(P).astype(np.float32) / 255
    a = G(cv2.erode(np.clip((p[..., 3] - .16) * 1.25, 0, 1), np.ones((3, 3))), .8); lin = p[..., :3] ** 2.2; lin[..., 1] *= .95; return a, lin
A1, LIN = figure(); AL = mask(A1); LUM = (LIN * C(.3, .59, .11)).sum(2); DET = np.exp((np.log(LUM + .004) - G(np.log(LUM + .004), 26)) * .55); DIST = cv2.distanceTransform((A1 > .5).astype(np.uint8), cv2.DIST_L2, 5); OUTD = cv2.distanceTransform((A1 <= .5).astype(np.uint8), cv2.DIST_L2, 5)


def lit(left, right, key=.74, tint=C(1.04, .97, .95), top=None, kl=1., kr=1., sat=1., topk=.42):
    """His own shading under a soft key, two coloured lamps wrapping in from behind, an edge light on the hair."""
    shape = G(LUM, 5); f = G(A1, 60); gx = cv2.Sobel(f, cv2.CV_32F, 1, 0, ksize=5); mx = np.abs(gx).max(); l, r = np.clip(gx / mx, 0, 1) ** .8, np.clip(-gx / mx, 0, 1) ** .8; rim, wrap = np.exp(-DIST / 8), np.exp(-DIST / 74); side = np.clip((xx - EX) / 190, -1, 1); L_, R_ = np.clip(.16 - side * .9, 0, 1), np.clip(side * .9 + .16, 0, 1); tex = .22 + 1.5 * np.clip(shape, 0, 1) ** .7
    hair = np.clip((.075 - G(LUM, 3)) / .06, 0, 1) * np.clip((520 - yy) / 120, 0, 1); soft = (1 - hair) + hair * (.12 + 5.5 * np.clip(LUM, 0, .14)); fall = key * (1 - .62 * np.clip((yy - 640) / 500, 0, 1)); g = LIN * mask(fall * DET) * tint; m = mask((g * C(.3, .59, .11)).sum(2)); g = m + (g - m) * sat
    a, b = (l * .5 + L_ * wrap * .70) * tex * DET * soft + rim * L_ * 1.15 * (.35 + .65 * soft), (r * .5 + R_ * wrap * .75) * tex * DET * soft + rim * R_ * 1.25 * (.35 + .65 * soft); g = g + mask(a) * left * kl + mask(b) * right * kr * 1.1
    return g if top is None else g + mask(rim * np.clip((560 - yy) / 260, 0, 1) * topk) * top
def beam(x, y, ang, col, w=.07, k=1., sm=None, reach=420): dx, dy = xx - x, yy - y; r = np.hypot(dx, dy) + 1; d = np.arctan2(dx, dy) - math.radians(ang); return mask(np.exp(-(d / w) ** 2) / (1 + r / reach) * k * (1 if sm is None else .35 + .95 * sm)) * col
def lamp(x, y, col, s=26, k=5.): r2 = (xx - x) ** 2 + (yy - y) ** 2; return mask(np.exp(-r2 / s ** 2) * k) * (col * .5 + .5) + mask(np.exp(-r2 / (s * 4.2) ** 2) * .5) * col
def glowc(x, y, s, col, k): return mask(np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / s ** 2) * k) * col
def draw(fn): c = np.zeros((H, W, 3), np.float32); fn(c); return c
def prop(x, fn, w, cx, cy, rot=0, ax=.5, ay=.5, k=1., shadow=.45, tint=1., blur=0):
    i = Image.open(f"{PR}/{fn}.png").convert("RGBA"); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); c = Image.new("RGBA", (W, H)); c.paste(i, (round(cx - i.width * ax), round(cy - i.height * ay)), i); c = c.rotate(rot, Image.BICUBIC, center=(cx, cy)) if rot else c; q = np.asarray(c).astype(np.float32) / 255
    a = q[..., 3:]; col = q[..., :3] ** 2.2 * a * k * tint
    if blur: a, col = mask(G(a[..., 0], blur)), G(col, blur)
    if shadow: x = x * (1 - shadow * (mask(G(np.roll(a[..., 0], 12, 0), 9)) * AL * (1 - a)))
    return x * (1 - a) + col
def bits(n, cols, sd, size=(3, 9), k=1.2, up=False, bl=0):
    r = np.random.default_rng(sd); c = np.zeros((H, W, 3), np.float32)
    for _ in range(n):
        x, y = r.uniform(0, W), (H - r.gamma(2, 260) if up else r.uniform(0, H)); s = r.uniform(*size)
        if abs(x - EX) < 185 and 270 < y < 790: continue
        a = r.uniform(0, 3.14); pts = cv2.boxPoints(((x, y), (s, s * r.uniform(.3, .9)), math.degrees(a))); cv2.fillPoly(c, [np.int32(pts * 8)], [float(v) * k * r.uniform(.35, 1.3) for v in cols[r.integers(len(cols))]], cv2.LINE_AA, 3)
    return G(c, bl) if bl else c
def finish(x, name, expo=1.12, low=.55, bloom=(.35, .22), gr=.014):
    x = x * mask(1 - low * np.clip((yy - 960) / 330, 0, 1) ** 1.1); b = np.maximum(0, x - .55); x = x + G(b, 10) * bloom[0] + G(b, 40) * bloom[1]; y = 1 - np.exp(-np.clip(x, 0, None) * expo); y = np.clip(y, 0, 1) ** (1 / 2.2); y = y * .35 + y * y * (3 - 2 * y) * .65; y = y + np.random.default_rng(4).normal(0, gr, (H, W, 1)); os.makedirs(sys.argv[3], exist_ok=True); Image.fromarray((np.clip(y, 0, 1) * 255).astype(np.uint8)).save(f"{sys.argv[3]}/star-{name}.png")
HAIR = os.environ.get("HAIR", "")
def hair(x, which, l, r, t):
    """A layer of the grown hair (ops/headliners-hair3d.py), its three lamps coloured for this night."""
    q = np.asarray(Image.open(f"{PR}/hair-{which}.png").convert("RGBA").resize((W, H))).astype(np.float32) / 255; a = np.clip(q[..., 3:] * 1.05, 0, 1); v = q[..., :3] ** 2.2 * a; c = (mask(v[..., 0]) * l + mask(v[..., 1]) * r + mask(v[..., 2]) * t * .8) * 1.5 + .0035 * a
    x = x * (1 - .55 * mask(G(np.roll(a[..., 0], 8, 0), 12)) * (1 - a) * (AL if which == "front" else 1)); return x * (1 - a) + c
def comp(bg, fg, l=None, r=None, t=None):
    if not HAIR or l is None: return bg * (1 - AL) + fg * AL
    x = hair(bg, "back", l, r, t); x = x * (1 - AL) + fg * AL; y = hair(x, "front", l, r, t); own = mask(G(np.clip((.10 - G(LUM, 4)) / .05, 0, 1) * np.clip((A1 - .5) * 4, 0, 1), 3) * np.clip((500 - yy) / 70, 0, 1)); return y * (1 - own) + x * own
WRM = C(1, .72, .46); base = lambda *c: np.zeros((H, W, 3), np.float32) + C(*c)


def n1():
    s = noise(420, 3) ** 1.6; R, B = C(1, .10, .02), C(.06, .28, 1); bg = base(.006, .004, .014)
    for x, a, c, k in ((90, 34, R, 1.1), (90, 8, R, .8), (250, 20, R, .7), (990, -34, B, 1.3), (990, -8, B, 1.), (830, -20, B, .8), (400, 26, WRM, .34), (680, -26, WRM, .34)): bg += beam(x, 60, a, c, .075, k, s)
    for x in (90, 250, 400, 680, 830, 990): bg += lamp(x, 60, R if x < 300 else B if x > 760 else WRM)
    x = prop(comp(bg, lit(R * .95, B, top=WRM), R, B, WRM * .55), "mic", 610, 668, 905, 0, .51, .30, 1.25); e = bits(190, [C(1, .34, .06)], 4, (1.5, 9), 1.6, True); finish(x + e + G(e, 7) * 1.6, "1")
def n2():
    P, O = C(1, .03, .30), C(1, .36, .04); s = noise(420, 5); bg = base(.030, .004, .045) + mask(np.clip(1 - yy / H, 0, 1) ** 1.5 * .16) * C(.5, .05, 1); bx, by = 540, 128
    dots = draw(lambda c: [cv2.ellipse(c, ((float(bx + math.cos(a) * r), float(by + math.sin(a) * r * .95)), (float(7 + r * .036), float(5 + r * .020)), math.degrees(a) + 90), [float(v) * k for v in q], -1, cv2.LINE_AA) for j in range(3, 26) for i in range(26) for a, r, k, q in [(i / 26 * 6.283 + j * .13, 60 + j * 52, .16 + .75 * ((i * 7 + j * 5) % 5 == 0), (P, O, WRM, C(.36, .05, 1))[(i + j) % 4])]])
    for a in range(-80, 81, 16): bg += beam(bx, by, a, (P, O, C(.36, .05, 1))[(a // 16) % 3], .022, .30, s, 700)
    x = comp(bg + G(dots, 2) * .85, lit(P, O, .78, top=C(.8, .3, 1)) + G(dots, 3) * mask(.10 + .22 * np.clip((yy - 780) / 200, 0, 1))); x = prop(x, "ball", 300, bx, 96, 0, k=1.35, shadow=0); r = np.random.default_rng(3)
    st = draw(lambda c: [cv2.line(c, (int(u - l * dx), int(v - l * dy)), (int(u + l * dx), int(v + l * dy)), (1.6, 1.4, 1.2), 1, cv2.LINE_AA) for u, v, l in [(470, 70, 46), (612, 116, 34), (560, 40, 26), (90, 420, 30), (985, 330, 34), (930, 760, 26), (130, 800, 24)] for dx, dy in ((1, 0), (0, 1), (.4, .4), (.4, -.4))]); finish(x + st + G(st, 4) * 2, "2")
def n3():
    N, Y = C(.02, .16, 1), C(1, .50, .06); bg = base(.004, .012, .06) + glowc(540, 470, 620, C(.02, .12, .7), .75); d = np.hypot(xx - 540, yy - 470); bg += mask(np.exp(-((d - 420) / 20) ** 2)) * C(.55, .24, .03) + mask(np.exp(-((d - 420) / 90) ** 2) * .22) * Y
    b = draw(lambda c: [cv2.circle(c, (int(540 + 420 * math.cos(q)), int(470 + 420 * math.sin(q))), 11, (3.4, 2.5, 1.3), -1, cv2.LINE_AA) for q in np.linspace(0, 6.283, 40, False)]); bg += b + G(b, 14) * .9
    x = comp(bg, lit(Y, N, .86, C(1.06, .98, .92), WRM, 1., 1.15)); x = prop(x, "chain", 590, 540, 905, 0, .5, .40, 1.5, .6); g = bits(130, [C(1, .55, .10), C(1, .8, .4)], 9, (3, 11), 1.1, False, .6); finish(x + g, "3")
def n4():
    T, O = C(.01, .42, .36), C(1, .36, .05); q = np.zeros((H, W), np.uint8); s_ = 118
    for j in range(-1, 13):
        for i in range(-1, 11):
            cx, cy = i * s_ + (s_ // 2) * (j % 2), j * s_ * .86
            for k in range(8): a, b_ = k * math.pi / 4, (k + .5) * math.pi / 4; c_ = (k + 1) * math.pi / 4; cv2.fillPoly(q, [np.int32([(cx + 42 * math.cos(a), cy + 42 * math.sin(a)), (cx + 26 * math.cos(b_), cy + 26 * math.sin(b_)), (cx + 42 * math.cos(c_), cy + 42 * math.sin(c_)), (cx, cy)])], 255, cv2.LINE_AA)
            cv2.circle(q, (int(cx), int(cy)), 11, 0, -1, cv2.LINE_AA)
    q = q.astype(np.float32) / 255; back = glowc(540, 520, 560, O, 1.5) + mask(np.clip(yy / H, 0, 1)) * T * .5; bg = base(.010, .020, .024) + G(q, 1.2)[..., None] * back * 1.1 + mask(G(q, 16)) * back * .5
    x = comp(bg, lit(O, T * 1.7, .86, C(1.08, .97, .86), C(1, .6, .25), 1., .9)); 
    for cx, cy, w, bl in ((120, 330, 300, 0), (965, 250, 330, 0), (290, 120, 170, 2.2), (800, 90, 150, 2.6)): x = prop(x, "lantern", w, cx, cy, 0, .5, .5, 1.25, 0, C(1, .74, .52), bl) + glowc(cx, cy + w * .12, w * .62, O, .42)
    e = bits(120, [C(1, .5, .12)], 6, (1.5, 5), 1.4); finish(x + e + G(e, 6), "4")
def n5():
    A, Cn = C(.30, 1, .02), C(.02, .75, 1); s = noise(300, 8); bg = base(.002, .008, .010)
    for i, a in enumerate(range(-76, 77, 8)): bg += beam(540, -40, a, A if i % 3 else Cn, .0075, 1.5, s, 1500) + beam(540, -40, a, A if i % 3 else Cn, .03, .13, s, 1500)
    led = ((np.sin(xx / 3.2 * math.pi / 2) ** 2) * (np.sin(yy / 3.2 * math.pi / 2) ** 2)); w = np.sin(xx / 60 + np.sin(yy / 90) * 2) * np.sin(yy / 46) > .55; bg += mask(led * w * np.clip((yy - 180) / 260, 0, 1) * .55) * A * .55 + mask(led * .03)
    f = lit(A, Cn, .60, C(.95, 1.02, 1.0), Cn, .85, 1.05); x = comp(bg, f)
    for y0, h, dx in ((610, 7, 26), (838, 14, -34), (905, 5, 60), (1010, 20, 22), (275, 5, -30)): x[y0:y0 + h] = np.stack([np.roll(x[y0:y0 + h, :, c], dx + (c - 1) * 9, 1) for c in range(3)], 2)
    finish(x + mask((np.sin(yy * math.pi / 2) > .3) * .004), "5", 1.2)
def n6():
    B, Y = C(.03, .13, .75), C(1, .55, .20); s = noise(460, 12) ** 1.4; bg = base(.004, .008, .030) + beam(540, -160, 0, C(.55, .62, 1), .30, .95, s, 900) + mask(s * .10) * B; bg += glowc(150, 1000, 260, B, .22) + glowc(940, 980, 260, B, .22)
    for x_, y_, k in ((90, 560, .5), (205, 470, .3), (980, 600, .45), (890, 450, .3), (60, 300, .2), (1010, 280, .2)): bg += mask(np.clip(1.6 - np.hypot(xx - x_, yy - y_) / 24, 0, 1) * k) * Y * .8
    x = comp(bg, lit(B * 1.4, Y, .84, C(.98, .96, 1.04), C(.7, .8, 1), .9, .85, .62, .8)); x = prop(x, "oldmic", 640, 716, 850, 0, .46, .22, 1.3, .55); finish(x + mask(noise(260, 5) ** 2.4 * np.clip((yy - 640) / 700, 0, 1) * .22) * C(.4, .5, 1), "6")
def n7():
    P, T = C(1, .06, .32), C(.03, .72, .78); g = np.clip((xx * .5 + yy) / (W * .5 + H), 0, 1); bg = mask(1 - g) * C(.95, .10, .40) + mask(g) * C(.36, .08, .95); r = np.random.default_rng(8)
    rays = ((np.arctan2(yy - 520, xx - 540) / math.pi * 14) % 2 < 1).astype(np.float32); bg = bg * mask(1 + .16 * G(rays, 1.2)); 
    for _ in range(15):
        a = r.uniform(0, 6.28); d0 = r.uniform(400, 700); u, v, q = 540 + math.cos(a) * d0, 480 + math.sin(a) * d0, r.uniform(44, 118); d = np.hypot(xx - u, yy - v) / q; m = np.clip((1 - d) * q / 1.4, 0, 1); c = (C(1, .62, .06), C(.03, .72, .78), C(1, .92, .9), C(1, .10, .42))[r.integers(4)]; sh = .46 + .62 * np.clip(1 - np.hypot(xx - u + q * .36, yy - v + q * .4) / (q * 1.5), 0, 1); bg = bg * (1 - mask(m)) + mask(m * sh) * c + mask(m * np.exp(-((xx - u + q * .40) ** 2 + (yy - v + q * .44) ** 2) / (q * .16) ** 2) * 1.2)
    x = comp(bg, lit(C(1, .50, .06), T * 1.2, .98, C(1.05, .97, .98), C(1, .8, .9), .9, .95, 1.12)); finish(x + bits(120, [C(1, .7, .08), C(.05, .8, .9), C(1, 1, 1)], 11, (7, 18), .9), "7", 1.25, .35)
def n8():
    cols = [C(1, .16, .01), C(1, .46, .02), C(.95, .02, .24), C(.02, .42, .30), C(1, .66, .30)]; d = G(OUTD, 6); d = d + (15 * np.sin(xx / 78 + d / 95) + 12 * np.cos(yy / 64 - d / 120)) * np.clip(d / 150, 0, 1); bg = base(.05, .004, .035); w = 48.
    for i in range(24): c = cols[i % 5]; q = np.exp(-((d - 20 - i * w) / 7.5) ** 2); bg += mask(q * 1.35) * (c * .8 + .06) + mask(np.exp(-((d - 20 - i * w) / 24) ** 2) * .24) * c
    finish(comp(bg, lit(C(1, .30, .02), C(.95, .03, .34), .84, C(1.07, .97, .90), C(1, .6, .2))), "8", 1.12, .62)
def n9():
    Wt, B = C(.82, .92, 1), C(.05, .24, 1); s = noise(420, 6); bg = base(.004, .010, .035) + glowc(540, 400, 620, B, .42); r = np.random.default_rng(2)
    for sx in (-1, 1):
        for a in (6, 20, 36, 52): bg += beam(540 + sx * 420, 90, -sx * a, Wt, .035, .55, s, 700)
        for j in range(3):
            for i in range(6): bg += lamp(540 + sx * (300 + i * 44), 56 + j * 42, Wt, 13, 4)
    cr = draw(lambda c: [cv2.circle(c, (int(r.uniform(0, W)), int(690 + 470 * r.random() ** .8)), int(r.uniform(1, 3.6)), [float(v) * r.uniform(.4, 2.2) for v in ((1, .95, .85) if r.random() < .7 else (.4, .7, 1))], -1, cv2.LINE_AA) for _ in range(900)]); bg += (cr + G(cr, 5) * 1.3) * mask(np.clip((yy - 640) / 120, 0, 1))
    x = prop(comp(bg, lit(Wt * .9, Wt * .95, .66, C(.98, .99, 1.04), Wt, 1., 1., .95, .6)), "mic", 610, 668, 905, 0, .51, .30, 1.25, tint=C(.85, .9, 1.1)); finish(x + bits(70, [Wt], 5, (2, 8), 1.2), "9")
def n10():
    Au, D = C(1, .52, .10), C(1, .78, .42); s = noise(420, 9); st = noise(64, 4); fold = (np.sin(xx / 21 + np.sin(yy / 210) * 1.1) * .5 + .5) ** 2.2; bg = base(.010, .005, .002) + mask(fold * (.30 + .5 * st)) * Au * .42 * mask(.35 + .65 * np.exp(-((xx - 540) ** 2 + (yy - 440) ** 2) / 560 ** 2)); bg += beam(540, -120, 0, D, .26, .6, s, 900) + beam(60, -40, 26, D, .10, .5, s, 700) + beam(1020, -40, -26, D, .10, .5, s, 700)
    x = comp(bg, lit(Au, Au * 1.05, .88, C(1.08, .98, .86), D, 1.05, 1.05, 1.0, .75)); cf = bits(330, [C(1, .58, .10), C(1, .82, .42), C(.75, .34, .04)], 12, (6, 20), 1.15); fr = bits(26, [C(1, .62, .14)], 13, (30, 54), .8, False, 7); finish(x + cf + G(np.maximum(cf - .7, 0), 6) + fr * (1 - AL * .6), "10")


T = importlib.util.spec_from_file_location("C", HERE + "/ops/mock-headliners-covers.py")
GOLD = "background:linear-gradient(180deg,#FFF6C9 0%,#F6CE55 28%,#A86A10 50%,#FFE58A 54%,#D49A24 78%,#7A4708 100%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 4px 0 #2B1602) drop-shadow(0 12px 14px rgba(0,0,0,.65))"
TT = ["font:250px/1 Protest;color:#FF3A26;transform:rotate(-4deg);bottom:70px;text-shadow:0 8px 24px rgba(0,0,0,.7)|No Let", "font:158px/1 Shrik;color:#FFE9C2;bottom:92px;text-shadow:0 5px 0 #FF9A1F,0 10px 0 #F2541B,0 15px 0 #D81E5B|Golden Point", f"font:186px/1 Fraktur;bottom:72px;{GOLD}|Off the Glass", "font:220px/1 Lalezar;color:#FFE14D;-webkit-text-stroke:16px #A3161A;paint-order:stroke fill;bottom:42px|ليالي مسقط", "font:158px/1 Mich;color:#C6FF1A;letter-spacing:-.03em;bottom:96px|VIBORA", "font:700 170px/1 Jost;color:#F3EFE4;letter-spacing:-.05em;bottom:92px|the slow lob",
      "font:216px/1 Bagel;color:#fff;-webkit-text-stroke:28px #5A0F5C;paint-order:stroke fill;transform:rotate(-4deg);bottom:62px|Bandeja!", "font:216px/1 Shrik;color:#FFE3A3;-webkit-text-stroke:22px #2A0A2E;paint-order:stroke fill;transform:rotate(-3deg);bottom:62px|Chiquita", "font:158px/1 Anton;color:#fff;bottom:88px;text-shadow:0 8px 24px rgba(0,0,0,.6)|OUT OF THE CAGE", "font:900 152px/1 Bodoni;font-style:italic;color:#FFE3A0;letter-spacing:-.03em;bottom:96px;text-shadow:0 8px 24px rgba(0,0,0,.7)|One More Set"]
def go(n): globals()["n" + n](); return n
if __name__ == "__main__":
    ns = sys.argv[4:] or [str(i) for i in range(1, 11)]
    with ProcessPoolExecutor(4) as ex: print(list(ex.map(go, ns)))
    m = importlib.util.module_from_spec(T); T.loader.exec_module(m); h = "".join(f'<div class="cv" id="star-{i + 1}"><img src="file://{os.path.abspath(sys.argv[3])}/star-{i + 1}.png" style="position:absolute;inset:0"><div class="t" style="left:0;right:0;text-align:center;white-space:nowrap;{s.split("|")[0]}">{s.split("|")[1]}</div></div>' for i, s in enumerate(TT) if os.path.exists(f"{sys.argv[3]}/star-{i + 1}.png"))
    open(m.SP + "/headliners-stars.html", "w").write(f"<!doctype html><meta charset='utf-8'><style>{m.CSS}.cv{{width:{W}px;height:{H}px}}</style>{h}")
