# -*- coding: utf-8 -*-
"""EP.07 "The Heat", TWO FUSES (owner, 22 Dec 2026, on the photo-table mock-up: "make it more interesting, not bland").
One unbroken camera move. Two burning fuses race down a corridor of the season's nights; each flame stands where that
player's REAL points put it (race.json), so the lead changes hands where it really did. They reach the vault two points
apart, and it blows.
  W=648 SPP=10 TH=1 OUT=dir $SP/bv/bin/python ops/heist-fuse3d.py <first> <last> [step]
  $SP/bv/bin/python ops/heist-fuse3d.py dump <out.json>      camera and flames per frame, for the finish (sparks, labels)"""
import importlib.util, json, math, os, random, sys, time
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("f3", HERE + "/ops/headliners-film3d.py"); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
SP, D, mat, mesh, lathe, light, text, plane, ss, cl = X.SP, bpy.data, X.mat, X.mesh, X.lathe, X.light, X.text, X.plane, X.ss, X.cl
R = json.load(open(HERE + "/brand/heist/nights/ep07/race.json")); FPS = 24; N = 336
TN = [1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 8.5]; DASH, BOOM = 10.0, 10.5      # the nights end on these seconds
K = .30; FX = .46; VY, VZ, VR = 43.2, 3.5, 1.9                          # metres a point, fuse spacing, the vault
CA, CH = (1, .20, .008), (1, .015, .13)                                   # Aamir amber, Hassan hot pink


def pchip(xs, ys):
    h = [b - a for a, b in zip(xs, xs[1:])]; d = [(b - a) / q for a, b, q in zip(ys, ys[1:], h)]; m = [d[0] * .4]
    for i in range(1, len(d)):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m.append(0 if d[i] * d[i - 1] <= 0 else (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]))
    m.append(0)
    def f(x):
        x = max(xs[0], min(xs[-1], x)); i = max(k for k in range(len(h)) if xs[k] <= x); u = (x - xs[i]) / h[i]
        return ys[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h[i] * u * (1 - u) ** 2 + ys[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * h[i] * u * u * (u - 1)
    return f


PA, PH = pchip(TN, R["aamir"]), pchip(TN, R["hassan"])
def flame(who, t):
    """Where a flame is: on its points until the last dash, then up the wall to the vault."""
    p = (PA if who == "a" else PH)(t); x = (-FX if who == "a" else FX); y = p * K
    if t > DASH: u = min(1, (t - DASH) / (BOOM - DASH)) ** 1.7; y += (VY - .15 - y) * min(1, u * 1.5); z = max(0, (u - .667) * 3) * (VZ - 1.0); return (x * (1 - .8 * max(0, (u - .5) * 2)), y, .07 + z)
    return (x, y, .07)


def mixv(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b))
def camera(t):
    """(eye, target, lens, focus distance, f-stop, roll)"""
    a, h = flame("a", min(t, DASH))[1], flame("h", min(t, DASH))[1]; av = lambda f: sum(f(t + d) for d in (-.3, -.15, 0, .15, .3)) / 5
    lo = av(lambda q: min(flame("a", min(q, DASH))[1], flame("h", min(q, DASH))[1])); hi = av(lambda q: max(flame("a", min(q, DASH))[1], flame("h", min(q, DASH))[1]))
    e0 = ((.10 - .12 * t, -1.95 + .30 * t, .34), (0, 1.2, .62), 26)                                       # the two fuse ends, close
    sw = math.sin((t - 1.5) * 1.55); e1 = ((.55 * sw, lo - 2.5, 1.12 + .12 * math.cos(t * 2.1)), (-.25 * sw, .5 * (lo + hi) + 3.6, 1.55), 24)   # the chase
    s = cl((t - 6.5) / 2); e2 = ((.95 - 1.5 * s, .5 * (lo + hi) - 2.35, .62 + .15 * s), (.10 - .1 * s, .5 * (lo + hi) + 1.6, .62 + .5 * s), 25)             # the overtake, low and near
    q = cl((t - 8.5) / 2); e3 = ((0, 34.25 + .3 * q, 1.95), (0, 43, 1.95), 23)                              # the vault
    i = 1 - (1 - cl((t - BOOM - .12) / 2.0)) ** 3; e4 = ((0, 34.55 + 7.05 * i + .05 * max(0, t - 12), 1.95 + (VZ - .1 - 1.95) * ss(i * 1.15)), (0, 47, 1.95 + (VZ + .42 - 1.95) * i), 23 + 3 * i)
    k = lambda u, v: ss((t - u) / (v - u)); e = e0
    for f, w in ((e1, k(1.35, 2.5)), (e2, k(6.2, 7.1)), (e3, k(8.0, 8.8)), (e4, 1. if t >= BOOM else 0.)): e = (mixv(e[0], f[0], w), mixv(e[1], f[1], w), e[2] + (f[2] - e[2]) * w)
    shake = .11 * math.exp(-(t - BOOM) * 3.2) if t >= BOOM else .012 * k(1.5, 2.5) * (1 - k(6.2, 7)); g = lambda n: math.sin(t * 61 + n * 2.1) * .6 + math.sin(t * 37 + n * 5) * .4
    eye = (e[0][0] + shake * g(1), e[0][1], e[0][2] + shake * g(2)); foc = 1.95 - .3 * t if t < 1.35 else 1.55 + 3.0 * k(1.35, 2.5); foc = foc + (2.2 - foc) * k(6.2, 7.1); foc = foc + (6.5 - foc) * k(8, 8.8); foc = foc + (5.6 - foc) * k(BOOM, 12)
    return eye, e[1], e[2], foc, 1.1 + 4.5 * k(1.3, 2.4) - 2.8 * k(6.2, 7.1) + 4 * k(8, 8.8), -.07 * sw * k(1.8, 2.5) * (1 - k(6.2, 7))


def glow(n, col, s, see=None):
    """A light: `see` is its strength to the eye and in reflections (so the hue holds), `s` what it throws on the room."""
    m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = tuple(col) + (1,); e.inputs[1].default_value = s
    if see: lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMix"); mx.inputs[2].default_value = see; mx.inputs[3].default_value = s; nt.links.new(lp.outputs["Is Diffuse Ray"], mx.inputs[0]); nt.links.new(mx.outputs[0], e.inputs[1])
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m, e
def box(loc, dim, m, rot=0, bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rot)); o = bpy.context.object; o.scale = dim; o.data.materials.append(m)
    if bev: bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3
    return o


