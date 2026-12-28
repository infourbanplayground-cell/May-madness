#!/usr/bin/env python3
"""THE LAST GLASS (EP.09): one padel ball goes through eight walls of glass, each carrying that night's champions (the owner's own art), and stops in front of the ninth, which is blank.
  python3 ops/heist-glass3d.py <work> <out dir> <shot> [scale] [samples]     <work>/bs/epNN-champions.jpg; shots: hit first smash row last"""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Vector, Matrix, Euler
from scipy.spatial import Voronoi
WK, OUT, SHOT = sys.argv[1:4]; SC = float(sys.argv[4]) if len(sys.argv) > 4 else .4; SMP = int(sys.argv[5]) if len(sys.argv) > 5 else 32
D, PW, PH, Z0, BZ, BR = 4.6, 3.0, 4.0, .12, 1.42, .155                                   # metres between the walls, a wall, the ball's height and size (bigger than life, so it reads)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection; H = lambda h: tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1,)
def mat(n, c="101018", ro=.4, me=0, em=0, ec=None, **k):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = H(c); p.inputs["Roughness"].default_value = ro; p.inputs["Metallic"].default_value = me; p.inputs["Emission Color"].default_value = H(ec or c); p.inputs["Emission Strength"].default_value = em
    for a, v in k.items(): p.inputs[a.replace("_", " ")].default_value = v
    return m, p
def obj(n, v, f, mats, idx=None, uv=None, smooth=False):
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); [me.materials.append(q) for q in mats]
    if idx is not None: me.polygons.foreach_set("material_index", idx)
    if uv is not None: l = me.uv_layers.new(name="uv"); l.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(f))
    o = bpy.data.objects.new(n, me); COL.objects.link(o); return o
def art(k):
    m, p = mat(f"art{k}", "ffffff", .06, 0, 1.); nt = m.node_tree; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(f"{WK}/bs/ep{k:02d}-champions.jpg"); im.extension = "EXTEND"; nt.links.new(im.outputs[0], p.inputs["Emission Color"]); p.inputs["Base Color"].default_value = (.02, .02, .03, 1); p.inputs["Emission Strength"].default_value = 1.05; p.inputs["Coat Weight"].default_value = .6; return m
EDGE, _ = mat("edge", "bfefff", .05, 0, .55, "9fe6ff"); STEEL, _ = mat("steel", "0a0a0d", .35, .9); CHIP, _ = mat("chip", "dff6ff", .03, 0, .16, "ffd9a8"); WHITE, _ = mat("white", "f4f4f4", .6, 0, .15); LAMP, _ = mat("lamp", "fff0d0", .5, 0, 26, "ffe2b0")
def box(c, d, m, rot=0):
    x, y, z = (q / 2 for q in d); v = [Matrix.Rotation(rot, 3, "Z") @ Vector((a * x, b * y, e * z)) + Vector(c) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]; return obj("b", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [m])
def cells(seed, n=520):
    """A wall cut into shards: small near the hit, long and large far from it."""
    r = np.random.default_rng(seed); P = []; q = .035
    while q < 4: m = 9 if q < .06 else 17 if q < .3 else 23 if q < 1 else 30; a = np.arange(m) * 6.283 / m + r.normal(0, .07, m) + r.random() * 6.3; d = q * r.uniform(.80, 1.24, m); P += list(np.c_[d * np.cos(a), BZ - Z0 + d * np.sin(a)]); q *= 1.42 if q < .9 else 1.62
    P = np.array(P); P = P[(abs(P[:, 0]) < PW / 2) & (P[:, 1] > 0) & (P[:, 1] < PH)]
    M = np.vstack([P, P * [-1, 1] + [PW, 0], P * [-1, 1] - [PW, 0], P * [1, -1], P * [1, -1] + [0, 2 * PH]]); V = Voronoi(M); return [V.vertices[V.regions[V.point_region[i]]] for i in range(len(P))]
