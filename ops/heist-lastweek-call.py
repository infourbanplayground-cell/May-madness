#!/usr/bin/env python3.13
"""THE LAST WEEK · THE CALL (30 s), second version. The film is one phone call: a phone rings,
Hassan picks up, a caller in a dark office asks about everybody still in it, and after the logo
the phone rings once more. 24 Dec: the owner sent six matching pictures (c1..c6, 9:16) and two
real voice tracks, so it is full screen and SPOKEN. Pictures are used exactly as they came.
The big names stand BEHIND the players (ISNet matte carried by the camera's own map). VO = where
each line is cut from; everything else (words on screen, music ducking) is timed from it.
Sets, lens, rush and sprites come from heist-lastweek-film.py and heist-lastweek-20.py.
  python3.13 ops/heist-cutouts.py <isnet.onnx> <work>/loot <work>/matte c1-car c2-locker c3-parking c4-vault c5-walk
  python3.13 ops/heist-lastweek-call.py <work> [sheet | <t0> <t1> | sound | mix out.mp4]
<work>/sfx/p1357.mp3 = Mixkit "Old telephone ring"; v-caller.mp3, v-hassan.mp3 = the voices."""
import sys, os, functools, importlib.util, subprocess, wave
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw
sp = importlib.util.spec_from_file_location('l20', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heist-lastweek-20.py'))
N = importlib.util.module_from_spec(sp); sp.loader.exec_module(N); M = N.M
W, ROOT, CW, CH, BT, FPS, bk, embers = N.W, N.ROOT, 1080, 1920, N.BT, 30, N.bk, N.embers
M.PH = N.PH = PH = 1920; M.PY = N.PY = PY = 0; PW = 1080; M.base.cache_clear(); F = f'{W}/fc'
B = lambda n: n * BT
STOP, D0, END, STING, DUR = B(36.3), B(37.6), B(43.6), B(47.1), 30.0; TD = .24; sm = lambda v: v * v * (3 - 2 * v)
H, A, Q, L, O = 'c1-car', 'c2-locker', 'c3-parking', 'c4-vault', 'c6-office'
# beat, picture, zoom, centre from, to, dolly, slide, focus, police, haze
R = [(0, 'shot-3a-phone', (1.06, 1.32), (.52, .52), (.56, .62), (0, .24), (-10, 10), .55, 0, .4),
     (3, H, (1.03, 1.13), (.5, .47), (.5, .44), (0, .16), (-14, 14), .55, 0, .2),
     (5.2, O, (1.03, 1.08), (.5, .5), (.5, .52), (0, 0), (0, 0), .5, 0, .1),
     (8, H, (1.30, 1.46), (.5, .42), (.52, .40), (0, .16), (-14, 14), .55, .15, .2),
     (12, A, (1.14, 1.34), (.5, .55), (.5, .53), (0, .20), (-16, 16), .65, 0, .4),
     (20, Q, (1.14, 1.28), (.5, .55), (.48, .53), (0, .20), (-14, 14), .65, .1, .4),
     (24, L, (1.12, 1.28), (.5, .55), (.48, .53), (0, .20), (-14, 14), .65, .1, .5),
     (28, 'shot-2-plan', (1.06, 1.26), (.5, .42), (.48, .46), (0, .28), (-14, 14), .55, 0, .3),
     (32, 'c5-walk', (1.06, 1.24), (.5, .54), (.5, .50), (0, .30), (-10, 10), .55, .3, .6),
     (37.6, 'shot-6-ask', (1.10, 1.20), (.55, .5), (.55, .48), (0, .24), (-14, 14), .3, .2, .5),
     (40.6, O, (1.03, 1.06), (.5, .5), (.52, .5), (0, 0), (0, 0), .5, 0, .1),
     (43.6, None, 0, 0, 0, 0, 0, 0, 0, 0)]
M.S = S = [(B(r[0]), *r[1:]) for r in R]
CR, GD, DM = N.CR, N.GD, N.DM; g = lambda n: M.gap(n)
# shot, name, screen y, colour: stands behind whoever is in that picture
BIG = {3: ('HASSAN', 640, CR, H), 4: ('AAMIR', 590, CR, A), 5: ('QUSAI', 610, CR, Q), 6: ('ALMUNTASER', 600, CR, L), 9: ('NO WAY BACK', 470, CR, None), 10: ('THE BIG SCORE', 520, CR, None)}
assert (g('Aamir Al Saadi'), g('Qusai'), g('AlMuntaser')) == (18, 32, 40), 'the voices say 18, 32 and 40'
# beat, words, who speaks, how it is heard, file, pieces of it (s), pause between them (s)
C, Y = 'v-caller5', 'v-hassan2'
VO = [(2.4, 'Who is this?', GD, 'car', Y, [(0, 1.56)], 0), (5.7, 'Two nights left.', CR, 'room', C, [(0, 1.24)], 0),
      (8.5, 'Hassan. They’re coming for you.', CR, 'line', C, [(3.15, 3.70), (3.92, 5.08)], .42), (12.5, 'And the kid?', CR, 'line', C, [(6.99, 7.72)], 0),
      (13.95, 'Eighteen behind. And smiling.', GD, 'car', Y, [(3.55, 3.84), (4.46, 5.70), (5.90, 7.34)], .24), (20.4, 'Qusai. Thirty-two.', CR, 'line', C, [(9.65, 10.28), (10.28, 11.62)], 0),
      (24.5, 'AlMuntaser. Forty.', CR, 'line', C, [(13.51, 14.50), (14.50, 15.16)], .1), (28.5, 'Both nights. Double points.', CR, 'room', C, [(17.06, 17.95), (17.95, 19.02)], .1),
      (32.6, 'Only one gets away with it.', CR, 'room', C, [(20.94, 23.0)], 0), (48.6, 'See you Monday.', CR, 'line', C, [(24.93, 25.77)], 0)]
length = lambda v: sum(z - a for a, z in v[5]) + v[6] * (len(v[5]) - 1); first = lambda v: v[5][0][1] - v[5][0][0] + v[6]
# seconds in, out, words, colour, when its second sentence starts. A line in three pieces opens on a breath: its words wait for it
SAY = [(B(v[0]) + (first(v) if len(v[5]) == 3 else 0), B(v[0]) + max(length(v), 1.0) + .30, v[1], v[2], v[5][-2][1] - v[5][-2][0] + v[6] if len(v[5]) > 1 else 0) for v in VO] + [(B(38.2), B(40.4), 'EP.08 · Mon 28 Dec', GD, 0), (B(41.2), B(43.4), 'EP.09 · Wed 30 Dec', GD, 0)]
SAY.sort()
SAY = [(a, min(z, SAY[k + 1][0] - .1) if k < len(SAY) - 1 else z, *q) for k, (a, z, *q) in enumerate(SAY)]      # never two lines at once
SUB = [(8.8, 11.8, f'1st · {M.lead["pts"]} points'), (12.5, 19.8, f'2nd · {g("Aamir Al Saadi")} points behind'), (20.6, 23.8, f'3rd · {g("Qusai")} points behind'), (24.7, 27.8, f'4th · {g("AlMuntaser")} points behind')]
RING = [(B(.3), B(2.3)), (B(47.2), B(48.3))]
ringing = lambda t: any(a <= t < z for a, z in RING)
# the caller's office is a real moving clip (<work>/clip/0001.jpg.., 30 fps), so its picture depends on the time
still = M.load; CLIP = [0]
def load(n):
    if n != O: return still(n)
    im = cv2.resize(cv2.imread(f'{W}/clip/{min(max(int(CLIP[0] * 30) + 1, 1), 146):04d}.jpg').astype(np.float32) / 255, (PW + 40, round((PW + 40) * 16 / 9))) ** .82; return im, np.full(im.shape[:2], .5, np.float32)
M.load = load
@functools.lru_cache(4)
def matte(n):
    im, _ = M.load(n); a = cv2.imread(f'{W}/matte/{n}.png', -1)[..., 3].astype(np.float32) / 255; a = np.clip((cv2.resize(a, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC) - .35) / .4, 0, 1); h, w = a.shape
    if n == H:                                                                  # the car's window frame is not Hassan: cut along his hair (pixels of the 1152 x 2048 picture)
        P = np.array([(0, 0), (0, 900), (425, 900), (425, 700), (450, 662), (480, 640), (515, 622), (545, 611), (565, 603), (600, 601), (652, 611), (712, 636), (743, 664), (774, 715), (778, 800), (1152, 800), (1152, 0)]) * [w / 1152, h / 2048]; k = np.ones((h, w), np.uint8); cv2.fillPoly(k, [P.astype(np.int32)], 0); a = a * cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.0)
    if n == L: a[:int(h * .50), :int(w * .285)] = 0                            # nor is the vault's rim AlMuntaser
    return a
