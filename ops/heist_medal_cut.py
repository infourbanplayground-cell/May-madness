"""The door that turns into the medal: when, where and how fast, shared by the 3D and the finish."""
import math
s5 = lambda v: (lambda u: u ** 3 * (u * (6 * u - 15) + 10))(min(1, max(0, v))); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, v)))
T0, T1, HANG, RIB, GLINT, TM = .15, 1.95, 1.8, 2.756, 3.3, 4.6; NM = round(TM * 24)      # turns T0..T1, facing us on the track's first last hit (1.806), the ribbon is in on the second (RIB)
turned = lambda t: s5((t - T0) / (T1 - T0))
def coin_at(t):
    """out of the wall, degrees turned, how thick, swing, drop"""
    k = turned(t); p = -1.0 * s5(t / 1.1); d = t - RIB; bob = -.16 * math.exp(-4.2 * d) * math.sin(11 * d) if d > 0 else 0; sw = .045 * math.exp(-1.1 * d) * math.sin(3.6 * d) if d > 0 else 0
    return p, 360 * k, 1 - .72 * ss((k - .02) / .2), sw, bob
def camera(t, y0, z0): k = s5((t - .15) / 2.2); return y0 + (-7.1 - y0) * k, z0 + (.18 - z0) * k
