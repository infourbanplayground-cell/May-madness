#!/usr/bin/env python3.13
"""THE LAST WEEK, the 20-second cut: harder and faster than heist-lastweek-film.py,
whose sets (paintings + depth maps), lens and track it reuses. 30 fps.
TEXT: every word is drawn ONCE as a sprite and then moved with sub-pixel transforms
and real motion blur. The 50 s cut re-set the type at a new whole-pixel size every
frame, which made it shiver and spread. A word leaves on the picture's cut, never before.
  python3.13 ops/heist-lastweek-20.py <work> [sheet | <t0> <t1> | mix out.mp4]"""
import sys, os, functools, importlib.util, subprocess, wave
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sp = importlib.util.spec_from_file_location('lw', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heist-lastweek-film.py'))
M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)          # refuses if the top four moved
W, ROOT, CW, CH, BT, out = M.W, M.ROOT, 1080, 1920, M.BT, M.out
FPS = 30; M.PH = PH = 1640; M.PY = PY = 140; M.B0 = 0; PW = 1080; F = f'{W}/f20'
k_ = lambda n: n * BT
GAP, D0, D1, D2, DUR = k_(24), k_(26), k_(28.5), k_(31), 20.0
H = 'p_mptqpbkf_p7qv5'
# start beat, picture, zoom, centre from, centre to, dolly, slide, focus, police, haze
R = [(0, 'shot-1-arrival', (1.35, 1.12), (.5, .5), (.5, .55), (.35, 0), (-30, 30), .35, .5, .5),
     (2, 'ep07-champions', (1.05, 1.16), (.5, .5), (.5, .45), (0, .24), (26, -26), .45, 1, .5),
     (3, 'shot-4-lockers', (1.15, 1.35), (.5, .5), (.5, .45), (0, .34), (-26, 26), .3, 0, .6),
     (4, f'ep07-{H}', (1.42, 1.20), (.52, .66), (.5, .58), (.30, 0), (-34, 26), .5, 1, .4),
     (6, f'ep01-{H}', (1.12, 1.26), (.5, .42), (.48, .38), (0, .22), (28, -18), .6, .3, .5),
     (7, f'ep04-{H}', (1.16, 1.32), (.5, .4), (.52, .34), (0, .22), (-28, 20), .6, .7, .5),
     (8, 'ep01-p_mqf8rb1i_seau4', (1.32, 1.14), (.5, .36), (.5, .42), (.28, 0), (-30, 26), .6, .3, .5),
     (10, 'ep01-champions', (1.25, 1.5), (.60, .36), (.64, .26), (0, .24), (24, -24), .5, 0, .5),
     (11, 'ep01-final', (1.5, 1.7), (.55, .36), (.58, .32), (0, .2), (-24, 24), .5, .5, .5),
     (12, 'ep02-p_mvpa1bm9_klp6c', (1.34, 1.14), (.5, .3), (.5, .42), (.28, 0), (30, -24), .6, .4, .4),
     (14, 'ep02-champions', (1.35, 1.6), (.70, .38), (.72, .30), (0, .22), (-24, 24), .5, 0, .5),
     (15, 'ep02-final', (1.4, 1.62), (.72, .34), (.82, .28), (0, .2), (24, -24), .5, .5, .4),
     (16, 'ep05-p_mptqpbkf_q9xn7', (1.30, 1.10), (.48, .36), (.5, .46), (.28, 0), (-30, 26), .55, .4, .5),
     (18, 'ep05-champions', (1.25, 1.45), (.40, .40), (.36, .33), (0, .24), (24, -24), .55, .4, .5),
     (19, 'ep05-final', (1.35, 1.6), (.62, .44), (.64, .40), (0, .2), (-24, 24), .5, .5, .5),
     (20, 'ep06-champions', (1.05, 1.22), (.5, .5), (.5, .46), (0, .5), (0, 0), .6, .7, .8),
     (20.5, 'ep04-champions', (1.12, 1.24), (.5, .4), (.5, .36), (0, .2), (-26, 26), .6, .8, .5),
     (21, 'ep03-champions', (1.12, 1.24), (.5, .4), (.5, .36), (0, .2), (26, -26), .6, .5, .4),
     (21.5, 'ep06-p_mptqpbkf_k7vt8', (1.2, 1.34), (.5, .34), (.5, .32), (0, .2), (-26, 26), .6, .6, .5),
     (22, 'ep05-p_mptqpbkf_yduma', (1.2, 1.34), (.5, .4), (.5, .34), (0, .2), (26, -26), .6, .5, .4),
     (22.5, 'ep04-p_mta3yrxi_c1ag6', (1.2, 1.34), (.5, .4), (.5, .34), (0, .2), (-26, 26), .6, .8, .5),
     (23, 'ep07-p_ms0efap4_rvkl7', (1.2, 1.34), (.55, .42), (.5, .36), (0, .2), (26, -26), .5, 1, .5),
     (23.5, 'ep07-final', (1.1, 1.4), (.5, .5), (.5, .40), (0, .4), (0, 0), .5, 1, .7),
     (26, 'shot-6-ask', (1.22, 1.08), (.5, .5), (.5, .48), (.24, 0), (-18, 18), .3, .5, .6),
     (28.5, 'ep05-final', (1.62, 1.42), (.62, .3), (.6, .32), (.24, 0), (16, -16), .3, .4, .7),
     (31, None, 0, 0, 0, 0, 0, 0, 0, 0)]
