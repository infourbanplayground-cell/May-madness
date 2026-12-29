"""EP.09, LIGHTS ON: mock frames from the owner's REAL photos of the club (day turned to night). python3 ops/heist-lightson-mock.py <work> <out dir>
<work>: c.ttf, w.ttf; <out>/cup.png = the trophy (made here with Blender when missing)"""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK, OUT = sys.argv[1:3]; f32 = np.float32; REF = R + "brand/club-3d/ref/"; HZ, F, CAM, CX = 825., 975., 1.5, 437.
G = lambda a, s: cv2.GaussianBlur(a.astype(f32), (0, 0), s); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(np.clip(v, 0, 1)); yy, xx = np.mgrid[0:1600, 0:900].astype(f32); C3 = lambda *c: f32(c)
def poly(p, s=0): m = np.zeros((1600, 900), f32); cv2.fillPoly(m, [np.int32(p)], 1, cv2.LINE_AA); return G(m, s) if s else m
def load(n): a = np.asarray(Image.open(REF + n).convert("RGB")).astype(f32); return a, (a / 255) ** 2.2
def skyof(a, y1): s = ((a[..., 2] - a[..., 0] > 45) & (a[..., 2] > 120) & (yy < y1)).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(s); k = np.zeros(n, bool); k[1:] = st[1:, 4] > 60; return np.clip(G(k[l].astype(f32), .9) * 1.25 - .06, 0, 1)[..., None]
def night(y1):
    g = np.clip(yy / y1, 0, 1)[..., None]; s = C3(.0012, .0020, .0085) * (1 - g) + C3(.016, .010, .034) * g + C3(.085, .022, .030) * g ** 7; r = np.random.default_rng(4); st = np.zeros((1600, 900), f32)
    for x, y, v in zip(r.integers(0, 900, 70), r.integers(0, 620, 70), r.random(70) ** 3): st[y, x] = v * .8
    return s + G(st, .7)[..., None]
LO = {}
def flat(L, s=40, k=.75):
    n = (float(L[700, 100, 0] + L[900, 450, 2]), s)
    if n not in LO: LO[n] = np.exp(cv2.bilateralFilter(np.log(np.clip(L @ C3(.21, .72, .07), .004, 9)).astype(f32), 41, .45, s))      # a wide one takes a minute
    lo = LO[n]; return L * (np.median(lo) / np.clip(lo, .01, 9))[..., None] ** k
def lamp(o, x, y, k=1., w=26):
    d = np.hypot((xx - x) / 1.25, yy - y); core = np.exp(-(d / 9) ** 2) * 6 + np.exp(-d / 20) * .55 + np.exp(-d / 80) * .045 + np.exp(-d / 210) * .0035
    for t in (.35, 1.75, 2.75): u = np.abs(-(xx - x) * np.sin(t) + (yy - y) * np.cos(t)); core += np.exp(-u / 1.3) * np.exp(-d / 30) * .45
    return o + (core * k)[..., None] * C3(.88, .95, 1.)
def fin(o, n, seed=1):
    b = np.clip(o - .55, 0, 3); o = o + sum(G(b, s) * k for s, k in ((4, .16), (16, .10), (50, .055))); o = np.clip(o - .0012, 0, 9); o = 1 - np.exp(-o * 1.75); v = 1 - .55 * (((xx - 450) / 900) ** 2 + ((yy - 820) / 1600) ** 2); o = np.clip(o * v[..., None], 0, 1) ** (1 / 2.2); o = cv2.resize(o, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); o = o + (o - G(o, 1.2)) * .3 + np.random.default_rng(seed).normal(0, .011, (1920, 1080, 1)); Image.fromarray((np.clip(o, 0, 1) * 255).astype("uint8")).save(f"{OUT}/{n}.png")
def ground(draw, px=170):
    """what is drawn on the floor (metres: x -2.6..2.6, distance 2..8.4) seen by the phone"""
    w, h = int(5.2 * px), int(6.4 * px); im = Image.new("L", (w, h)); draw(ImageDraw.Draw(im), px); q = lambda x, d: (CX + F * x / d, HZ + F * CAM / d); M = cv2.getPerspectiveTransform(f32([(0, 0), (w, 0), (w, h), (0, h)]), f32([q(-2.6, 8.4), q(2.6, 8.4), q(2.6, 2), q(-2.6, 2)])); return cv2.warpPerspective(np.asarray(im).astype(f32) / 255, M, (900, 1600), flags=cv2.INTER_AREA)
