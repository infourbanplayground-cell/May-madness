#!/usr/bin/env python3.13
"""THE LAST WEEK, the 20-second cut, reusing heist-lastweek-film.py's sets (paintings +
depth maps), lens and track. 30 fps. The first version (shake, snap zooms, 23 cuts) was "too
jumpy, not cohesive" (owner, 24 Dec), so this one is ONE CAMERA MOVE: always forward, one shot
a player, and every change of shot is the camera rushing THROUGH the picture into the next.
One text style, one size, one place. The energy comes from the track and the rush on the beat.
TEXT: every word is drawn ONCE as a sprite and moved with sub-pixel transforms.
  python3.13 ops/heist-lastweek-20.py <work> [sheet | <t0> <t1> | mix out.mp4]"""
import sys, os, functools, importlib.util, subprocess, wave
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sp = importlib.util.spec_from_file_location('lw', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heist-lastweek-film.py'))
M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)          # refuses if the top four moved
W, ROOT, CW, CH, BT, out = M.W, M.ROOT, 1080, 1920, M.BT, M.out
FPS = 30; M.PH = PH = 1640; M.PY = PY = 140; M.B0 = 1e9; PW = 1080; F = f'{W}/f20'
k_ = lambda n: n * BT
D0, D1, D2, DUR = k_(26), k_(28.5), k_(31), 20.0; TD = .24                    # the rush: this long either side of the beat
H = 'p_mptqpbkf_p7qv5'
# start beat, picture, zoom, centre from, centre to, dolly, slide, focus, police, haze
R = [(0, 'shot-1-arrival', (1.16, 1.34), (.5, .5), (.5, .55), (0, .30), (-14, 14), .35, .25, .5),
     (4, f'ep07-{H}', (1.18, 1.40), (.52, .60), (.5, .62), (0, .26), (-14, 14), .5, .35, .5),
     (8, 'ep01-p_mqf8rb1i_seau4', (1.16, 1.38), (.5, .44), (.5, .36), (0, .26), (-14, 14), .6, .35, .5),
     (12, 'ep02-p_mvpa1bm9_klp6c', (1.16, 1.38), (.5, .42), (.5, .32), (0, .26), (-14, 14), .6, .35, .5),
     (16, 'ep05-p_mptqpbkf_q9xn7', (1.16, 1.38), (.5, .46), (.48, .38), (0, .26), (-14, 14), .55, .35, .5),
     (20, 'ep07-final', (1.12, 1.34), (.5, .5), (.5, .42), (0, .36), (-10, 10), .5, .6, .6),
     (26, 'shot-6-ask', (1.14, 1.28), (.5, .5), (.5, .48), (0, .24), (-14, 14), .3, .25, .5),
     (28.5, 'ep05-final', (1.18, 1.34), (.5, .42), (.5, .40), (0, .24), (-14, 14), .3, .25, .6),
     (31, None, 0, 0, 0, 0, 0, 0, 0, 0)]
