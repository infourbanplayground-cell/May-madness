"""HEADLINERS: real OBJECTS a night's kiosk is built from (owner, 23 Dec: "khaleeji cassettes were nice", "hiphop still no good").
  $S/bv/bin/python ops/headliners-sets3d.py <cassettes|machine|brick|a part> <out.png> [samples]
Positions are the kiosk's own pixels (1080x1920), so the HTML's names, faces and scores land on the labels, screens and pads.
cassettes = four tapes on their inlay cards on a woven rug; machine = a drum machine: a screen per court, the buttons are its pads;
PARTS for the real app (any size, transparent, cut in nine by CSS): lcd, pad-red, pad-light, pad-dark, body, rug, tape0..tape3.
brick = white-painted brick, multiplied over live "paint". No real product is copied."""
import sys, math, bpy, numpy as np
from mathutils import Vector
kind, dst = sys.argv[1:3]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 32
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W, H = 10.8, 19.2
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.filepath = dst; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); cam.data.type = "ORTHO"; cam.data.ortho_scale = H; cam.location = (0, 0, 20); sc.collection.objects.link(cam); sc.camera = cam
X = lambda px: (px - 540) / 100; Y = lambda py: (960 - py) / 100
def lin(h): return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)) + (1,)
def light(t, loc, at, e, col, **k):
    l = bpy.data.lights.new("l", t); l.energy = e; l.color = col
    for a, v in k.items(): setattr(l, a, v)
    o = bpy.data.objects.new("l", l); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return o
M = {}
def mat(col, rough=.4, metal=0, coat=0, emit=0, grain=0):
    k = (col, rough, metal, coat, emit, grain)
    if k in M: return M[k]
    m = bpy.data.materials.new("m"); m.use_nodes = True; T = m.node_tree; P = T.nodes["Principled BSDF"]; P.inputs["Base Color"].default_value = lin(col); P.inputs["Roughness"].default_value = rough; P.inputs["Metallic"].default_value = metal; P.inputs["Coat Weight"].default_value = coat
    if emit: P.inputs["Emission Color"].default_value = lin(col); P.inputs["Emission Strength"].default_value = emit
    if grain:
        g = T.nodes.new("ShaderNodeNewGeometry"); n = T.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 60; b = T.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = grain; b.inputs["Distance"].default_value = .02
        T.links.new(g.outputs["Position"], n.inputs["Vector"]); T.links.new(n.outputs["Fac"], b.inputs["Height"]); T.links.new(b.outputs["Normal"], P.inputs["Normal"])
    M[k] = m; return m
