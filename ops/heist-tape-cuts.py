#!/usr/bin/env python3
"""REWIND, the footage: racket hits from the club's own court cameras (SaveMyPlay), one second either side, cut to a vertical frame that follows the player who hits it.
python3 ops/heist-tape-cuts.py <work with smp/nights.json> <out>  -> <out>/<id>_<hit>/NNN.jpg (30 fps, contact at `be` seconds) + .wav + info.json"""
import cv2, numpy as np, json, subprocess, os, sys
from multiprocessing import Pool
cv2.setNumThreads(1); WK, OUT = sys.argv[1:3]
C = {c['id']: (n, c) for n, v in json.load(open(WK + '/smp/nights.json')).items() for c in v}
#    clip, hit (seconds into its last nine), before, after, crop height
P = [(2510579, 2.40, 1.5, 1.0, 800), (2409587, 6.62, 1.0, 1.0, 860), (2409594, 7.46, 1.0, 1.0, 860), (2409593, 7.61, 1.0, 1.0, 860), (2433969, 2.19, 1.0, .5, 800), (2433969, 3.86, 1.0, 1.0, 760), (2432838, 2.50, 1.0, 1.0, 760), (2441768, 7.39, 1.0, 1.0, 860), (2441725, 4.83, 1.0, 1.0, 860), (2441408, 6.67, 1.0, 1.0, 800), (2441415, 2.54, 1.0, 1.0, 760), (2466351, 8.57, 1.0, .4, 860), (2467115, 2.01, 1.0, 1.0, 860), (2475917, 1.86, 1.0, 1.0, 860), (2475434, 5.24, 1.0, 1.0, 800), (2499540, 5.80, 1.0, 1.0, 800), (2499892, 2.06, 1.0, 1.0, 860), (2500208, 2.67, 1.0, 1.0, 800), (2510579, 5.32, 1.0, 1.0, 860), (2509437, 3.75, 1.0, 1.0, 700), (2531102, 4.49, 1.0, 1.0, 860), (2530696, 8.54, 1.0, .4, 760), (2530706, 6.56, 1.0, 1.0, 740)] + [(i, t, 1.0, 1.0, 760) for n, i, _, _, r in json.load(open(WK + '/../rw/hits.json')) for t, *_ in r if i == 2475892][:1]
def f(a):
    i, hit, be, af, ch = a; n, c = C[i]; st = max(0, c['duration'] - 9) + hit - be; d = be + af; W, H = 1920, 1080; q = f"{OUT}/{i}_{hit:.2f}"; os.makedirs(q, exist_ok=True)
    raw = subprocess.run(['timeout', '100', 'ffmpeg', '-v', 'error', '-ss', f'{st:.3f}', '-i', c['video'], '-t', f'{d:.2f}', '-vf', 'fps=30,scale=1920:1080', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout; F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); n_ = len(F)
    subprocess.run(['timeout', '60', 'ffmpeg', '-y', '-v', 'error', '-ss', f'{st:.3f}', '-i', c['video'], '-t', f'{d:.2f}', '-vn', '-ac', '1', '-ar', '48000', q + '.wav'])
    G = [cv2.GaussianBlur(cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (480, 270)), (5, 5), 0).astype(np.float32) for x in F]; med = np.median(np.stack(G[::3]), 0); X = np.full((n_, 2), np.nan); w = np.zeros(n_); K = []
    for g in G: m = (np.abs(g - med) > 22).astype(np.uint8); m[:70] = 0; m[:60, 400:] = 0; m = cv2.dilate(m, np.ones((9, 5))); k, l, s, ce = cv2.connectedComponentsWithStats(m); K.append([(ce[j][0] * 4, ce[j][1] * 4, s[j, 4] * (ce[j][1] / 270) ** 2) for j in range(1, k) if s[j, 4] > 40])
    p = min(n_ - 1, round(be * 30)); z = [(v, j) for j in range(max(0, p - 4), min(n_, p + 5)) for v in K[j]]; v, pj = max(z, key=lambda e: e[0][2]); X[pj] = v[:2]
    for r in (range(pj + 1, n_), range(pj - 1, -1, -1)):
        last, lj = X[pj], pj
        for j in r:
            if K[j]:
                b = min(K[j], key=lambda e: np.hypot(e[0] - last[0], e[1] - last[1]))
                if np.hypot(b[0] - last[0], b[1] - last[1]) < 70 + 22 * abs(j - lj): X[j] = b[:2]; last, lj = X[j], j
    t = np.arange(n_); ok = ~np.isnan(X[:, 0]); kx = np.exp(-.5 * (np.arange(-30, 31) / 11) ** 2); kx /= kx.sum(); sm = lambda y: np.convolve(np.pad(np.interp(t, t[ok], y[ok]), 30, 'edge'), kx, 'valid'); cw = ch * 9 / 16; x = np.clip(sm(X[:, 0]), cw / 2, W - cw / 2); y = np.clip(sm(X[:, 1]) - .10 * ch, ch / 2, H - ch / 2); s = 1920 / ch
    for j in range(n_): o = cv2.warpAffine(F[j], np.float32([[s, 0, 540 - x[j] * s], [0, s, 960 - y[j] * s]]), (1080, 1920), flags=cv2.INTER_LANCZOS4); o = np.clip(o * 1.55 - cv2.GaussianBlur(o, (0, 0), 3.2).astype(np.float32) * .55, 0, 255).astype(np.uint8); cv2.imwrite(f'{q}/{j:03d}.jpg', o, [1, 94])
    return f"{i}_{hit:.2f}", dict(night=n, n=n_, be=be)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with Pool(4) as p_: R = dict(p_.map(f, P, chunksize=1))
    json.dump(R, open(OUT + '/info.json', 'w'), indent=0); rows = []
    for k, v in R.items(): m = round(v['be'] * 30); r = np.hstack([cv2.resize(cv2.imread(f"{OUT}/{k}/{min(v['n'] - 1, max(0, m + e)):03d}.jpg"), (124, 220)) for e in (-20, -8, 0, 8)]); cv2.putText(r, k + ' ' + v['night'][5:], (3, 14), 0, .45, (0, 255, 255), 1); rows.append(r)
    cv2.imwrite(OUT + '/sheet.jpg', np.vstack([np.hstack(rows[k:k + 4]) for k in range(0, len(rows) // 4 * 4, 4)]))
