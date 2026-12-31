"""HEADLINERS, the logo: the club's racket is a microphone and stands as the I; the letters bow round it.
   python3.13 ops/headliners-logo.py  -> brand/headliners/logo-options/4-headliner.svg + .json (outlines for 3D)"""
import json, math, os, sys
sys.path.insert(0, 'ops')
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import up_mark_trace as U
O = 'brand/headliners/logo-options'
F = TTFont('brand/headliners/fonts/Anton-latin.woff2'); GS = F.getGlyphSet(); CM = F.getBestCmap()
CAP = max(y for op, a in (lambda p: (GS[CM[ord('H')]].draw(p), p.value)[1])(DecomposingRecordingPen(GS)) for x, y in a)

def glyph(ch, n=14):
    """flattened outlines, cap height 1, straight edges cut up so they can bend"""
    p = DecomposingRecordingPen(GS); GS[CM[ord(ch)]].draw(p); cs = []; cur = []
    def line(a, b): cur.extend([(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)])
    for op, a in p.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': line(cur[-1], a[0])
        elif op == 'qCurveTo':
            pts = list(a); s = cur[-1]
            for i in range(len(pts) - 1):
                c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2)
                for k in range(1, 9): t = k / 8; cur.append(((1 - t) ** 2 * s[0] + 2 * t * (1 - t) * c[0] + t * t * e[0], (1 - t) ** 2 * s[1] + 2 * t * (1 - t) * c[1] + t * t * e[1]))
                s = e
        elif op == 'curveTo':
            s = cur[-1]; c, d, e = a
            for k in range(1, 13): t = k / 12; m = 1 - t; cur.append(tuple(m ** 3 * s[j] + 3 * m * m * t * c[j] + 3 * m * t * t * d[j] + t ** 3 * e[j] for j in (0, 1)))
        elif op in ('closePath', 'endPath'):
            if cur: line(cur[-1], cur[0]) if cur[-1] != cur[0] else None; cs.append(cur)
    return [[(x / CAP, y / CAP) for x, y in c] for c in cs]

