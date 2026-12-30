"""THE BANG: the camera and the clock, shared by the 3D (heist-bang3d.py) and the film (heist-bang.py)"""
from heist_chair_cut import s5, YIN, YP
NB = 54      # frames of 3D from the blast to being inside, 24 fps
def cam_at(u):
    """thrown back a little by the blast, then straight in through the hole"""
    k = s5((u - .30) / 1.30); y = -5.2 - .55 * s5(u / .22) * (1 - k) + (YIN + 5.2) * k; r = max(0, (YIN - y) / (YIN + 5.2)); return -.10 * r, y, -.22 * r
def slow(s):
    """film seconds after the blast -> what the 3D shows: the hit at full speed, a second of slow motion while the door is in the air, then full speed again"""
    a, b = .17, 1.17; m = .40; e = .06
    return s if s < a else a + (s - a) * m if s < b else a + (b - a) * m + (s - b) * (m + (1.06 - m) * min(1, (s - b) / .3) * (1 - .5 * min(1, .3 / max(.3, s - b)) if s - b > .3 else .5))
