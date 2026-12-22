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


glasses(); mic()
