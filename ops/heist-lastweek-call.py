#!/usr/bin/env python3.13
"""THE LAST WEEK · THE CALL (30 s), second version. The film is one phone call: a phone rings,
Hassan picks up, a caller in a dark office asks about everybody still in it, and after the logo
the phone rings once more. 24 Dec: the owner sent six matching pictures (c1..c6, 9:16) and two
real voice tracks, so it is full screen and SPOKEN. Pictures are used exactly as they came.
The big names stand BEHIND the players (ISNet matte carried by the camera's own map). VO = where
each line is cut from; everything else (words on screen, music ducking) is timed from it.
Sets, lens, rush and sprites come from heist-lastweek-film.py and heist-lastweek-20.py.
  python3.13 ops/heist-call-screens.py <work>          (where the nine monitors are, frame by frame)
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
H, A, Q, L, O = 'c1-car', 'ep01-p_mqf8rb1i_seau4', 'ep02-headroom', 'ep05-p_mptqpbkf_q9xn7', 'k:office'
# Only Hassan is on the phone. The caller WATCHES the other three: each comes up as a camera feed, then breaks into colour.
# beat, picture, zoom, centre from, to, dolly, slide, focus, police, haze
R = [(0, 'shot-3a-phone', (1.10, 1.32), (.53, .54), (.56, .62), (0, .24), (-10, 10), .55, 0, .4),
     (3, H, (1.03, 1.13), (.5, .47), (.5, .44), (0, .16), (-14, 14), .55, 0, .2),
     (5.2, 'k:room', (1.04, 1.12), (.5, .5), (.5, .46), (0, 0), (0, 0), .5, 0, 0),
     (8, H, (1.30, 1.40), (.5, .42), (.52, .40), (0, .12), (-14, 14), .55, .15, .2),
     (10, 'eyes', 0, 0, 0, 0, 0, 0, 0, 0),
     (12, 'k:bench', (1.04, 1.12), (.5, .55), (.45, .62), (0, 0), (0, 0), .5, 0, 0),
     (13.9, A, (1.02, 1.12), (.50, .50), (.52, .46), (0, .22), (-16, 16), .6, 0, .4),
     (17.3, 'k:bench', (1.42, 1.60), (.36, .66), (.33, .70), (0, 0), (0, 0), .5, 0, 0),
     (20, 'k:walk', (1.04, 1.10), (.5, .5), (.5, .48), (0, 0), (0, 0), .5, 0, 0),
     (22, 'k:walk', (1.42, 1.52), (.5, .34), (.5, .32), (0, 0), (0, 0), .5, 0, 0),
     (24, 'k:wheel', (1.04, 1.10), (.5, .52), (.5, .54), (0, 0), (0, 0), .5, 0, 0),
     (26.3, 'k:wheel', (1.26, 1.36), (.52, .52), (.52, .52), (0, 0), (0, 0), .5, 0, 0),
     (28, 'k:room', (1.10, 1.18), (.5, .42), (.5, .38), (0, 0), (0, 0), .5, 0, 0),
     (30.2, 'k:room', (1.24, 1.32), (.5, .38), (.5, .36), (0, 0), (0, 0), .5, 0, 0),
     (32, 'c5-walk', (1.06, 1.18), (.5, .54), (.5, .51), (0, .26), (-10, 10), .55, .3, .6),
     (34, 'quad', 0, 0, 0, 0, 0, 0, 0, 0),
     (37.6, 'shot-6-ask', (1.10, 1.20), (.55, .5), (.55, .48), (0, .24), (-14, 14), .3, .2, .5),
     (40.6, O, (1.03, 1.06), (.5, .5), (.52, .5), (0, 0), (0, 0), .5, 0, .1),
     (43.6, None, 0, 0, 0, 0, 0, 0, 0, 0)]
HARD = {4, 6, 7, 9, 11, 13, 15}                                                  # straight cuts, inside one thought; the rest go through the dark blink
FEED = {8: (20.5, 'CAM 03', 'PARKING'), 10: (24.7, 'CAM 04', 'THE VAULT')}       # until this beat it is camera footage; the bench stays in colour with the camera's print on it
OFF = {2: 0, 5: 1.6, 7: 2.3, 8: .45, 9: 1.61, 10: 1.0, 11: 2.33, 12: 1.2, 13: 2.48, 17: 2.9}  # second of the clip each shot starts on
FIRST = {A, Q, L}
M.S = S = [(B(r[0]), *r[1:]) for r in R]
CR, GD, DM = N.CR, N.GD, N.DM; g = lambda n: M.gap(n)
# shot, name, screen y, colour: stands behind whoever is in that picture
# shot, words, type size, screen y, colour, who stands in front of them, beat they come in on
BIG = {3: ('HASSAN', 285, 640, CR, H, 8), 6: ('AAMIR', 285, 1300, CR, None, 13.9), 7: ('18', 700, 470, GD, None, 17.3), 8: ('QUSAI', 285, 1320, CR, None, 20.5), 9: ('32', 700, 470, GD, 'k:walk', 22), 10: ('ALMUNTASER', 285, 420, CR, None, 24.7), 11: ('40', 700, 600, GD, 'k:wheel', 26.3),
       16: ('NO WAY BACK', 330, 470, CR, None, 37.6), 17: ('THE BIG SCORE', 330, 520, CR, None, 40.6)}
assert (g('Aamir Al Saadi'), g('Qusai'), g('AlMuntaser')) == (18, 32, 40), 'the voices say 18, 32 and 40'
# beat, words, who speaks, how it is heard, file, pieces of it (s), pause between them (s)
C, Y = 'v-caller5', 'v-hassan2'
VO = [(2.4, 'Who is this?', GD, 'car', Y, [(0, 1.56)], 0), (5.7, 'Two nights left.', CR, 'room', C, [(0, 1.24)], 0),
      (8.5, 'Hassan. They’re coming for you.', CR, 'line', C, [(3.15, 3.70), (3.92, 5.08)], .42), (12.5, 'And the kid?', CR, 'line', C, [(6.99, 7.72)], 0),
      (17.35, 'Eighteen behind.', GD, 'car', Y, [(4.46, 5.70)], 0), (20.4, 'Qusai. Thirty-two.', CR, 'line', C, [(9.65, 10.28), (10.28, 11.62)], 0),
      (24.5, 'AlMuntaser. Forty.', CR, 'line', C, [(13.51, 14.50), (14.50, 15.16)], .1), (28.5, 'Both nights. Double points.', CR, 'room', C, [(17.06, 17.95), (17.95, 19.02)], .1),
      (32.6, 'Only one gets away with it.', CR, 'room', C, [(20.94, 23.0)], 0), (48.6, 'See you Monday.', CR, 'line', C, [(24.93, 25.77)], 0)]
length = lambda v: sum(z - a for a, z in v[5]) + v[6] * (len(v[5]) - 1); first = lambda v: v[5][0][1] - v[5][0][0] + v[6]
# seconds in, out, words, colour, when its second sentence starts. A line in three pieces opens on a breath: its words wait for it
SAY = [(B(v[0]) + (first(v) if len(v[5]) == 3 else 0), B(v[0]) + max(length(v), 1.0) + .30, v[1], v[2], v[5][-2][1] - v[5][-2][0] + v[6] if len(v[5]) > 1 else 0) for v in VO] + [(B(38.2), B(40.4), 'EP.08 · Mon 28 Dec', GD, 0), (B(41.2), B(43.4), 'EP.09 · Wed 30 Dec', GD, 0)]
SAY.sort()
SAY = [(a, min(z, SAY[k + 1][0] - .1) if k < len(SAY) - 1 else z, *q) for k, (a, z, *q) in enumerate(SAY)]      # never two lines at once
SUB = [(8.6, 9.95, f'1st · {M.lead["pts"]} points'), (12.5, 19.8, f'2nd · {g("Aamir Al Saadi")} points behind'), (20.6, 23.8, f'3rd · {g("Qusai")} points behind'), (24.7, 27.8, f'4th · {g("AlMuntaser")} points behind')]
RING = [(.05, B(2.1)), (B(47.2), B(48.3))]
ringing = lambda t: any(a <= t < z for a, z in RING)
# 'k:name' is a real moving clip (<work>/k/name/0001.jpg.., 24 fps frames shown one for one), so its picture depends on the time
still = M.load; CLIP = [0, 0, 0]
def load(n):
    if n[:2] != 'k:': return still(n)
    q = min(max(int(CLIP[0] * 30) + 1, 1), 119 if n != O else 146); im = cv2.imread(f'{W}/k/{n[2:]}/{q:04d}.jpg').astype(np.float32) / 255
    if n == 'k:room': im = screens(im, q)
    im = cv2.resize(im, (PW + 40, round((PW + 40) * 16 / 9))) if im.shape[1] != PW + 40 else im
    return np.clip(im, 0, None) ** .84, np.full(im.shape[:2], .5, np.float32)
M.load = load
QUADS = lambda: np.load(f'{W}/k/screens.npy')
def kframe(n, q): return cv2.imread(f'{W}/k/{n}/{q:04d}.jpg').astype(np.float32) / 255
@functools.lru_cache(8)
def plate(s, fg, bg):
    im = Image.new('L', (400, 330), 0); f = M.font(210 if len(s) < 3 else 96, 900, 100); d = ImageDraw.Draw(im); ls = s.split(' ')
    for k, w in enumerate(ls): d.text((200, 165 + (k - (len(ls) - 1) / 2) * 104), w, font=f, fill=255, anchor='mm')
    a = np.asarray(im, np.float32)[..., None] / 255; return (np.array(bg[::-1], np.float32) * (1 - a) + np.array(fg[::-1], np.float32) * a) / 255
def screens(im, q):
    """what the caller is watching: first the four of them, later the two nights, then 2X on every screen"""
    i, t = CLIP[1], CLIP[2]; P = QUADS()[q - 1]; g_ = im[..., 1]; h, w = g_.shape; lit = np.clip((cv2.GaussianBlur(g_, (0, 0), 1) * 255 - 34) / 22, 0, 1); o = im.copy(); f = lambda c, a, b, wd: crop_(c, a, b, wd, 400, 330)
    for k in range(9):
        if i == 2:
            c = (lambda: f(still('shot-6-ask')[0], .55, .45, .8), lambda: f(still('ep07-p_mptqpbkf_p7qv5')[0], .54, .50, .62), lambda: f(kframe('bench', q), .5, .75, .8), lambda: f(kframe('walk', q), .5, .22, .52), lambda: f(still(A)[0], .52, .24, .62), lambda: f(kframe('wheel', q), .48, .62, .75),
                 lambda: f(kframe('office', q), .7, .68, .5), lambda: f(still('shot-3a-phone')[0], .57, .66, .7), lambda: f(kframe('walk', q), .2, .62, .5))[k](); l = np.clip(c @ np.array([.2, .6, .2], np.float32), 0, 1) ** .75; c = l[..., None] * np.array([.95, .95, .74], np.float32) * .75 + c * .30; c = c + np.random.default_rng(q * 9 + k).normal(0, .03, (330, 400, 1)).astype(np.float32); c[::4] *= .75
        else:
            up = t >= B(30.2) + .05 * (k // 3) + .03 * (k % 3) if i == 13 else False; c = plate('2X', GD, (52, 26, 14)) if up else plate('MON 28' if k % 2 == 0 else 'WED 30', CR, (26, 34, 58)); c = c * (1 + .5 * max(0, 1 - (t - B(30.2) - .05 * (k // 3) - .03 * (k % 3)) / .3)) if up else c
        M_ = cv2.getPerspectiveTransform(np.float32([(6, 6), (394, 6), (394, 324), (6, 324)]), P[k].astype(np.float32)); c = cv2.warpPerspective(c, M_, (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, (P[k] + (P[k] - P[k].mean(0)) * .035).astype(np.int32), 1); m = (m * lit)[..., None]; o = o * (1 - m) + c * m
    glow = cv2.resize(cv2.GaussianBlur(cv2.resize(o, (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), 10), (w, h)); return o + glow * (.10 if i == 2 else .22)
def crop_(im, cx, cy, wd, w, h): ih, iw = im.shape[:2]; k = w / (wd * iw); return cv2.warpAffine(im, np.float32([[k, 0, w / 2 - k * cx * iw], [0, k, h / 2 - k * cy * ih]]), (w, h), flags=cv2.INTER_AREA if k < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def matte(n):
    if n[:2] == 'k:': return np.clip((cv2.resize(cv2.imread(f'{W}/kout/{n[2:]}{min(max(int(CLIP[0] * 30) + 1, 1), 119):04d}.png', -1)[..., 3].astype(np.float32) / 255, (PW + 40, round((PW + 40) * 16 / 9))) - .35) / .4, 0, 1)
    return matte_(n)
@functools.lru_cache(4)
def matte_(n):
    im, _ = M.load(n); a = cv2.imread(f'{W}/matte/{n}.png', -1)[..., 3].astype(np.float32) / 255; a = np.clip((cv2.resize(a, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC) - .35) / .4, 0, 1); h, w = a.shape
    if n == H:                                                                  # the car's window frame is not Hassan: cut along his hair (pixels of the 1152 x 2048 picture)
        P = np.array([(0, 0), (0, 900), (425, 900), (425, 700), (450, 662), (480, 640), (515, 622), (545, 611), (565, 603), (600, 601), (652, 611), (712, 636), (743, 664), (774, 715), (778, 800), (1152, 800), (1152, 0)]) * [w / 1152, h / 2048]; k = np.ones((h, w), np.uint8); cv2.fillPoly(k, [P.astype(np.int32)], 0); a = a * cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.0)
    return a
@functools.lru_cache(2)
def glass():                                                                    # the phone's screen, found by its white
    im, _ = M.load('shot-3a-phone'); h, w = im.shape[:2]; m = np.clip((im.min(2) - .62) / .2, 0, 1); k = np.zeros((h, w), np.float32); k[int(h * .60):int(h * .78), int(w * .36):int(w * .78)] = 1; return m * k
warp = lambda m: cv2.remap(m, M.MAP[0], M.MAP[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def shot(i, t):
    t0 = S[i][0]; t1 = S[i + 1][0]; z = S[i]; a = 1 - bk(t, t0 - TD, t0 + TD) if i and i not in HARD else 0; b = bk(t, t1 - TD, t1 + TD) if i + 1 not in HARD else 0; hh = (1 - bk(t, t0, t0 + .32)) ** 3 if i in HARD else (1 - bk(t, B(FEED[i][0]), B(FEED[i][0]) + .32)) ** 3 * (t >= B(FEED[i][0])) if i in FEED else 0; v = .9 * a ** 2 + .9 * b ** 2; u = t - t0; CLIP[:] = [u + OFF.get(i, 0), i, t]
    if z[1] == 'eyes': return eyes(t)
    if z[1] == 'quad': return quad(t)
    M.S[i] = (z[0], z[1], tuple(q * (1 - (.13 if i not in BIG else 0) * a ** 3 + .05 * hh) for q in z[2]), *z[3:]); o = M.picture(t, i, t1); M.S[i] = z
    if i == 0:
        m = warp(glass()); on = ringing(t); p = (.75 + .35 * np.sin(t * 46)) if on else .10; o = o * (1 - m[..., None] * (1 - min(p, 1))); gl = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (PW // 8, PH // 8), interpolation=cv2.INTER_AREA), (0, 0), 14), (PW, PH)); o = o * (.62 if not on else .80) + gl[..., None] * np.array([.75, .55, 1.0], np.float32) * p * .9
        if on: o = np.roll(o, int(round(2 * np.sin(t * 190))), 1)
    if i == 5: k = osd(PW, PH, 'CAM 02', 'COURT 1', int(t) + 11)[..., None]; o = o * (1 - .85 * k) + .85 * k
    if S[i][1] == H:                                                            # street lights pass over the car
        x = ((t * .62) % 1 * 1.9 - .45) * PW; o = o * (1 + .85 * np.exp(-((M.base()[0] + .35 * M.base()[1] - 300 - x) / 210) ** 2))[..., None] * np.array([.92, 1.0, 1.06], np.float32)
    if S[i][1][0] == 'c' or S[i][1] in FIRST: lu = o.mean(2, keepdims=True); o = lu + (o - lu) * .84       # these six came already graded
    o = np.clip((o - .32) * 1.12 + .30, 0, None) * .94
    if i in FEED and t < B(FEED[i][0]): return tear(feed(o, t, *FEED[i][1:]), t, B(FEED[i][0]) - t)
    if i == 5: o = tear(o, t, t1 - t)
    if hh > 0: o = tear(o * (1 + .5 * hh), t, .10 * (1 - hh)) if i in FEED or i == 6 else o * (1 + .4 * hh)
    if i in BIG:                                                                # the name lives in the picture, so the camera takes it along
        s, px, y, col, who, on = BIG[i]; u = max(t - B(on), 0); _, _, ink, q = N.sprite(s, px, 0., True); e = 1 - (1 - bk(u, .0 if i in FEED or i == 6 else .06, .45 if i in FEED or i == 6 else .95)) ** 4; y = y - PY + (1 - e) * (260 if who else 90)
        m = N.place(ink, 1.0 + .05 * u / (t1 - t0), CW / 2, 0, y)[:PH]; 
        if m.shape[0] < PH: m = np.pad(m, ((0, PH - m.shape[0]), (0, 0)))
        m = np.clip(m, 0, 1) * sm(bk(u, .02, .30 if who else .16 if i in FEED or i == 6 else .6)); front = warp(matte(who)) if who else 0
        lo = cv2.resize(m, (PW // 4, PH // 4), interpolation=cv2.INTER_AREA); sh = cv2.resize(cv2.GaussianBlur(lo, (0, 0), 9), (PW, PH)); o = o * (1 - (.45 if who else .75) * sh * (1 - front))[..., None]
        C = np.array(col[::-1], np.float32) / 255; xx = np.arange(PW, dtype=np.float32); sw = np.exp(-((xx - (-250 + 1100 * (u - .5))) / 120) ** 2) * .4; C = C * (1 - sw[:, None]) + sw[:, None]
        if who: edge = cv2.GaussianBlur(cv2.resize(front, (PW // 2, PH // 2)), (0, 0), 7); C = C[None] * (1 - .55 * cv2.resize(edge, (PW, PH)))[..., None]      # the player's shadow falls on the letters
        k = (m * (1 - front))[..., None]; o = o * (1 - k) + C * k
    if b > 0 or v > .02:
        k0 = 1 + .34 * b ** 3; w = .30 * v; acc = 0
        for q in range(13): k = k0 * (1 + w * q / 12); acc = acc + cv2.warpAffine(o, np.float32([[k, 0, PW / 2 * (1 - k)], [0, k, PH * .42 * (1 - k)]]), (PW, PH), borderMode=cv2.BORDER_REFLECT)
        o = acc / 13
    return o
@functools.lru_cache(16)
def osd(w, h, cam, place, sec):
    """what a security camera prints on its picture"""
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); k = w / 1080; m = int(70 * k); top = int(230 * k) if w == PW else int(46 * k); f = M.font(max(20, int(40 * k)) if w == PW else 25, 700, 100); q = int(70 * k) if w == PW else 34
    for x, y, sx, sy in ((m, top, 1, 1), (w - m, top, -1, 1), (m, h - (int(430 * k) if w == PW else m), 1, -1), (w - m, h - (int(430 * k) if w == PW else m), -1, -1)): d.line([(x, y + sy * q), (x, y), (x + sx * q, y)], fill=230, width=max(3, int(5 * k)))
    d.text((m + 24, top + 20), cam, font=f, fill=255); d.text((m + 24, top + 20 + f.size * 1.25), place, font=f, fill=200)
    if w == PW: d.text((w - m - 24, top + 20), f'21:47:{sec:02d}', font=f, fill=255, anchor='ra')
    return np.asarray(im, np.float32) / 255
def feed(o, t, cam, place, live=0.):
    h, w = o.shape[:2]; l = np.clip(o @ np.array([.2, .6, .2], np.float32), 0, 1) ** .72; rn = np.random.default_rng(int(t * 24) + w + len(place)); n = cv2.resize(rn.normal(0, 1, (h // 3, w // 3)).astype(np.float32), (w, h))
    c = cv2.GaussianBlur(l, (0, 0), 1.6); yy = np.arange(h, dtype=np.float32); c = (c - .5) * 1.25 + .5 + n * .055; c *= (.80 + .20 * np.sin(yy * 2 * np.pi / 5))[:, None] * (1 + .10 * np.exp(-((yy - (t * .45 % 1.2) * h) / (h * .05)) ** 2))[:, None]
    c = np.clip(c, 0, 1)[..., None] * np.array([1.0, .98, .72], np.float32) * .95 + np.array([.05, .035, .01], np.float32); c = c * (1 - live) + o * live; k = osd(w, h, cam, place, int(t) + 11)[..., None]; c = c * (1 - .85 * k) + .85 * k * np.array([.92, 1, .95], np.float32)
    if t % 1 < .6: cv2.circle(c, (w - int(w * .09) - 24, int(320 if w == PW else 62)), 13 if w == PW else 9, (.15, .12, 1.0), -1, cv2.LINE_AA)
    return c
def tear(o, t, left):
    """the signal breaks for a tenth of a second on either side of the change"""
    if left > .10: return o
    rn = np.random.default_rng(int(t * 30)); o = o.copy(); y = 0; h = o.shape[0]; k = 1 - left / .10
    while y < h: b = int(rn.integers(24, 190)); o[y:y + b] = np.roll(o[y:y + b], int(rn.normal(0, 70 * k)), 1); y += b
    return o * (1 + .25 * k)
def crop(n, cx, cy, wd, w, h):
    im, _ = M.load(n); ih, iw = im.shape[:2]; ww = wd * iw; k = w / ww; return cv2.warpAffine(im, np.float32([[k, 0, w / 2 - k * cx * iw], [0, k, h / 2 - k * cy * ih]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def eyes(t):
    """They are coming for you: three pairs of eyes, second to fourth"""
    o = np.zeros((PH, PW, 3), np.float32); h = 480; u = t - B(10)
    for k, (n, cx, cy, at) in enumerate((('c2-locker', .515, .527, 10.0), ('c3-parking', .505, .522, 10.6), ('c4-vault', .520, .527, 11.2))):
        e = 1 - (1 - bk(t, B(at), B(at) + .26)) ** 4
        if e <= 0: continue
        c = crop(n, cx + .012 * (u - .6) * (1 if k % 2 else -1), cy, .335 - .02 * u, PW, h); c = c + (c - cv2.GaussianBlur(c, (0, 0), 3)) * .6; lu = c.mean(2, keepdims=True); c = lu + (c - lu) * .9; c = np.clip((c - .02) * 1.05, 0, None) * (1 + .5 * (1 - bk(t, B(at), B(at) + .3)) ** 2); xx = np.linspace(-1, 1, PW, dtype=np.float32); c = c * (1 - .35 * xx ** 2)[:, None]
        x = int((1 - e) * PW * (1 if k % 2 else -1)); y = k * (h + 12); c = cv2.warpAffine(c, np.float32([[1, 0, x], [0, 1, 0]]), (PW, h)); o[y:y + h] = c
    return o
TICK = np.cumsum([0, .30, .26, .22, .19, .16, .14, .13, .13]); TICK = B(34.15) + TICK * (B(36.2) - B(34.15)) / TICK[-1]      # it speeds up but GLOWS from screen to screen: never a strobe
def quad(t):
    """Only one gets away: four screens, the light runs between them and never lands"""
    o = np.zeros((PH, PW, 3), np.float32); w, h = 534, 954; u = t - B(34); dead = bk(t, B(36.2), B(36.2) + .30)
    for k, (n, cx, cy, wd, cam, who) in enumerate((('ep07-p_mptqpbkf_p7qv5', .56, .52, .60, 'CAM 01', 'HASSAN'), (A, .53, .38, .62, 'CAM 02', 'AAMIR'), (Q, .47, .36, .60, 'CAM 03', 'QUSAI'), (L, .46, .36, .60, 'CAM 04', 'ALMUNTASER'))):
        c = crop(n, cx, cy, wd * (1 - .05 * u), w, h); hot = max([float(np.exp(-max(t - q - .10, 0) / .11) * bk(t, q - .05, q + .05)) for i, q in enumerate(TICK[:-1]) if [0, 1, 3, 2][i % 4] == k and t > q - .05] or [0.])
        c = feed(c, t + k * .17, cam, who, .92 * hot) * (.74 + .34 * hot)
        if hot > .02: fr = c.copy(); cv2.rectangle(fr, (4, 4), (w - 5, h - 5), (.29, .76, 1.0), 10); c = c * (1 - hot) + fr * hot
        if dead > 0:
            st = np.random.default_rng(int(t * 10) * 9 + k).random((h // 4, w // 4, 1)).astype(np.float32); st = cv2.resize(st, (w, h), interpolation=cv2.INTER_NEAREST)[..., None] * .28; gone = dead * 4 > k; c = st * (1 - dead) if gone else c
        o[(k // 2) * (h + 12):(k // 2) * (h + 12) + h, (k % 2) * (w + 12):(k % 2) * (w + 12) + w] = c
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
        i = max(k for k, s in enumerate(S) if t >= s[0]); near = [k for k in range(1, len(S)) if k not in HARD and abs(t - S[k][0]) < TD]
        if near:
            k = near[0]; f = sm(bk(t, S[k][0] - TD * .22, S[k][0] + TD * .22)); o = shot(k - 1, t) * (1 - f); o = (o + (shot(k, t) * f if S[k][1] else 0)) * (1 - .72 * max(0, 1 - abs(t - S[k][0]) / (TD * .8)) ** 1.3)
        else: o = shot(i, t)
        o = o * (1 - .93 * sm(bk(t, STOP - .05, STOP + .22)) * (1 - bk(t, D0 - .1, D0 + .1))) * sm(bk(t, 0, .25))
    elif t >= STING:                                                            # one more call
        M.S[0] = S[0]; u = t - STING; o = sting(t); o = o * sm(bk(u, 0, .5)) * (1 - sm(bk(t, DUR - .45, DUR - .08)))
    if o is not None:
        o = embers(o, t, .35 if t < B(8) or t > STING else .6); r = np.ones(PH, np.float32); r = np.interp(np.arange(PH) / PH, [.64, .78, 1], [1, .40, .10]).astype(np.float32); full[PY:PY + PH] = o * (r[:, None, None] if not B(10) <= t < B(12) and not B(34) <= t < STOP else 1)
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
    for k in (13.9, 20.5, 24.7): hit(2919, B(k), .30, 2)
    for k in (17.3, 22.0, 26.3, 30.2): hit(2908, B(k), .26, 1.6)
    def hiss(at, ln, gn): x = np.random.default_rng(5).normal(0, 1, (int(ln * SR), 2)).astype(np.float32); x = x - cv2.blur(x, (1, 9)); put(x, at, gn, .004, .03)      # the signal tearing
    for k in (13.9, 20.5, 24.7): hiss(B(k) - .10, .20, .05)
    for k in (10, 10.6, 11.2): hit(166, B(k), .22, .8)
    for k in TICK[:-1]: hit(498, k, .12, .10)
    hiss(B(36.2), .32, .07)
    rise(790, STOP, .34); rise(784, D0, .22); hit(2901, D0, .50, 2); hit(2919, B(40.6), .42, 1.8); hit(2902, END, .50, 4)
    # the voices: heard down the line, in his car, or in the caller's own office; the music steps back under them
    heard = {'line': 'highpass=f=210,lowpass=f=4200,acompressor=threshold=0.12:ratio=2:attack=6:release=120', 'car': 'highpass=f=90,acompressor=threshold=0.15:ratio=2,aecho=0.9:0.5:11|19:0.16|0.10', 'room': 'highpass=f=60,bass=g=3:f=120,acompressor=threshold=0.15:ratio=2,aecho=0.9:0.6:47|83|139:0.14|0.10|0.06'}
    def masked(src, af):
        """the voice changer: the voice pushed down, a second one an octave-ish under it, and a buzz riding on both"""
        a_, b_, c_ = (rd(src, f'rubberband=pitch={q}:formant=shifted').mean(1) for q in (.76, .55, 1.0)); n = min(len(a_), len(b_), len(c_)); t = np.arange(n) / SR; x = a_[:n] + .32 * b_[:n] + .22 * c_[:n]; x = x * (.82 + .18 * np.sign(np.sin(2 * np.pi * 58 * t))); d = int(.011 * SR); x[d:] += .28 * x[:-d].copy()
        x = np.tanh(x / (np.abs(x).max() + 1e-6) * 2.2) * .5; tmp = f'{F}-m.wav'
        with wave.open(tmp, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype('<i2').tobytes())
        return rd(tmp, 'lowpass=f=6500,' + af).mean(1)
    vo = np.zeros(n_ + SR, np.float32); duck = np.zeros(n_ + SR, np.float32)
    for v in VO:
        src = f'{W}/sfx/{v[4]}.mp3'; x = masked(src, heard[v[3]]) if v[4] == C else rd(src, heard[v[3]]).mean(1); at = int(B(v[0]) * SR); y = []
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
    if arg[:1] == ['sheet']: ns = [int(B(x) * FPS) for x in (5.7, 6.6, 7.6, 13.6, 13.95, 30.3, 30.6, 31.5)]
    elif len(arg) > 1: ns = list(range(int(float(arg[0]) * FPS), int(float(arg[1]) * FPS)))
    else: ns = list(range(tot))
    with Pool(4) as p: p.map(frame, ns, chunksize=1 if len(ns) < 60 else 6)
    if arg:
        o = Image.new('RGB', (8 * 245, -(-len(ns) // 8) * 436))
        for k, n in enumerate(ns): o.paste(Image.open(f'{F}/{n:04d}.jpg').resize((245, 436), Image.LANCZOS), (k % 8 * 245, k // 8 * 436))
        o.save(f'{W}/sheetc.jpg')
    print(len(ns), 'frames')
