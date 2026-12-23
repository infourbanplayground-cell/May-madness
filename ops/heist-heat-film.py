#!/usr/bin/env python3.13
"""THE HEAT: tonight's quarter-finals through a heat camera (EP.07, 23 Dec 2026).
Real club footage and the players' own portraits in thermal colours; the score
lands, the winners burn through into full colour and the losers go cold.
  python3.13 ops/heist-heat-film.py <work dir> [still]     about 2 min on 4 cores
Work dir holds state.json (live /state), p/<id>.jpg, bg/NNN.jpg. Pairs and scores
are read from the night's bracket; refuses unless all four quarters are decided."""
import sys, os, json, wave, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = sys.argv[1]; STILL = len(sys.argv) > 2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
st = json.load(open(f'{W}/state.json')); st = st.get('state', st)
N = next(s for s in st['sessions'] if s['date'] == '2026-12-23')
P = {p['id']: p['name'] for p in st['players']}; T = {t['id']: t for t in N['teams']}
SHORT = {'Khamis Q': 'KHAMIS', 'Omer Al Rusheidi': 'OMER', 'AlMuntaser': 'ALMUNTASER', 'Zak S': 'ZAK'}
nm = lambda i: SHORT.get(P[i], P[i].split()[0].upper())
pair = lambda t: (T[t]['p1Id'], T[t]['p2Id'])
label = lambda t: ' & '.join(nm(i) for i in pair(t))
qf = {m['slot']: m for m in N['bracket']['qf']}
assert len(qf) == 4 and all(m.get('winner') for m in qf.values()), 'quarters not finished'
def res(m):
    a, b = m['team1Id'], m['team2Id']; x, y = m['score']['t1'], m['score']['t2']
    return (a, b, x, y) if m['winner'] == 'team1' else (b, a, y, x)
TAG = {1: 'BY TWO GAMES', 3: 'NO WAY PAST', 4: 'NOT A SINGLE GAME LOST', 2: 'AAMIR CAME IN AT No.1. HE IS OUT.'}
ORDER = [1, 3, 4, 2]
FPS, CW, CH = 30, 1080, 1920
IN, Q, OUT = 2.6, 2.6, 3.6
CUT = [0] + [IN + Q * k for k in range(4)] + [IN + Q * 4]; DUR = IN + Q * 4 + OUT
def font(px, w=900, wd=72):
    f = ImageFont.truetype(f'{W}/archivo.ttf', px); ax = f.get_variation_axes(); v = []
    for a in ax:
        n = a['name']; n = (n.decode() if isinstance(n, bytes) else n).lower()
        v.append(min(max(w if 'weight' in n else wd, a['minimum']), a['maximum']))
    f.set_variation_by_axes(v); return f
def ramp(stops):
    x = np.arange(256) / 255; s = np.array([a for a, _ in stops]); c = np.array([b for _, b in stops], float)
    return np.stack([np.interp(x, s, c[:, k]) for k in range(3)], 1).astype(np.uint8)
HOT = ramp([(0, (8, 4, 32)), (.22, (66, 10, 104)), (.42, (165, 28, 96)), (.6, (232, 84, 42)), (.8, (255, 178, 40)), (1, (255, 250, 200))])
COLD = ramp([(0, (3, 8, 20)), (.4, (14, 40, 78)), (.75, (48, 104, 150)), (1, (150, 200, 226))])
def therm(im, r):
    g = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(1.6)), float)
    lo, hi = np.percentile(g, (2, 98)); return Image.fromarray(r[np.clip((g - lo) / (hi - lo) * 255, 0, 255).astype(np.uint8)])
BH = 700; OV = 1.10
def block(t):
    o = Image.new('RGB', (int(CW * OV), int(BH * OV)))
    w, h = o.width // 2, o.height
    for k, i in enumerate(pair(t)):
        im = Image.open(f'{W}/p/{i}.jpg').convert('RGB'); s = max(w / im.width, h / 1080)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x = (im.width - w) // 2
        o.paste(im.crop((x, 0, x + w, h)), (k * w, 0))
    return o
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def push(im, u, d=1):
    z = 1 + .07 * (u if d > 0 else 1 - u); w, h = im.width / (OV * z / 1.0), im.height / (OV * z)
    w, h = min(w, im.width), min(h, im.height); x, y = (im.width - w) / 2, (im.height - h) * .3
    return im.resize((CW, BH), Image.BILINEAR, box=(x, y, x + w, y + h))
