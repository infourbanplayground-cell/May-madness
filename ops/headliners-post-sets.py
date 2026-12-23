"""HEADLINERS: what the tables and knockout posts are PHOTOGRAPHED on (owner, 23 Dec: "a bit comicy, like not real ... these posts go on
our page so it's very paramount for it to look extremely well"). Every object is built and lit in Blender, looking straight down like a
flat-lay photo, so the app can print live names on it. Positions are the post's own 416 x 740 px.
  $S/bv/bin/python ops/headliners-post-sets.py <name> <dir> [samples] [scale%]
plates: jukebox record patch oudtop floor shirt shirtshade rugtop beatbox     sprites (transparent): strip key keyon jpanel sheet sleeve padon padoff screen"""
import sys, math, bpy, numpy as np
from mathutils import Vector, Matrix
what, D = sys.argv[1:3]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 48; pct = int(sys.argv[4]) if len(sys.argv) > 4 else 100
src = open(__file__.replace("post-sets", "sets3d")).read(); kind, dst = "x", f"{D}/{what}.png"; exec(src[src.index("bpy.ops.wm.read_factory"):src.index("PART = {")])
SPR = {"strip": (110, 53), "key": (40, 40), "keyon": (40, 40), "jpanel": (160, 262), "jpanel5": (160, 172), "sheet": (200, 270), "sleeve": (200, 200), "padon": (48, 32), "padoff": (48, 32), "screen": (400, 148), "vinyl": (300, 300)}.get(what); W, H = SPR or (416, 740)
Q = 6 if SPR and W < 60 else 3 if SPR else 1080 / 416; sc.render.resolution_x, sc.render.resolution_y = round(W * Q), round(H * Q); sc.render.resolution_percentage = pct; sc.render.film_transparent = bool(SPR)
X = lambda px: (px - W / 2) / 40; Y = lambda py: (H / 2 - py) / 40
Z = 44; cam.data.type = "PERSP"; cam.location = (0, 0, Z); cam.data.sensor_fit = "VERTICAL" if H > W else "HORIZONTAL"; cam.data.angle = 2 * math.atan(max(W, H) / 80 / Z); sc.cycles.max_bounces = 7
sc.view_settings.look = "AgX - Medium High Contrast"
def shader(m): return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]
def rough(m, scale=30, lo=.3, hi=.6, bump=.12, dist=.02, stretch=(1, 1, 1)):
    """nothing real is evenly shiny: smudges in the gloss, a grain in the surface"""
    N, L, P = shader(m); g = N.new("ShaderNodeNewGeometry"); k = N.new("ShaderNodeMapping"); k.inputs["Scale"].default_value = stretch; L.new(g.outputs["Position"], k.inputs[0]); a = N.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = scale * .06; a.inputs["Detail"].default_value = 9; L.new(k.outputs[0], a.inputs["Vector"])
    r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi; L.new(a.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], P.inputs["Roughness"])
    f = N.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = scale; f.inputs["Detail"].default_value = 6; L.new(k.outputs[0], f.inputs["Vector"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = dist; L.new(f.outputs["Fac"], b.inputs["Height"]); L.new(b.outputs["Normal"], P.inputs["Normal"]); return m
def two(m, c1, scale=1.2, a=.35, b=.7, stretch=(1, 1, 1), detail=10):
    """a second colour worn into the first"""
    N, L, P = shader(m); c0 = tuple(P.inputs["Base Color"].default_value); g = N.new("ShaderNodeNewGeometry"); k = N.new("ShaderNodeMapping"); k.inputs["Scale"].default_value = stretch; L.new(g.outputs["Position"], k.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = .65; L.new(k.outputs[0], n.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = a; r.color_ramp.elements[1].position = b; r.color_ramp.elements[0].color = c0; r.color_ramp.elements[1].color = lin(c1); L.new(n.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], P.inputs["Base Color"]); return m
def grid(fn, x0, x1, y0, y1, nx, ny, m):
    x, y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); r = fn(x, y); z, keep = r if isinstance(r, tuple) else (r, None); me = bpy.data.meshes.new("g"); i = np.arange(nx * ny).reshape(ny, nx); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    if keep is not None: f = f[keep.ravel()[f].all(1)]
    me.vertices.add(nx * ny); me.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32)); me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); o = bpy.data.objects.new("g", me); sc.collection.objects.link(o); me.materials.append(m); return o
