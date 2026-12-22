# -*- coding: utf-8 -*-
"""Scenes for OPEN ROAD: cameras, cars and the paint on the tarmac. Writes scenes.json for render.mjs."""
import base64, io, json, math, os, sys
from PIL import Image, ImageDraw
C = {"red": [.62, .045, .03], "yellow": [.80, .42, .03], "blue": [.02, .20, .36], "white": [.72, .68, .58], "green": [.04, .22, .11], "orange": [.80, .20, .02], "teal": [.03, .34, .32], "pink": [.70, .13, .20], "black": [.035, .035, .04]}
RIVALS = [("Aamir Al Saadi", 58, "blue"), ("Hassan Salhi", 55, "red"), ("Qusai", 51, "yellow"), ("Hamed Amri", 44, "white"), ("Majdi", 41, "teal"), ("Omer Al Rusheidi", 35, "orange"), ("Hamza", 30, "green"), ("Basil", 26, "pink")]
LIVE = [(("Hassan Salhi", "Zak"), ("Hamza", "Omer Al Rusheidi"), 5, 4, "red", "yellow"), (("Aamir Al Saadi", "Nawaf Wahaibi"), ("Qusai", "Anas"), 3, 3, "blue", "orange"),
        (("Hamed Amri", "Sulieman"), ("amjad", "Basil"), 2, 5, "white", "green"), (("Majdi", "Talal Hasni"), ("Mutaz Zadjali", "Faris Namaani"), 0, 1, "teal", "pink")]
SUN_TOP = [-.80, .40, .28]


def b64(im):
    b = io.BytesIO(); im.save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def track():
    """Six ticks and a chequered line, painted across the road. Texture runs x across, z along (up)."""
    im = Image.new("RGBA", (256, 1536), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for r in range(4):
        for k in range(12):
            d.rectangle([k * 256 / 12, 40 + r * 22, (k + 1) * 256 / 12, 40 + (r + 1) * 22], fill=(238, 232, 215, 255) if (r + k) % 2 else (18, 18, 18, 255))
    return b64(im)


def zc(p):                       # points -> distance along the convoy road
    return (p - 42) * 1.55


def zg(g):                       # games won -> distance along a court's road
    return -17.5 + g * 6.1


S = {"poster": dict(w=1080, h=1920, ro=[-6.6, 1.75, 13.2], ta=[1.0, 4.0, 0], fov=54, sun=[-.80, .27, -.10], curve=.5, seed=1.3, dune=1.5, haze=.0034, cars=[[-1.7, 3.6, .10, C["red"]], [2.2, -13, .0, C["yellow"]], [-1.0, -34, -.12, C["blue"]]]),
     "convoy": dict(w=1080, h=1920, ro=[-7, 96, -30], ta=[0, 0, 0], up=[0, 0, 1], fov=34, sun=SUN_TOP, curve=0, dune=.9, seed=.4, haze=.0001, cars=[[(-1.95 if i % 2 else 1.95), zc(p), 0, C[c]] for i, (_, p, c) in enumerate(RIVALS)]),
     "arrive": dict(w=1080, h=1920, ro=[-5.2, 1.35, 9.6], ta=[.9, 2.9, 0], fov=50, sun=[-.55, .36, .60], curve=.3, seed=2.2, dune=1.5, haze=.0034, cars=[[.6, .6, .42, C["blue"]]]),
     "garage": dict(w=1080, h=900, ro=[-6.2, 2.1, 8.2], ta=[.1, 1.25, 0], fov=33, sun=[-.72, .38, .35], curve=.2, seed=3.1, dune=1.4, haze=.003, cars=[[0, 0, .10, C["teal"]]])}
for i, (l, r, x, y, a, b) in enumerate(LIVE):
    S[f"court{i + 1}"] = dict(w=1080, h=240, ro=[13, 47, 0], ta=[0, 0, 0], up=[-1, 0, 0], fov=12.3, sun=[-.55, .42, .55], curve=0, half=4.4, dune=.8, seed=i * .7, haze=.0001, lanes=2,
                              paint=dict(src=track(), box=[0, 0, 8.0, 48]), cars=[[-2.15, zg(x), 0, C[a]], [2.15, zg(y), 0, C[b]]])


def project(sc, x, y, z):
    """World point -> pixel, the shader's own camera."""
    ro, ta, up = sc["ro"], sc["ta"], sc.get("up", [0, 1, 0])
    sub = lambda a, b: [p - q for p, q in zip(a, b)]; dot = lambda a, b: sum(p * q for p, q in zip(a, b))
    cr = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    nz = lambda a: [p / math.sqrt(dot(a, a)) for p in a]
    w = nz(sub(ta, ro)); u = nz(cr(up, w)); v = cr(w, u); d = sub([x, y, z], ro); k = 1 / math.tan(math.radians(sc["fov"]) / 2) / dot(d, w)
    return sc["w"] / 2 + dot(d, u) * k * sc["h"] / 2, sc["h"] / 2 - dot(d, v) * k * sc["h"] / 2


if __name__ == "__main__":
    json.dump(S, open(sys.argv[1], "w"))
