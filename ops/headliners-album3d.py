#!/usr/bin/env python3
"""HEADLINERS: a night's album cover, photographed on the walnut table in daylight. A decorative picture.
  python3.13 ops/headliners-album3d.py cover <out.png>                       night 1's cover with blank cut-outs where the champions go (NAMES THE GENRE by its look: not before Sun 3 Jan, noon)
  PH=<wood_*.jpg + room.hdr> COVER=<square picture> [W=1080 H=1350 SPP=64] python3.13 ops/headliners-album3d.py photo <out.png>
  python3.13 ops/headliners-album3d.py words <photo.png> <out.png> "Big line" "small line" ...
The champions' real cover goes through the same `photo`."""
import math, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; E = os.environ.get; KIND, OUT = sys.argv[1], sys.argv[2]; f32 = np.float32
def face(rel):
    from fontTools.ttLib import TTFont
    import tempfile; p = os.path.join(tempfile.gettempdir(), "al-" + os.path.basename(rel)[:-6] + ".ttf"); f = TTFont(R + rel); f.flavor = None; f.save(p); return p
def cover():
    n = 1600; r = np.random.default_rng(8); yy, xx = np.mgrid[0:n, 0:n].astype(f32); CR, RED, INK = f32((233, 226, 210)), f32((214, 34, 26)), f32((14, 13, 14))
    noise = lambda a, b, s: cv2.GaussianBlur(cv2.resize(r.random((a, b)).astype(f32), (n, n), interpolation=cv2.INTER_CUBIC), (0, 0), s)
    im = np.ones((n, n, 3), f32) * CR; dry = noise(700, 60, 1)                                                                  # red paint, rolled on in three dry strokes
    for y0, h, x0, x1 in ((330, 210, -80, 1700), (610, 250, -80, 1700), (930, 260, -80, 1700)):
        e = lambda q: cv2.GaussianBlur(np.interp(np.arange(n), np.linspace(0, n, 14), r.normal(0, 14, 14))[None] + np.interp(np.arange(n), np.linspace(0, n, 420), r.normal(0, 7, 420))[None] + np.interp(np.arange(n), np.linspace(0, n, 90), r.normal(0, 6, 90))[None], (0, 0), 1.6); d = np.minimum(yy - y0 - e(0), y0 + h + e(1) - yy); k = np.clip(d / 4 + .5, 0, 1) * np.clip((dry - .27 + d / 260) * 9, 0, 1); im = im * (1 - k[..., None]) + RED * k[..., None]
    def cut(pid, x, foot, ht):
        a = np.asarray(Image.open(f"{R}brand/headliners/prints/{pid}.webp").convert("RGBA"))[..., 3]; m = cv2.morphologyEx((a > 60).astype(np.uint8) * 255, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); q = np.zeros_like(m); cv2.drawContours(q, [c], -1, 255, -1); ys, xs = np.where(q); q = q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; z = ht / q.shape[0]; q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 3), None, fx=z, fy=z); o = np.zeros((n, n), f32); w, h = q.shape[1], q.shape[0]; X = int(x - w / 2); a0, a1, b0, b1 = max(0, X), min(n, X + w), foot - h, min(n, foot); o[b0:b1, a0:a1] = q[:b1 - b0, a0 - X:a1 - X]; return np.clip((o / 255 - .5) * 4 + .5, 0, 1)
    F = ImageFont.truetype(face("brand/headliners/looks/n1/ProtestRevolution.woff2"), 10)
    def lay(s, px, x, y, rot=0): g = Image.new("L", (n, n)); ImageDraw.Draw(g).text((x, y), s, font=F.font_variant(size=px), fill=255, anchor="mm"); return np.asarray(g.rotate(rot, center=(x, y), resample=3), f32) / 255
    for pid, x, foot, ht, hx, hy in (("p_mvpa1bm9_klp6c", 1130, 1760, 1330, 1130, 680), ("p_mptqpbkf_p7qv5", 520, 1800, 1480, 520, 590)):
        m = cut(pid, x, foot, ht); hl = np.clip(cv2.dilate(m, np.ones((19, 19))), 0, 1)[..., None]; im = im * (1 - hl) + CR * hl; dot = np.clip(((np.cos((xx * .85 + yy * .53) * math.pi / 11) * np.cos((-xx * .53 + yy * .85) * math.pi / 11) + 1) / 2 - (1.12 - .55 * np.clip((yy - 700) / 900, 0, 1))) * 5 + .5, 0, 1); body = INK * (1 - dot[..., None]) + CR * dot[..., None]; im = im * (1 - m[..., None]) + body * m[..., None]
        ys = np.where(m.max(1) > .5)[0][0]; row = m[ys + 180]; cx = np.where(row > .5)[0].mean(); q = lay("?", 330, cx, ys + 215, 6)[..., None]; im = im * (1 - q) + CR * q
    t = lay("No Let", 560, 800, 1300, 5)[..., None]; hl = cv2.GaussianBlur(cv2.dilate(t[..., 0], np.ones((25, 25))), (0, 0), 2)[..., None]; im = im * (1 - hl) + CR * hl; im = im * (1 - t) + RED * t
    lab = Image.new("RGB", (520, 110), tuple(int(v) for v in INK)); ImageDraw.Draw(lab).text((260, 55), "Your names", font=ImageFont.truetype(face("brand/headliners/looks/n1/PermanentMarker.woff2"), 74), fill=tuple(int(v) for v in CR), anchor="mm"); g = Image.fromarray(im.clip(0, 255).astype(np.uint8)); L = lab.convert("RGBA").rotate(3, expand=True, resample=3); g.paste(L, (90, 80), L)
    x = np.asarray(g, f32); fib = noise(530, 530, 1) - .5; bl = noise(14, 14, 1) - .5; ed = np.minimum(np.minimum(xx, n - xx), np.minimum(yy, n - yy)) / n; rr = np.hypot(xx - n / 2, yy - n / 2) / n; k = (np.clip((.0016 + .002 * fib - ed) / .0012, 0, 1) * .7 + .10 * np.exp(-((rr - .462) / .006) ** 2) * np.clip(noise(9, 9, 1) * 2 - .5, 0, 1))[..., None]; x = x * (1 + .09 * fib + .05 * bl)[..., None]; Image.fromarray((x * (1 - k) + f32((240, 232, 214)) * k).clip(0, 255).astype(np.uint8)).save(OUT)
