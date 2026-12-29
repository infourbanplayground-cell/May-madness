#!/usr/bin/env python3
"""EP.09, THE CLIMB: one staircase on the court at night, one camera move, no cuts. Every player stands as high as his points (true to scale), and the cup stands above them all on a step with no name.
python3 ops/heist-climb3d.py <work> <out> [frame,frame]   W= width, SPP= samples. Portraits: the players' own, cut out and unchanged (Aamir too)."""
import bpy, math, os, sys, json
import numpy as np
from mathutils import Vector
WK, OUT = sys.argv[1:3]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WID = int(os.environ.get("W", 720)); FPS = 30; DUR = 18.4; NF = int(DUR * FPS)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data; link = lambda o: (S.collection.objects.link(o), o)[1]
def mat(n, col, rough=.4, metal=0., **k):
    m = D.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    for a, v in k.items(): p.inputs[a.replace("_", " ")].default_value = v
    return m
def emit(n, col, s): m = D.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = s; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], o.inputs[0]); return m
def image(n, path, s=1., alpha=True):
    m = D.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); i = t.nodes.new("ShaderNodeTexImage"); i.image = D.images.load(path); i.extension = "EXTEND"; e = t.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = s; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(i.outputs[0], e.inputs[0])
    if alpha: tr = t.nodes.new("ShaderNodeBsdfTransparent"); x = t.nodes.new("ShaderNodeMixShader"); t.links.new(i.outputs[1], x.inputs[0]); t.links.new(tr.outputs[0], x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
    else: t.links.new(e.outputs[0], o.inputs[0])
    return m
def box(x0, x1, y0, y1, z0, z1, m, bev=.03):
    me = D.meshes.new("b"); v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); o = link(D.objects.new("b", me)); bpy.context.view_layer.update()
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3
    return o
def quad(w, h, m, loc, rz=0.): me = D.meshes.new("q"); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = link(D.objects.new("q", me)); o.location = loc; o.rotation_euler = (0, 0, rz); return o
def lathe(prof, m, loc, seg=120): v = [(r * math.cos(a), r * math.sin(a), z) for r, z in prof for a in (2 * math.pi * s / seg for s in range(seg))]; me = D.meshes.new("l"); me.from_pydata(v, [], [(i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s) for i in range(len(prof) - 1) for s in range(seg)]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(m); o = link(D.objects.new("l", me)); o.location = loc; return o
FONT = D.fonts.load(WK + "/c.ttf")
def text(s, size, m, loc, ex=.02): c = D.curves.new("t", "FONT"); c.body = s; c.font = FONT; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = ex; c.bevel_depth = .004; c.materials.append(m); o = link(D.objects.new("t", c)); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); return o
stone = mat("stone", (.020, .018, .040), .28, .0, Coat_Weight=.4, Coat_Roughness=.12); gold = mat("gold", (.95, .58, .16), .20, 1.); glow = emit("glow", (1., .56, .13), 1.0); cream = emit("cream", (.96, .86, .72), 1.0); edge = emit("edge", (1., .46, .12), 1.6); dim = emit("dim", (1., .62, .20), .8)
#        portrait, name, points, size of the portrait
P = [("p_mptqpbkf_ixqzu", "HAMED", 149, 2.95, 0.), ("p_mvpa1bm9_klp6c", "QUSAI", 153, 2.95, 0.), ("p_mptqpbkf_q9xn7", "ALMUNTASER", 161, 2.95, 0.), ("p_mptqpbkf_p7qv5", "HASSAN", 187, 3.20, 0.), ("p_mqf8rb1i_seau4", "AAMIR", 189, 2.95, 0.)]
PW, GAP = 2.42, 2.62; top = lambda p: 2.6 + (p - 149) * .17; X = [k * GAP for k in range(6)]; Z = [top(p[2]) for p in P] + [top(189) + 2.9]
for k, (pid, nm, pt, sz, dx) in enumerate(P):
    x, z = X[k], Z[k]; box(x - PW / 2, x + PW / 2, 0, PW, -.2, z, stone, .05); box(x - PW / 2 - .02, x + PW / 2 + .02, -.035, .02, z - .055, z - .015, edge, 0); quad(sz * .8, sz, image(pid, f"{OUT}/{pid}.png", .92), (x + dx, .10, z - .05)); box(x - PW / 2, x + PW / 2, -.03, .06, z - .30, z + .02, stone, .02)
    text(str(pt), 1.28, glow, (x, -.03, z - .92)); text(nm, .40 if len(nm) < 8 else .345, cream, (x, -.03, z - 1.66), .01)
