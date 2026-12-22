# -*- coding: utf-8 -*-
"""Stage props for the rockstar portrait, rendered on nothing: sunglasses seen straight on, a vocal mic on its stand.
  OUT=dir $SP/bv/bin/python ops/headliners-props3d.py     (glasses.png: frame width = 80% of the picture)"""
import importlib.util, math, os
import bpy
from mathutils import Vector
s = importlib.util.spec_from_file_location("f3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "headliners-film3d.py")); X = importlib.util.module_from_spec(s); s.loader.exec_module(X)
D = bpy.data


def studio(w, h, scale):
    X.start(0); sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; sc.render.use_motion_blur = False; sc.cycles.samples = 96; sc.view_settings.exposure = 0
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.03, .02, .05, 1); c = X.CAM; c.data.type = "ORTHO"; c.data.ortho_scale = scale; c.location = (0, -6, 0); c.rotation_euler = (math.radians(90), 0, 0); c.data.dof.use_dof = False; c.data.sensor_fit = "HORIZONTAL"


def glasses():
    studio(1000, 420, 1.25); bk = X.mat("ac", (.006, .006, .007, 1), .16, 0, Coat_Weight=1, Coat_Roughness=.05)[0]; ln = X.mat("lens", (.004, .004, .006, 1), .03, 0, Specular_IOR_Level=.9)[0]
    P = [(-.215, .10), (-.12, .128), (.0, .128), (.13, .118), (.205, .085), (.20, .02), (.17, -.09), (.10, -.142), (-.01, -.155), (-.12, -.138), (-.185, -.08), (-.215, .02)]      # one lens, nose at +x, its outer corner lifted
    for sx in (1, -1):
        c = D.curves.new("rim", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .021; c.bevel_resolution = 6; q = c.splines.new("BEZIER"); q.bezier_points.add(len(P) - 1); q.use_cyclic_u = True
        for b, (x, z) in zip(q.bezier_points, P): b.co = (sx * (x - .258), .10 * ((x - .258) / .5) ** 2, z); b.handle_left_type = b.handle_right_type = "AUTO"
        o = D.objects.new("rim", c); bpy.context.collection.objects.link(o); c.materials.append(bk); o.scale = (1, 1, 1)
        me = o.to_mesh(); N = 96; pts = []; bp = q.bezier_points
        from mathutils.geometry import interpolate_bezier
        bpy.context.view_layer.update()
        for i in range(len(bp)): a, b = bp[i], bp[(i + 1) % len(bp)]; pts += interpolate_bezier(a.co, a.handle_right, b.handle_left, b.co, 9)[:-1]
        cx, cz = sum(p.x for p in pts) / len(pts), sum(p.z for p in pts) / len(pts); v, f = [], []; R = 14; n = len(pts)
        for r in range(R + 1):
            for p in pts: u = r / R; x = cx + (p.x - cx) * u; z = cz + (p.z - cz) * u; v.append((x, .10 * (x / .5) ** 2 - .055 * (1 - u * u), z))
        f = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(R) for i in range(n)]; X.mesh("lens", v, f, ln)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * -.468, .14, .098)); t = bpy.context.object; t.scale = (.026, .22, .040); t.data.materials.append(bk); m = t.modifiers.new("b", "BEVEL"); m.width = .008; m.segments = 3
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.010, location=(sx * -.458, .055, .105)); t = bpy.context.object; t.scale = (1.5, .5, .8); t.data.materials.append(X.mat("st", (.8, .8, .82, 1), .15, 1)[0])
    c = D.curves.new("br", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .021; c.bevel_resolution = 6; q = c.splines.new("BEZIER"); q.bezier_points.add(2)
    for b, p in zip(q.bezier_points, ((-.06, 0, .052), (0, -.012, .078), (.06, 0, .052))): b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    o = D.objects.new("br", c); bpy.context.collection.objects.link(o); c.materials.append(bk)
    X.light((-3, -3.2, 1.1), (0, 0, 0), .5, 260, (1, .10, .03), 2.6); X.light((3, -3.2, 1.1), (0, 0, 0), .5, 260, (.08, .30, 1), 2.6); X.light((0, -2, 3), (0, 0, 0), 2, 60, (1, .9, .8))
    bpy.context.scene.render.filepath = X.OUT + "/glasses.png"; bpy.ops.render.render(write_still=True)


def mic():
    studio(700, 1000, 2.8); ch = X.mat("ch", (.62, .62, .66, 1), .22, 1); bl = X.mat("bl", (.012, .012, .014, 1), .34, .2, Coat_Weight=.5)[0]; st = X.mat("st2", (.10, .10, .11, 1), .3, .9)[0]
    m, nt, p = ch; N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (64, 34, 1); ck = N.new("ShaderNodeTexBrick"); ck.offset = .5; ck.inputs["Scale"].default_value = 1; ck.inputs["Mortar Size"].default_value = .16; ck.inputs["Mortar Smooth"].default_value = .7; ck.inputs["Brick Width"].default_value = 1; ck.inputs["Row Height"].default_value = 1; ck.inputs["Color1"].default_value = ck.inputs["Color2"].default_value = (0, 0, 0, 1); ck.inputs["Mortar"].default_value = (1, 1, 1, 1); L.new(tc.outputs["UV"], mp.inputs[0]); L.new(mp.outputs[0], ck.inputs[0]); bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .03; L.new(ck.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], p.inputs["Normal"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.02, .02, .022, 1); mx.inputs[7].default_value = (.72, .72, .76, 1); L.new(ck.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], p.inputs["Base Color"])
    root = D.objects.new("mic", None); bpy.context.collection.objects.link(root); bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=.30); b = bpy.context.object; bpy.ops.object.shade_smooth(); b.scale = (1, 1, 1.06); b.data.materials.append(m); b.parent = root
    a = X.lathe("col", [(.302, -.035), (.318, -.03), (.318, .035), (.302, .04)], X.mat("ring", (.75, .75, .78, 1), .15, 1)[0], 96); a.parent = root
    a = X.lathe("body", [(.27, -.16), (.272, -.22), (.235, -.34), (.20, -.52), (.155, -1.2), (.14, -1.24), (0, -1.24)], bl, 96); a.parent = root; root.location = (0, 0, .85); root.rotation_euler = (math.radians(-38), math.radians(20), 0)
    c = D.curves.new("std", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .045; q = c.splines.new("POLY"); q.points.add(1); q.points[0].co = (-.30, .45, .02, 1); q.points[1].co = (-.36, .5, -3, 1); o = D.objects.new("std", c); bpy.context.collection.objects.link(o); c.materials.append(st); bpy.ops.mesh.primitive_uv_sphere_add(radius=.10, location=(-.29, .42, .06)); bpy.context.object.data.materials.append(st)
    X.light((-3, -1.4, 1.4), (0, 0, .6), 1.2, 230, (1, .13, .04)); X.light((3, -1.4, 1.4), (0, 0, .6), 1.2, 230, (.10, .34, 1)); X.light((0, -4, 3), (0, 0, .6), 1.5, 120, (1, .9, .8)); bpy.context.scene.render.filepath = X.OUT + "/mic.png"; bpy.ops.render.render(write_still=True)



def room(cols, scale, k):
    """Something for chrome to reflect: a room of coloured patches."""
    nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale; cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; e = cr.color_ramp.elements
    while len(e) < len(cols): e.new(1)
    for i, c in enumerate(cols): e[i].position = i / len(cols); e[i].color = (*c, 1)
    sp = N.new("ShaderNodeSeparateColor"); L.new(tc.outputs["Generated"], vo.inputs[0]); L.new(vo.outputs["Color"], sp.inputs[0]); L.new(sp.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], N["Background"].inputs[0]); N["Background"].inputs[1].default_value = k


