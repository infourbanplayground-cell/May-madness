# -*- coding: utf-8 -*-
"""EP.09 "IT'S NOT OVER": the last ball is smashed out of the court and all five go out into the street after it. One unbroken camera, over the real Al Hail North.
In padel a ball that leaves the court is still alive until it bounces twice. The gaps between the runners are the real gaps in points (half a metre a point).
The town, cars, people and light are ops/heist-switch3d.py's; this file is the ball, the runners and the camera. Words and sound: ops/heist-ball.py.
  FONT=<ttf> UAL=<glb> OUT=<dir> W=720 SPP=10 python3 ops/heist-ball3d.py [output frames, comma separated]     (24 fps, resumable, STEP / A to share the work)"""
import os, sys, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); __src = open(ROOT + "/ops/heist-switch3d.py").read()
def _sub(a, b): 
    global __src
    assert __src.count(a) == 1, (__src.count(a), a[:80]); __src = __src.replace(a, b)
_sub("low = [(17, 31),", "low = [ST4(s)[:2] for s in (20, 60, 100, 140)] + [(17, 31),"); _sub("nearlow(x, y, 190), dist > 1500", "nearlow(x, y, 120), dist > 1500")
_sub("    # the trees, and nothing growing in the road", "    extras(C, K, X, UAL, MT, MOV, ball, car, fix, bx, bv, lay, ST4)\n    # the trees, and nothing growing in the road")
_sub("if inside(x, y, 3) or", "if inside(x, y, 3) or offst(x, y) or"); _sub("Vector((.80, -.42, -.40))", "Vector((.20, .93, -.27))")
_sub('    c = X.CAM; c.data.sensor_fit', '    [md_.update() for md_ in ()]\n    c = X.CAM; c.data.sensor_fit')
i0 = __src.index("    for f in F_:\n        t = f / FPS; E, e, psi"); i1 = __src.index("        for o, fn in MOV:"); __src = __src[:i0] + "    for f in F_:\n        t = f / FPS\n" + __src[i1:]
_sub("if t > LIT[k] + .3 else -30, 0))", "if t > LIT[k] + .3 and k != 3 else -30, 0))")
_sub("* (1 - .45 * ss((cam(max(0, t))[2] - 70) / 200)) * (.6 if t > 38 * B else 1)", "")
__n = __name__; __name__ = "lib"; exec(compile(__src, "switch3d", "exec")); __name__ = __n
ST4 = Way([(132, 23), (144.5, 108.5), (157, 194)])      # a real street, a hundred metres east of the courts, houses on both sides
offst = lambda x, y: abs((x - 132) * .9895 - (y - 23) * .1446) < 7 and 0 < y < 215
HFOV = 48; HIT = 1.0; T1, S1 = 8.4, 101.; T2, S2 = 12.35, 128.6     # struck; off the roof of a parked car; and where it would bounce again
LIT = [99, 99, 99, 0]; NIGHT = (500, 501); STOP = 12.27
RUN = [("HAMED", 149, 1.75, "tealT", "navyT"), ("QUSAI", 153, -1.55, "blackT", "greyT"), ("ALMUNTASER", 161, 1.0, "navyT", "blackT"), ("HASSAN", 187, -1.05, "redT", "blackT"), ("AAMIR", 189, .95, "whiteT", "navyT")]
lead = lambda q: 49 + 9.55 * (q - 4.2)                      # the leader's place along the street at time q
def runner(k, q): n, p, o, *_ = RUN[k]; e = 1 - ss((q - 11) / 1.2); return ST4(lead(q) - (189 - p) * .5, o * (.62 + .38 * e if k > 2 else 1) + .12 * math.sin(q * 1.3 + k * 2))
_hit = (40.4, 19.2, 2.12); SW = 16; _roof = (*ST4(S1, -3.4)[:2], 1.62); _end = (*ST4(S2, .1)[:2], .1)
def ballp(q):
    if q < HIT: u = q / HIT; return lerp(48., _hit[0], u), lerp(20.6, _hit[1], u), 3.2 + 6.0 * u * (1 - u) + (_hit[2] - 3.2) * u
    if q < T1: u = (q - HIT) / (T1 - HIT); return lerp(_hit[0], _roof[0], u), lerp(_hit[1], _roof[1], u), lerp(_hit[2], _roof[2], u) + 4 * 33 * u * (1 - u)
    u = min(1, (q - T1) / (T2 - T1)); return lerp(_roof[0], _end[0], u), lerp(_roof[1], _end[1], u), lerp(_roof[2], _end[2], u) + 4 * 3.6 * u * (1 - u)