x, z = X[5], Z[5]; box(x - PW / 2, x + PW / 2, 0, PW, -.2, z, stone, .05); box(x - PW / 2 - .02, x + PW / 2 + .02, -.035, .02, z - .055, z - .015, edge, 0); text("?", 2.1, glow, (x, -.03, z - 1.15))
cup = [(0, 0), (.42, 0), (.42, .16), (.36, .20), (.36, .30), (.16, .36), (.08, .50), (.075, .62), (.14, .70), (.30, .80), (.46, 1.02), (.53, 1.30), (.55, 1.60), (.60, 1.66), (.56, 1.67), (.50, 1.60), (.46, 1.25), (.30, .95), (0, .84)]; q = 1.35; lathe([(r * q, h * q) for r, h in cup], gold, (x, PW / 2, z))
for s in (-1, 1):
    c = D.curves.new("h", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .045 * q; c.bevel_resolution = 6; sp = c.splines.new("NURBS"); pts = [(.50, 1.48), (.72, 1.62), (.92, 1.42), (.84, 1.10), (.60, .98), (.42, 1.00)]; sp.points.add(len(pts) - 1); [setattr(sp.points[i], "co", (s * a * q, 0, b * q, 1)) for i, (a, b) in enumerate(pts)]; sp.use_endpoint_u = True; sp.order_u = 4; c.materials.append(gold); o = link(D.objects.new("h", c)); o.location = (x, PW / 2, z)
# the court at night: blue floor, white lines, glass posts, lamps, hills and the painted sky
fl = mat("court", (.010, .055, .42), .22, 0., Coat_Weight=.5, Coat_Roughness=.10); box(-60, 80, -40, 60, -.3, -.2, fl, 0); ln = mat("line", (.8, .8, .85), .5)
for y in (-7.5, -1.6, 9): box(-14, 27, y - .05, y + .05, -.2, -.195, ln, 0)
for a in (-14, 6.55, 27): box(a - .05, a + .05, -14, 9, -.2, -.194, ln, 0)
steel = mat("steel", (.02, .02, .03), .4, .8); lampm = emit("lamp", (1., .86, .66), 40.)
for a in range(-16, 31, 4): box(a - .05, a + .05, 11.9, 12.0, -.2, 4.2, steel, 0)
for h_ in (1.4, 2.8, 4.2): box(-16, 30, 11.92, 11.98, h_ - .03, h_ + .03, steel, 0)
for a in (-10, 0, 13, 23): box(a - .07, a + .07, 12.4, 12.54, -.2, 8.6, steel, 0); [box(a + d - .42, a + d + .42, 12.2, 12.5, 8.55, 8.72, lampm, .02) for d in (-.62, .62)]
rr = np.random.default_rng(5)
for dpt, hh, col, sd in ((46, 7.5, (.085, .022, .13), 1), (38, 4.6, (.040, .012, .075), 2)):
    n = 260; xs = np.linspace(-60, 80, n); g = sum(a * np.interp(xs, np.arange(-70, 95, w), rr.random(len(np.arange(-70, 95, w)))) for a, w in ((1., 17), (.45, 6), (.14, 1.6))); g = hh * (.35 + .65 * (g - g.min()) / (g.max() - g.min())); me = D.meshes.new("m"); me.from_pydata([(a, dpt, -.3) for a in xs] + [(a, dpt, b) for a, b in zip(xs, g)], [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); me.materials.append(emit(f"hill{sd}", col, 1.)); link(D.objects.new("m", me))
for a in rr.uniform(-40, 60, 130): quad(rr.uniform(.06, .16), rr.uniform(.05, .12), emit("w", (1, .62, .28), rr.uniform(1.5, 5)), (a, 37.6, rr.uniform(-.1, 1.5)))
quad(170, 104, image("sky", f"{OUT}/sky.png", .80, False), (10, 60, -12))
def light(loc, to, sx, p, col): l = D.lights.new("L", "AREA"); l.energy = p; l.color = col; l.size = sx; o = link(D.objects.new("L", l)); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light((-9, -9, 12), (5, 0, 4), 5, 900, (.50, .38, 1.)); light((24, -8, 14), (9, 0, 7), 4, 1100, (1., .42, .50)); light((X[5], -4.5, Z[5] + 6), (X[5], 1.2, Z[5] + 1), 1.6, 1500, (1., .84, .58)); light((X[5] - 3.5, -5, Z[5] + 1), (X[5], 1.2, Z[5] + 1.2), 1.2, 420, (1., .88, .70)); light((X[5] + 4, 5, Z[5] + 3), (X[5], 1.2, Z[5] + 1.2), 1.2, 700, (1., .45, .60)); light((6, 14, 10), (6, 2, 5), 9, 900, (1., .55, .28))
# one move: up the stairs, slower at each player, across the tiny step at the top, up to the cup, then all of it at once
KEY = [(0, X[0] - .9, Z[0] - 1.5, 5.2), (1.5, X[0], Z[0] + .55, 6.5), (3.5, X[1], Z[1] + .55, 6.5), (5.3, X[2], Z[2] + .55, 6.5), (6.1, X[2] + .1, Z[2] + .60, 6.5), (8.3, X[3], Z[3] + .60, 6.5), (10.1, (X[3] + X[4]) / 2 - .12, (Z[3] + Z[4]) / 2 + .35, 10.4), (11.1, (X[3] + X[4]) / 2 - .04, (Z[3] + Z[4]) / 2 + .40, 10.2), (13.0, X[5], Z[5] + .55, 8.2), (15.0, 6.2, 8.4, 33.), (18.6, 6.2, 8.7, 34.5)]
from scipy.interpolate import PchipInterpolator, CubicSpline
kt = [k[0] for k in KEY]; fx, fz, fd = [PchipInterpolator(kt, [k[j] for k in KEY]) for j in (1, 2, 3)]
def smooth(f, t, w=.32): return sum(float(f(min(max(t + w * a, 0), 18.6))) * b for a, b in ((-1.5, .06), (-1, .12), (-.5, .20), (0, .24), (.5, .20), (1, .12), (1.5, .06)))
cam = D.cameras.new("C"); C = link(D.objects.new("C", cam)); S.camera = C; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.lens = 38; cam.dof.use_dof = True; cam.dof.aperture_fstop = 1.6
def pose(t):
    x, z, d = smooth(fx, t), smooth(fz, t), smooth(fd, t); v = smooth(fx, t + .05) - smooth(fx, t - .05); far = min(1, max(0, (d - 11) / 20)); e = Vector((x - v * 2.6 * (1 - far) - .5 * (1 - far), -d, z - .9 + 1.0 * far * 0 - 1.6 * far)); a = Vector((x, 0, z)); C.location = e; C.rotation_euler = (a - e).to_track_quat("-Z", "Y").to_euler(); cam.dof.focus_distance = (a - e).length
S.render.engine = "CYCLES"; S.cycles.samples = int(os.environ.get("SPP", 40)); S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"; S.cycles.max_bounces = 5; S.cycles.transparent_max_bounces = 12; S.cycles.sample_clamp_indirect = 4; S.render.use_persistent_data = True; S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("TH", 4)); w_ = D.worlds.new("W"); S.world = w_; w_.use_nodes = True; w_.node_tree.nodes["Background"].inputs[0].default_value = (.10, .035, .16, 1); w_.node_tree.nodes["Background"].inputs[1].default_value = .5
S.render.resolution_x = WID; S.render.resolution_y = WID * 16 // 9; S.render.image_settings.file_format = "PNG"; S.view_settings.view_transform = "Standard"
if __name__ == "__main__":
    fr = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(int(os.environ.get("A", 0)), NF, int(os.environ.get("STEP", 1))); d = os.environ.get("DIR", OUT + "/f"); os.makedirs(d, exist_ok=True)
    for i in fr:
        p = f"{d}/{i:04d}.png"
        if os.path.exists(p) and len(sys.argv) < 4: continue
        pose(i / FPS); S.render.filepath = p; bpy.ops.render.render(write_still=True)