def ball():
    """A mirror ball: flat tiles, each catching something else."""
    studio(700, 700, 2.4); import random; r = random.Random(3); m = X.mat("mir", (.92, .92, .95, 1), .03, 1)[0]; v, f = [], []; R = 26
    for j in range(R):
        t0, t1 = math.pi * j / R, math.pi * (j + 1) / R; n = max(4, round(2 * R * math.sin((t0 + t1) / 2)))
        for i in range(n):
            a0, a1 = 2 * math.pi * (i + .06) / n, 2 * math.pi * (i + .94) / n; u0, u1 = t0 + (t1 - t0) * .06, t0 + (t1 - t0) * .94; k = len(v); w = r.uniform(-.035, .035)
            for a, u, s_ in ((a0, u0, 1), (a1, u0, 1), (a1, u1, -1), (a0, u1, -1)): q = 1 + w * s_ * .5 + (r.uniform(-.012, .012)); v.append((q * math.sin(u) * math.cos(a), q * math.sin(u) * math.sin(a), q * math.cos(u)))
            f.append((k, k + 1, k + 2, k + 3))
    room([(.02, .01, .04), (.9, .05, .35), (.03, .01, .06), (1, .45, .08), (.06, .01, .10), (1, .85, .7), (.02, .01, .05), (.35, .06, .9), (.05, .02, .03)], 5, 1.1); X.mesh("ball", v, f, m, False); bpy.ops.mesh.primitive_uv_sphere_add(radius=.965); bpy.context.object.data.materials.append(X.mat("core", (.01, .01, .012, 1), .5)[0])
    for i in range(26): a = r.uniform(0, 6.28); X.light((5 * math.cos(a), -2.5 - 3 * r.random(), 5 * math.sin(a)), (0, 0, 0), r.uniform(.4, 1.5), r.uniform(60, 260), r.choice(((1, .12, .4), (1, .55, .12), (1, .9, .75), (.45, .12, 1), (1, .3, .1))))
    save("ball")


