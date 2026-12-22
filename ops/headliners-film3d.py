# -*- coding: utf-8 -*-
"""HEADLINERS teaser, FILMED in 3D (owner, 22 Dec 2026, on the flat story films: "do you think these are
good enough? I don't think so"). Blender's Python module, Cycles on the CPU.
  python3.11 -m venv $SP/bv && $SP/bv/bin/pip install bpy==4.4.0 "numpy<2"
  $SP/bv/bin/python ops/headliners-film3d.py <first> <last> [step]     W=720 SPP=40 OUT=dir (frames, 24 fps)
Four shots on one clock (100 bpm): the needle, the speaker, the letters, the record. The padel ball is the
actor: every contact is ON a beat, so the music (headliners-film3d-music.py) hits with it."""
import math, os, sys
import bpy
from mathutils import Vector
SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
FPS = 24; B = .6; DUR = 11.4
CUT = [0, 2.4, 4.8, 8.1, DUR]                       # needle / speaker / letters / record
W = int(os.environ.get("W", 720)); SPP = int(os.environ.get("SPP", 40)); OUT = os.environ.get("OUT", SP + "/f3d"); os.makedirs(OUT, exist_ok=True)
OR = (1, .105, .006, 1); BK = (.006, .006, .007, 1); WT = (.86, .87, .89, 1); LIME = (.80, .95, .02, 1)
LV = (.62, .86, .70, 1, .78, .54, .92, .66, 1, .74)
cl = lambda v: max(0., min(1., v)); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(cl(v))
D, M, O = bpy.data, bpy.ops.mesh, bpy.ops.object


def mat(n, col, rough=.4, metal=0, **k):
    m = D.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = col; p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    for a, v in k.items(): p.inputs[a.replace("_", " ")].default_value = v
    return m, m.node_tree, p


