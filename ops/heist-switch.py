# -*- coding: utf-8 -*-
"""THE SWITCH, finishing: the owner's paintings as the places the camera drops into, the map's pins and routes, words, grade and sound.
  python3 ops/heist-switch.py <work> <city frames> <out.mp4> [frame,list]     (a frame list writes stills to <city frames>-out)
<work>: v/src (the paintings), da.onnx (Depth Anything V2 small), mus/695.mp3 (Mixkit, licensed), w/sfx (Mixkit). Table: https://heist.urbanpadel.om/state via v/table.mjs.
Nothing in a painting is redrawn: it is moved, lit and cropped."""
import functools, importlib.util, json, math, os, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); _s = importlib.util.spec_from_file_location("sw", ROOT + "/ops/heist-switch3d.py"); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
WK, SRC, DST = sys.argv[1:4]; SRC = SRC.rstrip("/"); OUT = SRC + "-out"; W, H = 1080, 1920; B, FPS, N, ss, cl, lerp, ST = X.B, X.FPS, X.N, X.ss, X.cl, X.lerp, X.ST
CREAM, ORANGE, PINK, GOLD, INK = (246, 234, 211), (255, 138, 36), (255, 45, 120), (255, 200, 66), (14, 8, 22)
PTS = json.loads(os.environ.get("PTS", '{"HASSAN": 153, "AAMIR": 135, "QUSAI": 121, "ALMUNTASER": 113, "HAMED": 103}')); LEAD = PTS["HASSAN"]
ART = dict(HAMED="P-p_mptqpbkf_ixqzu", ALMUNTASER="ep05-p_mptqpbkf_q9xn7", QUSAI="ep02-p_mvpa1bm9_klp6c", AAMIR="ep01-p_mqf8rb1i_seau4", HASSAN="ep07-p_mptqpbkf_p7qv5")
FACE = dict(HAMED=("P-p_mptqpbkf_ixqzu", .49, .20, .17), ALMUNTASER=("P-p_mptqpbkf_q9xn7", .49, .23, .19), QUSAI=("P-p_mvpa1bm9_klp6c", .51, .205, .235), AAMIR=("P-p_mqf8rb1i_seau4", .53, .19, .18), HASSAN=("ep07-p_mptqpbkf_p7qv5", .53, .495, .175))
#              centre x,y and zoom from -> to, dolly from-to, slide: every player's camera does something else
SHOT = dict(HAMED=((.47, .40, 1.26), (.47, .44, 1.03), .14, .0, 20), ALMUNTASER=((.66, .40, 1.16), (.47, .44, 1.06), .0, .16, -60), QUSAI=((.42, .52, 1.28), (.45, .42, 1.10), .0, .16, 26), AAMIR=((.55, .44, 1.03), (.55, .43, 1.14), .0, .0, 0), HASSAN=((.545, .50, 1.62), (.50, .46, 1.02), .24, .0, 34))
WHIP0, WHIP1 = -.17, .13                                    # the head comes up: the city slides out below, the painting in from above


@functools.lru_cache(None)
def F(sz, wd=74, wt=900):
    p = OUT + "/a.ttf"
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont
        f = TTFont(ROOT + "/brand/fonts/Archivo-latin.woff2"); f.flavor = None; f.save(p)
    f = ImageFont.truetype(p, sz); f.set_variation_by_axes([wd if "idth" in str(a["name"]) else wt for a in f.get_variation_axes()]); return f
def word(s, sz, col, wd=74, wt=900, track=0, pad=26):
    """A line of type, drawn once: moved after that, never set again."""
    return _word(s, sz, col, wd, wt, track, pad)
