# -*- coding: utf-8 -*-
"""HEADLINERS teaser, THE NEEDLE (Thu 31 Dec): a record player on the how-it-works table, in the same daylight. The needle comes down, the music starts, a padel ball
hops on every beat, and the sleeve with the logo lies beside it. Table, light, materials and render settings are headliners-how3d.py's own source, run up to its moves.
  PH=<poly haven> W=648 SPP=14 OUT=<dir> python3.13 ops/headliners-needle3d.py <first> <last> [step]"""
import math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = 60 / 130.; FPS = 24; TOUCH = 3.4 * B; CUT1 = 4 * B; CUT2 = 9 * B; DUR = 19 * B; N = round(DUR * FPS)
if __name__ == "__main__":
    src = open(ROOT + "/ops/headliners-how3d.py").read(); a, rest = src.split("    # ---- the moves"); light = rest[rest.index("    su = D.lights.new"):rest.index("    cam = D.cameras.new")]; rend = rest[rest.index('    S.render.engine'):rest.index("    for n in range(int(sys.argv[1])")]
    G = {"__name__": "__main__", "__file__": ROOT + "/ops/headliners-how3d.py"}; exec(compile(a, "how", "exec"), G); globals().update({k: v for k, v in G.items() if not k.startswith("__") and k not in ("B", "N", "DUR", "src")})
    keep = {"table", "table2", "sl", "sleeve", "lp", "lpv", "lpl", "lph"}
    for o in list(D.objects):
        if o.name.split(".")[0] not in keep: D.objects.remove(o)
    cyl = lambda n, r, z0, z1, m, x=0, y=0, par=None, bev=.03, seg=96: (M.primitive_cylinder_add(radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2), vertices=seg), setattr(bpy.context.object, "name", n), bpy.context.object.data.materials.append(m), bevel(bpy.context.object, bev), setattr(bpy.context.object, "parent", par), bpy.context.object)[-1]
    def bevel(o, w):
        q = o.modifiers.new("b", "BEVEL"); q.width = w; q.segments = 4; q.limit_method = "ANGLE"; o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); w_ = o.modifiers.new("w", "WEIGHTED_NORMAL")
    alu = mat("alu", (.62, .62, .61), .33, Metallic=1., Anisotropic=.6); dark = mat("dark", (.018, .018, .019), .42); paint = mat("paint", (.60, .57, .50), .48, bump=.05); steel = mat("steel", (.72, .72, .72), .2, Metallic=1.); rub = mat("rub", (.012, .012, .012), .8)
    T0 = D.objects["table"]
    for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): q = T0.copy(); link(q); q.location = (T0.location.x + 16.6 * i, T0.location.y + 16.6 * j, T0.location.z)      # the picture repeats without a join
    # the deck
    PY = 1.2; TOP = .95; M.primitive_cube_add(size=1, location=(.15, PY, .55)); o = bpy.context.object; o.scale = (8., 6.7, .8); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(paint); bevel(o, .14)
    for x, y in ((-3.3, -1.6), (3.6, -1.6), (-3.3, 4), (3.6, 4)): cyl("foot", .34, 0, .2, rub, x, y)
    CX, CY = -.70, 1.25; cyl("plat", 2.86, TOP, TOP + .20, alu, CX, CY, bev=.05, seg=192); cyl("mat", 2.70, TOP + .19, TOP + .225, rub, CX, CY, bev=.01, seg=128); Z = TOP + .225
    cyl("spindle", .055, Z, Z + .16, steel, CX, CY, bev=.02); cyl("knob", .30, TOP, TOP + .17, alu, 3.45, -.55); cyl("knob2", .17, TOP, TOP + .12, dark, 3.45, .25)
    # the arm, built along -y from its pivot
    PX, PY2, L, HZ = 3.25, 3.35, 4.75, TOP + .62; d = math.hypot(PX - CX, PY2 - CY); rr = 2.42; ca = (L * L + d * d - rr * rr) / (2 * L * d); base = math.atan2(CY - PY2, CX - PX); ang = base + math.acos(ca) + math.pi / 2
    if math.hypot(PX + L * math.cos(ang - math.pi / 2) - CX, PY2 + L * math.sin(ang - math.pi / 2) - CY) > 2.6: ang = base - math.acos(ca) + math.pi / 2
    cyl("tower", .46, TOP, TOP + .30, dark, PX, PY2); cyl("tower2", .22, TOP + .28, HZ - .06, alu, PX, PY2); AR = empty("arm"); AR.location = (PX, PY2, HZ); AR.rotation_mode = "ZXY"
    def tube(n, pts, r, m, par): cu = D.curves.new(n, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 6; s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); [setattr(q, "co", (*p, 1)) for q, p in zip(s.points, pts)]; cu.materials.append(m); cu.use_fill_caps = True; o = link(D.objects.new(n, cu)); o.parent = par; return o
    tube("rod", [(0, .9, 0), (0, -L + .62, 0)], .062, steel, AR); w_ = cyl("weight", .27, -.28, .28, dark, par=AR); w_.rotation_euler = (math.pi / 2, 0, 0); w_.location = (0, .95, 0); g_ = cyl("gim", .20, -.13, .13, dark, par=AR); g_.location = (0, 0, 0)
    M.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (.34, .95, .07); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(dark); bevel(o, .025); o.location = (0, -L + .22, -.02); o.parent = AR
    M.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (.24, .42, .20); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat("cart", (.72, .10, .02), .4)); bevel(o, .02); o.location = (0, -L + .10, -.155); o.parent = AR
    tip = HZ - (Z + .037); tube("cant", [(0, -L + .12, -.25), (0, -L - .02, -tip)], .014, steel, AR); tube("lift", [(.17, -L + .1, 0), (.30, -L - .10, .03), (.34, -L - .22, .10)], .018, steel, AR)
    # the ball: felt, and the seam a real ball has
    BL = empty("ball"); M.primitive_uv_sphere_add(segments=96, ring_count=64, radius=.60); o = bpy.context.object; o.parent = BL; fe = mat("felt", (.52, .68, .055), .95, Sheen_Weight=.6, Sheen_Roughness=.5); nt = fe.node_tree; pp = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 26; nz.inputs["Detail"].default_value = 8; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .8; bp.inputs["Distance"].default_value = .02; ra = nt.nodes.new("ShaderNodeValToRGB"); ra.color_ramp.elements[0].color = (.36, .50, .03, 1); ra.color_ramp.elements[1].color = (.62, .78, .09, 1); ra.color_ramp.elements[0].position = .35; ra.color_ramp.elements[1].position = .65
    for x, y in ((tc.outputs["Object"], nz.inputs[0]), (nz.outputs[0], bp.inputs["Height"]), (bp.outputs[0], pp.inputs["Normal"]), (nz.outputs[0], ra.inputs[0]), (ra.outputs[0], pp.inputs["Base Color"])): nt.links.new(x, y)
    fe.diffuse_color = (.5, .7, .05, 1); o.data.materials.append(fe); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); hr = o.modifiers.new("h", "PARTICLE_SYSTEM"); ps = hr.particle_system.settings; ps.type = "HAIR"; ps.count = 9000; ps.hair_length = .035; ps.brownian_factor = .012; ps.root_radius = .004; ps.tip_radius = .002; ps.radius_scale = 1; ps.child_type = "NONE"
    q = .44; sm_ = [(q * math.cos(a_) + (1 - q) * math.cos(3 * a_), q * math.sin(a_) - (1 - q) * math.sin(3 * a_), 2 * math.sqrt(q * (1 - q)) * math.sin(2 * a_)) for a_ in (2 * math.pi * i / 200 for i in range(201))]; tube("seam", [tuple(.603 * c / math.sqrt(sum(v * v for v in p)) for c in p) for p in sm_], .017, mat("seamw", (.80, .80, .74), .8), BL)
    SL.location = (-.15, -5.35, .0); SL.rotation_euler = (0, math.pi, .05); SL.location.z = .075
    BX, BY = 3.25, -1.45
    hop = lambda t: 0 if t < CUT1 else .62 * 4 * u * (1 - u) if (u := ((t - CUT1) % B) / .20) < 1 else .05 * 4 * v * (1 - v) if (v := (((t - CUT1) % B) - .20) / .06) < 1 else 0
    for n in range(-1, N + 2):
        t = n / FPS; k = ss(bk(t, .35, TOUCH)); R.location = (CX, CY, Z); R.rotation_euler = (0, 0, -3.49 * t + 1.0); R.scale = (1, 1, 1); AR.rotation_euler = (math.radians(-5.2) * (1 - k), 0, ang - .012 * t / DUR); BL.location = (BX, BY, TOP + .60 + hop(t)); b_ = max(0, math.floor((t - CUT1) / B)) + min(1, max(0, ((t - CUT1) % B) / .20)) * (t > CUT1); BL.rotation_euler = (.5 + .33 * b_, .3 + .12 * b_, .4)
        for o in (R, AR, BL): o.keyframe_insert("location", frame=n); o.keyframe_insert("rotation_euler", frame=n)
    for o in D.objects:
        if o.animation_data and o.animation_data.action:
            ac = o.animation_data.action; fcs = ac.fcurves if hasattr(ac, "fcurves") else [fc for l in ac.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
            for fc in fcs:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    light = light.replace("ctr = Vector((0, .1, 0))", "ctr = Vector((0, .1, 0)) + ax * 1.9"); assert "ax * 1.9" in light      # the window bar falls between the deck and the sleeve
    exec(compile("if 1:\n" + light, "light", "exec"), globals()); hh = lambda n, q: .5 * math.sin(n * .047 + q) + .3 * math.sin(n * .113 + q * 2.3) + .2 * math.sin(n * .271 + q * 3.9)
    nd = Vector((PX + L * math.cos(ang - math.pi / 2), PY2 + L * math.sin(ang - math.pi / 2), Z + .1)); print("needle", tuple(nd), "r", math.hypot(nd.x - CX, nd.y - CY), flush=True)
    SH = [(0, CUT1, 100, nd + Vector((-3.2, -8.2, 4.2)), nd + Vector((-3.0, -7.6, 3.7)), nd + Vector((-.25, .3, .15)), nd, 3.2, .10), (CUT1, CUT2, 62, Vector((6.2, -11.8, 5.4)), Vector((5.6, -11.2, 5.0)), Vector((1.75, 0, .95)), Vector((BX, BY, 1.6)), 4., .10), (CUT2, 99, 58, Vector((-.3, -9.6, 22.6)), Vector((.1, -9.2, 21.6)), Vector((0, -5.6, 0)), Vector((0, -5, 0)), 5.6, .11)]; CM = []
    for a_, b_, lens, e0, e1, at, fo, fs, am in SH:
        cam = D.cameras.new("C"); co = link(D.objects.new("C", cam)); cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 24; cam.lens = lens; cam.dof.use_dof = True; cam.dof.aperture_fstop = fs; CM.append(co)
        for n in range(int(a_ * FPS) - 2, int(min(b_, DUR) * FPS) + 3): k = bk(n / FPS, a_, min(b_, DUR)); e = e0.lerp(e1, k) + Vector((hh(n, 1), hh(n, 2), hh(n, 3))) * am; q = at + Vector((hh(n, 4), hh(n, 5), 0)) * am * .4; co.location = e; co.rotation_euler = (q - e).to_track_quat("-Z", "Y").to_euler(); cam.dof.focus_distance = (fo - e).length; co.keyframe_insert("location", frame=n); co.keyframe_insert("rotation_euler", frame=n); cam.dof.keyframe_insert("focus_distance", frame=n)
    exec(compile("if 1:\n" + rend, "rend", "exec"), globals())
    for n in range(int(sys.argv[1]), min(N, int(sys.argv[2])), int(sys.argv[3]) if len(sys.argv) > 3 else 1):
        fn = f"{OUT}/{n:04d}.png"
        if os.path.exists(fn): continue
        t = n / FPS; S.camera = CM[0 if t < CUT1 else 1 if t < CUT2 else 2]; S.frame_set(n); S.render.filepath = fn; bpy.ops.render.render(write_still=True); print(n, flush=True)
