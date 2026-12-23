# -*- coding: utf-8 -*-
"""URBAN PLAYGROUND IN 3D: the owner's club, built from their footage (brand/club-3d/ref) on the map they confirmed on
23 Dec 2026 (ops/club-map.py: x right, y towards the palms, metres). Signs: ops/club3d-signs.mjs.
  W=960 SPP=24 OUT=dir $SP/bv/bin/python ops/club3d.py day|night <view> [view...]      views: VIEWS below
A film imports build(night) and moves CAM itself."""
import importlib.util, math, os, random, sys, time
import bpy
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX = HERE + "/brand/club-3d/tex/"
_s = importlib.util.spec_from_file_location("f3", HERE + "/ops/headliners-film3d.py"); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
D, mat, mesh = bpy.data, X.mat, X.mesh; RN = random.Random(11); MT = {}
srgb = lambda h: tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)


def link(o): bpy.context.collection.objects.link(o); return o
def boxes(name, bs, m):
    """Many boxes as one mesh. Each: (centre, size, rotation about z)."""
    v, f = [], []
    for c, d, a in bs:
        n = len(v); q = Matrix.Rotation(a, 3, "Z") if not isinstance(a, Matrix) else a
        for sx in (-.5, .5):
            for sy in (-.5, .5):
                for sz in (-.5, .5): v.append(tuple(Vector(c) + q @ Vector((sx * d[0], sy * d[1], sz * d[2]))))
        f += [tuple(n + i for i in q_) for q_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    return mesh(name, v, f, m, False)
def beam(a, b, w):
    a, b = Vector(a), Vector(b); d = b - a; return ((a + b) / 2, (w, w, d.length + w * .6), d.to_track_quat("Z", "Y").to_matrix())
def quad(name, p, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    o = mesh(name, p, [(0, 1, 2, 3)], m, False); l = o.data.uv_layers.new()
    for i, u in enumerate(uv): l.data[i].uv = u
    return o
def flat(name, x, y, w, h, z, m): return quad(name, [(x, y, z), (x + w, y, z), (x + w, y + h, z), (x, y + h, z)], m)


def noise(m, scale, amt, bump=0, detail=4):
    """Break a flat colour up a little, and give it a grain."""
    nt = m.node_tree; N, L = nt.nodes, nt.links; p = N["Principled BSDF"]; c = p.inputs["Base Color"].default_value[:]; t = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; L.new(t.outputs["Object"], n.inputs[0])
    r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1 - amt; r.inputs[4].default_value = 1 + amt; L.new(n.outputs[0], r.inputs[0])
    h = N.new("ShaderNodeHueSaturation"); h.inputs["Color"].default_value = c; L.new(r.outputs[0], h.inputs["Value"]); L.new(h.outputs[0], p.inputs["Base Color"])
    if bump: g = N.new("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = bump; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .5; b.inputs["Distance"].default_value = .01; L.new(t.outputs["Object"], g.inputs[0]); L.new(g.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"])
    return m
def tiles(n, c1, c2, w, h, off, mortar, checker=False, rough=.85):
    m, nt, p = mat(n, c1, rough); N, L = nt.nodes, nt.links; t = N.new("ShaderNodeTexCoord"); b = N.new("ShaderNodeTexBrick"); b.offset = off; b.inputs["Scale"].default_value = 1; b.inputs["Brick Width"].default_value = w; b.inputs["Row Height"].default_value = h; b.inputs["Mortar Size"].default_value = .006; b.inputs["Color1"].default_value = c1; b.inputs["Color2"].default_value = c2; b.inputs["Mortar"].default_value = mortar; L.new(t.outputs["Object"], b.inputs[0])
    if checker: k = N.new("ShaderNodeTexChecker"); k.inputs["Scale"].default_value = 1 / w; k.inputs[1].default_value = c1; k.inputs[2].default_value = c2; L.new(t.outputs["Object"], k.inputs[0]); L.new(k.outputs[0], b.inputs["Color1"]); L.new(k.outputs[0], b.inputs["Color2"])
    L.new(b.outputs[0], p.inputs["Base Color"]); return m
def wire(n, cell, th, col):
    """Welded mesh fence: square holes in a sheet, by shader."""
    m, nt, p = mat(n, col, .5, .3); N, L = nt.nodes, nt.links; u = N.new("ShaderNodeUVMap"); s = N.new("ShaderNodeSeparateXYZ"); L.new(u.outputs[0], s.inputs[0]); hs = []
    for i in (0, 1): a = N.new("ShaderNodeMath"); a.operation = "PINGPONG"; a.inputs[1].default_value = cell / 2; L.new(s.outputs[i], a.inputs[0]); b = N.new("ShaderNodeMath"); b.operation = "LESS_THAN"; b.inputs[1].default_value = th / 2; L.new(a.outputs[0], b.inputs[0]); hs.append(b)
    x = N.new("ShaderNodeMath"); x.operation = "MAXIMUM"; L.new(hs[0].outputs[0], x.inputs[0]); L.new(hs[1].outputs[0], x.inputs[1]); L.new(x.outputs[0], p.inputs["Alpha"]); return m
def picture(n, path, alpha=False, glow=0):
    m, nt, p = mat(n, (1, 1, 1, 1), .7); t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(path, check_existing=True); nt.links.new(t.outputs[0], p.inputs["Base Color"])
    if alpha: nt.links.new(t.outputs[1], p.inputs["Alpha"])
    if glow: nt.links.new(t.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
    return m
def emit(n, col, k): return mat(n, (0, 0, 0, 1), .5, 0, Emission_Color=col, Emission_Strength=k)[0]


def materials(night):
    g = lambda n, h, r=.6, me=0, **k: MT.__setitem__(n, mat(n, srgb(h), r, me, **k)[0])
    g("steel", "191b20", .38, .4); g("orange", "d8492a", .42); g("white", "e9ebee", .8); g("tape", "f3f4f6", .7); g("concrete", "aca79c", .9); g("bluewall", "1c4fb0", .6); g("plastic", "eef0f2", .35); g("cushion", "e2562f", .8); g("darkglass", "0c1014", .06, 0, Specular_IOR_Level=.8); g("trunk", "7a6148", .95); g("leaf", "4d6b32", .7); g("bush", "3d5a2a", .8); g("bin", "78aedd", .5)
    MT["blue"] = noise(mat("blue", srgb("1d60bd"), .9)[0], .6, .24, 60, 9); MT["blue2"] = noise(mat("blue2", srgb("1a56b4"), .92)[0], .9, .22, 70, 9); MT["red"] = noise(mat("red", srgb("943a32"), .92)[0], .9, .22, 70, 9)
    MT["green"] = noise(mat("green", srgb("2f5a2c"), .95)[0], .8, .18, 90); MT["cream"] = noise(mat("cream", srgb("e6dcc4"), .9)[0], .4, .05); MT["yellow"] = noise(mat("yellow", srgb("e9cd84"), .9)[0], .4, .05); MT["pale"] = noise(mat("pale", srgb("dcd9d2"), .9)[0], .3, .05); MT["ground"] = noise(mat("ground", srgb("9c9080"), .95)[0], .1, .1)
    MT["check"] = tiles("check", srgb("cfc6b8"), srgb("c98d84"), .4, .4, 0, srgb("8f867a"), True); MT["paver"] = tiles("paver", srgb("a79f91"), srgb("958d80"), .22, .11, .5, srgb("6f685e")); MT["redpaver"] = tiles("redpaver", srgb("8d5a52"), srgb("7c4d46"), .22, .11, .5, srgb("5a413c"))
    MT["wire"] = wire("wire", .05, .006, srgb("20232a")); MT["net"] = wire("net", .045, .005, srgb("0c0d10"))
    m, nt, p = mat("glass", (1, 1, 1, 1), .0); nt.nodes.clear(); N, L = nt.nodes, nt.links; o = N.new("ShaderNodeOutputMaterial"); t = N.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (.90, .96, .94, 1); gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .015; fr = N.new("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.45; mx = N.new("ShaderNodeMixShader"); L.new(fr.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); MT["glass"] = m
    MT["led"] = emit("led", (.93, .97, 1, 1), 7) if night else mat("led", srgb("50565e"), .3)[0]
    MT["win_on"] = emit("won", (1, .62, .25, 1), 1.6) if night else MT["darkglass"]; MT["inside"] = emit("inside", (.9, .95, 1, 1), 1.1) if night else MT["darkglass"]
    MT["letters"] = emit("letters", (1, .98, .94, 1), 3.2) if night else mat("letters", srgb("f4f1ea"), .5)[0]; MT["dots"] = emit("dots", (1, .12, .03, 1), 3.0) if night else mat("dots", srgb("e2502c"), .5)[0]


LIGHTS = []
def court(x, y, rot, floor, n, banner):
    """A 20 x 10 court, its long side along local x. `banner` = the end that carries it (0 = local x 0, 1 = local x 20)."""
    T = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rot, 4, "Z"); made = []; add = lambda o: made.append(o) or o
    add(flat("floor%d" % n, 0, 0, 20, 10, .03, MT[floor])); z = .036; w = .05
    for q in ((3.05 - w, 0, w, 10), (16.95, 0, w, 10), (3.05, 5 - w / 2, 13.9, w)): add(flat("line", *q, z, MT["tape"]))
    P = .09; S, G, W, U = [], [], [], []                                                       # posts and rails, glass, wire
    post = lambda a, b, h: S.append(((a, b, h / 2), (P, P, h), 0)); rail = lambda a, b, c, d, h, t=.06: S.append((((a + c) / 2, (b + d) / 2, h), (abs(c - a) + t, abs(d - b) + t, t), 0))
    for a in (0, 20):
        for b in (0, 10): post(a, b, 4.0)
        for b in (2, 4, 6, 8): S.append(((a, b, 3.5), (.05, .05, 1), 0)); S += [((a, b, h), (.05, .09, .05), 0) for h in (.5, 1.5, 2.5)]
        rail(a, 0, a, 10, 3.0); rail(a, 0, a, 10, 4.0); rail(a, 0, a, 10, .06); G.append((a, 0, a, 10, .06, 3)); W.append((a, 0, a, 10, 3, 4))
    for b in (0, 10):
        for a, h in ((2, 3.0), (4, 3.0), (6, 3), (8, 3), (9.2, 3), (10.8, 3), (12, 3), (14, 3), (16, 3.0), (18, 3.0)):
            if a in (2, 18): S += [((a, b, q), (.09, .05, .05), 0) for q in (.5, 1.5, 2.5)]
            elif a not in (4, 16): post(a, b, h)
        rail(0, b, 20, b, 3.0); rail(0, b, 9.2, b, .06); rail(10.8, b, 20, b, .06); G += [(0, b, 4, b, .06, 3), (16, b, 20, b, .06, 3)]
        for c, d in ((4, 9.2), (10.8, 16)): W.append((c, b, d, b, .06, 3)); rail(c, b, d, b, 1.05, .045); rail(c, b, d, b, 2.05, .045)
        W.append((9.2, b, 10.8, b, 2.1, 3)); rail(9.2, b, 10.8, b, 2.1, .045)
        W += [(0, b, 2, b, 3, 4), (18, b, 20, b, 3, 4)]; [rail(c, b, d, b, 4.0) for c, d in ((0, 2), (18, 20))]; [post(c, b, 4) for c in (2, 18)] if False else S.extend([((c, b, 3.5), (.05, .05, 1), 0) for c in (2, 18)])
        # the bent orange light poles, one where glass meets mesh
        out = -1 if b == 0 else 1
        for a in (4, 16):
            pts = [(a, b + out * .1, 0), (a, b + out * .1, 4.3), (a, b + out * .95, 5.9), (a, b + out * .35, 6.9)]; add(boxes("pole", [beam(p, q, .13) for p, q in zip(pts, pts[1:])] + [((a, b + out * .1, .06), (.34, .34, .03), 0), ((a, b + out * .35, 6.93), (1.15, .08, .08), 0)], MT["orange"]))
            for k in (-.36, .36):
                tilt = Matrix.Rotation(out * .42, 3, "X"); add(boxes("lamp", [((a + k, b + out * .2, 7.02), (.6, .46, .07), tilt)], MT["steel"])); add(boxes("face", [(Vector((a + k, b + out * .2, 7.02)) - tilt @ Vector((0, 0, .04)), (.52, .38, .012), tilt)], MT["led"]))
            LIGHTS.append((T @ Vector((a, b + out * .1, 6.88)), T @ Vector((a + (1.5 if a < 10 else -1.5), 5, 0))))
    add(boxes("frame%d" % n, S, MT["steel"]))
    for nm, L_, m in (("glass", G, "glass"), ("wire", W, "wire")):
        for a, b, c, d, h0, h1 in L_: L = math.hypot(c - a, d - b); add(quad(nm, [(a, b, h0), (c, d, h0), (c, d, h1), (a, b, h1)], MT[m], ((0, h0), (L, h0), (L, h1), (0, h1))))
    v = [(10, 10 * i / 24, .04) for i in range(25)] + [(10, 10 * i / 24, .92 - .04 * math.sin(math.pi * i / 24)) for i in range(25)]; o = add(mesh("net", v, [(i, i + 1, i + 26, i + 25) for i in range(24)], MT["net"], False)); l = o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices: q = o.data.vertices[o.data.loops[li].vertex_index].co; l.data[li].uv = (q.y, q.z)
    add(boxes("band", [((10, 10 * (i + .5) / 24, .90 - .04 * math.sin(math.pi * (i + .5) / 24)), (.03, 10 / 24 + .01, .06), 0) for i in range(24)] + [((10, b, .5), (.19, .19, 1.0), 0) for b in (.02, 9.98)] + [((10, 5, .45), (.012, .05, .85), 0)], MT["tape"]))
    # banner over one end, the court's name round the corner, the decal on the glass (facing out)
    e = 20 if banner else 0; o_ = .07 if banner else -.07; pic = lambda nm, p, k, a=False: add(quad(nm, p, MT.setdefault(k, picture(k, TEX + k + ".png", a)))); u, v_ = ((0, 10) if banner else (10, 0)); pic("ban", [(e + o_, u, 2.98), (e + o_, v_, 2.98), (e + o_, v_, 4.08), (e + o_, u, 4.08)], "banner")
    for b, s_ in ((0, -1), (10, 1)):
        a0, a1 = (17.7, 20) if banner else (0, 2.3); a0, a1 = (a0, a1) if s_ < 0 else (a1, a0); pic("nm", [(a0, b + s_ * .07, 2.98), (a1, b + s_ * .07, 2.98), (a1, b + s_ * .07, 4.08), (a0, b + s_ * .07, 4.08)], "court%d" % n)
        c0 = (16.6 if banner else 1.4); c0, c1 = (c0, c0 + 2.0) if s_ < 0 else (c0 + 2.0, c0); pic("dc", [(c0, b + s_ * .02, 1.05), (c1, b + s_ * .02, 1.05), (c1, b + s_ * .02, 1.6), (c0, b + s_ * .02, 1.6)], "decal%d" % n, True)
    for o in made: o.matrix_world = T @ o.matrix_world


def chair(two, plastic=False):
    """The club's lounge chair: a black cube frame with an orange sling (or the white plastic one)."""
    c = D.collections.new("ch"); W = 1.35 if two else .7; keep = lambda o: (bpy.context.collection.objects.unlink(o), c.objects.link(o))
    if plastic:
        keep(boxes("pl", [((sx * .22, sy * .22, .21), (.05, .05, .42), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((0, 0, .43), (.5, .5, .04), 0), ((0, .25, .7), (.46, .04, .52), Matrix.Rotation(-.18, 3, "X"))] + [((s * .25, 0, .62), (.05, .46, .035), 0) for s in (-1, 1)], MT["plastic"])); return c
    b = []
    for s in (-1, 1): x = s * W / 2; b += [beam((x, -.38, 0), (x, -.38, .6), .04), beam((x, .38, 0), (x, .38, .72), .04), beam((x, -.38, .6), (x, .38, .6), .04), beam((x, -.38, .02), (x, .38, .02), .04)]
    b += [beam((-W / 2, y, z), (W / 2, y, z), .04) for y, z in ((-.38, .02), (.38, .02), (-.38, .34), (.38, .72))]; keep(boxes("fr", b, MT["steel"]))
    pr = [(-.40, .36), (-.33, .40), (-.1, .32), (.12, .26), (.24, .34), (.33, .6), (.40, .82), (.44, .80), (.40, .56), (.32, .26), (.14, .15), (-.1, .21), (-.36, .28)]; n = len(pr); nx = 9; v = [((i / (nx - 1) - .5) * (W - .08), y + .015 * math.sin(i * 2.1 + k), z + .02 * math.sin(i * 1.7 + k * 1.3)) for i in range(nx) for k, (y, z) in enumerate(pr)]
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(nx - 1) for k in range(n)] + [tuple(range(n)), tuple(range((nx - 1) * n, nx * n))[::-1]]; o = mesh("cu", v, f, MT["cushion"]); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; keep(o); return c
def inst(c, x, y, z=0, a=0, k=1): o = link(D.objects.new("i", None)); o.instance_type = "COLLECTION"; o.instance_collection = c; o.location = (x, y, z); o.rotation_euler = (0, 0, a); o.scale = (k,) * 3; return o


def palm(seed):
    r = random.Random(seed); c = D.collections.new("palm"); H = 6.2; v, f = [], []; lean = r.uniform(-.5, .5)
    prof = [(.27 + .03 * (i % 2), H * i / 22) for i in range(23)]; t = X.lathe("tr", prof, MT["trunk"], 12)
    for p in t.data.vertices: p.co.x += lean * (p.co.z / H) ** 2
    for k in range(34):
        a = k * 2.39996; up = .95 - 1.55 * (k / 34); L = r.uniform(2.5, 3.2); P = Vector((lean, 0, H)); d = Vector((math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up))); pts = []
        for i in range(12): pts.append(P.copy()); P += d * L / 11; d = (d + Vector((0, 0, -.115))).normalized()
        for i in range(1, 12):
            d = (pts[i] - pts[i - 1]).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); q = .62 * math.sin(math.pi * min(1, (i + 1.2) / 12.6)) ** .7
            for sg in (-1, 1):
                for h in (0, .33, .66): b = pts[i - 1].lerp(pts[i], h); e = b + s * sg * q + d * q * .55 + Vector((0, 0, -.16 * q)); w = d * .045; n = len(v); v += [tuple(b - w), tuple(b + w), tuple(e)]; f.append((n, n + 1, n + 2))
            n = len(v); w = s * .018; v += [tuple(pts[i - 1] - w), tuple(pts[i - 1] + w), tuple(pts[i] + w), tuple(pts[i] - w)]; f.append((n, n + 1, n + 2, n + 3))
    l = mesh("lf", v, f, MT["leaf"], False)
    for o in (t, l): bpy.context.collection.objects.unlink(o); c.objects.link(o)
    return c