def mesh(n, v, f, m=None, smooth=True):
    me = D.meshes.new(n); me.from_pydata(v, [], f); me.update(); o = D.objects.new(n, me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def lathe(n, prof, m, seg=160):
    v = [(r * math.cos(2 * math.pi * s / seg), r * math.sin(2 * math.pi * s / seg), z) for r, z in prof for s in range(seg)]
    f = [(i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s) for i in range(len(prof) - 1) for s in range(seg)]
    return mesh(n, v, f, m)


def light(loc, to, size, power, col=(1, 1, 1), sy=None):
    l = D.lights.new("L", "AREA"); l.energy = power; l.color = col; l.size = size
    if sy: l.shape = "RECTANGLE"; l.size_y = sy
    o = D.objects.new("L", l); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def text(s, m, size=1, ext=0, loc=(0, 0, 0), bev=0):
    c = D.curves.new("T", "FONT"); c.body = s; c.font = FONT; c.size = size; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 2; c.align_x = "CENTER"; c.align_y = "CENTER"
    o = D.objects.new("T", c); bpy.context.collection.objects.link(o); o.location = loc; c.materials.append(m); return o


def vinyl(R):
    """A pressed record: grooves as a fine ring bump, light smeared across them by a radial tangent."""
    m, nt, p = mat("vinyl", (.004, .004, .005, 1), .24, 0, Anisotropic=.92, Specular_IOR_Level=.9)
    N, L = nt.nodes, nt.links; g = N.new("ShaderNodeNewGeometry"); tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    ma = lambda op, a, b=None: (lambda n: (L.new(a, n.inputs[0]), b is not None and (L.new(b, n.inputs[1]) if hasattr(b, "links") else setattr(n.inputs[1], "default_value", b)), n.outputs[0])[-1])((lambda n: (setattr(n, "operation", op), n)[1])(N.new("ShaderNodeMath")))
    r = ma("SQRT", ma("ADD", ma("MULTIPLY", sep.outputs[0], sep.outputs[0]), ma("MULTIPLY", sep.outputs[1], sep.outputs[1])))
    fine = ma("SINE", ma("MULTIPLY", r, 2 * math.pi * 150 / R)); wob = N.new("ShaderNodeTexNoise"); wob.inputs["Scale"].default_value = 26; L.new(tc.outputs["Object"], wob.inputs[0])
    gap = ma("GREATER_THAN", ma("SINE", ma("MULTIPLY", r, 2 * math.pi * 4.6 / R)), .985)      # the smooth bands between songs
    h = ma("ADD", ma("MULTIPLY", fine, ma("SUBTRACT", gap, 1.0)), ma("MULTIPLY", wob.outputs[0], .5))
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .55; b.inputs["Distance"].default_value = .0022 * R; L.new(h, b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"])
    t = N.new("ShaderNodeTangent"); t.direction_type = "RADIAL"; t.axis = "Z"; L.new(t.outputs[0], p.inputs["Tangent"])
    root = D.objects.new("rec", None); bpy.context.collection.objects.link(root)
    d = lathe("disc", [(.02 * R, .012 * R), (.425 * R, .012 * R), (.43 * R, .010 * R), (.975 * R, .010 * R), (.99 * R, .013 * R), (R, .006 * R), (.995 * R, 0), (.02 * R, 0)], m, 256); d.parent = root
    lb = lathe("label", [(.022 * R, .0135 * R), (.415 * R, .0135 * R), (.417 * R, .012 * R)], mat("paper", WT, .75)[0], 128); lb.parent = root
    ink = mat("ink", BK, .6)[0]; oi = mat("oink", OR, .6)[0]
    for s, z, y, mm in (("HEADLINERS", .118, .285, ink), ("4 JANUARY", .118, -.245, oi)): t_ = text(s, mm, z * R, .0004, (0, y * R, .0143 * R)); t_.parent = root
    lathe("pin", [(0, .05 * R), (.012 * R, .046 * R), (.016 * R, .03 * R), (.016 * R, 0)], mat("steel", (.75, .75, .77, 1), .2, 1)[0], 48).parent = root
    return root


def ball(r):
    """A padel ball: felt (real short hair) and the white seam."""
    M.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1); o = bpy.context.object; o.name = "ball"; bpy.ops.object.shade_smooth()
    m, nt, p = mat("felt", LIME, .95, 0, Sheen_Weight=.5, Sheen_Roughness=.5, Emission_Color=(.75, 1, .02, 1), Emission_Strength=.20); N, L = nt.nodes, nt.links
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 60; n.inputs["Detail"].default_value = 6; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .5; b.inputs["Distance"].default_value = .03
    tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], n.inputs[0]); L.new(n.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); o.data.materials.append(m)
    ps = o.modifiers.new("fuzz", "PARTICLE_SYSTEM").particle_system.settings; ps.type = "HAIR"; ps.count = 26000; ps.hair_length = .03; ps.use_advanced_hair = True; ps.brownian_factor = .02; ps.factor_random = .02; ps.root_radius = .55; ps.tip_radius = .25; ps.radius_scale = .008; ps.display_step = 2; ps.render_step = 2
    c = D.curves.new("seam", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .055; s = c.splines.new("POLY"); K = 200; s.points.add(K - 1); s.use_cyclic_u = True
    for i in range(K):
        u = 2 * math.pi * i / K; a = math.pi / 2 - (math.pi / 2 - .42) * math.cos(u); q = u / 2 * 0 + (u + .42 * math.sin(2 * u) * 1.0) / 1
        # the tennis-ball curve
        x, y, z = 2.0 * math.cos(u) + .9 * math.cos(3 * u) * -1 * -.0 + math.cos(3 * u) * .7, 2.0 * math.sin(u) - math.sin(3 * u) * .7, 2.35 * math.sin(2 * u) * .95
        k = 1.03 / math.sqrt(x * x + y * y + z * z); s.points[i].co = (x * k, y * k, z * k, 1)
    so = D.objects.new("seam", c); bpy.context.collection.objects.link(so); c.materials.append(mat("rubber", (.9, .9, .86, 1), .6)[0]); so.parent = o; o.scale = (r, r, r); return o


def cam(loc, to, lens, focus=None, f=2.8, roll=0):
    c = CAM; c.location = loc; q = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y"); c.rotation_euler = q.to_euler()
    if roll: c.rotation_euler.rotate_axis("Z", roll)
    c.data.lens = lens; c.data.dof.use_dof = focus is not None
    if focus is not None: c.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length; c.data.dof.aperture_fstop = f


def hop(t, t0, t1, h):                                # height of a throw between two contacts
    u = (t - t0) / (t1 - t0); return 4 * h * u * (1 - u)


def start(n):
    global FONT, CAM
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    r = s.render; r.resolution_x = W; r.resolution_y = round(W * 16 / 9); r.fps = FPS; r.use_motion_blur = True; r.motion_blur_shutter = .34; r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.threads_mode = "FIXED"; r.threads = int(os.environ.get("TH", 4))
    s.view_settings.view_transform = "Standard"; s.view_settings.exposure = -.32; s.frame_start = 0; s.frame_end = 400
    w = D.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.02, .02, .022, 1)
    FONT = D.fonts.load(SP + "/anton.ttf"); CAM = D.objects.new("cam", D.cameras.new("cam")); bpy.context.collection.objects.link(CAM); s.camera = CAM; CAM.data.sensor_fit = "HORIZONTAL"; CAM.data.sensor_width = 24; CAM.data.clip_start = .005


