"""Adds the ball and the club's line (as outlines, no font needed) to brand/headliners/mark.json. python3.13 ops/headliners-mark.py"""
import json, math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
P = 'brand/headliners/mark.json'; M = json.load(open(P)); F = TTFont('brand/headliners/fonts/Anton-latin.woff2'); G = F.getGlyphSet(); C = F.getBestCmap()
def bounds(c): b = BoundsPen(G); G[C[ord(c)]].draw(b); return b.bounds
cap = bounds('H')[3]; T = 'URBAN PLAYGROUND'; H, X0, X1, BASE = 180, 27, M['w'] - 27, 1262; k = H / cap
w = [0 if c == ' ' else (bounds(c)[2] - bounds(c)[0]) * k for c in T]; SP = 62; tr = (X1 - X0 - sum(w) - SP) / (len(T) - 2)   # a word space is one letter gap and SP more
x = X0; pen = SVGPathPen(G, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
for c, wd in zip(T, w):
    if c == ' ': x += SP; continue
    G[C[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x - bounds(c)[0] * k, BASE))); x += wd + tr
bx, by, r, a = 1731.5, 366, 74, math.radians(-28); q = lambda u, v: f'{bx + r * (u * math.cos(a) - v * math.sin(a)):.1f} {by + r * (u * math.sin(a) + v * math.cos(a)):.1f}'
M['ball'] = {'x': bx, 'y': by, 'r': r, 'seam': f'M{q(-.62, -.7)}C{q(-.1, -.3)} {q(-.1, .3)} {q(-.62, .7)}M{q(.62, -.7)}C{q(.1, -.3)} {q(.1, .3)} {q(.62, .7)}'}
M['club'] = {'d': pen.getCommands(), 'h': BASE + 8}; json.dump(M, open(P, 'w')); print('last edge', round(x - tr), 'of', X1)