def tree(seed):
    r = random.Random(seed); c = D.collections.new("tree"); v, f = [], []
    for i in range(5200):
        u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); p = Vector((u.x * 2.3, u.y * 2.3, 4.0 + u.z * 2.0)) * 1.0 * (1 + .14 * math.sin(u.x * 5 + seed) * math.cos(u.z * 6)); p = Vector((0, 0, 4)) + (p - Vector((0, 0, 4))) * r.uniform(.72, 1.04); a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * .15; b = a.cross(u).normalized() * .09; n = len(v); v += [tuple(p - a), tuple(p + b), tuple(p + a), tuple(p - b)]; f.append((n, n + 1, n + 2, n + 3))
    for o in (mesh("tl", v, f, MT["bush"], False), X.lathe("tt", [(.16, 0), (.12, 3.2)], MT["trunk"], 8)): bpy.context.collection.objects.unlink(o); c.objects.link(o)
    return c


def house(x, y, w, d, h, m, floors, seed, roof=True):
    r = random.Random(seed); b = [((x + w / 2, y + d / 2, h / 2), (w, d, h), 0)]; boxes("house", b, MT[m]); boxes("cap", [((x + w / 2, y + d / 2, h + .12), (w + .4, d + .4, .28), 0)], MT["cream" if m != "cream" else "pale"]); fh = h / floors; on, off, fr = [], [], []
    for k in range(floors):
        z = fh * k + fh * .55
        for ax, L in ((0, w), (1, d)):
            n = max(1, int(L / 3.0))
            for i in range(n):
                q = (i + .5) * L / n
                for s in (0, 1):
                    c = (x + q, y + s * d + (.02 if s else -.02), z) if ax == 0 else (x + s * w + (.02 if s else -.02), y + q, z); dm = (1.05, .06, 1.5) if ax == 0 else (.06, 1.05, 1.5); (on if r.random() < .36 else off).append((c, dm, 0)); fr.append((c, (dm[0] + (.34 if ax == 0 else -.02), dm[1] + (.34 if ax else -.02), 1.84), 0))
    boxes("wf", fr, MT["pale" if m != "pale" else "white"]); on and boxes("won", on, MT["win_on"]); off and boxes("wof", off, MT["darkglass"])