def chain():
    """A heavy gold curb chain hanging in a U, seen from the front: neck to breastbone."""
    studio(1000, 900, 1.35); g = X.mat("gold", (1, .56, .14, 1), .14, 1)[0]; N = 54; hw, dp = .40, .66
    pt = lambda u: Vector((hw * math.sin(u) * (1 - .10 * (u / 1.75) ** 4), .30 * (1 - math.cos(u)) ** 1.0 - .22, -dp * (math.cos(u) - math.cos(1.75)) / (1 - math.cos(1.75)) + .30))
    for i in range(N):
        u = -1.75 + 3.5 * (i + .5) / N; p = pt(u); d = (pt(u + .01) - pt(u - .01)).normalized(); bpy.ops.mesh.primitive_torus_add(major_radius=.0265, minor_radius=.0092, major_segments=40, minor_segments=14); o = bpy.context.object; o.scale = (1.35, .92, 1); o.data.materials.append(g); bpy.ops.object.shade_smooth()
        o.rotation_euler = d.to_track_quat("X", "Y").to_euler(); o.rotation_euler.rotate_axis("X", math.radians(62 if i % 2 else 28)); o.location = p
    X.light((-3, -3, 2), (0, 0, 0), 1, 300, (1, .9, .7)); X.light((3, -3, 1.4), (0, 0, 0), 1, 260, (.45, .62, 1)); X.light((0, -4, 3), (0, 0, 0), .6, 200, (1, .95, .85)); X.light((0, -2, -3), (0, 0, 0), 2, 60, (1, .6, .3)); save("chain")


