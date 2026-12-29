# -*- coding: utf-8 -*-
"""EP.09 "IT'S NOT OVER": the last ball is smashed out of the court and all five go out into the street after it. One unbroken camera, over the real Al Hail North.
In padel a ball that leaves the court is still alive until it bounces twice. The gaps between the runners are the real gaps in points (half a metre a point).
The town, cars, people and light are ops/heist-switch3d.py's; this file is the ball, the runners and the camera. Words and sound: ops/heist-ball.py.
  PPL=<people folder, see heist_people.py> UAL=<glb> OUT=<dir> W=720 SPP=10 python3 ops/heist-ball3d.py [output frames, comma separated]     (24 fps, resumable, STEP / A to share the work)"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.modules[__name__].__file__ if __name__ == "__main__" else "ops/x")))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); __src = open(ROOT + "/ops/heist-switch3d.py").read()
def _sub(a, b): 
    global __src
    assert __src.count(a) == 1, (__src.count(a), a[:80]); __src = __src.replace(a, b)
_sub("low = [(17, 31),", "low = [ST4(s)[:2] for s in (20, 60, 100, 140)] + [(38, 12)] + [(17, 31),"); _sub("nearlow(x, y, 190), dist > 1500", "nearlow(x, y, 120), dist > 1500")
_sub("    # the trees, and nothing growing in the road", "    extras(C, K, X, UAL, MT, MOV, ball, car, fix, bx, bv, lay, ST4)\n    # the trees, and nothing growing in the road")
_sub("if inside(x, y, 3) or", "if inside(x, y, 3) or offst(x, y) or"); _sub("Vector((.80, -.42, -.40))", "Vector((.20, .93, -.27))")
_sub('    c = X.CAM; c.data.sensor_fit', '    [md_.update() for md_ in ()]\n    c = X.CAM; c.data.sensor_fit')
i0 = __src.index("    for f in F_:\n        t = f / FPS; E, e, psi"); i1 = __src.index("        for o, fn in MOV:"); __src = __src[:i0] + "    for f in F_:\n        t = f / FPS\n" + __src[i1:]
_sub("if t > LIT[k] + .3 else -30, 0))", "if t > LIT[k] + .3 and k != 3 else -30, 0))")
_sub("PL = [K.human(a, f, top, legs, MT, racket=rk, long=False, live=sp, name=\"pl%d\" % i)", "import heist_people as HP; PL = [HP.human(5, \"smash\" if i % 2 == 0 else \"run\", f, sp * (.6 if i % 2 == 0 else .3), name=\"pl%d\" % i)")
_sub("if k == 1 and j == 0: continue", "if (k, j) == (1, 0) or k == 3: continue")
_sub("        o = ball((0, 0, 0), .14, \"ballY\"); MOV.append((o, lambda t, sp=spot, k=k:", "        if k == 3: continue\n        o = ball((0, 0, 0), .14, \"ballY\"); MOV.append((o, lambda t, sp=spot, k=k:")      # only our man and our ball on this court
_sub("* (1 - .45 * ss((cam(max(0, t))[2] - 70) / 200)) * (.6 if t > 38 * B else 1)", "")
__n = __name__; __name__ = "lib"; exec(compile(__src, "switch3d", "exec")); __name__ = __n
ST4 = Way([(132, 23), (144.5, 108.5), (157, 194)])      # a real street, a hundred metres east of the courts, houses on both sides
offst = lambda x, y: abs((x - 132) * .9895 - (y - 23) * .1446) < 7 and 0 < y < 215
HFOV = 48; HIT = 1.0; T1, S1 = 8.4, 101.; T2, S2 = 12.35, 128.6     # struck; off the roof of a parked car; and where it would bounce again
LIT = [99, 99, 99, 0]; NIGHT = (-400, 560); STOP = 12.27
RUN = [("HAMED", 149, 1.75, "tealT", "navyT"), ("QUSAI", 153, -1.55, "blackT", "greyT"), ("ALMUNTASER", 161, 1.0, "navyT", "blackT"), ("HASSAN", 187, -1.05, "redT", "blackT"), ("AAMIR", 189, .95, "whiteT", "navyT")]
lead = lambda q: 49 + 9.55 * (q - 4.2)                      # the leader's place along the street at time q
def runner(k, q): n, p, o, *_ = RUN[k]; e = 1 - ss((q - 11) / 1.2); return ST4(lead(q) - (189 - p) * .5, o * (.62 + .38 * e if k > 2 else 1) + .12 * math.sin(q * 1.3 + k * 2))
SKY = (.60, .53, .56)
_hit = (40.4, 19.2, 2.12); SW = 15; _roof = (*ST4(S1, -3.4)[:2], 1.62); _end = (*ST4(S2, .1)[:2], .1)
BOARD = [(50, 5.9), (61, -5.9), (77, 5.7), (114, -5.3), (119, 5.4)]
def ballp(q):
    if q < HIT: u = q / HIT; return lerp(48., _hit[0], u), lerp(20.6, _hit[1], u), 3.2 + 6.0 * u * (1 - u) + (_hit[2] - 3.2) * u
    if q < T1: u = (q - HIT) / (T1 - HIT); return lerp(_hit[0], _roof[0], u), lerp(_hit[1], _roof[1], u), lerp(_hit[2], _roof[2], u) + 4 * 33 * u * (1 - u)
    u = min(1, (q - T1) / (T2 - T1)); return lerp(_roof[0], _end[0], u), lerp(_roof[1], _end[1], u), lerp(_roof[2], _end[2], u) + 4 * 3.6 * u * (1 - u)
# seven shots, each from its own place and lens, cut on the music's beat (103.5 a minute). The smash is slowed; the last shot nearly stands still.
BT = 60 / 103.5; RATE = .150; _T = [0.]; _d = 1 / 24.
while len(_T) < 400: q = _T[-1]; _T.append(q + _d * (.32 if .5 < q < 1.0 else lerp(1, .32, ss(q / .5)) if q <= .5 else lerp(.32, 1, ss((q - 1.0) / .12))))
_T = _T[24:]                                  # it opens on the ball already falling: one swing, not two
HITF = next(i for i, v in enumerate(_T) if v >= 1.0); at_ = lambda b: round(HITF + b * BT * 24)
CUTS = [("court", at_(1), 0, 0), ("roofs", at_(4), 1.9, 1.25), ("front", at_(7), 5.75, .60), ("rear", at_(13), 6.0, .9), ("pass", at_(17), 8.75, .68), ("top", at_(20), 9.3, .85), ("ball", at_(28), 11.55, RATE)]
CLK, SHOT, _p = [], [], 0
for n_, e_, q0, r_ in CUTS: CLK += _T[:e_] if n_ == "court" else [q0 + i / 24 * r_ for i in range(e_ - _p)]; SHOT += [(n_, i / (e_ - _p)) for i in range(e_ - _p)]; _p = e_
NOUT = len(CLK); LENS = dict(court=(33, 1.6), roofs=(40, .9), front=(17, 1.0), rear=(17, .8), pass_=(31, 1.2), top=(40, 4), ball=(25, .75)); PSI = math.atan2(157 - 132, 194 - 23); LN = lambda n: n + '_' * (n == 'pass')
def view(n, q, u):
    """Where the camera is, and how far it is focused."""
    L = lead(q); g = lambda s, o, z: (*ST4(s, o)[:2], z)
    if n == "court": k = ss((q - .98) / .75); E = (36.9 + .35 * u, 15.0 + .25 * u, .62); A = (40.3 + 1.5 * k, 19.5 + .3 * k, 1.28 + 2.3 * k); return (*_look(E, A), lerp(math.dist(E, (40.0, 19.1, 1.3)), 14, k))       # inside, low in the corner; it tilts up with the ball
    if n == "roofs":                                         # on the ball's shoulder: the ball sharp, the town soft
        b = ballp(q); d = (_roof[0] - _hit[0], _roof[1] - _hit[1]); h = math.hypot(*d); d = (d[0] / h, d[1] / h); f = 4.4 - .7 * u; r = .55 - .9 * u; E = (b[0] - d[0] * f + d[1] * r, b[1] - d[1] * f - d[0] * r, b[2] + .95 - .2 * u); A = (b[0] + d[0] * 9, b[1] + d[1] * 9, b[2] - 2.6 - 1.2 * u); return (*_look(E, A), math.dist(E, b))
    if n == "front": E = g(88 - 1.5 * u, 1.5, .50); A = g(L - 2, .1, 3.0); return (*_look(E, A), math.dist(E, g(L - .5, 0, 1)))
    if n == "rear": E = g(L - 39 + 3 * u, -1.9 + 1.1 * u, 2.6 - .5 * u); A = g(L - 12, .1, 2.9); j = u * 3; w = [runner(k, q) for k in (0, 1, 2)]; dd = [math.dist(E, (*v[:2], 1.2)) for v in w]; return (*_look(E, A), lerp(lerp(dd[0], dd[1], ss((j - .85) / .3)), dd[2], ss((j - 1.85) / .3)))     # the long lens; the focus walks from one to the next
    if n == "pass": E = g(105, 5.5, .42); A = g(max(L - .9, 0) + .6 * u, -.1, 1.75); return (*_look(E, A), math.dist(E, g(L - .5, 0, 1)))                                                 # standing at the kerb as the two of them go by
    if n == "top": w = ss(u * 1.15); E = g(L - 9.4 + 6.6 * w, .15, 20 - 7.5 * w); return E, 0, PSI + .16 - .34 * u, 18.5 - 7.5 * w
    b = ballp(q); c, s_ = math.cos(ST4(L)[2]), math.sin(ST4(L)[2]); at = lambda f, o, z: (b[0] + f * c - o * s_, b[1] + f * s_ + o * c, z); E = at(3.9 - .5 * u, .55, .85); A = at(-4, -.10, lerp(1.45, 1.2, u)); return (*_look(E, A), math.dist(E, b))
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
    import bpy; D = bpy.data; import heist_people as H
    for k, (n, p, o_, *_) in enumerate(RUN):
        o = C.inst(H.human(k, "run2" if k in (1, 2) else "run", k * 4.3, .62, ("e8a33a", "d8263c", "e8e2d2", "f0c02c", "d8263c")[k], "run%d" % k, (1.02, .99, 1.03, 1., .98)[k]), 0, 0, -40); MOV.append((o, lambda t, k=k: (lambda w: (w[0], w[1], .0 if t > 3.2 else -40, w[2]))(runner(k, t))))
        s_, l_ = BOARD[k]; w = W(s_, l_); c_, q_ = math.cos(w[2]), math.sin(w[2]); at = lambda f, l, z: (w[0] + f * c_ - l * q_, w[1] + f * q_ + l * c_, z); m = X.mat("board%d" % k, (1, 1, 1, 1), .5)[0]; nt = m.node_tree; P = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(os.environ["PPL"] + "/board%d.png" % k); P.inputs["Base Color"].default_value = (.03, .03, .035, 1); P.inputs["Specular IOR Level"].default_value = 0; P.inputs["Roughness"].default_value = 1; nt.links.new(t.outputs[0], P.inputs["Emission Color"]); P.inputs["Emission Strength"].default_value = .95; m.cycles.emission_sampling = "NONE"      # the player's own picture on a street billboard, both sides
        for e, u in ((-.09, ((0, 0), (1, 0), (1, 1), (0, 1))), (.09, ((1, 0), (0, 0), (0, 1), (1, 1)))): C.quad("bd", [at(e, 2.0, 2.7), at(e, -2.0, 2.7), at(e, -2.0, 7.7), at(e, 2.0, 7.7)], m, u)
        for a_, b_, c in (((0, 0, 5.2), (.16, 4.3, 5.3), "black"), ((0, 0, 1.3), (.3, .3, 2.7), "steel"), ((-.55, 0, 7.95), (.12, 3.2, .1), "lampO"), ((.55, 0, 7.95), (.12, 3.2, .1), "lampO")): bx(c, (at(*a_), b_, w[2]))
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
    s = C.inst(H.human(5, "smash", -(1.0 - 0.4217) * 24, .62, "d8263c", "smash"), _hit[0] + .22, _hit[1] - .02, .04, .05); s["smash"] = 1
    fix(car("saloon", "cwhite", True), *W(S1, -3.4)[:2], W(S1)[2] + math.pi, -.02)
if __name__ == "__main__":
    import time; t0 = time.time(); OUT = os.environ["OUT"]; os.makedirs(OUT, exist_ok=True); FL = [int(v) for v in sys.argv[1].split(",") if int(v) < NOUT] if len(sys.argv) > 1 else list(range(int(os.environ.get("A", 0)), NOUT, int(os.environ.get("STEP", 1))))
    N = int(math.ceil(max(CLK) * FPS)) + 3; len(sys.argv) > 1 and os.environ.__setitem__("FR", json.dumps(sorted({int(CLK[f] * FPS) + d for f in FL for d in (-1, 0, 1, 2)}))); S = city(); import bpy; cm = S.camera; cm.rotation_mode = "XYZ"; last = 0; print("built", round(time.time() - t0), "frames", NOUT, flush=True)
    T = S.world.node_tree; N_, L_ = T.nodes, T.links; bg = next(n for n in N_ if n.type == "BACKGROUND"); src = bg.inputs[0].links[0].from_socket      # evening cloud, lit from under
    tc, mp, nz, cr, mx, sx, mt = (N_.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "ValToRGB", "Mix", "SeparateXYZ", "Math")); mp.inputs["Scale"].default_value = (2.2, 3.4, 15); nz.inputs["Detail"].default_value = 9; nz.inputs["Roughness"].default_value = .62; nz.inputs["Scale"].default_value = 1.15; nz.inputs["Distortion"].default_value = .35; cr.color_ramp.elements[0].position = .50; cr.color_ramp.elements[1].position = .74
    mx.data_type = "RGBA"; mt.operation = "MULTIPLY"; mt.inputs[1].default_value = .8; L_.new(tc.outputs["Generated"], mp.inputs[0]); L_.new(mp.outputs[0], nz.inputs["Vector"]); L_.new(nz.outputs[0], cr.inputs[0]); L_.new(cr.outputs[0], mt.inputs[0]); L_.new(mt.outputs[0], mx.inputs["Factor"]); q_ = [i for i in mx.inputs if i.type == "RGBA"]; L_.new(src, q_[0]); q_[1].default_value = (1.0, .50, .33, 1); L_.new(next(o for o in mx.outputs if o.type == "RGBA"), bg.inputs[0])
    if os.environ.get("PH"):                                # photographs from the real world (Poly Haven, CC0): the sky, the plaster, the road, the roofs
        PH = os.environ["PH"]; im = lambda f: bpy.data.images.load(f"{PH}/{f}"); ev = N_.new("ShaderNodeTexEnvironment"); ev.image = im("kloppenheim_06_puresky_c.hdr"); mq = N_.new("ShaderNodeMapping"); mq.inputs["Rotation"].default_value = (0, 0, math.radians(63.7)); ml = N_.new("ShaderNodeVectorMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = SKY
        L_.new(tc.outputs["Generated"], mq.inputs[0]); L_.new(mq.outputs[0], ev.inputs[0]); L_.new(ev.outputs[0], ml.inputs[0]); L_.new(ml.outputs[0], bg.inputs[0]); print("sky strength", bg.inputs[1].default_value)
        def photo(name, f, size, bump, dirt=0):
            m = bpy.data.materials.get(name); assert m, name; t = m.node_tree; n, l = t.nodes, t.links; P = n["Principled BSDF"]; bc = P.inputs["Base Color"]; c = n.new("ShaderNodeTexCoord"); k = n.new("ShaderNodeMapping"); k.inputs["Scale"].default_value = (1 / size,) * 3; k.inputs["Rotation"].default_value = (0, 0, .12); i = n.new("ShaderNodeTexImage"); i.image = im(f); i.image.colorspace_settings.name = "Non-Color"; i.projection = "BOX"; i.projection_blend = .2
            l.new(c.outputs["Object"], k.inputs[0]); l.new(k.outputs[0], i.inputs[0]); a = n.new("ShaderNodeVectorMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = (2, 2, 2); l.new(i.outputs[0], a.inputs[0]); o = a.outputs[0]
            if dirt:                                         # years of rain and dust running down the wall
                k2 = n.new("ShaderNodeMapping"); k2.inputs["Scale"].default_value = (1.7, 1.7, .13); z = n.new("ShaderNodeTexNoise"); z.inputs["Detail"].default_value = 7; z.inputs["Roughness"].default_value = .65; r = n.new("ShaderNodeMapRange"); r.inputs[1].default_value = .36; r.inputs[2].default_value = .62; r.inputs[3].default_value = 1 - dirt; r.inputs[4].default_value = 1.04
                l.new(c.outputs["Object"], k2.inputs[0]); l.new(k2.outputs[0], z.inputs["Vector"]); l.new(z.outputs[0], r.inputs[0]); d = n.new("ShaderNodeVectorMath"); d.operation = "SCALE"; l.new(o, d.inputs[0]); l.new(r.outputs[0], d.inputs["Scale"]); o = d.outputs[0]
            e = n.new("ShaderNodeVectorMath"); e.operation = "MULTIPLY"; l.new(o, e.inputs[0])
            if bc.links: l.new(bc.links[0].from_socket, e.inputs[1])
            else: e.inputs[1].default_value = bc.default_value[:3]
            l.new(e.outputs[0], bc); b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .8; b.inputs["Distance"].default_value = bump; l.new(i.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], P.inputs["Normal"])
        for w_ in ("w1", "w2", "w3", "w4", "w5", "trim"): photo(w_, "grey_plaster_03_n.jpg", 3.4, .02, .34)
        for w_ in ("tar", "tar2"): photo(w_, "clean_asphalt_n.jpg", 3.0, .012)
        for w_ in ("blue", "blue2"): photo(w_, "dirty_carpet_n.jpg", 2.6, .006)
        for w_ in ("sand", "yard", "lane"): photo(w_, "gravelly_sand_n.jpg", 4.0, .01)
        for w_ in ("roof", "roof2", "slab", "kerb"): photo(w_, "concrete_floor_worn_001_n.jpg", 3.6, .008)
    cm.data.dof.use_dof = True; cm.data.clip_start = .1; S.render.resolution_x = int(os.environ.get("W", 720)); S.render.resolution_y = S.render.resolution_x * 16 // 9; S.cycles.samples = int(os.environ.get("SPP", 10)); S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("TH", 4))
    for f in FL:
        p = f"{OUT}/{f:04d}.png"
        if os.path.exists(p) and len(sys.argv) < 2: continue
        t1 = time.time(); (n, u), q = SHOT[f], CLK[f]; same = lambda i: 0 <= i < NOUT and SHOT[i][0] == n; rate = ((CLK[f + 1] - q) if same(f + 1) else (q - CLK[f - 1])) * FPS; g = q * FPS; cm.animation_data_clear(); du = (SHOT[f + 1][1] - u) if same(f + 1) else (u - SHOT[f - 1][1])
        for d in (-1, 0, 1):
            E, e, psi, foc = view(n, max(0, q + d * rate / FPS), u + d * du); psi = -psi; last = psi if d == -1 else last; psi = last + ((psi - last + math.pi) % math.tau - math.pi); last = psi; cm.location = E; cm.rotation_euler = (e, 0, psi); cm.keyframe_insert("location", frame=g + d * rate); cm.keyframe_insert("rotation_euler", frame=g + d * rate); d == 0 and setattr(cm.data.dof, "focus_distance", foc)
        cm.data.angle = math.radians(LENS[LN(n)][0]); cm.data.dof.aperture_fstop = LENS[LN(n)][1]; S.render.motion_blur_shutter = (.16 if n == 'roofs' else .62) * max(.02, rate); S.frame_set(int(g), subframe=g - int(g)); S.render.filepath = p; bpy.ops.render.render(write_still=True); print(f, round(time.time() - t1, 1), flush=True)
