# -*- coding: utf-8 -*-
"""FORTS, six teams, 6 play, best of 3, five Saturdays: every team meets every other three times. python3 ops/forts-six-sim.py"""
import random, math
from collections import Counter
win = lambda a, b: random.random() < 1 / (1 + math.exp(-(a - b) * 1.4))
rr = []; t = list(range(6))
for _ in range(5): rr.append([(t[i], t[5 - i]) for i in range(3)]); t = [t[0], t[-1]] + t[1:-1]
NIGHTS = [[rr[(n * 3 + k) % 5] for k in range(3)] for n in range(5)]
c = Counter(tuple(sorted(b)) for n in NIGHTS for r in n for b in r); assert len(c) == 15 and set(c.values()) == {3}
for size in (8, 10):
    for last in (1, 2):
        N = 4000; random.seed(2); mid = ch = tie = near = zero = 0
        for _ in range(N):
            sk = sorted((random.gauss(0, 1) for _ in range(6 * size)), reverse=True); H = [[] for _ in range(6)]
            for i in range(0, 6 * size, 6):
                for h, s in zip(range(6) if i // 6 % 2 == 0 else range(5, -1, -1), sk[i:i + 6]): H[h].append(s)
            F = [6] * 6; L = lambda: F.index(max(F))
            for n in range(5):
                T = [random.sample(h, 6) for h in H]
                if n == 3: m = L()
                if n == 4: b4 = L(); near += sum(max(F) - f <= 6 * last for f in F)
                for r in NIGHTS[n]:
                    for x in T: random.shuffle(x)
                    for a, b in r:
                        w = sum(win(sum(T[a][i:i + 2]) / 2, sum(T[b][i:i + 2]) / 2) for i in (0, 2, 4)); W, l = (a, b) if w > 1 else (b, a); k = min(last if n == 4 else 1, F[l]); F[l] -= k; F[W] += k
            mid += m == L(); ch += b4 != L(); tie += F.count(max(F)) > 1; zero += min(F) == 0
        print(size, "a team, last night x", last, "| leader after 3 wins", mid / N, "| lead changes last night", ch / N, "| tied for first", tie / N, "| a team on 0", zero / N, "| teams within reach", near / N)
