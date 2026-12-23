#!/usr/bin/env python3.13
"""THE HEAT: tonight's quarter-finals through a heat camera (EP.07, 23 Dec 2026).
Real club footage and the players' own portraits in thermal colours; the score
lands, the winners burn through into full colour and the losers go cold.
  python3.13 ops/heist-heat-film.py <work dir> [still]     about 2 min on 4 cores
Work dir holds state.json (live /state), p/<id>.jpg, c/<id>.png (cut-outs,
ops/heist-cutouts.py), bg/NNN.jpg. Pairs and scores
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
IN, G, Q, OUT = 2.6, 3.9, 3.25, 3.9
SCN = [('in', 0, IN)] + [('g', g, G) for g in 'ABCD'] + [('q', k, Q) for k in ORDER] + [('out', 0, OUT)]
CUT = [0]
for _, _, d in SCN: CUT.append(CUT[-1] + d)
DUR = CUT.pop(); GHIT = 1.95; QHIT = 1.3
def table(g):
    rows = []
    for t in T.values():
        if t['group'] != g: continue
        w = gd = 0; sc = []
        for m in N['groupMatches']:
            if t['id'] not in (m['team1Id'], m['team2Id']) or not m.get('winner'): continue
            a, b = m['score']['t1'], m['score']['t2']
            if m['team2Id'] == t['id']: a, b = b, a
            w += a > b; gd += a - b; sc.append(f'{a}–{b}')
        rows.append((w, gd, t['id'], sc))
    rows.sort(key=lambda x: (-x[0], -x[1])); thru = {x for m in qf.values() for x in (m['team1Id'], m['team2Id'])}
    assert {x[2] for x in rows[:2]} == {x[2] for x in rows if x[2] in thru}, 'table and bracket disagree in ' + g
    return rows
GTAG = {'A': 'THREE PAIRS ON TWO WINS. ONE GOES HOME.', 'B': 'A10 & KHAMIS: THREE OUT OF THREE',
        'C': 'TALAL & FAISAL BEAT QUSAI & HAMED 6–5', 'D': 'ALMUNTASER & ZAK: 18 GAMES WON, 6 LOST'}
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
        im = Image.open(f'{W}/p/{i}.jpg' if os.path.exists(f'{W}/p/{i}.jpg') else f'{W}/noface.jpg').convert('RGB'); s = max(w / im.width, h / 1080)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x = (im.width - w) // 2
        o.paste(im.crop((x, 0, x + w, h)), (k * w, 0))
    return o
DW, DH = 1520, 1250
def duo(t):
    o = Image.new('RGBA', (DW, DH), (0, 0, 0, 0))
    for k, i in reversed(list(enumerate(pair(t)))):
        im = Image.open(f'{W}/c/{i}.png').resize((1000, 1250), Image.LANCZOS); o.alpha_composite(im, (k * 520, 0))
    a = np.asarray(o).copy(); f = np.clip((DH - np.arange(DH)) / (DH * .26), 0, 1)[:, None]; a[..., 3] = (a[..., 3] * f).astype(np.uint8); return Image.fromarray(a)
def tint(im, rp):
    o = therm(im.convert('RGB'), rp); o.putalpha(im.getchannel('A')); return o
def noise(h, w, seed):
    rg = np.random.default_rng(seed); z = np.zeros((h, w))
    for c, a in ((5, .5), (13, .3), (40, .2)):
        g = Image.fromarray((rg.random((c, c)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); z += a * np.asarray(g) / 255
    return (z - z.min()) / (z.max() - z.min())
def burn(im, p, seed):
    """p 0..1: the picture burns away from the bottom, with a glowing edge"""
    a = np.asarray(im.convert('RGBA')).astype(float); h, w = a.shape[:2]
    z = noise(h, w, seed) * .55 + .45 * np.linspace(1, 0, h)[:, None]; q = p * 1.12
    e = np.clip(1 - np.abs(z - q - .035) / .05, 0, 1) * (p > 0) * (p < 1); live = z > q
    a[..., :3] = a[..., :3] * (1 - e[..., None]) + e[..., None] * np.array([255, 190, 70]) * 1.0
    a[..., :3] += (e ** 3)[..., None] * 90; a[..., 3] *= live
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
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
        a, b, x, y = res(m); A, B = duo(a), duo(b)
        D[s] = (A, tint(A, HOT), B, tint(B, HOT), tint(B, COLD))
    for g in 'ABCD':
        for _, _, t, _ in table(g):
            A = block(t); w = 2 * 215; A = A.resize((w, round(A.height * w / A.width)), Image.LANCZOS); A = A.crop((0, 0, w, 280)); D[t] = (A, therm(A, HOT), therm(A, COLD))
    L = Image.open(f'{ROOT}/brand/heist/heist-logo.png').convert('RGBA'); L.thumbnail((560, 400)); D['logo'] = L
    yy = np.linspace(-1, 1, CH)[:, None]; xx = np.linspace(-1, 1, CW)[None]
    D['vig'] = np.clip(1.12 - .42 * (xx ** 2 * .7 + yy ** 2), 0, 1)[..., None]
def club(t, blur=0, dim=0):
    n = len(os.listdir(f'{W}/bg')); k = int(t * FPS) % (2 * n - 2); k = k if k < n else 2 * n - 2 - k
    a = np.asarray(therm(Image.open(f'{W}/bg/{k + 1:03d}.jpg').resize((540, 960)), HOT)); y = np.arange(960)
    off = (3.2 * np.sin(y / 17 + t * 9) + 2.2 * np.sin(y / 7.3 - t * 13)) * (y / 960); x = np.clip(np.arange(540)[None] + off[:, None].astype(int), 0, 539)   # heat shimmer
    im = Image.fromarray(a[y[:, None], x])
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = im.resize((CW, CH), Image.BILINEAR); return Image.blend(im, Image.new('RGB', (CW, CH), (6, 4, 18)), dim) if dim else im
RG = np.random.default_rng(56).random((130, 5))
def sparks(t, amt):
    o = Image.new('RGB', (540, 960)); d = ImageDraw.Draw(o)
    for x, y, v, z, h in RG[:int(130 * amt)]:
        yy = (y - t * (.10 + .28 * v)) % 1 * 1000 - 20; xx = x * 540 + 26 * np.sin(t * (1 + 2 * h) + 9 * z); q = .8 + 2.2 * z ** 3
        c = (.55 + .45 * np.sin(t * 9 + 20 * h)) * min(1, yy / 260 + .15); d.ellipse((xx - q, yy - q * 1.6, xx + q, yy + q * 1.6), fill=(int(255 * c), int((110 + 100 * h) * c), int(40 * c)))
    g = np.asarray(o.filter(ImageFilter.GaussianBlur(5)), float) * 2.2 + np.asarray(o, float); return np.asarray(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize((CW, CH), Image.BILINEAR), float)
def view(d, a):
    c = (255, 244, 200, int(170 * a))
    for x, sx in ((50, 1), (1030, -1)):
        for y, sy in ((210, 1), (1710, -1)): d.line((x, y, x + 60 * sx, y), fill=c, width=5); d.line((x, y, x, y + 60 * sy), fill=c, width=5)
def frame(n):
    t = n / FPS; sc = max(i for i, c in enumerate(CUT) if t >= c); u = t - CUT[sc]; kind, key, Ln = SCN[sc]; H = {'g': GHIT, 'q': QHIT}.get(kind, 0)
    if kind == 'in':
        im = club(t, 0, .30)
        def f(d, o):
            a = ease(u / .5); L = D['logo']; o.alpha_composite(L, ((CW - L.width) // 2, 210))
            text(d, 'THE HEAT', 900, int(300 * (1 + 1.1 * (1 - ease(u / .28)))), YEL, a, 1000 if u > .28 else 2400); view(d, a)
            if u > .9: text(d, '16 PAIRS WALKED IN', 1110, 104, a=ease((u - .9) / .3))
            if u > 1.5: text(d, 'EIGHT GOT THROUGH', 1240, 104, a=ease((u - 1.5) / .3))
            text(d, 'URBAN PLAYGROUND  ·  EP.07', 1640, 46, w=700, wd=100, a=a)
        lay(im, f)
    elif kind == 'g':
        im = club(t, 5, .60); rows = table(key); r = ease((u - GHIT) / .5)
        def f(d, o):
            text(d, f'GROUP  {key}', 262, 170, YEL, ease(u / .3))
            for k, (w, gd, tid, sc_) in enumerate(rows):
                e = ease((u - .15 - k * .14) / .4); y0 = 375 + k * 312; dx = int((1 - e) * 260)
                if e <= 0: continue
                up = k < 2; C, Hh, Cc = D[tid]; pic = Image.blend(Hh, C if up else Cc, r)
                if not up and r > 0: pic = burn(pic, min(1, (u - GHIT) / 1.15), k); o.alpha_composite(pic, (60, y0))
                else: o.paste(pic, (60 + dx, y0), Image.new('L', pic.size, int(255 * e)))
                if up and r > 0: d.rectangle((60, y0, 489, y0 + 279), outline=(*YEL, int(255 * r)), width=6)
                col = tuple(int(a + (b - a) * r) for a, b in zip((246, 234, 211), YEL if up else (120, 160, 190)))
                text(d, label(tid), y0 + 62, 74, col, e, 500, x=775 + dx)
                for q, z in enumerate(sc_):
                    if u > .7 + q * .28: text(d, z, y0 + 150, 72, (246, 234, 211) if int(z[0]) > int(z[2]) else (150, 160, 190), ease((u - .7 - q * .28) / .2), x=615 + q * 160)
                if r > 0: text(d, 'THROUGH' if up else 'OUT', y0 + 232, 54, col, r, w=800, wd=90, x=775)
            if u > GHIT + .4: text(d, GTAG[key], 1672, 60, a=ease((u - GHIT - .4) / .25), w=800, wd=90)
        lay(im, f)
    elif kind == 'q':
        s = key; a, b, x, y = res(qf[s]); A, Ah, B, Bh, Bc = D[s]; v = u / Q; h = u - QHIT; r = ease(h / .5); g = ease((h - .25) / .7)
        im = club(t, 7, .45 - .12 * max(0, 1 - abs(h) / .5)).convert('RGBA')
        def put(pic, z, cx, top, al=1):
            w = pic.resize((int(DW * z), int(DH * z)), Image.BILINEAR)
            if al < 1: w.putalpha(w.getchannel('A').point(lambda q: int(q * al)))
            L = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); L.paste(w, (int(cx - w.width / 2), int(top))); im.alpha_composite(L)
        lin = ease(u / .45); bz = .68 + .03 * v
        if h < 1.35:
            pic = Bh if h <= 0 else Image.blend(Bh, Bc, min(1, h / .25)); pic = pic.resize((int(DW * bz), int(DH * bz)), Image.BILINEAR)
            if h > .1: pic = burn(pic, min(1, (h - .1) / 1.2), s)
            L = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); L.paste(pic, (int(CW / 2 - pic.width / 2 + (1 - lin) * 900), 930)); im.alpha_composite(L)
        pic = Ah
        if h > 0:
            c = int(DH * r); pic = Ah.copy(); pic.paste(A.crop((0, 0, DW, c)), (0, 0))
            if r < 1:
                q = np.asarray(pic).copy(); q[max(0, c - 9):c + 9, :, :3] = (255, 246, 200); pic = Image.fromarray(q)
        z = bz + (.98 - .68) * g + .02 * v; put(pic, z, CW / 2 - (1 - lin) * 900, 175 + 95 * g)
        im = im.convert('RGB')
        def f(d, o):
            for k in range(900): d.line((0, 1920 - k, CW, 1920 - k), fill=(6, 4, 18, int(235 * (1 - k / 900) ** (1.5 - .6 * g))))
            text(d, 'MUSCAT HEIST  ·  EP.07  ·  QUARTER-FINAL', 178, 40, w=700, wd=100); view(d, .9 * (1 - g))
            ya = 850 + 440 * g; text(d, label(a), ya, int(112 + 34 * g), YEL if h > 0 else (246, 234, 211), lin, 1000)
            if h < .9: text(d, label(b), 1640, 112, (246, 234, 211) if h <= 0 else (150, 190, 215), lin * (1 - ease((h - .5) / .4)), 1000)
            if h < 0: text(d, 'VS', 955, 90, a=lin)
            else:
                k = 1 + 1.2 * (1 - ease(h / .2)); text(d, f'{x}–{y}', 960 + 510 * g, int((230 + 40 * g) * k), YEL)
            if h > .95: q = ease((h - .95) / .25); text(d, f'{label(b)} OUT', 1625, 56, (150, 190, 215), q, w=800, wd=90); text(d, TAG[s], 1698, 56, a=q, w=800, wd=90)
        lay(im, f)
    else:
        im = club(t, 4, .55)
        W_ = {s: res(qf[s])[0] for s in qf}
        def f(d, o):
            text(d, 'FOUR PAIRS LEFT', 260, 170, YEL, ease(u / .35), 1000); 
            for k, (p, q) in enumerate(((1, 2), (3, 4))):
                y0 = 380 + k * 590; e = ease((u - .35 - k * .35) / .4)
                if e <= 0: continue
                for h, s in enumerate((p, q)):
                    im2 = D[s][0].crop((60, 60, 1460, 1190)).resize((520, 420), Image.LANCZOS); im2.putalpha(im2.getchannel('A').point(lambda q: int(q * e))); o.alpha_composite(im2, (25 + h * 510, y0 - 60))
                    text(d, label(W_[s]), y0 + 385, 66, a=e, maxw=460, x=285 + h * 510)
                d.ellipse((490, y0 + 115, 590, y0 + 215), fill=(6, 5, 18, int(255 * e))); text(d, 'VS', y0 + 165, 60, YEL, e)
                text(d, f'SEMI-FINAL {k + 1}', y0 + 460, 48, YEL, e, w=700, wd=100)
            if u > 1.3: text(d, 'LIVE NOW  ·  HEIST.URBANPADEL.OM', 1560, 62, a=ease((u - 1.3) / .3), w=800, wd=90)
            text(d, 'URBAN PLAYGROUND', 1650, 50, w=700, wd=110)
        lay(im, f)
    a = np.asarray(im, float); h = u - H; k = max(0, 1 - h / .45) if h >= 0 else 0
    if k > 0 and kind != 'out':                        # the hit: shake, colour split, flash
        am = 26 * k * k; a = np.roll(a, (int(am * np.sin(n * 2.1)), int(am * np.cos(n * 2.9))), (0, 1)); sp = int(16 * k * k)
        a = np.stack([np.roll(a[..., 0], sp, 1), a[..., 1], np.roll(a[..., 2], -sp, 1)], 2)
    a += sparks(t, .45 if h < 0 else 1) * .8; a *= D['vig']
    a += np.random.default_rng(n).normal(0, 4, (CH // 2, CW // 2, 1)).repeat(2, 0).repeat(2, 1)
    fl = max(0, 1 - h / .13) * .4 if h >= 0 else 0
    Image.fromarray(np.clip(a + fl * 255 * np.array([1, .75, .4]), 0, 255).astype(np.uint8)).save(f'{W}/f/{n:04d}.jpg', quality=93)
def sound():
    SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; m = np.zeros(n); 
    # NO MUSIC (owner: "music is terrible"): a heartbeat, the heat coming up, and the
    # hit when a result lands. A real song goes on in Instagram; cuts sit on 92 BPM.
    rg = np.random.default_rng(7)
    def add(s, at, g):
        i = int(at * SR); j = min(n, i + len(s))
        if i < n: m[i:j] += g * s[:j - i]
    def lp(x, c): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (f / c) ** 4), len(x))
    def thud(f0, d, dec): x = np.arange(int(SR * d)) / SR; return (np.sin(2 * np.pi * (f0 * x + f0 * .06 * (1 - np.exp(-x * 25)))) + .45 * np.sin(4 * np.pi * f0 * x) + .25 * np.sin(6 * np.pi * f0 * x)) * np.exp(-x * dec) * np.minimum(1, x / .004)
    def heat(d): x = np.linspace(0, 1, int(SR * d)); z = lp(rg.normal(0, 1, len(x)), 1100); return z / np.abs(z).max() * x ** 2.2 * np.minimum(1, (1 - x) / .04)
    for b in range(int(DUR / 1.3) + 1): add(thud(66, .35, 13), b * 1.3, .30); add(thud(58, .35, 14), b * 1.3 + .24, .20)
    air = lp(rg.normal(0, 1, n), 380); m += air / np.abs(air).max() * .05
    for k, (kd, _, _) in enumerate(SCN):
        h = CUT[k] + {'g': GHIT, 'q': QHIT}.get(kd, 0)
        if k: add(heat(.55), h - .55, .30); add(thud(74, 1.0, 5), h, .62); c = lp(rg.normal(0, 1, int(SR * .5)), 2600); add(c / np.abs(c).max() * np.exp(-np.arange(len(c)) / SR * 14), h, .14)
        else: add(thud(74, 1.2, 4), 0, .5)
    m *= np.minimum(1, t / .05) * np.minimum(1, (DUR - t) / .7); m = np.tanh(m / np.abs(m).max() * 1.2) * .62
    with wave.open(f'{W}/a.wav', 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype('<i2').tobytes())
if __name__ == '__main__':
    from fontTools.ttLib import TTFont
    src = 'Archivo-latin.woff2'
    f = TTFont(f'{ROOT}/brand/fonts/{src}'); f.flavor = None; f.save(f'{W}/archivo.ttf')
    ns = [int(FPS * x) for x in ([2.2, CUT[1] + 1.4, CUT[1] + 2.4, CUT[1] + 3.6, CUT[3] + 3.6, CUT[5] + .9, CUT[5] + 1.65, CUT[5] + 2.0, CUT[5] + 3, CUT[6] + 3, CUT[7] + 3, CUT[8] + .9, CUT[8] + 1.8, CUT[8] + 3, CUT[-1] + 2.8])] if STILL else range(int(DUR * FPS))
    with Pool(4, init) as p: p.map(frame, ns, chunksize=6 if not STILL else 1)
    if STILL:
        o = Image.new('RGB', (5 * 270, 3 * 480))
        for k, n in enumerate(ns): o.paste(Image.open(f'{W}/f/{n:04d}.jpg').resize((270, 480)), (k % 5 * 270, k // 5 * 480))
        o.save(f'{W}/sheet.jpg'); sys.exit()
    sound()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{W}/f/%04d.jpg', '-i', f'{W}/a.wav', '-c:v', 'libx264', '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{W}/o/heat.mp4'], check=True)
