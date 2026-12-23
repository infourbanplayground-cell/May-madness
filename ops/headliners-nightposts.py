"""HEADLINERS: every night's album, single, line-up, draw and points are a DIFFERENT OBJECT (owner, 23 Dec: "i dont want a reppetive style").
  $S/bv/bin/python ops/headliners-nightposts.py <name> <dir> [samples] [scale%]      (plates 416 x 740 px; sprites have no background)
n2 Groove     gframe dfloor stripes | tv        n3 Hip-hop  brick pend | cdcase sbox0 sbox1       n4 Khaliji  window arch tray drumwall
n5 Electronic stage5 towers                     n6 Jazz     pcase book club chalk | ticket        n10 Orchestra gallery invite spot tiers honour"""
import sys
__file__ = __file__.replace("nightposts", "nights56"); src2 = open(__file__).read()
src2 = src2.replace('"dwin": (184, 176), ', '"dwin": (184, 176), "tv": (190, 230), "cdcase": (356, 324), "sbox0": (388, 140), "sbox1": (388, 140), "ticket": (320, 610), ', 1)
exec(src2[:src2.index('if what == "dwin":')])
flat = lambda c, c2, r=.7, z=0: pb(-60, -60, 536, 860, z - 1.6, z - 1.4, two(rough(new(c, r), 14, max(.1, r - .15), min(.98, r + .2), .5, .05), c2, .5, .35, .75), .1)
wood = lambda c="#4A2412", c2="#2A1208", v=False: two(rough(new(c, .3, 0, .6), 50, .2, .38, .08, .02, (5, .35, 1) if v else (.35, 5, 1)), c2, 1.5, .3, .72, (3.2, .22, 1) if v else (.22, 3.2, 1))
paper = lambda c="#F6EDD8", c2="#E9DCBE": two(rough(new(c, .9), 90, .8, .95, .2, .01), c2, .5, .3, .75)
def frame(x, y, w_, h_, t, z0, z1, m, r=.06):         # four mitred lengths around a hole: x, y, w, h are the OUTSIDE
    for q in ((x, y, w_, t), (x, y + h_ - t, w_, t), (x, y + t + .3, t, h_ - 2 * t - .6), (x + w_ - t, y + t + .3, t, h_ - 2 * t - .6)): pb(*q, z0, z1, m, r, (z1 - z0) * .35)
def head(x, y, r, m, arm=0):      # somebody in the crowd, from behind
    ball(X(x), Y(y), 1, r, m); ball(X(x), Y(y) - r * 2, .8, r * 1.9, m, (1, 1, .6))
    if arm: rod((X(x) + r * arm, Y(y) - r, 1), (X(x) + r * arm * 1.7, Y(y) + r * 3.4, 1), r * .32, m, 12); ball(X(x) + r * arm * 1.7, Y(y) + r * 3.6, 1, r * .42, m)
def crowd(y0): m = new("#04050C", .8); [head(-6 + i * 23 + rg.uniform(-6, 6), y0 + (i % 3) * 9 + rg.uniform(-4, 4), rg.uniform(.24, .3), m, rg.choice([0, 0, 1, -1])) for i in range(20)]; [head(-10 + i * 34 + rg.uniform(-6, 6), y0 + 44 + rg.uniform(-4, 6), rg.uniform(.34, .42), m, rg.choice([0, 1, -1])) for i in range(14)]
def truss(x0, y0, x1, y1, m, w_=.3):
    a, b = Vector((X(x0), Y(y0), .4)), Vector((X(x1), Y(y1), .4)); d = (b - a).normalized(); n = Vector((-d.y, d.x, 0)) * w_ / 2; k = max(2, int((b - a).length / .45)); [rod(a + s * n, b + s * n, .035, m, 10) for s in (1, -1)]; [rod(a + d * (b - a).length * i / k + n * (1 if i % 2 else -1), a + d * (b - a).length * (i + 1) / k - n * (1 if i % 2 else -1), .02, m, 8) for i in range(k)]
