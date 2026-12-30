"""THE CHAIR: the camera and the door, shared by the 3D door (heist-chair-door.py) and the painted room behind it (heist-chair.py)."""
import math
LENS = 34.; YP = 13.; YIN = 1.05      # the room is a picture hung at YP; from YIN it fills the frame exactly
s5 = lambda v: (lambda u: u ** 3 * (u * (6 * u - 15) + 10))(min(1, max(0, v)))
TIN, TOUT = 3.9, 2.4; NIN, NOUT = round(TIN * 24), round(TOUT * 24); SLAM, BOLT = 1.05, 2.0      # the last two hits of the music
def inn(t):
    """seconds -> camera y, x, z, door angle, bolts home (0..1)"""
    k = min(1, max(0, t / TIN)); g = 112 * s5((t + .25) / 2.3); y = -5.2 + (YIN + 5.2) * s5(k ** 1.22); r = (YIN - y) / (YIN + 5.2); return y, -.10 * r, -.22 * r, g, 0.
def out(t):
    k = min(1, max(0, t / 1.25)); e = s5(k ** .72); y = YIN - (YIN + 4.9) * e; r = (YIN - y) / (YIN + 5.2); g = 112 * (1 - min(1, max(0, (t - .30) / (SLAM - .30))) ** 2.2); sh = s5((t - BOLT + .10) / .12); return y - .18 * s5((t - 1.1) / 1.3), -.02 * r, -.12 * r, g, sh
depth = lambda y: (YP - YIN) / (YP - y)      # how big the room's picture is, seen from y