# the clock: real time, then the last second stretched
RATE = .113; _T = [0.]; _d = 1 / 24.
while _T[-1] < STOP and len(_T) < 700: q = _T[-1]; _T.append(q + _d * (lerp(1, RATE, ss((q - 11.2) / .45)) if q > .55 else 1) * (lerp(1, .32, ss(q / .5) * (1 - ss((q - 1.0) / .12))) if q < 1.15 else 1))
CLK = _T; NOUT = len(CLK)
from scipy.interpolate import PchipInterpolator, make_interp_spline
def _look(E, A): d = [A[i] - E[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in d)); return E, math.acos(-d[2] / L), math.atan2(d[0], d[1])
#     time, along the street behind (-) or ahead (+) of the leader, sideways, height, looks: ahead of itself, sideways, height
RIDE = [(4.3, -34, .4, 9.0, 16, 0, 1.6), (5.2, -26.2, .3, 2.7, 9, .6, 1.5), (6.2, -22.6, .1, 2.0, 8, -.6, 1.45), (7.2, -18.8, -.7, 1.9, 8, .4, 1.5), (8.4, -10., -.2, 2.0, 11, -.2, 2.0), (9.4, -5.0, .0, 1.75, 8, 0, 1.6), (10.5, -4.0, .1, 1.55, 8, 0, 1.6), (10.9, -2.2, 3.1, 1.45, 8, 0, 1.4), (11.3, .9, 3.7, 1.25, 7, .4, 1.2), (11.7, 4.2, 3.0, 1.0, 7, .4, 1.2)]
_r = [PchipInterpolator([k[0] for k in RIDE], [k[j] for k in RIDE]) for j in range(1, 7)]
def ride(q):
    v = [float(f(q)) for f in _r]; s = lead(q) + v[0]; a = ST4(s, v[1]); b = ST4(s + v[3], v[4]); return (a[0], a[1], v[2]), (b[0], b[1], v[5])
def fly(q):                                                 # on the ball's tail: behind the player, up over the glass, over the roofs
    b = ballp(q); n = ballp(q + .25); u = ss((q - .9) / 1.2); d = (_roof[0] - _hit[0], _roof[1] - _hit[1]); L = math.hypot(*d); d = (d[0] / L, d[1] / L); k = lerp(4.9, 6.4, u); lag = ballp(max(0, q - .10)); far = ss((q - 1.05) / .55); g = ss(q / 1.05); base = (_hit[0] - 4.3 + .9 * g, _hit[1] - 1.5 + .3 * g, 1.0 - .15 * g)
    E = (lerp(base[0], lag[0] - d[0] * k, far), lerp(base[1], lag[1] - d[1] * k, far), lerp(base[2], lag[2] + 2.0, far)); A0 = (_hit[0] + 1.2, _hit[1] + .2, 2.3); A1 = (n[0] + d[0] * 10, n[1] + d[1] * 10, n[2] - 5.5); return E, tuple(lerp(A0[i], A1[i], ss((q - .85) / .6)) for i in range(3))
FOCUS = lambda q: ss((q - 11.2) / .65)
def eye(q):
    k = FOCUS(q)
    if q > 10.45:
        b, w = ballp(q), ST4(lead(q)); c, s_ = math.cos(w[2]), math.sin(w[2]); a = ride(q); at = lambda f, o, z: (b[0] + f * c - o * s_, b[1] + f * s_ + o * c, b[2] + z); g = 1 - .10 * ss((q - 11.6) / .4); E1, A1 = at(1.35 * g, .34 * g, -.02), at(-2.6, -.12, .62); E = tuple(lerp(a[0][i], E1[i], k) for i in range(3)); mid = (*ST4(lead(q) - .45, .0)[:2], 1.12); u, v = ss((q - 10.45) / .55), ss((q - 11.45) / .5); return _look(E, tuple(lerp(lerp(a[1][i], mid[i], u), A1[i], v) for i in range(3)))      # its eyes stay on the two of them all the way round
    w = ss((q - 2.7) / 1.5); wz = ss((q - 3.55) / 1.7); a, b = fly(min(q, 5)), ride(max(q, 4.3)); E = [lerp(a[0][i], b[0][i], w if i < 2 else wz) for i in range(3)]; A = [lerp(a[1][i], b[1][i], w if i < 2 else wz) for i in range(3)]; return _look(tuple(E), tuple(A))