def panel(path, loc, w, h, rot, k=1.0, crop=(0, 0, 1, 1), rim=None):
    """A lit poster in a black frame with a neon edge. The picture itself is never altered."""
    im = D.images.load(path, check_existing=True); m, e = glow("p" + os.path.basename(path) + str(loc), (1, 1, 1), k); nt = m.node_tree; T = nt.nodes.new("ShaderNodeTexImage"); T.image = im; nt.links.new(T.outputs[0], e.inputs[0])
    root = D.objects.new("pn", None); bpy.context.collection.objects.link(root); root.location = loc; root.rotation_euler = (0, 0, rot)
    o = mesh("pic", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m, False); l = o.data.uv_layers.new(); x0, y0, x1, y1 = crop
    for i, uv in enumerate(((x0, y0), (x1, y0), (x1, y1), (x0, y1))): l.data[i].uv = uv
    o.parent = root; b = box((0, .06, 0), (w + .12, .09, h + .12), D.materials["frame"]); b.parent = root
    if rim:
        for (x, z, a, c) in ((0, h / 2 + .075, w + .17, .022), (0, -h / 2 - .075, w + .17, .022), (-w / 2 - .075, 0, .022, h + .17), (w / 2 + .075, 0, .022, h + .17)): q = box((x, -.0, z), (a, .03, c), rim); q.parent = root
    return root


