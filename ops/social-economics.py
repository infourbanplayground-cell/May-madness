# -*- coding: utf-8 -*-
"""A pay-per-night social on Ramadan Saturdays against bookings (10 an hour, 80% full, 4 courts). Night prizes 28 + 16 season share. python3 ops/social-economics.py"""
import math
def soc(players, price, mins, po=0, ko=3, nights=5, prize=44):
    m = players // 2 * 3 // 2; slots = math.ceil(m / 4) + po + ko; play = slots * (mins + 3) - 3; h = math.ceil((play + 34) / 15) / 4; e = 21 * 60 + play; inc = players * price * nights
    return f"{players} at {price}, {mins} min: {slots} slots, ends {(e//60-1)%12+1}:{e%60:02d}, booked {h} h, in {inc}, prizes {prize*nights}, against bookings {inc - prize*nights - h*32*nights:+.0f}"
print("owner's night, 4 h untimed, 32 at 7 / 9:", [(32 * p - 44) * 5 - 640 for p in (7, 9)])
for a in ((32, 9, 20), (32, 9, 15), (40, 9, 15, 1), (48, 9, 15), (48, 8, 15), (48, 7, 15), (48, 9, 15, 0, 2)): print(soc(*a))
for T, p in ((6, 45), (8, 45)): n = T * 6; h = 2.75 if T == 6 else 3.25; print("FORTS", T, "teams at", p, n * p - 630 - h * 32 * 5)
