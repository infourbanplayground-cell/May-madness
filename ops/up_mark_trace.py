"""The club's mark, traced from its own artwork into parts a 3D scene can build: outlines with their holes, each part named.
Nothing is redrawn: every edge is the artwork's edge (enlarged and smoothed first, so it is a curve and not a staircase)."""
import os
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parts(k=8):
    """[(kind, [polygon, ...])] in units of the mark's height, y up, centred. kind: urban0-4 | rim | ball | dot | word"""
    a = cv2.imread(ROOT + "/brand/national/up-logo-national.png", -1).astype(np.float32); a = np.clip(a[..., :3].mean(2) * a[..., 3] / 255, 0, 255).astype(np.uint8); h, w = a.shape; a = cv2.copyMakeBorder(a, 6, 6, 6, 6, cv2.BORDER_CONSTANT); b = cv2.GaussianBlur(cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC), (0, 0), k * .55); m = (b > 127).astype(np.uint8)
    cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []; f = lambda c: [((x / k - 6 - w / 2) / h, (h / 2 - (y / k - 6)) / h) for x, y in cv2.approxPolyDP(c, .9, True)[:, 0]]
    for i, c in enumerate(cs):
        if hi[0][i][3] >= 0 or cv2.contourArea(c) < 40 * k: continue
        ps = [f(c)]; j = hi[0][i][2]
        while j >= 0: cv2.contourArea(cs[j]) > 30 * k and ps.append(f(cs[j])); j = hi[0][j][0]
        x, y, bw, bh = [v / k for v in cv2.boundingRect(c)]; x -= 6; y -= 6; cx, cy = x + bw / 2, y + bh / 2; out.append([cx, cy, bw, bh, ps])
    res = []; n = 0
    for cx, cy, bw, bh, ps in sorted(out, key=lambda q: q[0]):
        if y_top(cy, bh) < 5: kind = f"urban{n}"; n += 1
        elif bw > 120: kind = "rim"
        elif 70 < cx < 130 and 195 < cy < 238 and bw < 45: kind = "ball"
        elif 16 < bw < 24 and 16 < bh < 24 and 236 < cy < 340: kind = "dot"
        elif 70 < cx < 130 and 195 < cy < 255: kind = "ball"
        else: kind = "word"
        res.append((kind, ps))
    return res


y_top = lambda cy, bh: cy - bh / 2
if __name__ == "__main__":
    from collections import Counter
    p = parts(); print(Counter(k for k, _ in p), sum(len(q) for _, ps in p for q in ps))
