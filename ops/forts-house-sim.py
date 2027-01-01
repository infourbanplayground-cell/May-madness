# -*- coding: utf-8 -*-
"""FORTS, house against house: beat a house, take its fort. 9 nights, 16 players a house, 8 play. python3 ops/forts-house-sim.py"""
import random, math
win = lambda a, b: random.random() < 1 / (1 + math.exp(-(a - b) * 1.4))
RND = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]
def season(start, lastn, sd=0):
    sk = sorted((random.gauss(0, 1) for _ in range(64)), reverse=True); H = [[], [], [], []]
    for i in range(0, 64, 4):
        o = [0, 1, 2, 3]; o = o[::-1] if i // 4 % 2 else o
        for h, s in zip(o, sk[i:i + 4]): H[h].append(s)
    F = [start] * 4; r = dict(tb=0, ties=0, none=0)
    for n in range(9):
        T = [random.sample(h, 8) for h in H]
        if n == 8: r["before"] = F[:]
        for R in RND:
            for t in T: random.shuffle(t)
            for a, b in R:
                P = [[(T[h][i] + T[h][i + 1]) / 2 for i in range(0, 8, 2)] for h in (a, b)]; w = sum(win(x, y) for x, y in zip(*P)); r["ties"] += 1
                if w == 2: r["tb"] += 1; w = 3 if random.random() < .5 else 1
                W, L = (a, b) if w > 2 else (b, a); k = min(lastn if n == 8 else 1, F[L]); r["none"] += k == 0; F[L] -= k; F[W] += k
        if n == 4: r["mid"] = F[:]
    r["F"] = F; return r
for start, lastn in ((6, 1), (6, 2), (8, 2), (10, 2)):
    N = 4000; random.seed(1); S = [season(start, lastn) for _ in range(N)]; f = lambda g: round(sum(map(g, S)) / N, 2)
    print(start, "forts each, last night x", lastn, "| halfway leader wins", f(lambda r: r["mid"].index(max(r["mid"])) == r["F"].index(max(r["F"]))), "| last before finale can still catch up", f(lambda r: max(r["before"]) - min(r["before"]) <= 6 * lastn),
          "| 2nd within reach", f(lambda r: sorted(r["before"])[-1] - sorted(r["before"])[-2] <= 2 * lastn), "| leader changes on last night", f(lambda r: r["before"].index(max(r["before"])) != r["F"].index(max(r["F"]))), "| tied at the end", f(lambda r: r["F"].count(max(r["F"])) > 1), "| 2-2", round(sum(r["tb"] for r in S) / sum(r["ties"] for r in S), 2), "| nothing to take", round(sum(r["none"] for r in S) / sum(r["ties"] for r in S), 3), "| a house ends on 0", f(lambda r: min(r["F"]) == 0))
