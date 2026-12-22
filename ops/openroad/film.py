# -*- coding: utf-8 -*-
"""Frames for a short OPEN ROAD clip: the lead car driving at the camera, then the convoy from above."""
import json, math, sys
import scenes as sc
C, FPS, NA, NB = sc.C, 24, 76, 50
rx = lambda z, k=.5: k * (math.sin(z * .018 + .6) * 16 + math.sin(z * .0071) * 22 - math.sin(.6) * 16)
hd = lambda z, k=.5: math.atan2(rx(z + .5, k) - rx(z - .5, k), 1)
S = {}
for f in range(NA):
    t = f / FPS; z = 3.6 + 19 * t; cars = []
    for dz, dx, c in ((0, -1.7, "red"), (-15.5 + 1.6 * t, 2.1, "yellow"), (-33, -1.6, "blue")):
        q = z + dz; cars.append([rx(q) + dx, q, hd(q), C[c], (f * .37) % 1])
    x0 = rx(z); S[f"a{f:03d}"] = dict(sc.S["poster"], ro=[x0 - 6.6 + 1.1 * t, 1.75 + .25 * t, z + 9.6 - .5 * t], ta=[x0 + 1.0 - .3 * t, 4.0 - .35 * t, z - 3.6], cars=cars)
for f in range(NB):
    t = f / FPS; g = 26 * t; u = min(1, max(0, (t - .3) / 1.5)); e = u * u * (3 - 2 * u); cars = []
    for i, (n, p, c) in enumerate(sc.RIVALS):
        q = sc.zc(p) + (7.6 * e if n == "Majdi" else 0); cars.append([(-1.95 if i % 2 else 1.95), q + g, 0, C[c], (f * .37) % 1])
    b = sc.S["convoy"]; S[f"b{f:03d}"] = dict(b, ro=[b["ro"][0], b["ro"][1], b["ro"][2] + g], ta=[0, 0, g], cars=cars)
json.dump(S, open(sys.argv[1], "w")); print(" ".join(S))
