#!/usr/bin/env python3.13
"""THE CALLER, REVEALED (27 Dec 2026): the answer to the Instagram poll "Who is he?" (ops/heist-caller-poll.py).
It opens on the poll picture itself ("Ask me who I am"), rules the guesses out on his wall of screens, Hassan asks, the lamp goes
off. In the dark he drops the voice changer; the lamp clicks on and it is Hamed Amri. Second pass after a critique: 20 s, not 26 (three
names out of four crossed off IS the answer, so the lamp must follow in 4.5 s), nothing of the picture is ever mirrored at an edge. All in time with the music's own fade and
return ("Epical Drums 02", Mixkit 677, 120 bpm): it dies as the light does and comes back on the click.
Pictures and voices are the owner's, unchanged. Work folder as for heist-lastweek-call45.py.
  python3.13 ops/heist-hamed-reveal.py <work> [sheet | <t0> <t1> | sound | mix out.mp4]"""
import sys, os, functools, subprocess, wave, json
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = f'{W}/frv'; CW, CH, FPS = 1080, 1920, 30
PT = os.environ.get('PORTRAITS', os.path.join(W, '..', 'portraits'))
# seconds; the music's beat is .5 s
G, NO, DEAD, OFF, ON, WALL, LOGO, DUR = (2.0, 3.5, 4.75), (3.0, 4.25, 5.5), 6.0, 7.6, 10.0, 15.0, 17.5, 20.0
GUESS = [('MUETHER', f'{PT}/p_mptqpbkf_ayrmy.jpg', .50, .275, .66), ('FAISAL', f'{PT}/p_mptqpbkf_oyp2j.jpg', .50, .225, .52), ('MUTAZ', f'{PT}/p_mptqpbkf_h6gy7.jpg', .305, .215, .44)]      # the owner's own poll: these three and Hamed
TB = {r['name']: r['pts'] for r in json.load(open(f'{W}/table.json'))}; GAP = max(TB.values()) - TB['Hamed Amri']
assert sorted(TB.values(), reverse=True).index(TB['Hamed Amri']) == 4, 'the film says he is fifth'
GD, CR, OR, DM = (255, 206, 92), (246, 234, 211), (255, 138, 58), (190, 184, 172)
bk = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1)); sm = lambda v: v * v * (3 - 2 * v); out = lambda v: 1 - (1 - v) ** 4
@functools.lru_cache(60)
def font(sz, wd=100, wt=900): f = ImageFont.truetype(f'{W}/archivo.ttf', sz); ax = [a['name'].decode() if isinstance(a['name'], bytes) else a['name'] for a in f.get_variation_axes()]; f.set_variation_by_axes([wd if 'idth' in a else wt for a in ax]); return f
bgr = lambda c: np.array(c[::-1], np.float32) / 255
@functools.lru_cache(80)
def ink(s, px, wd=100, wt=900, wide=980):
    """a line of type at 2x; it is drawn once and only ever moved"""
    f = font(px * 2, wd, wt); 
    while f.getlength(s) > wide * 2: px -= 2; f = font(px * 2, wd, wt)
    im = Image.new('L', (CW * 2, int(px * 2.8)), 0); ImageDraw.Draw(im).text((CW, px * 1.4), s, font=f, fill=255, anchor='mm'); return np.asarray(im, np.float32) / 255
def place(m, s, y, x=CW / 2): h, w = m.shape; k = s / 2; return cv2.warpAffine(m, np.float32([[k, 0, x - k * w / 2], [0, k, y - k * h / 2]]), (CW, CH), flags=cv2.INTER_AREA)
def lay(o, m, col, shade=.8):
    m = np.clip(m, 0, 1); sh = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), (0, 0), 7), (CW, CH)); o = o * (1 - np.clip(sh * 1.2, 0, shade))[..., None]; return o * (1 - m[..., None]) + bgr(col) * m[..., None]