def build():
    X.start(0); s = bpy.context.scene; s.view_settings.exposure = 0; s.render.motion_blur_shutter = .4; s.cycles.max_bounces = 4; s.cycles.glossy_bounces = 3; s.cycles.diffuse_bounces = 2; s.cycles.sample_clamp_indirect = 3; X.CAM.data.clip_end = 200
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (.004, .002, .009, 1); fc = D.fonts.load(SP + "/archc.ttf"); X.FONT = fc; rn = random.Random(7)
    mat("frame", (.01, .01, .012, 1), .3, .4)
    # wet black floor with tile joints
    m, nt, p = mat("floor", (.010, .008, .014, 1), .12, 0, Specular_IOR_Level=.7); NN, L = nt.nodes, nt.links; tc = NN.new("ShaderNodeTexCoord"); ns = NN.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.1; ns.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], ns.inputs[0]); mr = NN.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .35; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .05; mr.inputs[4].default_value = .30; L.new(ns.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], p.inputs["Roughness"])
    br = NN.new("ShaderNodeTexBrick"); br.offset = 0; br.inputs["Scale"].default_value = 1; br.inputs["Mortar Size"].default_value = .012; br.inputs["Brick Width"].default_value = .8; br.inputs["Row Height"].default_value = .8; br.inputs["Color1"].default_value = br.inputs["Color2"].default_value = (1, 1, 1, 1); br.inputs["Mortar"].default_value = (0, 0, 0, 1); L.new(tc.outputs["Object"], br.inputs[0]); bp = NN.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .006; L.new(br.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], p.inputs["Normal"]); plane(120, (0, 20, 0), m)
    # side rails of light and ribs: what makes speed readable
    NE = [glow("n%d" % i, c, k, 1.5)[0] for i, (c, k) in enumerate((((1, .015, .16), 5), ((1, .17, .008), 5), ((.30, .04, .72), 6), ((1, .015, .16), 5), ((1, .17, .008), 5), ((.30, .04, .72), 6)))]
    dash = glow("dash", (.36, .08, .8), 2.2, .9)[0]; rib = mat("rib", (.03, .026, .05, 1), .35, .5)[0]
    for i in range(34):
        y = -1 + i * 1.28
        for q in (-1, 1): box((q * 3.05, y, .02), (.05, .62, .02), dash); box((q * 3.9, y + .3, 2.4), (.16, .16, 4.8), rib)
    # the nights
    for i, (ep, art, win) in enumerate(R["gates"]):
        # the owner's own artwork, as uploaded on /photos/: the champions together overhead, each one's Score card art at the side
        y = max(R["aamir"][i + 1], R["hassan"][i + 1]) * K - 2.7; e = ep.replace(".", "").lower()
        panel(f"{SP}/cp/lineup-{e}-champions.jpg", (0, y, 5.28), 3.15, 4.2, 0, 1.38, (0, 0, 1, 1), NE[i])
        for q in (-1, 1): box((q * 1.88, y + .06, 2.55), (.05, .05, 5.2), NE[i]); box((q * 1.97, y + .12, 2.6), (.12, .14, 5.3), D.materials["frame"])
        X.FONT = fc; o = text(f"{ep} WINNERS", NE[i], .36, .02, (0, y - .02, 2.88)); o.rotation_euler = (math.radians(90), 0, 0)
        for q, (nm, pid) in zip((-1, 1), win):
            panel(f"{SP}/cp/loot-{e}-{pid}.jpg", (q * 2.02, y - .75, 1.36), 1.60, 2.0, -q * .42, 1.32, (0, 0, 1, 1), NE[i]); o = text(nm.upper(), glow("nm" + ep + nm, (1, .93, .82), 1.)[0], .24, .01, (q * 1.98, y - .92, .18)); o.rotation_euler = (math.radians(90), 0, -q * .42)
    # the two of them, and their points
    NUM = []
    for q, pic, n, c, cr_ in ((-1, "loot-ep01-p_mqf8rb1i_seau4", R["aamir"][-1], CA, (.20, .22, .98, 1)), (1, "loot-ep04-p_mptqpbkf_p7qv5", R["hassan"][-1], CH, (.10, .10, 1, 1))):
        r = glow("big%d" % q, c, 6, 1.25)[0]; panel(f"{SP}/cp/{pic}.jpg", (q * 1.30, 40.2, 1.92), 1.76, 2.2, -q * .10, 1.38, cr_, r); X.FONT = fc
        o = text(str(n), r, .82, .05, (q * 1.22, 39.75, .40)); o.rotation_euler = (math.radians(90), 0, -q * .10); NUM.append(o)
    # fuses: cord ahead, burning line behind
    cord = mat("cord", (.30, .22, .14, 1), .8)[0]; F = {}; CO = []
    for w, x, c in (("a", -FX, CA), ("h", FX, CH)):
        cu = D.curves.new("cord", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .017; sp = cu.splines.new("POLY"); n = 700; sp.points.add(n - 1)
        for i in range(n): sp.points[i].co = (x + .008 * math.sin(i * .9), i / (n - 1) * (VY - .1), .02 + .004 * math.sin(i * .37), 1); sp.points[i].radius = 1 + .2 * math.sin(i * 1.9)
        o = D.objects.new("cord", cu); bpy.context.collection.objects.link(o); cu.materials.append(cord); CO.append(o)
        up = box((x * .6, VY - .12, (VZ - 1) / 2), (.034, .034, VZ - 1), cord); CO.append(up); tr = box((x, 0, .022), (.052, 1, .044), glow("tr" + w, c, 4, 1.1)[0]); ht = box((x, 0, .024), (.062, 1, .05), glow("ht" + w, mixv(c, (1, .6, .25), .3), 10, 2.2)[0]); bpy.ops.mesh.primitive_uv_sphere_add(radius=.05); cr = bpy.context.object; cr.data.materials.append(glow("cr" + w, mixv(c, (1, .8, .55), .65), 60)[0])
        l = D.lights.new("fl", "POINT"); l.color = mixv(c, (1, .55, .2), .25); l.shadow_soft_size = .06; lo = D.objects.new("fl", l); bpy.context.collection.objects.link(lo); F[w] = (tr, ht, cr, lo, x)
    # the vault wall with a real hole, the door, the gold tunnel, the letters
    wall = mat("wall", (.10, .085, .12, 1), .42, .85)[0]; st = mat("steel", (.55, .52, .56, 1), .24, 1)[0]; dk = mat("dkst", (.09, .08, .10, 1), .3, 1)[0]; seg = 96; vs, fs = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg; c_, s_ = math.cos(a), math.sin(a); k = 60 / max(abs(c_), abs(s_)); vs += [(VR * c_, 0, VR * s_), (k * c_, 0, k * s_)]
    fs = [(2 * i, 2 * i + 1, (2 * i + 3) % (2 * seg), (2 * i + 2) % (2 * seg)) for i in range(seg)]; o = mesh("wall", vs, fs, wall, False); o.location = (0, VY, VZ)
    def ring(r, t, y, m): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, location=(0, y, VZ), rotation=(math.radians(90), 0, 0), major_segments=128, minor_segments=16); o = bpy.context.object; o.data.materials.append(m); return o
    ring(VR + .12, .13, VY - .03, st); ring(VR + .36, .035, VY - .05, glow("vr", CH, 9)[0])
    for i in range(24): a = 2 * math.pi * i / 24; bpy.ops.mesh.primitive_uv_sphere_add(radius=.055, location=((VR + .12) * math.cos(a), VY - .17, VZ + (VR + .12) * math.sin(a))); bpy.context.object.data.materials.append(dk)
    door = D.objects.new("door", None); bpy.context.collection.objects.link(door)
    d1 = lathe("d1", [(0, .16), (.55, .16), (.60, .12), (1.30, .12), (1.36, .20), (VR - .10, .20), (VR - .04, .14), (VR - .04, -.25), (0, -.25)], st, 128); d1.rotation_euler = (math.radians(90), 0, 0); d1.parent = door
    wh = []
    for i in range(5): a = 2 * math.pi * i / 5; q = box((.36 * math.cos(a), -.34, .36 * math.sin(a)), (.72, .07, .07), st, 0, .02); q.rotation_euler = (0, -a, 0); q.parent = door; bpy.ops.mesh.primitive_uv_sphere_add(radius=.075, location=(.74 * math.cos(a), -.34, .74 * math.sin(a))); z = bpy.context.object; z.data.materials.append(st); z.parent = door
    for i in range(12): a = 2 * math.pi * (i + .5) / 12; q = box((1.62 * math.cos(a), -.24, 1.62 * math.sin(a)), (.34, .13, .13), dk, 0, .02); q.rotation_euler = (0, -a, 0); q.parent = door
    ow = mesh("heat", [(0, 0, 0)], [], None, False); gl = glow("leak", (1, .16, .02), 0); lk = ring(VR - .02, .035, VY - .02, gl[0])
    gold = mat("gold", (1, .50, .12, 1), .22, 1)[0]; gt = lathe("tun", [(VR, 0), (VR, 9)], mat("tun", (.16, .035, .03, 1), .30, 1)[0], 96); gt.rotation_euler = (math.radians(-90), 0, 0); gt.location = (0, VY + .02, VZ)
    for i in range(7): ring(VR - .05, .045, VY + .6 + i * 1.15, glow("tr%d" % i, ((1, .20, .01), (1, .02, .13))[i % 2], 4, .95)[0])
    bk = plane(3.7, (0, VY + 9, VZ), glow("bk", (.55, .045, .015), .8)[0], (math.radians(90), 0, 0)); X.FONT = fc; HT = []
    for ch, z, sz in (("THE", 1.02, .74), ("HEAT", .16, 1.46)): o = text(ch, mat("ltr" + ch, (1, .86, .70, 1), .3, .0, Emission_Color=(1, .80, .58, 1), Emission_Strength=.62)[0], sz, .16, (0, VY + 2.6, VZ + z), .012); o.rotation_euler = (math.radians(90), 0, 0); HT.append(o)
    for i in range(120):                                                              # what the vault is full of
        a = rn.uniform(-.75, .75); yy = VY + rn.uniform(.9, 5); lay = rn.choice((0, 0, 1, 2)); r = VR - .13 - lay * .2; b = None
        if i == 0:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=.115); base = b = bpy.context.object; bpy.ops.object.shade_smooth(); b.data.materials.append(mat("felt", (.80, .95, .02, 1), .9)[0])
        else: b = base.copy(); bpy.context.collection.objects.link(b)
        b.location = (r * math.sin(a), yy, VZ - r * math.cos(a)); b.rotation_euler = (rn.random() * 6, rn.random() * 6, 0)
    il = D.lights.new("in", "AREA"); il.size = 3; il.color = (1, .42, .14); io = D.objects.new("in", il); bpy.context.collection.objects.link(io); io.location = (0, VY + .1, VZ); io.rotation_euler = (math.radians(90), 0, 0); io.visible_camera = io.visible_glossy = False
    kl = light((0, VY - 2.6, VZ + 1.2), (0, VY + 2.6, VZ + .5), 2, 60, (1, .80, .6)); light((-3.5, VY - 3.5, 6.5), (0, VY, VZ), 1.6, 260, (1, .12, .4)); light((3.5, VY - 3.5, 6.5), (0, VY, VZ), 1.6, 200, (.42, .24, 1))

    def pose(t):
        eye, to, lens, foc, fs, roll = camera(t); X.cam(eye, to, lens, None); c = X.CAM; c.data.dof.use_dof = True; c.data.dof.focus_distance = foc; c.data.dof.aperture_fstop = fs
        if roll: c.rotation_euler.rotate_axis("Z", roll)
        for w, t0 in (("a", .5), ("h", 1.0)):
            tr, ht, cr, lo, x = F[w]; X_, Y, Z = flame(w, t); on = t >= t0 and t < BOOM; fk = .8 + .2 * math.sin(t * 47 + x * 9) * math.sin(t * 31); y = max(Y, .02); yy = min(y, VY - .15)
            tr.location.y = yy / 2; tr.scale.y = yy if on else .001; hl = min(yy, .55); ht.location.y = yy - hl / 2; ht.scale.y = hl if on else .001; tr.location.z = .022 if on or t >= BOOM else -5; ht.location.z = .024 if on else -5; cr.location = (X_, Y, Z) if on else (0, 0, -5); lo.location = (X_, Y - .04, Z + .16); lo.data.energy = (26 * fk) if on else 0
        op = t >= BOOM; dt = max(0, t - BOOM); door.location = (dt * 3.4, VY - 11.5 * dt, VZ + 1.1 * dt - 1.2 * dt * dt) if dt < 1.1 else (0, -50, -50); door.rotation_euler = (dt * 2.6, .9 * max(0, t - 8.5) ** 1.5 * (0 if op else 1) + dt * 1.2, -dt * 1.9)
        gl[1].inputs[1].default_value = 0 if op else 40 * cl((t - DASH) / .5) ** 2; lk.location.y = VY - .02 if not op else -50; il.energy = 0 if not op else 90 + 1500 * math.exp(-dt * 4); kl.data.energy = 26 if op else 0
        for o, at in zip(NUM, (8.5, 9.0)): o.hide_render = t < at; o.scale = (1 + .5 * math.exp(-max(0, t - at) * 11),) * 3
        for o in CO: o.hide_render = op
        for o in HT: o.hide_render = not op
    return pose


if __name__ == "__main__":
    if sys.argv[1] == "dump":
        X.start(0); o = []
        for f in range(N * 1):
            t = f / FPS; eye, to, lens, foc, fs, roll = camera(t); X.cam(eye, to, lens, None); X.CAM.rotation_euler.rotate_axis("Z", roll); m = X.CAM.rotation_euler.to_matrix().transposed(); o.append({"eye": list(eye), "m": [list(r) for r in m], "lens": lens, "a": flame("a", t), "h": flame("h", t), "pa": PA(t), "ph": PH(t)})
        json.dump(o, open(sys.argv[2], "w")); sys.exit()
    a, z = int(sys.argv[1]), int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1; pose = build(); bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(lambda s, dg=None: pose((s.frame_current + s.frame_subframe) / FPS))
    for f in range(a, z + 1, st):
        fn = f"{X.OUT}/{f:04d}.png"
        if os.path.exists(fn): continue
        q = time.time(); s = bpy.context.scene; s.frame_set(f); s.render.filepath = fn; bpy.ops.render.render(write_still=True); print("F", f, f"{time.time() - q:.1f}s", flush=True)
