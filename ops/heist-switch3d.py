# -*- coding: utf-8 -*-
"""MUSCAT HEIST EP.08 "NO WAY BACK": THE SWITCH (27 Dec 2026), the game version rethought. One dusk city seen from above; the camera drops on a
player, whips up, crosses town and drops on the next: fifth, fourth, third, second, first. Then every route on the map runs to the club.
This file is the city, the clock and the camera; the paintings, words and sound are heist-switch.py.
  python3 ops/heist-switch3d.py <first> <last> [step]      W=720 SPP=10 OUT=<dir>   FR='[..]'   (24 fps, resumable)"""
import json, math, os, random, shutil, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, B = 24, .625                                           # 96 bpm: a beat is exactly 15 frames
cl = lambda v: max(0., min(1., v)); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(cl(v)); lerp = lambda a, b, u: a + (b - a) * u
HFOV = 42
HWY = lambda x: 300 + 26 * math.sin(x / 170)                # the coast road
COAST = lambda x: 372 + 26 * math.sin(x / 170) + 9 * math.sin(x / 41 + 1)
CAR = lambda t: -150 + 27 * (t - 24 * B)                    # Hassan's x on it
def hassan(t): x = CAR(t); return (x, HWY(x) - 4.2)
CLUB = (32, 19)
#      name, where, lands, leaves, heading (0 = north up)
ST = [("HAMED", (17.5, 31.2), 4 * B, 6.7 * B, .30), ("ALMUNTASER", (205, 96), 9 * B, 11.7 * B, -.55), ("QUSAI", (-158, 148), 14 * B, 16.7 * B, .5),
      ("AAMIR", (-178, -168), 19 * B, 22 * B, -.3), ("HASSAN", None, 28 * B, 32 * B, -math.pi / 2 + .35)]
ROUTE = 34.4 * B; LIT = [40 * B, 41 * B, 42 * B, 43 * B]; CARD = 42.4 * B; DUR = 48 * B; N = round(DUR * FPS); NIGHT = (32 * B, 38.5 * B)
WHO = ["ALMUNTASER", "QUSAI", "AAMIR", "HASSAN"]; BAY = [15.8, 26., 36.2, 46.4]; SIDE = [1, -1, -1, 1]; DRIVE = 2.3      # who pulls in as each court lights, into which bay, from which side
def arrive(k, t):
    """A car coming in off the street: where, and which way it points."""
    x, s = BAY[k], SIDE[k]; A, C, r = 52., 21.4, 5.; L = A - r + r * math.pi / 2 + C - r; u = cl((t - LIT[k] + DRIVE) / DRIVE); q = L * (1 - (1 - u) ** 1.7)
    if q < A - r: return x + s * (A - q), -30., math.pi if s > 0 else 0.
    if q < A - r + r * math.pi / 2: a = (q - A + r) / r; return x + s * (r - r * math.sin(a)), -30 + r * (1 - math.cos(a)), (math.pi - a) if s > 0 else a
    return x, -30 + r + q - (A - r + r * math.pi / 2), math.pi / 2
at = lambda i, t: ST[i][1] or hassan(t)
LOW, TILT = 10., math.radians(50); LO = (13, 17, 11.5, 15, 13); DOWN = .58      # each place's own height; on the ground this long before the picture comes in
def cam(t):
    """What the camera looks at, its height, its tilt from straight down, its heading."""
    tilt = lambda h: TILT * (1 - ss(math.log(max(h, 18) / 18) / math.log(6)))
    if t <= ST[0][2]:                                       # the first fall
        u = cl(t / (ST[0][2] - DOWN)); q = cl((u - .16) / .84); h = math.exp(lerp(math.log(930 - 60 * u), math.log(LO[0]), 1 - (1 - q ** 1.9) ** 1.5)) - max(0, t - ST[0][2] + DOWN); p = ss(q * 1.35); a = at(0, t)
        return lerp(10, a[0], p), lerp(70, a[1], p), h, tilt(h), lerp(-.10, ST[0][4], ss(u))
    for i in range(4):
        L, l = ST[i][3], ST[i + 1][2]
        if t <= ST[i][3]: a = at(i, t); return (*a, LO[i] - DOWN, TILT, ST[i][4])
        if t <= l:
            u = cl((t - L) / (l - DOWN - L)); big = i == 3; hm = 900 if big else 430; a, b = at(i, t), at(i + 1, t); up, dn = (.26, .74) if big else (.38, .60)
            k = (1 - (1 - cl(u / up)) ** 2.2) * (1 - cl((u - dn) / (1 - dn)) ** (2.2 if big else 1.8)) ** 1.5; h = math.exp(lerp(math.log(LO[i] if u < .5 else LO[i + 1]), math.log(hm), k)) - max(0, t - l + DOWN); p = ss((u - .08) / .80)
            x, y = lerp(a[0], b[0], p), lerp(a[1], b[1], p)
            if big: c = ss(u / .26) * (1 - ss((u - .72) / .26)); p = ss((u - .66) / .3); x, y = lerp(lerp(a[0], b[0], p), 0, c), lerp(lerp(a[1], b[1], p), 60, c)
            return x, y, h, tilt(h), lerp(ST[i][4], ST[i + 1][4], ss((u - .1) / .8)) if not big else lerp(lerp(ST[i][4], ST[i + 1][4], ss((u - .72) / .27)), 0, c)
    a = at(4, t); L = ST[4][3]
    if t <= L: return (*a, LO[4] - DOWN, TILT, ST[4][4])
    u = cl((t - L) / (2.2 * B)); k = 1 - (1 - u) ** 2.4; f = ss((t - 36.6 * B) / (4.2 * B)); g = ss((t - 37 * B) / (6 * B)); d = cl((t - 40 * B) / (8 * B)); h = math.exp(lerp(lerp(math.log(LO[4]), math.log(900), k), math.log(66), f)) - 7 * d; e = lerp(tilt(h) if f < .01 else 0, math.radians(50), ss((t - 38 * B) / (3.6 * B))); p = ss(u)
    x, y = lerp(a[0], 0, p), lerp(a[1], 60, p); return lerp(x, 33.5, f), lerp(y, 21, f), h, e, lerp(lerp(ST[4][4], 0, ss(u)), .16 + .10 * d, g)
