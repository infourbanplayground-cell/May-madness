#!/usr/bin/env python3.13
"""THE LAST WEEK: the season's movie trailer (EP.08 + EP.09), 24 fps, 1080x1920.
The owner's own Heist paintings as sets: a depth map (Depth Anything V2) lets the
camera really move inside each one, with depth of field, haze behind the players,
police light that wraps the bodies, lens streaks and grain. Picture is 3:4 between
cinema bars. Cut to a licensed track (Mixkit "Epic Games", 103.5 BPM).
  python3.13 ops/heist-lastweek-film.py <work> [sheet | <t0> <t1>]
<work>: loot/ line/ (from the server), dep/ (depth), mus/76.mp3, sfx/, table.json"""
import sys, os, json, subprocess, functools
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
W = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, CW, CH, PW, PH, PY = 24, 1080, 1920, 1080, 1440, 232
BT = .57971; BAR = 4 * BT
A0 = 5 * BAR; B0 = A0; C0 = B0 + 8 * BAR; GAP = C0 + 4 * BAR; D0 = GAP + 2.1; DUR = D0 + 8.6
TB = json.load(open(f'{W}/table.json')); P = {r['name']: r for r in TB}
lead = TB[0]; assert lead['name'] == 'Hassan Salhi' and [r['name'] for r in TB[:4]] == ['Hassan Salhi', 'Aamir Al Saadi', 'Qusai', 'AlMuntaser'], 'the table moved: rewrite the script'
gap = lambda n: lead['pts'] - P[n]['pts']; NUM = {2: 'TWO', 3: 'THREE'}
def src(n):
    for d in ('loot', 'lineup'):
        if os.path.exists(f'{W}/{d}/{n}.jpg'): return f'{W}/{d}/{n}.jpg'
    for d in ('nights/ep02/movie', 'art'):
        if os.path.exists(f'{ROOT}/brand/heist/{d}/{n}.jpg'): return f'{ROOT}/brand/heist/{d}/{n}.jpg'
    raise SystemExit('no picture ' + n)
b = lambda k: B0 + k * BT
c = lambda k: C0 + k * BT
H, H1, H4 = 'ep07-p_mptqpbkf_p7qv5', 'ep01-p_mptqpbkf_p7qv5', 'ep04-p_mptqpbkf_p7qv5'
# start, picture, zoom from-to, centre x,y from-to (0..1), dolly from-to, slide from-to px, focus depth, police light, haze
S = [(0, 'shot-1-arrival', (1.10, 1.22), (.5, .5), (.52, .56), (0, .30), (-26, 26), .35, 0, .5),
     (2 * BAR, 'shot-4-lockers', (1.10, 1.26), (.5, .5), (.5, .47), (0, .34), (20, -14), .3, 0, .7),
     (3 * BAR, 'ep05-final', (1.12, 1.24), (.5, .52), (.5, .48), (0, .26), (-22, 22), .45, 0, .5),
     (4 * BAR, 'ep07-champions', (1.12, 1.2), (.5, .5), (.5, .5), (0, .22), (24, -24), .45, 1, .5),
     (b(0), H, (1.42, 1.28), (.52, .66), (.5, .58), (.30, 0), (-30, 24), .5, 1, .4),
     (b(4), H1, (1.2, 1.3), (.5, .42), (.48, .38), (0, .22), (24, -16), .6, 0, .5),
     (b(6), H4, (1.24, 1.38), (.5, .4), (.52, .34), (0, .22), (-24, 18), .6, .5, .5),
     (b(8), 'ep01-p_mqf8rb1i_seau4', (1.2, 1.34), (.5, .42), (.5, .32), (0, .26), (-26, 26), .6, 0, .5),
     (b(12), 'ep01-champions', (1.3, 1.55), (.55, .42), (.62, .26), (0, .24), (20, -20), .5, 0, .5),
     (b(16), 'ep02-p_mvpa1bm9_klp6c', (1.36, 1.2), (.5, .3), (.5, .42), (.28, 0), (28, -20), .6, 0, .4),
     (b(20), 'ep02-champions', (1.4, 1.62), (.66, .4), (.70, .30), (0, .22), (-22, 22), .5, 0, .5),
     (b(24), 'ep05-p_mptqpbkf_q9xn7', (1.16, 1.32), (.5, .5), (.48, .34), (0, .28), (-28, 24), .55, 0, .5),
     (b(28), 'ep05-champions', (1.25, 1.42), (.46, .45), (.38, .34), (0, .24), (22, -22), .55, .5, .5),
     (c(0), 'ep06-champions', (1.12, 1.34), (.5, .5), (.5, .46), (0, .40), (0, 0), .6, .6, .8),
     (c(2), 'ep06-p_mptqpbkf_k7vt8', (1.3, 1.42), (.5, .32), (.5, .3), (0, .2), (-26, 10), .6, .6, .5),
     (c(3), 'ep06-p_mptqpbkf_6mdvh', (1.3, 1.42), (.5, .3), (.5, .28), (0, .2), (26, -10), .6, .6, .5),
     (c(6), 'ep04-p_mta3yrxi_c1ag6', (1.24, 1.4), (.5, .4), (.5, .34), (0, .24), (-24, 20), .6, .8, .6),
     (c(7), 'ep03-champions', (1.2, 1.32), (.5, .4), (.5, .36), (0, .2), (20, -20), .6, 0, .4),
     (c(8), 'ep05-p_mptqpbkf_yduma', (1.3, 1.42), (.5, .4), (.5, .34), (0, .2), (-20, 20), .6, 0, .4),
     (c(9), 'ep02-p_mptqpbkf_elgnc', (1.3, 1.42), (.5, .34), (.5, .3), (0, .2), (20, -20), .6, 0, .4),
     (c(12), 'ep07-p_ms0efap4_rvkl7', (1.24, 1.4), (.55, .45), (.5, .36), (0, .24), (30, -20), .5, 1, .5),
     (c(13), 'ep04-champions', (1.2, 1.34), (.5, .4), (.5, .36), (0, .22), (-20, 20), .6, .8, .6),
     (c(14), 'ep07-final', (1.14, 1.36), (.5, .5), (.5, .42), (0, .34), (0, 0), .5, 1, .7),
     (D0, 'shot-6-ask', (1.12, 1.18), (.5, .5), (.5, .48), (0, .20), (-18, 18), .3, 0, .6),
     (D0 + 2.5, 'ep05-final', (1.5, 1.42), (.62, .3), (.6, .32), (.2, 0), (16, -16), .3, 0, .7),
     (D0 + 5.0, None, 0, 0, 0, 0, 0, 0, 0, 0)]
