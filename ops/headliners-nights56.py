"""HEADLINERS nights 5 and 6 (23 Dec). One famous object each, in the same studio as ops/headliners-boombox.py.
  $S/bv/bin/python ops/headliners-nights56.py <name> <dir> [samples] [scale%]
night 5, a DJ booth and festival wristbands: mixer dfront denim coral | dwin jog slot cap padc padw padn band0-6 pass
night 6, a theatre sign and a piano:         sign sfront piano velvet cream | board board5 litp keyi keyg keyn wkey bkey brass
night 10, a conductor's desk and an opera house: desk opera okbox plum | msheet obox oboxw royal opan keyb keyv keyh"""
import sys
__file__ = __file__.replace("nights56", "boombox"); src1 = open(__file__).read()
src1 = src1.replace('"win": (180, 170), ', '"win": (180, 170), "dwin": (184, 176), "jog": (120, 120), "slot": (86, 26), "cap": (20, 30), "padc": (140, 74), "padw": (140, 74), "padn": (140, 74), **{f"band{i}": (396, 50) for i in range(7)}, "pass": (250, 118), "board": (158, 242), "board5": (158, 162), "litp": (184, 86), "keyi": (140, 74), "keyg": (140, 74), "keyn": (140, 74), "wkey": (384, 68), "bkey": (150, 36), "brass": (300, 96), "msheet": (190, 268), "obox": (188, 100), "oboxw": (310, 92), "royal": (340, 136), "opan": (184, 86), "keyb": (140, 74), "keyv": (140, 74), "keyh": (140, 74), ', 1)
exec(src1[:src1.index('if what == "win":')]); rg = np.random.default_rng(6)
def poly(pts, z0, z1, m, bev=.06):
    n = len(pts); p = [(X(a), Y(b)) for a, b in pts][::-1]; me = bpy.data.meshes.new("p"); me.from_pydata([(a, b, z0) for a, b in p] + [(a, b, z1) for a, b in p], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); me.materials.append(m); d = o.modifiers.new("v", "BEVEL"); d.width = bev; d.segments = 3; d.limit_method = "ANGLE"; return o
def deck(sx, sy, k):        # a turntable's platter and record; k scales it (1 = 90 px radius)
    x, y = X(sx), Y(sy); vin = new("#0A0909", .32, 0, .3); N, L, P = shader(vin); P.inputs["Anisotropic"].default_value = .92; t = N.new("ShaderNodeTangent"); t.direction_type = "RADIAL"; t.axis = "Z"; L.new(t.outputs[0], P.inputs["Tangent"])
    lathe(0, 0, [(2.3 * k, .1), (2.3 * k, .42), (2.22 * k, .5), (2.08 * k, .5)], chrome).location = (x, y, 0); [box(x + 2.3 * k * math.cos(a), y + 2.3 * k * math.sin(a), .05 * k, .05 * k, .2, .44, blk, .01) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
    lathe(0, 0, [(r, .54 + .006 * math.sin(r / k * 160) - .02 * (abs((r / k - 1) % .3 - .15) < .012)) for r in np.linspace(2.06 * k, .7 * k, 260)], vin, 240).location = (x, y, 0); disc(x, y, .74 * k, .4, .555, two(rough(new("#FF4A28", .7), 70, .6, .8, .14, .01), "#E8381A", .9, .3, .75), None, 128); disc(x, y, .07 * k, .5, .72, chrome)
cobalt = rough(new("#1436B8", .3, 0, .8), 40, .2, .36, .04); ivory = rough(new("#F1E9DA", .34, 0, .7), 50, .24, .4, .05); coral = rough(new("#FF4A28", .4, 0, .5), 60, .3, .48, .05); navy = new("#070B1E", .12, 0, 1); gold = rough(new("#E0A544", .2, 1), 30, .14, .3, .03); green = rough(new("#0A7350", .25, 0, 1), 40, .16, .32, .04)
bulb = new("#FFB040", .3, 0, 0, 7); sock = rough(new("#C98A30", .3, 1), 40, .2, .4, .04); lit = new("#FFE2AE", .45, 0, .3, 1.2)
def bulbs(pts, step=19.6, r=.125):
    P_ = np.array(pts); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]
    for s in np.linspace(0, L_[-1], int(L_[-1] / step), endpoint=False): bx, by = np.interp(s, L_, P_[:, 0]), np.interp(s, L_, P_[:, 1]); disc(X(bx), Y(by), r * 1.36, 0, .1, sock); ball(X(bx), Y(by), .2, r, bulb)