def plane(size, loc, m, rot=(0, 0, 0)):
    M.primitive_plane_add(size=size, location=loc, rotation=rot); o = bpy.context.object; o.data.materials.append(m); return o


# ── the shots: build() returns pose(t) ──
def needle():
    R = 1.5; rec = vinyl(R); plane(30, (0, 0, -.12), mat("deck", OR, .9, 0, Specular_IOR_Level=0)[0])
    lathe("platter", [(0, -.002), (1.52, -.002), (1.56, -.02), (1.56, -.12)], mat("plat", (.25, .25, .26, 1), .3, 1)[0], 200)
    arm = D.objects.new("arm", None); bpy.context.collection.objects.link(arm)
    def box(n, loc, dim, m, bev=.006):
        M.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = dim; O.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3; o.data.materials.append(m); o.parent = arm; return o
    dk = mat("shell", (.012, .012, .013, 1), .32, 0, Coat_Weight=.6)[0]; st = mat("steel2", (.8, .8, .82, 1), .16, 1)[0]; og = mat("cart", OR, .35, 0, Coat_Weight=.5)[0]
    # stylus tip is the arm's origin; the arm runs away along +y
    lathe("tip", [(0, 0), (.004, .012), (.006, .02), (.006, .04)], mat("dia", (.95, .95, 1, 1), .05, 1)[0], 24).parent = arm
    M.primitive_cylinder_add(radius=.007, depth=.17, location=(0, .078, .064), rotation=(math.radians(-73), 0, 0)); q = bpy.context.object; q.data.materials.append(st); q.parent = arm
    box("cart", (0, .19, .145), (.125, .2, .13), og, .012); box("cartb", (0, .17, .085), (.09, .13, .05), dk); box("shell", (0, .23, .222), (.16, .36, .022), dk, .008)
    for x in (-.045, .045): M.primitive_cylinder_add(radius=.013, depth=.03, location=(x, .17, .24)); q = bpy.context.object; q.data.materials.append(st); q.parent = arm
    M.primitive_cylinder_add(radius=.032, depth=2.4, location=(0, 1.58, .235), rotation=(math.radians(90), 0, 0)); q = bpy.context.object; q.data.materials.append(st); q.parent = arm; bpy.ops.object.shade_smooth()
    P = Vector((.12, -1.02, .0155)); light((-1.6, 1.6, .9), (0, -.8, 0), 1.2, 60, (1, .30, .10), .5); light((1.7, -1.2, 1.5), P, .5, 16); light((.2, 2.6, .55), P, 2.6, 46, (1, .5, .3), .3); light((-1.1, -2.1, .8), P, .7, 7); plane(50, (0, 6, 2), mat("back", OR, .9, 0, Specular_IOR_Level=0)[0], (math.radians(90), 0, 0)); light((0, 3.2, 3), (0, 6, 1), 2, 150)
    import random; rn = random.Random(2); sp = mat("speck", WT, .9)[0]
    for i in range(260):                               # dust on the record: you see it turn
        a, q, s = rn.uniform(0, 6.283), rn.uniform(.7, 1.4), rn.uniform(.0012, .0036); o = mesh("sp", [(-s, 0, 0), (s, 0, 0), (0, s, s), (0, -s, s)], [(0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)], sp, False); o.location = (q * math.cos(a), q * math.sin(a), .0158); o.parent = rec
    def pose(t):
        rec.rotation_euler = (0, 0, -t * 3.6); down = ss((t - .15) / 1.62); arm.location = P + Vector((0, 0, .34 * (1 - down) ** 1.4 + (.006 * math.exp(-(t - 1.8) * 9) * math.sin((t - 1.8) * 60) if t > 1.8 else 0))); arm.rotation_euler = (math.radians(-9 * (1 - down)), 0, math.radians(-14))
        k = ss(t / 2.4); cam((-.62 + .20 * k, -1.66 + .10 * k, .27 - .10 * k), (.11, -.99, .135 + .03 * (1 - down)), 44 + 10 * k, P + Vector((0, .02, .03)), 1.8)
    return pose