M.S = S = [(k_(r[0]), *r[1:]) for r in R]
CR, GD, DM = (246, 234, 211), (255, 194, 74), (190, 176, 168); g = lambda n: f'{M.gap(n)} POINTS BEHIND'
# beats in, out, text, max px, y, colour, tracking, how
TX = [(.8, 4, 'TWO NIGHTS LEFT', 158, 1450, CR, .0, 'main'),
      (4, 8, 'HASSAN', 190, 1450, GD, .0, 'main'), (5, 8, 'FIRST PLACE', 80, 1590, CR, .03, 'sub'),
      (8, 12, 'AAMIR', 190, 1450, CR, .0, 'main'), (9, 12, g('Aamir Al Saadi'), 80, 1590, GD, .03, 'sub'),
      (12, 16, 'QUSAI', 190, 1450, CR, .0, 'main'), (13, 16, g('Qusai'), 80, 1590, GD, .03, 'sub'),
      (16, 20, 'ALMUNTASER', 190, 1450, CR, .0, 'main'), (17, 20, g('AlMuntaser'), 80, 1590, GD, .03, 'sub'),
      (20, 23, 'DOUBLE POINTS', 190, 1450, GD, .0, 'main'),
      (23, 26, 'ONLY ONE', 190, 1450, CR, .0, 'main'), (23.6, 26, 'GETS AWAY WITH IT', 80, 1590, CR, .03, 'sub'),
      (26, 28.5, 'NO WAY BACK', 190, 1450, CR, .0, 'main'), (26.6, 28.5, 'EP.08 · MON 28 DEC', 80, 1590, GD, .03, 'sub'),
      (28.5, 31, 'THE BIG SCORE', 190, 1450, CR, .0, 'main'), (29.1, 31, 'EP.09 · WED 30 DEC', 80, 1590, GD, .03, 'sub'),
      (31.7, 99, 'THE LAST WEEK', 124, 1190, GD, .02, 'sub'), (32.1, 99, 'DOUBLE POINTS BOTH NIGHTS', 58, 1320, CR, .04, 'sub'), (32.5, 99, 'HEIST.URBANPADEL.OM', 50, 1420, DM, .08, 'sub')]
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
        A, box, ink, q = sprite(s, px, tr, how == 'main'); u = t - a; push = lambda v: 1 + .022 * max(v, 0)       # one slow, steady push
        sm = lambda v: v * v * (3 - 2 * v); al = sm(bk(u, .05, .38)) if how == 'main' else 1; ex = sm(bk(t, z - .20, z)) if z < DUR else 0       # leaves with the rush, not before it
        if how == 'main':
            sc = lambda v: push(v) * (1 + .16 * (1 - bk(v, .05, .62)) ** 4) * (1 + .20 * ex)
            m = np.mean([place(ink, sc(u + d / FPS), CW / 2, 0, y) for d in (0, .17, .34, .5)], 0) if u < .3 or ex else place(ink, sc(u), CW / 2, 0, y)
            m = m * al * (1 - ex); heat = 0
        else:
            hh = ink.shape[0]; c = np.zeros_like(ink); n = len(s)          # each letter climbs out of a slot, left to right
            for i, (L, (x0, x1)) in enumerate(zip(A, box)):
                p = 1 - (1 - bk(u, i * .22 / n, i * .22 / n + .42)) ** 4; dy = int(round((1 - p) * hh * .86))
                if dy < hh: c[dy:, x0:x1] = np.maximum(c[dy:, x0:x1], L[:hh - dy, x0:x1])
            cut = int(hh * .5 + q * SS * .40); c[cut:] = 0; m = place(c, push(u) * (1 + .20 * ex), CW / 2, 0, y) * (1 - ex); heat = 0
        lo = cv2.resize(m, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA); sh = cv2.resize(cv2.GaussianBlur(lo, (0, 0), 7), (CW, CH)); sh = np.roll(sh, 8, 0)
        full *= (1 - np.clip(sh * 1.15, 0, .82))[..., None]
        C = np.array(col[::-1], np.float32) / 255; xx = np.arange(CW, dtype=np.float32); sw = np.exp(-((xx - (-200 + 1500 * (u - .35))) / 90) ** 2) * .35   # light runs across the letters once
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
def shot(i, t):
    t0 = S[i][0]; t1 = S[i + 1][0]; z = S[i]; a = 1 - bk(t, t0 - TD, t0 + TD) if i else 0; b = bk(t, t1 - TD, t1 + TD)      # arriving, leaving
    v = .9 * a ** 2 + .9 * b ** 2; M.S[i] = (z[0], z[1], tuple(q * (1 - .13 * a ** 3) for q in z[2]), *z[3:]); o = M.picture(t, i, t1); M.S[i] = z
    if b > 0 or v > .02:                                                      # the rush, blurred along the way it travels
        k0 = 1 + .34 * b ** 3; w = .30 * v; acc = 0; Q = 13
        for q in range(Q): k = k0 * (1 + w * q / (Q - 1)); acc = acc + cv2.warpAffine(o, np.float32([[k, 0, PW / 2 * (1 - k)], [0, k, PH * .42 * (1 - k)]]), (PW, PH), borderMode=cv2.BORDER_REFLECT)
        o = acc / Q
    return o
