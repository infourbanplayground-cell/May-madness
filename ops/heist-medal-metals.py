#!/usr/bin/env python3
"""The gold medal picture in silver and bronze: only the gold parts change, the blue, the ribbon and the shape stay. python3 ops/heist-medal-metals.py <in> <out-silver> <out-bronze> [ribbon-bottom-px: rows above it are left alone]"""
import sys, cv2, numpy as np
a = cv2.imread(sys.argv[1], -1); b = a[..., :3].astype(np.float32) / 255; h = cv2.cvtColor(b, cv2.COLOR_BGR2HSV); H, S, V = h[..., 0], h[..., 1], h[..., 2]; top = int(sys.argv[4]) if len(sys.argv) > 4 else 0
warm = np.clip((b[..., 2] - b[..., 0]) / .10, 0, 1) * np.clip((H - 8) / 7, 0, 1) * np.clip((68 - H) / 8, 0, 1); m = cv2.GaussianBlur(warm, (0, 0), .7); m[:top] = 0; m = m[..., None]
L = (b * np.float32((.11, .55, .34))).sum(2); hi = np.percentile(L[warm > .8], 96); L = np.clip(L / hi, 0, 1.25)
for f, dark, mid, lite, g in ((sys.argv[2], (.16, .13, .12), (.72, .69, .67), (1., .99, .97), .92), (sys.argv[3], (.03, .05, .12), (.16, .33, .64), (.55, .76, 1.), 1.02)):
    t = (L ** g)[..., None]; dark, mid, lite = map(np.float32, (dark, mid, lite)); c = np.where(t < .7, dark + (mid - dark) * t / .7, mid + (lite - mid) * np.clip((t - .7) / .5, 0, 1)); o = a.copy(); o[..., :3] = np.clip(b * (1 - m) + c * m, 0, 1) * 255; cv2.imwrite(f, o, [1, 93])