def clip(n, x, top=120): x = min(max(x, 1), top); q = int(x); im = rd(n, q); f = x - q; return im * (1 - f) + rd(n, q + 1) * f if f > .02 and q < top else im
@functools.lru_cache(6)
def rd(n, q): return cv2.imread(f'{W}/k/{n}/{q:04d}.jpg').astype(np.float32) / 255
@functools.lru_cache(12)
def pic(p): return cv2.imread(p).astype(np.float32) / 255
QD = np.load(f'{W}/k/screens.npy').astype(np.float32); SW, SH, GP = 400, 330, 26        # a screen, and the frame between two of them
def cut(im, cx, cy, wd, w, h): ih, iw = im.shape[:2]; k = w / (wd * iw); return cv2.warpAffine(im, np.float32([[k, 0, w / 2 - k * cx * iw], [0, k, h / 2 - k * cy * ih]]), (w, h), flags=cv2.INTER_AREA if k < .7 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def tube(c, t, k, hot=1.):
    """what any picture looks like on one of his screens"""
    c = c + cv2.GaussianBlur(c, (0, 0), 16) * .30; c = c * hot; c[::4] *= .80; c[1::4] *= .92; return c + np.random.default_rng(int(t * 24) * 9 + k).normal(0, .028, (*c.shape[:2], 1)).astype(np.float32)
@functools.lru_cache(40)
def word(s, fg, bg, w=SW, h=SH, px=250):
    f = font(px, 100)
    while f.getlength(s) > w * .86: px -= 4; f = font(px, 100)
    im = Image.new('RGB', (w, h), bg); ImageDraw.Draw(im).text((w / 2, h / 2 + px * .02), s, font=f, fill=fg, anchor='mm'); return np.asarray(im, np.float32)[..., ::-1] / 255
@functools.lru_cache(2)
def club():
    l = Image.open(f'{ROOT}/brand/heist/heist-logo.png').convert('RGBA'); l.thumbnail((320, 260)); q = Image.new('RGB', (SW, SH), (14, 17, 30)); q.paste(l, ((SW - l.width) // 2, (SH - l.height) // 2), l); return np.asarray(q, np.float32)[..., ::-1] / 255
BR = (62, 26, 10); NV = (22, 30, 54); BLK = (7, 9, 15)
@functools.lru_cache(8)
def whole(i):
    """one face across all nine screens, the frames between them included"""
    n, p, cx, cy, wd = GUESS[i]; return cut(pic(p), cx, cy, wd, 3 * SW + 2 * GP, 3 * SH + 2 * GP)
def tear(o, t, k):
    rn = np.random.default_rng(int(t * 30)); o = o.copy(); y = 0
    while y < o.shape[0]: b = int(rn.integers(10, 70)); o[y:y + b] = np.roll(o[y:y + b], int(rn.normal(0, 60 * k)), 1); y += b
    return o
def screen(k, t):
    r, c = divmod(k, 3); at = lambda big: big[r * (SH + GP):r * (SH + GP) + SH, c * (SW + GP):c * (SW + GP) + SW].copy()
    if t < G[0]:
        q = 'WHOIS*HE?'[k]; x = club() if q == '*' else word(q, GD, BR); return tube(tear(x, t, .5) if t > G[0] - .07 else x, t, k)
    if t < DEAD:
        i = max(j for j, g in enumerate(G) if t >= g); u = t - G[i]
        v = t - NO[i]
        if v < 0: x = at(whole(i)); x = tear(x, t, 1 - u / .12) if u < .12 else tear(x, t, .5) if v > -.07 else x; return tube(x * .92, t, k, 1 + .5 * max(0, 1 - u / .25))
        return tube(word('NO', (255, 84, 74), (58, 8, 14), px=230), t, k, 1 + .5 * max(0, 1 - v / .2))
    if t < OFF + 1:
        u = t - DEAD - .05 * [4, 1, 7, 3, 8, 0, 5, 2, 6][k]                        # each folds to a line and is gone
        if u < 0: return tube(word('NO', (255, 84, 74), (58, 8, 14), px=230), t, k)
        x = np.zeros((SH, SW, 3), np.float32) + .008; v = bk(u, 0, .16); hh = max(1, int(SH / 2 * (1 - v) ** 2.2)); x[SH // 2 - hh:SH // 2 + hh] += np.array([.55, .6, .8], np.float32) * (1 - bk(u, .10, .30)); return x
    s = ('2', 'NIGHTS', 'LEFT', 'MON', '28', '2X', 'WED', '30', '2X')[k]; u = t - WALL - (0, 0, 0, .5, .5, .5, 1.0, 1.0, 1.0)[k]
    if u < 0: return tube(word('', GD, BLK), t, k)
    return tube(word(s, GD if s in ('2X', '2') else CR, BR if s in ('2X', '2') else NV, px=230), t, k, 1 + .8 * max(0, 1 - u / .25))
def room(t):
    """his office from behind. The camera only ever creeps in; it moves up a step with every guess"""
    t0 = 0 if t < G[0] else G[0] if t < DEAD else DEAD if t < OFF + 1 else WALL; q = 1 + (t - t0) * 6 + {0: 0, G[0]: 12, DEAD: 36, WALL: 4}[t0]; im = clip('room', q); P = QD[min(int(q), 120) - 1]; h, w = im.shape[:2]
    lit = np.clip((cv2.GaussianBlur(im[..., 1], (0, 0), 1) * 255 - 34) / 22, 0, 1); o = im.copy()
    for k in range(9):
        c = screen(k, t); M = cv2.getPerspectiveTransform(np.float32([(6, 6), (SW - 6, 6), (SW - 6, SH - 6), (6, SH - 6)]), P[k]); c = cv2.warpPerspective(c, M, (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, (P[k] + (P[k] - P[k].mean(0)) * .035).astype(np.int32), 1); m = (m * lit)[..., None]; o = o * (1 - m) + c * m
    g = cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(o - .2, 0, None), (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), 14), (w, h)); o = o + g * .5
    i = max([j for j, x in enumerate(G) if t >= x] or [0]); u = t - t0
    lo, hi = P.reshape(-1, 2).min(0) / (w, h), P.reshape(-1, 2).max(0) / (w, h)                    # the camera is locked to the wall: the clip creeps in by itself
    wide = {0: 0, G[0]: .885 + .012 * i + .008 * (t - G[i]), DEAD: .92 + .03 * u, WALL: .90 + .006 * u}[t0]; z = wide / (hi[0] - lo[0]) if t0 else 1.0 + .05 * u; top = 215 if t0 else 192 + 10 * u
    cx = min((lo[0] + hi[0]) / 2, 1 - .5 / z) if t0 else 1 - .5 / z; cy = lo[1] + (CH / 2 - top) / (CH * z)                                          # never past the picture's own right edge
    o = o * np.clip(np.arange(h) / (h * .035), 0, 1).astype(np.float32)[:, None, None]
    s = CW / w * z; return cv2.warpAffine(o, np.float32([[s, 0, CW / 2 - s * cx * w], [0, s, CH / 2 - s * cy * h]]), (CW, CH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def face(t):
    """after the lamp: first only the edge of him, then all of him, with his name behind his head"""
    u = t - ON; q = 62 + max(u, 0) * 24 * .52; im = clip('face', q, 119); h, w = im.shape[:2]; a = cv2.imread(f'{W}/kout/face{min(int(round(q)), 119):04d}.png', -1); a = np.clip((cv2.resize(a[..., 3], (w, h)).astype(np.float32) / 255 - .35) / .4, 0, 1)
    z = 1.06 + .008 * (t - OFF); s = CW / w * z; M = np.float32([[s, 0, CW / 2 - s * .485 * w], [0, s, CH + 1 - s * h]])      # stands on the picture's own bottom edge
    wa = lambda x: cv2.warpAffine(x, M, (CW, CH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); o = wa(im); a = wa(a)
    if u < 0:
        a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((121, 121), np.uint8)); rim = np.clip(a * cv2.GaussianBlur(1 - a, (0, 0), 7) * 2.2 - .12, 0, 1); return (rim * (.3 + o.max(2)))[..., None] * np.array([.62, .36, .16], np.float32) * .55 * sm(bk(t, OFF + 1.2, ON - .3))
    o = np.clip((o - .30) * 1.10 + .31, 0, None); yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32); d = np.exp(-(((xx + 40) / 760) ** 2 + ((yy - 1290) / 640) ** 2)); o = o * (.92 + .30 * d)[..., None] + d[..., None] * np.array([.02, .07, .16], np.float32); o = o * (1 + .55 * (1 - bk(u, 0, .45)) ** 2); e = out(bk(u, -.03, .5))
    if e > 0:
        m = place(ink('HAMED', 330, 100, 900, 1000), 1.0 + .010 * u, 610 - 15 * u + 40 * (1 - e)); f = (1 - a); C = bgr(OR) * (1 + .5 * np.exp(-((xx - (-300 + 1500 * bk(u, .5, 1.6))) / 130) ** 2))[..., None]; m = np.clip(m * f, 0, 1)[..., None]; o = o * (1 - m) + C * m
    return o
Y = 1425                                                                                    # every caption: clear of what Instagram prints at the foot
SAY = [(-.3, 1.9, 'Ask me who I am.', CR), (6.15, 7.7, 'Who is this?', GD), (8.1, 9.8, 'You forgot about me.', CR), (ON + 1.25, ON + 3.6, 'Last season’s champion.', CR), (ON + 3.75, WALL - .12, 'See you Monday.', CR), (WALL + 1.0, LOGO - .12, 'Double points, both nights.', CR)]
def words(o, t):
    for a, z, s, c in SAY:
        if a <= t < z + .12: o = lay(o, place(ink(s, 82, 100, 750, 960), 1, Y + 12 * (1 - out(bk(t, a, a + .3)))) * sm(bk(t, a, a + .16)) * (1 - sm(bk(t, z - .06, z + .1))), c, .9)
    if G[0] <= t < DEAD:
        i = max(j for j, g in enumerate(G) if t >= g); u = t - G[i]; v = t - NO[i]; m = ink(GUESS[i][0], 200, 100, 900, 860); o = lay(o, place(m, 1 + .12 * (1 - out(bk(u, 0, .22))), Y) * sm(bk(u, 0, .08)), CR if v < 0 else (168, 158, 146))
        if v >= 0: ln = np.zeros((CH, CW), np.float32); hw = (m.max(0) > .1).sum() / 4 + 26; cv2.line(ln, (int(540 - hw), Y + 6), (int(540 - hw + 2 * hw * out(bk(v, 0, .16))), Y - 6), 1., 16, cv2.LINE_AA); o = lay(o, ln, (255, 84, 74), .4)
    if ON + 2.2 <= t < ON + 3.75: o = lay(o, place(ink(f'5th now. {GAP} points behind.', 56, 100, 700), 1, Y + 92) * sm(bk(t, ON + 2.2, ON + 2.45)) * (1 - sm(bk(t, ON + 3.55, ON + 3.7))), CR, .9)
    return o
def frame(n):
    t = n / FPS + 1e-4
    if t < OFF + .02 or WALL <= t < LOGO: o = room(t); o = np.clip((o - .32) * 1.08 + .31, 0, None)
    elif t < WALL: o = face(t)
    else: o = np.zeros((CH, CW, 3), np.float32)
    if OFF - .06 < t < OFF + .02: o *= .3
    if WALL <= t < LOGO: o = o * np.interp(np.arange(CH), [0, 1185, 1235], [1, 1, 0]).astype(np.float32)[:, None, None]      # the dates only: he has been seen, he does not turn his back again
    if ON <= t < WALL: o = o * (1 - .72 * sm(bk(t, ON + 1.1, ON + 1.4)) * np.exp(-((np.arange(CH, dtype=np.float32) - Y - 30) / 125) ** 4))[:, None, None]      # a dark band for the captions, off his orange shirt
    r = np.interp(np.arange(CH) / CH, [0, .07, .68, .80, 1], [.35, 1, 1, .42, .12]).astype(np.float32); o = o * r[:, None, None]
    if t >= LOGO:
        u = t - LOGO; X = np.asarray(Image.open(f'{ROOT}/brand/heist/heist-logo.png').convert('RGBA'), np.float32) / 255; X = X.copy(); X[..., :3] *= X[..., 3:]; k = 800 / X.shape[1] * (1 + .01 * u + .08 * (1 - bk(u, 0, .6)) ** 4); P = cv2.warpAffine(X, np.float32([[k, 0, CW / 2 - k * X.shape[1] / 2], [0, k, 800 - k * X.shape[0] / 2]]), (CW, CH), flags=cv2.INTER_AREA) * sm(bk(u, 0, .12))
        gl = cv2.resize(cv2.GaussianBlur(cv2.resize(P[..., :3], (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), (0, 0), 14), (CW, CH))[..., ::-1]; o = o * (1 - P[..., 3:]) + P[..., 2::-1] + gl * .4
        for d, s, px, y, c in ((.25, 'MONDAY, 5:30 PM', 92, 1240, GD), (.5, 'HEIST.URBANPADEL.OM', 50, 1360, DM)): o = lay(o, place(ink(s, px), 1, y) * sm(bk(u, d, d + .2)), c)
    o = words(o, t); o += np.random.default_rng(n).normal(0, .014, (CH // 2, CW // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32) * (.3 + o.mean(2, keepdims=True)); cv2.imwrite(f'{F}/{n:04d}.jpg', (np.clip(o, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
def sound():
    SR = 48000; n_ = int(SR * DUR); mix = np.zeros((n_, 2), np.float32)
    ff = lambda p, af='anull': np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    def put(x, at, gn, fi=.004, fo=.01):
        x = x * gn; a, z = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-z:] *= np.linspace(1, 0, z)[:, None]; i = int(at * SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(n_, i + len(x)); mix[i:j] += x[:j - i]
    T = ff(f'{W}/mus/677.mp3'); x = T[int((58.03 - ON) * SR):int((58.03 - ON + DUR) * SR)].copy(); tt = np.arange(len(x)) / SR                  # unbroken: its fade is the lamp going out, its return is the click
    put(x * np.interp(tt, [0, 2, 6, 6.1, ON - .05, ON, DUR - 2.5, DUR], [.6, .8, 1.05, .8, .7, 1.45, 1.3, 1.0])[:, None].astype(np.float32), 0, 1, .02, .5)
    @functools.lru_cache(40)
    def fx(k): x = ff(f'{W}/sfx/{k}.mp3'); return x / (np.abs(x).max() + 1e-6)
    def hit(k, at, gn, ln=4): x = fx(k); e = np.abs(x).max(1); m = len(e) // 480; e = e[:m * 480].reshape(m, 480).max(1); a = int(np.argmax(e > .6 * e.max())); st = max(0, a * 480 - int(.12 * SR)); put(x[st:st + int(ln * SR)].copy(), at - (a * 480 - st) / SR, gn, .01, .3)
    def hiss(at, ln, gn): x = np.random.default_rng(5).normal(0, 1, (int(ln * SR), 2)).astype(np.float32); put(x - cv2.blur(x, (1, 9)), at, gn, .004, .05)
    hit(166, .0, .20, 1)
    for g, x in zip(G, NO): hiss(g - .05, .14, .04); hit(166, g, .16, .8); hit(2908, x, .17, .7)
    for k in range(9): hit(498, DEAD + .05 * k, .09, .08)
    hit(166, DEAD, .22, 1); hiss(DEAD + .3, OFF - DEAD - .3, .006)
    hit(498, OFF, .55, .2); hit(498, ON, .8, .2); hit(2901, ON, .55, 2.5); hit(166, WALL, .2, 1); hit(166, WALL + .5, .18, 1); hit(166, WALL + 1, .18, 1); hit(2902, LOGO, .15, 2.4)
    heard = {'dark': 'highpass=f=70,bass=g=3:f=140,acompressor=threshold=0.15:ratio=2', 'line': 'highpass=f=210,lowpass=f=4200,acompressor=threshold=0.12:ratio=2:attack=6:release=120', 'room': 'highpass=f=60,bass=g=3:f=120,acompressor=threshold=0.15:ratio=2,aecho=0.9:0.6:47|83|139:0.14|0.10|0.06'}
    def masked(src, af):
        a_, b_, c_ = (ff(src, f'rubberband=pitch={q}:formant=shifted').mean(1) for q in (.76, .55, 1.0)); n = min(len(a_), len(b_), len(c_)); t = np.arange(n) / SR; x = a_[:n] + .32 * b_[:n] + .22 * c_[:n]; x = x * (.82 + .18 * np.sign(np.sin(2 * np.pi * 58 * t))); d = int(.011 * SR); x[d:] += .28 * x[:-d].copy()
        x = np.tanh(x / (np.abs(x).max() + 1e-6) * 2.2) * .5; tmp = f'{F}-m.wav'
        with wave.open(tmp, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype('<i2').tobytes())
        return ff(tmp, 'lowpass=f=6500,' + af).mean(1)
    # at, file, pieces, pause, masked, heard. All of his lines but the last go through the voice changer
    VO = [(.05, 'v-ask', [(.95, 3.05)], 0, 1, 'room'), (6.15, 'v-hassan2', [(0, 1.56)], 0, 0, 'line'), (8.1, 'v-hamed', [(3.93, 5.66)], 0, 0, 'dark')]
    vo = np.zeros(n_ + SR, np.float32); duck = np.zeros(n_ + SR, np.float32)
    for at, f, ps, gap, mk, how in VO:
        x = masked(f'{W}/sfx/{f}.mp3', heard[how]) if mk else ff(f'{W}/sfx/{f}.mp3', heard[how]).mean(1); y = []
        for k, (a, z) in enumerate(ps): c = x[int(a * SR):int(z * SR)].copy(); e = int(.012 * SR); c[:e] *= np.linspace(0, 1, e); c[-e * 3:] *= np.linspace(1, 0, e * 3); y += [c] + ([np.zeros(int(gap * SR), np.float32)] if k < len(ps) - 1 else [])
        y = np.concatenate(y); loud = np.abs(y) > .02; y *= .15 / np.sqrt((y[loud] ** 2).mean()); i = int(at * SR); vo[i:i + len(y)] += y; duck[max(0, i - int(.06 * SR)):i + len(y)] = 1
    duck = cv2.blur(duck[None], (int(.22 * SR), 1))[0]; print('voice over music, dB:', [round(20 * np.log10(np.sqrt((vo[int(v[0] * SR):][:int(1.5 * SR)] ** 2).mean()) * 1.5 / (np.sqrt((mix[int(v[0] * SR):][:int(1.5 * SR)] ** 2).mean()) * .25 + 1e-6))) for v in VO])
    mix *= (1 - .75 * duck[:n_])[:, None]; mix += np.tanh(vo[:n_] * 1.1)[:, None] * 1.5; mix[:] = np.tanh(mix * 1.05)
    with wave.open(f'{F}.wav', 'w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype('<i2').tobytes())
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{F}.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; g = -14.5 - float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{F}.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:level=false', '-ar', '48000', f'{F}-2.wav'], check=True)
def movie(dst): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{F}/%04d.jpg', '-i', f'{F}-2.wav', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '11M', '-maxrate', '17M', '-bufsize', '22M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', dst], check=True)
if __name__ == '__main__':
    os.makedirs(F, exist_ok=True); a = sys.argv[2:]
    if a[:1] == ['sound']: sound(); sys.exit()
    if a[:1] == ['mix']: movie(a[1]); sys.exit()
    ns = [int(x * FPS) for x in map(float, os.environ.get('AT', '.1 1.5 2.3 2.8 3.2 3.8 4.5 5 5.7 6.1 6.6 7.4 8.4 9.8 9.97 10.0 10.04 10.1 10.6 11.5 12.6 14.5 15.2 15.7 17 17.6 18.5 19.9').split())] if a[:1] == ['sheet'] else list(range(int(float(a[0]) * FPS), int(float(a[1]) * FPS))) if len(a) > 1 else list(range(int(DUR * FPS)))
    with Pool(4) as p: p.map(frame, ns, chunksize=1 if len(ns) < 60 else 6)
    if a:
        o = Image.new('RGB', (8 * 245, -(-len(ns) // 8) * 436))
        for k, n in enumerate(ns): o.paste(Image.open(f'{F}/{n:04d}.jpg').resize((245, 436), Image.LANCZOS), (k % 8 * 245, k // 8 * 436))
        o.save(f'{W}/rv.jpg')
    print(len(ns), 'frames')