def tube(pts, r, m, smooth=True):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 10; cu.resolution_u = 24; s = cu.splines.new("BEZIER" if smooth else "POLY")
    if smooth: s.bezier_points.add(len(pts) - 1); [(setattr(b, "co", p), setattr(b, "handle_left_type", "AUTO"), setattr(b, "handle_right_type", "AUTO")) for b, p in zip(s.bezier_points, pts)]
    else: s.points.add(len(pts) - 1); [setattr(b, "co", (*p, 1)) for b, p in zip(s.points, pts)]
    cu.use_fill_caps = True; o = bpy.data.objects.new("t", cu); sc.collection.objects.link(o); cu.materials.append(m); return o
def rod(p, q, r, m, v=24): p, q = Vector(p), Vector(q); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(q - p).length, vertices=v, location=(p + q) / 2); o = bpy.context.object; o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def pb(x, y, w_, h_, z0, z1, m, r=.1, bev=None): return box(X(x + w_ / 2), Y(y + h_ / 2), w_ / 40, h_ / 40, z0, z1, m, r, None, bev)      # a slab by its px box
def new(col, r=.4, metal=0, coat=0, emit=0): M.clear(); m = mat(col, r, metal, coat, emit); M.clear(); return m
def room(key=(-9, 12, 14), e=5200, col=(1, .9, .76), size=3.2, fill=.35, sky=(.78, .76, .74), bars=True):
    """a studio: one warm window from the top left, thrown through its bars, a cool fill, a long softbox for the metal to reflect"""
    bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = fill; light("AREA", key, (0, 0, 0), e, col, size=size); light("AREA", (12, -4, 12), (0, 0, 0), e * .1, (.8, .86, 1), size=7); light("AREA", (3, 15, 9), (0, 2, 0), e * .16, (1, 1, 1), shape="RECTANGLE", size=16, size_y=1.6)
chrome = rough(new("#E8E8EC", .08, 1), 24, .05, .16, .02); steel = rough(new("#B9B9BE", .3, 1), 60, .22, .42, .05)
if SPR: bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.is_shadow_catcher = True
if what == "strip":            # a jukebox title strip: printed card in a bent metal holder
    pb(4, 4, 102, 45, 0, .12, steel, .06); pb(6.5, 6.5, 97, 40, .1, .135, two(rough(new("#F7E6C4", .8), 60, .7, .9, .1), "#E9CFA0", 1.4), .03); [pb(6.5, y, 97, 4.4, .134, .139, new("#C81E50", .7), .01, .001) for y in (7.2, 41.4)]; [tube([(X(5), Y(y), .14), (X(105), Y(y), .14)], .035, chrome) for y in (5.4, 47.6)]; room(e=2600)
elif what in ("key", "keyon"): # its push button
    on = what == "keyon"; pb(4, 4, 32, 32, 0, .1, chrome, .2, .05); m = new("#FF5200" if on else "#6A1A2E", .22, 0, .8, .8 if on else 0); pb(6.4, 6.4, 27.2, 27.2, .08, .46, m, .17, .11); room(e=2600)
elif what in ("jpanel", "jpanel5"):         # the enamel plate behind them, chrome lip
    pb(3, 3, W - 7, H - 7, 0, .1, chrome, .3, .05); pb(6, 6, W - 13, H - 13, .08, .12, rough(new("#3B0D1A", .25, 0, .9), 40, .16, .34, .03), .25, .02); [disc(X(x), Y(y), .07, .12, .17, chrome) for x in (13, W - 14) for y in (13, H - 14)]; room(e=2600)
elif what in ("padon", "padoff"):
    on = what == "padon"; pb(3, 3, 42, 26, 0, .05, new("#0B0B0C", .5), .12); m = rough(new("#D8140A" if on else "#2A2625", .6, 0, 0, .55 if on else 0), 160, .5, .75, .3, .012); pb(5, 5, 38, 22, .04, .34, m, .1, .08); room(e=2600)