def word(g, s, px, x0, x1, d0, d1, f="c"):
    """a word filling x0..x1 across and d1 (near) .. d0 (far) deep"""
    q = ImageFont.truetype(f"{WK}/{f}.ttf", 400); b = q.getbbox(s); t = Image.new("L", (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(t).text((-b[0], -b[1]), s, 255, q); t = t.resize((int((x1 - x0) * px), int((d0 - d1) * px)), 1); g._image.paste(t, (int((x0 + 2.6) * px), int((8.4 - d0) * px)))
def court(lit, floor=None, cup=None, name="x", spot=0.):
    a, L = load("p6783.jpg"); sky = skyof(a, 760); b = ((a[..., 2] - a[..., 0] > 40) & (yy > 893)).astype(f32); near = ss((yy - 996) / 6); lum = L @ C3(.21, .72, .07); line = ((a.min(2) > 118) & (yy > 996)).astype(f32); line = G(cv2.morphologyEx(line, cv2.MORPH_CLOSE, np.ones((9, 9))), .8) * near
    # the white lines in the sun's shadow: draw them where the court has them
    q = lambda x, d: (CX + F * x / d, HZ + F * CAM / d); ln = np.maximum(poly([q(-.026, 8.2), q(.026, 8.2), q(.026, 2.0), q(-.026, 2.0)], .6) * (yy < 1558) * near, poly([(0, 1498), (900, 1503), (900, 1519), (0, 1514)], .7)); line = np.maximum(line * (ln > .02), ln * .92)
    tex = np.clip(lum / G(lum, 2.2), .72, 1.35)[..., None]; blue = C3(.010, .098, .42) * tex; bl = flat(L, 30, .9); base = np.where(yy[..., None] > 893, bl, flat(L, 40, .66)); base = base * (1 - near[..., None]) + (blue * (1 - line[..., None]) + C3(.62, .68, .70) * tex * line[..., None]) * near[..., None]
    base = base * np.where(yy < 890, .42 + .4 * ss((yy - 730) / 60), 1)[..., None]; o = base * C3(.008, .012, .030)
    if lit:
        d = F * CAM / np.clip(yy - HZ, 40, 9e9); X = (xx - CX) * d / F; fl = sum(9 / ((X - x) ** 2 + (d - z) ** 2 + 13) for x, z in ((-4.6, 9.5), (4.6, 9.5), (-4.6, 1), (4.6, 1))) * lit; wall = (np.exp(-((yy - 850) / 130) ** 2) * .95 + .10) * lit; k = ss((yy - 880) / 30); o = o + base * (fl * k * .92 + wall * (1 - k) * .62)[..., None] * C3(.92, 1, 1.05)
    if spot: d = F * CAM / np.clip(yy - HZ, 40, 9e9); X = (xx - CX) * d / F; o = o + base * (np.exp(-((X / 1.0) ** 2 + ((d - 3.0) / .95) ** 2) ** 1.6) * spot * near)[..., None] * C3(1, .80, .48) + (np.exp(-((xx - CX) / (60 + .22 * np.clip(yy, 0, 1400))) ** 4) * ss(yy / 500) * ss((1330 - yy) / 260) * .0012 * spot)[..., None] * C3(1, .8, .5)
    if floor is not None: m = G(floor, .8) * near * (1 - .25 * line); o = o + (m[..., None] * tex * C3(1, .62, .16) * 1.15) + G(m, 14)[..., None] * C3(1, .5, .1) * .10
    o = o * (1 - sky) + night(760) * sky; tree = 1 - sky[..., 0]
    if lit:
        for x, y in ((62, 487), (815, 482)): o = lamp(o, x, y, lit)
    if cup is not None: c = cup; al = c[..., 3:]; by = int(np.where(al[..., 0] > .5)[0].max()); o = o * (1 - .72 * np.exp(-(((xx - CX) / 58) ** 2 + ((yy - by + 6) / 15) ** 2)))[..., None]; o = o * (1 - al) + (c[..., :3] ** 2.2) * al * 1.7
    fin(o, name)
def front(lit, name):
    """the first court from the seats, with the club's own banner"""
    a, L = load("v6766.jpg"); sky = skyof(a, 740); gap = skyof(a, 925) * (yy > 840)[..., None]; fl = flat(L, 40, .62) * np.where(yy < 1020, .50, 1)[..., None] * (1 - .97 * gap); o = fl * C3(.010, .014, .034)
    if lit:
        c = poly([(0, 1112), (205, 1020), (735, 1020), (900, 1100), (900, 1140), (0, 1140)], 6); w = poly([(0, 850), (900, 850), (900, 1130), (0, 1130)], 16); sp = np.exp(-np.clip(yy - 1140, 0, 9e9) / 150) * (yy > 1120) * np.exp(-((xx - 450) / 520) ** 2); bn = poly([(0, 742), (900, 738), (900, 836), (0, 840)], 1.5)
        o = o + fl * ((c * 1.0 + w * .42 + sp * .34) * lit)[..., None] * C3(.92, 1, 1.05) + L * (bn * .30 * lit)[..., None] * C3(1, .94, .9) + (poly([(0, 850), (900, 850), (900, 1100), (0, 1100)], 60) * .012 * lit)[..., None] * C3(.8, .9, 1)
    o = o * (1 - sky) + night(740) * sky
    if lit:
        for x, y in ((40, 648), (836, 642)): o = lamp(o, x, y, lit)
    fin(o, name)
def cupmake():
    import bpy, math
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; P = [(0, 0), (.115, 0), (.115, .03), (.098, .04), (.098, .085), (.07, .095), (.032, .12), (.022, .17), (.024, .21), (.045, .235), (.09, .27), (.128, .33), (.145, .41), (.148, .50), (.158, .515), (.150, .52), (.138, .50), (.12, .36), (.0, .27)]; n = 128; V = [(r * math.cos(6.28318 * i / n), r * math.sin(6.28318 * i / n), z) for r, z in P for i in range(n)]; Fc = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)]; me = bpy.data.meshes.new("c"); me.from_pydata(V, [], Fc); o = bpy.data.objects.new("c", me); S.collection.objects.link(o); m = bpy.data.materials.new("g"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = 1; b.inputs["Base Color"].default_value = (1, .60, .16, 1); b.inputs["Roughness"].default_value = .13; me.materials.append(m)
    for q in me.polygons: q.use_smooth = True
    bv = o.modifiers.new("s", "SUBSURF"); bv.render_levels = 1
    for s in (-1, 1):
        cu = bpy.data.curves.new("h", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0095; sp = cu.splines.new("NURBS"); H = [(.135, .47), (.20, .50), (.245, .44), (.21, .36), (.15, .31), (.10, .29)]; sp.points.add(len(H) - 1); [setattr(sp.points[i], "co", (s * x, 0, z, 1)) for i, (x, z) in enumerate(H)]; sp.use_endpoint_u = True; k = bpy.data.objects.new("h", cu); S.collection.objects.link(k); cu.materials.append(m)
    def li(p, sz, w, c): l = bpy.data.lights.new("l", "AREA"); l.energy = w; l.size = sz; l.color = c; k = bpy.data.objects.new("l", l); S.collection.objects.link(k); k.location = p; k.rotation_euler = (Vector((0, 0, .3)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    li((0, -1.6, 2.2), .9, 70, (1, .82, .55)); li((-1.1, -1.4, .5), .5, 14, (1, .7, .4)); li((0, .3, 3), .5, 60, (1, .8, .5)); li((-2, -.6, 1.2), .4, 22, (.7, .85, 1)); li((2, .8, 1.4), .4, 26, (1, .8, .6)); li((.6, -2, .9), .8, 9, (1, .75, .5)); wd = bpy.data.worlds.new("w"); S.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (.03, .08, .3, 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .22
    ca = bpy.data.cameras.new("c"); k = bpy.data.objects.new("c", ca); S.collection.objects.link(k); d = 2.95; k.location = (0, -d, CAM); k.rotation_euler = (Vector((0, 0, .28)) - k.location).to_track_quat("-Z", "Y").to_euler(); ca.sensor_width = 36; ca.lens = 85; S.camera = k; S.render.engine = "CYCLES"; S.cycles.samples = 64; S.cycles.use_denoising = True; S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = 700; S.render.image_settings.file_format = "PNG"; S.render.filepath = f"{OUT}/cup.png"; bpy.ops.render.render(write_still=True)
if __name__ == "__main__":
    if not os.path.exists(f"{OUT}/cup.png"): cupmake()
    c = cv2.imread(f"{OUT}/cup.png", -1).astype(f32) / 255; c = c[..., [2, 1, 0, 3]]; ys, xs = np.where(c[..., 3] > .5); c = c[ys.min() - 2:ys.max() + 3, xs.min() - 2:xs.max() + 3]; d = 2.95; h = int(F * .86 / d); w = int(h * c.shape[1] / c.shape[0]); c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA); L = np.zeros((1600, 900, 4), f32); y = int(HZ + F * CAM / d + 8); x = int(CX - w / 2); L[y - h:y, x:x + w] = c
    def fl(g, px): word(g, "189", px, -1.62, -.22, 6.1, 4.55); word(g, "AAMIR", px, -1.62, -.22, 4.3, 3.35); word(g, "187", px, .22, 1.62, 6.1, 4.55); word(g, "HASSAN", px, .22, 1.62, 4.3, 3.35)
    for k in sys.argv[3:] or "1234": {"1": lambda: front(0, "on-1"), "2": lambda: front(1, "on-2"), "3": lambda: court(.85, ground(fl), name="on-3"), "4": lambda: court(0, None, L, "on-4", spot=1.7)}[k]()