def oldmic():
    """The ribbed stage microphone of the forties."""
    studio(700, 1000, 2.8); c = X.mat("cr", (.82, .82, .86, 1), .12, 1)[0]; dk = X.mat("dk", (.02, .02, .025, 1), .6)[0]
    def cap(w, d, h, z, m, x0=0): bpy.ops.mesh.primitive_cube_add(size=1, location=(x0, 0, z)); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new("b", "BEVEL"); b.width = min(w, h, d) * .48; b.segments = 10; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
    room([(.02, .02, .05), (.05, .09, .25), (.01, .01, .02), (.5, .36, .2), (.02, .04, .12)], 1.6, 1.0); root = D.objects.new("r", None); bpy.context.collection.objects.link(root); ps = [cap(.50, .40, .98, .80, dk)]
    for i in range(7): x = (i - 3) * .082; h = 1.02 - .055 * (i - 3) ** 2 * .55; ps.append(cap(.040, .50 - .030 * (i - 3) ** 2 * .7, h, .80, c, x))
    for z in (.62, .80, .98): ps.append(cap(.60, .47, .038, z, c))
    ps.append(cap(.62, .50, .10, .30, c)); ps.append(cap(.20, .20, .26, .14, c))
    for o in ps: o.parent = root
    root.rotation_euler = (math.radians(-10), 0, math.radians(-16)); k = X.lathe("st", [(.05, -3), (.05, .10), (.085, .10), (.085, .02)], c, 48); X.light((-3, -2, 2), (0, 0, .8), 1, 200, (1, .78, .5)); X.light((3, -2, 1.4), (0, 0, .8), 1.4, 160, (.2, .38, 1)); X.light((0, -4, 2), (0, 0, .8), .8, 90, (1, .9, .8)); save("oldmic")


def lantern():
    """A pierced metal lantern, lit from inside."""
    studio(500, 900, 1.5); br = X.mat("brass", (.55, .26, .08, 1), .28, 1)[0]; gl = D.materials.new("gl"); gl.use_nodes = True; b = gl.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (1, .4, .08, 1); b.inputs["Emission Color"].default_value = (1, .36, .06, 1); b.inputs["Emission Strength"].default_value = 3.6; n = 8
    P = [(.10, -.92), (.30, -.86), (.34, -.80), (.40, .10), (.44, .16), (.30, .34), (.12, .62), (.06, .66), (.05, .74), (0, .76)]; X.lathe("in", [(0, -.80), (.31, -.79), (.37, .10), (.27, .30), (.10, .56), (0, .6)], gl, n)
    for a, z in ((P[0:3], 0), (P[3:5], 0), (P[6:], 0)): X.lathe("m", [(0, a[0][1] - .005)] + a, br, n if a[0][0] > .2 else 40)
    def rod(a, b_, r): q = D.curves.new("rod", "CURVE"); q.dimensions = "3D"; q.bevel_depth = r; s_ = q.splines.new("POLY"); s_.points.add(1); s_.points[0].co = (*a, 1); s_.points[1].co = (*b_, 1); o = D.objects.new("rod", q); bpy.context.collection.objects.link(o); q.materials.append(br)
    ring = lambda R, z, j: (R * math.cos(2 * math.pi * j / n), R * math.sin(2 * math.pi * j / n), z)
    for j in range(n):
        rod(ring(.34, -.80, j), ring(.41, .12, j), .016); rod(ring(.44, .16, j), ring(.12, .62, j), .014)
        for q in range(4):
            z0, z1 = -.80 + .225 * q, -.80 + .225 * (q + 1); r0, r1 = .34 + .07 * q / 4, .34 + .07 * (q + 1) / 4; rod(ring(r0, z0, j), ring(r1, z1, j + 1), .0075); rod(ring(r0, z0, j + 1), ring(r1, z1, j), .0075)
    rod((0, 0, .74), (0, 0, 3), .010); X.light((-2, -3, 1), (0, 0, 0), 1, 60, (1, .7, .4)); X.light((2, -3, 1), (0, 0, 0), 1, 40, (.1, .7, .65)); save("lantern")


def save(n): bpy.context.scene.render.filepath = f"{X.OUT}/{n}.png"; bpy.ops.render.render(write_still=True); print("DONE", n, flush=True)


import sys
for n in sys.argv[1:] or ("glasses", "mic", "ball", "chain", "oldmic", "lantern"): globals()[n]()
