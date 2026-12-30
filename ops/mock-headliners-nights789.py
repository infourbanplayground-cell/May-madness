"""Nights 7, 8, 9: one famous object each (mock-ups, 31 Dec 2026). PRIVATE: the genres are secret.
  python3.13 ops/mock-headliners-nights789.py <pop|funk|stadium> <dir> [samples] [scale%]     after -paint.py; then ops/mock-headliners-nights789-print.mjs
pop = a pink soda ("pop") machine, a can per pair | funk = a 70s pinball table | stadium = the scoreboard under its floodlights"""
import sys
__file__ = __file__.replace("nights789", "night3"); s3 = open(__file__).read(); exec(s3[:s3.index('if what == "boombox":')])
def pic(f, z, m=None, w_=416, h_=740):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z)); o = bpy.context.object; o.scale = (w_ / 40, h_ / 40, 1); m = m or new("#FFFFFF", .16, 0, 1); N, L, P = shader(m); i = N.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{D}/{f}"); L.new(i.outputs[0], P.inputs["Base Color"]); o.data.materials.append(m); return o, i, m
def many(first, pts):
    for p in pts: c = first.copy(); c.location = p; sc.collection.objects.link(c)
def neon(pts, col, r=.06, e=5): tube(pts, r, new(col, .3, 0, 0, e), False)
if what == "pop":
    pb(-60, -60, 536, 860, -2.4, -2.2, two(rough(new("#53C9BE", .7), 14, .55, .85, .4, .05), "#3BB2AA", .5, .35, .75), .1)
    pink = rough(new("#F0468C", .24, 0, 1), 40, .14, .3, .03); hot = rough(new("#D92C74", .3, 0, .8), 40, .2, .36, .04); lit = new("#FFE9CF", .5, 0, .2, 1.0); dark = new("#3A0F28", .6)
    pb(8, 10, 400, 722, -2, .0, chrome, .8, .14); pb(12, 14, 392, 714, -.6, .22, pink, .74, .16)
    pb(26, 26, 364, 82, .1, .36, chrome, .5, .06); pb(31, 31, 354, 72, .2, .4, lit, .44, .03)
    for f in ((24, 118, 368, 530),): pb(*f, .1, .4, chrome, .3, .08)
    pb(31, 125, 354, 516, .3, .41, new("#FFC4CF", .6, 0, 0, .34), .22, .01)
    can = [(.001, -1.16), (.66, -1.16), (.8, -1.02), (.8, .92), (.66, 1.08), (.64, 1.16), (.58, 1.16), (.56, 1.1), (.001, 1.1)]
    cols = ("#F0327C", "#FFB400", "#14A89C", "#7A4BD0"); alu = rough(new("#C9C9CE", .3, 1), 60, .24, .4, .04)
    for g in range(4):
        y0 = 129 + g * 128
        pb(34, y0 + 100, 348, 24, .4, 1.5, chrome, .06, .05); pb(37, y0 + 102.5, 342, 19, 1.4, 1.53, new("#FFF7EA", .4, 0, .4, .12), .04, .01)
        for k in range(4):
            x = 78 + k * 86.6; m = rough(new(cols[g], .26, .35, .9), 50, .18, .32, .03) if k < 2 else rough(new("#E9E2DC", .3, .5, .7), 50, .22, .36, .03)
            for pr, mm in ((can[2:4], m), (can[:3], alu), (can[3:], alu)):
                o = lathe(0, 0, pr, mm, 96); o.matrix_world = Matrix.Translation((X(x), Y(y0 + 54), 1.1)) @ Matrix.Rotation(-math.pi / 2, 4, "X")
    for q in (36, 380): neon([(X(q), Y(134), .9), (X(q), Y(636), .9)], "#FF6FA8", .05, 2.4)
    pb(24, 658, 250, 58, .1, .34, chrome, .2, .06); pb(30, 664, 238, 46, .2, .36, dark, .14, .02); pb(30, 664, 238, 35, .3, .5, hot, .1, .06)
    pb(284, 658, 108, 58, .1, .34, chrome, .2, .06); pb(289, 663, 98, 48, .2, .38, hot, .16, .03); pb(368, 672, 5, 22, .36, .46, new("#1A0510", .4), .04, .01); disc(X(370), Y(702), .17, .3, .6, chrome)
    room(key=(-9, 12, 14), e=3300, size=2.6, fill=.42, sky=(.9, .8, .82)); light("AREA", (0, 21, 16), (0, 0, 0), 900, (1, 1, 1), shape="RECTANGLE", size=14, size_y=1.4)