def eye(t):
    x, y, h, e, psi = cam(t); f = (math.sin(psi), math.cos(psi)); k = h * math.tan(e); return (x - f[0] * k, y - f[1] * k, h), e, psi
def project(t, P, W=1080, H=1920):
    """A place on the map -> the picture."""
    E, e, psi = eye(t); d = np.subtract((*P, 0) if len(P) == 2 else P, E); r = np.array([math.cos(psi), -math.sin(psi), 0]); f = np.array([math.sin(psi) * math.sin(e), math.cos(psi) * math.sin(e), -math.cos(e)]); u = np.cross(r, f); z = d @ f; k = W / 2 / math.tan(math.radians(HFOV / 2)); return W / 2 + k * (d @ r) / z, H / 2 - k * (d @ u) / z, z


def city():
    import bpy, importlib.util
    from mathutils import Vector, Matrix
    s_ = importlib.util.spec_from_file_location("c3", ROOT + "/ops/club3d.py"); C = importlib.util.module_from_spec(s_); s_.loader.exec_module(C); X, D = C.X, bpy.data; X.SP = os.environ["OUT"] + "-tex"; os.makedirs(X.SP, exist_ok=True); shutil.copy(ROOT + "/brand/club-3d/tex/sign.ttf", X.SP + "/anton.ttf"); R = random.Random(8)
    X.start(0); S = bpy.context.scene; C.MT.clear(); C.LIGHTS.clear(); C.materials(True); MT = C.MT
    def m(n, hx, ro=.85, em=0, ec=None): MT[n] = X.mat(n, C.srgb(hx), ro, 0, **({"Emission_Color": C.srgb(ec or hx), "Emission_Strength": em} if em else {}))[0]; return MT[n]
    for n, h in (("w1", "f4ece4"), ("w2", "e6d6c8"), ("w3", "d6bba8"), ("w4", "b99a92"), ("roof", "a8928e"), ("ac", "8f8490"), ("tar", "332d44"), ("tar2", "3b3450"), ("sand", "8c6460"), ("rock", "7d4a4c"), ("fort", "c98d5e"), ("fort2", "a86f4b"), ("park", "4f6b3f"), ("beach", "dcae83"), ("kerb", "cdbfb6"), ("redcar", "e0142a"), ("black", "14121c"), ("cwhite", "f2ede6"), ("cgrey", "77748a"), ("skin", "a8683f"), ("tyre", "0b0a10"), ("gold", "e8a93c"), ("green2", "2e5b3a"), ("hair", "17110f"), ("seat", "5a1420"), ("orangeT", "f0673a"), ("navyT", "20264a")): m(n, h, .3 if n in ("redcar", "black", "cwhite", "cgrey") else .85)
    m("line", "f3e6d2", .8, .25); m("won", "ffb04a", .5, 3.2); m("wdark", "2c2946", .25); m("hl", "fff0cf", .5, 30); m("tl", "ff2018", .5, 9); m("lampO", "ffb45e", .5, 26); m("glowG", "ffb02a", .5, 9); m("sirR", "ff1230", .5, 0.01); m("sirB", "2050ff", .5, 0.01); m("foam", "ffe6d8", .8, .15); m("cash", "7fae6a", .9); m("ballY", "e4f04a", .8, 5)
    sea = X.mat("sea", C.srgb("3a2a66"), .16, 0)[0]; nt = sea.node_tree; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .11; n.inputs["Detail"].default_value = 5; tc = nt.nodes.new("ShaderNodeTexCoord"); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = 2.4; nt.links.new(tc.outputs["Object"], n.inputs[0]); nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"]); MT["sea"] = sea
    def pool(n, col, k):                                    # a pool of light lying on the ground
        q = D.materials.new(n); q.use_nodes = True; T = q.node_tree; T.nodes.clear(); L = T.links; o = T.nodes.new("ShaderNodeOutputMaterial"); a = T.nodes.new("ShaderNodeAddShader"); e = T.nodes.new("ShaderNodeEmission"); r = T.nodes.new("ShaderNodeBsdfTransparent"); uv = T.nodes.new("ShaderNodeUVMap"); g = T.nodes.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"; p = T.nodes.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 1.7; mu = T.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = k
        e.inputs[0].default_value = col; L.new(uv.outputs[0], g.inputs[0]); L.new(g.outputs[1], p.inputs[0]); L.new(p.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], e.inputs[1]); L.new(e.outputs[0], a.inputs[0]); L.new(r.outputs[0], a.inputs[1]); L.new(a.outputs[0], o.inputs[0]); MT[n] = q; return q
    pool("pO", (1, .42, .10, 1), .55); pool("pW", (1, .80, .50, 1), .8); pool("pR", (1, .02, .05, 1), .01); pool("pB", (.03, .12, 1, 1), .01); pool("pG", (1, .55, .08, 1), 2.2); pool("pC", (.8, .9, 1, 1), .01)
    def disc(n, places):                                    # (x, y, z, rx, ry, turn)
        v, f, uv = [], [], []
        for x, y, z, a, b, w in places:
            k = len(v); c, s = math.cos(w), math.sin(w); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; v += [(x + p * a * c - r * b * s, y + p * a * s + r * b * c, z) for p, r in q]; f.append((k, k + 1, k + 2, k + 3)); uv += q
        o = X.mesh("pool", v, f, MT[n], False); l = o.data.uv_layers.new(); [setattr(l.data[i], "uv", u) for i, u in enumerate(uv)]; o.visible_shadow = False; return o
    BX = {}; bx = lambda n, *b: BX.setdefault(n, []).extend(b)
    # ground, sea, beach
    xs = np.linspace(-900, 900, 181); strip = lambda n, lo, hi, z: X.mesh(n, [(x, lo(x), z) for x in xs] + [(x, hi(x), z) for x in xs], [(i, i + 1, 181 + i + 1, 181 + i) for i in range(180)], MT[n], False)
    C.flat("land", -900, -900, 1800, 1330, -.12, MT["sand"]); strip("sea", lambda x: COAST(x), lambda x: 1500, .05); strip("beach", lambda x: HWY(x) + 13, lambda x: COAST(x) + 1, .02); strip("foam", lambda x: COAST(x) - .8, lambda x: COAST(x) + 1.6 + 1.2 * math.sin(x / 9), .09); strip("foam", lambda x: COAST(x) + 6 + 2 * math.sin(x / 13), lambda x: COAST(x) + 7 + 2.4 * math.sin(x / 13), .08)
    # the coast road: two ways, a planted middle
    strip("tar", lambda x: HWY(x) - 11.5, lambda x: HWY(x) + 11.5, .0); strip("park", lambda x: HWY(x) - 1.1, lambda x: HWY(x) + 1.1, .10)
    for o in (-11, -1.5, 1.5, 11): strip("line", lambda x, o=o: HWY(x) + o - .1, lambda x, o=o: HWY(x) + o + .1, .02)
    P_ = []
    for x in range(-640, 640, 1):
        if x % 9 < 4:
            for o in (-4.8, -8, 4.8, 8): bx("line", ((x, HWY(x) + o, .02), (1.02, .16, .01), math.atan((HWY(x + 1) - HWY(x)))))
        if x % 34 == 0 and not -130 < x < -50: bx("ac", ((x, HWY(x), 4.4), (.2, .2, 8.8), 0), ((x, HWY(x), 8.8), (.2, 6, .16), 0)); bx("lampO", ((x, HWY(x) - 3, 8.7), (.5, 1.1, .1), 0), ((x, HWY(x) + 3, 8.7), (.5, 1.1, .1), 0)); P_ += [(x, HWY(x) - 5, .05, 13, 10, 0), (x, HWY(x) + 5, .05, 13, 10, 0)]
    # streets: a loose grid that stops at the hills and the coast road
    VX = [-478, -402, -330, -240, -205, -118, -44, -28, 74, 118, 166, 240, 306, 344, 430, 486]; HY = [-262, -214, -120, -46, -28, 60, 116, 180, 240]; ZONES = [(-22, 74, -26, 58), (-216, -138, -190, -122), (173, 238, 62, 116), (-198, -122, 118, 170)]
    ok = lambda x, y, r=0: near(x, y) > 11 + 1.6 * r and not any(a - r < x < b + r and c - r < y < d + r for a, b, c, d in ZONES)
    for x in VX: bx("tar2", ((x, 0, -.04), (8.4, 575, .06), 0)); bx("line", *[((x, y, .0), (.16, 2.4, .012), 0) for y in range(-285, 285, 8)])
    for y in HY: bx("tar2", ((0, y, -.045), (1010, 8.4, .06), 0)); bx("line", *[((x, y, .0), (2.4, .16, .012), 0) for x in range(-500, 500, 8)])
    for x in VX:
        for y in range(-270, 285, 37): bx("ac", ((x + 5, y, 3.4), (.14, .14, 6.8), 0)); bx("lampO", ((x + 4, y, 6.8), (.9, .35, .1), 0)); P_.append((x + 2, y, .04, 10, 10, 0))
    for y in HY:
        for x in range(-490, 500, 41): bx("ac", ((x, y - 5, 3.4), (.14, .14, 6.8), 0)); bx("lampO", ((x, y - 4, 6.8), (.35, .9, .1), 0)); P_.append((x, y - 2, .04, 10, 10, 0))
    A_, B_ = (-505, -112), (510, 252); L_ = math.hypot(B_[0] - A_[0], B_[1] - A_[1]); W_ = math.atan2(B_[1] - A_[1], B_[0] - A_[0])      # the boulevard across town
    BLV = lambda q, o=0: (A_[0] + q * math.cos(W_) - o * math.sin(W_), A_[1] + q * math.sin(W_) + o * math.cos(W_)); near = lambda x, y: abs(-(x - A_[0]) * math.sin(W_) + (y - A_[1]) * math.cos(W_)); bx("tar", ((*BLV(L_ / 2), -.005), (L_, 21, .02), W_)); bx("park", ((*BLV(L_ / 2), .05), (L_, 2, .2), W_))
    for q in range(10, int(L_), 30):
        for o in (-6, 6): bx("lampO", ((*BLV(q, o * .5), 8), (.5, 1.2, .1), W_)); P_.append((*BLV(q, o), .05, 13, 11, W_))
        bx("line", *[((*BLV(q + z, o), .012), (3, .16, .01), W_) for z in (0, 10, 20) for o in (-5.4, 5.4)])
    P_ = [q for q in P_ if not (-14 < q[0] < 84 and -66 < q[1] < -9)]; disc("pO", P_)
    # houses: white boxes with parapets, tanks and air conditioners
    def house(x, y, w, d, h, a=0):
        c, s = math.cos(a), math.sin(a); T = lambda p, q: (x + p * c - q * s, y + p * s + q * c); wm = R.choice(("w1", "w1", "w2", "w3", "w4")); bx(wm, ((x, y, h / 2), (w, d, h), a)); bx("roof", ((x, y, h + .02), (w - .7, d - .7, .06), a))
        for p, q, ww, dd in ((0, d / 2 - .15, w, .3), (0, -d / 2 + .15, w, .3), (w / 2 - .15, 0, .3, d), (-w / 2 + .15, 0, .3, d)): bx(wm, ((*T(p, q), h + .4), (ww, dd, .8), a))
        if w > 7: p, q = R.uniform(-.25, .25) * w, R.uniform(-.25, .25) * d; bx(wm, ((*T(p, q), h + 1.3), (3.2, 3.2, 2.6), a)); bx("roof", ((*T(p, q), h + 2.65), (3.4, 3.4, .14), a))
        for _ in range(R.randint(1, 4)): p, q = R.uniform(-.4, .4) * w, R.uniform(-.4, .4) * d; bx(R.choice(("ac", "cwhite", "ac")), ((*T(p, q), h + .5), (R.uniform(.8, 1.5), R.uniform(.7, 1.2), .9), a))
        for k in range(max(1, int(h // 3.2))):
            for i in range(int(w // 3)):
                for sg in (-1, 1): bx("won" if R.random() < .42 else "wdark", ((*T((i + .5) * w / int(w // 3) - w / 2, sg * (d / 2 + .02)), 1.9 + 3.2 * k), (1.1, .08, 1.4), a))
            for i in range(int(d // 3)):
                for sg in (-1, 1): bx("won" if R.random() < .42 else "wdark", ((*T(sg * (w / 2 + .02), (i + .5) * d / int(d // 3) - d / 2), 1.9 + 3.2 * k), (.08, 1.1, 1.4), a))
    trees = []
    vs = [-505] + VX + [510]; hs = [-300] + HY + [283]
    for x0, x1 in zip(vs, vs[1:]):
        for y0, y1 in zip(hs, hs[1:]):
            a, b, c, d = x0 + 7, x1 - 7, y0 + 7, y1 - 7
            if b - a < 9 or d - c < 9: continue
            big = R.random() < .20; g_ = R.choice((15, 17, 19, 24)) if not big else 34; nx, ny = max(1, round((b - a) / g_)), max(1, round((d - c) / g_)); green = R.random() < .11 and ok((a + b) / 2, (c + d) / 2)
            if green: bx("park", (((a + b) / 2, (c + d) / 2, -.03), (b - a, d - c, .08), 0))
            for i in range(nx):
                for j in range(ny):
                    cw, ch = (b - a) / nx, (d - c) / ny; x, y = a + (i + .5) * cw, c + (j + .5) * ch
                    if not ok(x, y, 5): continue
                    if green or R.random() < .10: trees += [(x + R.uniform(-6, 6), y + R.uniform(-6, 6)) for _ in range(3)]; continue
                    house(x + R.uniform(-1, 1), y + R.uniform(-1, 1), cw * R.uniform(.55, .82), ch * R.uniform(.55, .82), R.choice((14, 18, 24, 11)) if big else R.choice((4, 4.4, 7.4, 7.4, 7.8, 10.8, 14 if R.random() < .3 else 7)), 0 if big else R.choice((0, 0, .09, -.07, .16))); R.random() < .5 and trees.append((x + cw * .46, y + ch * .42))
    # the hills behind the town
    n = 150; gx, gy = np.linspace(-900, 900, n), np.linspace(-900, -285, 60); GX, GY = np.meshgrid(gx, gy); rr = np.random.default_rng(4); Z = np.zeros_like(GX)
    for f, a in ((190, 1), (92, .55), (44, .32), (21, .17), (11, .08)): th = rr.random() * 6; Z += a * (1 - 2 * np.abs(np.sin((GX * math.cos(th) + GY * math.sin(th)) / f + rr.random() * 6 + 1.3 * np.sin(GX / f / 1.7 + rr.random() * 6)))) 
    Z = np.maximum(0, (Z + 1.5)) * 26 * np.clip((-300 - GY) / 130, 0, 1) ** .8 - 1; X.mesh("hill", [tuple(p) for p in np.stack([GX, GY, Z], -1).reshape(-1, 3)], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(59) for i in range(n - 1)], MT["rock"], False)
    # cars
    def car(par, body, roof=True, parked=False, police=False, trunk=False, big=1.0):
        e = D.objects.new("car", None); bpy.context.collection.objects.link(e); q = {}; b = lambda n, *z: q.setdefault(n, []).extend(z); k = big
        b(body, ((0, 0, .62 * k), (4.5, 1.86, .55 * k), 0), ((1.35, 0, .82 * k), (1.7, 1.7, .22 * k), 0)); b("tyre", *[((x, y, .34), (.72, .26, .68), 0) for x in (-1.4, 1.4) for y in (-.88, .88)])
        if roof: b("wdark", ((-.35, 0, 1.08 * k), (2.5, 1.62, .5 * k), 0)); b(body, ((-.45, 0, 1.36 * k), (1.75, 1.5, .10), 0))
        else: b("seat", ((-.35, 0, .92), (2.0, 1.5, .10), 0), ((-.75, .4, 1.15), (.25, .6, .6), 0), ((-.75, -.4, 1.15), (.25, .6, .6), 0), ((-1.35, 0, 1.0), (.5, 1.3, .3), 0)); b("wdark", ((.62, 0, 1.12), (.12, 1.55, .5), Matrix.Rotation(-.5, 3, "Y"))); b(body, ((-1.95, 0, .95), (.7, 1.7, .16), 0)); b("cash", *[((R.uniform(-1.7, -1.1), R.uniform(-.5, .5), 1.2 + .03 * i), (.36, .18, .03), R.random() * 3) for i in range(16)])
        parked or b("hl", *[((2.26, y, .72 * k), (.05, .42, .14), 0) for y in (-.62, .62)]); parked or b("tl", *[((-2.27, y, .78 * k), (.05, .46, .13), 0) for y in (-.62, .62)])
        if police: b("black", ((-.4, 0, 1.45), (.35, 1.4, .10), 0)); b("sirR", ((-.4, .38, 1.55), (.32, .62, .16), 0)); b("sirB", ((-.4, -.38, 1.55), (.32, .62, .16), 0))
        for n_, z in q.items(): o = C.boxes("cb", z, MT[n_]); o.parent = e; md = o.modifiers.new("b", "BEVEL") if n_ in (body, "wdark") else None; md and (setattr(md, "width", .14), setattr(md, "segments", 2))
        if not parked: o = disc("pW", [(7.6, 0, .06, 6.2, 2.4, 0)]); o.parent = e
        if police: [setattr(disc(n_, [(-.4, s * 2, .07, 8, 8, 0)]), "parent", e) for n_, s in (("pR", 1), ("pB", -1))]
        return e
    def person(x, y, z, a, shirt, arm=0, sit=False):
        e = D.objects.new("man", None); bpy.context.collection.objects.link(e); q = lambda n, r, c, sc: (bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r, location=c), setattr(bpy.context.object, "scale", sc), bpy.context.object.data.materials.append(MT[n]), setattr(bpy.context.object, "parent", e), bpy.ops.object.shade_smooth())
        h = .85 if sit else 1.45; q(shirt, .26, (0, 0, h - (0 if sit else .12)), (.75, 1.05, 1.15 if sit else 1.55)); q("skin", .125, (.03, 0, h + .43), (1, .9, 1.15)); q("hair", .13, (-.02, 0, h + .49), (1, 1, .9)); [q("skin", .07, (.24, s * .3, h + .02 + arm * (s > 0)), (3.0, .9, .9)) for s in (-1, 1)]
        if not sit: [q("black", .12, (0, s * .12, .58), (1, 1, 4.8)) for s in (-1, 1)]
        q("black", .16, (.62, .34, h + .1 + arm), (1, .2, 1.2)); e.location = (x, y, z); e.rotation_euler = (0, 0, a); return e
    MOV = []                                                # who drives where: (object, function of time)
    red = car(None, "redcar", False); person(.05, .40, .02, 0, "black", .2, True).parent = red; MOV.append((red, lambda t: (*hassan(t), .02, math.atan((HWY(CAR(t) + 1) - HWY(CAR(t)))))))
    for dx, dy, ph in ((13.5, 1.2, 0), (21, -4.2, 2), (30, 2.6, 4)): p = car(None, "cwhite", police=True); MOV.append((p, lambda t, dx=dx, dy=dy, ph=ph: (lambda x: (x, HWY(x) - 4.2 + dy * .8 + .5 * math.sin(t * 1.7 + ph), .02, math.atan((HWY(x + 1) - HWY(x))) + .05 * math.cos(t * 1.7 + ph)))(CAR(t) - dx + 1.4 * math.sin(t * .9 + ph))))
    for k in range(34):                                     # the rest of the coast road
        w = R.choice((-1, 1)); x0 = -640 + k * 38 + R.uniform(-8, 8); o = R.choice((6.4, 9.6)) * -w; v = 17 * w * R.uniform(.9, 1.1)
        if w > 0 and o == -9.6: o = -9.6
        if w > 0 and o == -6.4: o = -9.6
        MOV.append((car(None, R.choice(("cwhite", "cgrey", "black", "w3")), big=R.choice((1, 1, 1.2))), lambda t, x0=x0, v=v, o=o, w=w: (lambda x: (x, HWY(x) + o, .02, math.atan((HWY(x + 1) - HWY(x))) + (0 if w > 0 else math.pi)))((x0 + v * t + 640) % 1280 - 640)))
    for k in range(26):
        w = R.choice((-1, 1)); q0 = R.uniform(0, L_); v = w * R.uniform(13, 17); MOV.append((car(None, R.choice(("cwhite", "cgrey", "black", "w3")), big=R.choice((1, 1.2))), lambda t, q0=q0, v=v, w=w, o=R.choice((3.6, 7.6)): (*BLV((q0 + v * t) % L_, -o * w), .02, W_ + (0 if w > 0 else math.pi))))
    for k in range(46):
        w = R.choice((-1, 1)); v = w * R.uniform(8, 12); q0 = R.uniform(-300, 300); e = car(None, R.choice(("cwhite", "cgrey", "black", "w3", "cwhite")), big=R.choice((1, 1, 1.25)))
        if R.random() < .5: x = R.choice(VX); MOV.append((e, lambda t, x=x, v=v, q0=q0, w=w: (x + 2 * w, (q0 + v * t + 280) % 540 - 268, .02, math.pi / 2 * w)))
        else: y = R.choice(HY); MOV.append((e, lambda t, y=y, v=v, q0=q0, w=w: ((q0 + v * t + 340) % 980 - 490, y - 2 * w, .02, 0 if w > 0 else math.pi)))
    fix = lambda e, x, y, a: (setattr(e, "location", (x, y, .02)), setattr(e, "rotation_euler", (0, 0, a)))
    # the vault: a walled yard, its round door standing open, gold light coming out
    x, y = ST[1][1]; bx("tar", ((x, y - 6, -.02), (62, 48, .06), 0)); bx("w4", ((x, y + 11, 4), (30, 15, 8), 0), *[((x + a, y + b, 1.1), (c, d, 2.2), 0) for a, b, c, d in ((-31, -6, .5, 48), (31, -6, .5, 48), (-18, -30, 26, .5), (18, -30, 26, .5))]); bx("roof", ((x, y + 11, 8.05), (29, 14, .1), 0)); bx("ac", *[((x + a, y + 12, 8.8), (2.4, 2, 1.5), 0) for a in (-10, -5, 6, 11)])
    for r, z, n_ in ((3.0, 3.42, "ac"), (2.55, 3.36, "glowG")): bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=.25 if n_ == "ac" else .3, location=(x, y + z, 2.9), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(MT[n_])
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.7, depth=.8, location=(x + 4.6, y + 1.4, 2.8), rotation=(math.pi / 2, 0, 1.0)); bpy.context.object.data.materials.append(MT["cgrey"]); bpy.ops.mesh.primitive_torus_add(major_radius=.9, minor_radius=.09, location=(x + 4.25, y + 1.15, 2.8), rotation=(math.pi / 2, 0, 1.0)); bpy.context.object.data.materials.append(MT["gold"])
    disc("pG", [(x, y - .5, .05, 6.5, 6.5, 0)]); bx("fort2", *[((x + a, y + b, .4 + c), (1.5, 1.0, .75), w) for a, b, c, w in ((-3.2, 1.6, 0, .2), (-3.3, 1.5, .78, .4), (-4.9, .9, 0, -.2), (3, -1.6, 0, .9), (-2.4, -1.4, 0, .1))]); bx("gold", *[((x - 3.2 + .35 * (i % 4), y + 1.4 + .3 * (i // 4), 1.65), (.3, .16, .12), .2) for i in range(8)], *[((x - 2.8 + .3 * i, y - 1.4, .85), (.24, .14, .12), .1) for i in range(4)]); person(x, y, 0, -1.4, "navyT", sit=True); bx("fort2", ((x - .1, y, .3), (1.0, 1.2, .6), 0)); fix(car(None, "black", big=1.3), x + 10, y - 7, 2.4); fix(car(None, "black", parked=True, big=1.3), x - 9, y - 5, .6)
    # the car park: a black four-by-four with its back open
    x, y = ST[2][1]; bx("tar", ((x, y, -.02), (62, 44, .06), 0)); bx("line", *[((x - 26 + 3.2 * i, y + b, .015), (.12, 5.4, .012), 0) for i in range(17) for b in (-14, 14)]); e = car(None, "cgrey", big=1.3); fix(e, x + 2.6, y + .5, .25); person(x - .7, y - .2, 0, .2, "cgrey", .1); bx("black", ((x - .2, y + 1.6, .25), (1.1, .6, .5), .3)); bx("cash", *[((x - .35 + .16 * i, y + 1.55 + .06 * (i % 2), .54), (.3, .15, .06), .3 + i) for i in range(4)]); P2 = [(x + a, y + b, .05, 9, 9, 0) for a, b in ((-1, 1), (-18, -4), (18, 5))]; disc("pW", P2)
    bx("lampO", *[((x + a, y + b, 7), (.9, .4, .1), 0) for a, b in ((-18, -4), (18, 5))]); [fix(car(None, R.choice(("cwhite", "cgrey", "w3")), parked=True, big=R.choice((1, 1.2))), x - 24.4 + 3.2 * i, y + b, math.pi / 2) for i in range(16) for b in (-14, 14) if R.random() < .5]
    # the fort on its rock, with a court below it
    x, y = ST[3][1]; v, f = [], []; ring = [(34, 0), (30, 3.4), (24, 7), (21, 9)]
    for r, z in ring: v += [((x - 4) + (r + 2.4 * math.sin(i * 2.7 + r)) * math.cos(i * math.tau / 40), (y + 27) + (r * .62 + 1.6 * math.cos(i * 1.9 + r)) * math.sin(i * math.tau / 40), z - .1) for i in range(40)]
    X.mesh("rock", v, [(k * 40 + i, k * 40 + (i + 1) % 40, (k + 1) * 40 + (i + 1) % 40, (k + 1) * 40 + i) for k in range(3) for i in range(40)] + [tuple(range(120, 160))], MT["rock"], False); fx, fy = x - 4, y + 27
    def drum(a, b, r, h): bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=r, depth=h, location=(a, b, 8.6 + h / 2)); bpy.context.object.data.materials.append(MT["fort"]); bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=r - .8, depth=.1, location=(a, b, 8.65 + h)); bpy.context.object.data.materials.append(MT["fort2"]); bx("fort", *[((a + (r - .35) * math.cos(i * math.tau / 14), b + (r - .35) * math.sin(i * math.tau / 14), 9.1 + h), (.75, 1.1, 1.1), i * math.tau / 14) for i in range(14)])
    drum(fx - 13, fy - 1, 5.2, 9); drum(fx + 13, fy + 3, 4.2, 7)
    for a, b, c, d in ((0, 7, 26, 1.4), (0, -6, 26, 1.4), (13, 0, 1.4, 13), (-13, 0, 1.4, 13)): bx("fort", ((fx + a, fy + b, 11.4), (c, d, 5.8), 0), *[((fx + a + (i - 5) * c / 11 * (c > 5), fy + b + (i - 5) * d / 11 * (d > 5), 14.7), (1.0, 1.0, 1.0), 0) for i in range(11)])
    bx("fort2", ((fx, fy, 8.7), (25, 12, .2), 0)); bx("fort", ((fx + 3, fy + 2.5, 10.5), (8, 6, 4), 0)); bx("ac", ((fx - 13, fy - 1, 21), (.12, .12, 6), 0)); bx("cwhite", ((fx - 11.7, fy - 1, 23.4), (2.6, .05, .5), 0)); bx("redcar", ((fx - 11.7, fy - 1, 22.9), (2.6, .05, .5), 0), ((fx - 12.8, fy - 1, 22.9), (.6, .06, 1.5), 0)); bx("green2", ((fx - 11.7, fy - 1, 22.4), (2.6, .05, .5), 0))
    C.court(x - 10, y - 7, 0, "blue", 9, 0, False) if False else None
    bx("blue", ((x, y - 3, -.02), (24, 14, .06), 0)); bx("line", *[((x + a, y - 3 + b, .02), (c, d, .012), 0) for a, b, c, d in ((-6.95, 0, .06, 10), (6.95, 0, .06, 10), (0, 0, 13.9, .06), (0, 5, 20, .06), (0, -5, 20, .06), (-10, 0, .06, 10), (10, 0, .06, 10))]); bx("steel", *[((x + a, y - 3 + b, 1.6), (.09, .09, 3.2), 0) for a in (-10, -5, 0, 5, 10) for b in (-5, 5)], *[((x, y - 3 + b, 3.2), (20, .08, .08), 0) for b in (-5, 5)]); bx("white", ((x, y - 3, .9), (.05, 10, .07), 0)); bx("fort2", ((x, y, .35), (1.5, 1.0, .7), .1)); person(x, y, .1, -1.5, "redcar", .55, True)
    q = Vector((x + .22, y - .42, 2.0)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.09, location=q); bpy.context.object.data.materials.append(MT["won"]); disc("pW", [(x, y - 1, .05, 7, 7, 0)]); bx("lampO", *[((x + a, y - 8.6, 6.4), (1.0, .4, .12), 0) for a in (-5, 5)]); bx("ac", *[((x + a, y - 8.8, 3.2), (.14, .14, 6.4), 0) for a in (-5, 5)])
    # the club itself: ops/club3d.py's courts, each court's lamps on a switch of its own
    C.flat("site", 4, 3, 54, 37, 0, MT["blue"]); C.flat("park", 4, -14, 60, 19.2, .008, MT["paver"]); C.flat("chk", 18.2, 14, 12.6, 12, .014, MT["check"]); LED, LMP, PL = [], [], []
    for k, a in enumerate(((15, 6, math.pi / 2, "red", 1, 0), (11, 27.2, 0, "red", 2, 1), (34, 27.2, 0, "blue2", 3, 0), (34, 14, 0, "blue2", 4, 0))):
        MT["led"] = C.emit("led%d" % k, (.93, .97, 1, 1), .02); LED.append(MT["led"]); C.LIGHTS.clear(); C.court(*a, True); ls = []
        for p, t in C.LIGHTS: X.light(p, t, 1.1, 0, (.92, .96, 1), .4); ls.append(bpy.context.collection.objects[-1].data)
        LMP.append(ls)
    C.office(True); boxes_ = C.boxes("turf", [((31, 38.1, 1.5), (55, .12, 3.0), 0), ((56.2, 25, 1.5), (.12, 26.5, 3.0), 0), ((4.1, 28, 1.5), (.12, 20, 3.0), 0)], MT["green"]); person(17.5, 31.0, .03, -1.9, "orangeT", .1); bpy.ops.mesh.primitive_uv_sphere_add(radius=.09, location=(18.4, 30.4, 1.9)); bpy.context.object.data.materials.append(MT["won"])
    ch = [C.chair(False), C.chair(True)]
    for a, b, w in ((19.6, 16.4, 2.2), (28.4, 17.2, -1.9), (28.6, 22.4, -1.2), (23.4, 24.2, .1), (20.4, 22.6, .9)): C.inst(ch[1], a, b, .014, w); C.inst(ch[0], a + 1.3 * math.cos(w + 2), b + 1.3 * math.sin(w + 2), .014, w + 1.3)
    [fix(car(None, R.choice(("cwhite", "cgrey", "black", "redcar")), parked=True), 9 + 3.4 * i, -8.6, math.pi / 2) for i in range(14) if i not in (2, 5, 8, 11) and R.random() < .8]
    pol = []
    for k, c_ in enumerate(("black", "cgrey", "cwhite", "redcar")):
        e = car(None, c_, k < 3, big=1.3 if k < 2 else 1.0); k == 3 and [setattr(person(.05, .40, .02, 0, "black", .2, True), "parent", e)]; MOV.append((e, lambda t, k=k: (lambda q: (q[0], q[1], .02 if t > LIT[k] - DRIVE else -30, q[2]))(arrive(k, t))))
    for k, (x, a) in enumerate(((51.5, 2.75), (39.5, .40))): e = car(None, "cwhite", police=True); MOV.append((e, lambda t, x=x, a=a, k=k: (x + (70 + 20 * k) * (1 - ss((t - LIT[3] + 1.5) / 2.1)) ** 1.5, -20 - 9 * (1 - ss((t - LIT[3]) / .7)), .02 if t > LIT[3] - 1.4 else -30, lerp(math.pi, a if k == 0 else math.pi + .35, ss((t - LIT[3]) / .7)))))
    COURTS = [(5, 6, 15, 26, 1), (11, 27.2, 31, 37.2, 0), (34, 27.2, 54, 37.2, 0), (34, 14, 54, 24, 0)]      # court, whose long side runs up the map?
    for k, (x0, y0, x1, y1, up) in enumerate(COURTS):
        spot = [(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b) for a, b in (((.28, .30), (.72, .26), (.30, .74), (.70, .70)) if up else ((.30, .28), (.26, .72), (.74, .30), (.70, .70)))]
        for j, (x, y) in enumerate(spot):
            if k == 1 and j == 0: continue
            e = person(x, y, .03, 0, ("cwhite", "redcar", "navyT", "orangeT", "gold")[(k * 2 + j) % 5], .1); ph = R.uniform(0, 6); MOV.append((e, lambda t, x=x, y=y, k=k, ph=ph, a=math.atan2((y0 + y1) / 2 - y, (x0 + x1) / 2 - x): (x + .8 * math.sin(t * 2.3 + ph), y + .9 * math.sin(t * 1.9 + ph * 2), .03 if t > LIT[k] else -30, a + .3 * math.sin(t * 3 + ph))))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.16, location=(0, 0, 0)); o = bpy.context.object; o.data.materials.append(MT["ballY"]); MOV.append((o, lambda t, sp=spot, k=k: (lambda n, w: (lambda a, b: (lerp(a[0], b[0], w), lerp(a[1], b[1], w), (1.0 + 7.5 * w * (1 - w)) if t > LIT[k] + .3 else -30, 0))(sp[(0, 2, 1, 3)[n % 4]], sp[(2, 1, 3, 0)[n % 4]]))(int(t / 1.05 + k * .4), (t / 1.05 + k * .4) % 1)))
    pals = [C.palm(i) for i in range(3)]; tr = [C.tree(i) for i in range(2)]
    for i in range(16): C.inst(pals[i % 3], 4 + i * 3.4, 42 + R.uniform(-.6, 2), 0, R.uniform(0, 6), R.uniform(.85, 1.1))
    for i in range(-620, 620, 17): -140 < i < -50 or C.inst(pals[R.randrange(3)], i, HWY(i) + 15 + R.uniform(-1, 3), 0, R.uniform(0, 6), R.uniform(.8, 1.2)); i % 2 and not -140 < i < -40 and C.inst(pals[R.randrange(3)], i + 5, HWY(i + 5) - 15 - R.uniform(0, 2), 0, R.uniform(0, 6), R.uniform(.8, 1.2))
    for a, b in trees: C.inst(R.choice(pals) if R.random() < .5 else R.choice(tr), a, b, 0, R.uniform(0, 6), R.uniform(.6, 1))
    for k, (x, y) in enumerate((at(1, 0), at(2, 0), at(3, 0))): [C.inst(R.choice(pals), x + a + R.uniform(-1, 1), y + b, 0, R.uniform(0, 6), 1) for a, b in ((-24, -12), (24, -14), (-22, -2 if k < 2 else -12))]
    for a, b, w in ((-120, 455, .4), (-20, 480, 2.0), (130, 610, .1), (290, 560, -.8), (-190, 640, .9), (60, 520, -.3), (210, 440, 1.2), (-250, 540, 2.2)): bx("cwhite", ((a, b, 1), (9, 2.6, 1.6), w), ((a, b, 2.3), (3, 1.8, 1.4), w)); bx("won", ((a, b, 3.1), (.8, .8, .3), w))
    for n_, b in BX.items(): C.boxes("bt", b, MT[n_])
    # light: a low sun off the sea side, violet everywhere else
    w = S.world; w.node_tree.nodes["Background"].inputs[0].default_value = (.30, .12, .42, 1); BG = w.node_tree.nodes["Background"].inputs[1]
    l = D.lights.new("sun", "SUN"); l.color = (1, .47, .22); l.angle = .02; o = D.objects.new("sun", l); bpy.context.collection.objects.link(o); o.rotation_euler = Vector((.80, -.42, -.46)).to_track_quat("-Z", "Y").to_euler()
    c = X.CAM; c.data.sensor_fit = "HORIZONTAL"; c.data.angle = math.radians(HFOV); c.data.clip_start = .5; c.data.clip_end = 4000; c.data.dof.use_dof = False; S.view_settings.exposure = 0; Cy = S.cycles; Cy.max_bounces = 8; Cy.diffuse_bounces = 1; Cy.glossy_bounces = 2; Cy.transparent_max_bounces = 24; Cy.sample_clamp_indirect = 3; Cy.use_adaptive_sampling = False; Cy.use_light_tree = True; S.render.motion_blur_shutter = .3
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; em = lambda n: MT[n].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; pk = lambda n: next(q for q in MT[n].node_tree.nodes if q.type == "MATH" and q.operation == "MULTIPLY").inputs[1]
    def key(sock, v, f, p="default_value"): setattr(sock, p, v); sock.keyframe_insert(p, frame=f)
    pr = None
    for f in range(-1, N + 2):
        t = f / FPS; E, e, psi = eye(max(0, t)); c.location = E; r = -psi
        c.rotation_mode = "XYZ"; c.rotation_euler = (e, 0, r); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
        for o, fn in MOV: x, y, z, a = fn(t); o.location = (x, y, z); o.rotation_euler = (0, 0, a); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        q = t * 1.15 % 1; on = lambda a: .02 + .5 * max(0, math.sin(2 * math.pi * (q - a + .05))) ** 1.5   # a soft turn from red to blue: a hard flash beside the end card was a strobe
        key(em("sirR"), 26 * on(.05), f); key(em("sirB"), 40 * on(.55), f); key(pk("pR"), 1.5 * on(.05), f); key(pk("pB"), 2.2 * on(.55), f)
        key(pk("pO"), .55 * (1 - .55 * ss((cam(max(0, t))[2] - 70) / 120)) * (.45 if t > 38 * B else 1), f); g = ss((t - NIGHT[0]) / (NIGHT[1] - NIGHT[0])); key(l, 5.4 * (1 - g) ** 1.3 + .02, f, "energy"); key(BG, lerp(.62, .20, g), f)
        for k in range(4): h = 0 if t < LIT[k] else (1 if t > LIT[k] + .22 or (t - LIT[k]) * FPS % 3 < 1.6 else .25); key(LED[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], .02 + 16 * h, f); [key(z, 950 * h, f, "energy") for z in LMP[k]]
    return S


if __name__ == "__main__":
    import time; t0 = time.time(); S = city(); import bpy; print("built", round(time.time() - t0), len(bpy.data.objects), flush=True); OUT = os.environ["OUT"]; os.makedirs(OUT, exist_ok=True)
    a, b = int(sys.argv[1]), int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    need = lambda f: not any(L + .16 < f / FPS < l - .20 for _, _, L, l, _ in ST)     # behind a painting nobody sees the city
    for f in (json.loads(os.environ["FR"]) if "FR" in os.environ else [f for f in range(a, b, st) if need(f)]):
        p = f"{OUT}/{f:04d}.png"
        if os.path.exists(p): continue
        t1 = time.time(); S.frame_set(f); S.render.filepath = p; bpy.ops.render.render(write_still=True); print(f, round(time.time() - t1, 1), flush=True)
