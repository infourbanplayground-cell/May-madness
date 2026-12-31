#!/usr/bin/env python3
"""HEADLINERS: the taped loudspeaker, a decorative film set. It opens every night's reveal and it is the whole of "Guess the sound".
PH=<wood_diff.jpg + room.hdr> OUT=<dir> W=720 SPP=48 PART=i/n python3 ops/headliners-speaker3d.py [names]
Not a timeline but a set of STATES, so any track can move it: t00..t11 = taped, cone pushed out 0..1; p00..p25 = the tape coming off; o00..o11 = open, cone 0..1. ops/headliners-reveal-film.py picks a state per frame from the music."""
import math, os, sys
import numpy as np, bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; OUT = os.environ["OUT"]; os.makedirs(OUT, exist_ok=True); W = int(os.environ.get("W", 720)); T = OUT.rstrip("/") + "-tex"; os.makedirs(T, exist_ok=True)
STATES = [f"t{i:02d}" for i in range(12)] + [f"p{i:02d}" for i in range(26)] + [f"o{i:02d}" for i in range(12)]
import cv2
def textures():
    r = np.random.default_rng(4); n = lambda w, h, s: cv2.GaussianBlur(cv2.resize(r.random((h, w)).astype(np.float32), (1600, 2600), interpolation=cv2.INTER_CUBIC), (0, 0), s); xx = np.linspace(0, 1, 1600)[None]; a = .5 + .5 * np.sin(xx * 60 + n(3, 5, 60) * 34 + n(12, 7, 30) * 7); g = n(900, 5, 1); fine = n(1500, 14, .7); k = np.clip(.10 + .34 * a + .34 * n(400, 6, 3) + .30 * (fine - .3), 0, 1)[..., None]; c = np.array([26, 46, 92.]) * (1 - k) + np.array([52, 96, 168.]) * k; cv2.imwrite(T + "/wood.png", c.astype(np.uint8))
    y, x = np.mgrid[0:512, 0:2048]; w = 1 + .035 * np.sin(x * .8) * np.sin(y * .8) + r.normal(0, .02, (512, 2048)) + .10 * (cv2.resize(r.random((5, 16)).astype(np.float32), (2048, 512), interpolation=cv2.INTER_CUBIC) - .5); im = Image.fromarray(np.clip(w[..., None] * np.array([222, 208, 176.]), 0, 255).astype(np.uint8)); im.save(T + "/tape.png"); d = ImageDraw.Draw(im); F = ImageFont.truetype(R + "brand/themes-vol11/headliners/film-fonts/PermanentMarker.ttf", 300); d.text((1024, 250), "SECRET", font=F, fill=(20, 19, 20), anchor="mm"); im.save(T + "/tapew.png")
    l = Image.open(R + "brand/heist/up-logo-tight.png").convert("RGBA"); q = Image.new("RGB", (1024, 1024), (15, 15, 16)); h = 600; l = l.resize((round(l.width * h / l.height), h)); w_ = Image.new("RGB", l.size, (226, 220, 206)); q.paste(w_, ((1024 - l.width) // 2, 212), l.getchannel("A")); q.save(T + "/cap.png")
if not os.path.exists(T + "/cap.png"): textures()
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data; link = lambda o: (S.collection.objects.link(o), o)[1]
def mat(n, col, rough=.5, metal=0., img=None, bump=0., scale=60, **k):
    m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    for a, v in k.items(): p.inputs[a.replace("_", " ")].default_value = v
    if img: i = nt.nodes.new("ShaderNodeTexImage"); i.image = D.images.load(img); i.extension = "EXTEND"; nt.links.new(i.outputs[0], p.inputs["Base Color"])
    if bump: v = nt.nodes.new("ShaderNodeTexNoise"); v.inputs["Scale"].default_value = scale; b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .01; nt.links.new(v.outputs[0], b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])
    return m
def mesh(n, v, f, m, uv=None):
    me = D.meshes.new(n); me.from_pydata(v, [], f)
    if uv:
        l = me.uv_layers.new(name="UV").data
        for q in me.polygons:
            for li in q.loop_indices: l[li].uv = uv[me.loops[li].vertex_index]
    me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update(); return link(D.objects.new(n, me))
def lathe(n, prof, m, seg=200, uv=None):
    v = [(r * math.cos(a), r * math.sin(a), z) for r, z in prof for a in (2 * math.pi * s / seg for s in range(seg))]; return mesh(n, v, [(i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s) for i in range(len(prof) - 1) for s in range(seg)], m, uv and [(.5 + x / uv / 2, .5 + y / uv / 2) for x, y, _ in v])
wood = mat("paint", (.80, .115, .012), .46); nt = wood.node_tree; P_ = nt.nodes["Principled BSDF"]      # a cabinet painted in our orange, the grain of the board under the paint
for k_, f_ in (("Normal", "wood_nor_gl.jpg"), ("Roughness", "wood_rough.jpg")):
    i_ = nt.nodes.new("ShaderNodeTexImage"); i_.image = D.images.load(os.environ["PH"] + "/" + f_); i_.image.colorspace_settings.name = "Non-Color"
    if k_ == "Normal": n_ = nt.nodes.new("ShaderNodeNormalMap"); n_.inputs[0].default_value = .8; nt.links.new(i_.outputs[0], n_.inputs[1]); nt.links.new(n_.outputs[0], P_.inputs[k_])
    else: m_ = nt.nodes.new("ShaderNodeMapRange"); m_.inputs["To Min"].default_value = .32; m_.inputs["To Max"].default_value = .62; nt.links.new(i_.outputs[0], m_.inputs[0]); nt.links.new(m_.outputs[0], P_.inputs[k_])
i_ = nt.nodes.new("ShaderNodeTexImage"); i_.image = D.images.load(os.environ["PH"] + "/wood_diff.jpg"); bw = nt.nodes.new("ShaderNodeRGBToBW"); rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["From Max"].default_value = .12; rm.inputs["To Min"].default_value = .62; rm.inputs["To Max"].default_value = 1.05; hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Color"].default_value = (.80, .115, .012, 1); nt.links.new(i_.outputs[0], bw.inputs[0]); nt.links.new(bw.outputs[0], rm.inputs[0]); nt.links.new(rm.outputs[0], hs.inputs["Value"]); nt.links.new(hs.outputs[0], P_.inputs["Base Color"])
HN = 160; hv = [(1.10 * math.cos(2 * math.pi * k / HN), 1.10 * math.sin(2 * math.pi * k / HN)) for k in range(HN)]; ho = [(lambda q: (x * q, y * q))(min(2.4 / max(abs(x), 1e-6), 3.8 / max(abs(y), 1e-6))) for x, y in hv]
mesh("panel", [(x, y, 0) for x, y in hv + ho] + [(sx * 2.4, sy * 3.8, 0) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [(k, HN + k, HN + (k + 1) % HN, (k + 1) % HN) for k in range(HN)], wood, [((x / 4.8) + .5, y / 7.6 + .5) for x, y in hv + ho + [(2.4, 3.8), (-2.4, 3.8), (-2.4, -3.8), (2.4, -3.8)]])
steel = mat("steel", (.10, .10, .105), .38, .9, bump=.12, scale=240); rub = mat("rubber", (.012, .012, .013), .42); paper = mat("paper", (.030, .029, .028), .72, bump=.7, scale=90); cap = mat("cap", (.02, .02, .02), .36, img=T + "/cap.png", Coat_Weight=.5, Coat_Roughness=.12); chrome = mat("chrome", (.7, .7, .7), .2, 1.)
lathe("ring", [(1.20, 0), (1.20, .07), (1.17, .10), (1.01, .10), (.985, .075), (.985, -.05)], steel); lathe("well", [(.99, -.05), (.99, -.5), (0, -.5)], rub)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4; o = lathe("sc", [(.045, .10), (.045, .118), (.034, .130), (0, .130)], chrome, 40); o.location = (1.09 * math.cos(a), 1.09 * math.sin(a), 0); h = lathe("hx", [(.017, .1302), (0, .1302)], rub, 6); h.location = o.location
moving = [None]
def cone(e):
    """the cone and the rubber roll, pushed out by e"""
    for o in moving[0] or []: D.objects.remove(o)
    z = -.02 + .13 * e; roll = [(.985 - .15 * j / 14, .055 + (z - .02) * (j / 14) + .070 * math.sin(math.pi * j / 14)) for j in range(15)]; c = [(.835 - .50 * j / 40, z + .035 - .235 * (j / 40) ** .85 + (.0045 if j % 4 < 2 else 0)) for j in range(41)]; b = c[-1][1]
    dome = [(.345 * math.cos(q), b + .01 + .115 * math.sin(q)) for q in (math.pi / 2 * j / 16 for j in range(17))]; moving[0] = [lathe("roll", roll, rub), lathe("cone", c, paper), lathe("cap", dome, cap, uv=.36)]
tape = [mat("tapeA", (.05, .05, .05), .55, img=T + "/tape.png", bump=.25, scale=160), mat("tapeB", (.05, .05, .05), .55, img=T + "/tapew.png", bump=.25, scale=160)]; strips = []
for m in tape:      # the sticky side is plain
    nt = m.node_tree; P = nt.nodes["Principled BSDF"]; im = P.inputs["Base Color"].links[0].from_socket; ge = nt.nodes.new("ShaderNodeNewGeometry"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(ge.outputs["Backfacing"], mx.inputs[0]); nt.links.new(im, mx.inputs[6]); mx.inputs[7].default_value = (.50, .42, .29, 1); nt.links.new(mx.outputs[2], P.inputs["Base Color"])
def strip(ang, wd, e, off, lift, m, z0):
    """a length of tape across the speaker: it bulges with the cone; off = how much has been pulled back, lift = flying away"""
    L, nx, ny = 2.86, 120, 8; c, s = math.cos(ang), math.sin(ang); v = []; uv = []; rad = .17; cut = L * (1 - off)
    for j in range(ny + 1):
        for i in range(nx + 1):
            q = L * i / nx; b = (j / ny - .5) * wd; x = q - L / 2; r = math.hypot(x, b); sit = .112 if r < 1.2 else .112 - .105 * min(1, (r - 1.2) / .13); z = z0 + sit + .045 * (1 + 1.0 * e) * math.exp(-((r - .92) / .10) ** 2) + (.085 * e * math.cos(min(1, r / 1.0) * math.pi / 2) ** 2 - .035 * math.cos(min(1, r) * math.pi / 2) if r < 1 else 0) + .003 * math.sin(x * 9 + b * 5)
            if q > cut:
                th = (q - cut) / rad; base = cut - L / 2
                if th < math.pi: x = base + rad * math.sin(th); z = z0 + .112 + rad * (1 - math.cos(th))
                else: x = base - (q - cut - math.pi * rad); z = z0 + .112 + 2 * rad + .10 * (q - cut - math.pi * rad)
            x -= lift * 3.4; z += lift * 1.6; v.append((c * x - s * b, s * x + c * b, z)); uv.append((i / nx, j / ny))
    strips.append(mesh("tape", v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m, uv))
def light(loc, to, sx, sy, p, col): l = D.lights.new("L", "AREA"); l.energy = p; l.color = col; l.shape = "RECTANGLE"; l.size, l.size_y = sx, sy; o = link(D.objects.new("L", l)); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
# daylight through a window, the real room around it (Poly Haven, CC0). No studio lamps: the owner's "it still has that AI glow effect"
PH = os.environ["PH"]; su = D.lights.new("sun", "SUN"); su.energy = 5.0; su.angle = math.radians(1.6); su.color = (1, .93, .82); so = link(D.objects.new("sun", su)); d_ = Vector((.74, -.42, -.62)).normalized(); so.rotation_euler = d_.to_track_quat("-Z", "Y").to_euler()
fr = mat("frame", (.02, .02, .02), .9); ax = Vector((-.42, -.74, 0)).normalized(); up = d_.cross(ax).normalized(); ctr = Vector((0, .05, 0)) - d_ * 8
def bar(u0, u1, v0, v1): o = mesh("b", [tuple(ctr + ax * a + up * b_) for a, b_ in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], [(0, 1, 2, 3)], fr); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
for u in (-40, -1.75, -.10, 1.62): bar(u, u + (37.7 if u < -30 else .15 if u < 1 else 40), -40, 40)
for v in (-40, -1.70, .62, 2.6): bar(-40, 40, v, v + (37.9 if v < -30 else .14 if v < 2 else 40))
w = D.worlds.new("W"); S.world = w; w.use_nodes = True; nt = w.node_tree; e_ = nt.nodes.new("ShaderNodeTexEnvironment"); e_.image = D.images.load(PH + "/room.hdr"); nt.links.new(e_.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = 1.0
cam = D.cameras.new("C"); co = link(D.objects.new("C", cam)); S.camera = co; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.lens = 62; eye, at = (-.55, -1.5, 8.2), (0, .10, 0); co.location = eye; co.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); cam.dof.use_dof = True; cam.dof.focus_distance = (Vector((0, 0, .1)) - Vector(eye)).length; cam.dof.aperture_fstop = 1.2
S.render.engine = "CYCLES"; c = S.cycles; c.samples = int(os.environ.get("SPP", 48)); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; S.render.resolution_x = W; S.render.resolution_y = W * 16 // 9; S.render.image_settings.file_format = "PNG"; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"; S.view_settings.exposure = float(os.environ.get("EXP", .35))
if os.environ.get("TH"): S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ["TH"])
i0, n0 = map(int, os.environ.get("PART", "0/1").split("/")); todo = sys.argv[1:] or STATES[i0::n0]
for s in todo:
    fn = f"{OUT}/{s}.png"
    if os.path.exists(fn): continue
    for o in strips: D.objects.remove(o)
    strips.clear(); k = int(s[1:])
    if s[0] in "to": cone(k / 11)
    else: cone(.25 + .2 * math.sin(k * .9))
    if s[0] == "t": strip(math.radians(-38), .40, k / 11, 0, 0, tape[0], 0); strip(math.radians(9), .46, k / 11, 0, 0, tape[1], .012)
    if s[0] == "p":
        E = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (k - a) / (b - a)))); strip(math.radians(9), .46, .3, E(-1, 11), E(9, 17), tape[1], .012) if k < 17 else 0; strip(math.radians(-38), .40, .3, E(7, 18), E(16, 24), tape[0], 0) if k < 24 else 0
    S.render.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.rename(fn + ".tmp.png", fn)