elif what == "funk":
    wood = two(rough(new("#6A3414", .22, 0, .9), 50, .14, .3, .05, .02, (5, .35, 1)), "#3A1A0A", 1.5, .3, .72, (3.2, .22, 1)); pic("field.png", 0)
    for x in (-10, 404): pb(x, -20, 22, 800, -.4, 1.1, wood, .1, .1)
    pb(-20, -20, 456, 30, -.4, 1.1, wood, .1, .1); [tube([(X(x), Y(760), 1.0), (X(x), Y(-20), 1.0)], .06, chrome, False) for x in (13, 403)]
    arc = [(X(208 - 190 * math.cos(t)), Y(202 - 186 * math.sin(t)), .3) for t in np.linspace(0, math.pi, 60)]; tube(arc, .09, chrome, False); tube([(x, y, .12) for x, y, z in arc], .07, chrome, False)
    rub = rough(new("#F4EEE2", .5), 60, .4, .6, .1); post = lambda x, y, c="#F5A80F": lathe(X(x), Y(y), [(.17, 0), (.17, .1), (.1, .16), (.1, .4), (.17, .46), (.17, .58), (.05, .66), (.001, .66)], new(c, .2, 0, .8, .15), 40)
    for x, y, c in ((112, 142, "#F5A80F"), (208, 172, "#19A6A0"), (304, 142, "#F5A80F")):
        lathe(X(x), Y(y), [(.86, 0), (.86, .12), (.6, .2), (.6, .5)], rub, 80); lathe(X(x), Y(y), [(.8, .5), (.84, .56), (.8, .64), (.55, .76), (.3, .82), (.001, .84)], new(c, .2, 0, 1, .55), 80); lathe(X(x), Y(y), [(.34, .81), (.3, .88), (.001, .92)], new("#FFF3D6", .3, 0, 1, 2.2), 48); ring(X(x), Y(y), .8, .05, .56, chrome)
    onl, off = new("#FF8A00", .2, 0, 1, 1.5), new("#8A5418", .2, 0, 1)
    for gx in (30, 212):
        for gy in (212, 394):
            for i, w_ in enumerate(WINS):
                for k in range(3): x, y = X(gx + 121 + k * 18), Y(gy + 50 + i * 34); lathe(x, y, [(.2, .0), (.2, .05), (.17, .06)], chrome, 40); lathe(x, y, [(.165, .03), (.15, .07), (.08, .1), (.001, .11)], onl if k < w_ else off, 40)
    sling = new("#127C7A", .18, 0, 1, .12)
    for s in (-1, 1):
        a = [(208 + s * q, y) for q, y in ((150, 586), (150, 636), (104, 662))]; [post(*p) for p in a]; me = bpy.data.meshes.new("s"); me.from_pydata([(X(x), Y(y), z) for z in (.3, .4) for x, y in a], [], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]); o = bpy.data.objects.new("s", me); sc.collection.objects.link(o); me.materials.append(sling); tube([(X(x), Y(y), .3) for x, y in a + [a[0]]], .06, rub, False)
        p, q = (208 + s * 88, 664), (208 + s * 26, 690); f = new("#FBF3E0", .3, 0, .8); an = math.atan2(q[1] - p[1], q[0] - p[0])
        for ex, z0, z1, mt in ((3, .16, .4, new("#127C7A", .5)), (0, .1, .52, f)):
            hull = [(c[0] + (rr + ex) * math.cos(an + h + t), c[1] + (rr + ex) * math.sin(an + h + t)) for c, rr, h in ((q, 6.2, -math.pi / 2), (p, 11, math.pi / 2)) for t in np.linspace(0, math.pi, 24)]; n = len(hull); me = bpy.data.meshes.new("f"); me.from_pydata([(X(x), Y(y), z) for z in (z0, z1) for x, y in hull], [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]); o = bpy.data.objects.new("f", me); sc.collection.objects.link(o); me.materials.append(mt); d_ = o.modifiers.new("v", "BEVEL"); d_.width = .04; d_.segments = 3; d_.limit_method = "ANGLE"
        disc(X(p[0]), Y(p[1]), .13, .4, .58, chrome)
    ball(X(214), Y(622), .3, .3, new("#F2F2F4", .03, 1)); room(key=(-9, 12, 13), e=3600, col=(1, .88, .7), size=2.4, fill=.3); light("AREA", (0, 21, 16), (0, 0, 0), 700, (1, 1, 1), shape="RECTANGLE", size=14, size_y=1.4)