def text(d, s, y, px, col=(246, 234, 211), a=1, maxw=960, w=900, wd=72, x=CW // 2):
    f = font(px, w, wd)
    while d.textlength(s, font=f) > maxw: px -= 4; f = font(px, w, wd)
    d.text((x + 3, y + 5), s, font=f, fill=(0, 0, 0, int(190 * a)), anchor='mm'); d.text((x, y), s, font=f, fill=(*col, int(255 * a)), anchor='mm')
def lay(im, fn):
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(o), o); im.paste(o, (0, 0), o); return im
YEL = (255, 178, 40)
D = {}
def init():
    for s, m in qf.items():
        a, b, x, y = res(m); A, B = block(a), block(b)
        D[s] = (A, therm(A, HOT), B, therm(B, HOT), therm(B, COLD))
    L = Image.open(f'{ROOT}/brand/heist/heist-logo.png').convert('RGBA'); L.thumbnail((560, 400)); D['logo'] = L
    yy = np.linspace(-1, 1, CH)[:, None]; xx = np.linspace(-1, 1, CW)[None]
    D['vig'] = np.clip(1.12 - .42 * (xx ** 2 * .7 + yy ** 2), 0, 1)[..., None]
def club(t):
    n = len(os.listdir(f'{W}/bg')); k = int(t * FPS) % (2 * n - 2); k = k if k < n else 2 * n - 2 - k
    return therm(Image.open(f'{W}/bg/{k + 1:03d}.jpg'), HOT)