@functools.lru_cache(None)
def _word(s, sz, col, wd, wt, track, pad):
    f = F(sz, wd, wt); w = sum(f.getlength(c) + track for c in s) - track if track else f.getlength(s); im = Image.new("L", (int(w) + 2 * pad, int(sz * 1.3) + 2 * pad), 0); d = ImageDraw.Draw(im)
    if track:
        x = pad
        for c in s: d.text((x, pad), c, font=f, fill=255); x += f.getlength(c) + track
    else: d.text((pad, pad), s, font=f, fill=255)
    a = np.asarray(im).astype(np.float32) / 255; k = max(3, sz // 16) | 1; o = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))); sh = cv2.GaussianBlur(np.roll(np.maximum(o, 0), (sz // 14, sz // 28), (0, 1)), (0, 0), sz / 11)
    al = np.maximum(o, sh * .85); rgb = np.float32(INK[::-1]) / 255 * (1 - a[..., None]) + np.float32(col[::-1]) / 255 * a[..., None]; return rgb * al[..., None], al, pad
def put(im, spr, x, y, q=1., an="l", k=1.):
    """Sub-pixel paste of a premultiplied sprite; x,y = its left/middle, top."""
    if q <= .004: return
    c, a, pad = spr; h, w = a.shape; w_ = (w - 2 * pad) * k; x0 = {"l": x, "m": x - w_ / 2, "r": x - w_}[an] - pad * k; y0 = y - pad * k; X0, Y0 = int(math.floor(x0)) - 1, int(math.floor(y0)) - 1; tw, th = int(w * k) + 4, int(h * k) + 4
    M = np.float32([[k, 0, x0 - X0], [0, k, y0 - Y0]]); fl = cv2.INTER_AREA if k < .9 else cv2.INTER_LINEAR; c = cv2.warpAffine(c, M, (tw, th), flags=fl); a = cv2.warpAffine(a, M, (tw, th), flags=fl); u0, v0, u1, v1 = max(0, X0), max(0, Y0), min(W, X0 + tw), min(H, Y0 + th)
    if u1 <= u0 or v1 <= v0: return
    s = np.s_[v0 - Y0:v1 - Y0, u0 - X0:u1 - X0]; r = im[v0:v1, u0:u1]; r *= 1 - a[s][..., None] * q; r += c[s] * q


@functools.lru_cache(None)
def paint(n):
    im = cv2.imread(f"{WK}/v/src/{ART[n]}.jpg"); k = H / im.shape[0]; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255; im = im + (im - cv2.GaussianBlur(im, (0, 0), 1.6)) * .55
    p = f"{OUT}/dep-{n}.npy"
    if not os.path.exists(p):
        import onnxruntime as ort
        a = cv2.cvtColor(cv2.resize(cv2.imread(f"{WK}/v/src/{ART[n]}.jpg"), (560, 700), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; a = (a - [.485, .456, .406]) / [.229, .224, .225]; s = ort.InferenceSession(WK + "/da.onnx", providers=["CPUExecutionProvider"]); d = np.squeeze(s.run(None, {s.get_inputs()[0].name: a.transpose(2, 0, 1)[None].astype(np.float32)})[0]); d = (d - d.min()) / (d.max() - d.min()); np.save(p, d.astype(np.float32))
    d = cv2.resize(np.load(p), (im.shape[1], im.shape[0])); d = cv2.GaussianBlur(cv2.dilate(d, np.ones((9, 9))), (0, 0), 3); return np.clip(im, 0, 1), d
G = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
NOTES = [(np.random.default_rng(i).random(9)) for i in range(7)]
def scene(n, t, L, l):
    im, d = paint(n); (cx0, cy0, z0), (cx1, cy1, z1), d0, d1, sl = SHOT[n]; u = cl((t - L + .15) / (l - L + .3)); e = 1 - (1 - u) ** (3.2 if n == "QUSAI" else 1.8); z = lerp(z0, z1, e); w = im.shape[1]; cx, cy = lerp(cx0, cx1, e) * w, lerp(cy0, cy1, e) * H; dl = lerp(d0, d1, e); s = sl * (e - .5); m_ = abs(sl) * .5 + 6; c = min(max(cx, W / 2 / z + m_), w - W / 2 / z - m_); cy = min(max(cy, H * .44 / z + 3), H - H * .56 / z - 3)
    mx, my = c + (G[0] - W / 2) / z, cy + (G[1] - H * .44) / z
    for _ in range(3): q = cv2.remap(d, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .45; k = 1 + dl * q; mx, my = c + (G[0] - W / 2) / z / k + s * q, cy + (G[1] - H * .44) / z / k
    o = cv2.remap(im, np.clip(mx, 1, w - 2), np.clip(my, 1, H - 2), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if n == "HASSAN":                                       # his own police lights come on, his own money leaves the car
        q = t / B % 2                                       # one slow swell a beat, red then blue
        for c0, col, x0 in ((.5, (.10, .04, 1.), 0), (1.5, (1., .25, .06), W)): v = max(0, 1 - abs(q - c0) / .5) ** 1.5; o += (np.exp(-((G[0] - x0) / 520) ** 2 - ((G[1] - 900) / 700) ** 2) * .16 * v)[..., None] * np.float32(col)
        for i, r in enumerate(NOTES):                       # his money leaves the car down the two sides, never over his face
            p = ((t - L) * (.40 + .2 * r[0]) + i / 7) % 1; dep = .6 + .9 * r[2]; x = (40 + 120 * r[3]) if i % 2 else (W - 40 - 120 * r[3]); y = H * .80 - p * H * .85; note(o, x + 40 * math.sin(t * 2 + i), y, 66 * dep, r[5] * 6.28 + t * (2 * r[6] - 1), .4 + .6 * abs(math.cos(t * (2.5 + 2 * r[7]) + r[8] * 6)), 1)
    return np.clip(o, 0, 1)
@functools.lru_cache(None)
def bill():
    im = Image.new("RGB", (240, 112), (196, 176, 118)); d = ImageDraw.Draw(im); d.rectangle((5, 5, 234, 106), outline=(92, 96, 52), width=4); d.ellipse((84, 20, 156, 92), fill=(120, 124, 66)); d.ellipse((92, 28, 148, 84), fill=(214, 226, 74)); d.arc((60, 24, 116, 88), -60, 60, fill=(240, 240, 220), width=4); d.arc((124, 24, 180, 88), 120, 240, fill=(240, 240, 220), width=4); [d.rectangle((x, 18, x + 30, 28), fill=(92, 96, 52)) for x in (20, 190)]; return np.asarray(im)[..., ::-1].astype(np.float32) / 255
def note(o, x, y, w, a, f, blur):
    b = bill(); k = w / 240 * 2; c, s = math.cos(a) * k, math.sin(a) * k; R = int(w * 1.4) + 6; x0, y0 = int(x) - R, int(y) - R; M = np.float32([[c, -s * f, R - c * 120 + s * f * 56], [s, c * f, R - s * 120 - c * f * 56]]); q = cv2.warpAffine(b, M, (2 * R, 2 * R)); al = cv2.warpAffine(np.ones(b.shape[:2], np.float32), M, (2 * R, 2 * R)); q *= .55 + .45 * f
    if blur: q, al = cv2.GaussianBlur(q, (0, 0), w / 26), cv2.GaussianBlur(al, (0, 0), w / 26)
    u0, v0, u1, v1 = max(0, x0), max(0, y0), min(W, x0 + 2 * R), min(H, y0 + 2 * R)
    if u1 > u0 and v1 > v0: S = np.s_[v0 - y0:v1 - y0, u0 - x0:u1 - x0]; o[v0:v1, u0:u1] = o[v0:v1, u0:u1] * (1 - al[S][..., None]) + q[S] * np.float32([.62, .78, 1.1])


def city(f):
    f = min(max(f, 0), N - 1); p = f"{SRC}/{f:04d}.png"
    if not os.path.exists(p): return None
    a = cv2.imread(p).astype(np.float32) / 255; h = a.shape[0]
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC); a += (a - cv2.GaussianBlur(a, (0, 0), 1.6)) * .55; return lens(a, f / FPS)
@functools.lru_cache(None)
def cloud(k):
    """Thin cloud, drawn once from layered noise: something real to fall through."""
    r = np.random.default_rng(40 + k); n = np.zeros((1024, 1024), np.float32)
    for o in range(7): q = 2 ** (o + 2); g = r.random((q, q)).astype(np.float32); g = np.pad(g, 1, mode="wrap"); z = cv2.resize(g, None, fx=1024 / q, fy=1024 / q, interpolation=cv2.INTER_CUBIC); e = 1024 // q; n += z[e:e + 1024, e:e + 1024] * .56 ** o
    n = (n - n.min()) / (n.max() - n.min()); return np.clip((n - .50) / .30, 0, 1) ** 1.3
def lens(a, t):
    """What a camera adds: air between it and the ground, thin cloud on the way down, light spilling off every lamp, a streak across the brightest."""
    (ex, ey, h), e, psi = X.eye(t); night = ss((t - X.NIGHT[0]) / (X.NIGHT[1] - X.NIGHT[0])); f = W / 2 / math.tan(math.radians(X.HFOV / 2)); a = np.clip(a, 0, 1)
    hz = .13 * (1 - math.exp(-h / 2600)) * (1 - .7 * night); a = a * (1 - hz) + np.float32([.80, .72, .74]) * hz          # aerial haze (BGR)
    for k, (z, s, al) in enumerate(((1500, 2600, .62), (900, 1700, .50))):
        d = h - z
        if d < 12: continue
        c, s_ = math.cos(-psi), math.sin(-psi); m = d / f * 1024 / s; o = np.float32([(ex + 26 * t) / s * 1024, -(ey + 9 * t) / s * 1024]); A = np.float32([[m * c, m * s_, o[0] - m * (c * W / 2 + s_ * H / 2)], [-m * s_, m * c, o[1] - m * (-s_ * W / 2 + c * H / 2)]]); q = cv2.warpAffine(cloud(k), A, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP); q *= al * ss((d - 12) / 260) * (1 - .55 * night)
        sh = cv2.warpAffine(cloud(k), np.float32([[m * c, m * s_, A[0, 2] + 60], [-m * s_, m * c, A[1, 2] - 60]]), (W // 1, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP) * al * .35 * ss((d - 12) / 260); a *= 1 - sh[..., None]; a = a * (1 - q[..., None]) + np.float32([.84, .88, .98]) * q[..., None]
    s = cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA); l = s.max(2, keepdims=True); b = s * np.clip((l - .80) / .20, 0, 1) ** 1.5; g = lambda v, *sg: cv2.GaussianBlur(v, (0, 0), *sg); k = lerp(.45, 1.0, night) * (1 - .55 * ss((h - 200) / 500)); bl = g(b, 2.2) * .55 + g(b, 9) * .75 + g(cv2.resize(b, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), 9).repeat(4, 0).repeat(4, 1)[:H // 2, :W // 2] * 1.1
    st = cv2.GaussianBlur(b, (0, 0), 46, sigmaY=.9) * np.float32([1.5, 1.05, .85]) * 1.5; bl = (bl + st) * k; a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(cv2.resize(bl, (W, H), interpolation=cv2.INTER_LINEAR), 0, .96))      # screened, so faces and lines survive it
    l = a.mean(2, keepdims=True); a = np.clip(l + (a - l) * 1.10, 0, 1); a = a + (a - .42) * .10 * (1 - night) + .02 * (1 - night); x = np.linspace(-1, 1, W)[None]; ca = 1.0016; M = lambda q: np.float32([[q, 0, W / 2 * (1 - q)], [0, q, H / 2 * (1 - q)]]); a[..., 2] = cv2.warpAffine(a[..., 2], M(ca), (W, H), borderMode=cv2.BORDER_REPLICATE); a[..., 0] = cv2.warpAffine(a[..., 0], M(2 - ca), (W, H), borderMode=cv2.BORDER_REPLICATE); return np.clip(a, 0, 1)
@functools.lru_cache(None)
def pin(n):
    R = 72; S = R * 2 + 24; c = np.zeros((S, S, 3), np.float32); a = np.zeros((S, S), np.float32); col = np.float32((GOLD if n in ("HASSAN", "BALL") else CREAM)[::-1]) / 255; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); r = np.hypot(xx - S / 2 + .5, yy - S / 2 + .5); m = lambda q: np.clip(q - r + .5, 0, 1)
    a = np.maximum(m(R + 4), np.exp(-np.maximum(0, r - R) / 5) * .55); c += np.float32(INK[::-1])[None, None] / 255 * a[..., None]; k = m(R)[..., None]; c = c * (1 - k) + col * k
    if n == "CLUB": k = m(R - 8)[..., None]; c = c * (1 - k) + np.float32(INK[::-1]) / 255 * k; g = Image.open(ROOT + "/brand/heist/up-logo-tight.png").convert("RGBA"); g.thumbnail((94, 94), Image.LANCZOS); g = np.asarray(g).astype(np.float32) / 255; y0, x0 = (S - g.shape[0]) // 2, (S - g.shape[1]) // 2; k = g[..., 3:]; c[y0:y0 + g.shape[0], x0:x0 + g.shape[1]] = c[y0:y0 + g.shape[0], x0:x0 + g.shape[1]] * (1 - k) + g[..., 2::-1] * k; return c, a, 12
    if n == "BALL":                                         # first place, before anybody says who: a gold padel ball
        k = m(R - 7)[..., None]; c = c * (1 - k) + np.float32([.03, .10, .16]) * k; k = m(R - 16)[..., None]; sh = np.clip(1.15 - np.hypot(xx - S * .42, yy - S * .38) / (R * 1.5), .35, 1)[..., None]; c = c * (1 - k) + np.float32([.16, .78, 1.]) * sh * k
        for q in (-1, 1): d = np.abs(np.hypot(xx - S / 2 - q * R * 1.02, yy - S / 2) - R * .72); k = (np.clip(4 - d, 0, 1) * m(R - 16))[..., None]; c = c * (1 - k) + np.float32([.9, .97, 1.]) * k
        return c, a, 12
    f, fx, fy, w = FACE[n]; im = cv2.imread(f"{WK}/v/src/{f}.jpg").astype(np.float32) / 255; q = w * im.shape[1]; x, y = fx * im.shape[1], fy * im.shape[0]; q = cv2.resize(im[int(max(0, y - q)):int(y + q), int(x - q):int(x + q)], (S - 24, S - 24), interpolation=cv2.INTER_AREA); full = np.zeros_like(c); full[12:-12, 12:-12] = q; k = m(R - 7)[..., None]; c = c * (1 - k) + full * k; return c, a, 12
T30 = X.ROUTE; h0 = X.hassan(T30); TURN = [x - X.DRIVE for x in X.LIT]; _g = lambda k: X.arrive(k, TURN[k])[:2]       # each route runs until its car turns up in the street
WAY = {n: ([h0] if n == "HASSAN" else []) + [tuple(p) for p in X.MAP["way"][n]][:-1] + [(52, -46)] for n in X.WHO}       # the real roads from each of them to the club
def along(P, u): P = np.float32(P); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = u * s[-1]; i = min(int(np.searchsorted(s, q, "right")), len(P) - 1); k = (q - s[i - 1]) / max(1e-6, s[i] - s[i - 1]); return [tuple(p) for p in P[:i]] + [tuple(P[i - 1] + (P[i] - P[i - 1]) * k)]
OFF = dict(ALMUNTASER=(150, -150), QUSAI=(-205, 20), AAMIR=(-40, 290), HASSAN=(215, 110), HAMED=(-110, -120))         # where the pins stand while the club is still small
def board(im, t):
    """What the map carries: the club, the players, first place as a gold ball until he is met, and at the end the way in."""
    h = X.cam(t)[2]; late = t > X.ROUTE; q = ss((h - 150) / 130) if not late else ss((t - ST[4][3] - .5) / .3)
    if q <= 0: return
    if late:
        c = np.zeros((H, W), np.float32)
        for k, n in enumerate(X.WHO):
            u0 = ss((t - T30) / .8); u1 = ss((t - T30 - .35) / (TURN[k] - T30 - .35))
            if u1 >= 1: continue
            whole, done = along(WAY[n], u0), along(WAY[n], u1); pts = [done[-1]] + whole[len(done) - 1:] if u0 > u1 else []
            if len(pts) > 1: cv2.polylines(c, [np.int32([[int(a * 16) for a in X.project(t, p)[:2]] for p in pts])], False, 1., 13, cv2.LINE_AA, 4)
        im += (cv2.GaussianBlur(c, (0, 0), 9) * .8 * q)[..., None] * np.float32(PINK[::-1]) / 255; im *= 1 - (c * q)[..., None]; im += (c * q)[..., None] * np.float32((255, 96, 150)[::-1]) / 255
    x, y, _ = X.project(t, X.CLUB); put(im, pin("CLUB"), x, y - 72, q * (1 - ss((t - X.LIT[0] + .9) / .4)), "m"); t < 6 and put(im, word("URBAN PLAYGROUND", 44, CREAM, 82, 800), x, y + 76, q, "m")
    far = ss((h - 110) / 260)
    for i, (n, P, L, l, _) in enumerate(ST):
        face = n if n != "HASSAN" or t > L else "BALL"; k = .86 if n != "HASSAN" else 1.0; f = q; dx, dy = OFF[n]
        if n == "HAMED": x, y, _ = X.project(t, (17.5, 31)); x += dx * far; y += dy * far - 70 * (1 - far); f *= 1 - ss((t - X.LIT[0]) / .3)
        elif late:
            j = X.WHO.index(n); u1 = ss((t - T30 - .35) / (TURN[j] - T30 - .35)); p = along(WAY[n], u1)[-1] if u1 < 1 else X.arrive(j, t)[:2]; x, y, _ = X.project(t, p); z = ss((u1 - .35) / .5); x += dx * far * z; y += (dy - 72) * far * z - 95 * (1 - far); f *= 1 - ss((t - X.LIT[j] - .10) / .3); k *= 1 + .22 * max(0, 1 - abs(t - X.LIT[j] - .02) / .14)
        else: x, y, _ = X.project(t, X.at(i, t))
        if n == "HASSAN" and ST[3][3] < t < L: k *= 1.12 + .10 * math.cos((t - L) / B * 2 * math.pi)
        put(im, pin(face), x, y - 72 * k, f, "m", k)
def shade(im, y0, y1, k): g = cl; v = np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1); v = (v * v * (3 - 2 * v) * k)[:, None, None]; im *= 1 - v; im += v * np.float32([.10, .03, .05])
PLACE = ["THE COURTS", "THE VAULT", "THE CAR PARK", "BELOW THE FORT", "SULTAN QABOOS ST."]; RANK = ["5TH", "4TH", "3RD", "2ND", "1ST"]
CLK = [(0, 278.), (ST[0][2], 281), (ST[1][2], 291), (ST[2][2], 301), (ST[3][2], 311), (ST[4][2], 322), (T30, 326), (X.LIT[0], 330), (99, 330)]     # minutes after noon; 5:30 is the first court's light
def clock(t): i = max(k for k, (a, _) in enumerate(CLK) if a <= t); (a, v), (b, w) = CLK[i], CLK[min(i + 1, len(CLK) - 1)]; m = int(v + (w - v) * cl((t - a) / max(1e-6, b - a)) + 1e-6); return f"{m // 60}:{m % 60:02d} PM"
def words(im, t):
    pop = lambda a, b, i=.16, o=.14: ss((t - a) / i) * (1 - ss((t - b) / o)); rise = lambda a: 34 * (1 - ss((t - a) / .28))
    q = pop(-9, 1.62)
    if q > 0: put(im, word("MISSION 08", 66, ORANGE, 100, 800, 6), W / 2, 300, q, "m"); put(im, word("NO WAY BACK", 172, CREAM, 72), W / 2, 372, q, "m")
    q = pop(ST[0][2] - X.DOWN + .05, X.LIT[0] + 1.0)
    if q > 0: put(im, word(clock(t), 58, CREAM, 96, 800), 70, 1492, q)                                             # one clock, one place, all the way to 5:30
    for i, (n, _, L, l, _) in enumerate(ST):
        put(im, word(PLACE[i], 58, ORANGE, 88, 800), 70 + 268, 1492, pop(L - X.DOWN + .05, l - .05)); a, b = L + .10, l - .12
        if a < t < b + .2: k = 236 if n != "ALMUNTASER" else 170; g = LEAD - PTS[n]; base = 1380; col = GOLD if n == "HASSAN" else ORANGE; put(im, word(n, k, CREAM, 70), 66, base - k * .98 + rise(a), pop(a, b)); put(im, word(f"{RANK[i]}  ·  {g} POINTS BEHIND" if g else f"1ST  ·  {LEAD - PTS['AAMIR']} POINTS AHEAD", 66, col, 88, 850), 70, base + 22 + rise(a + .12), pop(a + .12, b))
    a, b = ST[3][3] + .75, ST[4][2] - .1; put(im, word("EVERYONE IS CHASING", 104, CREAM, 74), W / 2, 268 + rise(a), pop(a, b), "m"); put(im, word("THIS CAR", 176, GOLD, 74), W / 2, 380 + rise(a + .5), pop(a + .5, b), "m")
    a, b = 33.6 * B, 38.7 * B; put(im, word("TWO NIGHTS LEFT.", 124, CREAM, 74), W / 2, 262 + rise(a), pop(a, b), "m"); a += 1.9 * B; put(im, word("DOUBLE POINTS TONIGHT.", 88, GOLD, 74), W / 2, 402 + rise(a), pop(a, b), "m")
@functools.lru_cache(None)
def logo(): g = Image.open(ROOT + "/brand/heist/heist-logo.png").convert("RGBA"); g = g.resize((500, round(500 * g.height / g.width)), Image.LANCZOS); g = np.asarray(g).astype(np.float32) / 255; g = cv2.copyMakeBorder(g, 30, 30, 30, 30, cv2.BORDER_CONSTANT, value=0); a = g[..., 3]; sh = cv2.GaussianBlur(a, (0, 0), 12) * .7; al = a + sh * (1 - a); return g[..., 2::-1] * a[..., None], al, 30
def card(im, t):
    c = X.CARD; q = ss((t - c + .5) / .8)
    if q <= 0: return
    v = np.clip((900 - np.arange(H)) / 420, 0, 1); im *= 1 - (.55 * q * v)[:, None, None]; r = lambda d: 30 * (1 - ss((t - c - d) / .35)); k = lambda d: ss((t - c - d) / .25)
    put(im, logo(), W / 2, 176 + r(0), k(0), "m"); put(im, word("TONIGHT 5:30 PM", 124, CREAM, 74), W / 2, 512 + r(.35), k(.35), "m"); put(im, word("DOUBLE POINTS", 72, GOLD, 82, 850), W / 2, 646 + r(.6), k(.6), "m")
    put(im, word("URBAN PLAYGROUND, AL HAIL NORTH", 52, CREAM, 82, 850), W / 2, 1546 + r(.9), k(.9), "m"); put(im, word("heist.urbanpadel.om", 46, CREAM, 88, 650), W / 2, 1616 + r(.9), k(.9), "m"); put(im, word("Map data: OpenStreetMap contributors, Microsoft", 24, (190, 180, 168), 100, 500), W / 2, 1684, k(1.2) * .8, "m")
def one(f):
    t = f / FPS; im = None
    for n, _, L, l, _ in ST:
        for T0, sg in ((L, 1), (l, -1)):
            u = (t - T0 - WHIP0) / (WHIP1 - WHIP0)
            if 0 <= u < 1:                                  # the whip: the two pictures are one above the other, and the head turns
                acc = np.zeros((H, W, 3), np.float32); c = city(f); p = scene(n, t, L, l); both = np.concatenate([p, c]); K = 12
                for j in range(K): e = cl(u + (j / K - .5) * .55 / ((WHIP1 - WHIP0) * FPS)); e = e * e * (3 - 2 * e); y = (1 - e if sg > 0 else e) * H; acc += cv2.warpAffine(both, np.float32([[1, 0, 0], [0, 1, -y]]), (W, H), flags=cv2.INTER_LINEAR)
                im = acc / K; e = u * u * (3 - 2 * u); sp = 6 * u * (1 - u) * H / ((WHIP1 - WHIP0) * FPS) * .5; k = int(sp) | 1
                if k > 3: im = cv2.blur(im, (1, k))
        if im is None and L + WHIP1 <= t < l + WHIP0: im = scene(n, t, L, l); im = im.copy()
    if im is None: im = city(f)
    if im is None: return f
    im = im.copy(); on = [ss((t - L - WHIP1 + .1) / .15) * (1 - ss((t - l - WHIP0) / .1)) for _, _, L, l, _ in ST]; m = max(on); m > 0 and shade(im, 960, 1480, .84 * m); hi = max(ss((t - ST[3][3] - .6) / .3) * (1 - ss((t - ST[4][2] + .3) / .3)), ss((t - 33 * B) / .4) * (1 - ss((t - 38.6 * B) / .3))); hi > 0 and im.__imul__(1 - (.42 * hi * np.clip((760 - np.arange(H)) / 320, 0, 1))[:, None, None])
    if m < .5: board(im, t)
    words(im, t); card(im, t); y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]; im *= (1 - .20 * np.clip(x * x * .7 + y * y * .8 - .35, 0, 1))[..., None]; r = np.random.default_rng(f); im += cv2.resize(r.normal(0, .016, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]; im *= 1 if t < .1 else 1 - ss((t - X.DUR + .4) / .4)
    cv2.imwrite(f"{OUT}/{f:04d}.jpg", (np.clip(im, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])


def sound(out):
    """Mixkit 695 at 96 bpm so its lift lands on Hassan; each place has its own air; the camera's rush leads every drop."""
    s = lambda n: f"{WK}/w/sfx/{n}.mp3"; I = [(f"{WK}/mus/695.mp3", "MUS")]; ev = []                      # file, time, gain, filter
    for i, (n, _, L, l, _) in enumerate(ST):
        ev += [(s("n1493" if n == "HASSAN" else "n1492"), L - X.DOWN - (2.0 if n == "HASSAN" else 1.02), .85, "highpass=f=250"), (s("n1466"), L - X.DOWN - .03, .50 if n != "HASSAN" else .8, "lowpass=f=1800"), (s("n1489"), L - .55, .45, "anull"), (s("n1489"), l - .55, .55, "anull")]
    b = lambda k: k * B; ev += [(s("n2093"), ST[0][2] + .35, .8, "aecho=.7:.5:90:.3"), (s("n2085"), ST[0][2] + 1.0, 2.2, "aecho=.7:.5:90:.3"), (s("n171"), ST[1][2] + .30, .5, "aecho=.8:.6:120|240:.4|.25"), (s("n188"), ST[2][2] + .2, .7, "atrim=0:1.7"), (s("n2093"), ST[3][2] + .4, .6, "aecho=.7:.5:90:.3"), (s("1641"), ST[4][2] - 1.0, .34, "atrim=0:4.2,lowpass=f=2800,afade=t=in:d=0.8,afade=t=out:st=3.0:d=1.2"), (s("n1569"), ST[4][2] - .75, .5, "anull"), (s("n1567"), 0, .20, "highpass=f=350,lowpass=f=5000,afade=t=out:st=20:d=3"), (s("1641"), 0, .10, "highpass=f=400,lowpass=f=1900,aecho=.7:.6:180|320:.4|.3,atrim=0:2.6,afade=t=out:st=1.4:d=1.2"), (s("1641"), ST[3][3] + .4, .10, "highpass=f=400,lowpass=f=1900,aecho=.7:.6:180|320:.4|.3,atrim=0:3.0,afade=t=in:d=0.8,afade=t=out:st=2:d=1")] + [(s("n1569"), x - 1.5, .22, "anull") for x in X.LIT] + [(s("1641"), X.LIT[3] - 1.2, .16, "lowpass=f=2400,atrim=0:3,afade=t=in:d=0.6,afade=t=out:st=1.6:d=1.4")] + [(s("n2093"), X.LIT[0] + .3 + 1.05 * j, .35, "aecho=.7:.5:90:.3") for j in range(4)]
    ev += [(s("n2585"), x, 1.1, "lowpass=f=3500") for x in X.LIT] + [(s("n1466"), x, .42, "lowpass=f=900") for x in X.LIT] + [(s("n462"), X.LIT[0], .16, "atrim=0:7,lowpass=f=3200,afade=t=in:d=1.5,afade=t=out:st=5:d=2"), (s("498"), X.CARD, .7, "anull")]
    a = ["-ss", f"{25.25 - ST[4][2] * 96 / 95:.3f}", "-i", I[0][0]]; g = [f"[0:a]atempo={96 / 95.0:.5f},atrim=0:{X.DUR},afade=t=in:d=0.25,afade=t=out:st={X.DUR - 2.2}:d=2.2,volume=1.25,volume='if(lt(t,{ST[4][2] - .02}),1.32,1)':eval=frame[m0]"]; m = ["[m0]"]
    for k, (p, t, v, f) in enumerate(ev): t0 = max(0, t); a += ["-i", p]; g.append(f"[{k + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,{f},volume={v},adelay={int(t0 * 1000)}:all=1[e{k}]"); m.append(f"[e{k}]")
    raw = out + ".raw.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", *a, "-filter_complex", ";".join(g) + ";" + "".join(m) + f"amix=inputs={len(m)}:normalize=0:duration=first,atrim=0:{X.DUR},apad=whole_dur={X.DUR}[o]", "-map", "[o]", "-ar", "48000", raw], check=True)
    r = subprocess.run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; lu = float(r.rsplit("I:", 1)[1].split("LUFS")[0]); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"volume={-15 - lu:.2f}dB,alimiter=limit=.80:level=false", "-ar", "48000", out], check=True); print("raw", lu)
if __name__ == "__main__":
    cv2.setNumThreads(1); os.makedirs(OUT, exist_ok=True); F(20); [paint(n) for n in ART]
    fr = [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else range(N)
    with Pool(4) as ex: miss = [f for f in ex.map(one, fr, chunksize=4) if f is not None]
    if miss: print("missing city frames", len(miss), miss[:5])
    if len(sys.argv) > 4: sys.exit()
    assert not miss; wav = SRC + ".wav"; sound(wav)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", OUT + "/%04d.jpg", "-i", wav, "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", str(X.DUR), DST], check=True); print(DST)