plaster = lambda c="#D9B98A", c2="#C49E6A": rough(two(new(c, .92), c2, .7, .3, .75), 26, .8, .98, .6, .05)
day = lambda e=4300: room(key=(-9, 12, 12), e=e, size=2.4, fill=.3)
if what == "gframe":      # a gold record, framed
    flat("#7A1030", "#4A0A20"); frame(34, 40, 348, 506, 20, -1.4, .5, wood("#6B3414", "#3A1808")); frame(52, 58, 312, 470, 5, -1.4, .3, gold, .02); pb(54, 60, 308, 466, -1.4, -.2, paper("#F3DDB4", "#E4C68E"), .02)
    x, y = X(208), Y(178); g = rough(new("#E8AE3C", .2, 1), 50, .12, .26, .02); lathe(x, y, [(r, -.1 + .012 * math.sin(r * 62) - .02 * (abs((r - .9) % .52 - .26) < .02)) for r in np.linspace(2.55, .92, 320)], g, 240); lathe(x, y, [(2.56, -.2), (2.56, -.1)], g, 240); disc(x, y, .93, -.2, -.07, two(rough(new("#F2541B", .7), 70, .6, .85, .15, .01), "#D83A12", .9, .3, .75), None, 128); disc(x, y, .08, -.1, -.05, new("#3B0D1A", .9))
    for wx in (76, 214): frame(wx, 298, 126, 122, 4, -.25, .02, gold, .02); pb(wx + 4, 302, 118, 114, -.25, -.19, new("#F2541B", .8), .01)
    pb(92, 434, 232, 78, -.25, -.1, rough(new("#D9A441", .24, 1), 70, .16, .34, .05, .02, (.25, 6, 1)), .06, .03); [disc(X(a), Y(b), .05, -.1, -.06, gold) for a in (99, 317) for b in (441, 505)]; day()