def wall(k, tau, blank=False, front=False):
    """tau = seconds since the ball went through (None or below 0: whole)."""
    y = (k - 1) * D; [box((e * (PW / 2 + .05), y, Z0 + PH / 2), (.1, .12, PH + .24), STEEL) for e in (-1, 1)]; [box((0, y, z), (PW + .2, .12, .1), STEEL) for z in (Z0 - .05, Z0 + PH + .06)]
    if blank:
        m, p = mat("glass", "ffffff", .02, 0, 0, None, Transmission_Weight=1., IOR=1.35); box((0, y, Z0 + PH / 2), (PW, .03, PH), m); return
    CE = [np.array([[-PW / 2, 0], [PW / 2, 0], [PW / 2, PH], [-PW / 2, PH]])] if tau is None or tau < 0 else cells(k)
    r = np.random.default_rng(k * 7); v, f, ix, uv = [], [], [], []; T = .024
    for c in CE:
        g = c.mean(0); dx, dz = g[0], g[1] - (BZ - Z0); R = math.hypot(dx, dz) + 1e-6; R_ = Matrix.Identity(3); off = Vector((0, 0, 0))
        if tau is not None and tau > 0:
            s = max(0, tau - R / 14); e = math.exp(-R / .62); sp = 1 / (.35 + 14 * np.ptp(c, 0).prod()); vf = (11 * e + .9) * r.uniform(.5, 1.25); vr = (4.6 * e + .75) * r.uniform(.6, 1.4)
            if R < .30 and r.random() < .35: vf *= -.55
            off = Vector((dx / R * vr * s, vf * s, dz / R * vr * s - 2.2 * s * s)); R_ = Euler([float(q) * s * 7 * (e + .10) for q in r.normal(0, 1, 3)]).to_matrix()
        q = [Vector((x - g[0], 0, z - g[1])) for x, z in (g + (c - g) * ((.997 if R > .7 else .985) if len(CE) > 1 else 1))]; b = len(v); n = len(c); o = Vector((g[0], y, g[1] + Z0)) + off
        v += [R_ @ (p + Vector((0, -T / 2, 0))) + o for p in q] + [R_ @ (p + Vector((0, T / 2, 0))) + o for p in q]; u = [((x + PW / 2) / PW, z / PH) for x, z in c]
        f.append(tuple(range(b, b + n))); ix.append(0); uv += u; f.append(tuple(range(b + 2 * n - 1, b + n - 1, -1))); ix.append(0); uv += [(1 - a, b_) if front else (a, b_) for a, b_ in u[::-1]]
        for i in range(n): j = (i + 1) % n; f.append((b + i, b + j, b + n + j, b + n + i)); ix.append(1); uv += [(0, 0)] * 4
    obj(f"wall{k}", v, f, [art(k), EDGE], ix, uv)
    if tau and tau > 0:                                                                                     # glass dust
        n = 1500; w = r.normal(0, 1, (n, 3)); w /= np.linalg.norm(w, axis=1)[:, None]; sp = r.random(n) ** 1.8 * 9 + .4; w[:, 1] = np.where(r.random(n) < .7, abs(w[:, 1]) * 1.9, w[:, 1] * .9); P = w * sp[:, None] * tau + [0, y, BZ]; P[:, 2] -= 2.2 * tau * tau; v, f = [], []
        for p in P[P[:, 2] > .02]: z = r.uniform(.004, .017) * (1 + (r.random() < .06) * 1.6); b = len(v); v += [Vector(p + r.normal(0, z, 3)) for _ in range(4)]; f += [(b, b + 1, b + 2), (b, b + 1, b + 3), (b, b + 2, b + 3), (b + 1, b + 2, b + 3)]
        obj("dust", v, f, [CHIP])