def box(x, y, w_, h_, z0, z1, m, r=.1, par=None, bev=None):
    """rounded slab: centre x,y; from z0 to z1; corner radius r; softened top edge"""
    p = []; r = min(r, w_ / 2, h_ / 2)
    for cx, cy, a0 in ((w_ / 2 - r, h_ / 2 - r, 0), (-w_ / 2 + r, h_ / 2 - r, 90), (-w_ / 2 + r, -h_ / 2 + r, 180), (w_ / 2 - r, -h_ / 2 + r, 270)):
        for i in range(9): a = math.radians(a0 + i * 11.25); p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    n = len(p); me = bpy.data.meshes.new("b"); me.from_pydata([(a, b, z0) for a, b in p] + [(a, b, z1) for a, b in p], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    o = bpy.data.objects.new("b", me); o.location = (x, y, 0); sc.collection.objects.link(o); me.materials.append(m); d = o.modifiers.new("v", "BEVEL"); d.width = bev if bev is not None else min(.04, (z1 - z0) * .4); d.segments = 3; d.limit_method = "ANGLE"
    if par: o.parent = par
    return o
def disc(x, y, r, z0, z1, m, par=None, v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, vertices=v, location=(x, y, (z0 + z1) / 2)); o = bpy.context.object; o.data.materials.append(m); d = o.modifiers.new("v", "BEVEL"); d.width = min(.03, (z1 - z0) * .3); d.segments = 3; d.limit_method = "ANGLE"
    if par: o.parent = par
    return o
PART = {"lcd": (600, 300), "pad-red": (420, 220), "pad-light": (420, 220), "pad-dark": (420, 220), "body": (540, 960), "tape0": (540, 372), "tape1": (540, 372), "tape2": (540, 372), "tape3": (540, 372)}.get(kind)
if PART:
    sc.render.resolution_x, sc.render.resolution_y = PART; cam.data.ortho_scale = max(PART) / 100; sc.render.film_transparent = kind != "body"
    if kind != "body": bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.is_shadow_catcher = True
def tape(e, i, q, cy, g):
    """one cassette on empty e: shell, printed label (a photo strip, the names, a stripe), the window with its reels"""
    lab = ["#E08A1E", "#C22A22", "#0E8379", "#2B4FA0"]; box(*q(0, cy), 4.9, 3.24, .05, .42, mat("#17120F", .28, 0, .5), .16, e, .05)
    box(*q(0, cy - 22), 4.5, 2.4, .42, .435, mat("#F1E4C4", .6), .1, e); box(*q(0, cy - 84), 4.5, 1.16, .435, .438, mat(["#F2C27A", "#EE9E86", "#8CCBBB", "#9DB4E2"][i], .6), .1, e); box(*q(0, cy + 6), 4.5, .07, .435, .438, mat(lab[i], .6), .01, e); box(*q(0, cy + 14), 4.5, .035, .435, .438, mat(lab[(i + 1) % 4], .6), .01, e)
    box(*q(0, cy + 56), 3.1, .72, .43, .45, mat("#0D0A09", .12, 0, 1), .36, e)
    for s, k in ((-1, g[0]), (1, g[1])):
        hx = s * 112; disc(*q(hx, cy + 56), .24 + k * .02, .45, .456, mat("#3E2115", .25, 0, .6), e); disc(*q(hx, cy + 56), .215, .45, .50, mat("#EFE6D2", .35), e); disc(*q(hx, cy + 56), .145, .50, .503, mat("#0B0908", .5), e)
        for a in range(6): t = box(*q(hx, cy + 56), .042, .075, .50, .53, mat("#EFE6D2", .35), .01, e); t.location.x += .12 * math.cos(a * math.pi / 3); t.location.y += .12 * math.sin(a * math.pi / 3); t.rotation_euler.z = a * math.pi / 3 + math.pi / 2
    box(*q(0, cy + 137), 3.1, .46, .42, .5, mat("#1D1714", .3, 0, .4), .06, e)
    for a, b_ in ((-228, -145), (228, -145), (-228, 145), (228, 145)): disc(*q(a, cy + b_), .06, .42, .432, mat("#8d8478", .3, 1), e)
def image(a, name):
    h, w_ = a.shape[:2]; i = bpy.data.images.new(name, w_, h, float_buffer=False); f = np.ones((h, w_, 4), np.float32); f[..., :3] = a[::-1] if a.ndim == 3 else a[::-1, :, None]; i.pixels.foreach_set(f.ravel()); i.pack(); return i
if kind[:4] == "tape":
    e = bpy.data.objects.new("e", None); sc.collection.objects.link(e); i = int(kind[4]); tape(e, i, lambda a, b: (a / 100, -b / 100), 0, ((4, 1), (2, 3), (1, 4), (3, 2))[i])
    bg.inputs[0].default_value = (.75, .85, 1, 1); bg.inputs[1].default_value = .55; light("SUN", (-6, 7, 8), (0, 0, 0), 4.2, (1, .84, .62), angle=.03)
elif PART:
    w_, h_ = PART[0] / 100 - .24, PART[1] / 100 - .24; dark = mat("#1C1C1E", .5, grain=.2)
    if kind == "body": box(0, 0, 12, 12, -.6, 0, mat("#BDB6A4", .55, grain=.3), .1)
    elif kind == "lcd": box(0, 0, w_, h_, 0, .12, dark, .12); box(0, 0, w_ - .26, h_ - .26, .1, .125, mat("#EE7D08", .18, 0, .4, .42), .05, None, .002)
    else: box(0, 0, w_, h_, 0, .03, mat("#0c0c0d", .5), .16); box(0, 0, w_ - .12, h_ - .12, .02, .3, mat({"red": "#E4382B", "light": "#D9D4C6", "dark": "#46464A"}[kind[4:]], .62, 0, 0, .35 if kind == "pad-red" else 0), .13, None, .09)
    bg.inputs[0].default_value = (.8, .88, 1, 1); bg.inputs[1].default_value = .5; light("SUN", (-5, 8, 9), (0, 0, 0), 2.6, (1, .92, .8), angle=.3)
elif kind in ("cassettes", "rug"):
    st = 5; nx, ny = 1080 // st, 1920 // st; u, v = np.meshgrid(np.arange(nx), np.arange(ny)); c = {k: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for k, h in dict(r="#A81F1C", d="#6E1014", k="#191314", w="#EBDCB6", o="#DE8420", t="#12706A").items()}
    A = np.zeros((ny, nx, 3)); A[:] = c["r"]
    def band(y0, h, g, ink, half=11):
        q = (v >= y0) & (v < y0 + h); A[q] = c[g]; dy = abs(v - (y0 + (h - 1) / 2)); dx = abs(u % (2 * half) - half); s = dx * h / (2 * half) + dy
        for lim, k in ((h * .5, ink), (h * .34, g), (h * .2, "o"), (h * .08, "k")): A[q & (s < lim)] = c[k]
        for e, k in ((y0 - 1, "w"), (y0 - 2, "k"), (y0 - 3, "o"), (y0 + h, "w"), (y0 + h + 1, "k"), (y0 + h + 2, "o")):
            if 0 <= e < ny: A[(v == e) & ((u // 2) % 2 == 0)] = c[k]; A[(v == e) & ((u // 2) % 2 == 1)] = c["w"]
    band(3, 13, "k", "w"); band(150, 13, "k", "w"); band(259, 17, "k", "w"); 
    for y0 in (62, 108, 204, 250): A[(v == y0) | (v == y0 + 2)] = c["k"]; A[v == y0 + 1] = c["w"]
    z = np.zeros((1920, 1080)); yy, xx = np.mgrid[:1920, :1080]; z = (np.abs(np.sin(xx * np.pi / st)) ** .6) * .6 + (np.abs(np.sin((yy + (xx // st % 2) * st / 2) * np.pi / st)) ** .6) * .4; col = np.repeat(np.repeat(A, st, 0), st, 1); col *= (.82 + .18 * z + np.random.default_rng(1).normal(0, .025, z.shape))[..., None]
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (W, H, 1); m = bpy.data.materials.new("rug"); m.use_nodes = True; T = m.node_tree; P = T.nodes["Principled BSDF"]; P.inputs["Roughness"].default_value = .95; P.inputs["Sheen Weight"].default_value = .25; o.data.materials.append(m)
    a = T.nodes.new("ShaderNodeTexImage"); a.image = image(np.clip(col, 0, 1), "a"); T.links.new(a.outputs[0], P.inputs["Base Color"]); b = T.nodes.new("ShaderNodeTexImage"); b.image = image(z, "z"); b.image.colorspace_settings.name = "Non-Color"; n = T.nodes.new("ShaderNodeBump"); n.inputs["Strength"].default_value = .7; n.inputs["Distance"].default_value = .05; T.links.new(b.outputs[0], n.inputs["Height"]); T.links.new(n.outputs["Normal"], P.inputs["Normal"])
    lab = ["#E08A1E", "#C22A22", "#0E8379", "#2B4FA0"]; rot = (-1.3, 1.1, 1.2, -1.0)
    for i in range(4 if kind == "cassettes" else 0):
        px, py = 36 + (i % 2) * 514 + 247, 318 + (i // 2) * 494 + 240; e = bpy.data.objects.new("e", None); sc.collection.objects.link(e); e.location = (X(px), Y(py), 0); e.rotation_euler = (0, 0, math.radians(rot[i])); q = lambda a, b: (a / 100, -b / 100)
        box(*q(0, -100), 4.76, 2.76, .0, .05, mat(["#F0C98A", "#EBB59B", "#A9D2C4", "#AEC0E0"][i], .55), .03, e)              # the inlay card, for the faces
        cy = 74; box(*q(0, cy), 4.9, 3.24, .05, .42, mat("#17120F", .28, 0, .5), .16, e, .05)                          # the shell
        box(*q(0, cy - 22), 4.44, 2.34, .42, .435, mat("#F1E4C4", .6), .1, e); box(*q(0, cy - 60), 4.44, .15, .435, .438, mat(lab[i], .6), .01, e); box(*q(0, cy - 44), 4.44, .06, .435, .438, mat(lab[(i + 1) % 4], .6), .01, e)
        box(*q(0, cy + 24), 3.5, 1.06, .43, .45, mat("#0D0A09", .12, 0, 1), .52, e)
        for s, g in ((-1, (5, 3, 2, 0)[i]), (1, (4, 3, 5, 1)[i])):
            hx = s * 121; disc(*q(hx, cy + 24), .30 + g * .035, .45, .456, mat("#3E2115", .25, 0, .6), e); disc(*q(hx, cy + 24), .265, .45, .50, mat("#EFE6D2", .35), e); disc(*q(hx, cy + 24), .18, .50, .503, mat("#0B0908", .5), e)
            for a in range(6): t = box(*q(hx, cy + 24), .05, .09, .50, .53, mat("#EFE6D2", .35), .01, e); t.location.x += .15 * math.cos(a * math.pi / 3); t.location.y += .15 * math.sin(a * math.pi / 3); t.rotation_euler.z = a * math.pi / 3 + math.pi / 2
        box(*q(0, cy + 137), 3.1, .48, .42, .5, mat("#1D1714", .3, 0, .4), .06, e)
        for a, b_ in ((-228, -145), (228, -145), (-228, 145), (228, 145)): disc(*q(a, cy + b_), .06, .42, .432, mat("#8d8478", .3, 1), e)
    bg.inputs[0].default_value = (.75, .85, 1, 1); bg.inputs[1].default_value = .55; light("SUN", (-6, 7, 8), (0, 0, 0), 4.2, (1, .84, .62), angle=.03); light("AREA", (-3, 8, 7), (0, 2, 0), 250, (1, .8, .55), size=2)
elif kind == "machine":
    body = mat("#BDB6A4", .55, grain=.3); box(0, 0, W + .4, H + .4, -.6, 0, body, .1); dark = mat("#1C1C1E", .5, grain=.2)
    def screen(px, py, w_, h_, on="#EE7D08", e=.42): box(X(px + w_ / 2), Y(py + h_ / 2), w_ / 100, h_ / 100, 0, .12, dark, .1); box(X(px + w_ / 2), Y(py + h_ / 2), w_ / 100 - .3, h_ / 100 - .3, .1, .125, mat(on, .18, 0, .4, e), .04, None, .002)
    for i in range(4): screen(32, 312 + i * 250, 1016, 232)
    screen(32, 1318, 1016, 284); screen(796, 34, 252, 112)
    for i, x in enumerate((828, 900, 972)):                                                                            # level knobs
        disc(X(x + 24), Y(216), .33, 0, .05, dark); disc(X(x + 24), Y(216), .27, .05, .5, mat("#2A2A2D", .35, 0, .3)); a = (.6, 2.0, 1.2)[i]; t = box(X(x + 24), Y(216), .05, .2, .5, .52, mat("#F2EFE6", .4), .01); t.location.x += .14 * math.cos(a); t.location.y += .14 * math.sin(a); t.rotation_euler.z = a - math.pi / 2
    box(0, Y(1774), W + .4, 2.92, -.1, .02, mat("#2A2A2C", .5, grain=.2), .02)
    def pad(px, py, w_, h_, col, e=0): box(X(px + w_ / 2), Y(py + h_ / 2), w_ / 100 + .1, h_ / 100 + .1, 0, .03, mat("#0c0c0d", .5), .14); box(X(px + w_ / 2), Y(py + h_ / 2), w_ / 100 - .02, h_ / 100 - .02, .02, .3, mat(col, .62, 0, 0, e), .12, None, .09)
    pad(32, 1654, 480, 136, "#E4382B", .35); pad(530, 1654, 276, 136, "#D9D4C6"); pad(824, 1654, 224, 136, "#5C5C60")
    for i in range(5): pad(14 + i * 212, 1822, 200, 84, "#46464A")
    bg.inputs[0].default_value = (.8, .88, 1, 1); bg.inputs[1].default_value = .5; light("AREA", (-6, 10, 9), (0, 1, 0), 900, (1, .9, .75), size=3); light("AREA", (7, -7, 8), (0, -4, 0), 260, (.6, .75, 1), size=4)
elif kind == "brick":
    rg = np.random.default_rng(3); bw, bh, g = 150, 50, 7; mort = mat("#8f8a84", .95, grain=.6); box(0, 0, W + 1, H + 1, -.3, 0, mort, .01)
    ms = [mat(k, .85, grain=.7) for k in ("#F2F0EC", "#E9E6E1", "#F6F4F1", "#DEDAD4")]
    for r in range(40):
        for k in range(9):
            o = box(X(-150 + k * bw + (r % 2) * bw / 2 + bw / 2 + rg.normal(0, 1)), Y(r * bh + bh / 2 + rg.normal(0, .8)), (bw - g) / 100, (bh - g) / 100, -.02, .1 + rg.normal(0, .018), ms[rg.integers(4)], .035, None, .025); o.rotation_euler = (rg.normal(0, .02), rg.normal(0, .008), rg.normal(0, .004))
    bg.inputs[0].default_value = (.75, .8, 1, 1); bg.inputs[1].default_value = .55; light("SPOT", (4, 14, 5), (0, 4, 0), 7000, (1, .93, .85), spot_size=1.9, spot_blend=1, shadow_soft_size=.3); light("AREA", (-7, -3, 6), (0, -4, 0), 420, (.85, .88, 1), size=3)
bpy.ops.render.render(write_still=True)
