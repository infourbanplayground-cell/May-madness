# -*- coding: utf-8 -*-
"""The two-fuses film's finish: thousands of sparks thrown in the scene's own space (gravity, bounce, the wet floor's
reflection), each flame's name and live points, bloom, grade, the end card, the sound.
  python3.13 ops/heist-fuse3d-finish.py <frames dir> <out.mp4> [step] [WHEN=Tonight|...]"""
import glob, json, os, subprocess, sys
import cv2
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, N, SUB = 1080, 1920, 24, 336, 4; BOOM = 10.5; VY, VZ = 43.2, 3.5; WHEN = os.environ.get("WHEN", "Wed 23 Dec, 5:30 PM, Al Hail North")
CAMS = json.load(open(SP + "/fuse.json")); BIG = lambda s: ImageFont.truetype(SP + "/archc.ttf", s); TXT = lambda s: ImageFont.truetype(SP + "/archt.ttf", s)
COL = {"a": (255, 150, 40), "h": (255, 62, 118)}; WT = (255, 246, 232); NAME = {"a": "AAMIR", "h": "HASSAN"}
out = lambda v: 1 - (1 - max(0., min(1., v))) ** 3
_l = Image.open(HERE + "/brand/heist/heist-logo.png").convert("RGBA"); LOGO = _l.resize((400, round(_l.height * 400 / _l.width)), Image.LANCZOS)


def sim():
    """Every spark as (frame, start xyz, end xyz, heat, width, colour id): one pass, so any frame can be drawn alone."""
    r = np.random.default_rng(3); P = np.zeros((0, 10)); rows = [[] for _ in range(N)]; dt = 1 / FPS / SUB        # x y z vx vy vz life age width col
    for f in range(N):
        for s in range(SUB):
            t = (f + s / SUB) / FPS; g = min(N - 1, f + 1); new = []
            for ci, (w, t0) in enumerate((("a", .5), ("h", 1.0))):
                if not t0 <= t < BOOM: continue
                p0, p1 = np.array(CAMS[f][w]), np.array(CAMS[g][w]); p = p0 + (p1 - p0) * s / SUB; v = (p1 - p0) * FPS; k = 1 + 3.2 * np.exp(-(t - t0) * 6) + (1.2 if t > 10 else 0); n = r.poisson(9 * k); d = r.normal(0, 1, (n, 3)); sp = r.gamma(2, .55, n)[:, None] * (1 + .25 * k)
                q = np.zeros((n, 10)); q[:, :3] = p + r.normal(0, .012, (n, 3)); q[:, 3:6] = d / np.linalg.norm(d, axis=1, keepdims=True) * sp + v * r.uniform(.05, .55, (n, 1)) + (0, 0, .9); q[:, 6] = r.gamma(3, .13, n); q[:, 8] = r.uniform(.003, .008, n); q[:, 9] = ci; new.append(q)
            if f == int(BOOM * FPS) and s < 3 or BOOM < t < BOOM + .5 and r.random() < .6:                                  # the vault goes
                n = 1100 if f == int(BOOM * FPS) else 90; a = r.uniform(0, 6.28, n); d = r.normal(0, 1, (n, 3)); d[:, 1] = -np.abs(d[:, 1]) * 1.7 - .3; q = np.zeros((n, 10)); q[:, 0] = np.cos(a) * r.uniform(0, 1.8, n); q[:, 1] = VY - .1; q[:, 2] = VZ + np.sin(a) * r.uniform(0, 1.8, n); q[:, 3:6] = d / np.linalg.norm(d, axis=1, keepdims=True) * r.gamma(2.4, 2.6, n)[:, None]; q[:, 6] = r.gamma(3, .32, n); q[:, 8] = r.uniform(.005, .016, n); q[:, 9] = r.integers(0, 3, n); new.append(q)
            if t > BOOM + .3:                                                                                             # embers falling in the tunnel
                n = r.poisson(1.6); q = np.zeros((n, 10)); q[:, 0] = r.uniform(-1.6, 1.6, n); q[:, 1] = r.uniform(VY - 1, VY + 2.4, n); q[:, 2] = VZ + r.uniform(-1.4, 1.7, n); q[:, 3:6] = r.normal(0, .16, (n, 3)) + (0, 0, .35); q[:, 6] = r.uniform(.8, 2.4, n); q[:, 8] = r.uniform(.004, .010, n); q[:, 9] = 3; new.append(q)
            if new: P = np.vstack([P] + new)
            o = P[:, :3].copy(); P[:, 3:6] *= 1 - 1.5 * dt; P[:, 5] -= np.where(P[:, 9] == 3, .05, 6.5) * dt; P[:, :3] += P[:, 3:6] * dt; b = P[:, 2] < .012; P[b, 2] = .012; P[b, 5] *= -.38; P[b, 3:5] *= .7; P[:, 7] += dt
            u = P[:, 7] / P[:, 6]; rows[f].append(np.column_stack([o, P[:, :3], np.clip(1 - u, 0, 1), P[:, 8], P[:, 9]]).astype(np.float32)); P = P[u < 1]
    return [np.vstack(x) for x in rows]


