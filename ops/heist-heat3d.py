# -*- coding: utf-8 -*-
"""EP.07 "The Heat", TWO POINTS: the case table in 3D (owner, 22 Dec 2026: "1 mock it up").
  W=540 SPP=24 OUT=dir $SP/bv/bin/python ops/heist-heat3d.py wide|string|count|end
The players' own portraits are prints on the table, unaltered. Points are read from HE (a saved /state) by the caller."""
import importlib.util, math, os, random, sys
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("f3", HERE + "/ops/headliners-film3d.py"); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
SP = X.SP; D = bpy.data; mat, mesh, lathe, light, text, plane, cam, ball = X.mat, X.mesh, X.lathe, X.light, X.text, X.plane, X.cam, X.ball
PK = (1, .026, .19, 1); PAPER = (.80, .77, .70, 1); INK = (.012, .012, .014, 1)
IDS = {"aamir": "p_mqf8rb1i_seau4", "hassan": "p_mptqpbkf_p7qv5", "qusai": "p_mvpa1bm9_klp6c"}
PTS = os.environ.get("PTS", "124,122").split(",")


def font(p): X.FONT = D.fonts.load(p)


def photo(n, loc, rot, w=1.0):
    """A glossy print with a white border and a lifted corner."""
    im = D.images.load(f"{SP}/portraits/{IDS[n]}.jpg"); H = w * 1.16; N = 14; v, f, uv = [], [], []
    for j in range(N + 1):
        for i in range(N + 1):
            x, y = i / N, j / N; c = max(0, x + (1 - y) - 1.45); v.append(((x - .5) * w, (y - .5) * H, .004 + .55 * c * c * w + .006 * math.sin(x * 3.1)))
    f = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)]
    m, nt, p = mat("ph" + n, (1, 1, 1, 1), .3, 0, Coat_Weight=.35, Coat_Roughness=.12); T = nt.nodes.new("ShaderNodeTexImage"); T.image = im; T.extension = "CLIP"; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    # picture area: 6% border, the portrait's top 82% (its foot carries a painted name)
    mp.inputs["Scale"].default_value = (1 / .88, .82 / .885, 1); mp.inputs["Location"].default_value = (-.06 / .88, .18 - .055 * .82 / .885, 0)
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], T.inputs[0]); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sx.inputs[0])
    def inside(o, a, b):
        g = nt.nodes.new("ShaderNodeMath"); g.operation = "COMPARE"; g.inputs[1].default_value = (a + b) / 2; g.inputs[2].default_value = (b - a) / 2; nt.links.new(o, g.inputs[0]); return g.outputs[0]
    q = nt.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; nt.links.new(inside(sx.outputs[0], .06, .94), q.inputs[0]); nt.links.new(inside(sx.outputs[1], .055, .94), q.inputs[1])
    mx.inputs[6].default_value = (.86, .85, .82, 1); nt.links.new(q.outputs[0], mx.inputs[0]); nt.links.new(T.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    o = mesh("photo", v, f, m); l = o.data.uv_layers.new(); me = o.data
    for pl in me.polygons:
        for li in pl.loop_indices: k = me.loops[li].vertex_index; l.data[li].uv = ((k % (N + 1)) / N, (k // (N + 1)) / N)
    o.location = loc; o.rotation_euler = (0, 0, rot); return o


def pin(x, y, z=.0):
    r = mat("pin", PK, .22, 0, Coat_Weight=.8)[0] if "pin" not in D.materials else D.materials["pin"]
    o = lathe("pinh", [(0, .20), (.03, .198), (.042, .185), (.034, .165), (.02, .15), (.02, .095), (.045, .08), (.05, .07), (0, .066)], r, 48); o.location = (x, y, z); s = lathe("pins", [(.006, .07), (.004, 0)], mat("pst", (.8, .8, .82, 1), .2, 1)[0], 12); s.location = (x, y, z); return (x, y, z + .088)


def string(a, b, sag=.03, r=.0085, burn=None):
    c = D.curves.new("str", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; A, Bv = Vector(a), Vector(b); m = mat("thr" + str(len(D.curves)), (.75, .012, .03, 1), .85)[0]; c.materials.append(m)
    for (u0, u1) in ([(0, 1)] if burn is None else [(0, burn - .018), (burn + .018, 1)]):
        s = c.splines.new("POLY"); K = 60; s.points.add(K - 1)
        for i in range(K):
            u = u0 + (u1 - u0) * i / (K - 1); p = A.lerp(Bv, u); d = 0 if burn is None else .05 * max(0, 1 - abs(u - burn) / .16) ** 2 * (1 if u < burn else -.6); s.points[i].co = (p.x + d * .3, p.y + d, p.z - sag * 4 * u * (1 - u), 1); s.points[i].radius = 1 + .12 * math.sin(i * 2.4)
    o = D.objects.new("str", c); bpy.context.collection.objects.link(o); return A.lerp(Bv, burn or .5)


def ember(p, big=1.):
    e = lambda n, col, k: (lambda m: (setattr(m[2].inputs["Emission Color"], "default_value", col), setattr(m[2].inputs["Emission Strength"], "default_value", k), m[0])[-1])(mat(n, (0, 0, 0, 1), 1))
    core = e("em", (1, .20, .02, 1), 14); rn = random.Random(5); fl = D.materials.new("fl"); fl.use_nodes = True; N, L = fl.node_tree.nodes, fl.node_tree.links; N.clear()   # flame: hot low, red at the tips, thin at the edges
    out, mx, tr, em, lw, tc, sp, cr, pw, mu, fa = [N.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "LayerWeight", "TexCoord", "SeparateXYZ", "ValToRGB", "Math", "Math", "ValToRGB")]
    L.new(tc.outputs["Generated"], sp.inputs[0]); L.new(sp.outputs[2], cr.inputs[0]); q = cr.color_ramp; q.elements[0].color = (.12, .20, 1, 1); q.elements[1].color = (1, .07, .0, 1); q.elements[1].position = 1; k = q.elements.new(.16); k.color = (1, .50, .10, 1); k = q.elements.new(.55); k.color = (1, .30, .03, 1)
    L.new(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = 3.4; lw.inputs[0].default_value = .5; pw.operation = "SUBTRACT"; pw.inputs[0].default_value = 1; L.new(lw.outputs["Facing"], pw.inputs[1]); mu.operation = "POWER"; L.new(pw.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = 1.5
    L.new(sp.outputs[2], fa.inputs[0]); fa.color_ramp.elements[0].color = (.25,) * 3 + (1,); fa.color_ramp.elements[1].color = (0, 0, 0, 1); k = fa.color_ramp.elements.new(.3); k.color = (1, 1, 1, 1); mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(mu.outputs[0], mm.inputs[0]); L.new(fa.outputs[0], mm.inputs[1])
    L.new(mm.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    for s in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.014 * big, location=(p.x + s * .024, p.y + s * .006, p.z)); bpy.context.object.data.materials.append(core)
    for i, (h, w, dx) in enumerate(((.30, .040, 0), (.20, .030, .022), (.17, .026, -.026), (.12, .022, .045))):   # small tongues of flame
        o = lathe("fl", [(0, 0)] + [(w * math.sin(math.pi * u ** .6) * (1 - .15 * u), h * u) for u in [k / 14 for k in range(1, 14)]] + [(0, h)], fl, 24); o.location = (p.x + dx, p.y, p.z - .004); sw = o.data.vertices
        for v in sw: v.co.x += .03 * math.sin(v.co.z * 26 + i * 2) * (v.co.z / h) ** 1.4
        o.scale = (big, big, big); o.rotation_euler = (rn.uniform(-.1, .1), dx * 5, 0); o.visible_shadow = False
    for _ in range(34): k = rn.random(); bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=rn.uniform(.0015, .0045) * big, location=(p.x + rn.gauss(0, .10) * (.4 + k), p.y + rn.gauss(0, .07), p.z + .05 + .62 * k * k)); bpy.context.object.data.materials.append(core)
    l = D.lights.new("em", "POINT"); l.energy = 4.5 * big; l.color = (1, .38, .1); l.shadow_soft_size = .05; o = D.objects.new("em", l); bpy.context.collection.objects.link(o); o.location = (p.x, p.y - .02, p.z + .1)


def flap(num, x, y, tilt=.30, s=1.):
    """An old split-flap counter: one black drum card per digit."""
    root = D.objects.new("flap", None); bpy.context.collection.objects.link(root); bx = mat("case", (.03, .03, .034, 1), .3, .6)[0]; cd = mat("card", (.016, .016, .018, 1), .42)[0]; dg = mat("dig", (1, .97, .9, 1), .5, 0, Emission_Color=(1, .93, .82, 1), Emission_Strength=.55)[0]; st = mat("axle", (.6, .6, .62, 1), .25, 1)[0]
    def box(loc, dim, m, bev=.012): bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = dim; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3; o.data.materials.append(m); o.parent = root; return o
    n = len(num); box((0, .09, .30), (n * .30 + .14, .16, .60), bx, .03)
    for i, ch in enumerate(num):
        cx = (i - (n - 1) / 2) * .30; box((cx, .0, .172), (.275, .03, .232), cd); box((cx, .0, .412), (.275, .03, .232), cd)
        t = text(ch, dg, .52, .0015); t.location = (cx, -.0165, .292); t.rotation_euler = (math.radians(90), 0, 0); t.parent = root; box((cx, -.012, .292), (.28, .02, .007), cd, .001)
        for q in (-1, 1): box((cx + q * .142, -.012, .292), (.016, .03, .05), st, .003)
    root.location = (x, y, .0); root.rotation_euler = (-tilt * .3, 0, 0); root.scale = (s, s, s); return root


def world(spp=24):
    X.start(0); font(SP + "/archc.ttf"); bpy.context.scene.view_settings.exposure = 0
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.0016, .0012, .003, 1)
    plane(30, (0, 5.5, 3), mat("room", (.05, .04, .07, 1), .8)[0], (math.radians(90), 0, 0)); light((-3.2, 3.2, 2.4), (-2.2, 5.5, 1.6), 1, 90, (1, .06, .36)); light((3.2, 3.2, 2.4), (2.4, 5.5, 1.6), 1, 60, (.22, .14, 1))
    m, nt, p = mat("table", (.10, .043, .022, 1), .36, 0, Coat_Weight=.12, Coat_Roughness=.35); N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.8, 5, 1); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 3.2; ns.inputs["Detail"].default_value = 9; ns.inputs["Distortion"].default_value = .6
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.018, .008, .006, 1); cr.color_ramp.elements[1].color = (.105, .042, .021, 1); cr.color_ramp.elements[0].position = .33; cr.color_ramp.elements[1].position = .72
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], ns.inputs[0]); L.new(ns.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], p.inputs["Base Color"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .25; b.inputs["Distance"].default_value = .01; L.new(ns.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); L.new(ns.outputs[0], p.inputs["Roughness"])
    plane(9, (0, 0, 0), m)


def lamp(x=0, y=0, z=2.2, power=150):
    sh = lathe("shade", [(.07, .34), (.10, .33), (.12, .27), (.5, .02), (.52, 0), (.505, 0), (.10, .25)], mat("shade", (.02, .02, .022, 1), .3, .3, Coat_Weight=.5)[0], 96); sh.location = (x, y, z)
    m = mat("bulb", (0, 0, 0, 1), 1); m[2].inputs["Emission Color"].default_value = (1, .62, .30, 1); m[2].inputs["Emission Strength"].default_value = 26; bpy.ops.mesh.primitive_uv_sphere_add(radius=.085, location=(x, y, z + .07)); o = bpy.context.object; o.data.materials.append(m[0]); o.visible_shadow = False
    s = D.lights.new("sp", "SPOT"); s.energy = power * 4; s.color = (1, .74, .48); s.spot_size = math.radians(100); s.spot_blend = .5; s.shadow_soft_size = .09; o = D.objects.new("sp", s); bpy.context.collection.objects.link(o); o.location = (x, y, z + .06)
    c = D.curves.new("cord", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .012; q = c.splines.new("POLY"); q.points.add(1); q.points[0].co = (x, y, z + .3, 1); q.points[1].co = (x, y, z + 5, 1); o = D.objects.new("cord", c); bpy.context.collection.objects.link(o); c.materials.append(D.materials["shade"])


def folder(loc, rot, title, sub):
    root = D.objects.new("fo", None); bpy.context.collection.objects.link(root); m = mat("manila" + title, (.62, .40, .18, 1), .8)[0]
    for i, (dx, dz) in enumerate(((0, .004), (.02, .014))): o = mesh("f", [(-.62, -.42, dz), (.62, -.42, dz), (.62, .42, dz + .004), (-.62, .42, dz + .004)], [(0, 1, 2, 3)], m, False); o.location.x = dx; o.parent = root
    a = text(title, mat("st" + title, PK, .7)[0], .22, .0004, (0, .06, .021)); a.parent = root; X.FONT, k = D.fonts.load(SP + "/archt.ttf"), X.FONT; e = text(sub, mat("sb" + title, INK, .7)[0], .075, .0004, (0, -.14, .021)); e.parent = root; X.FONT = k; root.location = loc; root.rotation_euler = (0, 0, rot)


def scatter():
    folder((.62, 1.45, .0), -.16, "THE HEAT", "MUSCAT HEIST   EP.07"); b = ball(.115); b.location = (-1.30, .98, .117); b.rotation_euler = (1, .4, .2)


def build(shot):
    world(); a, h = photo("aamir", (-.60, 0, 0), .075), photo("hassan", (.60, -.06, .0), -.06)
    if shot in ("wide", "string"): pa, pb = pin(-.58, .50), pin(.62, .45)
    if shot == "wide":
        string(pa, pb); lamp(0, .75, 1.72, 62); scatter(); cam((-.18, -2.75, 2.35), (.02, .46, .20), 33, (0, .1, .05), 3.2)
    if shot == "string":
        p = string(pa, pb, .02, .0085, .47); ember(p, .95); lamp(0, .1, 2.6, 46); cam((.05, -1.45, 1.28), (.02, .26, .10), 30, p, 2.2)
    if shot in ("count", "end"):
        for o in (a, h): o.location.y += .62
        pin(-.58, 1.12); pin(.62, 1.07); flap(PTS[0], -.61, -.62, s=1.0); flap(PTS[1], .61, -.65, s=1.0); lamp(0, .35, 2.5, 92); light((0, -3, 2.2), (0, -.6, .3), 1.6, 20, (1, .82, .66))
        cam((0, -2.55, 3.0), (0, .10, .10), 32, (0, -.1, .2), 5) if shot == "count" else cam((0, -2.9, 3.15), (0, .78, .10), 31, (0, 0, .2), 5)


if __name__ == "__main__":
    for s in sys.argv[1:]: build(s); bpy.context.scene.render.use_motion_blur = False; bpy.context.scene.render.filepath = f"{X.OUT}/{s}.png"; bpy.ops.render.render(write_still=True); print("DONE", s, flush=True)
