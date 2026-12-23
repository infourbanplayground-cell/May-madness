"""HEADLINERS, Khaliji night: the instruments that lie on the rug, and its wood and paper (owner, 23 Dec: "add texture oud, and other arabic
related music stuff"). Two steps, because the drawing needs PIL and the light needs Blender:
  python3.13 ops/headliners-instruments.py draw <dir>          the oud's soundboard and the drum's skin, plus wood.webp, paper.webp
  $S/bv/bin/python ops/headliners-instruments.py <oud|riq|ney> <dir> [samples]      -> <dir>/<name>.png, transparent, with its own shadow
1 unit = 100 px. The oud is lit for lying at 50 degrees: turn the picture 50 degrees clockwise."""
import sys, math, numpy as np
what, D = sys.argv[1:3]
OUD = lambda t: 1.68 * (np.sin(np.pi * np.clip(t, 0, 1) ** .80) ** .62) * (1 - .30 * t ** 2.2)          # half-width along the body, 0 tail .. 1 neck
LB = 4.3
if what == "draw":
    from PIL import Image, ImageDraw, ImageFilter
    r = np.random.default_rng(5)
    def grain(h, w, a, b, fine=1., wob=9):
        """wood: long fibres along x"""
        n = lambda s, k: np.asarray(Image.fromarray((r.random((max(2, int(h / s)), max(2, int(w / k)))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
        y = np.arange(h)[:, None] + n(140, 420) * wob * 6; g = .5 + .5 * np.sin(y * .42 * fine + n(50, 300) * 7); g = np.clip(.45 * g + .35 * n(3, 160) + .3 * n(60, 500) - .05, 0, 1)[..., None]; return np.array(a) * (1 - g) + np.array(b) * g
    def rosette(d, cx, cy, R, bone, dark):
        d.ellipse((cx - R * 1.16, cy - R * 1.16, cx + R * 1.16, cy + R * 1.16), fill=(60, 26, 12)); d.ellipse((cx - R * 1.08, cy - R * 1.08, cx + R * 1.08, cy + R * 1.08), fill=bone); d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=dark); w = max(3, int(R * .05))
        for rr, n, k in ((.97, 8, 3), (.97, 8, 2), (.5, 8, 3)):
            p = [(cx + R * rr * math.cos(i * 2 * math.pi / n + math.pi / 8), cy + R * rr * math.sin(i * 2 * math.pi / n + math.pi / 8)) for i in range(n)]
            for i in range(n): d.line((p[i], p[(i + k) % n]), fill=bone, width=w)
        for i in range(24): a = i * math.pi / 12; x, y = cx + R * 1.12 * math.cos(a), cy + R * 1.12 * math.sin(a); d.ellipse((x - w * .7, y - w * .7, x + w * .7, y + w * .7), fill=(240, 226, 190))
    K = 3; w, h = int((LB + .4) * 100 * K), 380 * K; a = grain(h, w, (196, 132, 66), (232, 180, 108), .55, 3); im = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im); X = lambda t: (t * LB + .2) * 100 * K; c0 = h / 2; t = np.linspace(0, 1, 260); hw = OUD(t) * 100 * K
    edge = [(X(q), c0 - v) for q, v in zip(t, hw)] + [(X(q), c0 + v) for q, v in zip(t[::-1], hw[::-1])]
    for wd, col in ((34, (52, 22, 10)), (22, (236, 220, 184)), (12, (52, 22, 10))): d.line(edge + edge[:2], fill=col, width=wd * K // 3 * 2, joint="curve")
    rosette(d, X(.60), c0, 50 * K, (238, 222, 186), (34, 14, 8)); [rosette(d, X(.36), c0 + s * 84 * K, 23 * K, (238, 222, 186), (34, 14, 8)) for s in (-1, 1)]
    g = [(X(.44) + 62 * K * math.cos(q) * (1.25 if math.cos(q) < 0 else 1), c0 + 34 * K * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 60)]; d.polygon(g, fill=(74, 30, 14)); d.line(g + g[:1], fill=(236, 220, 184), width=2 * K)
    im.filter(ImageFilter.GaussianBlur(.8)).save(D + "/oud-top.png")
    n = 900; yy, xx = np.mgrid[:n, :n]; q = np.hypot(xx - n / 2, yy - n / 2) / (n / 2); f = lambda s: np.asarray(Image.fromarray((r.random((n // s, n // s)) * 255).astype("uint8")).resize((n, n), Image.BICUBIC), float) / 255
    s = np.array([232, 212, 172.])[None, None] * (1 - .16 * q[..., None] ** 2) * (.86 + .2 * (f(90) * .6 + f(12) * .4)[..., None]); s -= 26 * np.exp(-((xx - n * .4) ** 2 + (yy - n * .58) ** 2) / (2 * (n * .16) ** 2))[..., None]; sk = Image.fromarray(s.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(sk)
    for R in (.90, .86, .40): d.ellipse((n / 2 * (1 - R), n / 2 * (1 - R), n / 2 * (1 + R), n / 2 * (1 + R)), outline=(150, 40, 26), width=6)
    for i in range(16):
        A = i * math.pi / 8; p = [(n / 2 + n / 2 * rr * math.cos(A + o), n / 2 + n / 2 * rr * math.sin(A + o)) for rr, o in ((.82, 0), (.63, .13), (.44, 0), (.63, -.13))]; d.polygon(p, outline=(150, 40, 26), width=6); x, y = n / 2 + n / 2 * .63 * math.cos(A), n / 2 + n / 2 * .63 * math.sin(A); d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(24, 84, 78))
    sk.filter(ImageFilter.GaussianBlur(.7)).save(D + "/riq-top.png")
    W, H = 1080, 330; w = grain(H, W, (40, 19, 11), (92, 46, 25), .22, 5); im = Image.fromarray(w.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)          # the dock: walnut with a mother-of-pearl strip
    d.rectangle((0, 0, W, 26), fill=(22, 11, 7)); d.rectangle((0, 26, W, 28), fill=(196, 148, 84)); d.rectangle((0, 0, W, 2), fill=(196, 148, 84))
    for i in range(-1, 41):
        x = i * 27 + 13.5; tone = r.integers(-14, 14); pearl = (222 + tone, 224 + tone // 2, 212 - tone // 2); d.polygon([(x, 5), (x + 8, 13.5), (x, 22), (x - 8, 13.5)], fill=pearl); [d.polygon([(x + 13.5, yy_), (x + 17, yy_ + 3.5 * z), (x + 13.5, yy_ + 7 * z), (x + 10, yy_ + 3.5 * z)], fill=(176, 58, 40)) for yy_, z in ((5, 1), (22, -1))]
    im.save(D + "/wood.webp", quality=88, method=6)
    K = 3; W, H = 416 * K, 740 * K; g = np.rot90(grain(W, H, (188, 122, 58), (226, 172, 100), .5, 4)); im = Image.fromarray(g.clip(0, 255).astype("uint8").copy()); d = ImageDraw.Draw(im)          # the soundboard close up, for the knockout post
    rosette(d, 208 * K, 566 * K, 104 * K, (240, 226, 190), (30, 12, 7)); d.ellipse([(208 - 74) * K, (566 - 74) * K, (208 + 74) * K, (566 + 74) * K], fill=(30, 12, 7), outline=(240, 226, 190), width=5)
    for off, wd, col in ((0, 9, (52, 22, 10)), (9, 5, (238, 222, 186)), (14, 3, (52, 22, 10))): d.rectangle([off * K, off * K, W - off * K, H - off * K], outline=col, width=wd * K)
    im.resize((832, 1480), Image.LANCZOS).save(D + "/board.webp", quality=84, method=6)
    W, H = 700, 700; b = np.array([241, 228, 196.]) * np.ones((H, W, 1)); f = lambda s: np.asarray(Image.fromarray((r.random((H // s, W // s)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC), float) / 255 - .5
    yy, xx = np.mgrid[:H, :W]; e = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)); b += (f(140) * 16 + f(20) * 7 + r.normal(0, 3, (H, W)))[..., None] - np.array([10, 20, 38.]) * np.exp(-(e + f(30) * 26) / 26)[..., None]; Image.fromarray(b.clip(0, 255).astype("uint8")).save(D + "/paper.webp", quality=80, method=6); sys.exit()
import bpy; from mathutils import Vector
spp = int(sys.argv[3]) if len(sys.argv) > 3 else 32; src = open(__file__.replace("instruments", "sets3d")).read(); a = src.index("bpy.ops.wm.read_factory"); b = src.index("PART = {"); dst = f"{D}/{what}.png"; exec(src[a:b])       # the same stage, light helpers and boxes
RES = {"oud": (960, 640), "riq": (420, 420), "ney": (100, 760)}[what]; sc.render.resolution_x, sc.render.resolution_y = RES; cam.data.ortho_scale = max(RES) / 100; sc.render.film_transparent = True; bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.is_shadow_catcher = True
def tex(p, x0, x1, y0, y1, rough=.42):
    m = bpy.data.materials.new("t"); m.use_nodes = True; T = m.node_tree; P = T.nodes["Principled BSDF"]; P.inputs["Roughness"].default_value = rough; P.inputs["Coat Weight"].default_value = .3; i = T.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(p); g = T.nodes.new("ShaderNodeNewGeometry"); k = T.nodes.new("ShaderNodeMapping"); k.vector_type = "TEXTURE"; k.inputs["Location"].default_value = (x0, y0, 0); k.inputs["Scale"].default_value = (x1 - x0, y1 - y0, 1)
    T.links.new(g.outputs["Position"], k.inputs[0]); T.links.new(k.outputs[0], i.inputs[0]); T.links.new(i.outputs[0], P.inputs["Base Color"]); return m
def slab(p, z0, z1, m, bev=.03):
    n = len(p); me = bpy.data.meshes.new("s"); me.from_pydata([(x, y, z0) for x, y in p] + [(x, y, z1) for x, y in p], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); o = bpy.data.objects.new("s", me); sc.collection.objects.link(o); me.materials.append(m); d = o.modifiers.new("v", "BEVEL"); d.width = bev; d.segments = 3; d.limit_method = "ANGLE"; return o
def rod(p, q, r, m, v=16): p, q = Vector(p), Vector(q); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(q - p).length, vertices=v, location=(p + q) / 2); o = bpy.context.object; o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
eb, wal, bone, brass = mat("#1E0F0A", .3, 0, .5), mat("#6A3418", .35, 0, .5), mat("#EADCB8", .4), mat("#C8963E", .25, 1)
if what == "oud":
    x0 = -4.55; t = np.linspace(0, 1, 90) ; hw = OUD(t); xs = x0 + t * LB; p = [(x, -v) for x, v in zip(xs, hw)] + [(x, v) for x, v in zip(xs[::-1], hw[::-1])]; p = [q for i, q in enumerate(p) if i == 0 or math.dist(q, p[i - 1]) > .004]
    slab(p, .02, .62, wal, .16); slab([(x * .995 - .012, y * .985) for x, y in p], .6, .66, tex(D + "/oud-top.png", x0 - .2, x0 + LB + .2, -1.9, 1.9), .012)
    n0, n1 = x0 + LB - .5, 3.15; slab([(n0, -.30), (n1, -.19), (n1, .19), (n0, .30)], .3, .74, eb, .03); [slab([(n0 + .5 + i * .72, 0), (n0 + .62 + i * .72, -.08), (n0 + .74 + i * .72, 0), (n0 + .62 + i * .72, .08)], .74, .745, bone, .001) for i in range(4)]
    slab([(n1, -.21), (n1 + .06, -.21), (n1 + .06, .21), (n1, .21)], .3, .80, bone, .01); pb = [(n1 + .06, -.17), (n1 + 1.05, -.42), (n1 + 1.12, -.20), (n1 + .06, .17)]; slab(pb, .2, .6, wal, .04)
    for i in range(5):
        x = n1 + .2 + i * .19; y = -.04 - i * .055
        for s in (-1, 1): rod((x, y, .42), (x + .05 * s, y + s * .56, .42), .028, eb); o = rod((x + .05 * s, y + s * .5, .42), (x + .065 * s, y + s * .70, .42), .062, eb)
    bx = x0 + LB * .17; slab([(bx, -.62), (bx + .16, -.60), (bx + .16, .60), (bx, .62)], .66, .80, eb, .03); st = mat("#E9E2D0", .25, .3)
    for i in range(6):
        for e in ((0,) if i == 5 else (-.022, .022)): rod((bx + .1, -.47 + i * .19 + e, .82), (n1 + .03, (-.47 + i * .19) * .33 + e * .6, .82), .0075, st, 8)
elif what == "riq":
    for k in range(5):                       # jingles in pairs through the frame
        a = k * 2 * math.pi / 5 + .3
        for z in (.2, .34): o = disc(1.63 * math.cos(a), 1.63 * math.sin(a), .27, z, z + .02, brass)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.62, depth=.5, vertices=96, location=(0, 0, .27)); o = bpy.context.object; o.data.materials.append(wal); d = o.modifiers.new("v", "BEVEL"); d.width = .05; d.segments = 3; d.limit_method = "ANGLE"
    for i in range(40): a = i * math.pi / 20; q = box(1.565 * math.cos(a), 1.565 * math.sin(a), .07, .07, .52, .527, bone if i % 2 else mat("#A83A24", .4), .01); q.rotation_euler.z = a + math.pi / 4
    bpy.ops.mesh.primitive_cylinder_add(radius=1.49, depth=.03, vertices=96, location=(0, 0, .53)); bpy.context.object.data.materials.append(tex(D + "/riq-top.png", -1.49, 1.49, -1.49, 1.49, .7))
else:
    reed = mat("#D9AE62", .42, 0, .25); rod((0, -3.6, .2), (0, 3.6, .2), .155, reed, 40)
    for y in (-3.4, -2.35, -1.3, -.25, .8, 1.85, 2.9): rod((0, y - .035, .2), (0, y + .035, .2), .168, mat("#9A6A2C", .5), 40); rod((0, y + .06, .2), (0, y + .1, .2), .162, mat("#5E2A18", .5), 40)
    for y in (-2.75, -2.05, -1.65, -.85, -.55, .2, .5): disc(0, y, .062, .33, .358, mat("#140904", .8))
    rod((0, 3.5, .2), (0, 3.68, .2), .19, eb, 40); rod((0, -3.66, .2), (0, -3.5, .2), .175, brass, 40)
bg.inputs[0].default_value = (.75, .85, 1, 1); bg.inputs[1].default_value = .55; A = math.radians(50 if what == "oud" else 0); light("SUN", (-6 * math.cos(A) - 7 * math.sin(A), -6 * math.sin(A) + 7 * math.cos(A), 8), (0, 0, 0), 4.2, (1, .84, .62), angle=.03)
bpy.ops.render.render(write_still=True)