def ball(y, x=0, squash=1., spin=.6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1); o = bpy.context.object; bpy.ops.object.shade_smooth(); m, p = mat("felt", "c9e81c", .95, 0, .32, "b6e000"); nt = m.node_tree; N, L = nt.nodes, nt.links; n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 34; n.inputs["Detail"].default_value = 6; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .7; b.inputs["Distance"].default_value = .04; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], n.inputs[0]); L.new(n.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); o.data.materials.append(m)
    ps = o.modifiers.new("fuzz", "PARTICLE_SYSTEM").particle_system.settings; ps.type = "HAIR"; ps.count = 16000; ps.hair_length = .018; ps.use_advanced_hair = True; ps.brownian_factor = .02; ps.root_radius = .5; ps.tip_radius = .2
    c = bpy.data.curves.new("seam", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .05; s = c.splines.new("POLY"); s.points.add(199); s.use_cyclic_u = True
    for i in range(200): u = 6.28319 * i / 200; X, Y, Z = 2 * math.cos(u) + .7 * math.cos(3 * u), 2 * math.sin(u) - .7 * math.sin(3 * u), 2.23 * math.sin(2 * u); k = 1.02 / math.sqrt(X * X + Y * Y + Z * Z); s.points[i].co = (X * k, Y * k, Z * k, 1)
    so = bpy.data.objects.new("seam", c); COL.objects.link(so); c.materials.append(WHITE); so.parent = o; o.scale = (BR, BR * squash, BR); o.rotation_euler = (spin, .5, .3); o.location = (x, y, BZ); return o
def racket(loc, rot):
    c = bpy.data.curves.new("rk", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = .055; c.bevel_depth = .012
    def sp(P): s = c.splines.new("POLY"); s.points.add(len(P) - 1); s.use_cyclic_u = True; [setattr(s.points[i], "co", (*p, 0, 1)) for i, p in enumerate(P)]
    sp([(.80 * math.cos(a) * (1 - .10 * max(0, -math.sin(a)) - .55 * max(0, -math.sin(a)) ** 4), .92 * math.sin(a) - (.35 * max(0, -math.sin(a)) ** 3)) for a in np.linspace(0, 2 * math.pi, 96, endpoint=False)])
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, y = i * .135 + (j % 2) * .0675, j * .125 + .08
            if x * x / .33 + (y - .06) ** 2 / .42 < 1: sp([(x + .036 * math.cos(a), y + .036 * math.sin(a)) for a in np.linspace(6.283, 0, 18, endpoint=False)])
    m, _ = mat("carbon", "14141c", .28, .2, 0, None, Coat_Weight=1.); c.materials.append(m); o = bpy.data.objects.new("racket", c); COL.objects.link(o); rim = bpy.data.curves.new("rim", "CURVE"); rim.dimensions = "3D"; rim.bevel_depth = .034; s = rim.splines.new("POLY"); s.points.add(95); s.use_cyclic_u = True
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 96, endpoint=False)): q = max(0, -math.sin(a)); s.points[i].co = (.815 * math.cos(a) * (1 - .10 * q - .55 * q ** 4), .935 * math.sin(a) - .35 * q ** 3, 0, 1)
    pk, _ = mat("pink", "ff2d78", .3, 0, .9); rim.materials.append(pk); ro = bpy.data.objects.new("rim", rim); COL.objects.link(ro); ro.parent = o
    bpy.ops.mesh.primitive_cylinder_add(radius=.075, depth=.95, location=(0, -1.68, 0), rotation=(math.pi / 2, 0, 0)); g = bpy.context.object; g.data.materials.append(mat("grip", "0b0b0e", .8)[0]); g.parent = o; o.location = loc; o.rotation_euler = rot; return o
def court():
    m, p = mat("turf", "17206a", .20, 0, 0, None); nt = m.node_tree; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 260; b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .22; b.inputs["Distance"].default_value = .02; tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], n.inputs[0]); nt.links.new(n.outputs[0], b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])
    obj("floor", [(-40, -30, 0), (40, -30, 0), (40, 110, 0), (-40, 110, 0)], [(0, 1, 2, 3)], [m]); box((0, 30, .004), (.07, 120, .006), WHITE); [box((0, y, .004), (9.6, .07, .006), WHITE) for y in range(-10, 70, 14)]; [box((e * 4.9, 30, .004), (.07, 120, .006), WHITE) for e in (-1, 1)]
    for y in range(-14, 80, 7):
        for e in (-1, 1): box((e * 6.2, y, 2.4), (.09, .09, 4.8), STEEL); box((e * 6.2, y + 3.5, 3.0), (.05, 7, .05), STEEL); box((e * 6.2, y + 3.5, 4.8), (.05, 7, .05), STEEL)
    for y in range(4, 80, 14):
        for e in (-1, 1): box((e * 6.9, y, 7.4), (.9, .3, .16), LAMP); box((e * 6.9, y, 3.7), (.1, .1, 7.4), STEEL)
    r = np.random.default_rng(5); X = np.linspace(-150, 150, 420); h = sum(np.interp(X, np.linspace(-150, 150, k), r.random(k)) * a for k, a in ((9, 13), (22, 6), (60, 2.2), (160, .8))); rock, _ = mat("rock", "1a0d22", 1)
    for yy, z in ((125, 1), (-95, 1)): obj("hills", [(x, yy, -1) for x in X] + [(x, yy, float(q) * z) for x, q in zip(X, h)], [(i, i + 1, 420 + i + 1, 420 + i) for i in range(419)], [rock])
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; g = nt.nodes.new("ShaderNodeTexGradient"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.pi / 2, 0); tc = nt.nodes.new("ShaderNodeTexCoord"); r = nt.nodes.new("ShaderNodeValToRGB"); E = r.color_ramp.elements; E[0].position = .0; E[0].color = (.55, .085, .10, 1); E[1].position = .42; E[1].color = (.006, .004, .018, 1); q = E.new(.16); q.color = (.12, .016, .09, 1); L = nt.links
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sx.inputs[0]); L.new(sx.outputs[2], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.
def area(loc, to, sz, pw, c): l = bpy.data.lights.new("a", "AREA"); l.size = sz; l.energy = pw; l.color = H(c)[:3]; o = bpy.data.objects.new("a", l); COL.objects.link(o); o.visible_camera = o.visible_glossy = o.visible_transmission = False; o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def cam(loc, to, hf, focus, f, roll=0):
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); COL.objects.link(o); S.camera = o; o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.rotation_euler.rotate_axis("Z", math.radians(roll)); c.sensor_fit = "HORIZONTAL"; c.angle = math.radians(hf); c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus) - Vector(loc)).length; c.dof.aperture_fstop = f
court()
if SHOT == "hit":
    [wall(k, None) for k in range(1, 9)]; y = -4.4; ball(y, 0, .80); racket((.10, y - .24, BZ - .10), (math.pi / 2 + .10, .5, .22)); cam((-1.55, y + 1.15, BZ - .42), (.12, y - .10, BZ + .22), 50, (0, y, BZ), 1.2, 6); area((.3, y + 1.6, BZ + 1.2), (0, y - .2, BZ), 1.4, 90, "ffe0c0"); area((-2.4, y - .5, 3.4), (0, y, BZ), 1.2, 150, "ffd2a0"); area((2.6, y + 1.2, 2.2), (0, y, BZ), .8, 130, "ff4f9a")