M.S = S = [(k_(r[0]), *r[1:]) for r in R]
CR, GD, DM = (246, 234, 211), (255, 194, 74), (190, 176, 168); g = lambda n: f'{M.gap(n)} POINTS BEHIND'
# beats in, out, text, max px, y, colour, tracking, how
TX = [(1, 4, 'TWO NIGHTS LEFT', 200, 1520, CR, .0, 'slam'),
      (4, 8, 'HASSAN', 250, 1440, GD, .0, 'slam'), (6, 8, 'FIRST PLACE', 96, 1610, CR, .03, 'rise'),
      (8, 12, 'AAMIR', 250, 1440, CR, .0, 'slam'), (10, 12, g('Aamir Al Saadi'), 96, 1610, GD, .02, 'rise'),
      (12, 16, 'QUSAI', 250, 1440, CR, .0, 'slam'), (14, 16, g('Qusai'), 96, 1610, GD, .02, 'rise'),
      (16, 20, 'ALMUNTASER', 250, 1440, CR, .0, 'slam'), (18, 20, g('AlMuntaser'), 96, 1610, GD, .02, 'rise'),
      (20, 22, 'DOUBLE', 300, 1500, GD, .0, 'slam'), (22, 24, 'POINTS', 300, 1500, GD, .0, 'slam'),
      (24.25, 26, 'ONLY ONE', 240, 760, CR, .0, 'slam'), (24.75, 26, 'GETS AWAY', 240, 960, CR, .0, 'slam'), (25.25, 26, 'WITH IT', 240, 1160, GD, .0, 'slam'),
      (26, 28.5, 'NO WAY BACK', 200, 1440, CR, .0, 'slam'), (26.5, 28.5, 'EP.08 · MON 28 DEC', 80, 1590, GD, .03, 'rise'),
      (28.5, 31, 'THE BIG SCORE', 200, 1440, CR, .0, 'slam'), (29, 31, 'EP.09 · WED 30 DEC', 80, 1590, GD, .03, 'rise'),
      (31.6, 99, 'THE LAST WEEK', 124, 1190, GD, .02, 'rise'), (32, 99, 'DOUBLE POINTS BOTH NIGHTS', 58, 1320, CR, .04, 'rise'), (32.4, 99, 'HEIST.URBANPADEL.OM', 50, 1420, DM, .08, 'rise')]
SS = 2
@functools.lru_cache(40)
def sprite(s, px, tr, big):
    """The word once, at 2x: ink mask, its letters' columns, its shadow."""
    w, wd = (900, 100 if len(s) < 9 else 80) if big else (760, 104)
    def lay(q):
        f = M.font(q * SS, w, wd); x, xs = 0., []
        for a, c in enumerate(s):
            xs.append(x); nx = s[a + 1] if a + 1 < len(s) else ''; x += (f.getlength(c + nx) - f.getlength(nx) if nx else f.getlength(c)) + (tr * q * SS if nx else 0)
        return f, xs, x
    while lay(px)[2] > 960 * SS: px -= 2
    f, xs, tot = lay(px); hh = int(px * SS * 1.1); ww = CW * SS; x0 = (ww - tot) / 2; A = []
    for c, x in zip(s, xs):
        im = Image.new('L', (ww, hh), 0); ImageDraw.Draw(im).text((x0 + x, hh / 2), c, font=f, fill=255, anchor='lm'); A.append(np.asarray(im, np.float32) / 255)
    box = [(int(max(0, x0 + x - 6)), int(min(ww, x0 + x + f.getlength(c) + 6))) for c, x in zip(s, xs)]
    return A, box, np.maximum.reduce(A), px