@functools.lru_cache(2)
def glass():                                                                    # the phone's screen, found by its white
    im, _ = M.load('shot-3a-phone'); h, w = im.shape[:2]; m = np.clip((im.min(2) - .62) / .2, 0, 1); k = np.zeros((h, w), np.float32); k[int(h * .60):int(h * .78), int(w * .36):int(w * .78)] = 1; return m * k
warp = lambda m: cv2.remap(m, M.MAP[0], M.MAP[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def shot(i, t):
    t0 = S[i][0]; t1 = S[i + 1][0]; z = S[i]; a = 1 - bk(t, t0 - TD, t0 + TD) if i else 0; b = bk(t, t1 - TD, t1 + TD); v = .9 * a ** 2 + .9 * b ** 2; u = t - t0; CLIP[0] = u + (0 if i < 5 else 2.9)
    M.S[i] = (z[0], z[1], tuple(q * (1 - (.13 if i not in BIG else 0) * a ** 3) for q in z[2]), *z[3:]); o = M.picture(t, i, t1); M.S[i] = z
    if i == 0:
        m = warp(glass()); on = ringing(t); p = (.75 + .35 * np.sin(t * 46)) if on else .10; o = o * (1 - m[..., None] * (1 - min(p, 1))); gl = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (PW // 8, PH // 8), interpolation=cv2.INTER_AREA), (0, 0), 14), (PW, PH)); o = o * (.62 if not on else .80) + gl[..., None] * np.array([.75, .55, 1.0], np.float32) * p * .9
        if on: o = np.roll(o, int(round(2 * np.sin(t * 190))), 1)
    if S[i][1] == H:                                                            # street lights pass over the car
        x = ((t * .62) % 1 * 1.9 - .45) * PW; o = o * (1 + .85 * np.exp(-((M.base()[0] + .35 * M.base()[1] - 300 - x) / 210) ** 2))[..., None] * np.array([.92, 1.0, 1.06], np.float32)
    if S[i][1][0] == 'c': lu = o.mean(2, keepdims=True); o = lu + (o - lu) * .84       # these six came already graded
    o = np.clip((o - .32) * 1.12 + .30, 0, None) * .94
    if i in BIG:                                                                # the name lives in the picture, so the camera takes it along
        s, y, col, who = BIG[i]; _, _, ink, q = N.sprite(s, 285 if who else 330, 0., True); e = 1 - (1 - bk(u, .06, .95)) ** 4; y = y - PY + (1 - e) * (300 if who else 90)
        m = N.place(ink, 1.0 + .05 * u / (t1 - t0), CW / 2, 0, y)[:PH]; 
        if m.shape[0] < PH: m = np.pad(m, ((0, PH - m.shape[0]), (0, 0)))
        m = np.clip(m, 0, 1) * sm(bk(u, .02, .30 if who else .6)); front = warp(matte(who)) if who else 0
        lo = cv2.resize(m, (PW // 4, PH // 4), interpolation=cv2.INTER_AREA); sh = cv2.resize(cv2.GaussianBlur(lo, (0, 0), 9), (PW, PH)); o = o * (1 - .45 * sh * (1 - front))[..., None]
        C = np.array(col[::-1], np.float32) / 255; xx = np.arange(PW, dtype=np.float32); sw = np.exp(-((xx - (-250 + 1100 * (u - .5))) / 120) ** 2) * .4; C = C * (1 - sw[:, None]) + sw[:, None]
        if who: edge = cv2.GaussianBlur(cv2.resize(front, (PW // 2, PH // 2)), (0, 0), 7); C = C[None] * (1 - .55 * cv2.resize(edge, (PW, PH)))[..., None]      # the player's shadow falls on the letters
        k = (m * (1 - front))[..., None]; o = o * (1 - k) + C * k
    if b > 0 or v > .02:
        k0 = 1 + .34 * b ** 3; w = .30 * v; acc = 0
        for q in range(13): k = k0 * (1 + w * q / 12); acc = acc + cv2.warpAffine(o, np.float32([[k, 0, PW / 2 * (1 - k)], [0, k, PH * .42 * (1 - k)]]), (PW, PH), borderMode=cv2.BORDER_REFLECT)
        o = acc / 13
    return o
@functools.lru_cache(40)
def line(s, px):
    """a spoken line at 2x: each word's own ink, in place; two lines if it has to"""
    f = M.font(px * 2, 700, 100); ws = s.split(' '); sp_ = f.getlength(' '); wd = [f.getlength(w) for w in ws]; rows = [list(range(len(ws)))]
    if sum(wd) + sp_ * (len(ws) - 1) > 980 * 2: c = next(i for i, w in enumerate(ws) if w.endswith('.')) + 1; rows = [list(range(c)), list(range(c, len(ws)))]
    hh = int(px * 2 * 1.3); out = []
    for r, ids in enumerate(rows):
        x = CW - (sum(wd[i] for i in ids) + sp_ * (len(ids) - 1)) / 2
        for i in ids: im = Image.new('L', (CW * 2, hh * len(rows)), 0); ImageDraw.Draw(im).text((x, hh * (r + .5)), ws[i], font=f, fill=255, anchor='lm'); out.append(np.asarray(im, np.float32) / 255); x += wd[i] + sp_
    return out
def say(full, t):
    for a, z, s, col, pause in SAY:
        if not a <= t < z + .12: continue
        ink = line(s, 60); m = np.zeros((CH, CW), np.float32); d = 0; ws = s.split(' ')
        for k, w in enumerate(ink):
            e = 1 - (1 - bk(t - a, d, d + .24)) ** 3; d = pause if pause and ws[k].endswith('.') and k < len(ws) - 1 else d + .16
            if e > 0: m = np.maximum(m, N.place(w, 1, CW / 2, 0, 1560 + 14 * (1 - e)) * e)
        full = ink_on(full, m * (1 - sm(bk(t, z - .08, z + .12))), col)
    for a, z, s in SUB:
        if B(a) <= t < B(z) + .1: full = ink_on(full, N.place(functools.reduce(np.maximum, line(s, 42)), 1, CW / 2, 0, 1645) * sm(bk(t, B(a), B(a) + .35)) * (1 - sm(bk(t, B(z) - .1, B(z) + .1))), DM)
    return full
def ink_on(full, m, col):
    m = np.clip(m, 0, 1); sh = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), (0, 0), 6), (CW, CH)); full = full * (1 - np.clip(sh * 1.2, 0, .8))[..., None]; m = m[..., None]; return full * (1 - m) + np.array(col[::-1], np.float32) / 255 * m
def frame(n):
    t = n / FPS + 1e-4; full = np.zeros((CH, CW, 3), np.float32); o = None; tc = t
    if t < END + TD:
        i = max(k for k, s in enumerate(S) if t >= s[0]); near = [k for k in range(1, len(S)) if abs(t - S[k][0]) < TD]
        if near:
            k = near[0]; f = sm(bk(t, S[k][0] - TD * .22, S[k][0] + TD * .22)); o = shot(k - 1, t) * (1 - f); o = (o + (shot(k, t) * f if S[k][1] else 0)) * (1 - .72 * max(0, 1 - abs(t - S[k][0]) / (TD * .8)) ** 1.3)
        else: o = shot(i, t)
        o = o * (1 - .93 * sm(bk(t, STOP - .05, STOP + .22)) * (1 - bk(t, D0 - .1, D0 + .1))) * sm(bk(t, 0, .8))
    elif t >= STING:                                                            # one more call
        M.S[0] = S[0]; u = t - STING; o = sting(t); o = o * sm(bk(u, 0, .5)) * (1 - sm(bk(t, DUR - .45, DUR - .08)))
    if o is not None:
        o = embers(o, t, .35 if t < B(8) or t > STING else .6); r = np.ones(PH, np.float32); r = np.interp(np.arange(PH) / PH, [.64, .78, 1], [1, .40, .10]).astype(np.float32); full[PY:PY + PH] = o * r[:, None, None]
    logo = END - .02 <= t < STING - .1
    if logo: full += embers(np.zeros_like(full), t, .5) * bk(t, END, END + .6) * (1 - bk(t, STING - .6, STING - .15))
    full += np.random.default_rng(n).normal(0, .016, (CH // 2, CW // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32) * (.35 + full.mean(2, keepdims=True))
    if logo:
        u = t - END; X = np.asarray(Image.open(f'{ROOT}/brand/heist/heist-logo.png').convert('RGBA'), np.float32) / 255; X = X.copy(); X[..., :3] *= X[..., 3:]; k = 780 / X.shape[1] * (1 + .012 * u + .10 * (1 - bk(u, 0, .8)) ** 4)
        P = cv2.warpAffine(X, np.float32([[k, 0, CW / 2 - k * X.shape[1] / 2], [0, k, 790 - k * X.shape[0] / 2]]), (CW, CH), flags=cv2.INTER_AREA) * sm(bk(u, .06, .5)); hot = .6 * (1 - bk(u, .2, 1.1)) ** 2
        gl = cv2.resize(cv2.GaussianBlur(cv2.resize(P[..., :3], (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), (0, 0), 12), (CW, CH))[..., ::-1]; full = full * (1 - P[..., 3:]) + P[..., 2::-1] * (1 + .6 * hot) + gl * (.35 + 1.1 * hot)
        N.TX = [(44.3, 60, 'THE LAST WEEK', 124, 1210, GD, .02, 'sub'), (44.7, 60, 'DOUBLE POINTS BOTH NIGHTS', 58, 1340, CR, .04, 'sub'), (45.1, 60, 'HEIST.URBANPADEL.OM', 50, 1440, DM, .08, 'sub')]; N.DUR = 99; full = N.words(full, t); full = full * (1 - sm(bk(t, STING - .6, STING - .15)))
    full = say(full, t); cv2.imwrite(f'{F}/{n:04d}.jpg', (np.clip(full, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
def sting(t):
    """the phone again, closer, still pushing in"""
    z = S[0]; u = t - STING; keep = M.S[0]; M.S[0] = (STING, z[1], (1.5, 1.62), (.54, .60), (.55, .62), (.1, .2), (-6, 6), .55, 0, .4); o = M.picture(t, 0, DUR); M.S[0] = keep
    m = warp(glass()); on = ringing(t); p = (.75 + .35 * np.sin(t * 46)) if on else .10; gl = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (PW // 8, PH // 8), interpolation=cv2.INTER_AREA), (0, 0), 14), (PW, PH)); o = o * (1 - m[..., None] * (1 - min(p, 1))) * (.55 if not on else .75) + gl[..., None] * np.array([.75, .55, 1.0], np.float32) * p * .9
    return np.clip((np.roll(o, int(round(2 * np.sin(t * 190))), 1) if on else o) * 1.05 - .05, 0, None)
def sound():
    SR = 48000; n_ = int(SR * DUR); mix = np.zeros((n_, 2), np.float32)
    rd = lambda p, af='anull': np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    def put(x, at, gn, fi=.004, fo=.01):
        x = x * gn; a, z = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-z:] *= np.linspace(1, 0, z)[:, None]; i = int(at * SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(n_, i + len(x)); mix[i:j] += x[:j - i]
    T = rd(f'{W}/mus/76.mp3'); x = T[int((20.62 - 8 * BT) * SR):int((20.62 + 28.3 * BT + .05) * SR)].copy(); tt = np.arange(len(x)) / SR / BT      # unbroken from the ring to the stop
    put(x * np.interp(tt, [0, 4, 7.9, 8, 16, 28, 36], [.22, .45, .72, 1.0, 1.05, 1.1, 1.15])[:, None].astype(np.float32), 0, 1, 1.0, .06)
    put(T[int((92.50 - 6 * BT) * SR):int(98.2 * SR)].copy(), D0, 1.12, .004, 1.6)                                                                  # its own last bars, the final chord on the logo
    @functools.lru_cache(40)
    def fx(k): x = rd(f'{W}/sfx/{k}.mp3'); return x / (np.abs(x).max() + 1e-6)
    def env(x): e = np.abs(x).max(1); m = len(e) // 480; return e[:m * 480].reshape(m, 480).max(1)
    def hit(k, at, gn, ln=4): x = fx(k); e = env(x); a = int(np.argmax(e > .6 * e.max())); st = max(0, a * 480 - int(.12 * SR)); put(x[st:st + int(ln * SR)].copy(), at - (a * 480 - st) / SR, gn, .01, .4)
    def rise(k, end, gn): x = fx(k); e = env(x); z = (len(e) - int(np.argmax(e[::-1] > .3 * e.max()))) * 480; put(x[:z].copy(), end - z / SR, gn, .05, .03)
    ring = rd(f'{W}/sfx/p1357.mp3', 'highpass=f=350,lowpass=f=3800,aecho=0.8:0.6:60|130:0.25|0.18'); ring /= np.abs(ring).max()
    for a, z in RING: put(ring[:int((z - a) * SR)].copy(), a, .20, .01, .15)
    rise(790, B(8) - .02, .30); hit(2908, B(8), .42, 3)
    for k in (12, 20, 24, 28, 32): hit(166, B(k) - .06, .16, 1)
    for k in (20, 24): hit(2919, B(k), .24, 2)
    rise(790, STOP, .34); rise(784, D0, .22); hit(2901, D0, .50, 2); hit(2919, B(40.6), .42, 1.8); hit(2902, END, .50, 4)
    # the voices: heard down the line, in his car, or in the caller's own office; the music steps back under them
    heard = {'line': 'highpass=f=210,lowpass=f=4200,acompressor=threshold=0.12:ratio=2:attack=6:release=120', 'car': 'highpass=f=90,acompressor=threshold=0.15:ratio=2,aecho=0.9:0.5:11|19:0.16|0.10', 'room': 'highpass=f=60,bass=g=3:f=120,acompressor=threshold=0.15:ratio=2,aecho=0.9:0.6:47|83|139:0.14|0.10|0.06'}
    vo = np.zeros(n_ + SR, np.float32); duck = np.zeros(n_ + SR, np.float32)
    for v in VO:
        x = rd(f'{W}/sfx/{v[4]}.mp3', ('rubberband=pitch=0.92,' if v[4] == C else '') + heard[v[3]]).mean(1); at = int(B(v[0]) * SR); y = []
        for k, (a, z) in enumerate(v[5]): c = x[int(a * SR):int(z * SR)].copy(); e = int(.012 * SR); c[:e] *= np.linspace(0, 1, e); c[-e * 3:] *= np.linspace(1, 0, e * 3); y += [c] + ([np.zeros(int(v[6] * SR), np.float32)] if k < len(v[5]) - 1 else [])
        y = np.concatenate(y); loud = np.abs(y) > .02; y *= .15 / np.sqrt((y[loud] ** 2).mean()); vo[at:at + len(y)] += y; duck[max(0, at - int(.06 * SR)):at + len(y)] = 1
    duck = cv2.blur(duck[None], (int(.22 * SR), 1))[0]; print('music under the voices, voice / music rms:', [round(float(np.sqrt((vo[int(B(v[0]) * SR):][:SR] ** 2).mean()) / (np.sqrt((mix[int(B(v[0]) * SR):][:SR] ** 2).mean()) * .18 / 1.5 + 1e-6)), 1) for v in VO])
    mix *= (1 - .82 * duck[:n_])[:, None]; mix += np.tanh(vo[:n_] * 1.1)[:, None] * 1.5
    mix[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]; mix[:] = np.tanh(mix * 1.05)
    with wave.open(f'{F}.wav', 'w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype('<i2').tobytes())
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{F}.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; G = -14.5 - float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{F}.wav', '-af', f'volume={G:.2f}dB,alimiter=limit=0.84:level=false', '-ar', '48000', f'{F}-2.wav'], check=True)
def movie(dst): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{F}/%04d.jpg', '-i', f'{F}-2.wav', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '11M', '-maxrate', '17M', '-bufsize', '22M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', dst], check=True)
if __name__ == '__main__':
    os.makedirs(F, exist_ok=True); arg = sys.argv[2:]; tot = int(DUR * FPS)
    if arg[:1] == ['sound']: sound(); sys.exit()
    if arg[:1] == ['mix']: movie(arg[1]); sys.exit()
    if arg[:1] == ['sheet']: ns = [int(B(x) * FPS) for x in (1.2, 3.6, 5.7, 6.5, 7.6, 9, 11.4, 12.6, 13.6, 15.5, 19.5, 21, 23.5, 25.2, 27.5, 29, 31.5, 33.4, 36, 38.6, 40, 41, 42, 43.1, 46, 47.8, 49.5)]
    elif len(arg) > 1: ns = list(range(int(float(arg[0]) * FPS), int(float(arg[1]) * FPS)))
    else: ns = list(range(tot))
    with Pool(4) as p: p.map(frame, ns, chunksize=1 if len(ns) < 60 else 6)
    if arg:
        o = Image.new('RGB', (8 * 245, -(-len(ns) // 8) * 436))
        for k, n in enumerate(ns): o.paste(Image.open(f'{F}/{n:04d}.jpg').resize((245, 436), Image.LANCZOS), (k % 8 * 245, k // 8 * 436))
        o.save(f'{W}/sheetc.jpg')
    print(len(ns), 'frames')