elif what == "screen":         # an amber dot display behind glass, four screws
    pb(3, 3, W - 7, H - 7, 0, .2, rough(new("#1B1B1D", .5), 90, .38, .62, .18), .14, .05); pb(9.5, 9.5, W - 20, H - 20, .06, .205, new("#050505", .6), .06, .01); m = new("#E86A08", .2, 0, .6, .4); N, L, P = shader(m); g = N.new("ShaderNodeNewGeometry"); v = N.new("ShaderNodeTexGradient"); v.gradient_type = "SPHERICAL"; k = N.new("ShaderNodeMapping"); k.inputs["Scale"].default_value = (.15, .36, 1); L.new(g.outputs["Position"], k.inputs[0]); L.new(k.outputs[0], v.inputs[0]); r = N.new("ShaderNodeMapRange"); r.inputs[3].default_value = .16; r.inputs[4].default_value = .42; L.new(v.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], P.inputs["Emission Strength"]); pb(11, 11, W - 23, H - 23, .1, .21, m, .05, .002); room(e=2600)
elif what in ("sheet", "sleeve"):
    pap = new("#EFE8D6" if what == "sheet" else "#EBD9B0", .9); two(rough(pap, 90, .8, .95, .22, .01), "#E0D5BC" if what == "sheet" else "#D3B47C", .5, .3, .75); rg = np.random.default_rng(3); w0, h0 = (W - 16) / 80, (H - 16) / 80; cr = [(rg.uniform(0, math.pi), rg.uniform(-2, 2), rg.uniform(-3, 3), rg.uniform(.6, 1.6), rg.uniform(.02, .05)) for _ in range(16 if what == "sheet" else 5)]
    def z(x, y):
        h = .05 + .02 * np.sin(x * .9 + y * .5) + .11 * np.clip((x / w0) ** 2 * (y / h0) ** 2, 0, 1) ** 2
        for a, px, py, s, d in cr: q = (x - px) * np.cos(a) + (y - py) * np.sin(a); h += d * np.exp(-np.abs(q) / .035) * np.exp(-((x - px) ** 2 + (y - py) ** 2) / s ** 2)
        for q in ((y,) if what == "sheet" else ()): h += .05 * np.exp(-np.abs(q) / .05)
        return h
    grid(z, -w0, w0, -h0, h0, 420, 520, pap); room(e=2600)
elif what == "jukebox":
    pb(-20, -20, 456, 780, -.6, -.3, rough(new("#4A0F20", .25, 0, .9), 30, .14, .3, .03), .1); arc = lambda R, z: [(X(208 - R), Y(790), z)] + [(X(208 - R * math.cos(a)), Y(206 - R * .98 * math.sin(a)), z) for a in np.linspace(0, math.pi, 48)] + [(X(208 + R), Y(790), z)]
    for R, r, m in ((203, .11, chrome), (193, .17, new("#F23A00", .2, 0, 1, .75)), (183, .09, chrome), (174.5, .13, new("#D0002C", .2, 0, 1, .75)), (166.5, .08, chrome)): tube(arc(R, .0), r, m, False)
    f = [(X(208 - 163 * math.cos(a)), Y(206 - 160 * math.sin(a))) for a in np.linspace(0, math.pi, 60)] + [(X(371), Y(760)), (X(45), Y(760))]; me = bpy.data.meshes.new("p"); me.from_pydata([(x, y, -.12) for x, y in f], [], [tuple(range(len(f)))[::-1]]); o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); me.materials.append(rough(new("#2A0812", .3, 0, .7), 30, .2, .4, .03))
    for i in range(-9, 10): a = math.pi / 2 + i * .125; tube([(X(208 + 60 * math.cos(a)), Y(150 - 46 * math.sin(a)), -.06), (X(208 + 156 * math.cos(a)), Y(200 - 150 * math.sin(a)), -.06)], .035, chrome, False)
    pb(70, 88, 276, 66, -.1, .16, chrome, .8, .08); m = new("#FFD48A", .35, 0, .4, .8); pb(76, 94, 264, 54, .1, .2, m, .66, .03)
    room(e=2100, fill=.22)
