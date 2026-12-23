"""Night 3, three ways (owner, 23 Dec: "juke box is best one, hip hop could be better, maybe it's the theme"): one object everybody knows, warm, made to carry names.
  $S/bv/bin/python ops/mock-headliners-night3.py <boombox|marquee|tiles> <dir> [samples] [scale%]     then ops/mock-headliners-night3.mjs prints the names"""
import sys
src0 = open(__file__.replace("mock-headliners-night3", "headliners-post-sets")).read(); __file__ = __file__.replace("mock-headliners-night3", "headliners-post-sets")
exec(src0[:src0.index('if what == "strip":')]); rg = np.random.default_rng(5)
WINS = (3, 2, 1, 0)
def ring(x, y, R, r, z, m, sq=1): bpy.ops.mesh.primitive_torus_add(location=(x, y, z), major_radius=R, minor_radius=r, major_segments=160, minor_segments=20); q = bpy.context.object; q.scale.z = sq; q.data.materials.append(m); bpy.ops.object.shade_smooth(); return q
def ball(x, y, z, r, m, s=(1, 1, 1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=48, ring_count=24); q = bpy.context.object; q.scale = s; q.data.materials.append(m); bpy.ops.object.shade_smooth(); return q
def lathe(cx, cy, prof, m, n=180):
    v = [(cx + r * math.cos(a), cy + r * math.sin(a), z) for r, z in prof for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new("l"); me.from_pydata(v, [], [q[::-1] for q in f]); me.polygons.foreach_set("use_smooth", [True] * len(f)); o = bpy.data.objects.new("l", me); sc.collection.objects.link(o); me.materials.append(m); return o
if what == "boombox":
    pb(-20, -20, 456, 780, -1.6, -1.4, two(rough(new("#E8A21C", .85), 14, .7, .95, .5, .05), "#C97F12", .5, .35, .75), .1)
    red = rough(new("#C3121C", .28, 0, .9), 40, .18, .34, .04); blk = rough(new("#141315", .5), 90, .38, .62, .2); gl = new("#0C0B0D", .12, 0, 1)
    tube([(X(52), Y(86), .1), (X(52), Y(34), .1), (X(64), Y(22), .1), (X(352), Y(22), .1), (X(364), Y(34), .1), (X(364), Y(86), .1)], .17, chrome, False); rod((X(92), Y(22), .1), (X(324), Y(22), .1), .26, blk); [rod((X(x), Y(22), .1), (X(x + 5), Y(22), .1), .3, chrome) for x in (87, 324)]
    pb(8, 58, 400, 674, -1.3, 0, chrome, .62, .12); pb(12, 62, 392, 666, -.4, .16, red, .56, .12)
    pb(24, 76, 368, 66, .1, .28, chrome, .3, .06); m = new("#FF7A00", .3, 0, .8, .5); pb(30, 82, 356, 54, .2, .31, m, .2, .02)
    for gx in (24, 212):
        for gy in (152, 330):
            pb(gx, gy, 180, 170, .1, .26, chrome, .26, .05); pb(gx + 4.5, gy + 4.5, 171, 161, .2, .285, gl, .2, .02)
            for i, w_ in enumerate(WINS):
                for k in range(3): on = k < w_; c = ("#08B81E", "#FF9A00", "#FF0E04")[k]; pb(gx + 130 + k * 13, gy + 47 + i * 30, 10, 14, .27, .33, new(c if on else "#2A2628", .3, 0, .6, .75 if on else 0), .04, .02)
    cone = rough(new("#1B1A1C", .7), 60, .5, .8, .3); rub = new("#0B0B0C", .55, 0, .2)
    for sx in (102, 314):
        x, y = X(sx), Y(590); lathe(x, y, [(2.14, .1), (2.14, .5)] + [(1.98 + .16 * math.cos(u), .5 + .16 * math.sin(u)) for u in np.linspace(0, math.pi, 12)] + [(1.8, .3)], chrome); lathe(x, y, [(1.62 + .2 * math.cos(u), .5 + .17 * math.sin(u)) for u in np.linspace(-.6, math.pi + .3, 24)], rub); lathe(x, y, [(r, .17 + .36 * (r / 1.45) ** 1.5 + .016 * math.sin(r * 30)) for r in np.linspace(1.46, .1, 60)], cone); ball(x, y, .16, .56, chrome, (1, 1, .55))
        [disc(x + 1.97 * math.cos(a), y + 1.97 * math.sin(a), .06, .6, .7, steel, None, 6) for a in np.linspace(.4, 2 * math.pi + .4, 8, endpoint=False)]
    for ky, r in ((536, .36), (582, .36), (628, .36)): disc(X(208), Y(ky), r + .07, .1, .2, blk); lathe(X(208), Y(ky), [(r, .15), (r, .5)] + [(r * math.cos(u), .5 + .16 * math.sin(u)) for u in np.linspace(0, math.pi / 2 - .02, 14)], chrome); q = box(X(208), Y(ky) + r * .6, .06, r * .5, .55, .67, red, .01); 
    for i in range(5): pb(141 + i * 27, 686, 25, 26, .12, .4, blk if i != 2 else red, .06, .06)
    tube([(X(330), Y(66), -.2), (X(420), Y(-30), .1)], .05, chrome, False)
    room(key=(-9, 12, 12), e=4300, size=2.4, fill=.3); light("AREA", (0, 21, 16), (0, 0, 0), 900, (1, 1, 1), shape="RECTANGLE", size=14, size_y=1.4)
elif what == "marquee":
    pb(-20, -20, 456, 780, -1.4, -1.2, rough(new("#120A12", .9), 14, .7, .95, .5, .05), .1)
    for r in range(28):
        for c in range(-1, 9): pb(c * 54 + (r % 2) * 27, r * 27, 51.5, 24.5, -1.3, -1.08 - rg.uniform(0, .05), two(rough(new(("#3A1420", "#451824", "#321019")[rg.integers(3)], .85), 40, .7, .95, .6, .04), "#1D0A12", 1.6, .4, .8), .03, .03)
    ruby = rough(new("#8E0E1E", .25, 0, 1), 40, .16, .32, .04); gold = rough(new("#E0A544", .2, 1), 30, .14, .3, .03); lit = new("#FFE2AE", .45, 0, .3, 1.25); bulb = new("#FFB040", .3, 0, 0, 7); sock = rough(new("#C98A30", .3, 1), 40, .2, .4, .04)
    def poly(pts, z0, z1, m, bev=.06):
        n = len(pts); p = [(X(a), Y(b)) for a, b in pts][::-1]; me = bpy.data.meshes.new("p"); me.from_pydata([(a, b, z0) for a, b in p] + [(a, b, z1) for a, b in p], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); me.materials.append(m); d = o.modifiers.new("v", "BEVEL"); d.width = bev; d.segments = 3; d.limit_method = "ANGLE"; return o
    def crown(k):      # a stepped picture-palace top with a round middle
        a = [(12 + k, 700 - k), (12 + k, 148 + k), (56 + k * .4, 148 + k), (56 + k, 104 + k)]; R = 170 - k; mid = [(208 - R * math.cos(t), 170 - (R * .92) * math.sin(t)) for t in np.linspace(.42, math.pi - .42, 60)]; return a + mid + [(416 - x, y) for x, y in a[::-1]]
    poly(crown(0), -1, -.1, gold, .1); poly(crown(5), -.4, .02, ruby, .08); poly(crown(27), -.2, .1, gold, .05); poly(crown(30), -.1, .14, rough(new("#4C0714", .3, 0, .8), 40, .2, .36, .04), .03)
    P_ = np.array(crown(16) + [crown(16)[0]]); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]; n = int(L_[-1] / 19.6)
    for s in np.linspace(0, L_[-1], n, endpoint=False): bx, by = np.interp(s, L_, P_[:, 0]), np.interp(s, L_, P_[:, 1]); disc(X(bx), Y(by), .17, 0, .1, sock); ball(X(bx), Y(by), .2, .125, bulb)
    for gx in (46, 212):
        for gy in (176, 428):
            pb(gx, gy, 158, 242, .08, .3, gold, .14, .05); pb(gx + 4.5, gy + 4.5, 149, 233, .2, .31, lit, .08, .01); pb(gx + 4.5, gy + 4.5, 149, 38, .28, .345, ruby, .06, .02)
            [tube([(X(gx + 5), Y(gy + y), .335), (X(gx + 153), Y(gy + y), .335)], .028, steel, False) for y in (91, 139, 187)]
    room(key=(-9, 12, 12), e=1500, col=(1, .8, .6), size=2.4, fill=.16, sky=(.5, .5, .75))
elif what == "tiles":
    T = 41.6; t = bpy.data.images.load(D + "/tilepaint.png"); gm = new("#FFFFFF", .1, 0, 1); N, L, P = shader(gm); i = N.new("ShaderNodeTexImage"); i.image = t; g = N.new("ShaderNodeNewGeometry"); k = N.new("ShaderNodeMapping"); k.vector_type = "TEXTURE"; k.inputs["Location"].default_value = (X(0), Y(748.8), 0); k.inputs["Scale"].default_value = (416 / 40, 748.8 / 40, 1); L.new(g.outputs["Position"], k.inputs[0]); L.new(k.outputs[0], i.inputs[0]); L.new(i.outputs[0], P.inputs["Base Color"])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 3; L.new(g.outputs["Position"], n.inputs["Vector"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .35; b.inputs["Distance"].default_value = .1; L.new(n.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], P.inputs["Normal"]); L.new(b.outputs[0], P.inputs["Coat Normal"])
    pb(-20, -20, 456, 800, -.4, -.06, rough(new("#B9AB95", .95), 60, .8, .98, .7, .04), .1)
    for r in range(18):
        for c in range(10): q = pb(c * T + .9, r * T + .9, T - 1.8, T - 1.8, -.2, 0, gm, .05, .05); q.rotation_euler = (rg.normal(0, .008), rg.normal(0, .008), rg.normal(0, .004)); q.location.z = rg.uniform(-.015, .015)
    lem = rough(new("#F7CC00", .42, 0, .2), 70, .3, .5, .55, .03); P = shader(lem)[2]; leaf = two(rough(new("#1F5A1C", .4, 0, .3), 30, .3, .5, .3), "#3F7F22", 1.5); wood = new("#5A3A1E", .8)
    def lemon(px, py, a, s=1.):
        pr = [(max(.001, .62 * math.sin(u) ** .82 + (.02 if 0 < u < math.pi else 0)), -.86 * math.cos(u) - (.12 * max(0, math.cos(u)) ** 14) + .16 * max(0, -math.cos(u)) ** 10) for u in np.linspace(0, math.pi, 50)]; o = lathe(0, 0, pr[::-1], lem, 64); o.scale = (s, s, s); o.rotation_euler = (math.pi / 2, 0, a); o.location = (X(px), Y(py), .62 * s)
    def lf(px, py, a, s=1.):
        u, v = np.meshgrid(np.linspace(0, 1, 40), np.linspace(-1, 1, 21)); w_ = .36 * np.sin(np.pi * u ** .8) ** .9; x = u * 1.7 * s; y = v * w_ * s; z = .28 + .32 * np.sin(u * 2.6) * s + .16 * np.abs(v) * w_ * 2 - .02 * np.cos(u * 40 - np.abs(v) * 6); xx, yy = x * math.cos(a) - y * math.sin(a) + X(px), x * math.sin(a) + y * math.cos(a) + Y(py); me = bpy.data.meshes.new("f"); ii = np.arange(840).reshape(21, 40); me.from_pydata(np.stack([xx, yy, z], -1).reshape(-1, 3).tolist(), [], np.stack([ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]], -1).reshape(-1, 4).tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new("f", me); sc.collection.objects.link(o); me.materials.append(leaf); o.modifiers.new("s", "SOLIDIFY").thickness = .02
    [lf(*q) for q in ((352, 40, -2.4, 1.1), (380, 70, -1.8, 1), (346, 26, 2.9, 1), (396, 30, -2.0, 1.2), (30, 722, .7, 1.1), (46, 736, .1, 1))]; lemon(388, 42, .5, 1.15); lemon(350, 12, -.9, 1.05); lemon(18, 716, 2.4, 1.05)
    # the sun comes through a palm: the leaf is out of frame, only its shadow is in the picture
    bg.inputs[0].default_value = (.62, .78, 1, 1); bg.inputs[1].default_value = .55; s = light("SUN", (-9, 10, 12), (0, 0, 0), 5.2, (1, .87, .66)); s.data.angle = .02; light("AREA", (6, 14, 9), (0, 3, 0), 260, (1, 1, 1), shape="RECTANGLE", size=14, size_y=1.2)
    pm = new("#103010", .9)
    for ox, oy, a0 in ((-13, 9, -.35), (-6, 17, -1.2)):
        for j in range(17):
            u = j / 16; px, py = ox + 9 * u * math.cos(a0), oy + 9 * u * math.sin(a0) - 1.2 * u * u
            for sd in (-1, 1): a = a0 + sd * (1.15 - .5 * u); q = box(px + 1.5 * math.cos(a), py + 1.5 * math.sin(a), 3.2 * (1 - .45 * u), .17, 9, 9.02, pm, .08, None, .004); q.rotation_euler.z = a; q.visible_camera = False; q.visible_glossy = False
sc.render.filepath = dst; bpy.ops.render.render(write_still=True)
