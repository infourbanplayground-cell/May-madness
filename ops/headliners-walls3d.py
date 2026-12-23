"""HEADLINERS: the real surfaces behind a night's look, lit in 3D (owner, 23 Dec: hip-hop and khaliji "too cartoony").
  $S/bv/bin/python ops/headliners-walls3d.py <concrete|lattice|curtain> <out.png> [samples]
concrete = a raw wall in low sun with the shadow of the court's own cage; lattice = carved plaster, eight-fold stars, one low lamp;
curtain = heavy velvet with a mirror ball's light crossing it. 1 unit = 100 px, orthographic, 1080x1920."""
import sys, math, bpy, numpy as np
from mathutils import Vector
kind, dst = sys.argv[1:3]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 48
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W, H = 10.8, 19.2
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.filepath = dst; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); cam.data.type = "ORTHO"; cam.data.ortho_scale = H; cam.location = (0, 0, 2); sc.collection.objects.link(cam); sc.camera = cam
def light(t, loc, at, e, col, **k):
    l = bpy.data.lights.new("l", t); l.energy = e; l.color = col
    for a, v in k.items(): setattr(l, a, v)
    o = bpy.data.objects.new("l", l); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return l
def sheet(fn, nx, ny):
    x, y = np.meshgrid(np.linspace(-W / 2 - .3, W / 2 + .3, nx), np.linspace(-H / 2 - .3, H / 2 + .3, ny)); z = fn(x, y)
    m = bpy.data.meshes.new("m"); i = np.arange(nx * ny).reshape(ny, nx); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    m.vertices.add(nx * ny); m.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel()); m.loops.add(f.size); m.loops.foreach_set("vertex_index", f.ravel().astype(np.int32))
    m.polygons.add(len(f)); m.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32)); m.update(); m.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); o = bpy.data.objects.new("s", m); sc.collection.objects.link(o); return o
def mat(o, c0, c1, scale, bump, rough=.9, sheen=0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; P = N["Principled BSDF"]; P.inputs["Roughness"].default_value = rough
    if sheen: P.inputs["Sheen Weight"].default_value = sheen
    g = N.new("ShaderNodeNewGeometry"); a = N.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = scale; a.inputs["Detail"].default_value = 12; a.inputs["Roughness"].default_value = .68; L.new(g.outputs["Position"], a.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .33; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1); L.new(a.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs["Color"], P.inputs["Base Color"])
    f = N.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 26; f.inputs["Detail"].default_value = 8; L.new(g.outputs["Position"], f.inputs["Vector"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .05; L.new(f.outputs["Fac"], b.inputs["Height"]); L.new(b.outputs["Normal"], P.inputs["Normal"]); o.data.materials.append(m)
rng = np.random.default_rng(4)
if kind == "concrete":
    def z(x, y):
        s = np.minimum(np.abs(((y + 3.1) % 6.4) - 3.2), np.abs(((x + 1.4) % 7.2) - 3.6)); h = -.07 * np.exp(-(s / .035) ** 2)          # the casting joints
        for a in (-4.35, -1.65, 2.85): 
            for b in (-8.2, -4.6, -1.8, 1.8, 4.6, 8.2): h -= .1 / (1 + np.exp((np.hypot(x - a, y - b) - .13) / .012))   # tie holes
        for _ in range(420):
            a, b, r = rng.uniform(-5.6, 5.6), rng.uniform(-9.8, 9.8), rng.exponential(.018) + .012; q = np.hypot(x - a, y - b) < r * 3
            h[q] -= .03 * np.exp(-(np.hypot(x - a, y - b)[q] / r) ** 2)
        return h
    o = sheet(z, 760, 1350); mat(o, (.25, .24, .225), (.47, .455, .425), .55, .32)
    for i in range(-60, 61):                                                                                             # the cage: only its shadow is seen
        for ax in (0, 1):
            bpy.ops.mesh.primitive_cylinder_add(radius=.02, depth=60, vertices=8, location=((i * .5 * math.cos(.21), i * .5 * math.sin(.21), 3) if ax else (-i * .5 * math.sin(.21), i * .5 * math.cos(.21), 3)), rotation=((math.pi / 2, 0, .21) if ax else (0, math.pi / 2, .21)))
    bg.inputs[0].default_value = (.5, .6, .75, 1); bg.inputs[1].default_value = .32; light("SUN", (9, 7, 6), (0, 0, 0), 4.6, (1, .83, .6), angle=.018)
elif kind == "lattice":
    P = 2.16; a = P / (2 * math.sqrt(2))
    def z(x, y):
        u, v = (x + P / 2) % P - P / 2, (y + P / 2) % P - P / 2; r2 = math.sqrt(.5); ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
        star = lambda k: np.minimum(np.maximum(abs(u), abs(v)) - k, np.maximum(abs(u + v), abs(u - v)) * r2 - k)
        strap = lambda d, wd, e=.022: 1 - ss((abs(d) - wd) / e)
        s1, s2 = star(a), star(a * .56); h = np.maximum(strap(s1, .055), .8 * strap(s2, .032)); ray = np.zeros_like(u); th = np.arctan2(v, u); R = np.hypot(u, v)
        ray = strap(R * np.sin((th + math.pi / 8) % (math.pi / 4) - math.pi / 8), .022) * (s1 < 0) * (s2 > 0); h = np.maximum(h, .7 * ray)
        ax = strap(np.minimum(abs(abs(u) - P / 2), abs(abs(v) - P / 2)), .022) * (s1 > 0); h = np.maximum(h, .7 * ax); boss = np.clip(1 - (R / .2) ** 2, 0, 1) ** .5
        return .3 * np.maximum(h, .9 * boss) - .3
    o = sheet(z, 1000, 1780); mat(o, (.1, .17, .15), (.17, .27, .235), 1.1, .16, .62)
    bg.inputs[0].default_value = (.25, .5, .5, 1); bg.inputs[1].default_value = .16; light("SPOT", (10, 13, 4.4), (.6, 4.5, 0), 9000, (1, .69, .36), spot_size=2.2, spot_blend=1, shadow_soft_size=.25)
else:
    def z(x, y):
        q = x + .10 * np.sin(y * .33 + 1) + .05 * np.sin(y * .9 + x); return .42 * (np.abs(np.sin(q * 2.35 + .5 * np.sin(q * .8))) ** .72) + .1 * np.sin(q * 6.1 + y * .12)
    o = sheet(z, 900, 600); mat(o, (.12, .012, .018), (.2, .022, .032), .8, .05, .75, .55)
    bg.inputs[0].default_value = (.4, .2, .25, 1); bg.inputs[1].default_value = .1; light("AREA", (-6, 11, 6), (0, 3, 0), 420, (1, .55, .34), size=3)
    l = light("SPOT", (4.5, 13, 11), (0, 0, 0), 26000, (1, .9, .74), spot_size=2.6, spot_blend=.4, shadow_soft_size=.02); l.use_nodes = True; T = l.node_tree; N, L = T.nodes, T.links; E = N["Emission"]
    g = N.new("ShaderNodeTexCoord"); v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 13; v.inputs["Randomness"].default_value = .42; m = N.new("ShaderNodeMapRange"); m.inputs[1].default_value = .13; m.inputs[2].default_value = .2; m.inputs[3].default_value = 1; m.inputs[4].default_value = 0
    L.new(g.outputs["Normal"], v.inputs["Vector"]); L.new(v.outputs["Distance"], m.inputs[0]); L.new(m.outputs[0], E.inputs["Strength"]); E.inputs["Color"].default_value = (1, .92, .8, 1)
bpy.ops.render.render(write_still=True)