def speaker():
    paint = mat("cab", OR, .8, 0, Specular_IOR_Level=.04)[0]; rub = mat("rub", (.012, .012, .013, 1), .38)[0]; st = mat("ring", (.05, .05, .055, 1), .25, 1)[0]
    m, nt, p = mat("cone", (.016, .016, .018, 1), .55, 0, Specular_IOR_Level=.6); N, L = nt.nodes, nt.links; n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 60; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .35; b.inputs["Distance"].default_value = .01; L.new(n.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"])
    # cabinet front with a hole, ring, surround (moves by half), cone and cap (move)
    lathe("cab", [(1.24, -.2), (1.24, 0), (1.26, .012), (9, .012)], paint, 200)
    lathe("ring", [(1.12, -.1), (1.12, .035), (1.14, .05), (1.33, .05), (1.355, .035), (1.355, .0)], st, 200)
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4; M.primitive_cylinder_add(radius=.036, depth=.03, location=(1.235 * math.cos(a), 1.235 * math.sin(a), .062), vertices=6); bpy.context.object.data.materials.append(mat("s%d" % i, (.7, .7, .72, 1), .25, 1)[0])
    sur = lathe("sur", [(.9 + .22 * i / 16, .085 * math.sin(math.pi * i / 16) - .005) for i in range(17)], rub, 200)
    cone = lathe("cone", [(.92, -.005), (.905, -.012)] + [(.9 - .56 * i / 20, -.02 - .34 * (i / 20) ** .82) for i in range(21)], m, 200); cap = lathe("cap", [(.36, -.36)] + [(.35 * math.cos(a), -.35 + .15 * math.sin(a)) for a in [math.pi / 2 * i / 16 for i in range(17)]], mat("cap", (.02, .02, .022, 1), .22, 0, Coat_Weight=.5)[0], 160)
    base = [list(v.co) for v in sur.data.vertices]; r = .235; bl = ball(r); rest = -.2 + r
    dust = [mesh("d%d" % i, [(-1, 0, -.4), (1, 0, -.5), (0, .9, .5), (0, -.5, .8)], [(0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)], mat("dst", WT, .9)[0] if i == 0 else D.materials["dst"], False) for i in range(70)]; import random; rn = random.Random(4); dp = [(rn.uniform(.36, .88), rn.uniform(0, 6.283), rn.uniform(.35, 1.1), rn.uniform(.004, .011), rn.uniform(-.25, .25)) for _ in dust]
    light((-2.6, 1.8, 2.2), (0, 0, 0), 1.4, 78, (1, .95, .9)); light((2.6, -1.4, 1.3), (0, 0, 0), .8, 30, (1, .8, .65)); light((.3, 3.2, 1.0), (0, 0, .3), 2.4, 38, (1, .9, .85), .5); plane(50, (0, 7.5, 3), mat("back", OR, .9, 0, Specular_IOR_Level=0)[0], (math.radians(90), 0, 0)); light((0, 4.5, 4), (0, 7.5, 1.5), 3, 260)
    T0 = CUT[1]; C = [T0 + .3, T0 + .9, T0 + 1.5, T0 + 2.1]     # contacts: 2.7 3.3 3.9 4.5
    def kick(t): return sum(-.03 * math.exp(-((t - c + .05) / .03) ** 2) + (.09 if i < 3 else .12) * math.exp(-(t - c) * 11) * math.cos((t - c) * 24) * (1 if t >= c else 0) for i, c in enumerate(C))
    def pose(t):
        k = kick(t); cone.location.z = cap.location.z = k
        for v, q in zip(sur.data.vertices, base): v.co.z = q[2] + k * cl((1.12 - math.hypot(q[0], q[1])) / .22)
        sur.data.update()
        if t < C[0]: z = rest + 3.2 * (1 - ((t - T0 + .55) / .85) ** 2) if t < C[0] else rest
        elif t < C[1]: z = rest + hop(t, C[0], C[1], .62)
        elif t < C[2]: z = rest + hop(t, C[1], C[2], .8)
        elif t < C[3]: z = rest + hop(t, C[2], C[3], 1.0)
        else: z = rest + (t - C[3]) * 7.6 - (t - C[3]) ** 2 * 3
        near = min(abs(t - c) for c in C); sq = .16 * math.exp(-(near / .028) ** 2); bl.scale = (r * (1 + sq * .6), r * (1 + sq * .6), r * (1 - sq)); bl.location = (.02 * math.sin(t * 5), -.015, max(z, rest + kick(t) * (near < .02)) - sq * r); bl.rotation_euler = (t * 3.1 + .6, t * 2.2, .4)
        for o, (rr, a, v, s, sp) in zip(dust, dp):
            c = max([x for x in C if x <= t], default=None); lift = 0 if c is None else max(0, v * 2.4 * (t - c) - 4.6 * (t - c) ** 2)
            zb = -.02 - .34 * cl((.9 - rr) / .56) ** .82; o.location = (rr * math.cos(a), rr * math.sin(a), zb + .012 + lift + (k if lift == 0 else 0)); o.scale = (s, s, s); o.rotation_euler = (t * 9 * sp * (lift > 0), a, a * 3)
        u = ss((t - T0) / 2.4); a = -1.25 + .42 * u; cam((3.05 * math.cos(a) * (1 - .1 * u), 3.05 * math.sin(a) * (1 - .1 * u), 2.15 - .5 * u), (0, 0, .24 + .1 * u), 33, (0, 0, max(.1, min(1.0, bl.location.z))), 3.2, .05 * math.sin(t * 2))
    return pose


def letters():
    word = "HEADLINERS"; ink = mat("let", (.010, .010, .011, 1), .22, 0, Coat_Weight=.7, Coat_Roughness=.08)[0]; H = 2.55
    wall = mat("wall", OR, .95, 0, Specular_IOR_Level=0)[0]; plane(60, (0, 0, 0), mat("floor", (.9, .08, .004, 1), .16, 0, Coat_Weight=.4)[0]); plane(60, (0, 7, 0), wall, (math.radians(90), 0, 0))
    L_, x = [], 0
    for ch in word:
        o = text(ch, ink, 1, .17, bev=.012); bpy.context.view_layer.objects.active = o; o.select_set(True); O.convert(target="MESH"); o.select_set(False); vs = o.data.vertices; x0, x1, y0, y1 = min(v.co.x for v in vs), max(v.co.x for v in vs), min(v.co.y for v in vs), max(v.co.y for v in vs)
        w = (x1 - x0) * .92
        for v in vs: v.co = ((v.co.x - x0) * .92 - w / 2, -v.co.z, (v.co.y - y0) / (y1 - y0))
        o.data.update(); L_.append([o, x + w / 2, w]); x += w + .055
    W_ = x - .055
    for l in L_: l[1] -= W_ / 2; l[0].location.x = l[1]
    T0 = CUT[2]; C = [T0 + .3 * i for i in range(10)]; r = .19; bl = ball(r); low = .42
    def top(i, t):
        h = H * LV[i]; d = t - C[i]
        if d < 0: return low * (1 + .10 * math.sin(t * 9 + i * 1.9)) if d < -.05 else low
        return low + (h - low) * (1 - math.exp(-d * 13) * math.cos(d * 17))
    light((-4.5, -4.5, 5), (0, 0, 1), 2.5, 330); light((4.5, -2.5, 2.2), (0, 0, 1), 1.2, 110, (1, .85, .7)); light((0, 4.2, 7), (0, 7, 2), 5, 420, (1, .9, .8)); light((0, 2.6, 4.6), (0, 0, 1), 6, 170, (1, .9, .8), .6).visible_glossy = False
    def pose(t):
        for i, l in enumerate(L_): l[0].scale.z = top(i, t)
        i = max(0, min(9, int((t - T0 + 1e-6) / .3))); a = C[i]; by = 0
        if i < 9:
            u = (t - a) / .3; bx = L_[i][1] + (L_[i + 1][1] - L_[i][1]) * u; z = low + r + max(4 * .95 * u * (1 - u), 0); z = max(z, (top(i, t) + r * 1.02) if u < .4 else z, (low + r))
            if u >= .4: z0 = top(i, a + .12) + r * 1.02; z = max(z, z0 + (low + r - z0) * ((u - .4) / .6) ** 2 + .5 * 4 * ((u - .4) / .6) * (1 - (u - .4) / .6) * .55)
        else: d = t - a; bx = L_[9][1] - d * .9; by = -max(0, d - .1) * 4.2; z = max(top(9, t) + r if d < .16 else 0, low + r + 9 * d - 2.2 * d * d)
        bl.location = (bx, by, z); bl.rotation_euler = (.5, t * 9, .3)
        k = ss((t - T0 - 1.35) / 1.6); f = cl((t - T0) / 2.7); tx = L_[0][1] + (L_[9][1] - L_[0][1]) * f; d = 3.5 + 3.0 * k
        cam((tx * (1 - k) - .9 * (1 - k), -d, .75 + .75 * k), (tx * (1 - k), 0, 1.35 + .1 * k), 40, (tx * (1 - k), -.1, 1.2), 2.8 if k < .5 else 8)
    return pose


def record():
    R = 1.5; rec = vinyl(R); plane(60, (0, 0, -.02), mat("table", OR, .9, 0, Specular_IOR_Level=0)[0]); r = .185; bl = ball(r); T0 = CUT[3]; C = [T0 + .3, T0 + .9, T0 + 1.2, T0 + 1.35]
    light((-2.4, 2.6, 3.2), (0, 0, 0), 2.2, 130); light((3.4, .8, 1.6), (0, 0, 0), .9, 48, (1, .85, .7)); light((0, -3.2, 3.4), (0, 0, 0), 3, 60, (1, .95, .9))
    def pose(t):
        e = cl((t - T0) / 2.6); ro = 5.6 * (1 - e) ** 2.2; rec.rotation_euler = (0, 0, ro); g = r + .0145 * R
        z = g + 3.4 * (1 - ((t - T0 + .6) / .9) ** 2) if t < C[0] else g + hop(t, C[0], C[1], .7) if t < C[1] else g + hop(t, C[1], C[2], .2) if t < C[2] else g + hop(t, C[2], C[3], .045) if t < C[3] else g
        n = min(abs(t - C[0]), 1.6 * abs(t - C[1])); sq = .14 * math.exp(-(n / .03) ** 2); bl.location = (0, 0, z + .012 - sq * r); bl.scale = (r * (1 + sq * .6), r * (1 + sq * .6), r * (1 - sq)); bl.rotation_euler = (1.1, .5, ro)
        k = ss((t - T0) / 2.6); cam((0, -1.5 + .35 * k, 3.7 + .55 * k), (0, .1 + .60 * k, .0), 33, (0, 0, .15), 5)
    return pose


SHOTS = [needle, speaker, letters, record]
if __name__ == "__main__":
    a, z = int(sys.argv[1]), int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1; cur = None; import time
    for f in range(a, z + 1, st):
        fn = f"{OUT}/{f:04d}.png"
        if os.path.exists(fn): continue
        n = max(i for i in range(4) if f / FPS >= CUT[i] - 1e-6)
        if n != cur:
            start(n); pose = SHOTS[n](); cur = n
            bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(lambda s, dg=None, p=pose: p(max(CUT[cur], min(CUT[cur + 1] - .001, (s.frame_current + s.frame_subframe) / FPS))))
        q = time.time(); s = bpy.context.scene; s.frame_set(f); s.render.filepath = fn; bpy.ops.render.render(write_still=True); print("F", f, f"{time.time() - q:.1f}s", flush=True)