def proj(c, p):
    q = (np.asarray(p, float).reshape(-1, 3) - c["eye"]) @ np.array(c["m"]).T; z = -q[:, 2]; F = c["lens"] / 24 * W; zz = np.maximum(z, .02); return np.column_stack([W / 2 + q[:, 0] / zz * F, H / 2 - q[:, 1] / zz * F, z, F / zz])


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = 1 - .30 * np.clip((xx / W - .5) ** 2 * 1.4 + (yy / H - .5) ** 2 * 1.4, 0, 1)[..., None]
PAL = np.array([(1, .42, .08), (1, .16, .30), (1, .62, .22), (1, .38, .10)], np.float32)


def sparks(c, S):
    """Additive, at half size (they are blurred by bloom anyway); mirrored under the floor at a quarter strength."""
    h2, w2 = H // 2, W // 2; im = np.zeros((h2, w2, 3), np.float32)
    for mir, amp in ((1, 1.), (-1, .20)):
        a, b = proj(c, S[:, :3] * (1, 1, mir)), proj(c, S[:, 3:6] * (1, 1, mir)); ok = (a[:, 2] > .25) & (b[:, 2] > .25) & (np.abs(b[:, 0] - W / 2) < W) & (np.abs(b[:, 1] - H / 2) < H) & ((S[:, 1] < VY) | (mir == 1))
        for i in np.nonzero(ok)[0]:
            heat = S[i, 6]; col = PAL[int(S[i, 8])] * (.25 + 1.5 * heat ** 1.4) + np.float32(.75) * max(0, heat - .55); wd = max(1, min(7, int(round(S[i, 7] * b[i, 3] * .75)))); layer = tuple(float(v) * amp for v in col); p, q = (int(a[i, 0] * 4), int(a[i, 1] * 4)), (int(b[i, 0] * 4), int(b[i, 1] * 4)); cv2.line(im, p, q, layer, wd, cv2.LINE_AA if False else cv2.LINE_8, 3)
    return cv2.resize(cv2.GaussianBlur(im, (0, 0), .7), (W, H), interpolation=cv2.INTER_LINEAR)


def fire(c, w, t, im):
    """The flame itself: soft hot tongues, bent back by its speed."""
    p = np.array(c[w]); i = min(N - 1, int(t * FPS)); v = (np.array(CAMS[min(N - 1, i + 1)][w]) - np.array(CAMS[max(0, i - 1)][w])) * FPS / 2; r = np.random.default_rng(i * 7 + (w == "h")); k = 1 + .8 * np.exp(-(t - (.5 if w == "a" else 1.0)) * 5) + (.7 if t > 10 else 0)
    for j in range(46):
        u = r.random() ** .8; q = p + (r.normal(0, .030) * (1 - u * .6) + .03 * np.sin(t * 19 + u * 6) * u, -v[1] * .055 * u + r.normal(0, .02), .34 * u * k); x, y, z, s = proj(c, q)[0]
        if z < .3 or z > 40: continue
        rad = max(2., (.085 * (1 - u) ** .7 + .012) * s * k ** .5); R = int(rad * 2.4) + 1; X0, Y0 = int(x), int(y)
        if R > 420 or X0 + R < 0 or X0 - R >= W or Y0 + R < 0 or Y0 - R >= H: continue
        xa, xb, ya, yb = max(0, X0 - R), min(W, X0 + R), max(0, Y0 - R), min(H, Y0 + R); g = np.exp(-((xx[ya:yb, xa:xb] - x) ** 2 + ((yy[ya:yb, xa:xb] - y) * .75) ** 2) / (rad * rad) * 1.6)[..., None]; base = np.array((1, .40, .07) if w == "a" else (1, .16, .26)); im[ya:yb, xa:xb] += g * (base * (1 - .5 * u) + (.35 * (1 - u) ** 3)) * .15