BLACK = [(c(4), c(6)), (c(10), c(12)), (GAP, D0)]
g = lambda n: f'{gap(n)} POINTS BEHIND'
won = lambda n: f'{NUM.get(len(P[n]["wins"]), len(P[n]["wins"]))} JOBS WON' if len(P[n]['wins']) > 1 else 'ONE JOB WON'
# start, end, text, size, y, colour, tracking, slam
CR, GD, DM = (246, 234, 211), (255, 194, 74), (190, 176, 168)
TX = [(1.0, 2 * BAR - .3, 'URBAN PLAYGROUND PRESENTS', 38, 1500, CR, .34, 0),
      (2 * BAR + .25, 3 * BAR - .1, 'SEVEN NIGHTS', 92, 1480, CR, .12, 0),
      (3 * BAR + .2, 4 * BAR - .1, 'SEVEN JOBS', 92, 1480, CR, .12, 0),
      (4 * BAR + .2, 5 * BAR - .1, 'NOBODY GOT CAUGHT', 92, 1480, CR, .08, 0),
      (b(0), b(7.8), 'HASSAN', 190, 1450, GD, .04, 1), (b(2), b(7.8), f'{won("Hassan Salhi")}  ·  FIRST PLACE', 46, 1590, CR, .14, 0),
      (b(8), b(15.8), 'AAMIR', 190, 1450, CR, .04, 1), (b(10), b(15.8), g('Aamir Al Saadi'), 52, 1590, GD, .16, 0),
      (b(16), b(23.8), 'QUSAI', 190, 1450, CR, .04, 1), (b(18), b(23.8), g('Qusai'), 52, 1590, GD, .16, 0),
      (b(24), b(31.8), 'ALMUNTASER', 190, 1450, CR, .02, 1), (b(26), b(31.8), g('AlMuntaser'), 52, 1590, GD, .16, 0),
      (c(4), c(6), 'TWO', 330, 800, CR, .02, 1), (c(4), c(6), 'NIGHTS', 250, 1100, CR, .02, 1), (c(10), c(12), 'DOUBLE', 250, 810, GD, .02, 1), (c(10), c(12), 'POINTS', 250, 1090, GD, .02, 1),
      (GAP + .45, D0 - .12, 'ONLY ONE GETS AWAY WITH IT', 54, 950, CR, .20, 0),
      (D0, D0 + 2.42, 'NO WAY BACK', 168, 1380, CR, .03, 1), (D0 + .35, D0 + 2.42, 'EP.08  ·  MON 28 DEC', 56, 1530, GD, .14, 0),
      (D0 + 2.5, D0 + 4.92, 'THE BIG SCORE', 168, 1380, CR, .03, 1), (D0 + 2.85, D0 + 4.92, 'EP.09  ·  WED 30 DEC', 56, 1530, GD, .14, 0),
      (D0 + 5.5, DUR, 'THE LAST WEEK', 104, 1190, GD, .10, 0), (D0 + 5.9, DUR, 'DOUBLE POINTS BOTH NIGHTS', 44, 1310, CR, .16, 0),
      (D0 + 6.3, DUR, 'HEIST.URBANPADEL.OM', 44, 1420, DM, .20, 0)]
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1)); out = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
@functools.lru_cache(5)
def load(n):
    im = cv2.imread(src(n)).astype(np.float32) / 255; d = cv2.imread(f'{W}/dep/{n}.png', -1).astype(np.float32) / 65535
    k = max(PW / im.shape[1], PH / im.shape[0]); sz = (round(im.shape[1] * k), round(im.shape[0] * k))
    im = cv2.resize(im, sz, interpolation=cv2.INTER_CUBIC); d = cv2.resize(d, sz); d = cv2.GaussianBlur(cv2.dilate(d, np.ones((5, 5))), (0, 0), 1.2)
    return im, d