elif what == "record":
    vin = new("#0A0909", .32, 0, .3); N, L, P = shader(vin); P.inputs["Anisotropic"].default_value = .92; t = N.new("ShaderNodeTangent"); t.direction_type = "RADIAL"; t.axis = "Z"; L.new(t.outputs[0], P.inputs["Tangent"]); cy = 372; O = Vector((X(208), Y(cy), 0)); rr = np.concatenate([np.linspace(6.6, 13.5, 900)]); th = np.linspace(0, 2 * math.pi, 361)
    zf = -.05 + .012 * np.sin(rr * 95) - .03 * (np.abs((rr - 6.9) % 1.55 - .7) < .035) ; zf[rr < 7.35] = -.05; v = np.stack([np.outer(rr, np.cos(th)), np.outer(rr, np.sin(th)), np.repeat(zf[:, None], 361, 1)], -1).reshape(-1, 3); i = np.arange(900 * 361).reshape(900, 361); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new("v"); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new("v", me); o.location = O; sc.collection.objects.link(o); me.materials.append(vin)
    lab = two(rough(new("#E8501C", .75), 70, .62, .85, .16, .01), "#D8430F", .7, .3, .75); disc(O.x, O.y, 7.02, -.06, .0, lab, None, 256); cream = rough(new("#F6DFB2", .75), 70, .6, .85, .1)
    bpy.ops.mesh.primitive_torus_add(location=(O.x, O.y, .002), major_radius=6.78, minor_radius=.03, major_segments=256, minor_segments=8); q = bpy.context.object; q.scale.z = .1; q.data.materials.append(cream); bpy.ops.mesh.primitive_torus_add(location=(O.x, O.y, -.005), major_radius=1.75, minor_radius=.035, major_segments=160, minor_segments=8); q = bpy.context.object; q.scale.z = .5; q.data.materials.append(lab)
    disc(O.x, O.y, .42, .0, .06, chrome); disc(O.x, O.y, .27, .05, .5, chrome); bpy.ops.mesh.primitive_uv_sphere_add(radius=.27, location=(O.x, O.y, .5)); q = bpy.context.object; q.scale.z = .6; q.data.materials.append(chrome); bpy.ops.object.shade_smooth()
    tube([(X(470), Y(-60), 1.1), (X(420), Y(8), 1.05), (X(372), Y(40), .9)], .12, chrome); a = math.atan2(Y(40) - Y(8), X(372) - X(420)); q = box(X(352), Y(53), 1.5, .62, .5, .82, rough(new("#1A1A1C", .4), 80, .3, .5, .1), .1); q.rotation_euler.z = a; q = box(X(337), Y(63), .5, .5, .1, .55, new("#C8202A", .3, 0, .6), .06); q.rotation_euler.z = a
    room(key=(-10, 9, 13), e=4200, size=2); light("AREA", (9, -12, 9), (0, 0, 0), 900, (1, .85, .7), shape="RECTANGLE", size=1.2, size_y=14)
elif what == "vinyl":          # a loose record, for the album and the singles
    vin = new("#0A0909", .32, 0, .3); N, L, P = shader(vin); P.inputs["Anisotropic"].default_value = .92; t = N.new("ShaderNodeTangent"); t.direction_type = "RADIAL"; t.axis = "Z"; L.new(t.outputs[0], P.inputs["Tangent"]); rr = np.linspace(1.2, 3.62, 700); th = np.linspace(0, 2 * math.pi, 361); zf = .06 + .006 * np.sin(rr * 260) - .014 * (np.abs((rr - 1.5) % .52 - .26) < .013); zf[rr < 1.55] = .055; zf[-6:] = np.linspace(.06, 0, 6)
    v = np.stack([np.outer(rr, np.cos(th)), np.outer(rr, np.sin(th)), np.repeat(zf[:, None], 361, 1)], -1).reshape(-1, 3); i = np.arange(700 * 361).reshape(700, 361); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new("v"); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new("v", me); sc.collection.objects.link(o); me.materials.append(vin)
    disc(0, 0, 1.31, .02, .068, two(rough(new("#D83A18", .75), 70, .62, .85, .16, .01), "#C42C0E", .9, .3, .75), None, 160); disc(0, 0, .11, .06, .07, new("#000000", .9)); room(key=(-10, 9, 13), e=3600, size=2); light("AREA", (9, -12, 9), (0, 0, 0), 700, (1, .85, .7), shape="RECTANGLE", size=1.2, size_y=14)