def words(t, c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def put(s, f, xy, col, a=1., an="mm"):
        if a <= 0: return
        sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).text((xy[0], xy[1] + 4), s, font=f, fill=(0, 0, 0, int(200 * a)), anchor=an); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9))); ov = Image.new("RGBA", (W, H)); ImageDraw.Draw(ov).text(xy, s, font=f, fill=tuple(col) + (int(255 * a),), anchor=an); im.alpha_composite(ov)
    if t < 2.0: put("Urban Playground presents", TXT(58), (W / 2, 1470), WT, out(t / .3) * out((2.0 - t) / .25))
    if 1.75 <= t < 8.45:                                                                       # name and live points, riding each flame
        a = out((t - 1.75) / .3) * out((8.45 - t) / .2); L = []
        for w in "ah": x, y, z, s = proj(c, np.array(c[w]) + (0, 0, .42))[0]; L.append([w, x, min(H - 330, max(620, y - 34)), int(round(min(78, max(50, 15 * (s / 100) ** .5 * 2.2))))])
        if abs(L[0][1] - L[1][1]) < 300 and abs(L[0][2] - L[1][2]) < 150: m = (L[0][1] + L[1][1]) / 2; g = 1 if L[0][1] <= L[1][1] else -1; L[0][1], L[1][1] = m - g * 150, m + g * 150
        for w, x, y, s in L: x = min(W - 150, max(150, x)); put(NAME[w], TXT(int(s * .62)), (x, y - s * .92), WT, a); put(str(int(c["p" + w] + .02)), BIG(int(s * 1.5)), (x, y), COL[w], a)
    if 8.5 <= t < 10.42: k = out((t - 8.5) / .16); put("TWO POINTS.", BIG(int(158 * (1.3 - .3 * k))), (W / 2, 330), WT, min(1, .3 + k) * out((10.42 - t) / .12))
    if t >= 11.5:
        k = out((t - 11.5) / .4); l = LOGO.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * k))); im.alpha_composite(l, ((W - l.width) // 2, 200)); put(WHEN, TXT(56), (W / 2, 1205), WT, out((t - 11.9) / .4))
    return im


def one(a):
    fn, dst, f, S = a; t = f / FPS; c = CAMS[f]; x = np.asarray(Image.open(fn).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 60, 2))).astype(np.float32) / 255; add = sparks(c, S)
    for w, t0 in (("a", .5), ("h", 1.0)):
        if t0 <= t < BOOM and c[w][1] > c["eye"][1]: fire(c, w, t, add)
    x = x + add; dt = t - BOOM
    if dt >= 0: x += np.array((1, .55, .22), np.float32) * (.75 * np.exp(-dt * 9)); px, py = proj(c, (0, VY, VZ))[0][:2]; x += np.array((1, .30, .08), np.float32) * (np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / 520 ** 2) * .55 * np.exp(-dt * 2.4))[..., None]
    s = cv2.resize(np.maximum(0, x - .62), (W // 6, H // 6), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(s, (0, 0), 4) * .30 + cv2.GaussianBlur(s, (0, 0), 16) * .30; x = x + cv2.resize(b, (W, H)); x = x / (1 + np.maximum(0, x - .8) * .55); l = x.mean(2, keepdims=True); x = l + (x - l) * 1.06; x = np.clip(x, 0, 1); x = (x * .65 + x * x * (3 - 2 * x) * .35) * VIG
    if t < .4: x *= out(t / .4)
    if 8.5 <= t < 10.42: x[:640] *= (1 - .55 * np.linspace(1, 0, 640) ** .8)[:, None, None].astype(np.float32)
    im = Image.alpha_composite(Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).convert("RGBA"), words(t, c)); y = np.asarray(im.convert("RGB")).astype(np.float32); g = cv2.resize(np.random.default_rng(f).normal(0, 2.6, (H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); Image.fromarray(np.clip(y + g[..., None], 0, 255).astype(np.uint8)).save(dst, quality=95, subsampling=0)


if __name__ == "__main__":
    cv2.setNumThreads(1); src, dst = sys.argv[1:3]; st = int(sys.argv[3]) if len(sys.argv) > 3 else 1; only = [int(v) for v in os.environ.get("ONLY", "").split(",") if v]; S = sim(); tmp = src.rstrip("/") + "-fin"; os.makedirs(tmp, exist_ok=True); want = only or list(range(0, N, st)); miss = [f for f in want if not os.path.exists(f"{src}/{f:04d}.png")]; assert not miss, f"missing frames {miss[:9]}"
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, [(f"{src}/{f:04d}.png", f"{tmp}/{f if only else i:04d}.jpg", f, S[f]) for i, f in enumerate(want)], chunksize=2))
    if only: sys.exit()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS / st), "-i", tmp + "/%04d.jpg", "-i", SP + "/fuse.wav", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", dst], check=True); print(dst, os.path.getsize(dst) // 1024, "KB")