def office():
    """The blue office: the sign wall leans in over a glass front, the racket sign at its corner."""
    x0, x1, y0, y1, H = 35, 46, 4.5, 11, 3.6; b = MT["bluewall"]
    boxes("of", [((x0 + .15, (y0 + y1) / 2, H / 2), (.3, y1 - y0, H), 0), ((x1 - .15, (y0 + y1) / 2, H / 2), (.3, y1 - y0, H), 0), (((x0 + x1) / 2, y1 - .17, H / 2), (x1 - x0 - .06, .3, H - .02), 0), (((x0 + x1) / 2, y0 - .02, H - .54), (x1 - x0 + .04, .34, 1.14), 0), ((x1 - 1.35, y0, H / 2 - .02), (2.72, .34, H - .06), 0), ((39.9, y0 + .08, .06), (7.2, .5, .12), 0)], b); boxes("rf", [(((x0 + x1) / 2, (y0 + y1) / 2, H - .1), (x1 - x0 - .3, y1 - y0 - .3, .1), 0)], MT["white"])
    quadp = [(x0 - .01, 0), (x0 + 1.5, 0), (x0 + 2.45, H - 1.08), (x0 - .01, H - 1.08)]; v = [(a, y0 - .17, c) for a, c in quadp] + [(a, y0 + .17, c) for a, c in quadp]; mesh("lean", v, [(0, 1, 2, 3), (4, 7, 6, 5), (1, 5, 6, 2), (0, 3, 7, 4)], b, False); boxes("trim", [beam((x0 + 1.52, y0 - .18, .05), (x0 + 2.47, y0 - .18, H - 1.1), .07)], MT["letters"])
    quad("front", [(x0 + 1.4, y0 + .08, .1), (x1 - 2.6, y0 + .08, .1), (x1 - 2.6, y0 + .08, H - 1.1), (x0 + 1.4, y0 + .08, H - 1.1)], MT["glass"]); boxes("mull", [((a, y0 + .06, 1.25), (.05, .05, 2.4), 0) for a in (38.6, 40.0, 41.4)], MT["steel"])
    flat("ofl", x0 + .2, y0 + .2, x1 - x0 - .4, y1 - y0 - .4, .1, MT["pale"]); boxes("desk", [((x0 + 3.2, y0 + 1.6, .6), (1.9, .7, 1.0), .25)], MT["white"]); boxes("desk2", [((x0 + 3.1, y0 + 1.24, .72), (.9, .03, .6), .25)], MT["bluewall"]); boxes("shelf", [((x0 + 5.5, y1 - .6, 1.1), (4, .4, 2), 0)], MT["concrete"])
    # the sign
    cx, cz, k = x0 + 1.25, H - .62, .0118; ov = lambda sc, z0: [(cx + (px - 60) * k * sc, y0 + z0, cz - (py - 71) * k * sc) for px, py in P_]; P_ = []
    for a, c1, c2, e in (((60, 14), (93, 14), (108, 42), (107, 72)), ((107, 72), (106, 104), (84, 128), (60, 128)), ((60, 128), (36, 128), (14, 104), (13, 72)), ((13, 72), (12, 42), (27, 14), (60, 14))):
        for i in range(14): t = i / 14; P_.append(tuple((1 - t) ** 3 * a[j] + 3 * (1 - t) ** 2 * t * c1[j] + 3 * (1 - t) * t * t * c2[j] + t ** 3 * e[j] for j in (0, 1)))
    n = len(P_); y = -.30
    for a, b_, yy, m in ((1.0, .80, y, "letters"), (1.10, 1.0, y + .02, "dots")): v = ov(a, yy) + ov(b_, yy) + ov(a, -.17); mesh("ring", v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(i, 2 * n + i, 2 * n + (i + 1) % n, (i + 1) % n) for i in range(n)], MT[m], False)
    for px, py, r in [(a, b_, 5.8) for a, b_ in ((40, 52), (80, 52), (40, 66), (53.5, 66), (67, 66), (80, 66), (40, 79.5), (53.5, 79.5), (67, 79.5), (80, 79.5), (53.5, 93), (67, 93))] + [(24, 34, 13)]: bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r * k, depth=.08, location=(cx + (px - 60) * k, y0 + (y - .06 if r > 10 else -.21), cz - (py - 71) * k), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(MT["dots"])
    X.FONT = D.fonts.load(TEX + "sign.ttf")
    for s, z in (("URBAN", H - .35), ("PLAY GROUND", H - .80)): o = X.text(s, MT["letters"], .50, .035, (x0 + 2.35, y0 - .22, z)); o.data.align_x = "LEFT"; o.rotation_euler = (math.pi / 2, 0, 0)