elif what in ("patch", "beatbox"):
    body = two(rough(new("#B8A98C", .6), 150, .45, .7, .3, .012), "#A3947A", .5, .3, .8); pb(-20, -20, 456, 780, -.5, 0, body, .1); dark = rough(new("#1B1B1D", .5), 90, .38, .62, .18)
    def screw(x, y): disc(X(x), Y(y), .11, 0, .05, steel); q = box(X(x), Y(y), .17, .03, .045, .053, new("#1a1a1a", .7), .005); q.rotation_euler.z = x * 1.7 + y
    def scr(x, y, w_, h_):
        pb(x, y, w_, h_, 0, .2, dark, .12, .05); m = new("#E86A08", .16, 0, .7, .3); pb(x + 7, y + 7, w_ - 14, h_ - 14, .1, .205, m, .05, .003)
    [screw(x, y) for x in (9, 407) for y in (10, 730)]
    if what == "beatbox": room(e=3400)
    else:
        [scr(14 + i * 198, 92, 190, 54) for i in (0, 1)]; [scr(12, 158 + i * 96, 176, 86) for i in range(4)]; [scr(230, 206 + i * 192, 166, 86) for i in (0, 1)]; scr(12, 572, 214, 98)
        pb(236, 572, 168, 98, 0, .05, new("#0B0B0C", .5), .16); pb(240, 576, 160, 90, .04, .42, rough(new("#E3301F", .6, 0, 0, .5), 160, .45, .7, .3, .012), .14, .1)
        def jack(x, y): disc(X(x), Y(y), .24, 0, .06, steel, None, 6); disc(X(x), Y(y), .17, .05, .13, chrome); disc(X(x), Y(y), .09, .12, .134, new("#000000", .9))
        def cable(p, q, col, via=()):
            for x, y in (p, q): jack(x, y); rod((X(x), Y(y), .1), (X(x), Y(y), .62), .15, rough(new(col, .5), 60, .35, .55, .1)); disc(X(x), Y(y), .17, .13, .2, chrome)
            tube([(X(p[0]), Y(p[1]), .5), (X(p[0]), Y(p[1]), .8)] + [(X(a), Y(b), c) for a, b, c in via] + [(X(q[0]), Y(q[1]), .8), (X(q[0]), Y(q[1]), .5)], .088, rough(new(col, .5), 60, .4, .6, .08))
        for i, col in enumerate(("#D42A1E", "#EFE9DA", "#E9A512", "#1E7F78")): y0 = 201 + i * 96; y1 = 230 + (i >> 1) * 192 + (i % 2) * 38; cable((199, y0), (218, y1), col, [(206, (y0 + y1) / 2 + 12, .95)])
        cable((330, 504), (170, 556), "#D42A1E", [(300, 540, .8), (230, 536, .75)]); cable((404, 300), (118, 556), "#1E7F78", [(409, 400, .6), (405, 505, .7), (330, 556, .8), (210, 549, 1.25), (150, 540, 1)])
        room(e=3400)