def frame(n):
    t = n / FPS; sc = max(i for i, c in enumerate(CUT) if t >= c); u = t - CUT[sc]
    if sc == 0:
        im = Image.blend(club(t), Image.new('RGB', (CW, CH)), .30)
        def f(d, o):
            a = ease(u / .5); L = D['logo']; o.alpha_composite(L, ((CW - L.width) // 2, 210))
            text(d, 'THE HEAT', 900, 300, YEL, a, 1000)
            if u > .9: text(d, '16 PAIRS WALKED IN', 1110, 104, a=ease((u - .9) / .3))
            if u > 1.5: text(d, 'QUARTER-FINALS', 1240, 104, a=ease((u - 1.5) / .3))
            text(d, 'URBAN PLAYGROUND  ·  EP.07', 1640, 46, w=700, wd=100, a=a)
        lay(im, f)
    elif sc <= 4:
        s = ORDER[sc - 1]; a, b, x, y = res(qf[s]); A, Ah, B, Bh, Bc = D[s]; v = u / Q; hit = .85; r = ease((u - hit) / .55)
        im = Image.new('RGB', (CW, CH), (6, 5, 18)); ty, by = 220, 980
        ah = push(Ah, v); 
        if r > 0:
            cut = int(BH * r); ac = push(A, v); ah.paste(ac.crop((0, 0, CW, cut)), (0, 0))
            if r < 1: ImageDraw.Draw(ah).rectangle((0, cut - 5, CW, cut + 5), fill=(255, 244, 190))
        im.paste(ah, (0, ty)); bh = push(Bh, v, -1)
        if r > 0: bh = Image.blend(bh, push(Bc, v, -1), r)
        im.paste(bh, (0, by))
        def f(d, o):
            for y0, up in ((ty + BH, 1), (by + BH, 1)):
                for k in range(210): d.line((0, y0 - k, CW, y0 - k), fill=(6, 5, 18, int(225 * (1 - k / 210))))
            text(d, label(a), ty + BH - 128, 112, YEL if r > 0 else (246, 234, 211)); text(d, label(b), by + BH - 62, 112, (246, 234, 211) if r <= 0 else (150, 190, 215))
            text(d, 'MUSCAT HEIST  ·  EP.07  ·  QUARTER-FINAL', 178, 40, w=700, wd=100)
            d.rectangle((0, ty + BH - 6, CW, by + 6), fill=(6, 5, 18, 255))
            if u < hit: text(d, 'VS', 950, 76)
            if u >= hit:
                k = 1 + .5 * (1 - ease((u - hit) / .22)); px = int(210 * k)
                d.rounded_rectangle((330, 850, 750, 1050), 30, fill=(6, 5, 18, 255), outline=(*YEL, 255), width=5)
                text(d, f'{x}–{y}', 952, px, YEL)
            if u > hit + .45: text(d, TAG[s], 1728, 60, a=ease((u - hit - .45) / .25), w=800, wd=90)
        lay(im, f)
    else:
        im = Image.blend(club(t), Image.new('RGB', (CW, CH)), .62)
        W_ = {s: res(qf[s])[0] for s in qf}
        def f(d, o):
            text(d, 'FOUR PAIRS LEFT', 260, 170, YEL, ease(u / .35), 1000); 
            for k, (p, q) in enumerate(((1, 2), (3, 4))):
                y0 = 380 + k * 590; e = ease((u - .35 - k * .35) / .4)
                if e <= 0: continue
                for h, s in enumerate((p, q)):
                    im2 = D[s][0].resize((470, 331)); m = Image.new('L', im2.size, int(255 * e)); o.paste(im2, (50 + h * 510, y0), m)
                    text(d, label(W_[s]), y0 + 385, 66, a=e, maxw=460, x=285 + h * 510)
                d.ellipse((490, y0 + 115, 590, y0 + 215), fill=(6, 5, 18, int(255 * e))); text(d, 'VS', y0 + 165, 60, YEL, e)
                text(d, f'SEMI-FINAL {k + 1}', y0 + 460, 48, YEL, e, w=700, wd=100)
            if u > 1.3: text(d, 'LIVE NOW  ·  HEIST.URBANPADEL.OM', 1560, 62, a=ease((u - 1.3) / .3), w=800, wd=90)
            text(d, 'URBAN PLAYGROUND', 1650, 50, w=700, wd=110)
        lay(im, f)
    a = np.asarray(im, float) * D['vig']; rng = np.random.default_rng(n); a += rng.normal(0, 5, (CH // 2, CW // 2, 1)).repeat(2, 0).repeat(2, 1)
    fl = max(0, 1 - abs(u - (.85 if 1 <= sc <= 4 else 0)) / .1) * .35 if u >= (.85 if 1 <= sc <= 4 else 0) else 0
    Image.fromarray(np.clip(a + fl * 255 * np.array([1, .75, .4]), 0, 255).astype(np.uint8)).save(f'{W}/f/{n:04d}.jpg', quality=93)
def sound():
    SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; m = np.zeros(n); sp = 60 / (60 / .65)   # a beat every .65 s: every cut is on one
    rg = np.random.default_rng(7)
    def add(s, at, g):
        i = int(at * SR); j = min(n, i + len(s)); m[i:j] += g * s[:j - i] if i < n else 0
    def tone(f, d, dec, h=(1, .4, .2)): x = np.arange(int(SR * d)) / SR; return sum(a * np.sin(2 * np.pi * f * (k + 1) * x) for k, a in enumerate(h)) * np.exp(-x * dec) * np.minimum(1, x / .006)
    CHD = [(57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67), (52, 56, 59, 64)]; hz = lambda k: 440 * 2 ** ((k - 69) / 12)
    for b in range(int(DUR / .65) + 1):
        at = b * .65; c = CHD[(b // 4) % 4]; up = min(1, .45 + at / DUR)
        x = np.arange(int(SR * .3)) / SR; add(np.sin(2 * np.pi * (52 * x + 6 * (1 - np.exp(-x * 30)))) * np.exp(-x * 13), at, .5 * up)
        for h in range(4): add(tone(hz(c[(h * 3 + b) % 4] + 12), .5, 8), at + h * .1625, .085 * up)
        add(tone(hz(c[0] - 12), .6, 4, (1, .6, .35, .2)), at, .16 * up); add(tone(hz(c[0] - 12), .4, 6, (1, .6, .35, .2)), at + .325, .11 * up)
        if at > IN:
            z = rg.normal(0, 1, int(SR * .05)); z = np.convolve(z, np.ones(6) / 6, 'same') * np.exp(-np.arange(len(z)) / SR * 70); add(z, at + .325, .09)
        if b % 4 == 0:
            d = min(2.8, DUR - at); x = np.arange(int(SR * d)) / SR; add(sum(np.sin(2 * np.pi * hz(k) * q * x) for k in c for q in (.998, 1.003)) * np.minimum(1, x / .5) * np.minimum(1, (d - x) / .3), at, .028 * up)
    for c in [0] + [z + .85 for z in CUT[1:5]] + [CUT[5]]: add(tone(62, 1.2, 4, (1, .5, .3, .2)), c, .5); add(tone(hz(76), 1.4, 3.2), c, .10)
    m *= np.minimum(1, t / .05) * np.minimum(1, (DUR - t) / .7); m = np.tanh(m / np.abs(m).max() * 1.2) * .62
    with wave.open(f'{W}/a.wav', 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype('<i2').tobytes())
if __name__ == '__main__':
    from fontTools.ttLib import TTFont
    src = 'Archivo-latin.woff2'
    f = TTFont(f'{ROOT}/brand/fonts/{src}'); f.flavor = None; f.save(f'{W}/archivo.ttf')
    ns = [int(FPS * x) for x in ([2.2] + [c + z for c in CUT[1:5] for z in (.6, 2.2)] + [CUT[5] + 2.5])] if STILL else range(int(DUR * FPS))
    with Pool(4, init) as p: p.map(frame, ns, chunksize=6 if not STILL else 1)
    if STILL:
        o = Image.new('RGB', (5 * 270, 2 * 480))
        for k, n in enumerate(ns): o.paste(Image.open(f'{W}/f/{n:04d}.jpg').resize((270, 480)), (k % 5 * 270, k // 5 * 480))
        o.save(f'{W}/sheet.jpg'); sys.exit()
    sound()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{W}/f/%04d.jpg', '-i', f'{W}/a.wav', '-c:v', 'libx264', '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{W}/o/heat.mp4'], check=True)