bk = lambda u, a, z: min(max((u - a) / (z - a), 0), 1)
def place(m, s, cx, cy, y):                                        # sprite -> screen, sub-pixel
    h, w = m.shape; k = s / SS; return cv2.warpAffine(m, np.float32([[k, 0, cx - k * (w - 1) / 2], [0, k, y + cy - k * (h - 1) / 2]]), (CW, CH), flags=cv2.INTER_AREA if k < .6 else cv2.INTER_LINEAR)
def words(full, t):
    for a, z, s, px, y, col, tr, how in TX:
        a, z = k_(a), min(k_(z), DUR)
        if not a - 1e-6 <= t < z - 1e-6: continue
        A, box, ink, q = sprite(s, px, tr, how == 'slam'); u = t - a; push = lambda v: 1 + .022 * max(v, 0)       # one slow, steady push
        if how == 'slam':
            sc = lambda v: push(v) + 1.5 * (1 - bk(v, 0, .20)) ** 3
            m = np.mean([place(ink, sc(u + d / FPS), CW / 2, 0, y) for d in (0, .14, .28, .42, .56)], 0) if u < .22 else place(ink, sc(u), CW / 2, 0, y)
            j = 11 * max(0, 1 - max(u - .10, 0) / .30) ** 2 if u > .08 else 0
            if j > .2: m = cv2.warpAffine(m, np.float32([[1, 0, j * np.sin(u * 95)], [0, 1, j * np.cos(u * 81)]]), (CW, CH))
            heat = max(0, 1 - max(u - .06, 0) / .26) ** 2
        else:
            hh = ink.shape[0]; c = np.zeros_like(ink); n = len(s)          # each letter climbs out of a slot, left to right
            for i, (L, (x0, x1)) in enumerate(zip(A, box)):
                p = 1 - (1 - bk(u, i * .16 / n, i * .16 / n + .24)) ** 4; dy = int(round((1 - p) * hh * .86))
                if dy < hh: c[dy:, x0:x1] = np.maximum(c[dy:, x0:x1], L[:hh - dy, x0:x1])
            cut = int(hh * .5 + q * SS * .40); c[cut:] = 0; m = place(c, push(u), CW / 2, 0, y); heat = .5 * max(0, 1 - u / .35) ** 2
        lo = cv2.resize(m, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA); sh = cv2.resize(cv2.GaussianBlur(lo, (0, 0), 7), (CW, CH)); sh = np.roll(sh, 8, 0)
        full *= (1 - np.clip(sh * 1.15, 0, .82))[..., None]
        C = np.array(col[::-1], np.float32) / 255; xx = np.arange(CW, dtype=np.float32); sw = np.exp(-((xx - (-200 + 2600 * (u - .16))) / 90) ** 2) * .55   # light runs across the letters once
        ink3 = C * (1 - np.clip(heat + sw, 0, 1)[:, None]) + np.clip(heat + sw, 0, 1)[:, None]
        m = np.clip(m, 0, 1)[..., None]; full = full * (1 - m) + ink3[None] * m
        if heat > .02 or sw.max() > .2: full += cv2.resize(cv2.GaussianBlur(lo, (0, 0), 9), (CW, CH))[..., None] * C * (.25 + .9 * heat)
        else: full += sh[..., None] * C * .13
    return full
RG = np.random.default_rng(20).random((110, 6))
def embers(o, t, amt):
    h, w = o.shape[0] // 2, o.shape[1] // 2; a = np.zeros((h, w, 3), np.float32)
    for x, y, v, z, q, r in RG[:int(80 * amt)]:
        vy = (.35 + 1.1 * v) * (1 + z); vx = .55 * np.sin(t * 1.7 + 40 * r) * (.3 + z) + .22 * (r - .3); X = lambda s: ((x + .32 * (.3 + z) * np.sin(s * 1.7 + 40 * r) + .22 * (r - .3) * s) % 1.1 - .05) * w; Y = (y - vy * t) % 1.1 * h - .05 * h; L = vy * h / FPS * .42; dx = vx * w / FPS * .42; c = np.array([.10, .42, 1.0]) * (.5 + 1.1 * q) * (.6 + .4 * np.sin(t * 23 + 40 * r))
        cv2.line(a, (int((X(t)) * 8), int(Y * 8)), (int((X(t) - dx) * 8), int((Y + L) * 8)), tuple(float(e) for e in c), 1 + int(2.6 * z ** 3), cv2.LINE_AA, 3)
    a = a + cv2.GaussianBlur(a, (0, 0), 5) * 1.6; return o + cv2.resize(a, (o.shape[1], o.shape[0])) * .8