def bricks(cols=("#1A2A2A", "#203230", "#162424")):
    pb(-60, -60, 536, 860, -1.5, -1.25, rough(new("#0A1010", .9), 14, .7, .95, .5, .05), .1); [pb(c * 54 + (r % 2) * 27, r * 27, 51.5, 24.5, -1.3, -1.08 - rg.uniform(0, .05), two(rough(new(cols[rg.integers(3)], .85), 40, .7, .95, .6, .04), "#0C1414", 1.6, .4, .8), .03, .03) for r in range(28) for c in range(-1, 9)]
def night(): room(key=(-9, 12, 12), e=1700, col=(1, .84, .64), size=2.4, fill=.17, sky=(.5, .55, .7))
if what == "dwin": pb(3, 3, W - 7, H - 7, 0, .16, chrome, .2, .05); pb(7, 7, W - 15, H - 15, .1, .185, navy, .15, .02); room(e=2600)
elif what == "jog": deck(60, 58, .55); studio(.7)
elif what == "slot": pb(3, 9.5, 80, 7, -.02, .02, new("#02040C", .6), .08); pb(2, 8.5, 82, 9, -.03, .005, steel, .1, .01); [pb(8 + i * 23, y, 1.4, 4, 0, .01, new("#C9D2F4", .6), .005, .001) for i in range(4) for y in (2.4, 19.6)]; room(e=2600)
elif what == "cap": pb(3, 2, 14, 25, .02, .3, coral, .06, .06); pb(3.6, 13.2, 12.8, 2.2, .28, .315, new("#FFF6E4", .5), .01, .005); [pb(4, y, 12, 1.2, .28, .31, coral, .01, .01) for y in (6, 9.4, 18.6, 22)]; room(e=2600)
elif what[:3] == "pad": m = {"c": rough(new("#FF4A28", .5, 0, 0, .3), 160, .42, .6, .2, .01), "w": rough(new("#EFE8DA", .55), 160, .45, .65, .2, .01), "n": rough(new("#122064", .5), 160, .42, .6, .2, .01)}[what[3]]; pb(4, 4, W - 9, H - 9, 0, .1, steel, .2, .05); pb(7, 7, W - 15, H - 15, .05, .34, m, .14, .09); studio(.62)
elif what[:4] == "band":        # a woven festival wristband: cloth, its edge stitch, the plastic bead that locks it
    i = int(what[4]); c0, c1 = (("#FF4A28", "#E63A1C"), ("#FFC21A", "#F2AE08"), ("#22B795", "#149E7F"), ("#FF8FB0", "#F47A9E"), ("#F4EDDE", "#E6DCC8"), ("#F4EDDE", "#E6DCC8"), ("#F0B93A", "#C98A14"))[i]; cl = new(c0, .82 if i < 6 else .42, 0 if i < 6 else .55); two(cl, c1, 2.2, .3, .7); N, L, P = shader(cl); g = N.new("ShaderNodeNewGeometry"); a = N.new("ShaderNodeMath")
    for j, d in enumerate("XY"): w_ = N.new("ShaderNodeTexWave"); w_.bands_direction = d; w_.inputs["Scale"].default_value = 9; w_.inputs["Distortion"].default_value = .6; L.new(g.outputs["Position"], w_.inputs["Vector"]); L.new(w_.outputs["Fac"], a.inputs[j])
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .45; b.inputs["Distance"].default_value = .02; L.new(a.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], P.inputs["Normal"]); ph = i * 1.7
    z = lambda x, y: .16 + .05 * np.sin(x * .8 + ph) + .03 * np.sin(x * 2.1 + ph * 2 + y * .4) - .03 * np.exp(-((np.abs(y) - .47) / .03) ** 2)
    grid(z, -4.8, 4.8, -.53, .53, 900, 90, cl); tail = grid(lambda x, y: .25 + .05 * np.sin(x * 2 + ph), 0, 1.05, -.36, .36, 90, 40, cl); tail.location = (-4.86, -.04, 0); tail.rotation_euler.z = .1
    bx = X(40); pb(27, 5, 20, 40, .06, .44, rough(new("#0E1A50" if i != 6 else "#141414", .4), 60, .3, .5, .08), .12, .08); pb(33, 9, 8, 32, .42, .455, new("#02040C", .5), .06, .01); studio(.62)
