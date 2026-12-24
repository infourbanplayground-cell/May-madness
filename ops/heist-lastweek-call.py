#!/usr/bin/env python3.13
"""THE LAST WEEK · THE CALL (30 s). Owner, 24 Dec, on the smooth 20 s cut: "think about how to
make it more interesting, you can go up to 30". So it has a STORY: the film is one phone call.
A phone rings in the locker room; an unknown caller asks who is still in it; every answer is a
player, and says what the painting shows. The big names stand BEHIND the players (ISNet matte,
carried by the camera's own map) and rise out from behind them. Two voices: the caller is cream,
the answer is gold, one word at a time. After the logo the phone rings once more.
Sets, lens, rush and sprites come from heist-lastweek-film.py and heist-lastweek-20.py.
  python3.13 ops/heist-cutouts.py <isnet.onnx> <work>/loot <work>/matte <the four ids>
  python3.13 ops/heist-lastweek-call.py <work> [sheet | <t0> <t1> | mix out.mp4]
ep02-headroom = that painting with 78 px of its own sky mirrored on top (loot, dep, matte), so the name has room.
<work>/sfx/p1357.mp3 = Mixkit "Old telephone ring"."""
import sys, os, functools, importlib.util, subprocess, wave
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw
sp = importlib.util.spec_from_file_location('l20', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heist-lastweek-20.py'))
N = importlib.util.module_from_spec(sp); sp.loader.exec_module(N); M = N.M
W, ROOT, CW, CH, BT, FPS, bk, embers = N.W, N.ROOT, 1080, 1920, N.BT, 30, N.bk, N.embers
M.PH = N.PH = PH = 1480; M.PY = N.PY = PY = 220; PW = 1080; M.base.cache_clear(); F = f'{W}/fc'
B = lambda n: n * BT
STOP, D0, END, STING, DUR = B(31), B(34), B(40), B(47), 29.9; TD = .24; sm = lambda v: v * v * (3 - 2 * v)
H, A, Q, L = 'ep07-p_mptqpbkf_p7qv5', 'ep01-p_mqf8rb1i_seau4', 'ep02-headroom', 'ep05-p_mptqpbkf_q9xn7'
# beat, picture, zoom, centre from, to, dolly, slide, focus, police, haze
R = [(0, 'shot-3a-phone', (1.12, 1.42), (.5, .5), (.54, .60), (0, .24), (-10, 10), .55, 0, .4),
     (4, 'shot-3b-call', (1.10, 1.32), (.5, .46), (.5, .34), (0, .26), (-14, 14), .6, 0, .5),
     (8, H, (1.06, 1.20), (.52, .48), (.52, .46), (0, .24), (-14, 14), .5, .35, .5),
     (12, A, (1.06, 1.20), (.5, .48), (.5, .43), (0, .24), (-14, 14), .6, .2, .5),
     (16, Q, (1.05, 1.16), (.5, .45), (.5, .42), (0, .22), (-14, 14), .6, .2, .5),
     (20, L, (1.06, 1.20), (.5, .47), (.5, .43), (0, .24), (-14, 14), .55, .2, .5),
     (24, 'shot-2-plan', (1.10, 1.32), (.5, .42), (.48, .46), (0, .28), (-14, 14), .55, 0, .3),
     (28, 'ep07-final', (1.10, 1.34), (.5, .5), (.5, .42), (0, .36), (-8, 8), .5, .8, .6),
     (34, 'shot-6-ask', (1.12, 1.26), (.5, .5), (.5, .47), (0, .24), (-14, 14), .3, .2, .5),
     (37, 'ep05-final', (1.10, 1.22), (.5, .46), (.5, .42), (0, .24), (-14, 14), .3, .2, .6),
     (40, None, 0, 0, 0, 0, 0, 0, 0, 0)]
M.S = S = [(B(r[0]), *r[1:]) for r in R]
CR, GD, DM = N.CR, N.GD, N.DM; g = lambda n: M.gap(n)
# shot, name, screen y, colour: stands behind whoever is in that picture
BIG = {2: ('HASSAN', 480, CR, H), 3: ('AAMIR', 338, CR, A), 4: ('QUSAI', 336, CR, Q), 5: ('ALMUNTASER', 405, CR, L), 8: ('NO WAY BACK', 470, CR, None), 9: ('THE BIG SCORE', 400, CR, None)}
# beats in, out, words, voice
SAY = [(1, 3.8, 'Unknown caller', DM), (4.3, 6, 'Two nights left.', CR), (6.1, 7.8, 'Who’s still in it?', CR),
       (9, 11.8, 'First place. Already celebrating.', GD), (13, 15.8, f'{g("Aamir Al Saadi")} behind. And smiling.', GD), (17, 19.8, f'{g("Qusai")} behind. Already packed.', GD), (21, 23.8, f'{g("AlMuntaser")} behind. Sitting on the vault.', GD),
       (24.3, 25.9, 'What’s the catch?', CR), (26, 27.8, 'Both nights. Double points.', GD), (28.4, 30.95, 'So who gets away with it?', CR), (32, 33.8, 'Only one.', GD),
       (34.7, 36.8, 'EP.08 · Mon 28 Dec', GD), (37.7, 39.8, 'EP.09 · Wed 30 Dec', GD), (48.3, 51.1, 'See you Monday.', CR)]
RING = [(B(.4), B(2.0)), (B(2.5), B(3.8)), (B(47.6), B(49.0))]
ringing = lambda t: any(a <= t < z for a, z in RING)
@functools.lru_cache(4)
def matte(n):
    im, _ = M.load(n); a = cv2.imread(f'{W}/matte/{n}.png', -1)[..., 3].astype(np.float32) / 255; return np.clip((cv2.resize(a, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC) - .35) / .4, 0, 1)
@functools.lru_cache(2)
def glass():                                                                    # the phone's screen, found by its white
    im, _ = M.load('shot-3a-phone'); h, w = im.shape[:2]; m = np.clip((im.min(2) - .62) / .2, 0, 1); k = np.zeros((h, w), np.float32); k[int(h * .60):int(h * .78), int(w * .36):int(w * .78)] = 1; return m * k
warp = lambda m: cv2.remap(m, M.MAP[0], M.MAP[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def shot(i, t):
    t0 = S[i][0]; t1 = S[i + 1][0]; z = S[i]; a = 1 - bk(t, t0 - TD, t0 + TD) if i else 0; b = bk(t, t1 - TD, t1 + TD); v = .9 * a ** 2 + .9 * b ** 2; u = t - t0
    M.S[i] = (z[0], z[1], tuple(q * (1 - (.13 if i not in BIG else 0) * a ** 3) for q in z[2]), *z[3:]); o = M.picture(t, i, t1); M.S[i] = z
    if i == 0:
        m = warp(glass()); on = ringing(t); p = (.75 + .35 * np.sin(t * 46)) if on else .10; o = o * (1 - m[..., None] * (1 - min(p, 1))); gl = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (PW // 8, PH // 8), interpolation=cv2.INTER_AREA), (0, 0), 14), (PW, PH)); o = o * (.62 if not on else .80) + gl[..., None] * np.array([.75, .55, 1.0], np.float32) * p * .9
        if on: o = np.roll(o, int(round(2 * np.sin(t * 190))), 1)
    o = np.clip((o - .32) * 1.12 + .30, 0, None) * .94
    if i in BIG:                                                                # the name lives in the picture, so the camera takes it along
        s, y, col, who = BIG[i]; _, _, ink, q = N.sprite(s, 285 if who else 330, 0., True); e = 1 - (1 - bk(u, .06, .95)) ** 4; y = y - PY + (1 - e) * (300 if who else 90)
        m = N.place(ink, 1.0 + .035 * u, CW / 2, 0, y)[:PH]; 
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
    if sum(wd) + sp_ * (len(ws) - 1) > 940 * 2: c = next(i for i, w in enumerate(ws) if w.endswith('.')) + 1; rows = [list(range(c)), list(range(c, len(ws)))]
    hh = int(px * 2 * 1.3); out = []
    for r, ids in enumerate(rows):
        x = CW - (sum(wd[i] for i in ids) + sp_ * (len(ids) - 1)) / 2
        for i in ids: im = Image.new('L', (CW * 2, hh * len(rows)), 0); ImageDraw.Draw(im).text((x, hh * (r + .5)), ws[i], font=f, fill=255, anchor='lm'); out.append(np.asarray(im, np.float32) / 255); x += wd[i] + sp_
    return out
def say(full, t):
    for a, z, s, col in SAY:
        a, z = B(a), B(z)
        if not a <= t < z + .12: continue
        px, y = (118, 960) if s == 'Only one.' else (46, 1560) if s == 'Unknown caller' else (70, 1560); ink = line(s, px); m = np.zeros((CH, CW), np.float32); d = 0
        for w, word in zip(ink, s.split(' ')):
            e = 1 - (1 - bk(t - a, d, d + .30)) ** 3; d += .13 + (.24 if word.endswith('.') else 0)
            if e > 0: m = np.maximum(m, N.place(w, 1, CW / 2, 0, y + 16 * (1 - e)) * e)
        m = np.clip(m, 0, 1) * (1 - sm(bk(t, z - .08, z + .12))); sh = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), (0, 0), 6), (CW, CH)); full = full * (1 - np.clip(sh * 1.2, 0, .8))[..., None]; m = m[..., None]; full = full * (1 - m) + np.array(col[::-1], np.float32) / 255 * m
    return full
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
        o = embers(o, t, .35 if t < B(8) or t > STING else .6); r = np.ones(PH, np.float32); f0 = int(PH * .66); r[f0:] = np.linspace(1, .16, PH - f0); full[PY:PY + PH] = o * r[:, None, None]
    logo = END - .02 <= t < B(46.6)
    if logo: full += embers(np.zeros_like(full), t, .5) * bk(t, END, END + .6) * (1 - bk(t, B(45.8), B(46.5)))
    full += np.random.default_rng(n).normal(0, .016, (CH // 2, CW // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32) * (.35 + full.mean(2, keepdims=True))
    if logo:
        u = t - END; X = np.asarray(Image.open(f'{ROOT}/brand/heist/heist-logo.png').convert('RGBA'), np.float32) / 255; X = X.copy(); X[..., :3] *= X[..., 3:]; k = 780 / X.shape[1] * (1 + .012 * u + .10 * (1 - bk(u, 0, .8)) ** 4)
        P = cv2.warpAffine(X, np.float32([[k, 0, CW / 2 - k * X.shape[1] / 2], [0, k, 790 - k * X.shape[0] / 2]]), (CW, CH), flags=cv2.INTER_AREA) * sm(bk(u, .06, .5)); hot = .6 * (1 - bk(u, .2, 1.1)) ** 2
        gl = cv2.resize(cv2.GaussianBlur(cv2.resize(P[..., :3], (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), (0, 0), 12), (CW, CH))[..., ::-1]; full = full * (1 - P[..., 3:]) + P[..., 2::-1] * (1 + .6 * hot) + gl * (.35 + 1.1 * hot)
        N.TX = [(40.8, 60, 'THE LAST WEEK', 124, 1210, GD, .02, 'sub'), (41.3, 60, 'DOUBLE POINTS BOTH NIGHTS', 58, 1340, CR, .04, 'sub'), (41.8, 60, 'HEIST.URBANPADEL.OM', 50, 1440, DM, .08, 'sub')]; N.DUR = 99; full = N.words(full, t); full = full * (1 - sm(bk(t, B(45.6), B(46.5))))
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
    T = rd(f'{W}/mus/76.mp3'); x = T[int((20.62 - 8 * BT) * SR):int((20.62 + 23 * BT + .05) * SR)].copy(); tt = np.arange(len(x)) / SR / BT      # unbroken from the ring to the stop
    put(x * np.interp(tt, [0, 4, 7.9, 8, 16, 24, 31], [.22, .45, .72, 1.0, 1.05, 1.1, 1.15])[:, None].astype(np.float32), 0, 1, 1.0, .06)
    put(T[int((92.50 - 6 * BT) * SR):int(98.2 * SR)].copy(), D0, 1.12, .004, 1.6)                                                                  # its own last bars, the final chord on the logo
    @functools.lru_cache(40)
    def fx(k): x = rd(f'{W}/sfx/{k}.mp3'); return x / (np.abs(x).max() + 1e-6)
    def env(x): e = np.abs(x).max(1); m = len(e) // 480; return e[:m * 480].reshape(m, 480).max(1)
    def hit(k, at, gn, ln=4): x = fx(k); e = env(x); a = int(np.argmax(e > .6 * e.max())); st = max(0, a * 480 - int(.12 * SR)); put(x[st:st + int(ln * SR)].copy(), at - (a * 480 - st) / SR, gn, .01, .4)
    def rise(k, end, gn): x = fx(k); e = env(x); z = (len(e) - int(np.argmax(e[::-1] > .3 * e.max()))) * 480; put(x[:z].copy(), end - z / SR, gn, .05, .03)
    ring = rd(f'{W}/sfx/p1357.mp3', 'highpass=f=350,lowpass=f=3800,aecho=0.8:0.6:60|130:0.25|0.18'); ring /= np.abs(ring).max()
    for a, z in RING: put(ring[:int((z - a) * SR)].copy(), a, .20, .01, .15)
    hit(498, B(4), .22, 1.2); rise(790, B(8) - .02, .36); hit(2908, B(8), .48, 3)
    for k in (12, 16, 20): hit(2919, B(k), .38, 2.2)
    for k in (8, 12, 16, 20, 24, 28, 37): hit(166, B(k) - .06, .20, 1)
    hit(2919, B(26), .42, 2); rise(790, STOP, .40); hit(498, B(32), .42, 1.6); rise(784, D0, .22); hit(2901, D0, .52, 2); hit(2919, B(37), .42, 1.8); hit(2902, END, .52, 4); hit(498, B(50.6), .30, 1)
    mix[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]; mix[:] = np.tanh(mix * 1.05)
    with wave.open(f'{F}.wav', 'w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype('<i2').tobytes())
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{F}.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; G = -14.5 - float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{F}.wav', '-af', f'volume={G:.2f}dB,alimiter=limit=0.84:level=false', '-ar', '48000', f'{F}-2.wav'], check=True)
def movie(dst): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{F}/%04d.jpg', '-i', f'{F}-2.wav', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '11M', '-maxrate', '17M', '-bufsize', '22M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', dst], check=True)
if __name__ == '__main__':
    os.makedirs(F, exist_ok=True); arg = sys.argv[2:]; tot = int(DUR * FPS)
    if arg[:1] == ['sound']: sound(); sys.exit()
    if arg[:1] == ['mix']: movie(arg[1]); sys.exit()
    if arg[:1] == ['sheet']: ns = [int(B(x) * FPS) for x in (1.5, 2.2, 5.5, 7.5, 8.4, 9.4, 11.5, 12.5, 14.9, 16.5, 19.4, 20.5, 23.4, 25.5, 27.5, 30.5, 32.8, 35.8, 38.9, 41, 44, 48.3, 50)]
    elif len(arg) > 1: ns = list(range(int(float(arg[0]) * FPS), int(float(arg[1]) * FPS)))
    else: ns = list(range(tot))
    with Pool(4) as p: p.map(frame, ns, chunksize=1 if len(ns) < 60 else 6)
    if arg:
        o = Image.new('RGB', (8 * 245, -(-len(ns) // 8) * 436))
        for k, n in enumerate(ns): o.paste(Image.open(f'{F}/{n:04d}.jpg').resize((245, 436), Image.LANCZOS), (k % 8 * 245, k // 8 * 436))
        o.save(f'{W}/sheetc.jpg')
    print(len(ns), 'frames')