elif what == "stadium":
    o, i, m = pic("sky.png", -6, new("#000000", .9), 416 * 1.15, 740 * 1.15); N, L, P = shader(m); L.new(i.outputs[0], P.inputs["Emission Color"]); P.inputs["Emission Strength"].default_value = .8; [L.remove(l) for l in list(P.inputs["Base Color"].links)]
    st = two(rough(new("#D7DDE2", .4, .3, .2), 50, .3, .55, .12), "#A9B4BD", 1.2, .4, .75); pet = two(rough(new("#0C2733", .42, 0, .3), 60, .34, .55, .12), "#081B25", 1, .35, .7); blk = rough(new("#0A1216", .5), 60, .4, .6, .1)
    for x in (92, 324): pb(x - 9, 60, 18, 760, -1.6, -.8, st, .06, .06)
    for s in (0, 1):                                                   # the floodlight banks, on their gantries
        x0 = 22 + s * 200; pb(x0, 18, 172, 78, -.9, -.4, st, .1, .06); [rod((X(x0 + a), Y(96), -.7), (X(x0 + a), Y(150), -.7), .07, st) for a in (24, 148)]; [rod((X(x0 + a), Y(96), -.7), (X(x0 + b), Y(140), -.7), .04, st) for a, b in ((24, 86), (148, 86))]
        for r in range(2):
            for c in range(4): x, y = X(x0 + 24 + c * 41.3), Y(38 + r * 38); lathe(x, y, [(.44, -.45), (.44, -.12), (.4, -.1), (.36, -.2), (.12, -.38)], chrome, 64); lathe(x, y, [(.35, -.2), (.2, -.14), (.001, -.12)], new("#FFF4DC", .3, 0, 0, 9), 48)
    pb(12, 116, 392, 536, -.8, .0, st, .16, .1); pb(20, 124, 376, 520, -.2, .06, pet, .1, .03); [disc(X(x), Y(y), .08, 0, .06, steel, None, 6) for x in (16, 400) for y in range(130, 650, 64)]
    pb(28, 131, 360, 72, 0, .1, blk, .06, .02)
    G5 = dict(S="01111 10000 10000 01110 00001 00001 11110", T="11111 00100 00100 00100 00100 00100 00100", A="01110 10001 10001 11111 10001 10001 10001", D="11110 10001 10001 10001 10001 10001 11110", I="111 010 010 010 010 010 111", U="10001 10001 10001 10001 10001 10001 01110", M="10001 11011 10101 10101 10001 10001 10001", **{"3": "11110 00001 00001 01110 00001 00001 11110", "2": "01110 10001 00001 00010 00100 01000 11111", "1": "00100 01100 00100 00100 00100 00100 01110", "0": "01110 10001 10001 10001 10001 10001 01110"})
    lampon, lampoff = [], []
    def word(t, x, y, p, r):
        for ch in t:
            rows = G5[ch].split()
            for j, row in enumerate(rows):
                for k, b in enumerate(row): (lampon if b == "1" else lampoff).append((X(x + k * p), Y(y + j * p), .13, r))
            x += (len(rows[0]) + 1) * p
    word("STADIUM", 208 - 38 * 8.5 / 2, 142, 8.5, .088)
    for gx in (28, 212):
        for gy in (211, 428):
            pb(gx, gy, 176, 208, .02, .14, st, .08, .04); pb(gx + 4, gy + 4, 168, 34, .1, .17, new("#F2F4F2", .45), .04, .01)
            for i, w_ in enumerate(WINS): y = gy + 42 + i * 41; pb(gx + 4, y, 130, 38, .1, .2, rough(new("#123645", .4, 0, .4), 60, .3, .5, .1), .03, .02); pb(gx + 137, y, 35, 38, .1, .15, blk, .03, .01); word(str(w_), gx + 145.4, y + 5.4, 4.55, .05)
    for on, pts in ((1, lampon), (0, lampoff)):
        me = {}
        for x, y, z, r in pts:
            if r not in me: me[r] = ball(x, y, z + (.05 if r < .07 else 0), r * (1 if on else .8), new("#FF9414", .3, 0, 0, 2.6) if on else new("#1D2C33", .25, 0, .8), (1, 1, .7)); continue
            c = me[r].copy(); c.location = (x, y, me[r].location.z); sc.collection.objects.link(c)
    room(key=(-8, 14, 10), e=2300, col=(1, .8, .58), size=2.4, fill=.35, sky=(.5, .62, .85))
sc.render.filepath = dst; bpy.ops.render.render(write_still=True)