@functools.lru_cache(1)
def noise():
    r = np.random.default_rng(3); z = np.zeros((1024, 1024), np.float32)
    for q, a in ((4, .5), (9, .3), (21, .2)):
        t = r.random((q, q)).astype(np.float32); t = np.tile(t, (3, 3)); z += a * cv2.resize(t, (3072, 3072), interpolation=cv2.INTER_CUBIC)[1024:2048, 1024:2048]
    return z
@functools.lru_cache(1)
def base(): return np.meshgrid(np.arange(PW, dtype=np.float32), np.arange(PH, dtype=np.float32))
def picture(t, i, t1):
    t0, n, z, c0, c1, dl, sl, foc, pol, haze = S[i]; u = (t - t0) / (t1 - t0); e = u if t1 - t0 < 1.4 else .5 * u + .5 * ease(u)
    L = lambda p: p[0] + (p[1] - p[0]) * e
    im, d = load(n); h, w = d.shape; hit = max(0, 1 - (t - t0) / .28) ** 2 if t0 >= B0 else 0
    s = L(z) * (1 + .05 * hit); k = L(dl); sx = L(sl) + 2.2 * np.sin(t * 2.3) + 1.2 * np.sin(t * 5.1); sy = 2.0 * np.sin(t * 1.9 + 1); cx = (c0[0] + (c1[0] - c0[0]) * e) * w; cy = (c0[1] + (c1[1] - c0[1]) * e) * h
    m = 1.0 / s; cx = min(max(cx, PW / 2 * m + 14), w - PW / 2 * m - 14); cy = min(max(cy, PH / 2 * m + 14), h - PH / 2 * m - 14)
    X, Y = base(); X = X - PW / 2; Y = Y - PH / 2; q = np.full((PH, PW), .4, np.float32)
    for _ in range(5):
        f = s * (1 + k * (q - .3)); mx = cx + (X - sx * (q - .3) * 2) / f; my = cy + (Y - sy * (q - .3) * 2) / f; mx = mx.astype(np.float32); my = my.astype(np.float32); q = cv2.remap(d, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    o = cv2.remap(im, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    globals()['MAP'] = (mx, my)                                     # where every pixel came from: a cut-out can follow it
    # lens: out of focus with distance from the subject
    hs = cv2.resize(o, (PW // 2, PH // 2), interpolation=cv2.INTER_AREA); b1 = cv2.resize(cv2.GaussianBlur(hs, (0, 0), 2.2), (PW, PH)); b2 = cv2.resize(cv2.GaussianBlur(hs, (0, 0), 6), (PW, PH))
    co = np.clip((np.maximum(foc - q, (q - foc) * .6) - .20) / .5, 0, 1); a1 = np.clip(co * 2.4, 0, 1)[..., None]; a2 = np.clip(co * 2.0 - .8, 0, 1)[..., None]; o = o * (1 - a1) + b1 * a1; o = o * (1 - a2) + b2 * a2
    # grade: calmer colour, deeper blacks
    l = o @ np.array([.114, .587, .299], np.float32); o = l[..., None] + (o - l[..., None]) * .80; o = np.clip(o, 0, 1); o = o * o * (3 - 2 * o) * .55 + o * .40
    # haze behind the players
    N = noise(); fx = (base()[0] * .55 + t * 38) % 1023; fy = (base()[1] * .55 + t * 9) % 1023; hz = cv2.remap(N, fx.astype(np.float32), fy.astype(np.float32), cv2.INTER_LINEAR) * np.clip(1 - q * 1.5, 0, 1) ** 1.3 * haze * .55; o = o * (1 - hz[..., None] * .7) + hz[..., None] * np.array([.36, .26, .50], np.float32) * .8
    if pol:                                             # police light wrapping the bodies
        g2 = cv2.GaussianBlur(cv2.resize(q, (PW // 4, PH // 4)), (0, 0), 3); nx = cv2.resize(cv2.Sobel(g2, cv2.CV_32F, 1, 0, ksize=5), (PW, PH)) * .35; near = np.clip((q - .12) * 3, 0, 1)
        ph = t * 2.1 % 1; R = pol * max(0, np.sin(ph * 2 * np.pi)) ** 1.5; Bl = pol * max(0, -np.sin(ph * 2 * np.pi)) ** 1.5
        for a, sg, col in ((R, 1, (.10, .06, 1.0)), (Bl, -1, (1.0, .30, .08))): o += (np.clip(nx * sg, 0, .9) * near * a)[..., None] * np.array(col, np.float32) * (.25 + o) * 1.5 + a * .035 * np.array(col, np.float32)
    lo = cv2.resize(o, (PW // 8, PH // 8), interpolation=cv2.INTER_AREA); br = np.clip(lo - .62, 0, 1) * 1.8; gl = cv2.GaussianBlur(br, (0, 0), 6) * .7; st = cv2.GaussianBlur(br, (0, 0), sigmaX=30, sigmaY=.8) * np.array([1.2, .8, .7], np.float32) * 1.3
    o += cv2.resize(gl + st, (PW, PH)); 
    if hit > 0: o = o * (1 + .7 * hit); r = int(9 * hit); o = np.stack([np.roll(o[..., 0], -r, 1), o[..., 1], np.roll(o[..., 2], r, 1)], 2); o[:, :r + 1] = o[:, r + 1:r + 2]; o[:, -r - 1:] = o[:, -r - 2:-r - 1]
    vx = X / (PW / 2); vy = Y / (PH / 2); return o * np.clip(1.10 - .34 * (vx ** 2 * .8 + vy ** 2 * .9), 0, 1)[..., None]
RG = np.random.default_rng(8).random((70, 5))
def dust(o, t):
    a = np.zeros((PH // 2, PW // 2, 3), np.float32)
    for x, y, v, z, h in RG:
        yy = (y - t * (.03 + .10 * v)) % 1 * PH / 2; xx = (x + .02 * np.sin(t * (.6 + h) + 9 * z)) % 1 * PW / 2; r = .8 + 4.5 * z ** 5; cv2.circle(a, (int(xx * 8), int(yy * 8)), int(r * 8), tuple(float(q) for q in np.array([.20, .55, 1.0]) * (.25 + .5 * h) / (1 + .5 * r)), -1, cv2.LINE_AA, 3)
    return o + cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.1), (PW, PH)) * .7
@functools.lru_cache(64)
def font(px, w, wd):
    f = ImageFont.truetype(f'{W}/archivo.ttf', px); f.set_variation_by_axes([{'w': w, 'd': wd}['w' if 'eight' in (a['name'].decode() if isinstance(a['name'], bytes) else a['name']) else 'd'] for a in f.get_variation_axes()]); return f
def words(im, t):
    A = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(A)
    for a, z, s, px, y, col, tr, slam in TX:
        if not a <= t < z: continue
        u = t - a; al = out(u / .10) if slam else out(u / .45); al *= min(1, (z - t) / .12) if z < DUR else 1
        big = px > 100; w, wd = (850, 100 if len(s) < 9 else 84) if big else (720 if px > 80 else 640, 112)
        tr = tr * (1 + .22 * out(u / 2.4)); sc = 1 + (.55 * (1 - out(u / .16)) if slam else 0) + .02 * u
        def wid(q): f = font(q, w, wd); return sum(f.getlength(ch) for ch in s) + tr * q * (len(s) - 1)
        base_ = px
        while wid(base_) * 1.04 > 948: base_ -= 2
        q = int(base_ * sc); f = font(q, w, wd); tot = wid(q); x = CW / 2 - tot / 2
        for ch in s:
            d.text((x + 2, y + 5), ch, font=f, fill=(0, 0, 0, int(200 * al)), anchor='lm'); d.text((x, y), ch, font=f, fill=(*col, int(255 * al)), anchor='lm'); x += f.getlength(ch) + tr * q
    gl = A.filter(ImageFilter.GaussianBlur(16)); im.paste(gl, (0, 0), gl.getchannel('A').point(lambda v: v // 3)); im.paste(A, (0, 0), A); return im
def frame(n):
    t = n / FPS; i = max(k for k, s in enumerate(S) if t >= s[0]); t1 = S[i + 1][0] if i + 1 < len(S) else DUR; t1 = min([t1] + [a for a, _ in BLACK if a > S[i][0]]) if i + 1 < len(S) else DUR
    full = np.zeros((CH, CW, 3), np.float32); dark = any(a <= t < z for a, z in BLACK) or S[i][1] is None
    if not dark:
        o = dust(picture(t, i, t1), t); o *= out(t / 1.4) if t < 1.4 else 1
        if i < 4: o *= min(1, (t1 - t) / .35 + .0) if i < 3 else 1; o *= min(1, (t - S[i][0]) / .35 + .02)
        k = np.ones(PH, np.float32); k[int(PH * .66):] = np.linspace(1, .30, PH - int(PH * .66)); full[PY:PY + PH] = o * (k[:, None, None] if any(a <= t < z for a, z, *_ in TX) else 1)
    full += np.random.default_rng(n).normal(0, .016, (CH // 2, CW // 2, 1)).repeat(2, 0).repeat(2, 1) * (.35 + full.mean(2, keepdims=True))
    im = Image.fromarray((np.clip(full, 0, 1)[..., ::-1] * 255).astype(np.uint8))
    if S[i][1] is None:
        L = Image.open(f'{ROOT}/brand/heist/heist-logo.png').convert('RGBA'); u = t - S[i][0]; q = .92 + .012 * u + .5 * (1 - out(u / .14)); L = L.resize((int(760 * q), int(760 * q * L.height / L.width)), Image.LANCZOS)
        G = Image.new('RGBA', im.size, (0, 0, 0, 0)); G.alpha_composite(L, ((CW - L.width) // 2, 790 - L.height // 2)); gl = G.filter(ImageFilter.GaussianBlur(40)); im.paste(gl, (0, 0), gl.getchannel('A').point(lambda v: int(v * (.35 + .5 * max(0, 1 - u / .5))))); im.paste(G, (0, 0), G)
    im = words(im, t)
    if t > DUR - .7: im = Image.blend(im, Image.new('RGB', im.size), min(1, (t - DUR + .7) / .6))
    im.save(f'{W}/f/{n:04d}.jpg', quality=95, subsampling=0)
def sound():
    SR = 48000; N = int(SR * (DUR + .2)); mix = np.zeros((N, 2), np.float32)
    def rd(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    def put(x, at, gn, fi=.0, fo=.0):
        x = x * gn; n = len(x)
        if fi: k = min(n, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
        if fo: k = min(n, int(fo * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]
        i = int(at * SR); 
        if i < 0: x = x[-i:]; i = 0
        j = min(N, i + len(x)); mix[i:j] += x[:j - i]
    M = rd(f'{W}/mus/76.mp3'); cut = lambda a, z: M[int(a * SR):int(z * SR)].copy()
    x = cut(20.62 - B0, 20.62 - B0 + GAP + .03); tt = np.arange(len(x)) / SR      # quiet, then the beat, then all of it
    put(x * np.interp(tt, [0, B0 - .05, B0, C0 - .05, C0, GAP], [.30, .55, .72, .82, 1.0, 1.0])[:, None].astype(np.float32), 0, 1, .8, .05); put(cut(92.50, 98.2), D0, 1.05, 0, .4)
    @functools.lru_cache(40)
    def fx(k): x = rd(f'{W}/sfx/{k}.mp3'); return x / (np.abs(x).max() + 1e-6)
    def env(x): e = np.abs(x).max(1); n = len(e) // 480; return e[:n * 480].reshape(n, 480).max(1)
    def hit(k, at, gn, ln=4): x = fx(k); e = env(x); a = int(np.argmax(e > .6 * e.max())); st = max(0, a * 480 - int(.25 * SR)); put(x[st:st + int(ln * SR)].copy(), at - (a * 480 - st) / SR, gn, .01, .4)      # its attack lands on the picture
    def rise(k, end, gn): x = fx(k); e = env(x); z = (len(e) - int(np.argmax(e[::-1] > .3 * e.max()))) * 480; put(x[:z].copy(), end - z / SR, gn, .05, .03)
    put(fx(1177)[:int(B0 * SR)].copy(), 0, .22, 1.5, 1); put(fx(1538).copy(), .6, .20, .3, .6); put(fx(1641).copy(), 4 * BAR - .6, .07, .6, 1.5); put(fx(2696)[:int(4 * SR)].copy(), 4 * BAR - 1, .16, .8, 1)
    for k in (2, 3, 4): hit(553, k * BAR, .30, 3)
    rise(790, B0 - .02, .42); hit(2908, B0, .55)
    for k in (8, 16, 24): hit(2919, b(k), .46, 3)
    for k in (4, 6, 12, 20, 28): hit(166, b(k), .22, 1)
    put(fx(2696)[int(6 * SR):int(16 * SR)].copy(), C0, .13, .4, .4); hit(2918, C0, .5, 3); hit(2919, c(4), .55, 3); hit(2919, c(10), .55, 3)
    for k in (2, 3, 6, 7, 8, 9, 12, 13, 14): hit(3115, c(k), .16, 1)
    rise(790, GAP, .5); hit(498, GAP + .02, .55, 2.6); rise(784, D0, .30)
    hit(2901, D0, .62, 5); hit(2919, D0 + 2.5, .5, 3); hit(2902, D0 + 5.0, .62, 6)
    mix[-int(.8 * SR):] *= np.linspace(1, 0, int(.8 * SR))[:, None]; mix[:] = np.tanh(mix * .9)
    import wave
    with wave.open(f'{W}/a.wav', 'w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype('<i2').tobytes())
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{W}/a.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    GAINdB = -15.0 - float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])                       # one gain: the build stays a build
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/a.wav', '-af', f'volume={GAINdB:.2f}dB,alimiter=limit=0.84:level=false', '-ar', '48000', f'{W}/a2.wav'], check=True)
def movie(dst): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{W}/f/%04d.jpg', '-i', f'{W}/a2.wav', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '9M', '-maxrate', '14M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(round(DUR, 3)), '-movflags', '+faststart', dst], check=True)
if __name__ == '__main__':
    os.makedirs(f'{W}/f', exist_ok=True)
    from fontTools.ttLib import TTFont
    f = TTFont(f'{ROOT}/brand/fonts/Archivo-latin.woff2'); f.flavor = None; f.save(f'{W}/archivo.ttf')
    if sys.argv[2:3] == ['mix']: sound(); movie(sys.argv[3]); sys.exit()
    if sys.argv[2:3] == ['sheet']:
        ts = [s[0] + min(.6 * ((S[k + 1][0] if k + 1 < len(S) else DUR) - s[0]), 2.6) for k, s in enumerate(S)] + [c(4.8), c(10.8), GAP + 1.4]; ns = [int(x * FPS) for x in sorted(ts)]
    else: a, z = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, DUR); ns = [n for n in range(int(a * FPS), int(z * FPS))]
    with Pool(4) as p: p.map(frame, ns, chunksize=1 if len(ns) < 50 else 12)
    if sys.argv[2:3] == ['sheet']:
        o = Image.new('RGB', (10 * 200, -(-len(ns) // 10) * 356))
        for k, n in enumerate(ns): o.paste(Image.open(f'{W}/f/{n:04d}.jpg').resize((200, 356), Image.LANCZOS), (k % 10 * 200, k // 10 * 356))
        o.save(f'{W}/sheet.jpg')
    print(len(ns), 'frames', round(DUR, 2), 's')