def build(night=True):
    X.start(0); s = bpy.context.scene; X.CAM.data.clip_end = 400; X.CAM.data.clip_start = .05; s.cycles.max_bounces = 12; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 3; s.cycles.transparent_max_bounces = 48; s.cycles.sample_clamp_indirect = 4; materials(night); LIGHTS.clear()
    w = s.world; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground"); nt.links.new(bg.outputs[0], o.inputs[0])
    if night:
        tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.30, .085, .055, 1); e[1].position = .55; e[1].color = (.006, .010, .040, 1); q = e.new(.10); q.color = (.10, .045, .085, 1); q = e.new(.24); q.color = (.022, .026, .095, 1); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55
    else:
        sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = "NISHITA"; sk.sun_elevation = math.radians(20); sk.sun_rotation = math.radians(150); sk.sun_disc = False; nt.links.new(sk.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .16; l = D.lights.new("sun", "SUN"); l.energy = 3.6; l.color = (1, .86, .70); l.angle = .009; q = link(D.objects.new("sun", l)); q.rotation_euler = Vector((.62, .62, -.42)).to_track_quat("-Z", "Y").to_euler()
    s.view_settings.exposure = 0
    # ground
    flat("land", -90, -80, 260, 260, -.03, MT["ground"]); flat("site", 4, 3, 54, 37, 0, MT["blue"]); flat("park", 4, -14, 60, 19.2, .008, MT["paver"]); flat("blue3", 15, -1, 3.2, 8, .012, MT["blue"]); flat("park2", 18.2, 3, 14.2, 11, .010, MT["paver"]); flat("rp", 33, -4, 16, 8.0, .013, MT["redpaver"]); flat("rp2", 18.2, -4, 5, 8, .013, MT["redpaver"]); flat("chk", 18.2, 14, 12.6, 12, .014, MT["check"])
    for i in range(4): flat("bay", 34.5 + i * 3.4, -3.6, .09, 6.6, .018, MT["tape"])
    boxes("kerb", [((33.2, 9.2, .12), (5.6, .22, .3), .0), ((30.4, 10.2, .12), (.2, 2.2, .3), 0), ((33.2, 11.2, .12), (5.6, .22, .3), 0)], MT["concrete"])
    court(15, 6, math.pi / 2, "red", 1, 0); court(11, 27.2, 0, "red", 2, 1); court(34, 27.2, 0, "blue2", 3, 0); court(34, 14, 0, "blue2", 4, 0)
    # turf walls with their posts
    boxes("turf", [((31, 38.1, 1.5), (55, .12, 3.0), 0), ((56.2, 25, 1.5), (.12, 26.5, 3.0), 0), ((4.1, 28, 1.5), (.12, 20, 3.0), 0)], MT["green"])
    cs = [chair(False), chair(True), chair(False, True)]; pals = [palm(i) for i in range(4)]; tr = [tree(i) for i in range(2)]
    for x, y, a in ((19.4, 16.4, 2.2), (19.6, 23.4, .9), (28.4, 17.2, -1.9), (28.6, 22.4, -1.2), (23.4, 24.4, .1), (31.8, 20.2, -1.57)):
        R = lambda dx, dy: (x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)); inst(cs[1], *R(0, .75), .014, a); inst(cs[0], *R(-1.25, -.2), .014, a + 1.35); inst(cs[0], *R(1.25, -.2), .014, a - 1.35); boxes("tb", [((*R(0, -.3), .36), (.8, .45, .03), a)] + [((*R(p, q), .18), (.03, .03, .36), a) for p in (-.36, .36) for q in (-.48, -.12)], MT["steel"])
    for x, y, a in ((26.6, 15.4, 2.6), (32.6, 11.9, 3.0), (21, 25.2, .4)): inst(cs[2], x, y, .014, a)
    for i in range(12): inst(pals[i % 4], 4 + i * 2.9 + RN.uniform(-.8, .8), 41.2 + RN.uniform(-.6, 2.6), 0, RN.uniform(0, 6), RN.uniform(.82, 1.12))
    for x, y, k in ((59.5, 33, 1.15), (60, 11, 1.0), (59, 37.5, 1.25), (60.5, 29.5, .9), (37, 41.5, 1.15), (41.5, 42.5, 1.3), (47, 41.3, 1.05), (52.5, 42.5, 1.25)): inst(tr[int(x) % 2], x, y, 0, x, k)
    for i in range(7): inst(tr[i % 2], 30.8 + i * .75, 10.2 + RN.uniform(-.3, .3), -.42, i, .16)
    office(); house(-14, 4, 16, 34, 15.5, "pale", 5, 3); house(63, 14, 13, 14, 10.5, "yellow", 3, 5); house(66, 32, 12, 12, 7.5, "cream", 2, 6); house(66, -4, 12, 12, 7, "white", 2, 7); house(80, 20, 16, 18, 9, "pale", 2, 8); house(24, 56, 16, 12, 7.4, "cream", 2, 9); house(46, 58, 14, 12, 8, "pale", 2, 10); house(82, 44, 14, 14, 8, "white", 2, 12)
    boxes("bin", [((32.6, 27.6, .5), (.55, .55, 1.0), 0), ((15.8, 6.4, .5), (.55, .55, 1.0), 0)], MT["bin"])
    if night:
        for p, t in LIGHTS: X.light(p, t, 1.1, 330, (.92, .96, 1), .4)
        for a, b, c in ((23.5, 20, 46), (24, 9, 30)): X.light((a, b, 7.5), (a, b, 0), 9, c * 6, (1, .74, .50), 7)      # the warm spill over the seats
        X.light((39.5, 2.2, 5.2), (39.5, 4.4, 2.0), 7, 90, (1, .86, .72), .5)                                       # on the sign wall
        l = X.light((40.5, 7.8, 3.3), (40.5, 7.8, 0), 5, 150, (1, .95, .88), 3)
    return s