def photo():
    import bpy
    from mathutils import Vector
    W, H = int(E("W", 1080)), int(E("H", 1350)); PH, CV = E("PH"), os.path.abspath(E("COVER")); bpy.ops.wm.read_factory_settings(use_empty=True); D = bpy.data; S = bpy.context.scene; link = lambda o: (S.collection.objects.link(o), o)[1]; S0 = 5.7
    def mat(n, col, rough=.5, pic=None, **k):
        m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
        for a, v in k.items(): p.inputs[a.replace("_", " ")].default_value = v
        if pic: i = nt.nodes.new("ShaderNodeTexImage"); i.image = D.images.load(pic); i.interpolation = "Cubic"; nt.links.new(i.outputs[0], p.inputs["Base Color"])
        return m, nt, p
    def grid(n, w, h, m, loc, rot, z=lambda x, y: 0, th=0):
        G = 30; v = [((i / G - .5) * w, (j / G - .5) * h, z(2 * i / G - 1, 2 * j / G - 1)) for j in range(G + 1) for i in range(G + 1)]; me = D.meshes.new(n); me.from_pydata(v, [], [(j * (G + 1) + i, j * (G + 1) + i + 1, (j + 1) * (G + 1) + i + 1, (j + 1) * (G + 1) + i) for j in range(G) for i in range(G)]); u = me.uv_layers.new(name="UV").data
        for q in me.polygons:
            for li in q.loop_indices: a = me.loops[li].vertex_index; u[li].uv = (a % (G + 1) / G, a // (G + 1) / G)
        for q in m: me.materials.append(q)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update(); o = link(D.objects.new(n, me)); o.location = loc; o.rotation_euler = (0, 0, rot)
        if th: s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = th; s.offset = -1; s.material_offset_rim = 1; s.material_offset = 1
        return o
    wood, nt, p = mat("wood", (.2, .1, .05), pic=PH + "/wood_diff.jpg")
    for f, k in (("wood_rough", "Roughness"), ("wood_nor_gl", "Normal")):
        i = nt.nodes.new("ShaderNodeTexImage"); i.image = D.images.load(f"{PH}/{f}.jpg"); i.image.colorspace_settings.name = "Non-Color"; o = i.outputs[0]
        if k == "Normal": b = nt.nodes.new("ShaderNodeNormalMap"); b.inputs[0].default_value = .7; nt.links.new(o, b.inputs[1]); o = b.outputs[0]
        nt.links.new(o, p.inputs[k])
    grid("table", 16.6, 16.6, [wood], (.8, -1.0, 0), math.pi / 2); grid("table2", 16.6, 16.6, [wood], (.8, 15.6, 0), math.pi / 2); warp = lambda x, y: .06 * (x * x * .6 + y * y * .4 + .3 * x * y)
    X, Y = -.92, .62; ROT = math.radians(4); edge = mat("edge", (.55, .42, .28), .8)[0]; grid("sleeve", S0, S0, [mat("cv", (.8, .8, .8), .78, CV, Specular_IOR_Level=.22)[0], edge], (X, Y, .10), ROT, warp, .07)
    vin, nt, p = mat("vinyl", (.006, .006, .007), .24, Coat_Weight=.4, Coat_Roughness=.12); tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.rings_direction = "Z"; wv.inputs["Scale"].default_value = 5; b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .5; b.inputs["Distance"].default_value = .012; nt.links.new(tc.outputs["Object"], wv.inputs[0]); nt.links.new(wv.outputs[1], b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])
    def disc(r, z, m, th=.03):
        bpy.ops.mesh.primitive_cylinder_add(vertices=200, radius=r, depth=th, location=(X + 2.38, Y + .30, z)); o = bpy.context.object; o.data.materials.append(m); return o
    disc(2.70, .025, vin); disc(.95, .043, mat("lab", (.72, .03, .015), .5)[0], .006); disc(.07, .05, mat("hole", (.01, .008, .006), .9)[0], .004)
    su = D.lights.new("sun", "SUN"); su.energy = 5.2; su.angle = math.radians(1.6); su.color = (1, .93, .82); so = link(D.objects.new("sun", su)); d_ = Vector((.74, -.42, -.80)).normalized(); so.rotation_euler = d_.to_track_quat("-Z", "Y").to_euler()
    fr = mat("frame", (.02, .02, .02), .9)[0]; ax = Vector((-.42, -.74, 0)).normalized(); up = d_.cross(ax).normalized(); ctr = Vector((float(E("GX", .9)), float(E("GY", .8)), 0)) - d_ * 26
    def bar(u0, u1, v0, v1): me = D.meshes.new("b"); me.from_pydata([tuple(ctr + ax * a + up * b_) for a, b_ in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], [], [(0, 1, 2, 3)]); me.materials.append(fr); o = link(D.objects.new("b", me)); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
    for u in (-40, -7.2, -3.6, 5.2): bar(u, u + (33.4 if u < -30 else .45 if u < 5 else 40), -40, 40)
    for v in (-40, -6.6, 3.3, 8.6): bar(-40, 40, v, v + (33.2 if v < -30 else .42 if v < 8 else 40))
    w = D.worlds.new("W"); S.world = w; w.use_nodes = True; nt = w.node_tree; e_ = nt.nodes.new("ShaderNodeTexEnvironment"); e_.image = D.images.load(PH + "/room.hdr"); nt.links.new(e_.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = .9
    cam = D.cameras.new("C"); co = link(D.objects.new("C", cam)); S.camera = co; cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 24; cam.lens = float(E("LENS", 56)); e, a = Vector((-.3, -5.2, 20.5)), Vector((.02, float(E("AIM", -.45)), 0)); co.location = e; co.rotation_euler = (a - e).to_track_quat("-Z", "Y").to_euler(); cam.dof.use_dof = True; cam.dof.aperture_fstop = 4; cam.dof.focus_distance = (Vector((X, Y, .1)) - e).length
    S.render.engine = "CYCLES"; c = S.cycles; c.samples = int(E("SPP", 64)); c.use_denoising = True; c.max_bounces = 5; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; S.render.resolution_x, S.render.resolution_y = W, H; S.render.resolution_percentage = int(E("PCT", 100)); S.render.image_settings.file_format = "PNG"; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"; S.view_settings.exposure = float(E("EXP", .05)); S.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
def words():
    im = cv2.imread(sys.argv[2]).astype(f32) / 255; out = sys.argv[3]; H, W = im.shape[:2]; big, small = sys.argv[4], sys.argv[5:]; red = np.clip((im[..., 2] - np.maximum(im[..., 1] * 1.6, im[..., 0]) - .10) * 3, 0, 1); im[..., 1] *= 1 - .10 * red; im = im * 1.12; im = np.where(im > .8, .8 + .2 * np.tanh((im - .8) / .2), im)
    B = int(E("BASE", H - 90)); top = B - 62 * len(small) - 110; yy = np.arange(H, dtype=f32)[:, None, None]; im = im * (1 - .55 * np.clip((yy - top + 130) / 260, 0, 1)); P = face("brand/headliners/fonts/FamiljenGrotesk-latin.woff2"); L = Image.new("L", (W, H)); d = ImageDraw.Draw(L)
    def put(s, px, y): f = ImageFont.truetype(P, px); f.set_variation_by_axes([650]); assert f.getlength(s) < W - 100, s; d.text((W / 2, y), s, font=f, fill=255, anchor="mm")
    put(big, 84, top + 40); [put(s, 50, top + 130 + 62 * i) for i, s in enumerate(small)]; m = np.asarray(L, f32)[..., None] / 255; sh = cv2.GaussianBlur(m, (0, 0), 14)[..., None]; im = im * (1 - np.clip(sh, 0, .5)); im = im * (1 - m) + f32((230, 241, 247)) / 255 * m
    im += cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, (H, W)).astype(f32), (0, 0), .9)[..., None] * .026; cv2.imwrite(out, (im.clip(0, 1) * 255).astype(np.uint8))
{"cover": cover, "photo": photo, "words": words}[KIND]()