elif what == "pass": pb(4, 4, W - 9, H - 9, 0, .05, new("#FFFFFF", .1, 0, 1), .22, .02); pb(9, 9, W - 19, H - 19, .03, .056, rough(new("#0D1C6A", .2, 0, 1), 20, .08, .2, .02), .16, .004); pb(9, 9, W - 19, 24, .05, .059, rough(new("#FF4A28", .3, 0, 1), 20, .1, .25, .02), .14, .002); pb(W / 2 - 16, 14, 32, 7, .05, .064, new("#02040C", .7), .08, .002); tube([(X(W / 2 - 5), Y(16), .07), (X(W / 2 - 3), Y(4), .22), (X(W / 2), Y(-14), .2)], .07, chrome); studio(.7)
elif what in ("mixer", "dfront"):
    pb(-60, -60, 536, 860, -1.6, -1.4, two(rough(new("#1436B8", .7), 14, .55, .85, .5, .05), "#0C2286", .5, .35, .75), .1); pb(8, 8 if what == "mixer" else 10, 400, 724 if what == "mixer" else 900, -1.2, .0, chrome, .4, .1); pb(11, 11 if what == "mixer" else 13, 394, 718 if what == "mixer" else 900, -.4, .1, ivory, .36, .1); [disc(X(x), Y(y), .1, .08, .14, steel, None, 6) for x in (24, 392) for y in ((25, 715) if what == "mixer" else (26,))]
    if what == "mixer":
        for x in (101, 297): deck(x, 176, .9)
        for x, a in ((192, -1), (388, -1)): disc(X(x), Y(96), .34, .1, .3, blk); disc(X(x), Y(96), .2, .3, .7, chrome); tube([(X(x), Y(96), .72), (X(x + 1), Y(170), .8), (X(x - 12), Y(214), .76), (X(x - 30), Y(236), .66)], .05, chrome); q = box(X(x - 34), Y(240), .42, .2, .56, .74, coral, .03); q.rotation_euler.z = .62
        pb(122, 664, 172, 34, .06, .13, blk, .1, .03); pb(132, 679, 152, 4, .1, .135, new("#000000", .8), .04, .002); pb(236, 667, 18, 28, .1, .4, coral, .06, .06); pb(237, 680, 16, 2.4, .38, .415, new("#FFF6E4", .5), .01, .005)
    studio(.92)
elif what in ("denim", "coral"): pb(-60, -60, 536, 860, -.5, 0, two(rough(new("#1436B8", .8) if what == "denim" else new("#FF5230", .8), 14, .6, .92, .5, .05), "#0C2286" if what == "denim" else "#E93A18", .5, .35, .75), .1); studio(.9)
# night 6
elif what in ("board", "board5"): pb(3, 3, W - 7, H - 7, 0, .22, gold, .14, .05); pb(7, 7, W - 15, H - 15, .1, .235, lit, .08, .01); pb(7, 7, W - 15, 34 if what == "board" else 24, .2, .27, green, .06, .02); room(e=1700, col=(1, .84, .64), fill=.2)
elif what == "litp": pb(3, 3, W - 7, H - 7, 0, .16, gold, .2, .05); pb(7, 7, W - 15, H - 15, .08, .175, lit, .14, .01); room(e=1700, col=(1, .84, .64), fill=.2)
elif what in ("keyi", "keyg", "keyn"): m = {"i": rough(new("#F4EBD6", .25, 0, .8), 50, .16, .3, .03), "g": new("#FF9A1E", .3, 0, .8, .5), "n": rough(new("#0B0C0B", .12, 0, 1), 50, .08, .2, .02)}[what[3]]; pb(4, 4, W - 9, H - 9, 0, .12, gold, .2, .05); pb(8, 8, W - 17, H - 17, .06, .4, m, .12, .1); studio(.62)
elif what == "wkey": pb(1, 1, W - 3, H - 3, -.3, .3, rough(new("#F6EEDC", .2, 0, .9), 40, .1, .24, .02), .08, .05); studio(.72)
elif what == "bkey": q = pb(0, 4, W - 8, H - 9, 0, .5, rough(new("#0A0A0A", .16, 0, 1), 60, .1, .26, .03), .08, .1); studio(.72)
elif what == "brass": pb(4, 4, W - 9, H - 9, 0, .12, rough(new("#D9A441", .24, 1), 70, .16, .36, .06, .02, (.25, 6, 1)), .16, .04); pb(10, 10, W - 21, H - 21, .1, .124, new("#5A3A10", .5), .12, .002); pb(11.4, 11.4, W - 23.8, H - 23.8, .1, .13, rough(new("#D9A441", .24, 1), 70, .16, .36, .06, .02, (.25, 6, 1)), .11, .004); [disc(X(x), Y(H / 2), .1, .1, .17, gold) for x in (20, W - 20)]; studio(.8)
elif what in ("sign", "sfront"):
    bricks(); f = what == "sfront"
    def crown(k):
        if f: a = [(6 + k, 860), (6 + k, 74 + k), (40 + k * .4, 74 + k), (40 + k, 44 + k)]; R = 172 - k; c_, sq = 150, .85
        else: a = [(12 + k, 700 - k), (12 + k, 148 + k), (56 + k * .4, 148 + k), (56 + k, 104 + k)]; R = 170 - k; c_, sq = 170, .92
        if f: return [(6 + k, 860), (6 + k, 30 + k), (18 + k, 18 + k), (398 - k, 18 + k), (410 - k, 30 + k), (410 - k, 860)]
        mid = [(208 - R * math.cos(t), c_ - (R * sq) * math.sin(t)) for t in np.linspace(.42, math.pi - .42, 60)]; return a + mid + [(416 - x, y) for x, y in a[::-1]]
    w1, w2 = (15, 17) if f else (27, 30); poly(crown(0), -1, -.1, gold, .1); poly(crown(3 if f else 5), -.4, .02, green, .06); poly(crown(w1), -.2, .1, gold, .05); poly(crown(w2), -.1, .14, rough(new("#0B4030", .3, 0, .8), 40, .2, .36, .04), .03); c = crown(8 if f else 16); bulbs(c if f else c + [c[0]], 15 if f else 19.6, .09 if f else .125); night()