VIEWS = {  # eye, target, lens, portrait?
    "match": ((10.6, 1.9, 7.2), (23.0, 17.2, -.6), 19, 2),
    "roof": ((9.5, -5.5, 8.6), (30, 24, 0.2), 22, 0), "plaza": ((19.5, 12.4, 1.65), (39, 20.5, 1.9), 22, 0), "front": ((33.0, -6.2, 1.8), (38.5, 12, 2.6), 24, 0), "court4": ((35.2, 19, 1.5), (54, 19.2, 1.5), 20, 0), "court1": ((9.0, 8.0, 1.6), (13, 34, 1.6), 20, 0), "air": ((66, -20, 38), (29, 21, 0), 30, 0), "story": ((24.5, 8.6, 2.1), (40.0, 22.5, 3.6), 20, 1)}
if __name__ == "__main__":
    night = sys.argv[1] == "night"; t = time.time(); s = build(night); print("built", round(time.time() - t, 1), len(D.objects), flush=True)
    for v in sys.argv[2:]:
        e, to, ln, port = VIEWS[v]; W = X.W; s.render.resolution_x, s.render.resolution_y = (W, W) if port == 2 else (W * 9 // 16, W) if port else (W, W * 9 // 16); X.cam(e, to, ln); X.CAM.data.dof.use_dof = False; s.render.filepath = f"{X.OUT}/{sys.argv[1]}-{v}.png"; t = time.time(); bpy.ops.render.render(write_still=True); print(v, round(time.time() - t, 1), flush=True)
