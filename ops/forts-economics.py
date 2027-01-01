# -*- coding: utf-8 -*-
"""FORTS: what each format earns against the bookings it replaces (owner's figures, 2 Jan 2027). python3 ops/forts-economics.py
Entry 30 for the month, winners 75 each, second 30 each, courts 10 OMR an hour and 80% full. Staff, balls, cafe and sponsors are left out."""
import math, itertools, json
from math import comb
RATE, OCC, ENTRY, W1, W2, MATCHES, OVER, CHANGE = 10, .8, 30, 75, 30, 3, 34, 3
def lost(c, occ=OCC):
    """courts of bookings lost when c of 4 are blocked: each court booked with chance occ, and a customer moves to a free court if there is one"""
    P = [comb(4, d) * occ ** d * (1 - occ) ** (4 - d) for d in range(5)]
    return sum(p * (d - min(d, 4 - c)) for d, p in enumerate(P))
def fmt(T, size, courts, mins, nights=5, occ=OCC, entry=ENTRY, w1=W1, w2=W2, rate=RATE):
    """T teams, all `size` play, every pair plays MATCHES a night"""
    pairs = T * size // 2; m = pairs * MATCHES // 2; par = min(courts, pairs // 2); slots = math.ceil(m / par); play = slots * (mins + CHANGE) - CHANGE
    hrs = math.ceil((play + OVER) / 15) / 4; inc = T * size * entry; prize = size * (w1 + w2); opp = lost(courts, occ) * hrs * rate * nights
    end = 21 * 60 + play; e = end % 1440; return dict(T=T, size=size, courts=courts, mins=mins, nights=nights, players=T * size, m=m, slots=slots, hrs=hrs, end=f"{(e // 60 - 1) % 12 + 1}:{e % 60:02d}", late=end, inc=inc, prize=prize, keep=inc - prize, opp=opp, net=inc - prize - opp, share=prize / inc, hour=(inc - prize) / (courts * hrs * nights))
if __name__ == "__main__":
    print("bookings lost per hour, courts blocked 1-4:", [round(lost(c) * RATE, 1) for c in (1, 2, 3, 4)])
    R = [fmt(T, s, c, mn) for T in (4, 6, 8, 10) for s in (4, 6, 8) for c in (2, 3, 4) for mn in (15, 20) if T * s // 2 * MATCHES % 2 == 0]
    ok = [r for r in R if r["late"] <= 24 * 60 + 30 and r["players"] <= 64]; print(len(R), "tried,", len(ok), "end by 12:30 with up to 64 players")
    for r in sorted(ok, key=lambda r: -r["net"])[:14] + [fmt(6, 6, 4, 20), fmt(4, 4, 2, 20), fmt(4, 6, 4, 20)]:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k not in ("late", "nights", "inc", "prize")})
    for occ in (.5, .6, .7, .8, .9, 1): print(occ, [(f"{T}x6 {mn}", round(fmt(T, 6, 4, mn, occ=occ)["net"])) for T, mn in ((6, 20), (6, 15), (8, 20), (8, 15))])