if SHOT == "first":
    [wall(k, None) for k in range(1, 9)]; y = -1.5; ball(y); cam((-.55, y - 1.85, BZ + .06), (.04, .5, BZ + .62), 60, (0, y + .4, BZ), 3.2, 2); area((-1.8, y - .8, 3.0), (0, y, BZ), 1, 60, "ffd2a0"); area((1.8, y - .6, .8), (0, y, BZ), .7, 45, "ff4f9a")
if SHOT == "smash":                                                                       # it comes out of the wall at you
    k = 3; y0 = (k - 1) * D; wall(k, .20, front=True); y = y0 + 1.75; ball(y, .16, 1.05); cam((-.50, y0 + 3.45, BZ - .30), (.02, y0, BZ + .52), 60, (0, y, BZ), 2.2, 4); area((-2.0, y0 + 3.2, 3.6), (0, y0 + 1, BZ), 1.2, 130, "ffd2a0"); area((2.2, y0 + 2.6, .9), (0, y0 + 1, BZ), 1, 90, "ff4f9a"); area((0, y0 - 1.6, 1.6), (0, y0 + 1, BZ), .8, 260, "ffc080")
if SHOT == "row":
    [wall(q, t) for q, t in ((1, .5), (2, .30), (3, .15))]; [wall(q, None) for q in range(4, 9)]; y = 2 * D + 2.0; ball(y, 0, 1.06); cam((-4.7, -2.3, 1.5), (.75, 1.45 * D, 1.80), 54, (0, y - .8, BZ), 3.0, 4); area((-3, y - 1, 4), (0, y - 1, BZ), 1.5, 160, "ffd2a0"); area((-2.4, y - 5, .8), (0, D, BZ), 1, 90, "ff4f9a"); area((2.6, D + 2, 3), (0, D, BZ), 1.2, 200, "9fd8ff")
if SHOT == "last":
    wall(9, None, True); y0 = 8 * D; y = y0 - .30; ball(y, 0); cam((-.75, y - 2.35, BZ - .42), (.12, y0, BZ + .66), 66, (0, y, BZ), 2.6, 0); area((-1.8, y - .8, 3.0), (0, y, BZ), 1, 90, "ffd2a0"); area((1.6, y - .3, .8), (0, y, BZ), .6, 60, "ff4f9a"); area((0, y0 + 7, 4.5), (0, y0 - 2, 0), 3, 1500, "ffbf7a")
    [box((e * PW / 2 * .985, y0 - .02, Z0 + PH / 2), (.02, .03, PH), EDGE) for e in (-1, 1)]; [box((0, y0 - .02, z), (PW, .03, .02), EDGE) for z in (Z0 + .01, Z0 + PH - .01)]
S.render.engine = "CYCLES"; S.cycles.samples = SMP; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.transmission_bounces = 5; S.cycles.sample_clamp_indirect = 4; S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("TH", 4)); S.render.resolution_x = int(1080 * SC); S.render.resolution_y = int(1920 * SC); S.view_settings.view_transform = "Standard"; S.render.image_settings.file_format = "PNG"; S.render.filepath = f"{OUT}/{SHOT}.png"; bpy.ops.render.render(write_still=True)
