# -*- coding: utf-8 -*-
"""MUSCAT HEIST EP.08 "NO WAY BACK": THE SWITCH (27 Dec 2026), the game version rethought. One dusk city seen from above; the camera drops on a
player, whips up, crosses town and drops on the next: fifth, fourth, third, second, first. Then every route on the map runs to the club.
The town is the real Al Hail North: brand/club-3d/al-hail-map.json.gz (roads: OpenStreetMap, building outlines: Microsoft, both ODbL, credit them), turned so the club's
courts sit square. This file is the city, the clock and the camera; the paintings, words and sound are heist-switch.py.
  python3 ops/heist-switch3d.py <first> <last> [step]      W=720 SPP=10 OUT=<dir>   FR='[..]'   (24 fps, resumable)"""
import bisect, gzip, json, math, os, random, shutil, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, B = 24, .625                                           # 96 bpm: a beat is exactly 15 frames
cl = lambda v: max(0., min(1., v)); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(cl(v)); lerp = lambda a, b, u: a + (b - a) * u
HFOV = 42
MAP = json.load(gzip.open(ROOT + "/brand/club-3d/al-hail-map.json.gz", "rt"))
class Way:
    """A road as a smooth line: where you are after s metres, and which way it points."""
    def __init__(w, P):
        P = [tuple(map(float, p)) for p in P]
        for _ in range(2): P = [P[0]] + [q for a, b in zip(P, P[1:]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))] + [P[-1]]
        w.P = P; w.S = [0.]
        for a, b in zip(P, P[1:]): w.S.append(w.S[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        w.L = w.S[-1]
    def __call__(w, s, o=0):
        s = max(0, min(w.L - 1e-3, s)); i = max(0, min(len(w.P) - 2, bisect.bisect_right(w.S, s) - 1)); a, b = w.P[i], w.P[i + 1]; u = (s - w.S[i]) / max(1e-9, w.S[i + 1] - w.S[i]); d = lambda k: (lambda q, r: math.atan2(r[1] - q[1], r[0] - q[0]))(w.P[max(0, min(len(w.P) - 2, k))], w.P[max(0, min(len(w.P) - 2, k)) + 1])
        t = d(i); k = i + (1 if u > .5 else -1); t2 = d(k); t += ((t2 - t + math.pi) % math.tau - math.pi) * abs(u - .5) * .999; return a[0] + (b[0] - a[0]) * u - o * math.sin(t), a[1] + (b[1] - a[1]) * u + o * math.cos(t), t
WEST, EAST = Way(MAP["west"]), Way(MAP["east"])             # Sultan Qaboos Street, one line for each direction
UP = lambda x, y: 6.4 * (1 - ss((abs(x + 85) - 60) / 190)) * (1 - ss((abs(y + 205) - 60) / 60)) + .02            # where it flies over the crossing
COAST = lambda x: float(np.interp(x, *zip(*MAP["coast"])))
_S0 = min(range(0, int(WEST.L), 2), key=lambda s: math.hypot(WEST(s)[0] - 200, WEST(s)[1] + 158))
CARS = lambda t: _S0 + 27 * (t - 34.4 * B)                  # Hassan, on his way west towards the club
def hassan(t): return WEST(CARS(t), 1.9)[:2]
CLUB = (32, 19)
#      name, where, lands, leaves, heading (0 = north up)
ST = [("HAMED", (17.5, 31.2), 4 * B, 6.7 * B, .30), ("ALMUNTASER", (120, 400), 9 * B, 11.7 * B, -.55), ("QUSAI", (-384, -34), 14 * B, 16.7 * B, .5),
      ("AAMIR", (190, -380), 19 * B, 22 * B, -.3), ("HASSAN", None, 28 * B, 32 * B, math.pi / 2 + .35)]
ROUTE = 34.4 * B; LIT = [40 * B, 41 * B, 42 * B, 43 * B]; CARD = 42.4 * B; DUR = 48 * B; N = round(DUR * FPS); NIGHT = (32 * B, 38.5 * B)
WHO = ["ALMUNTASER", "QUSAI", "AAMIR", "HASSAN"]; BAY = [15.8, 26., 36.2, 46.4]; DRIVE = 2.3      # who pulls in as each court lights, and into which bay: in by the lane from the service road, along the front, and up
def _lane(x):
    P = [(52, -52), (52, -21.5), (x, -21.5), (x, -8.6)]; r = min(4.2, abs(52 - x) / 2 - .05); Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u = lambda p, q: (lambda n: ((q[0] - p[0]) / n, (q[1] - p[1]) / n))(math.hypot(q[0] - p[0], q[1] - p[1])); d, e = u(b, a), u(b, c)
        for i in range(9): k = i / 8; s, f = (1 - k) ** 2, k * k; Q.append((b[0] + r * (d[0] * s + e[0] * f), b[1] + r * (d[1] * s + e[1] * f)))
    return Way(Q + [P[-1]])
LANE = [_lane(x) for x in BAY]
def arrive(k, t):
    """A car coming in off the street: where, and which way it points."""
    u = cl((t - LIT[k] + DRIVE) / DRIVE); return LANE[k](LANE[k].L * (1 - (1 - u) ** 1.7))
at = lambda i, t: ST[i][1] or hassan(t)
LOW, TILT = 10., math.radians(50); LO = (13, 17, 11.5, 15, 13); DOWN = .58      # each place's own height; on the ground this long before the picture comes in
def cam(t):
    """What the camera looks at, its height, its tilt from straight down, its heading."""
    tilt = lambda h: TILT * (1 - ss(math.log(max(h, 18) / 18) / math.log(6)))
    if t <= ST[0][2]:                                       # the first fall
        u = cl(t / (ST[0][2] - DOWN)); q = cl((u - .16) / .84); h = math.exp(lerp(math.log(2100 - 150 * u), math.log(LO[0]), 1 - (1 - q ** 1.9) ** 1.5)) - max(0, t - ST[0][2] + DOWN); p = ss(q * 1.35); a = at(0, t)
        return lerp(80, a[0], p), lerp(470, a[1], p), h, tilt(h), lerp(-.10, ST[0][4], ss(u))
    for i in range(4):
        L, l = ST[i][3], ST[i + 1][2]
        if t <= ST[i][3]: a = at(i, t); return (*a, LO[i] - DOWN, TILT, ST[i][4])
        if t <= l:
            u = cl((t - L) / (l - DOWN - L)); big = i == 3; hm = 1500 if big else (430, 620, 620)[i]; a, b = at(i, t), at(i + 1, t); up, dn = (.26, .74) if big else (.38, .60)
            k = (1 - (1 - cl(u / up)) ** 2.2) * (1 - cl((u - dn) / (1 - dn)) ** (2.2 if big else 1.8)) ** 1.5; h = math.exp(lerp(math.log(LO[i] if u < .5 else LO[i + 1]), math.log(hm), k)) - max(0, t - l + DOWN); p = ss((u - .08) / .80)
            x, y = lerp(a[0], b[0], p), lerp(a[1], b[1], p)
            if big: c = ss(u / .26) * (1 - ss((u - .72) / .26)); p = ss((u - .66) / .3); x, y = lerp(lerp(a[0], b[0], p), 0, c), lerp(lerp(a[1], b[1], p), 250, c)
            return x, y, h, tilt(h), lerp(ST[i][4], ST[i + 1][4], ss((u - .1) / .8)) if not big else lerp(lerp(ST[i][4], ST[i + 1][4], ss((u - .72) / .27)), 0, c)
    a = at(4, t); L = ST[4][3]
    if t <= L: return (*a, LO[4] - DOWN, TILT, ST[4][4])
    u = cl((t - L) / (2.2 * B)); k = 1 - (1 - u) ** 2.4; f = ss((t - 36.6 * B) / (4.2 * B)); g = ss((t - 37 * B) / (6 * B)); d = cl((t - 40 * B) / (8 * B)); h = math.exp(lerp(lerp(math.log(LO[4]), math.log(1150), k), math.log(66), f)) - 7 * d; e = lerp(tilt(h) if f < .01 else 0, math.radians(50), ss((t - 38 * B) / (3.6 * B))); p = ss(u)
    x, y = lerp(a[0], -20, p), lerp(a[1], 10, p); return lerp(x, 33.5, f), lerp(y, 21, f), h, e, lerp(lerp(ST[4][4], 0, ss(u)), .16 + .10 * d, g)
def eye(t):
    x, y, h, e, psi = cam(t); f = (math.sin(psi), math.cos(psi)); k = h * math.tan(e); return (x - f[0] * k, y - f[1] * k, h), e, psi
def project(t, P, W=1080, H=1920):
    """A place on the map -> the picture."""
    E, e, psi = eye(t); d = np.subtract((*P, 0) if len(P) == 2 else P, E); r = np.array([math.cos(psi), -math.sin(psi), 0]); f = np.array([math.sin(psi) * math.sin(e), math.cos(psi) * math.sin(e), -math.cos(e)]); u = np.cross(r, f); z = d @ f; k = W / 2 / math.tan(math.radians(HFOV / 2)); return W / 2 + k * (d @ r) / z, H / 2 - k * (d @ u) / z, z



SETS = dict(club=(-3, -30, 66, 41), vault=(86, 366, 154, 424), mall=(-418, -58, -350, -10), fort=(146, -412, 226, -334))   # ground the film builds on
def city():
    import bpy, importlib.util
    from mathutils import Vector, Matrix
    load = lambda n, f: (lambda s: (lambda m: (s.loader.exec_module(m), m)[1])(importlib.util.module_from_spec(s)))(importlib.util.spec_from_file_location(n, ROOT + "/ops/" + f)); C = load("c3", "club3d.py"); K = load("kit", "switch_kit.py")
    X, D = C.X, bpy.data; X.SP = os.environ["OUT"] + "-tex"; os.makedirs(X.SP, exist_ok=True); shutil.copy(ROOT + "/brand/club-3d/tex/sign.ttf", X.SP + "/anton.ttf"); R = random.Random(8)
    X.start(0); S = bpy.context.scene; C.MT.clear(); C.LIGHTS.clear(); C.materials(True); MT = C.MT
    def m(n, hx, ro=.85, em=0, ec=None, n1=0, n2=0, bump=0, **k):
        MT[n] = X.mat(n, C.srgb(hx), ro, 0, **({"Emission_Color": C.srgb(ec or hx), "Emission_Strength": em} if em else {}), **k)[0]
        if n1: C.noise(MT[n], n1, n2, bump, 7)
        return MT[n]
    for n, h in (("w1", "f3eee4"), ("w2", "ebe1cf"), ("w3", "ddcdb4"), ("w4", "f8f6f0"), ("w5", "cdb596")): m(n, h, .9, n1=.35, n2=.09, bump=9)
    m("roof", "cfc6b6", .95, n1=.5, n2=.16, bump=5); m("roof2", "b4ada2", .95, n1=.5, n2=.16, bump=5); m("trim", "f7f1e6", .8); m("ac", "9a9a9c", .6); m("tank", "ece8e0", .5); m("door", "5a3a26", .6)
    m("tar", "3d3e43", .82, n1=.22, n2=.22, bump=14); m("tar2", "3c3b3c", .88, n1=.3, n2=.22, bump=14); m("lane", "6b6257", .95, n1=.2, n2=.15)
    m("sand", "968977", 1., n1=.03, n2=.22, bump=2.2); m("yard", "8f8170", .95, n1=.4, n2=.12, bump=8); MT["slab"] = C.tiles("slab", C.srgb("9d9384"), C.srgb("8b8274"), 3.0, 3.0, .5, C.srgb("5f584e")); m("rock", "85705a", .95, n1=.5, n2=.30, bump=1.1); m("fort", "c4a27a", .92, n1=.5, n2=.14, bump=4); m("fort2", "a27850", .92, n1=.6, n2=.14, bump=4); m("grass", "4d6b34", .95, n1=.3, n2=.25, bump=6); m("farm", "5d5a35", 1., n1=.12, n2=.3, bump=3); m("beach", "c9ae84", .95, n1=.06, n2=.12); m("wet", "6f5c47", .25, n1=.06, n2=.12); m("kerb", "c9c3b8", .8)
    for n, h, r in (("skin", "a8683f", .6), ("hair", "17110f", .6), ("green2", "2e5b3a", .8), ("seatx", "5a1420", .8), ("orangeT", "e8622c", .85), ("navyT", "1d2444", .85), ("gold", "e8a93c", .28), ("steel2", "8a8d94", .3), ("greyT", "5d5c63", .85), ("whiteT", "ece8e0", .85), ("redT", "b8202c", .85), ("wood", "7a5534", .75), ("pole", "7d7f85", .5), ("crown", "3f5a2c", .9)): m(n, h, r)
    MT["gold"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1; MT["steel2"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .9; K.mats(MT, X.mat, C.srgb)
    m("line", "e9e4d8", .7, .05); m("won", "ffb866", .5, 2.6); m("won2", "ffe2b8", .5, 2.2); m("wdark", "10141c", .08, Specular_IOR_Level=.8); m("hl", "fff0cf", .5, 34); m("tl", "ff1a12", .5, 8); m("lampO", "ffc27a", .5, 34); m("glowG", "ffb02a", .5, 9); m("sirR", "ff1230", .5, .01); m("sirB", "2050ff", .5, .01); m("foam", "f2ece4", .8, .08); m("cash", "7fae6a", .9); m("ballY", "e4f04a", .8, 5)
    sea = X.mat("sea", C.srgb("16323f"), .13, 0, Specular_IOR_Level=.6)[0]; nt = sea.node_tree; N_, LK = nt.nodes, nt.links; tc = N_.new("ShaderNodeTexCoord"); n = N_.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .09; n.inputs["Detail"].default_value = 8; bp = N_.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .6; bp.inputs["Distance"].default_value = 2.2; LK.new(tc.outputs["Object"], n.inputs[0]); LK.new(n.outputs[0], bp.inputs["Height"]); LK.new(bp.outputs[0], N_["Principled BSDF"].inputs["Normal"]); MT["sea"] = sea
    def pool(n, col, k):                                    # a pool of light lying on the ground
        q = D.materials.new(n); q.use_nodes = True; T = q.node_tree; T.nodes.clear(); L = T.links; o = T.nodes.new("ShaderNodeOutputMaterial"); a = T.nodes.new("ShaderNodeAddShader"); e = T.nodes.new("ShaderNodeEmission"); r = T.nodes.new("ShaderNodeBsdfTransparent"); uv = T.nodes.new("ShaderNodeUVMap"); g = T.nodes.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"; p = T.nodes.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 2.1; mu = T.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = k
        e.inputs[0].default_value = col; L.new(uv.outputs[0], g.inputs[0]); L.new(g.outputs[1], p.inputs[0]); L.new(p.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], e.inputs[1]); L.new(e.outputs[0], a.inputs[0]); L.new(r.outputs[0], a.inputs[1]); L.new(a.outputs[0], o.inputs[0]); q.cycles.emission_sampling = "NONE"; MT[n] = q; return q
    pool("pO", (1, .50, .17, 1), .55); pool("pW", (1, .80, .50, 1), .8); pool("pR", (1, .02, .05, 1), .01); pool("pB", (.03, .12, 1, 1), .01); pool("pG", (1, .55, .08, 1), 2.2)
    q = D.materials.new("pH"); q.use_nodes = True; T = q.node_tree; T.nodes.clear(); LK = T.links; nd = T.nodes.new; uv = nd("ShaderNodeUVMap"); sx = nd("ShaderNodeSeparateXYZ"); LK.new(uv.outputs[0], sx.inputs[0])
    def ma(op, a, b=None, cl_=False):
        k = nd("ShaderNodeMath"); k.operation = op; k.use_clamp = cl_
        for i, z in enumerate((a, b)):
            if z is None: continue
            if hasattr(z, "links"): LK.new(z, k.inputs[i])
            else: k.inputs[i].default_value = z
        return k.outputs[0]
    u = ma("MULTIPLY", ma("ADD", sx.outputs[0], 1), .5); wd_ = ma("ADD", ma("MULTIPLY", u, .75), .22); y_ = ma("DIVIDE", sx.outputs[1], wd_); g_ = ma("POWER", 2.718, ma("MULTIPLY", ma("MULTIPLY", y_, y_), -2.6)); fall = ma("MULTIPLY", ma("POWER", ma("SUBTRACT", 1, u, True), 1.6), ma("MULTIPLY", u, 9, True)); edge = ma("SUBTRACT", 1, ma("POWER", ma("ABSOLUTE", sx.outputs[1]), 6), True); amt = ma("MULTIPLY", ma("MULTIPLY", g_, fall), edge); fin = nd("ShaderNodeMath"); fin.operation = "MULTIPLY"; fin.name = "K"; LK.new(amt, fin.inputs[0]); fin.inputs[1].default_value = .3; em_ = nd("ShaderNodeEmission"); em_.inputs[0].default_value = (1, .86, .62, 1); LK.new(fin.outputs[0], em_.inputs[1]); ad = nd("ShaderNodeAddShader"); tr_ = nd("ShaderNodeBsdfTransparent"); LK.new(em_.outputs[0], ad.inputs[0]); LK.new(tr_.outputs[0], ad.inputs[1]); ot = nd("ShaderNodeOutputMaterial"); LK.new(ad.outputs[0], ot.inputs[0]); q.cycles.emission_sampling = "NONE"; MT["pH"] = q
    def disc(n, places):                                    # (x, y, z, rx, ry, turn)
        v, f, uv = [], [], []
        for i_, (x, y, z, a, b, w) in enumerate(places):
            z += .0035 * (i_ % 11); k = len(v); c, s = math.cos(w), math.sin(w); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; v += [(x + p * a * c - r * b * s, y + p * a * s + r * b * c, z) for p, r in q]; f.append((k, k + 1, k + 2, k + 3)); uv += q
        o = X.mesh("pool", v, f, MT[n], False); l = o.data.uv_layers.new(); [setattr(l.data[i], "uv", u) for i, u in enumerate(uv)]; o.visible_shadow = False; return o
    BX, BV = {}, {}; bx = lambda n, *b: BX.setdefault(n, []).extend(b); bv = lambda n, *b: BV.setdefault(n, []).extend(b)      # plain boxes; boxes with their edges rounded off
    PV, PF = {}, {}                                         # loose faces, by material
    def face(n, *P): v = PV.setdefault(n, []); k = len(v); v.extend(P); PF.setdefault(n, []).append(tuple(range(k, k + len(P))))
    fix = lambda c, x, y, a, z=.02: C.inst(c, x, y, z, a)
    inside = lambda x, y, e=0: any(a - e < x < c + e and b - e < y < d + e for a, b, c, d in SETS.values())
    low = [(17, 31), (120, 400), (-384, -34), (190, -380)] + [hassan(17.5 + i) for i in range(4)] + [(30, -30), (0, 90), (90, 60)]; nearlow = lambda x, y, r: any((x - a) ** 2 + (y - b) ** 2 < r * r for a, b in low)
    # ground, sea, beach
    C.flat("land", -2600, -2600, 5400, 5400, -.12, MT["sand"]); xs = np.linspace(-2600, 2800, 540); strip = lambda n, lo, hi, z: X.mesh(n, [(x, lo(x), z) for x in xs] + [(x, hi(x), z) for x in xs], [(i, i + 1, 540 + i + 1, 540 + i) for i in range(539)], MT[n], False)
    co = lambda x: COAST(x) + 3 * math.sin(x / 47) + 1.5 * math.sin(x / 19); strip("beach", lambda x: co(x) - 34, lambda x: co(x) + 1, .0); strip("wet", lambda x: co(x) - 7 - 2 * math.sin(x / 23), lambda x: co(x) + 2, .02); strip("sea", co, lambda x: 4200, .05); [(m("sh%d" % i, h, .14), strip("sh%d" % i, lambda x, i=i: co(x) + i * 13 + 4 * math.sin(x / 29 + i) * (i > 0), lambda x, i=i: co(x) + (i + 1) * 13 + 4 * math.sin(x / 29 + i + 1), .055)) for i, h in enumerate(("5d8a86", "457a7c", "346a70", "285862", "1e4855"))]; strip("foam", lambda x: co(x) - .8, lambda x: co(x) + 1.8 + 1.2 * math.sin(x / 9), .09); strip("foam", lambda x: co(x) + 9 + 2 * math.sin(x / 13), lambda x: co(x) + 10.5 + 2.4 * math.sin(x / 13), .08); strip("foam", lambda x: co(x) + 21 + 3 * math.sin(x / 31), lambda x: co(x) + 21.5 + 3.6 * math.sin(x / 31), .08)
    # what grows and what is paved, as it is
    def inpoly(P, x, y):
        c = False; j = len(P) - 1
        for i in range(len(P)):
            if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
            j = i
        return c
    pals = [C.palm(i) for i in range(4)]; tr = [C.tree(i) for i in range(3)]; TREES = []; PARK = []
    from mathutils.geometry import tessellate_polygon
    def lay(n, P, z): v = [(x, y, z) for x, y in P]; k = PV.setdefault(n, []); a = len(k); k.extend(v); PF.setdefault(n, []).extend([tuple(a + i for i in t) for t in tessellate_polygon([[Vector(q) for q in v]])])
    for kind, g in MAP["land"]:
        g = g[:-1] if g[0] == g[-1] else g
        if len(g) < 3: continue
        x0, x1, y0, y1 = min(p[0] for p in g), max(p[0] for p in g), min(p[1] for p in g), max(p[1] for p in g); green = kind in ("wood", "orchard", "scrub", "shrubbery"); lawn = kind in ("grass", "park", "garden", "grassland", "pitch")
        if green or lawn: lay("farm" if green else "grass", g, -.09 if green else -.08)
        if kind == "parking": lay("tar2", g, -.06); PARK.append(g)
        if green or kind in ("park", "garden"):
            st = 8.5 if green else 16
            for i in range(int((x1 - x0) / st) + 1):
                for j in range(int((y1 - y0) / st) + 1):
                    x, y = x0 + i * st + R.uniform(-2.2, 2.2), y0 + j * st + R.uniform(-2.2, 2.2)
                    if inpoly(g, x, y) and R.random() < (.62 if green else .5): TREES.append((x, y, green or R.random() < .4))
    # the roads
    WD = dict(trunk=15.2, trunk_link=6.6, primary=10.5, primary_link=6.6, secondary=9.5, secondary_link=6, tertiary=8.6, tertiary_link=6, residential=6.4, unclassified=6.4, living_street=5.6, service=4.6, track=3.6); Z = dict(trunk=.0, primary=-.012, secondary=-.016, tertiary=-.02, trunk_link=-.014); LAMPS = []; used = set(); cell = lambda x, y, q=5.: (int(x // q), int(y // q)); ROADC = set()
    def ribbon(w, wd, n, z, lift=False, o=0, s0=0, s1=None):
        s1 = w.L if s1 is None else s1; k = max(2, int((s1 - s0) / 5) + 1); a = []; b = []
        for i in range(k + 1):
            s = s0 + (s1 - s0) * i / k; p, q = w(s, o + wd / 2), w(s, o - wd / 2); h = UP(*w(s)[:2]) if lift else 0; a.append((p[0], p[1], z + h)); b.append((q[0], q[1], z + h))
        for i in range(k): face(n, b[i], b[i + 1], a[i + 1], a[i])
        return a, b
    for kind, bridge, g in MAP["roads"]:
        if kind == "trunk" or len(g) < 2: continue
        w = Way(g); wd = WD.get(kind, 5); mid = w(w.L / 2)
        if inside(mid[0], mid[1], 0) and kind in ("service", "residential", "track") and not (0 < mid[0] < 60 and mid[1] < -20): continue
        lift = kind == "trunk_link" and False; ribbon(w, wd, "tar" if kind[:3] in ("pri", "sec", "tru") else "tar2", Z.get(kind, -.03)); ribbon(w, wd + 1.6, "kerb" if kind[:3] in ("pri", "sec", "tru") else "lane", Z.get(kind, -.03) - .012)
        for i in range(int(w.L / 4) + 1):
            p = w(i * 4)
            for e in (-1, 0, 1): ROADC.add(cell(*w(i * 4, e * (wd / 2 + 1))[:2]))
        if kind[:3] in ("pri", "sec", "ter", "tru"):
            for i in range(int(w.L / 9)): x, y, a = w(i * 9 + 3); bx("line", ((x, y, Z.get(kind, -.03) + .02), (3, .14, .01), a))
            for e in (-1, 1): ribbon(w, .13, "line", Z.get(kind, -.03) + .012, o=e * (wd / 2 - .3))
        big = kind[:3] in ("pri", "sec", "tru"); st = 32 if big else 38
        if math.hypot(mid[0], mid[1] - 100) < 1150 or big:
            for i in range(int(w.L / st) + (1 if w.L > 12 else 0)): LAMPS.append((*w(i * st + 5, wd / 2 + .8), 8.4 if big else 6.2, big, 0))
    for w, sg in ((WEST, 1), (EAST, 1)):
        s0 = next(s for s in range(0, int(w.L), 20) if abs(w(s)[0]) < 2300); s1 = s0 + 4700
        a, b = ribbon(w, 15.2, "tar", 0, True, s0=s0, s1=min(w.L, s1))
        for side, e in ((a, 1), (b, -1)):
            for p, q in zip(side, side[1:]):
                if max(p[2], q[2]) > .3: face("kerb", *((p, q, (q[0], q[1], 0), (p[0], p[1], 0)) if e < 0 else (q, p, (p[0], p[1], 0), (q[0], q[1], 0)))); face("kerb", p, q, (q[0], q[1], q[2] + .8), (p[0], p[1], p[2] + .8))
        for o in (-7.2, 7.2): ribbon(w, .16, "line", .02, True, o=o, s0=s0, s1=min(w.L, s1))
        for s in range(s0, int(min(w.L, s1)), 12):
            for o in (-3.65, 0, 3.65): x, y, a = w(s, o); bx("line", ((x, y, UP(x, y) + .02), (4, .16, .01), a))
        for i in range(int((s1 - s0) / 4)): [ROADC.add(cell(*w(s0 + i * 4, e)[:2])) for e in (-10, -5, 0, 5, 10)]
    # the middle of it: planted, with tall lamps both ways
    for s in range(0, int(WEST.L), 6):
        x, y, a = WEST(s, -9.4)
        if abs(x) > 1700: continue
        z = UP(x, y); e = min(range(0, int(EAST.L), 40), key=lambda q: abs(EAST(q)[0] - x)) if s % 36 == 0 else None
        bx("kerb", ((x, y, z + .12), (6.1, .3, .5), a))
        if s % 36 == 0: LAMPS.append((x, y, a, 11, True, z)); LAMPS.append((x, y, a + math.pi, 11, True, z))
        elif s % 12 == 0 and z < 1: TREES.append((x + 1.6 * math.sin(a), y - 1.6 * math.cos(a), True))
    PO = []
    for x, y, a, h, big, z in LAMPS:
        if inside(x, y, 1) or cell(x, y, 4) in used and z < .1: continue
        used.add(cell(x, y, 4)); dx, dy = math.sin(a), -math.cos(a); r = 2.6 if big else 1.7
        if nearlow(x, y, 420): v = [Vector((x, y, z)), Vector((x, y, z + h * .86)), Vector((x + dx * r * .35, y + dy * r * .35, z + h * .98)), Vector((x + dx * r, y + dy * r, z + h))]; bx("pole", *[C.beam(p, q, .15 if i == 0 else .10) for i, (p, q) in enumerate(zip(v, v[1:]))])
        nearlow(x, y, 75) and bx("pole", ((x + dx * r, y + dy * r, z + h), (.46, 1.1, .07) if not big else (.55, 1.4, .08), a)); bx("lampO", ((x + dx * r, y + dy * r, z + h - .07), (.34, .95, .06) if not big else (.42, 1.2, .07), a)); PO.append((x + dx * (r + 1.5), y + dy * (r + 1.5), z + .06, 15 if big else 10, 12 if big else 9, a))
    for x in (-1, 22, 44): bx("pole", ((x, -26.2, 3.6), (.13, .13, 7.2), 0), ((x, -25.4, 7.2), (.1, 1.8, .08), 0)); bx("pole", ((x, -24.6, 7.2), (.46, 1.05, .08), 0)); bx("lampO", ((x, -24.6, 7.12), (.34, .9, .06), 0)); PO.append((x, -23.4, .06, 10, 8.5, 0))
    disc("pO", PO)
    # the houses: the true outline of every one, walls, parapet, roof, windows in their reveals
    def ins(P, e):
        n = len(P); out = []
        for i in range(n):
            a, b, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n]); u, v = (b - a).normalized(), (c - b).normalized(); nu, nv = Vector((-u.y, u.x)), Vector((-v.y, v.x)); q = nu + nv; k = q.dot(nu); out.append(tuple(b + q * (e / max(.35, k))))
        return out
    CY = []
    def house(P, h, wall, near, far=False):
        n = len(P); pr = .95; Q = ins(P, .28); rf = R.choice(("roof", "roof", "roof2"))
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; c, d = Q[i], Q[(i + 1) % n]; face(wall, (*a, -.1), (*b, -.1), (*b, h + pr), (*a, h + pr)); face(wall, (*a, h + pr), (*b, h + pr), (*d, h + pr), (*c, h + pr)); face(wall, (*d, h), (*c, h), (*c, h + pr), (*d, h + pr))
        lay(rf, Q, h)
        if far: return
        fl = max(1, int((h + .6) // 3.3)); arch = wall in ("w1", "w2", "w4") and R.random() < .5; lit = R.uniform(.12, .42)
        for i in range(n):
            a, b = Vector(P[i]), Vector(P[(i + 1) % n]); L = (b - a).length
            if L < 2.6: continue
            u = (b - a) / L; o = Vector((u.y, -u.x)); k = max(1, int(L // 3.6)); ang = math.atan2(u.y, u.x)
            if near:
                bx("trim", ((*((a + b) / 2 + o * .05), h + pr + .04), (L + .2, .42, .12), ang))
                for f_ in range(1, fl): bx("trim", ((*((a + b) / 2 + o * .04), 3.3 * f_ + .05), (L, .12, .14), ang))
            for f_ in range(fl):
                for j in range(k):
                    if R.random() < .14: continue
                    c = a + u * (L * (j + .5) / k); w, z0, z1 = R.choice((.55, .55, .75)), 3.3 * f_ + .95, 3.3 * f_ + 2.35; g = R.choice(("won", "won", "won2")) if R.random() < lit else "wdark"; pt = lambda s, z, e: (*(c + u * s + o * e), z); top = [pt(w * math.cos(t), z1 + w * math.sin(t) * .8, .03) for t in (math.pi * q / 6 for q in range(7))] if arch else [pt(w, z1 + .3, .03), pt(-w, z1 + .3, .03)]
                    face(g, pt(-w, z0, .03), pt(w, z0, .03), *top)
                    if near:
                        zt = z1 + (.3 if not arch else w * .8); bx("trim", ((*(c + o * .11), z0 - .07), (w * 2 + .36, .24, .12), ang)); bx("trim", *[((*(c + u * s * (w + .08) + o * .07), (z0 + z1) / 2), (.14, .16, z1 - z0 + (.6 if not arch else .1)), ang) for s in (-1, 1)], *([((*(c + o * .09), zt + .08), (w * 2 + .36, .20, .14), ang)] if not arch else [])); bx("tank", ((*(c + o * .05), (z0 + zt) / 2), (.05, .05, zt - z0), ang))
                        if f_ and R.random() < .16: bx("ac", ((*(c + u * (w + .62) + o * .22), z0 + .1), (.75, .36, .55), ang))
                        if f_ and L > 7 and R.random() < .10: bx(wall, ((*(c + o * .65), z0 - .95), (3.0, 1.3, .16), ang), ((*(c + o * 1.25), z0 - .42), (3.0, .10, .95), ang)); bx(wall, *[((*(c + u * s * 1.45 + o * .65), z0 - .42), (.10, 1.3, .95), ang) for s in (-1, 1)])
        cx, cy = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n; L = max((Vector(P[(i + 1) % n]) - Vector(P[i]) for i in range(n)), key=lambda q: q.length); ang = math.atan2(L.y, L.x); A = abs(sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))) / 2; T = lambda p, q: (cx + p * math.cos(ang) - q * math.sin(ang), cy + p * math.sin(ang) + q * math.cos(ang)); ok = lambda p: inpoly(Q, *p); r = math.sqrt(A)
        if 70 < A < 1500 and fl > 1:
            q = T(R.uniform(-.22, .22) * r, R.uniform(-.22, .22) * r)
            if ok(q): bx(wall, ((*q, h + 1.3), (3.4, 2.9, 2.6), ang)); bx("trim", ((*q, h + 2.66), (3.7, 3.2, .14), ang)); bx("door", ((*(Vector(q) + Vector((-math.sin(ang), math.cos(ang))) * -1.46), h + 1.0), (.9, .06, 2.0), ang))
        for _ in range(min(16, int(1 + A / 70))):
            q = T(R.uniform(-.42, .42) * r, R.uniform(-.42, .42) * r)
            if ok(q): bx(R.choice(("ac", "ac", "tank")), ((*q, h + .42), (R.uniform(.8, 1.4), .75, .8), ang))
        if A > 60 and R.random() < .8:
            q = T(R.uniform(-.35, .35) * r, R.uniform(-.35, .35) * r); ok(q) and CY.append((*q, h + .25, .62, 1.25))
        if near and R.random() < .5:
            q = T(R.uniform(-.35, .35) * r, R.uniform(-.35, .35) * r); ok(q) and DISH.append((*q, h))
    DISH = []; nb = 0; BC = set()
    for g in MAP["build"]:
        g = g[:-1] if g[0] == g[-1] else g; n = len(g)
        if n < 3: continue
        A = sum(g[i][0] * g[(i + 1) % n][1] - g[(i + 1) % n][0] * g[i][1] for i in range(n)) / 2; g = [tuple(p) for p in (g if A > 0 else g[::-1])]; A = abs(A); x, y = sum(p[0] for p in g) / n, sum(p[1] for p in g) / n
        if A < 14 or any(inside(*p) for p in g + [(x, y)]) or any(UP(*p) > .3 and abs(p[1] + 170) < 30 for p in g): continue
        h = 3.3 if A < 55 else R.choice((7, 7.2, 7.2, 7.6, 10.4)) if A < 420 else R.choice((7.4, 10.6, 13.8)) if A < 1100 else R.choice((9, 11, 14)); nb += 1; dist = math.hypot(x, y - 150); house(g, h, R.choice(("w1", "w1", "w4", "w2", "w2", "w3", "w3", "w5")), nearlow(x, y, 190), dist > 1500); ROADC.add(cell(x, y))
        x0, x1, y0, y1 = min(p[0] for p in g), max(p[0] for p in g), min(p[1] for p in g), max(p[1] for p in g); [BC.add((a, b)) for a in range(int(x0 // 5), int(x1 // 5) + 1) for b in range(int(y0 // 5), int(y1 // 5) + 1)]
        if A > 90 and dist < 1300 and R.random() < .5: q = R.choice(g); TREES.append((q[0] + (q[0] - x) * .35, q[1] + (q[1] - y) * .35, R.random() < .45))
    v, f = [], []
    for x, y, z, r, h in CY:                                # round water tanks
        k = len(v); s = 12; v += [(x + r * a * math.cos(i * math.tau / s), y + r * a * math.sin(i * math.tau / s), z + b) for a, b in ((1, 0), (1, h * .86), (.55, h), (.2, h * 1.04)) for i in range(s)]; f += [(k + j * s + i, k + j * s + (i + 1) % s, k + (j + 1) * s + (i + 1) % s, k + (j + 1) * s + i) for j in range(3) for i in range(s)] + [tuple(range(k + 3 * s, k + 4 * s))]
    X.mesh("tanks", v, f, MT["tank"]); v, f = [], []
    for x, y, z in DISH:
        k = len(v); s = 14; q = Matrix.Rotation(R.uniform(2.2, 2.8), 3, "Z") @ Matrix.Rotation(.75, 3, "Y"); v += [tuple(Vector((x, y, z + .75)) + q @ Vector((r * math.cos(i * math.tau / s), r * math.sin(i * math.tau / s), r * r * .5))) for r in (.5, .3, .02) for i in range(s)]; f += [(k + j * s + i, k + j * s + (i + 1) % s, k + (j + 1) * s + (i + 1) % s, k + (j + 1) * s + i) for j in range(2) for i in range(s)]
    X.mesh("dishes", v, f, MT["ac"])
    # the cars
    PAINT = ("cwhite", "cwhite", "cwhite", "csilver", "cgrey", "black", "w3", "cblue"); CARC = {}
    def car(kind, paint, lit=True):
        k = (kind, paint, lit)
        if k not in CARC:
            CARC[k] = K.make(kind, paint, MT, lit); q = []
            if lit: o = disc("pH", [(2.2 + 9, 0, .05, 9, 4.2, 0)]); q.append(o)
            if kind == "police": q += [disc(n_, [(-.4, s * 2, .085 + .01 * s, 8, 8, 0)]) for n_, s in (("pR", 1), ("pB", -1))]
            for o in q: bpy.context.collection.objects.unlink(o); CARC[k].objects.link(o)
        return CARC[k]
    some = lambda lit=True: car(R.choice(("saloon", "saloon", "saloon", "suv", "suv", "van")), R.choice(PAINT), lit)
    MOV = []; go = lambda c, fn: MOV.append((C.inst(c, 0, 0, -40), lambda t, fn=fn, e=.0045 * (len(MOV) % 9): (lambda q: (q[0], q[1], q[2] + e, q[3]))(fn(t)))); UAL = lambda *a, **k: K.human(*a[:4], MT, **k)
    red = C.inst(car("open", "redcar"), 0, 0); MOV.append((red, lambda t: (lambda p: (p[0], p[1], UP(p[0], p[1]), p[2]))(WEST(CARS(t), 1.9)))); drv = C.inst(UAL("Driving_Loop", 5, "black", "greyT"), 0, 0); drv.parent = red; drv.location = (-.42, .38, .16)
    v = [((R.uniform(-1.5, -.9), R.uniform(-.45, .45), .74 + .02 * i), (.30, .15, .03), R.random() * 3) for i in range(18)]; q = C.boxes("cashb", v, MT["cash"]); q.parent = red
    for dx, o, ph in ((13.5, 2.6, 0), (22, -1.7, 2), (31, 2.2, 4)): go(car("police", "cwhite"), lambda t, dx=dx, o=o, ph=ph: (lambda p: (p[0], p[1], UP(p[0], p[1]), p[2] + .05 * math.cos(t * 1.7 + ph)))(WEST(CARS(t) - dx + 1.4 * math.sin(t * .9 + ph), o + .5 * math.sin(t * 1.7 + ph))))
    def flow(w, n, v0, v1, lanes, lift=False, two=True, lo=0, hi=None):
        hi = hi or w.L
        for k in range(n):
            sg = -1 if two and k % 2 else 1; s0 = lo + (k + R.uniform(.1, .8)) * (hi - lo) / n; v = R.uniform(v0, v1) * sg; o = R.choice(lanes) * (-sg if two else 1); go(some(), lambda t, s0=s0, v=v, o=o, sg=sg: (lambda p: (p[0], p[1], UP(p[0], p[1]) if lift else .0, p[2] + (0 if sg > 0 else math.pi)))(w(lo + (s0 - lo + v * t) % (hi - lo), o)))
    mid = lambda w: (min(s for s in range(0, int(w.L), 20) if abs(w(s)[0]) < 1500), max(s for s in range(0, int(w.L), 20) if abs(w(s)[0]) < 1500)); a, b = mid(EAST); flow(EAST, 34, 20, 27, (-5.5, -1.9, 1.9, 5.5), True, False, a, b); a, b = mid(WEST); flow(WEST, 24, 21, 26, (-5.5, 5.5), True, False, a, b)
    for kind, g in MAP["main"]: w = Way(g); wd = WD[kind]; flow(w, max(1, int(w.L / {"primary": 95, "secondary": 120, "tertiary": 190}.get(kind, 420))), 9, 15 if kind != "residential" else 9, (wd / 4,))
    # parked, all over town
    n = 0
    for kind, bridge, g in MAP["roads"]:
        if kind not in ("residential", "service"): continue
        w = Way(g); mm = w(w.L / 2)
        if math.hypot(mm[0], mm[1] - 60) > 760: continue
        for s in range(6, int(w.L) - 6, 7):
            if R.random() < .24: x, y, a = w(s, R.choice((-1, 1)) * (WD[kind] / 2 + .9)); inside(x, y, 3) or (fix(some(False), x, y, a + (math.pi if R.random() < .5 else 0), -.03), None); n += 1
    for g in PARK:
        L = max(((Vector(g[(i + 1) % len(g)]) - Vector(g[i])) for i in range(len(g))), key=lambda q: q.length); a = math.atan2(L.y, L.x); c = Vector((sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)))
        if math.hypot(c.x, c.y) > 900: continue
        u, v = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        for j in range(-14, 15):
            if j % 3 == 1: continue
            for i in range(-50, 51):
                p = c + u * i * 2.9 + v * j * 5.6
                if inpoly(g, *p) and all(inpoly(g, *(p + v * e)) for e in (-2.4, 2.4)) and not inside(*p, 2):
                    bx("line", ((*(p + u * 1.45), -.03), (.1, 5, .01), a)); R.random() < .62 and fix(some(False), *p, a + math.pi / 2 * R.choice((1, -1)), -.05)
    # the vault: a walled yard, its round door standing open, gold light coming out
    x, y = ST[1][1]; WL = "w3"; lay("slab", [(x - 32, y - 32), (x + 32, y - 32), (x + 32, y + 23), (x - 32, y + 23)], -.02); bv("w3", ((x, y + 12, 4.4), (31, 15, 8.8), 0)); bv("trim", ((x, y + 12, 8.95), (32, 16, .35), 0), ((x, y + 12, .35), (31.6, 15.6, .7), 0)); lay("roof2", [(x - 15, y + 5), (x + 15, y + 5), (x + 15, y + 19), (x - 15, y + 19)], 9.14)
    bv("w5", *[((x + a, y + 4.45, 4.6), (1.3, .5, 8.3), 0) for a in (-14.6, -10.4, -6.2, 6.2, 10.4, 14.6)]); bv("wood", *[]); bx("wdark", *[((x + a, y + 4.46, 6.6), (2.0, .1, 1.1), 0) for a in (-12.5, -8.3, 8.3, 12.5)]); bx("trim", *[((x + a, y + 4.4, 5.95), (2.3, .3, .12), 0) for a in (-12.5, -8.3, 8.3, 12.5)])
    for a, b, c, d in ((-31, -5, .4, 54), (31, -5, .4, 54), (-19, -31.5, 24, .4), (19, -31.5, 24, .4)): bv("w2", ((x + a, y + b, 1.3), (c, d, 2.6), 0)); bv("trim", ((x + a, y + b, 2.68), (c + .25, d + .25, .16), 0))
    bv("ac", *[((x + a, y + 12, 9.9), (2.4, 2, 1.5), 0) for a in (-10, -5, 6, 11)])
    def round_(prof, loc, rot, mt, seg=64): o = X.lathe("r", prof, MT[mt], seg); o.location = loc; o.rotation_euler = rot; return o
    fr = (math.pi / 2, 0, 0); round_([(2.62, -.1), (2.62, .55), (2.75, .68), (3.35, .68), (3.5, .52), (3.5, -.1)], (x, y + 4.5, 3.0), fr, "steel2"); round_([(0, .02), (2.65, .02)], (x, y + 4.4, 3.0), fr, "glowG"); round_([(0, .0), (2.2, .0)], (x, y + 4.32, 3.0), fr, "glowG")
    for i in range(16): a = i * math.tau / 16; round_([(0, .10), (.10, .10), (.12, 0)], (x + 3.05 * math.cos(a), y + 3.82, 3.0 + 3.05 * math.sin(a)), fr, "gold", 12)
    dr = D.objects.new("vd", None); bpy.context.collection.objects.link(dr); dr.location = (x + 3.5, y + 3.5, 3.0); dr.rotation_euler = (0, 0, -.78)          # the door on its hinge
    for prof, z, mt in (([(0, .5), (2.2, .5), (2.35, .42), (2.62, .42), (2.62, -.32), (2.45, -.42), (0, -.42)], 0, "steel2"), ([(1.55, .50), (1.6, .58), (1.85, .58), (1.9, .50)], 0, "ac"), ([(0, .74), (.30, .74), (.36, .5)], 0, "gold")): o = X.lathe("d", prof, MT[mt], 64); o.parent = dr; o.rotation_euler = (math.pi / 2, 0, 0); o.location = (-2.7 * -1, 0, 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=.95, minor_radius=.07, major_segments=48, location=(2.7, -.82, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(MT["gold"]); bpy.ops.object.shade_smooth(); bpy.context.object.parent = dr
    for i in range(5): a = i * math.tau / 5; o = C.boxes("sp", [C.beam((2.7, -.8, 0), (2.7 + .95 * math.cos(a), -.82, .95 * math.sin(a)), .08)], MT["gold"]); o.parent = dr
    for i in range(12): a = i * math.tau / 12; o = X.lathe("bl", [(0, .28), (.11, .28), (.11, 0)], MT["gold"], 12); o.parent = dr; o.location = (2.7 + 2.55 * math.cos(a), 0, 2.55 * math.sin(a)); o.rotation_euler = (0, math.pi / 2 - a, 0)
    disc("pG", [(x, y - .3, .05, 7, 7, 0)]); X.light((x, y + 3.0, 3.0), (x, y - 3, 0), 3.2, 420, (1, .62, .2))
    def crate(px, py, pz, a, s=1.): bv("wood", ((px, py, pz + .36 * s), (1.4 * s, .95 * s, .66 * s), a)); [bv("door", ((px + e * .58 * s * math.cos(a), py + e * .58 * s * math.sin(a), pz + .36 * s), (.12 * s, 1.0 * s, .72 * s), a)) for e in (-1, 1)]
    for a, b, c, w in ((-3.2, 1.6, 0, .2), (-3.3, 1.5, .73, .4), (-4.9, .9, 0, -.2), (2.2, -2.6, 0, .9), (-2.4, -1.4, 0, .1)): crate(x + a, y + b, c, w)
    bars = lambda px, py, pz, n, a: bv("gold", *[((px + .34 * (i % 4) * math.cos(a), py + .19 * (i // 4 % 3), pz + .06 + .12 * (i // 12)), (.28, .14, .11), a) for i in range(n)]); bars(x - 3.7, y + 1.3, 1.44, 20, .1); bars(x - 2.9, y - 1.6, .70, 16, .1); bars(x + 1.3, y - .9, .0, 24, .3); bars(x + 1.8, y - 2.8, .70, 9, .3)
    C.inst(UAL("Sitting_Idle_Loop", 12, "navyT", "greyT"), x, y - .05, .20, -1.45); crate(x - .05, y + .1, 0, .12, .95); fix(car("suv", "black"), x + 10, y - 7, 2.4); fix(car("suv", "black", False), x - 9, y - 6, .6); C.inst(UAL("Idle_Talking_Loop", 20, "black", "black"), x + 7.2, y - 4.6, 0, 2.6); C.inst(UAL("Idle_Loop", 20, "black", "black"), x - 6.6, y - 2.6, 0, -.4)
    # the mall's car park: a dark four-by-four with its back open
    x, y = ST[2][1]; lay("tar", [(x - 33, y - 23), (x + 33, y - 23), (x + 33, y + 23), (x - 33, y + 23)], -.02); bx("line", *[((x - 26 + 3.2 * i, y + b, .0), (.12, 5.4, .012), 0) for i in range(17) for b in (-10.5, 15)]); fix(car("suv", "cgrey"), x + 2.6, y + .5, .25); C.inst(UAL("PickUp_Table", 12, "greyT", "black"), x - 1.0, y - .1, 0, .25); C.inst(UAL("Idle_Loop", 8, "black", "greyT"), x - 2.6, y + 2.4, 0, -.9)
    bag = X.lathe("bag", [(0, 0), (.24, .02), (.29, .16), (.27, .34), (.15, .42), (0, .43)], MT["black"], 20); bag.scale = (2.0, 1.0, 1.0); bag.location = (x - .3, y + 1.6, 0); bag.rotation_euler = (0, 0, .3); bv("cash", *[((x - .55 + .16 * i, y + 1.55 + .06 * (i % 2), .44 + .02 * (i % 3)), (.3, .15, .06), .3 + i) for i in range(6)]); bv("cash", *[((x - 1.5 + .3 * (i % 4), y + .9 + .2 * (i // 4), .04), (.28, .14, .07), .2 * i) for i in range(8)])
    0; bx("lampO", *[((x + a, y + b, 7), (.9, .4, .08), 0) for a, b in ((-18, -4), (18, 5))]); bx("pole", *[((x + a, y + b, 3.5), (.16, .16, 7), 0) for a, b in ((-18.6, -4), (18.6, 5))]); X.light((x - 3, y - 5, 7), (x, y, 0), 1.6, 900, (1, .80, .54)); [fix(some(False), x - 24.4 + 3.2 * i, y + b, math.pi / 2 * R.choice((1, -1)), -.0) for i in range(16) for b in (-10.5, 15) if R.random() < .72 and not (b < 0 and i in (7, 8, 9))]
    for a, b, w in ((-9, -5.6, 0), (11, -5.6, 0), (-13, 8.6, math.pi), (12, 8.6, math.pi)): c_, s_ = math.cos(w), math.sin(w); face("line", *[(x + a + p * c_ - q * s_, y + b + p * s_ + q * c_, .004) for p, q in ((-1.4, -.09), (.4, -.09), (.4, .09), (-1.4, .09))]); face("line", *[(x + a + p * c_ - q * s_, y + b + p * s_ + q * c_, .004) for p, q in ((.35, -.42), (1.4, 0), (.35, .42))])
    [bx("line" if i % 2 else "black", ((x + 19, y - 4.5 + i * .8, .03), (.5, .8, .07), 0)) for i in range(16)]
    # the fort on its rock, with a court below it
    x, y = ST[3][1]; fx, fy = x - 4, y + 27; n = 260; gx, gy = np.meshgrid(np.linspace(fx - 46, fx + 46, n), np.linspace(fy - 27, fy + 36, n)); rr = np.random.default_rng(3); q = np.hypot((gx - fx) / 1.0, (gy - fy) * 1.45); Z_ = np.zeros_like(gx)
    def vn(px, py, k):                                      # smooth value noise
        G_ = np.random.default_rng(k).random((64, 64)); a, b = np.floor(px).astype(int), np.floor(py).astype(int); u, v = px - a, py - b; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda i, j: G_[(a + i) % 64, (b + j) % 64]; return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v
    for o_, (f_, a_) in enumerate(((13, .9), (6.5, .7), (3.1, .5), (1.5, .32), (.75, .18))): Z_ += a_ * (1 - np.abs(2 * vn(gx / f_ + 50, gy / f_ + 50, o_) - 1)) ** 1.6     # ridges, not waves
    Z_ = Z_ / 2.6 * 2.2; q = q + 13 * (vn(gx / 15 + 9, gy / 15 + 9, 9) - .5) * np.clip((q - 18) / 8, 0, 1)
    e = np.clip((q - 21) / 19, 0, 1); H_ = 8.7 * (1 - e ** 1.35) + (Z_ - 1.1) * 2.6 * np.clip(np.maximum((q - 20) / 5, (y + 19.4 - gy) / 4), 0, 1) * np.clip((44 - q) / 9, 0, 1); H_ = np.where(q > 43, -.5, H_); H_ = np.where(H_ > 0, H_ * np.clip((gy - (y + 5.6) - 1.3 * np.sin(gx / 3.1) - .7 * np.sin(gx / 1.3)) / 12.5, 0, 1) ** .8, H_) - .15; X.mesh("rock", [tuple(p) for p in np.stack([gx, gy, H_], -1).reshape(-1, 3)], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], MT["rock"], True)
    for i in range(70):
        a = R.uniform(-30, 26); b = y + 5.0 + 1.3 * math.sin((x + a) / 3.1) + R.uniform(-1.2, 2.6) + (0 if abs(a) < 12 else R.uniform(-6, 5)); q_ = R.choice((.18, .25, .35, .5, .8, 1.2 if abs(a) > 8 else .5)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=q_, location=(x + a, b, q_ * .25)); o = bpy.context.object; o.scale = (1.2, .9, .75); o.rotation_euler = (0, 0, R.uniform(0, 6)); o.data.materials.append(MT["rock"])
        for v_ in o.data.vertices: v_.co *= 1 + .20 * math.sin(v_.co.x / q_ * 3.1 + i) * math.cos(v_.co.y / q_ * 2.7 + i * 2) + .10 * math.sin(v_.co.z / q_ * 7 + i)
    def drum(a, b, r, h):
        o = X.lathe("drum", [(r * 1.13, 7.6), (r * 1.06, 8.6 + h * .5), (r, 8.6 + h), (r + .16, 8.6 + h), (r + .16, 9.0 + h), (r - .45, 9.0 + h), (r - .45, 8.7 + h), (0, 8.7 + h)], MT["fort"], 56); o.location = (a, b, 0); o.data.polygons.foreach_set("use_smooth", [p.normal.z < .3 for p in o.data.polygons]); k = int(r * 3.2)
        for i in range(k): t = i * math.tau / k; bv("fort", ((a + (r - .15) * math.cos(t), b + (r - .15) * math.sin(t), 9.45 + h), (.6, 1.05, 1.0), t))
        for i in range(k): t = (i + .5) * math.tau / k; i % 2 and bx("wdark", ((a + r * 1.045 * math.cos(t), b + r * 1.045 * math.sin(t), 8.6 + h * .66), (.24, .34, 1.0), t))
    drum(fx - 13, fy - 1, 5.2, 9); drum(fx + 13, fy + 3, 4.2, 7)
    for a, b, c, d in ((0, 7, 26, 1.4), (0, -6, 26, 1.4), (13, 0, 1.4, 13), (-13, 0, 1.4, 13)): bv("fort", ((fx + a, fy + b, 11.2), (c, d, 6.2), 0)); bv("fort", *[((fx + a + (i - 5) * c / 11 * (c > 5), fy + b + (i - 5) * d / 11 * (d > 5), 14.8), (1.15, 1.15, 1.0), 0) for i in range(11)])
    lay("fort2", [(fx - 13, fy - 6), (fx + 13, fy - 6), (fx + 13, fy + 7), (fx - 13, fy + 7)], 8.9); bv("fort", ((fx + 3, fy + 2.5, 10.6), (8, 6, 4.4), 0)); round_([(0, .1), (1.3, .1)], (fx + 1, fy - 6.72, 10.4), fr, "door"); bx("door", ((fx + 1, fy - 6.75, 9.3), (2.6, .1, 2.2), 0)); bx("pole", ((fx - 13, fy - 1, 21), (.12, .12, 6), 0)); bx("whiteT", ((fx - 11.7, fy - 1, 23.4), (2.6, .05, .5), 0)); bx("redT", ((fx - 11.7, fy - 1, 22.9), (2.6, .05, .5), 0), ((fx - 12.8, fy - 1, 22.9), (.6, .06, 1.5), 0)); bx("green2", ((fx - 11.7, fy - 1, 22.4), (2.6, .05, .5), 0))
    lay("slab", [(x - 17, y - 13), (x + 17, y - 13), (x + 17, y + 6), (x - 17, y + 6)], -.05); C.LIGHTS.clear(); C.court(x - 10, y - 8, 0, "blue", 9, 0, False, "") if False else None
    lay("blue", [(x - 12, y - 10), (x + 12, y - 10), (x + 12, y + 4), (x - 12, y + 4)], -.01); bx("line", *[((x + a, y - 3 + b, .01), (c, d, .012), 0) for a, b, c, d in ((-6.95, 0, .06, 10), (6.95, 0, .06, 10), (0, 0, 13.9, .06))]); bx("steel", *[((x + a, y - 3 + b, 1.6 if abs(a) < 6 else 2), (.09, .09, 3.2 if abs(a) < 6 else 4), 0) for a in (-10, -8, -6, -3, 3, 6, 8, 10) for b in (-5, 5)], *[((x + s * 10, y - 3 + b, 2), (.09, .09, 4), 0) for s in (-1, 1) for b in (-3, -1, 1, 3)], *[((x + s * 10, y - 3, h), (.07, 10, .07), 0) for s in (-1, 1) for h in (3, 4)], *[((x + s * 6.5, y - 3 + b, 3), (7, .07, .07), 0) for s in (-1, 1) for b in (-5, 5)])
    for s in (-1, 1): C.quad("g", [(x + s * 10, y - 8, .06), (x + s * 10, y + 2, .06), (x + s * 10, y + 2, 3), (x + s * 10, y - 8, 3)], MT["glass"]); [C.quad("g", [(x + s * 6, y - 3 + b, .06), (x + s * 10, y - 3 + b, .06), (x + s * 10, y - 3 + b, 3), (x + s * 6, y - 3 + b, 3)], MT["glass"]) for b in (-5, 5)]
    [C.quad("wr", [(x + a, y - 3 + b, .06), (x + c, y - 3 + b, .06), (x + c, y - 3 + b, 3), (x + a, y - 3 + b, 3)], MT["wire"], ((0, 0), (abs(c - a), 0), (abs(c - a), 3), (0, 3))) for b in (-5, 5) for a, c in ((-6, -.9), (.9, 6))]
    C.quad("net", [(x, y - 8, .04), (x, y + 2, .04), (x, y + 2, .88), (x, y - 8, .88)], MT["net"], ((0, 0), (10, 0), (10, .84), (0, .84))); bx("tape", ((x, y - 3, .90), (.03, 10, .06), 0)); crate(x, y + .05, 0, .1); C.inst(UAL("Sitting_Idle_Loop", 30, "redT", "navyT", long=False), x, y - .1, .20, -1.5)
    ball = lambda p, r, mt: (bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r, location=p), bpy.context.object.data.materials.append(MT[mt]), bpy.ops.object.shade_smooth(), bpy.context.object)[-1]
    ball((x + .34, y - .50, 1.10), .085, "ballY"); [ball((x + a, y + b, .05), .05, "ballY") for a, b in ((1.6, -1.2), (-1.9, -.6), (2.4, .5))]; bx("lampO", *[((x + a, y - 8.6, 6.4), (1.0, .4, .08), 0) for a in (-5, 5)]); bv("pole", *[((x + a, y - 8.6, 6.5), (1.15, .52, .12), 0) for a in (-5, 5)]); bx("pole", *[((x + a, y - 8.9, 3.2), (.14, .14, 6.4), 0) for a in (-5, 5)]); [X.light((x + a, y - 8.4, 6.3), (x, y - 1, 0), .9, 520, (1, .86, .66)) for a in (-5, 5)]
    # the club itself: ops/club3d.py's courts, each court's lamps on a switch of its own
    C.flat("site", 4, 3, 54, 37, 0, MT["blue"]); C.flat("park", -2, -30, 67, 35.2, .008, MT["paver"]); lay("tar2", [(-2, -25.5), (56, -25.5), (56, -17.6), (-2, -17.6)], .014); lay("tar2", [(48.6, -60), (55.4, -60), (55.4, -22), (48.6, -22)], .012); C.flat("chk", 18.2, 14, 12.6, 12, .014, MT["check"]); LED, LMP = [], []; bx("line", *[((BAY[0] - 5.1 + 3.4 * i, -8.6, .02), (.1, 5, .01), 0) for i in range(13)])
    for k, a in enumerate(((15, 6, math.pi / 2, "red", 1, 0), (11, 27.2, 0, "red", 2, 1), (34, 27.2, 0, "blue2", 3, 0), (34, 14, 0, "blue2", 4, 0))):
        MT["led"] = C.emit("led%d" % k, (.93, .97, 1, 1), .02); LED.append(MT["led"]); C.LIGHTS.clear(); C.court(*a, True); ls = []
        for p, t in C.LIGHTS: X.light(p, t, 1.1, 0, (.92, .96, 1), .4); ls.append(bpy.context.collection.objects[-1].data)
        LMP.append(ls)
    C.office(True); C.boxes("turf", [((31, 38.1, 1.5), (55, .12, 3.0), 0), ((56.2, 25, 1.5), (.12, 26.5, 3.0), 0), ((4.1, 28, 1.5), (.12, 20, 3.0), 0)], MT["green"]); C.inst(UAL("Sword_Idle", 6, "orangeT", "navyT", racket="redT", long=False), 17.5, 31.0, .04, -1.9); ball((18.15, 30.2, .09), .06, "ballY"); [ball((17.5 + a, 31 + b, .08), .045, "ballY") for a, b in ((1.4, 1.1), (-1.7, .4), (.6, -1.8))]
    ch = [C.chair(False), C.chair(True)]; sit = [UAL("Sitting_Talking_Loop", 20, "whiteT", "navyT", long=False), UAL("Sitting_Idle_Loop", 9, "redT", "greyT", long=False)]
    for a, b, w in ((19.6, 16.4, 2.2), (28.4, 17.2, -1.9), (28.6, 22.4, -1.2), (23.4, 24.2, .1), (20.4, 22.6, .9)): C.inst(ch[1], a, b, .014, w); C.inst(ch[0], a + 1.3 * math.cos(w + 2), b + 1.3 * math.sin(w + 2), .014, w + 1.3); C.inst(sit[int(a) % 2], a, b, -.02, w - math.pi / 2)
    [fix(car(R.choice(("saloon", "suv", "saloon")), R.choice(PAINT), False), 9 + 3.4 * i, -8.6, math.pi / 2) for i in range(14) if min(abs(9 + 3.4 * i - b) for b in BAY) > 2.6 and R.random() < .9]
    for k, (n_, c_) in enumerate((("suv", "black"), ("suv", "cgrey"), ("saloon", "cwhite"), ("open", "redcar"))):
        c = car(n_, c_); e = C.inst(c, 0, 0, -40)
        if k == 3: d2 = C.inst(UAL("Driving_Loop", 5, "black", "greyT"), 0, 0); d2.parent = e; d2.location = (-.42, .38, .16)
        MOV.append((e, lambda t, k=k: (lambda q: (q[0], q[1], .02 if t > LIT[k] - DRIVE else -30, q[2]))(arrive(k, t))))
    for k, x in enumerate((29.5, 39.5)): w = _lane(BAY[0]); s1 = 30.5 - 3.4 + 52 - x; go(car("police", "cwhite"), lambda t, k=k, w=w, s1=s1: (lambda u: (lambda p: (p[0], p[1], .02 if t > LIT[3] - 1.4 else -30, p[2] + (-.42 if k else .34) * ss((u - .6) / .4)))(w(s1 * (1 - (1 - u) ** 1.8))))(cl((t - LIT[3] + 1.35 - .35 * k) / 2.1)))
    COURTS = [(5, 6, 15, 26, 1), (11, 27.2, 31, 37.2, 0), (34, 27.2, 54, 37.2, 0), (34, 14, 54, 24, 0)]      # court, whose long side runs up the map?
    PL = [K.human(a, f, top, legs, MT, racket=rk, long=False, live=sp, name="pl%d" % i) for i, (a, f, top, legs, rk, sp) in enumerate((("Sword_Attack", 0, "whiteT", "navyT", "redT", 1.25), ("Sword_Idle", 9, "redT", "black", "ballY", 1.0), ("Sword_Attack", 19, "navyT", "whiteT", "orangeT", 1.35), ("Jog_Fwd_Loop", 5, "orangeT", "navyT", "redT", 1.1), ("Sword_Idle", 23, "whiteT", "navyT", "orangeT", .9)))]
    for k, (x0, y0, x1, y1, up) in enumerate(COURTS):
        spot = [(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b) for a, b in (((.28, .24), (.72, .20), (.30, .78), (.70, .72)) if up else ((.24, .28), (.20, .72), (.78, .30), (.72, .70)))]
        for j, (x, y) in enumerate(spot):
            if k == 1 and j == 0: continue
            ph = R.uniform(0, 6); go(PL[(k * 2 + j) % 5], lambda t, x=x, y=y, k=k, ph=ph, a=math.atan2((y0 + y1) / 2 - y, (x0 + x1) / 2 - x): (x + .7 * math.sin(t * 1.7 + ph), y + .8 * math.sin(t * 1.3 + ph * 2), .04 if t > LIT[k] else -30, a + .25 * math.sin(t * 1.6 + ph)))
        o = ball((0, 0, 0), .14, "ballY"); MOV.append((o, lambda t, sp=spot, k=k: (lambda n, w: (lambda a, b: (lerp(a[0], b[0], w), lerp(a[1], b[1], w), (1.0 + 7.5 * w * (1 - w)) if t > LIT[k] + .3 else -30, 0))(sp[(0, 2, 1, 3)[n % 4]], sp[(2, 1, 3, 0)[n % 4]]))(int(t / 1.05 + k * .4), (t / 1.05 + k * .4) % 1)))
    # the trees, and nothing growing in the road
    for i in range(16): C.inst(pals[i % 4], 4 + i * 3.4, 42 + R.uniform(-.6, 2), 0, R.uniform(0, 6), R.uniform(.85, 1.15))
    for x in range(-900, 1200, 15): TREES.append((x, COAST(x) - 44 + R.uniform(-3, 3), True))
    nz = lambda x, y: math.sin(x / 83 + 1.3 * math.sin(y / 61)) + math.sin(y / 71 + 1.6 * math.sin(x / 97 + 2)) + .5 * math.sin((x + y) / 37)
    for i in range(-95, 115):                               # the date farms between the houses, as on the satellite picture
        for j in range(4, 118):
            x, y = i * 9.5 + R.uniform(-3, 3), j * 9.5 + R.uniform(-3, 3); q = nz(x, y)
            if q > .55 and R.random() < .72 and y < COAST(x) - 90 and not any(cell(x + a, y + b) in BC for a in (-5, 0, 5) for b in (-5, 0, 5)): TREES.append((x, y, R.random() < .82))
    grid = {}
    for x, y, p in TREES:
        if inside(x, y, 3) or cell(x, y) in BC or cell(x, y) in ROADC and not (abs(y + 170) < 80 and p) or math.hypot(x, y - 150) > 1900: continue
        if any(math.hypot(x - a, y - b) < 3.2 for a, b in grid.get(cell(x, y, 8), [])): continue
        grid.setdefault(cell(x, y, 8), []).append((x, y)); C.inst(R.choice(pals) if p else R.choice(tr), x, y, 0, R.uniform(0, 6), R.uniform(.75, 1.25) if p else R.uniform(.55, 1.0))
    for k in (1, 2, 3):
        x, y = ST[k][1]
        for a, b in ((-24, -12), (24, -14), (-22, -2 if k < 3 else -12)): C.inst(R.choice(pals), x + a + R.uniform(-1, 1), y + b, 0, R.uniform(0, 6), 1.05)
    for n_, b in BX.items(): b and C.boxes("bt", b, MT[n_])
    for n_, b in BV.items():
        if b: o = C.boxes("bv", b, MT[n_]); md = o.modifiers.new("b", "BEVEL"); md.width = .035 if n_ in ("gold", "cash", "wood", "door") else .07; md.segments = 2; md.limit_method = "ANGLE"
    for n_ in PV: X.mesh("pf", PV[n_], PF[n_], MT[n_], False)
    print("houses", nb, "trees", sum(map(len, grid.values())), "lamps", len(PO), "cars", len(MOV), "parked", n, flush=True)
    # light: a low sun, a sky that goes from gold to blue
    w = S.world; T = w.node_tree; T.nodes.clear(); L_ = T.links; o = T.nodes.new("ShaderNodeOutputWorld"); bg = T.nodes.new("ShaderNodeBackground"); g = T.nodes.new("ShaderNodeTexGradient"); mp = T.nodes.new("ShaderNodeMapping"); tc = T.nodes.new("ShaderNodeTexCoord"); cr = T.nodes.new("ShaderNodeValToRGB"); sx = T.nodes.new("ShaderNodeSeparateXYZ"); L_.new(tc.outputs["Generated"], sx.inputs[0]); L_.new(sx.outputs[2], cr.inputs[0]); L_.new(cr.outputs[0], bg.inputs[0]); L_.new(bg.outputs[0], o.inputs[0]); E_ = cr.color_ramp.elements
    E_[0].position = 0; E_[0].color = (.90, .46, .26, 1); E_[1].position = 1; E_[1].color = (.10, .16, .40, 1); e = E_.new(.06); e.color = (.55, .33, .34, 1); e = E_.new(.22); e.color = (.20, .24, .46, 1); BG = bg.inputs[1]
    l = D.lights.new("sun", "SUN"); l.color = (1, .60, .32); l.angle = .012; o = D.objects.new("sun", l); bpy.context.collection.objects.link(o); o.rotation_euler = Vector((.80, -.42, -.40)).to_track_quat("-Z", "Y").to_euler()
    c = X.CAM; c.data.sensor_fit = "HORIZONTAL"; c.data.angle = math.radians(HFOV); c.data.clip_start = .5; c.data.clip_end = 7000; c.data.dof.use_dof = False; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .36; Cy = S.cycles; Cy.max_bounces = 8; Cy.diffuse_bounces = 1; Cy.glossy_bounces = 2; Cy.transparent_max_bounces = 24; Cy.sample_clamp_indirect = 3; Cy.use_adaptive_sampling = False; Cy.use_light_tree = True; S.render.motion_blur_shutter = .38
    for n_, d_ in (("rock", .30), ("fort", .10), ("sand", .06), ("farm", .12)): [setattr(q.inputs["Distance"], "default_value", d_) for q in MT[n_].node_tree.nodes if q.type == "BUMP"]
    for n_ in ("won", "won2", "lampO", "hl", "tl", "line", "foam", "ballY"): MT[n_].cycles.emission_sampling = "NONE"
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; em = lambda n: MT[n].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; pk = lambda n: next(q for q in MT[n].node_tree.nodes if q.type == "MATH" and q.operation == "MULTIPLY").inputs[1]
    def key(sock, v, f, p="default_value"): setattr(sock, p, v); sock.keyframe_insert(p, frame=f)
    F_ = range(-1, N + 2); last = {}
    if "FR" in os.environ: F_ = sorted({f + d for f in json.loads(os.environ["FR"]) for d in (-1, 0, 1)})
    for f in F_:
        t = f / FPS; E, e, psi = eye(max(0, t)); c.location = E
        c.rotation_mode = "XYZ"; c.rotation_euler = (e, 0, -psi); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
        for o, fn in MOV:
            x, y, z, a = fn(t); p = last.get(o.name)
            if p is not None: a = p + ((a - p + math.pi) % math.tau - math.pi)
            last[o.name] = a; o.location = (x, y, z); o.rotation_euler = (0, 0, a); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        q = t * 1.15 % 1; on = lambda a: .02 + .5 * max(0, math.sin(2 * math.pi * (q - a + .05))) ** 1.5   # a soft turn from red to blue: a hard flash beside the end card was a strobe
        key(em("sirR"), 30 * on(.05), f); key(em("sirB"), 46 * on(.55), f); key(pk("pR"), 1.5 * on(.05), f); key(pk("pB"), 2.2 * on(.55), f)
        g = ss((t - NIGHT[0]) / (NIGHT[1] - NIGHT[0])); key(MT["pH"].node_tree.nodes["K"].inputs[1], lerp(.16, .75, g), f); key(pk("pO"), lerp(.30, .85, g) * (1 - .45 * ss((cam(max(0, t))[2] - 70) / 200)) * (.6 if t > 38 * B else 1), f); key(l, 7.0 * (1 - g) ** 1.3 + .02, f, "energy"); key(BG, lerp(.62, .27, g), f)
        for k in range(4): h = 0 if t < LIT[k] else (1 if t > LIT[k] + .22 or (t - LIT[k]) * FPS % 3 < 1.6 else .25); key(LED[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], .02 + 18 * h, f); [key(z, 950 * h, f, "energy") for z in LMP[k]]
    return S



if __name__ == "__main__":
    import time; t0 = time.time(); S = city(); import bpy; print("built", round(time.time() - t0), len(bpy.data.objects), flush=True); OUT = os.environ["OUT"]; os.makedirs(OUT, exist_ok=True)
    a, b = int(sys.argv[1]), int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    need = lambda f: not any(L + .16 < f / FPS < l - .20 for _, _, L, l, _ in ST)     # behind a painting nobody sees the city
    for f in (json.loads(os.environ["FR"]) if "FR" in os.environ else [f for f in range(a, b, st) if need(f)]):
        p = f"{OUT}/{f:04d}.png"
        if os.path.exists(p): continue
        t1 = time.time(); S.frame_set(f); S.render.filepath = p; bpy.ops.render.render(write_still=True); print(f, round(time.time() - t1, 1), flush=True)