elif what == "piano":
    lac = rough(new("#0A0B0A", .1, 0, 1), 20, .05, .14, .01); pb(-60, -60, 536, 860, -1.5, -1.3, lac, .1); pb(-20, 76, 456, 490, -1.3, -.55, new("#050505", .8), .02); pb(-20, 66, 456, 12, -1.3, .42, lac, .06, .05); pb(-20, 564, 456, 200, -1.3, .42, lac, .06, .06); pb(-20, -40, 456, 108, -1.3, .5, lac, .06, .06); pb(-20, 78, 38, 486, -1, .56, lac, .02, .05); pb(17, 78, 5, 486, -1, .42, new("#A3101C", .95), .01, .02); pb(-20, 70, 456, 1.6, .42, .52, gold, .01, .005); pb(-20, 563, 456, 1.6, .38, .44, gold, .01, .005); room(key=(-9, 12, 12), e=3400, col=(1, .86, .68), size=2.4, fill=.07, sky=(.5, .6, .62))
elif what == "velvet":
    m = new("#06543A", .85); shader(m)[2].inputs["Sheen Weight"].default_value = .12; grid(lambda x, y: .55 * np.sin(x * 2.6 + .5 * np.sin(y * .18) + .3 * np.sin(x * .9)) + .16 * np.sin(x * 6.3 + y * .12), -6, 6, -10.5, 10.5, 700, 220, m); room(key=(-11, 8, 8), e=5200, col=(1, .85, .62), size=2, fill=.2)