def frame(n):
    t = n / FPS + 1e-4; i = max(k for k, s in enumerate(S) if t >= s[0]); t0 = S[i][0]; t1 = min([S[i + 1][0] if i + 1 < len(S) else DUR] + ([GAP] if t < GAP else [])); full = np.zeros((CH, CW, 3), np.float32); dark = GAP <= t < D0 or S[i][1] is None; u = t - t0; short = t1 - t0 < .5
    if not dark:
        v = u / (t1 - t0); v = .42 * (1 - (1 - min(v * 2.2, 1)) ** 3) + .58 * v                      # speed ramp: arrives fast, then hangs
        o = M.picture(t0 + v * (t1 - t0), i, t1)
        e = max(0, 1 - u / .17) ** 1.6 * (.6 if short else 1)                                        # snap zoom, blurred along the move
        if e > .02:
            acc = 0
            for q in range(7):
                k = 1 + e * (.05 + .20 * q / 6); acc = acc + cv2.warpAffine(o, np.float32([[k, 0, PW / 2 * (1 - k)], [0, k, PH * .42 * (1 - k)]]), (PW, PH), borderMode=cv2.BORDER_REFLECT)
            o = acc / 7
        big = t0 in (k_(4), k_(8), k_(12), k_(16), k_(20), D0, D1, 0); j = (20 if big else 9) * max(0, 1 - u / .45) ** 2
        k = 1.028; o = cv2.warpAffine(o, np.float32([[k, 0, PW / 2 * (1 - k) + j * np.sin(t * 71)], [0, k, PH / 2 * (1 - k) + j * np.cos(t * 59 + 1)]]), (PW, PH), borderMode=cv2.BORDER_REFLECT)
        o = np.clip((o - .32) * 1.16 + .30, 0, None) * .94       # harder contrast
        o = embers(o, t, .45 if t < k_(4) else .75 if t < k_(20) else 1)
        r = np.ones(PH, np.float32); f0 = int(PH * .60); r[f0:] = np.linspace(1, .22, PH - f0) ** 1.1; o = o * r[:, None, None]
        if t < .25: o = o * out(t / .25)
        if k_(3.5) < t < k_(4): o = o * (1 - .75 * bk(t, k_(3.5), k_(3.95)))                          # a held breath before the drop
        full[PY:PY + PH] = o
    if S[i][1] is None: full = embers(full, t, .5) * min(1, u / .3)
    full += np.random.default_rng(n).normal(0, .017, (CH // 2, CW // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32) * (.35 + full.mean(2, keepdims=True))
    if S[i][1] is None:
        L = Image.open(f'{ROOT}/brand/heist/heist-logo.png').convert('RGBA'); L = np.asarray(L, np.float32) / 255; L[..., :3] *= L[..., 3:]; k0 = 780 / L.shape[1]
        def lg(v): k = k0 * (1 + .015 * v + 1.3 * (1 - bk(v, 0, .2)) ** 3); return cv2.warpAffine(L, np.float32([[k, 0, CW / 2 - k * L.shape[1] / 2], [0, k, 770 - k * L.shape[0] / 2]]), (CW, CH), flags=cv2.INTER_AREA)
        P = np.mean([lg(u + d / FPS) for d in (0, .14, .28, .42, .56)], 0) if u < .22 else lg(u); hot = max(0, 1 - max(u - .05, 0) / .35) ** 2
        gl = cv2.resize(cv2.GaussianBlur(cv2.resize(P[..., :3], (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), (0, 0), 12), (CW, CH))[..., ::-1]; full = full * (1 - P[..., 3:]) + P[..., 2::-1] * (1 + .6 * hot) + gl * (.35 + 1.1 * hot)
    full = words(full, t)
    if t > DUR - .25: full = full * max(0, (DUR - t) / .25)
    cv2.imwrite(f'{F}/{n:04d}.jpg', (np.clip(full, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
def sound():
    SR = 48000; N = int(SR * DUR); mix = np.zeros((N, 2), np.float32)
    rd = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    def put(x, at, gn, fi=.004, fo=.01):
        x = x * gn; a, z = max(1, int(fi * SR)), max(1, int(fo * SR)); a = min(a, len(x)); z = min(z, len(x)); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-z:] *= np.linspace(1, 0, z)[:, None]
        i = int(at * SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(N, i + len(x)); mix[i:j] += x[:j - i]
    T = rd(f'{W}/mus/76.mp3'); bar = lambda k, n=1: T[int((20.62 + k * 4 * BT) * SR):int((20.62 + (k + n) * 4 * BT + .01) * SR)].copy()
    put(bar(-1), 0, .85); put(bar(0, 4), k_(4), 1.12); put(bar(7), k_(20), 1.15, .004, .03); put(T[int(92.50 * SR):int(98.2 * SR)].copy(), D0, 1.15, .002, .4)      # bar 4 of the phrase joins bar 8
    @functools.lru_cache(40)
    def fx(k): x = rd(f'{W}/sfx/{k}.mp3'); return x / (np.abs(x).max() + 1e-6)
    def env(x): e = np.abs(x).max(1); n = len(e) // 480; return e[:n * 480].reshape(n, 480).max(1)
    def hit(k, at, gn, ln=4): x = fx(k); e = env(x); a = int(np.argmax(e > .6 * e.max())); st = max(0, a * 480 - int(.12 * SR)); put(x[st:st + int(ln * SR)].copy(), at - (a * 480 - st) / SR, gn, .01, .3)
    def rise(k, end, gn): x = fx(k); e = env(x); z = (len(e) - int(np.argmax(e[::-1] > .3 * e.max()))) * 480; put(x[:z].copy(), end - z / SR, gn, .05, .03)
    hit(553, 0, .5, 2.5); hit(2919, k_(1), .5, 1.6); hit(3115, k_(2), .2, 1); hit(3115, k_(3), .2, 1); rise(790, k_(4) - .02, .5)
    hit(2908, k_(4), .62, 3)
    for k in (8, 12, 16): hit(2919, k_(k), .58, 2.2)
    for k in (6, 10, 14, 18): hit(166, k_(k), .32, 1)
    for k in (7, 11, 15, 19): hit(3115, k_(k), .18, 1)
    hit(2918, k_(20), .62, 2.4); hit(2919, k_(22), .5, 1.2)
    for k in np.arange(20.5, 24, .5): hit(3115, k_(k), .2, .5)
    put(fx(2696)[int(6 * SR):int((6 + 4 * BT) * SR)].copy(), k_(20), .16, .1, .02); rise(790, GAP, .5)
    q = mix[int((GAP + .03) * SR):int((D0 - .1) * SR)]; q *= np.concatenate([np.linspace(1, .0, 7200), np.zeros(max(0, len(q) - 7200))])[:len(q), None].astype(np.float32)      # the stop is a stop
    for k in (24.25, 24.75, 25.25): hit(498, k_(k), .42, .28)
    hit(2901, D0, .7, 1.5); hit(2919, D1, .62, 1.6); hit(2902, D2, .75, 3)
    mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]; mix[:] = np.tanh(mix * 1.05)
    with wave.open(f'{F}.wav', 'w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype('<i2').tobytes())
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{F}.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    G = -13.5 - float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{F}.wav', '-af', f'volume={G:.2f}dB,alimiter=limit=0.84:level=false', '-ar', '48000', f'{F}-2.wav'], check=True)
def movie(dst): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{F}/%04d.jpg', '-i', f'{F}-2.wav', '-c:v', 'libx264', '-preset', 'slow', '-b:v', '13M', '-maxrate', '20M', '-bufsize', '26M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', dst], check=True)
if __name__ == '__main__':
    os.makedirs(F, exist_ok=True); arg = sys.argv[2:]
    if arg[:1] == ['mix']: sound(); movie(arg[1]); sys.exit()
    if arg[:1] == ['sheet']: ns = sorted({int((s[0] + .55 * ((S[k + 1][0] if k + 1 < len(S) else DUR) - s[0])) * FPS) for k, s in enumerate(S)} | {int(k_(25.7) * FPS), 598})
    elif len(arg) > 1: ns = list(range(int(float(arg[0]) * FPS), int(float(arg[1]) * FPS)))
    else: ns = list(range(int(DUR * FPS)))
    with Pool(4) as p: p.map(frame, ns, chunksize=1 if len(ns) < 60 else 8)
    if arg:
        o = Image.new('RGB', (9 * 220, -(-len(ns) // 9) * 391))
        for k, n in enumerate(ns): o.paste(Image.open(f'{F}/{n:04d}.jpg').resize((220, 391), Image.LANCZOS), (k % 9 * 220, k // 9 * 391))
        o.save(f'{W}/sheet20.jpg')
    print(len(ns), 'frames')