elif what == "dfloor":    # a lit dance floor under a mirror ball, seen from the edge of it
    cols = ["#FF3D0A", "#FF9A00", "#D8005A", "#FFD23A", "#7A0F6A"]; pb(-60, -60, 536, 860, -8, -7.9, new("#1A0510", .6), .1)
    for i in range(-7, 8):
        for j in range(11): c = cols[(i * 2 + j * 3 + (i * j) % 3) % 5]; q = box(i * 1.5, 1.5 - j * 1.5, 1.4, 1.4, -.2, 0, new(c, .16, 0, 1, .9 if (i + 2 * j) % 4 else .28), .04)
    [box(i * 1.5 - .75, -6, .1, 17, -.22, .01, chrome, .01) for i in range(-7, 9)]
    pb(-300, -60, 1000, 100, -.3, -.2, new("#1A0510", .5), .01); q = box(0, 2.6, 30, .3, -.3, 16, two(rough(new("#5A0C28", .7), 10, .5, .9, .4, .1), "#2A0616", .4, .3, .7), .02)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5, location=(0, .6, 9.6), segments=40, ring_count=20); q = bpy.context.object; q.data.materials.append(new("#F4F0FF", .05, 1)); q.data.polygons.foreach_set("use_smooth", [False] * len(q.data.polygons)); q.modifiers.new("w", "BEVEL").width = .02; rod((0, .6, 11), (0, .6, 16), .04, chrome)
    cam.location = (0, -19.5, 6.6); cam.rotation_euler = (Vector((0, 2, 4.6)) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(43)
    for a, c in ((-5, (1, .4, .1)), (0, (1, .8, .4)), (5, (1, .1, .4))): light("SPOT", (a, -6, 15), (a * .5, 2.4, 7), 5200, c, spot_size=.5, spot_blend=.6)
    light("AREA", (-4, -9, 13), (0, .6, 9.6), 4200, (1, .9, .8), size=3); light("AREA", (5, -12, 12), (0, .6, 9.6), 2400, (1, .5, .6), size=2); bg.inputs[0].default_value = (.5, .1, .2, 1); bg.inputs[1].default_value = .25
elif what == "stripes": flat("#F3DDB4", "#E6CB96", .8); day(3600)
elif what == "tv":        # a seventies set in orange plastic
    pb(6, 4, W - 13, H - 12, 0, .5, rough(new("#F2641B", .22, 0, .9), 40, .14, .28, .03), .8, .2); pb(14, 12, W - 29, 160, .4, .58, new("#2A0A12", .4), .7, .08); pb(19, 17, W - 39, 150, .5, .64, new("#3B0D1A", .1, 0, 1, .15), .62, .07); [(disc(X(x), Y(198), .3, .4, .56, chrome), disc(X(x), Y(198), .22, .5, .74, new("#2A0A12", .4))) for x in (134, 162)]; [pb(24 + i * 9, 184, 4, 27, .42, .52, new("#7A1A08", .6), .04, .01) for i in range(9)]; studio(.7)
elif what == "brick":
    pb(-60, -60, 536, 860, -1.5, -1.25, rough(new("#C9B59A", .95), 14, .8, .98, .7, .06), .1); [pb(c * 54 + (r % 2) * 27, r * 25, 51, 22.4, -1.3, -1.06 - rg.uniform(0, .06), two(rough(new(("#A5402A", "#8E3322", "#B24C30", "#7E2C20")[rg.integers(4)], .85), 40, .7, .95, .7, .05), "#5E2016", 1.6, .4, .8), .03, .03) for r in range(-2, 32) for c in range(-1, 9)]; day(4700)
elif what == "pend":      # a gold chain and its medallion on black leather
    pb(-60, -60, 536, 860, -.5, -.1, rough(new("#121011", .45, 0, .2), 26, .32, .55, .9, .06), .1); g = rough(new("#EDB53A", .14, 1), 40, .1, .2, .02)
    for sd in (-1, 1):
        P0, P1, P2 = Vector((X(208 + sd * 150), Y(-20), 0)), Vector((X(208 + sd * 128), Y(90), 0)), Vector((X(208 + sd * 34), Y(122), 0)); ts = np.linspace(0, 1, 19)
        for i, t in enumerate(ts): p = P0 * (1 - t) ** 2 + P1 * 2 * t * (1 - t) + P2 * t * t; d = (P1 - P0) * (1 - t) + (P2 - P1) * t; bpy.ops.mesh.primitive_torus_add(location=(p.x, p.y, .16), major_radius=.27, minor_radius=.085, major_segments=40, minor_segments=14); q = bpy.context.object; q.scale = (1.35, .85, 1); q.rotation_euler = (1.15 if i % 2 else .15, 0, math.atan2(d.y, d.x)); q.data.materials.append(g); bpy.ops.object.shade_smooth()
    x, y = X(208), Y(238); lathe(x, y, [(2.75, -.1), (2.75, .2), (2.66, .32), (2.4, .34), (2.3, .2)], g, 200); disc(x, y, 2.35, -.1, .12, new("#1A1012", .4), None, 128); [ball(x + 2.53 * math.cos(a), y + 2.53 * math.sin(a), .34, .085, new("#FFFFFF", .02, 1)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]; pb(190, 112, 36, 26, .0, .4, g, .2, .1); studio(.9)
elif what == "cdcase":    # a jewel case, its hinge on the left
    pb(4, 4, W - 9, H - 9, 0, .16, new("#DADCE0", .08, 0, 1), .05, .04); pb(6, 6, 26, H - 13, .1, .2, new("#151416", .2, 0, 1), .03, .02); [pb(9 + i * 5, 10, 1.6, H - 21, .18, .215, new("#2A282B", .3), .01, .004) for i in range(4)]; pb(34, 9, W - 45, H - 19, .12, .165, new("#E8A21C", .7), .01, .002); studio(.7)
elif what[:4] == "sbox":  # the end of a trainer box: lid, body, its label
    c, l_ = (("#C3121C", "#E8E2D4"), ("#E8E2D4", "#C3121C"))[int(what[4])]; pb(10, 34, W - 21, H - 42, 0, .4, two(rough(new(c, .7), 60, .6, .85, .2, .01), c, 1), .04, .03); pb(4, 4, W - 9, 36, .0, .6, two(rough(new(l_, .7), 60, .6, .85, .2, .01), l_, 1), .05, .04); pb(118, 50, 252, 76, .36, .415, paper("#FBF6EA", "#EFE6D2"), .02, .004); studio(.7)
elif what == "window":    # carved shutters thrown open on the evening
    w_ = pb(-60, -60, 536, 860, -.6, -.1, plaster(), .1); pb(84, 60, 248, 384, -.12, -.06, new("#141A4A", .9, 0, 0, .12), .02); frame(76, 52, 264, 400, 14, -.12, .3, wood("#7A4320", "#4A2410", True), .03); ow = wood("#6E3A1A", "#3F1E0C", True)
    for x0 in (2, 332):
        pb(x0, 54, 82, 396, .0, .42, ow, .04, .05)
        for j in range(3):
            frame(x0 + 9, 64 + j * 128, 64, 118, 6, .3, .52, ow, .02); cx, cy = x0 + 41, 123 + j * 128
            for r_, st in ((1.0, 3), (1.0, 2)):
                for i in range(8): a, b = i * math.pi / 4, (i + st) * math.pi / 4; rod((X(cx) + r_ * .66 * math.cos(a), Y(cy) + r_ * 1.2 * math.sin(a), .47), (X(cx) + r_ * .66 * math.cos(b), Y(cy) + r_ * 1.2 * math.sin(b), .47), .035, ow, 8)
            disc(X(cx), Y(cy), .16, .4, .56, gold)
    pb(60, 446, 296, 22, -.1, .9, ow, .05, .08); room(key=(-10, 9, 10), e=4200, col=(1, .72, .42), size=1.4, fill=.32, sky=(.6, .6, .9))
elif what == "arch":      # two plaster niches with a lamp in each
    pb(-60, -60, 536, 860, -1.2, -1.0, plaster("#CFA56C", "#B98A50"), .1); pl = plaster("#E6CDA0", "#D6B47E")
    for cx in (110, 306):
        R = 86; A = [(cx - R, 520), (cx - R, 190)] + [(cx - R * math.cos(t), 190 - R * 1.25 * math.sin(t) ** .8) for t in np.linspace(.05, math.pi - .05, 50)] + [(cx + R, 190), (cx + R, 520)]; k = 1.12; poly([(cx + (a - cx) * k, b - (8 if b < 190 else 0)) for a, b in A[:-1]] + [(cx + R * k, 528), (cx - R * k, 528)], -1.1, -.62, pl, .06); m = new("#A81F12", .8, 0, 0, .22); poly(A, -.7, -.58, two(m, "#5E0E0A", .5, .3, .8), .01)
        tube([(X(a), Y(b), -.56) for a, b in A], .07, gold, False); light("POINT", (X(cx), Y(150), 1.6), (0, 0, 0), 120, (1, .6, .25))
    pb(6, 524, 404, 20, -1.1, .2, pl, .04, .06); room(key=(-9, 12, 9), e=2500, col=(1, .8, .56), size=1.6, fill=.25)
elif what == "tray":      # an engraved brass coffee tray with the pot in the middle
    flat("#8E1A18", "#5C0C10", .9); g = rough(new("#DDA23C", .22, 1), 60, .14, .32, .06); x, y = X(208), Y(392); lathe(x, y, [(4.98, -1.3), (5.0, -.8), (4.86, -.7), (4.7, -.95), (4.6, -1.12), (.01, -1.14)], g, 260)
    e_ = new("#6A3E0C", .5, .6); [lathe(x, y, [(r + .03, -1.13), (r + .03, -1.115), (r - .03, -1.115), (r - .03, -1.13)], e_, 260) for r in (4.45, 4.3, 1.25)]; [box(x + 4.375 * math.cos(a), y + 4.375 * math.sin(a), .09, .09, -1.13, -1.11, e_, .01) for a in np.linspace(0, 2 * math.pi, 80, endpoint=False)]; [rod((x + 1.35 * math.cos(a), y + 1.35 * math.sin(a), -1.13), (x + 4.2 * math.cos(a), y + 4.2 * math.sin(a), -1.13), .022, e_, 8) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    lathe(x, y, [(.85, -1.1), (1.02, -.6), (.9, -.1), (.55, .5), (.62, .8), (.6, .95), (.32, 1.2), (.1, 1.45), (.14, 1.6), (.001, 1.72)], g, 160); q = lathe(0, 0, [(.2, 0), (.12, .5), (.05, .95), (.001, 1.0)], g, 40); q.location = (x + .55, y - .2, .5); q.rotation_euler = (0, 1.35, -.25); tube([(x - .6, y + .1, .7), (x - 1.25, y + .22, .5), (x - 1.2, y + .2, -.3), (x - .9, y + .1, -.6)], .09, g); room(key=(-9, 12, 11), e=3900, col=(1, .84, .62), size=2, fill=.3)
elif what == "drumwall":  # a frame drum lying on a red rug's edge
    flat("#8E1A18", "#5C0C10", .95); x, y = X(208), Y(196); lathe(x, y, [(4.1, -1.3), (4.14, -.2), (4.0, -.08), (3.86, -.14)], wood("#8A4A20", "#5A2A10"), 260); disc(x, y, 3.88, -.4, -.18, two(rough(new("#F0DDB4", .6, 0, .2), 30, .5, .75, .2), "#D9B878", .6, .35, .8), None, 200)
    for a in np.linspace(.3, 2 * math.pi + .3, 7, endpoint=False): q = disc(x + 4.05 * math.cos(a), y + 4.05 * math.sin(a), .34, -.1, -.02, gold)
    [lathe(x, y, [(r, -.175), (r - .05, -.172)], new("#A8231C", .7), 200) for r in (3.55, 3.4)]; room(key=(-9, 12, 11), e=3900, col=(1, .84, .62), size=2, fill=.3)
elif what in ("stage5", "towers"):
    pb(-60, -60, 536, 860, -2.4, -2.2, two(new("#0A1C78", .9, 0, 0, .1), "#040A34", .3, .3, .8), .1); led = lambda x, y, w_, h_, c="#1E50FF": (pb(x - 5, y - 5, w_ + 10, h_ + 10, -.6, -.1, new("#0A0C16", .5), .06, .04), pb(x, y, w_, h_, -.3, -.04, new(c, .9, 0, 0, .42), .02, .01)); al = rough(new("#C9CCD6", .3, 1), 50, .2, .4, .04)
    if what == "stage5": led(44, 84, 328, 420); truss(-10, 52, 426, 52, al, .55); [truss(x, 40, x, 740, al, .45) for x in (22, 394)]; L_ = [(40 + i * 48, 66) for i in range(8)]; pb(-20, 524, 456, 40, -.6, .4, blk, .05, .05); [pb(x, 540 - 0, 60, 60, -.4, .8, blk, .08, .06) for x in (6, 350)]
    else: [led(x, 74, 176, 446, c) for x, c in ((18, "#1E50FF"), (222, "#FF4A1E"))]; truss(-10, 46, 426, 46, al, .55); [truss(x, 40, x, 740, al, .3) for x in (7, 208, 409)]; L_ = [(30 + i * 51, 58) for i in range(8)]
    for x, y in L_: disc(X(x), Y(y), .24, .4, .7, blk); ball(X(x), Y(y), .72, .17, new("#FF7A50" if (int(x) // 40) % 2 else "#CFE0FF", .3, 0, 0, 6))
    crowd(628); light("AREA", (0, 6, 12), (0, -4, 0), 1500, (.6, .75, 1), size=8); light("SPOT", (-9, 10, 9), (3, -8, 0), 5200, (1, .4, .25), spot_size=.6); light("SPOT", (9, 10, 9), (-3, -8, 0), 5200, (.4, .6, 1), spot_size=.6); bg.inputs[0].default_value = (.2, .3, .8, 1); bg.inputs[1].default_value = .2
elif what == "pcase":     # the poster case outside the theatre
    bricks(); pb(30, 36, 356, 580, -1.1, -.2, gold, .14, .1); pb(36, 42, 344, 568, -.4, -.1, green, .12, .06); frame(54, 60, 308, 532, 7, -.2, .24, gold, .03); pb(60, 66, 296, 520, -.2, -.04, new("#F8E2B0", .7, 0, .1, .4), .02, .004); bulbs([(45, 51), (371, 51), (371, 601), (45, 601), (45, 51)], 19.5, .1); night()
elif what == "ticket":    # a big old admission ticket, torn along one end
    p = [(8, 8), (312, 8), (312, 420)] + [(312 - 15 * math.sin(t), 436 - 16 * math.cos(t)) for t in np.linspace(0, math.pi, 14)] + [(312, 452)] + [(312 - i * 8, 594 + (5 if i % 2 else 0) + rg.uniform(-1, 1)) for i in range(39)] + [(8, 452)] + [(8 + 15 * math.sin(t), 436 + 16 * math.cos(t)) for t in np.linspace(0, math.pi, 14)] + [(8, 420)]; poly(p, .02, .09, paper("#F2D79A", "#E2BE72"), .008); [disc(X(28 + i * 10.6), Y(436), .045, .08, .096, new("#3A2A14", .9), None, 12) for i in range(26)]; room(e=2600)
elif what == "book":      # the evening's programme, open on green velvet
    grid(lambda x, y: -1 + .22 * np.sin(x * .9 + .6 * np.sin(y * .5)) + .12 * np.sin(y * 1.1 + x * .4), -6, 6, -10.5, 10.5, 260, 420, (lambda m: m)(new("#0A6A48", .9))); pg = paper("#F6E7C4", "#E9D3A0"); [pb(8 + i, 90 + i, 400 - 2 * i, 500, -.6 + .04 * i, -.56 + .04 * i, pg, .02, .005) for i in range(4)]
    grid(lambda x, y: -.35 + .32 * np.exp(-((np.abs(x) - 1.2) / 1.3) ** 2) - .34 * np.exp(-np.abs(x) / .16) + .02 * np.sin(y * .7), -4.9, 4.9, Y(588), Y(92), 420, 300, pg); room(key=(-10, 10, 9), e=3700, col=(1, .86, .66), size=1.6, fill=.28)
elif what == "club":      # four tables at the front of the club, seen from the balcony
    [pb(-20, i * 46 - 20, 456, 45.2, -1.2, -.9 - .006 * (i % 3), wood("#3A2012", "#1C0D06"), .02, .02) for i in range(17)]; cl = paper("#FBF1DA", "#EFDDB6")
    for i, (tx, ty) in enumerate(((106, 222), (310, 222), (106, 462), (310, 462))):
        x, y = X(tx), Y(ty); [disc(x + 2.62 * math.cos(a), y + 2.62 * math.sin(a), .52, -.8, -.45, rough(new("#0A7350", .5, 0, .3), 50, .4, .6, .1)) for a in np.linspace(.4 + i, 2 * math.pi + .4 + i, 6, endpoint=False)]; o = lathe(x, y, [(2.46, -.5), (2.4, -.02), (2.34, .03), (.001, .035)], cl, 200); lathe(x, y + 1.86, [(.3, .03), (.3, .1), (.08, .2), (.08, .5), (.34, .55), (.2, .9)], gold, 60); ball(x, y + 1.86, .95, .15, bulb); light("POINT", (x, y + 1.7, 2.2), (0, 0, 0), 60, (1, .7, .36))
    room(key=(-9, 12, 12), e=1500, col=(1, .82, .6), size=2.4, fill=.2)
elif what == "chalk":     # the board on the pavement
    bricks(("#2A3A38", "#304240", "#24322F")); frame(20, 26, 376, 640, 20, -1.1, .3, wood("#8A4A20", "#5A2A10", True), .03); m = two(rough(new("#14201C", .85), 12, .75, .95, .1), "#2E3D38", .45, .45, .85, (1, .5, 1)); pb(36, 42, 344, 608, -1.1, -.3, m, .02); pb(26, 648, 364, 14, -.2, .7, wood("#8A4A20", "#5A2A10"), .04, .05); [rod((X(a), Y(652), .82), (X(a + l), Y(651), .82), .1, new(c, .9), 16) for a, l, c in ((80, 34, "#F6EFE0"), (300, 26, "#FFC860"))]; day(3400)
elif what == "gallery":   # an oil painting's frame under its lamp
    flat("#4A1068", "#2C083E", .75); [pb(x, -20, 9, 800, -1.42, -1.36, rough(new("#5A1A7E", .4, 0, .3), 40, .3, .5, .1), .04, .03) for x in range(20, 400, 23)]; g = rough(new("#DDA23C", .26, 1), 26, .16, .36, .3, .05); frame(28, 58, 360, 396, 34, -1.4, .3, g, .1); frame(36, 66, 344, 380, 8, .2, .55, g, .06); frame(56, 86, 304, 340, 7, .1, .4, g, .04); pb(60, 90, 296, 332, -1.3, -.1, new("#2A0C38", .5), .01)
    for i in range(22): [ball(X(50 + i * 15), Y(yy), .34, .13, g, (1.5, 1, .8)) for yy in (79, 433)]
    for i in range(24): [ball(X(xx), Y(92 + i * 14.4), .34, .13, g, (1, 1.5, .8)) for xx in (49, 367)]
    for x in (40, 376): [(ball(X(x), Y(yy), .4, .5, g, (1, 1, .6)), [ball(X(x) + .5 * math.cos(a), Y(yy) + .5 * math.sin(a), .4, .22, g, (1, 1, .7)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]) for yy in (70, 442)]
    tube([(X(208), Y(58), .2), (X(208), Y(40), 1.2), (X(208), Y(30), 1.6)], .06, gold); rod((X(150), Y(30), 1.6), (X(266), Y(30), 1.6), .2, gold); pb(108, 466, 200, 50, -1.4, -1.1, rough(new("#D9A441", .24, 1), 70, .16, .34, .05, .02, (.25, 6, 1)), .06, .04); room(key=(-9, 12, 12), e=2500, col=(1, .84, .6), size=2.4, fill=.22); light("AREA", (0, Y(20), 3), (0, Y(200), 0), 260, (1, .82, .5), shape="RECTANGLE", size=3, size_y=.5)
elif what == "invite":    # an invitation out of its envelope, sealed in wax
    flat("#3A0E54", "#22062F", .6); ev = two(rough(new("#8A4AB0", .75), 60, .65, .9, .2, .01), "#7A3AA0", .8); q = pb(12, 380, 392, 270, -1.3, -1.15, ev, .05); poly([(12, 384), (404, 384), (208, 540)], -1.14, -1.08, ev, .02); q = pb(46, 44, 324, 452, -1.1, -1.03, paper("#FBF3E0", "#F0E2C2"), .03, .01); frame(56, 54, 304, 432, 2, -1.04, -1.015, gold, .01); poly([(12, 652), (404, 652), (404, 470), (208, 590), (12, 470)], -1.0, -.92, ev, .02)
    wx = rough(new("#A3101C", .3, 0, .6), 20, .22, .4, .25, .05); x, y = X(208), Y(590); o = lathe(0, 0, [(1.02, 0), (1.05, .14), (.9, .26), (.74, .24), (.7, .16), (.001, .16)], wx, 120); o.location = (x, y, -.92)
    for v in o.data.vertices: a = math.atan2(v.co.y, v.co.x); k = 1 + (.07 * math.sin(a * 3 + 1) + .05 * math.sin(a * 7)) * min(1, v.co.xy.length); v.co.x *= k; v.co.y *= k
    [rod((x + .5 * math.cos(a), y + .5 * math.sin(a), -.74), (x - .5 * math.cos(a), y - .5 * math.sin(a), -.74), .035, wx, 10) for a in (.5, 1.57, 2.64)]; lathe(x, y, [(.58, -.76), (.55, -.7), (.52, -.76)], wx, 100); room(key=(-10, 11, 9), e=3700, col=(1, .88, .7), size=1.8, fill=.28)
elif what == "spot":      # two follow spots on the curtain
    m = new("#5A1480", .85); grid(lambda x, y: .55 * np.sin(x * 2.6 + .5 * np.sin(y * .18) + .3 * np.sin(x * .9)) + .16 * np.sin(x * 6.3 + y * .12), -6, 6, Y(640), 10.5, 700, 220, m); [pb(-20, 640 + i * 24, 456, 23.4, -.6, .9 + i * .5, wood("#7A3E1C", "#4A2210"), .01, .02) for i in range(6)]
    for px, py in ((130, 196), (290, 470)): light("SPOT", (X(px) * .3, Y(py) + 1, 26), (X(px), Y(py), 0), 60000, (1, .9, .7), spot_size=.27, spot_blend=.06, shadow_soft_size=.1)
    bg.inputs[0].default_value = (.6, .4, .9, 1); bg.inputs[1].default_value = .13; light("AREA", (-8, 9, 10), (0, 0, 0), 420, (1, .8, .6), size=4)
elif what == "tiers":     # the orchestra's risers from above, the conductor's box at the foot
    flat("#3A1D0D", "#241006", .4); x, y = X(208), Y(640)
    for i, r in enumerate((13.4, 11.2, 9.0, 6.8, 4.6)): lathe(x, y, [(r, -1.4), (r, .5 - i * .3), (r - .06, .56 - i * .3), (r - 2.2, .56 - i * .3)], wood(("#8A4E26", "#7A4320")[i % 2], "#5A2E14"), 260); lathe(x, y, [(r - .08, .565 - i * .3), (r - .16, .575 - i * .3)], gold, 260)
    lathe(x, y, [(2.35, -.9), (2.35, -.2), (2.28, -.14), (.01, -.14)], new("#6A1A8E", .9), 160); lathe(x, y, [(2.36, -.16), (2.3, -.1), (2.2, -.14)], gold, 160); day(3300)
elif what == "honour":    # a gilded honours board
    flat("#4A1068", "#2C083E", .75); b = wood("#6A3216", "#3A1808"); pb(18, 54, 380, 612, -1.3, -.6, b, .06, .06); pb(8, 40, 400, 24, -1.3, 0, b, .05, .08); pb(14, 62, 388, 7, -1.2, -.1, gold, .03, .03); pb(8, 652, 400, 24, -1.3, 0, b, .05, .08); frame(32, 78, 352, 566, 4, -.7, -.5, gold, .02); [(pb(x, 72, 14, 580, -.8, -.2, b, .06, .06), [pb(x + 3 + j * 3.4, 82, 1.2, 560, -.3, -.16, gold, .01, .005) for j in range(3)]) for x in (18, 384)]; day(3500)
sc.render.filepath = dst; bpy.ops.render.render(write_still=True)