elif what == "oudtop":
    im = lambda f: tex_(f); m = new("#C98F4E", .38, 0, .35); N, L, P = shader(m); i = N.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(D + "/spruce.png"); g = N.new("ShaderNodeNewGeometry"); k = N.new("ShaderNodeMapping"); k.vector_type = "TEXTURE"; k.inputs["Location"].default_value = (X(-10), Y(750), 0); k.inputs["Scale"].default_value = (436 / 40, 760 / 40, 1); L.new(g.outputs["Position"], k.inputs[0]); L.new(k.outputs[0], i.inputs[0]); L.new(i.outputs[0], P.inputs["Base Color"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .25; b.inputs["Distance"].default_value = .02; L.new(i.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], P.inputs["Normal"])
    cx, cy, R = X(208), Y(470), 2.32; n = 96; o = [(cx + R * math.cos(a), cy + R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; e = [(cx + 16 * math.cos(a), cy + 16 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; me = bpy.data.meshes.new("b"); me.from_pydata([(x, y, 0) for x, y in o + e] + [(x, y, -.14) for x, y in o], [], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)] + [(i, (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)]); q = bpy.data.objects.new("b", me); sc.collection.objects.link(q); me.materials.append(m)
    disc(cx, cy, 3, -2.2, -2.1, new("#3A1D0D", .8)); bone = two(rough(new("#EADBB4", .45, 0, .3), 60, .3, .5, .08), "#D9C08A", 2.4); eb = rough(new("#1D0F0A", .3, 0, .6), 50, .2, .38, .06, .02, (8, 1, 1)); lat = rough(new("#8A5428", .45, 0, .2), 60, .35, .55, .1)
    for ri, ro, mm, z in ((2.28, 2.42, eb, .03), (2.42, 2.62, bone, .025), (2.62, 2.7, eb, .03)): 
        me = bpy.data.meshes.new("r"); A = np.linspace(0, 2 * math.pi, 160, endpoint=False); me.from_pydata([(cx + r_ * math.cos(a), cy + r_ * math.sin(a), z_) for r_, z_ in ((ri, 0), (ri, z), (ro, z), (ro, 0)) for a in A], [], [(k_ * 160 + i, k_ * 160 + (i + 1) % 160, (k_ + 1) * 160 + (i + 1) % 160, (k_ + 1) * 160 + i) for k_ in range(3) for i in range(160)]); q = bpy.data.objects.new("r", me); sc.collection.objects.link(q); me.materials.append(mm)
    for i in range(48): a = i * math.pi / 24; q = box(cx + 2.52 * math.cos(a), cy + 2.52 * math.sin(a), .1, .1, .02, .034, eb if i % 2 else new("#A8382A", .5), .01); q.rotation_euler.z = a + math.pi / 4
    P8 = lambda r_, k_, n_=8, o_=math.pi / 8: (cx + r_ * math.cos(k_ * 2 * math.pi / n_ + o_), cy + r_ * math.sin(k_ * 2 * math.pi / n_ + o_))
    for r_, st in ((2.3, 3), (2.3, 2), (1.95, 3)):
        for i in range(8): p, q_ = P8(r_, i, 8, math.pi / 8 if r_ > 2 else 0), P8(r_, i + st, 8, math.pi / 8 if r_ > 2 else 0); rod((*p, -.1), (*q_, -.1), .055, lat, 8)
    disc(cx, cy, 1.78, .3, .46, rough(new("#C79A4A", .25, 1), 40, .2, .36, .05)); disc(cx, cy, 1.64, .44, .475, rough(new("#1D0F0A", .35, 0, .5), 50, .25, .4, .05))                    # the medallion the champions are on
    def plaque(x, y, w_, h_, z=.07): pb(x, y, w_, h_, -.01, z - .012, bone, .24, .012); pb(x + 1.8, y + 1.8, w_ - 3.6, h_ - 3.6, z - .02, z, eb, .2, .01)
    [plaque(x, y, 158, h_) for x in (22, 236) for y, h_ in ((86, 46), (142, 64), (214, 64), (292, 64))]
    pb(46, 580, 324, 78, 0, .34, eb, .3, .1); pb(56, 588, 304, 62, .3, .35, rough(new("#26130C", .35, 0, .5), 50, .22, .4, .05, .02, (6, 1, 1)), .2, .012); [disc(X(x), Y(619), .12, .33, .38, bone) for x in (51, 365)]
    st = new("#EDE6D6", .18, .5)
    for i in range(5):
        for d in (-1.3, 1.3): x = 188 + i * 10 + d; tube([(X(x), Y(-20), .3), (X(x), Y(384), .27), (X(x + (i - 2) * 3), Y(588), .37)], .013 + .004 * (4 - i), st, False)
    room(key=(-9, 11, 12), e=3600, col=(1, .84, .62), size=1.6, fill=.3)
elif what == "rugtop":
    a = N = None; m = new("#A81F1C", .95); N, L, P = shader(m); P.inputs["Sheen Weight"].default_value = .3; i = N.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(D + "/weave.png"); h_ = N.new("ShaderNodeTexImage"); h_.image = bpy.data.images.load(D + "/weave-h.png"); h_.image.colorspace_settings.name = "Non-Color"; g = N.new("ShaderNodeNewGeometry"); k = N.new("ShaderNodeMapping"); k.vector_type = "TEXTURE"; k.inputs["Location"].default_value = (X(0), Y(740), 0); k.inputs["Scale"].default_value = (10.4, 18.5, 1); L.new(g.outputs["Position"], k.inputs[0])
    for q in (i, h_): L.new(k.outputs[0], q.inputs[0])
    L.new(i.outputs[0], P.inputs["Base Color"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .8; b.inputs["Distance"].default_value = .05; L.new(h_.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], P.inputs["Normal"]); grid(lambda x, y: .05 * np.sin(x * .5 + y * .35) + .04 * np.sin(y * .8 - x * .3), -5.4, 5.4, -9.5, 9.5, 160, 260, m)
    [box(x, 0, .22, 30, 5.2, 5.4, new("#000000", 1), .02) for x in ()]; room(key=(-9, 11, 9), e=4200, col=(1, .8, .55), size=.9, fill=.3)
elif what == "floor":          # a stage: black boards, scuffed, with what a band leaves on it
    for i in range(9):
        m = two(rough(new("#1A1614", .55), 40, .35, .75, .5, .03, (6, .35, 1)), "#4A4039", .9, .52, .86, (5, .22, 1)); shader(m)[0]; pb(i * 52 - 26, -30, 51.2, 800, -.3, rgz := -.01 * (i % 3), m, .02, .015)
    gaf = rough(new("#D9D2C0", .75), 160, .6, .85, .5, .015); q = box(X(388), Y(60), 2.4, .5, -.01, .015, gaf, .01, None, .003); q.rotation_euler.z = .9; q = box(X(388), Y(60), 2.4, .5, .012, .03, gaf, .01, None, .003); q.rotation_euler.z = -.7
    tube([(X(-20), Y(706), .14), (X(80), Y(716), .14), (X(170), Y(700), .14), (X(270), Y(724), .14), (X(360), Y(696), .14), (X(440), Y(712), .14)], .12, rough(new("#0C0C0D", .5), 60, .35, .55, .1))
    for x, y, a, c in ((300, 50, .5, "#C8201A"), (246, 108, 2.2, "#E9DCC0")): 
        n = 40; p = [(.36 * (1 - .13 * math.sin(3 * t)) * math.cos(t), .36 * (1 - .13 * math.sin(3 * t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]; me = bpy.data.meshes.new("k"); me.from_pydata([(u, v, 0) for u, v in p] + [(u, v, .05) for u, v in p], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); q = bpy.data.objects.new("k", me); q.location = (X(x), Y(y), 0); q.rotation_euler.z = a; sc.collection.objects.link(q); me.materials.append(new(c, .25, 0, .7))
    room(key=(-8, 12, 10), e=4200, col=(1, .74, .55), size=2, fill=.22); light("AREA", (9, -10, 9), (0, 0, 0), 1500, (1, .12, .06), size=2)
elif what in ("shirt", "shirtshade"):
    white = what == "shirtshade"; cl = new("#D8D8D8" if white else "#0C0B0B", .92); N, L, P = shader(cl); P.inputs["Sheen Weight"].default_value = .1 if white else .12; g = N.new("ShaderNodeNewGeometry"); w1, w2 = N.new("ShaderNodeTexWave"), N.new("ShaderNodeTexWave"); w1.bands_direction, w2.bands_direction = "X", "Y"
    for w_ in (w1, w2): w_.inputs["Scale"].default_value = 17.3; w_.inputs["Distortion"].default_value = 3; w_.inputs["Detail Scale"].default_value = 3; L.new(g.outputs["Position"], w_.inputs["Vector"])
    ad = N.new("ShaderNodeMath"); L.new(w1.outputs["Fac"], ad.inputs[0]); L.new(w2.outputs["Fac"], ad.inputs[1]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .14; b.inputs["Distance"].default_value = .02; L.new(ad.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], P.inputs["Normal"])
    pts = [(142, 40), (160, 53), (184, 60), (208, 62), (232, 60), (256, 53), (274, 40), (330, 58), (356, 74), (446, 176), (452, 196), (396, 268), (384, 266), (357, 226), (357, 400), (356, 668), (346, 677), (208, 684), (70, 677), (60, 668), (59, 400), (59, 226), (32, 266), (20, 268), (-36, 196), (-30, 176), (60, 74), (86, 58)]
    from mathutils.geometry import intersect_point_line; PL = np.array([(X(a), Y(c)) for a, c in pts]); rg = np.random.default_rng(8); fo = [(rg.uniform(60, 356), rg.uniform(230, 690), math.pi / 2 + rg.uniform(-.5, .5), rg.uniform(2, 4.5), rg.uniform(.2, .5), rg.uniform(.09, .2) * (1 if rg.random() < .7 else -1)) for _ in range(20)] + [(90 + 26 * k, 210 - 10 * k, -.75 + k * .1, 2.6, .2, .2) for k in range(4)] + [(326 - 26 * k, 210 - 10 * k, .75 - k * .1, 2.6, .2, .2) for k in range(4)] + [(rg.uniform(90, 320), rg.uniform(120, 640), rg.uniform(-.4, .4), rg.uniform(1.5, 3), rg.uniform(.1, .22), rg.uniform(.05, .1)) for _ in range(12)]
    def z(x, y):
        ins = np.zeros(x.shape, bool); d = np.full(x.shape, 9.)
        for i in range(len(PL)):
            a, c = PL[i], PL[(i + 1) % len(PL)]; e = c - a; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1])); cond = (a[1] > y) != (c[1] > y); xi = (c[0] - a[0]) * (y - a[1]) / (c[1] - a[1] + 1e-12) + a[0]; ins ^= cond & (x < xi)
        h = .12 * (1 - np.exp(-d / .06)) + .05 * np.sin(x * .8 + 1) * np.cos(y * .5)
        for a, c, an, ln, wd, am in fo:
            u, v = x - X(a), y - Y(c); p, q = u * np.cos(an) + v * np.sin(an), -u * np.sin(an) + v * np.cos(an); q = q + .12 * np.sin(p * 1.3); h += am * np.exp(-(q / wd) ** 2) * np.exp(-(p / ln) ** 4)
        dc = np.abs(np.hypot((x - X(208)) * .94, (y - Y(-22))) - 2.17); h += .05 * np.exp(-(dc / .035) ** 2) * (np.abs(x) < 1.8)          # the neck rib's seam
        for yy in (662,): h -= .035 * np.exp(-((y - Y(yy)) / .02) ** 2)
        return np.where(ins, np.maximum(h, .012 + .1 * (1 - np.exp(-d / .06))), -.02), ins
    grid(z, X(-44), X(460), Y(716), Y(30), 1000, 1360, cl)
    if not white: pb(-20, -20, 456, 780, -.5, -.03, two(rough(new("#B22017", .6), 40, .4, .8, .5, .04), "#8A140E", .6, .35, .7), .1); q = disc(X(208), Y(46), 1.62, -.03, .02, new("#121111", .95), None, 96); q.scale.y = .36; q = disc(X(208), Y(50), 1.42, .02, .03, new("#050505", .95), None, 96); q.scale.y = .3
    else: pb(-20, -20, 456, 780, -.5, -.03, new("#D8D8D8", .9), .1)
    room(key=(-11, 9, 7), e=5200 if not white else 3000, col=(1, .93, .85) if not white else (1, 1, 1), size=1.8, fill=.3 if not white else .5, sky=(.6, .7, .9) if not white else (1, 1, 1))
bpy.ops.render.render(write_still=True)