elif what == "cream": pb(-60, -60, 536, 860, -.5, 0, two(rough(new("#EBC878", .9), 60, .75, .95, .3, .01), "#DDAF55", .6, .3, .75), .1); studio(.85)
# night 10
if what in ("desk", "opera", "okbox", "plum", "msheet", "obox", "oboxw", "royal", "opan", "keyb", "keyv", "keyh"):
    wal = two(rough(new("#4A2412", .24, 0, .8), 50, .16, .32, .06, .02, (.35, 5, 1)), "#2A1208", 1.5, .3, .72, (.22, 3.2, 1)); plu = new("#4A1068", .85); shader(plu)[2].inputs["Sheen Weight"].default_value = .15; cream = two(rough(new("#F6E9CF", .5, 0, .3), 60, .4, .6, .08), "#EAD7B2", 1.2, .35, .8)
    folds = lambda x, y: .55 * np.sin(x * 2.6 + .5 * np.sin(y * .18) + .3 * np.sin(x * .9)) + .16 * np.sin(x * 6.3 + y * .12)
    def drape(x0, x1, y0, y1, n, z0):        # a swag: gathers falling from a rail, its hem in scallops, a gold fringe along it
        a, b, c, d = X(x0), X(x1), Y(y1), Y(y0); s = lambda x: np.abs(np.sin((x - a) / (b - a) * math.pi * n)); hem = lambda x: c + (d - c) * .5 * (1 - s(x) ** .7)
        grid(lambda x, y: (z0 + .09 * np.sin(x * 21) * (.4 + .6 * (d - y) / (d - c)) + .16 * s(x) * (1 - (y - c) / (d - c)), y > hem(x)), a, b, c, d, 700, 120, plu); xs = np.linspace(a, b, 160); tube([(q, float(hem(q)), z0 + .1 + .16 * float(s(q)) * .6) for q in xs], .035, gold, False)
    def balcony(w_, h_, top, n, z=0):         # one box of the house: dark inside, its swag, a gold rail, the cream front with its moulding
        pb(5, 3, w_ - 11, h_ - 9, -.02, .06, new("#12030F", .8), .1); drape(8, w_ - 9, 4, top + 9, n, .16); pb(2, top, w_ - 5, 7, .0, .5, gold, .06, .06); pb(4, top + 6, w_ - 9, h_ - top - 12, .0, .3, cream, .12, .05); f = (10, top + 12, w_ - 21, h_ - top - 24)
        x, y, u, v = f; tube([(X(x), Y(y), .31), (X(x + u), Y(y), .31), (X(x + u), Y(y + v), .31), (X(x), Y(y + v), .31), (X(x), Y(y), .31)], .035, gold, False); [ball(X(a), Y(b), .32, .075, gold, (1, 1, .7)) for a in (x, x + u) for b in (y, y + v)]
    if what == "msheet":
        pap = new("#F6EDD8", .9); two(rough(pap, 90, .8, .95, .2, .01), "#E9DCBE", .5, .3, .75); w0, h0 = (W - 14) / 80, (H - 14) / 80; grid(lambda x, y: .05 + .03 * np.sin(x * .8 + y * .4) + .16 * np.clip((x / w0) ** 2 * (y / h0) ** 2, 0, 1) ** 2 + .02 * np.exp(-np.abs(x) / .06), -w0, w0, -h0, h0, 360, 480, pap); room(e=2600)
    elif what == "obox": balcony(W, H, 24, 3); studio(.7)
    elif what == "oboxw": balcony(W, H, 22, 5); studio(.7)
    elif what == "royal": balcony(W, H, 40, 3); [ball(X(x), Y(8), .3, .2, gold) for x in (12, W - 14)]; studio(.7)
    elif what == "opan": pb(3, 3, W - 7, H - 7, 0, .2, gold, .1, .07); pb(8, 8, W - 17, H - 17, .1, .205, new("#1C0A12", .2, 0, .9), .06, .02); room(e=2600)
    elif what[:3] == "key": pb(4, 4, W - 9, H - 9, 0, .12, gold, .16, .05); pb(8, 8, W - 17, H - 17, .06, .4, {"b": rough(new("#E0A544", .22, 1), 70, .14, .32, .05, .02, (.25, 6, 1)), "v": rough(new("#F4EBD6", .25, 0, .8), 50, .16, .3, .03), "h": wal}[what[3]], .12, .1); studio(.62)
    elif what == "desk":
        [pb(-20, i * 150 - 20, 456, 149, -.4, -.06 - .004 * (i % 2), wal, .02, .02) for i in range(6)]; pb(12, 12, 392, 716, -.1, -.04, gold, .3, .01); pb(14, 14, 388, 712, -.09, -.036, wal, .28, .004)
        lathe(0, 0, [(.001, 0), (.045, .1), (.05, 2.4), (.08, 4.6), (.1, 5.9)], rough(new("#FBF4E2", .35, 0, .6), 50, .25, .4, .04), 40).matrix_world = Matrix.Translation((X(70), Y(682), .2)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(.0, 4, "X"); lathe(0, 0, [(.001, 5.8), (.12, 5.84), (.18, 6.1), (.24, 6.55), (.18, 6.95), (.001, 7.02)], two(rough(new("#C98A4E", .8), 60, .6, .9, .6), "#8E5426", 5, .4, .7), 48).matrix_world = Matrix.Translation((X(70), Y(682), .2)) @ Matrix.Rotation(math.pi / 2, 4, "Y"); studio(.85)
    elif what == "opera":
        pb(-60, -60, 536, 860, -1, -.4, two(rough(new("#5A1A78", .6), 30, .4, .7, .2), "#421058", 1.2, .35, .7), .1)
        [pb(x, -20, 9, 800, -.42, -.36, rough(new("#6A248C", .4, 0, .3), 40, .3, .5, .1), .04, .03) for x in range(20, 400, 23)]      # a striped satin wall
        for x in (3, 403): pb(x, -20, 10, 800, -.4, .2, gold, .06, .1)
        studio(.8)
    elif what in ("plum", "okbox"):
        grid(folds, -6, 6, -10.5, 10.5, 700, 220, plu)
        if what == "okbox": [pb(*q, .7, 1.2, gold, .1, .12) for q in ((7, -20, 7, 800), (402, -20, 7, 800), (4, 9, 408, 9))]; drape(12, 404, 14, 62, 4, .95)
        room(key=(-11, 8, 8), e=4600, col=(1, .85, .66), size=2, fill=.25)
sc.render.filepath = dst; bpy.ops.render.render(write_still=True)