def frame(n):
    t = n / FPS + 1e-4; i = max(k for k, s in enumerate(S) if t >= s[0]); full = np.zeros((CH, CW, 3), np.float32); u = t - S[i][0]; sm = lambda v: v * v * (3 - 2 * v)
    near = [k for k in range(1, len(S)) if abs(t - S[k][0]) < TD]
    if near:
        k = near[0]; f = sm(bk(t, S[k][0] - TD * .22, S[k][0] + TD * .22)); o = shot(k - 1, t) * (1 - f); o = (o + (shot(k, t) * f if S[k][1] else 0)) * (1 - .72 * max(0, 1 - abs(t - S[k][0]) / (TD * .8)) ** 1.3)      # a blink, so two faces never sit on each other
    else: o = shot(i, t) if S[i][1] else None
    if o is not None:
        o = np.clip((o - .32) * 1.12 + .30, 0, None) * .94; o = embers(o, t, .5); r = np.ones(PH, np.float32); f0 = int(PH * .56); r[f0:] = np.linspace(1, .20, PH - f0) ** 1.1; o = o * r[:, None, None]
        d = sm(bk(t, k_(22.8), k_(23.6))) * (1 - bk(t, D0 - .15, D0 + .1)); o = o * (1 - .55 * d) * sm(bk(t, 0, .7))          # the room goes dark for the last line
        full[PY:PY + PH] = o
    elif S[i][1] is None: full = embers(full, t, .5) * min(1, u / .5)
    full += np.random.default_rng(n).normal(0, .017, (CH // 2, CW // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32) * (.35 + full.mean(2, keepdims=True))
    if S[i][1] is None:
        L = Image.open(f'{ROOT}/brand/heist/heist-logo.png').convert('RGBA'); L = np.asarray(L, np.float32) / 255; L[..., :3] *= L[..., 3:]; k0 = 780 / L.shape[1]
        def lg(v): k = k0 * (1 + .012 * v + .10 * (1 - bk(v, 0, .8)) ** 4); return cv2.warpAffine(L, np.float32([[k, 0, CW / 2 - k * L.shape[1] / 2], [0, k, 770 - k * L.shape[0] / 2]]), (CW, CH), flags=cv2.INTER_AREA)
        P = lg(u) * sm(bk(u, .08, .55)); hot = .5 * (1 - bk(u, .2, 1.1)) ** 2
        gl = cv2.resize(cv2.GaussianBlur(cv2.resize(P[..., :3], (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), (0, 0), 12), (CW, CH))[..., ::-1]; full = full * (1 - P[..., 3:]) + P[..., 2::-1] * (1 + .6 * hot) + gl * (.35 + 1.1 * hot)
    full = words(full, t)
    if t > DUR - .4: full = full * max(0, (DUR - t) / .4)
    cv2.imwrite(f'{F}/{n:04d}.jpg', (np.clip(full, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
def sound():
    SR = 48000; N = int(SR * DUR); mix = np.zeros((N, 2), np.float32)
    rd = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    def put(x, at, gn, fi=.004, fo=.01):
        x = x * gn; a, z = max(1, int(fi * SR)), max(1, int(fo * SR)); a = min(a, len(x)); z = min(z, len(x)); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-z:] *= np.linspace(1, 0, z)[:, None]
        i = int(at * SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(N, i + len(x)); mix[i:j] += x[:j - i]
    T = rd(f'{W}/mus/76.mp3'); x = T[int((20.62 - 4 * BT) * SR):int((20.62 + 22 * BT + .02) * SR)].copy(); tt = np.arange(len(x)) / SR / BT      # one unbroken piece of the track, then its own ending
    put(x * np.interp(tt, [0, 3.9, 4, 16, 20, 22.6, 23.4, 26], [.75, .95, 1.0, 1.08, 1.15, 1.15, .50, .62])[:, None].astype(np.float32), 0, 1, .5, .02); put(T[int(92.50 * SR):int(98.2 * SR)].copy(), D0, 1.15, .002, .4)
    @functools.lru_cache(40)
    def fx(k): x = rd(f'{W}/sfx/{k}.mp3'); return x / (np.abs(x).max() + 1e-6)
    def env(x): e = np.abs(x).max(1); n = len(e) // 480; return e[:n * 480].reshape(n, 480).max(1)
    def hit(k, at, gn, ln=4): x = fx(k); e = env(x); a = int(np.argmax(e > .6 * e.max())); st = max(0, a * 480 - int(.12 * SR)); put(x[st:st + int(ln * SR)].copy(), at - (a * 480 - st) / SR, gn, .01, .3)
    def rise(k, end, gn): x = fx(k); e = env(x); z = (len(e) - int(np.argmax(e[::-1] > .3 * e.max()))) * 480; put(x[:z].copy(), end - z / SR, gn, .05, .03)
    rise(790, k_(4) - .02, .32); hit(2908, k_(4), .45, 3)
    for k in (8, 12, 16): hit(2919, k_(k), .36, 2.2)
    for k in (4, 8, 12, 16, 20, 28.5): hit(166, k_(k) - .06, .20, 1)
    hit(2918, k_(20), .48, 2.6); rise(790, D0, .34); hit(2901, D0, .55, 2); hit(2919, D1, .42, 1.8); hit(2902, D2, .5, 3)
    mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]; mix[:] = np.tanh(mix * 1.05)
    with wave.open(f'{F}.wav', 'w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype('<i2').tobytes())
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{F}.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    G = -14.5 - float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{F}.wav', '-af', f'volume={G:.2f}dB,alimiter=limit=0.84:level=false', '-ar', '48000', f'{F}-2.wav'], check=True)
def movie(dst): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{F}/%04d.jpg', '-i', f'{F}-2.wav', '-c:v', 'libx264', '-preset', 'slow', '-b:v', '13M', '-maxrate', '20M', '-bufsize', '26M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', dst], check=True)
if __name__ == '__main__':
    os.makedirs(F, exist_ok=True); arg = sys.argv[2:]
    if arg[:1] == ['mix']: sound(); movie(arg[1]); sys.exit()
    if arg[:1] == ['sheet']: ns = list(range(6, 600, 22))
    elif arg[:1] == ['cuts']: ns = [n for n in range(int(DUR * FPS)) if any(abs(n / FPS - q[0]) < TD + .04 for q in S[1:])]
    elif len(arg) > 1: ns = list(range(int(float(arg[0]) * FPS), int(float(arg[1]) * FPS)))
    else: ns = list(range(int(DUR * FPS)))
    with Pool(4) as p: p.map(frame, ns, chunksize=1 if len(ns) < 60 else 8)
    if arg:
        o = Image.new('RGB', (9 * 220, -(-len(ns) // 9) * 391))
        for k, n in enumerate(ns): o.paste(Image.open(f'{F}/{n:04d}.jpg').resize((220, 391), Image.LANCZOS), (k % 9 * 220, k // 9 * 391))
        o.save(f'{W}/sheet20.jpg')
    print(len(ns), 'frames')