def width(cs): xs = [p[0] for c in cs for p in c]; return min(xs), max(xs)
GAP, MIC = .030, .215                                # between letters; the room the microphone stands in
left, right = 'HEADL', 'NERS'; raw = []; x = 0
for ch in left: g = glyph(ch); a, b = width(g); raw.append((ch, [[(p[0] - a + x, p[1]) for p in c] for c in g])); x += b - a + GAP
micx = x - GAP + MIC / 2; x += MIC - GAP
for ch in right: g = glyph(ch); a, b = width(g); raw.append((ch, [[(p[0] - a + x, p[1]) for p in c] for c in g])); x += b - a + GAP
W = x - GAP; half = lambda x: micx if x < micx else W - micx
top = lambda x: .80 + .66 * min(1, abs(x - micx) / half(x)) ** 1.5
bot = lambda x: -.17 * (1 - min(1, abs(x - micx) / half(x)) ** 2)
K = 1000
wp = lambda p: ((p[0] - micx) * K, -(bot(p[0]) + (top(p[0]) - bot(p[0])) * p[1]) * K)
letters = [[[wp(p) for p in c] for c in g] for _, g in raw]
d = lambda cs: ''.join('M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in c) + 'Z' for c in cs)
allL = ''.join(d(g) for g in letters)
x0, x1 = -micx * K, (W - micx) * K
def curve(off, a, b, n=60): return [(a + (b - a) * i / n, -bot((a + (b - a) * i / n) / K + micx) * K + off) for i in range(n + 1)]
# the club's name rides the same curve on its own band
P0, P1 = 84, 322; ins = 0
band = curve(P0, x0 + ins, x1 - ins) + curve(P1, x0 + ins, x1 - ins)[::-1]
def bandtext(t, h, size, track):
    out = []; adv = 0; gs = []
    for ch in t:
        if ch == ' ': adv += .8 * size; continue
        g = glyph(ch); a, b = width(g); gs.append(([[((p[0] - a) * size + adv, p[1] * size) for p in c] for c in g])); adv += (b - a) * size + track
    adv -= track; sh = (x0 + x1) / 2 - adv / 2
    for g in gs: out.append([[(px + sh, -bot((px + sh) / K + micx) * K + h - py) for px, py in c] for c in g])
    return out, adv
name, nw = bandtext('URBAN PLAYGROUND', P1 - 36, P1 - P0 - 72, 118)
assert nw < x1 - x0 - 120, nw
# the microphone: the club's own racket, its ball in its own notch
parts = U.parts(); rimp = [p for k, ps in parts if k == 'rim' for p in ps]; xs = [p[0] for c in rimp for p in c]; ys = [p[1] for c in rimp for p in c]
RH = 820; k = RH / (max(ys) - min(ys)); cx, y0 = (min(xs) + max(xs)) / 2, min(ys); NECK = -.60 * K
rk = lambda ps: [[((a - cx) * k, NECK - (b - y0) * k) for a, b in c] for c in ps]
rim = rk(rimp); dots = [rk(ps) for q, ps in parts if q == 'dot']; bl = [p for q, ps in parts if q == 'ball' for c in rk(ps) for p in c]
bx, by = (min(p[0] for p in bl) + max(p[0] for p in bl)) / 2, (min(p[1] for p in bl) + max(p[1] for p in bl)) / 2; br = (max(p[0] for p in bl) - min(p[0] for p in bl)) / 2 * 1.12
def hull(pts):
    pts = sorted(set(pts)); c = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def h(q):
        r = []
        for t in q:
            while len(r) > 1 and c(r[-2], r[-1], t) <= 0: r.pop()
            r.append(t)
        return r[:-1]
    return h(pts) + h(pts[::-1])
face = hull([p for c in rim for p in c])
fy = -bot(micx) * K; body = [(-88, NECK - 14), (88, NECK - 14), (62, fy), (-62, fy)]
INK, CR, OR, DK, LI = '#120B09', '#FFF3DF', '#FF4A14', '#8E1F06', '#CDF32A'
sil = f'<path d="M-330 -700H330V60H-330Z"/><path d="{allL}"/><path d="{d([band])}"/><path d="{d([face])}"/><path d="{d([body])}"/><circle cx="{bx:.1f}" cy="{by:.1f}" r="{br:.1f}"/>' + ''.join(f'<path d="{d([hull([p for c in g for p in c])])}"/>' for g in letters) + f'<path d="{d([curve(-560, x0 + 20, x1 - 20) + curve(P0 + 30, x0 + 20, x1 - 20)[::-1]])}"/>'
DEP = 92; steps = 38
lay = lambda q, col, s: ''.join(f'<g transform="translate(0 {DEP * i / steps:.2f})" fill="{col}"{s}>{q}</g>' for i in (range(steps, 0, -1)))
S = 'stroke-linejoin="round" stroke-linecap="round"'
grille = ''.join(f'<path d="{d(g)}"/>' for g in dots)
top_y = min(p[1] for p in face); vb = (x0 - 95, top_y - 95, x1 - x0 + 190, 0); H = P1 + 170 + DEP + 100 - vb[1]; vb = (*vb[:3], H)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{' '.join(f'{v:.1f}' for v in vb)}"><defs>
<linearGradient id="hl" gradientUnits="userSpaceOnUse" x1="0" y1="-1100" x2="0" y2="150"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#FFF1DA"/><stop offset="1" stop-color="#FFC98A"/></linearGradient>
<linearGradient id="hb" x1="0" x2="1"><stop offset="0" stop-color="#C9320A"/><stop offset=".34" stop-color="#FF7A3C"/><stop offset=".55" stop-color="{OR}"/><stop offset="1" stop-color="#A62606"/></linearGradient>
<radialGradient id="hf" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#6A1C08"/><stop offset="1" stop-color="{INK}"/></radialGradient></defs>
<g transform="translate(0 {DEP})" fill="{INK}" stroke="{INK}" stroke-width="112" {S}>{sil}</g><g fill="{INK}" stroke="{INK}" stroke-width="112" {S}>{sil}</g>
{lay(f'<path fill-rule="nonzero" d="{allL}"/>', OR, '')}
{lay(f'<path d="{d([band])}"/>', DK, '')}
<g fill="{CR}"><path fill="url(#hl)" fill-rule="nonzero" d="{allL}"/></g>
<g fill="{INK}" stroke="{INK}" stroke-width="58" {S}><path stroke-width="78" d="{d([face])}"/><path d="{d([body])}"/><path d="{d([band])}" stroke-width="40"/></g>
<path d="{d([band])}" fill="{OR}"/><g fill="{INK}">{''.join(f'<path d="{d(g)}"/>' for g in name)}</g>
<path d="{d([body])}" fill="url(#hb)"/><rect x="-17" y="{NECK + 130}" width="34" height="92" rx="14" fill="{INK}"/><rect x="-10" y="{NECK + 138}" width="20" height="34" rx="8" fill="{LI}"/>
<path d="{d([face])}" fill="url(#hf)"/><path fill-rule="evenodd" d="{d(rim)}" fill="url(#hl)"/><g fill="{OR}">{grille}</g><rect x="-116" y="{NECK - 48}" width="232" height="64" rx="16" fill="{INK}"/><rect x="-100" y="{NECK - 34}" width="200" height="36" rx="10" fill="{CR}"/>
<circle cx="{bx:.1f}" cy="{by:.1f}" r="{br + 17:.1f}" fill="{INK}"/><circle cx="{bx:.1f}" cy="{by:.1f}" r="{br:.1f}" fill="{LI}"/><g transform="translate({bx:.1f} {by:.1f}) rotate(-28) scale({br:.1f})" fill="none" stroke="#fff" stroke-width=".13" stroke-linecap="round"><path d="M-.62 -.7C-.1 -.3 -.1 .3 -.62 .7M.62 -.7C.1 -.3 .1 .3 .62 .7"/></g></svg>'''
open(f'{O}/4-headliner.svg', 'w').write(svg)
json.dump({'letters': letters, 'band': band, 'name': name, 'rim': rim, 'dots': dots, 'face': face, 'body': body, 'neck': NECK, 'ball': [bx, by, br], 'box': vb}, open(f'{O}/4-headliner.json', 'w'))