def extras(C, K, X, UAL, MT, MOV, ball, car, fix, bx, bv, lay, W):
    import bpy; D = bpy.data; from PIL import Image, ImageDraw, ImageFont
    MT["blackT"] = X.mat("blackT", C.srgb("15141a"), .9)[0]; MT["tealT"] = X.mat("tealT", C.srgb("14806f"), .9)[0]; HEX = dict(tealT="14806f", orangeT="e8622f", blackT="15141a", navyT="1f2752", redT="c81f33", whiteT="efeae2")
    def shirt(h, k, n, p, top):                              # the name and the number printed in the cloth, so they bend with the back
        im = Image.new("RGB", (1024, 1024), "#" + HEX[top]); d = ImageDraw.Draw(im); ink = "#15141a" if top == "whiteT" else "#f4efe6"; f = lambda z: ImageFont.truetype(os.environ["FONT"], z); z = 150
        while d.textlength(n, font=f(z)) > 640: z -= 4
        d.text((512, 250), n, font=f(z), fill=ink, anchor="mm"); d.text((512, 530), str(p), font=f(330), fill=ink, anchor="mm"); q = f"{os.environ['OUT']}/shirt{k}.png"; im.save(q); m = X.mat("shirt%d" % k, (1, 1, 1, 1), .85)[0]; nt = m.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(q, check_existing=False); t.extension = "EXTEND"; nt.links.new(t.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
        me = max((o for o in h.objects if o.type == "MESH" and "rk" not in o.name), key=lambda o: len(o.data.vertices)).data; me.materials.append(m); i = len(me.materials) - 1; uv = me.uv_layers.new(name="shirt"); me.uv_layers.active = uv; uv.active_render = True; zs = [v.co.z for f_ in me.polygons if f_.material_index == 0 for v in [me.vertices[f_.vertices[0]]]]; hi = max(zs)
        for f_ in me.polygons:
            if f_.material_index == 0 and f_.normal.y > .12 and abs(f_.center.x) < .26:
                f_.material_index = i
                for l in f_.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv = (.5 - c.x / .50, 1 - (hi - c.z - .02) / .50)
    for k, (n, p, o_, top, legs) in enumerate(RUN):
        h = K.human("Sprint_Loop", k * 5, top, legs, MT, racket=("redT", "cwhite", "orangeT", "gold", "redcar")[k], long=False, live=.80, name="run%d" % k); o = C.inst(h, 0, 0, -40); MOV.append((o, lambda t, k=k: (lambda w: (w[0], w[1], .0 if t > 3.2 else -40, w[2]))(runner(k, t)))); shirt(h, k, n, p, top)
    st = lambda a, c, l, r: [W(a, l)[:2], W(c, l)[:2], W(c, r)[:2], W(a, r)[:2]]
    lay("tar", st(-6, 172, -4.6, 4.6), -.012)
    for e in (-4.75, 4.75):
        for i in range(60): w = W(-4 + i * 3, e); bx("line" if i % 2 else "black", ((w[0], w[1], .05), (2.96, .26, .16), w[2]))
    for i in range(28): w = W(-2 + i * 6, 0); bx("line", ((w[0], w[1], .0), (2.6, .13, .012), w[2]))
    MT["felt"] = X.mat("felt", C.srgb("c9de3c"), .95)[0]; nt = MT["felt"].node_tree; P_ = nt.nodes["Principled BSDF"]; P_.inputs["Emission Color"].default_value = C.srgb("c9de3c"); P_.inputs["Emission Strength"].default_value = .35; P_.inputs["Sheen Weight"].default_value = .8
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 130; nz.inputs["Detail"].default_value = 6; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .8; bp.inputs["Distance"].default_value = .01; nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], P_.inputs["Normal"])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.12); b = bpy.context.object; b.data.materials.append(MT["felt"]); bpy.ops.object.shade_smooth(); cu = D.curves.new("seam", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0034; sp = cu.splines.new("POLY"); sp.points.add(119); sp.use_cyclic_u = True
    for i in range(120): a = i * math.tau / 120; sp.points[i].co = (.12 * (.75 * math.cos(a) + .25 * math.cos(3 * a)), .12 * (.75 * math.sin(a) - .25 * math.sin(3 * a)), .12 * .866 * math.sin(2 * a), 1)
    cu.materials.append(MT["whiteT"]); o = D.objects.new("seam", cu); bpy.context.collection.objects.link(o); o.parent = b; MOV.append((b, lambda t: (*ballp(t), t * 9)))
    s = C.inst(K.human("Sword_Attack", -(1.0 - CLK[SW]) * 24, "whiteT", "navyT", MT, racket="redT", long=False, live=.62, name="smash"), _hit[0] - .55, _hit[1] - .10, .04, .05); s["smash"] = 1
    fix(car("saloon", "cwhite", True), *W(S1, -3.4)[:2], W(S1)[2] + math.pi, -.02)
if __name__ == "__main__":
    import time; t0 = time.time(); OUT = os.environ["OUT"]; os.makedirs(OUT, exist_ok=True); FL = [int(v) for v in sys.argv[1].split(",") if int(v) < NOUT] if len(sys.argv) > 1 else list(range(int(os.environ.get("A", 0)), NOUT, int(os.environ.get("STEP", 1))))
    N = int(math.ceil(CLK[-1] * FPS)) + 2; len(sys.argv) > 1 and os.environ.__setitem__("FR", json.dumps(sorted({int(CLK[f] * FPS) + d for f in FL for d in (0, 1)}))); S = city(); import bpy; cm = S.camera; cm.rotation_mode = "XYZ"; last = 0; print("built", round(time.time() - t0), "frames", NOUT, flush=True)
    for q in (CLK if len(sys.argv) < 2 else sorted({CLK[max(0, min(NOUT - 1, f + d))] for f in FL for d in (-1, 0, 1)})):
        E, e, psi = eye(q); cm.location = E; psi = -psi; psi = last + ((psi - last + math.pi) % math.tau - math.pi); last = psi; cm.rotation_euler = (e, 0, psi); cm.keyframe_insert("location", frame=q * FPS); cm.keyframe_insert("rotation_euler", frame=q * FPS)
    T = S.world.node_tree; N_, L_ = T.nodes, T.links; bg = next(n for n in N_ if n.type == "BACKGROUND"); src = bg.inputs[0].links[0].from_socket      # evening cloud, lit from under
    tc, mp, nz, cr, mx, sx, mt = (N_.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "ValToRGB", "Mix", "SeparateXYZ", "Math")); mp.inputs["Scale"].default_value = (2.2, 3.4, 15); nz.inputs["Detail"].default_value = 9; nz.inputs["Roughness"].default_value = .62; nz.inputs["Scale"].default_value = 1.15; nz.inputs["Distortion"].default_value = .35; cr.color_ramp.elements[0].position = .50; cr.color_ramp.elements[1].position = .74
    mx.data_type = "RGBA"; mt.operation = "MULTIPLY"; mt.inputs[1].default_value = .8; L_.new(tc.outputs["Generated"], mp.inputs[0]); L_.new(mp.outputs[0], nz.inputs["Vector"]); L_.new(nz.outputs[0], cr.inputs[0]); L_.new(cr.outputs[0], mt.inputs[0]); L_.new(mt.outputs[0], mx.inputs["Factor"]); q_ = [i for i in mx.inputs if i.type == "RGBA"]; L_.new(src, q_[0]); q_[1].default_value = (1.0, .50, .33, 1); L_.new(next(o for o in mx.outputs if o.type == "RGBA"), bg.inputs[0])
    cm.data.dof.use_dof = True; cm.data.dof.aperture_fstop = 2.8; cm.data.angle = math.radians(HFOV); cm.data.clip_start = .1; S.render.resolution_x = int(os.environ.get("W", 720)); S.render.resolution_y = S.render.resolution_x * 16 // 9; S.cycles.samples = int(os.environ.get("SPP", 10)); S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("TH", 4))
    for f in FL:
        p = f"{OUT}/{f:04d}.png"
        if os.path.exists(p) and len(sys.argv) < 2: continue
        t1 = time.time(); g = CLK[f] * FPS; rate = (CLK[min(f + 1, NOUT - 1)] - CLK[max(0, f - 1)]) / (min(f + 1, NOUT - 1) - max(0, f - 1)) * FPS; S.render.motion_blur_shutter = .42 * max(.02, rate); S.frame_set(int(g), subframe=g - int(g)); k_ = FOCUS(CLK[f]); d_ = math.dist(eye(CLK[f])[0], ballp(CLK[f])); cm.data.dof.focus_distance = lerp(9, d_, k_) if k_ else 12; cm.data.dof.aperture_fstop = lerp(11, 1.3, k_); S.render.filepath = p; bpy.ops.render.render(write_still=True); print(f, round(time.time() - t1, 1), flush=True)
