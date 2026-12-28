#!/usr/bin/env python3
"""THE LAST GLASS (EP.09), the film: one unbroken shot. A racket hits a ball; it goes through eight walls of glass, each that night's champions (the owner's own art), slowing down before every
picture so the faces are seen, and dies in front of the ninth, which is blank. Scene parts come from ops/heist-glass3d.py.
  TH=1 python3 ops/heist-glass-film.py <work> <out dir> <scale> <samples> <step> <first> <every n-th worker>   resumable: finished frames are skipped (run one process per core, first = 0..3, workers = 4)"""
import sys, os
src = open(os.path.dirname(os.path.abspath(__file__)) + "/heist-glass3d.py").read().split("\ncourt()\n")[0]; A = sys.argv[:]; sys.argv = [A[0], A[1], A[2], "film", A[3], A[4]]; exec(src)
from scipy.interpolate import PchipInterpolator as PC
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/heist_glass_cut.py").read())
STEP, FIRST, NW = map(int, A[5:8]); os.makedirs(OUT, exist_ok=True); FAST = SC < .4
def ease(ts, vs): return PC(ts, vs)
# ---- the ball: fast through the glass, slow in front of every picture
KT, KY = [0, HIT[0]], [-4.4, -4.4]; prev = -4.4
for k in range(1, 9):
    a, b_, y1 = HIT[k - 1], HIT[k], (k - 1) * D; L, d = b_ - a, y1 - prev; f0, f1 = (.46, .40) if k == 4 else (.24, .53); KT += [a + f0, b_ - .22, b_]; KY += [prev + d * f1, y1 - 1.0, y1]; prev = y1
a = HIT[8]; KT += [a + .30, a + .85, a + 1.7, TOUCH, DUR + 1]; KY += [prev + 2.3, prev + 3.55, prev + 4.12, 8 * D - BR - .015, 8 * D - BR - .015]
BY = PC(KT, KY); _t = np.arange(0, DUR + 1, 1 / 600); _w = np.cumsum(BY(_t, 1) / 9. + .22) / 600; W_ = lambda t: float(np.interp(t, _t, _w)); WH = [W_(h) for h in HIT]
# ---- the camera: seconds, x, metres from the ball, height, yaw (0 = down the court), pitch, lens, roll
h = HIT; C = [(-1, -1.62, 1.45, .92, 134, 25, 60, 8), (h[0] - .5, -1.5, 1.2, .98, 131, 16, 55, 6), (h[0] - .05, -1.36, 1.05, 1.02, 128, 10, 50, 5), (h[0] + .30, -1.0, -.55, 1.22, 34, 9, 62, -5), (h[0] + .75, -.55, -1.75, 1.40, 9, 11, 62, 2), (h[1] - .15, -.40, -1.95, 1.42, 7, 11, 60, 1), (h[1] + .30, .10, -2.0, 1.52, 0, 9, 64, -3), (h[1] + .75, .50, -1.95, 1.30, -8, 11, 61, -4), (h[2] - .15, .42, -1.95, 1.34, -7, 11, 60, -3),
    (h[2] + .28, -.35, -1.9, 1.5, 4, 8, 64, 2), (h[2] + .62, -2.25, -1.3, 1.6, 42, 7, 64, 4), (h[2] + .98, -2.45, .95, 1.5, 100, 8, 64, 4), (h[3] - .30, -1.25, 3.85, 1.12, 158, 11, 60, 4), (h[3], -.62, 4.05, 1.08, 170, 11, 60, 3), (h[3] + .30, -.70, 2.25, 1.10, 163, 10, 62, 1), (h[3] + .62, -.74, -.5, 1.25, 58, 8, 64, -3), (h[3] + .92, -.55, -1.75, 1.36, 9, 11, 62, 1), (h[4] - .15, -.42, -1.95, 1.4, 7, 11, 60, 2),
    (h[4] + .25, -1.2, -2.0, 1.5, 12, 9, 64, 5), (h[4] + .52, -2.75, -2.35, 1.35, 34, 10, 62, 4), (h[5] - .1, -2.85, -2.45, 1.3, 35, 10, 60, 3), (h[5] + .28, -2.95, -3.1, 1.35, 36, 9, 62, 1), (h[5] + .55, -2.85, -2.6, 1.3, 35, 10, 60, 0), (h[6] - .1, -2.75, -2.5, 1.3, 34, 10, 60, -1), (h[6] + .26, -2.0, -2.35, 1.45, 24, 9, 64, -4), (h[6] + .55, .30, -2.0, 1.32, -5, 11, 61, -4), (h[7] - .1, .40, -1.95, 1.32, -7, 11, 60, -3),
    (h[7] + .28, .05, -2.0, 1.5, 0, 9, 65, 2), (h[7] + .55, -.42, -1.9, 1.3, 7, 12, 61, 4), (h[8] - .1, -.38, -1.85, 1.3, 7, 12, 59, 3), (h[8] + .3, 0, -2.0, 1.45, 0, 7, 65, 0), (h[8] + 1.0, .02, -2.9, 1.45, 0, 9, 63, 0), (h[8] + 1.9, 0, -3.1, 1.45, 0, 11.5, 62, 0), (TOUCH, 0, -2.85, 1.45, 0, 11.5, 62, 0), (DUR + 1, 0, -2.8, 1.45, 0, 11.5, 62, 0)]
CT = np.array([c[0] for c in C]); CV = PC(CT, np.array([c[1:] for c in C]))
def campose(t): x, dy, z, yw, pt, fv, ro = CV(t); return np.array([x, float(BY(t)) + dy, z]), yw, pt, fv, ro
# ---- glass
CEL = {k: cells(k, 0) for k in range(1, 10)}; ARTS = {}; ss = lambda v: (lambda q: q * q * (3 - 2 * q))(np.clip(v, 0, 1))
def shards(k, t0, t1, cp):
    """The wall at two moments (for the blur) from one topology."""
    r = np.random.default_rng(k * 7); y = (k - 1) * D; f, ix, uv = [], [], []; VV = ([], []); T = .024
    for c in CEL[k]:
        g = c.mean(0); dx, dz = g[0], g[1] - (BZ - Z0); R = math.hypot(dx, dz) + 1e-6; e = math.exp(-R / .62); vf = (11 * e + 1.1) * r.uniform(.45, 1.25); vr = (6.4 * e + 1.0) * r.uniform(.6, 1.4); q3 = r.normal(0, 1, 3)
        if R < .30 and r.random() < .35: vf *= -.45
        n = len(c); kk = .997 if R > .7 else .985; loc = (c - g) * kk
        for tau, V in ((t0, VV[0]), (t1, VV[1])):
            s = max(0, tau - R / 14); dr = (1 - math.exp(-4 * s)) / 4; ds = (1 - math.exp(-1.6 * s)) / 1.6; o = np.array([g[0] + dx / R * vr * ds, y + vf * dr, g[1] + Z0 + dz / R * vr * ds - 3.4 * s * s]); M = np.array(Euler([float(q) * dr * 9 * (e + .12) for q in q3]).to_matrix())
            near = ss(1 - abs(o[1] - cp[1]) / 1.1); d = np.array([o[0] - cp[0], o[2] - cp[2]]); m = math.hypot(*d) + 1e-6; o[[0, 2]] += d / m * max(0, .85 - m) * near                    # nothing sits on the lens
            P = np.c_[loc[:, 0], np.zeros(n), loc[:, 1]]; V += list((P + [0, -T / 2, 0]) @ M.T + o) + list((P + [0, T / 2, 0]) @ M.T + o)
        b = len(VV[0]) - 2 * n; u = [((x + PW / 2) / PW, z / PH) for x, z in c]; f.append(tuple(range(b, b + n))); ix.append(0); uv += u; f.append(tuple(range(b + 2 * n - 1, b + n - 1, -1))); ix.append(0); uv += [(1 - a, b_) for a, b_ in u[::-1]]
        for i in range(n): j = (i + 1) % n; f.append((b + i, b + j, b + n + j, b + n + i)); ix.append(1); uv += [(0, 0)] * 4
    o = obj(f"dyn{k}", np.array(VV[0]).tolist(), f, [ARTS[k], EDGE], ix, uv); blur(o, VV[1])
    n = 700 if FAST else 1500; w = r.normal(0, 1, (n, 3)); w /= np.linalg.norm(w, axis=1)[:, None]; sp = r.random(n) ** 1.8 * 9 + .4; w[:, 1] = np.where(r.random(n) < .7, abs(w[:, 1]) * 1.9, w[:, 1] * .9); z = r.uniform(.004, .017, n) * (1 + (r.random(n) < .06) * 1.6); J = r.normal(0, 1, (n, 4, 3)) * z[:, None, None]; Q = []
    for tau in (t0, t1): dr = (1 - math.exp(-3 * tau)) / 3; P = w * sp[:, None] * dr + [0, y, BZ]; P[:, 2] -= 2.2 * tau * tau; Q.append((P[:, None] + J).reshape(-1, 3))
    far = np.linalg.norm(Q[0].reshape(n, 4, 3)[:, 0] - cp, axis=1) > 1.0; ids = np.flatnonzero(far); f = [tuple(int(i) * 4 + a for a in q) for i in ids for q in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))]; o = obj("dyndust", Q[0].tolist(), f, [CHIP]); blur(o, Q[1])
def blur(o, v1): o.shape_key_add(name="a"); s = o.shape_key_add(name="b"); s.data.foreach_set("co", np.asarray(v1, np.float32).ravel()); s.slider_min = -1; s.value = 0; s.keyframe_insert("value", frame=0); s.value = 1; s.keyframe_insert("value", frame=2); lin(o.data.shape_keys)
def lin(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
def key(o, a, b_):
    for fr, q in ((0, a), (2, b_)):
        for n_, v in q.items(): setattr(o, n_, v); o.keyframe_insert(n_, frame=fr)
    lin(o)
# ---- the standing scene
court(); FR = []
nt = S.world.node_tree; r = [n for n in nt.nodes if n.type == "VALTORGB"][0]; bg = nt.nodes["Background"]; no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 3.2; no.inputs["Detail"].default_value = 7; mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 3.2); tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .46; cr.color_ramp.elements[1].position = .92; cr.color_ramp.elements[1].color = (.42, .075, .16, 1); nt.links.new(no.outputs[0], cr.inputs[0]); ad = nt.nodes.new("ShaderNodeMixRGB"); ad.blend_type = "ADD"; ad.inputs[0].default_value = .30; nt.links.new(r.outputs[0], ad.inputs[1]); nt.links.new(cr.outputs[0], ad.inputs[2]); nt.links.new(ad.outputs[0], bg.inputs[0])
for k in range(1, 10):
    y = (k - 1) * D; [box((e * (PW / 2 + .05), y, Z0 + PH / 2), (.1, .12, PH + .24), STEEL) for e in (-1, 1)]; [box((0, y, z), (PW + .2, .12, .1), STEEL) for z in (Z0 - .05, Z0 + PH + .06)]
    if k < 9:
        ARTS[k] = art(k); c = [(-PW / 2, 0), (PW / 2, 0), (PW / 2, PH), (-PW / 2, PH)]; v = [(x, y - .012, z + Z0) for x, z in c] + [(x, y + .012, z + Z0) for x, z in c]; u = [(0, 0), (1, 0), (1, 1), (0, 1)]; FR.append(obj(f"whole{k}", v, [(0, 1, 2, 3), (7, 6, 5, 4)], [ARTS[k]], None, u + [(1 - a, b_) for a, b_ in u[::-1]]))
y9 = 8 * D; [box((e * PW / 2 * .985, y9 - .02, Z0 + PH / 2), (.02, .03, PH), EDGE) for e in (-1, 1)]; [box((0, y9 - .02, z), (PW, .03, .02), EDGE) for z in (Z0 + .01, Z0 + PH - .01)]; gm, _ = mat("glass", "ffffff", .02, 0, 0, None, Transmission_Weight=1., IOR=1.35); box((0, y9, Z0 + PH / 2), (PW, .03, PH), gm); area((0, y9 + 7, 4.5), (0, y9 - 2, 0), 3, 1500, "ffbf7a")
CRK, _ = mat("crack", "ffffff", .1, 0, 2.4, "dff4ff"); RYS = []
def _rays():
    r = np.random.default_rng(12); o = np.array([0, BZ - Z0])
    def ray(p, a, L, w, d0):
        P = [p]; D0 = [d0]
        while D0[-1] - d0 < L: st = r.uniform(.05, .17); a += r.normal(0, .16); p = p + st * np.array([math.cos(a), math.sin(a)]); P.append(p); D0.append(D0[-1] + st); (w > .003 and r.random() < .20 and D0[-1] > .3) and ray(p, a + r.choice([-1, 1]) * r.uniform(.35, .8), r.uniform(.25, .9), w * .6, D0[-1])
        RYS.append((P, D0, w))
    n = 15
    for i in range(n): ray(o, i * 6.283 / n + r.normal(0, .10), r.uniform(.5, 2.6), .0052, 0.)
    for q in (.21, .30, .44): a0 = r.random() * 6; [RYS.append(([o + q * (1 + r.normal(0, .03)) * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(a0 + j * 2.1, a0 + j * 2.1 + r.uniform(.8, 1.7), 6)], [q + .1] * 6, .0028)) for j in range(3)]
_rays()
def crack(rad):
    v, f = [], []
    for P, D0, w in RYS:
        for i in range(len(P) - 1):
            if D0[i + 1] > rad: break
            p, q = P[i], P[i + 1]
            if max(abs(p[0]), abs(q[0])) > PW / 2 - .02 or min(p[1], q[1]) < .02 or max(p[1], q[1]) > PH - .02: break
            n = np.array([-(q - p)[1], (q - p)[0]]); n /= np.linalg.norm(n) + 1e-9; w0, w1 = (w * max(.25, 1 - D / 2.8) for D in (D0[i], D0[i + 1])); b = len(v); v += [(x[0], y9 - .035, x[1] + Z0) for x in (p - n * w0, q - n * w1, q + n * w1, p + n * w0)]; f.append((b, b + 1, b + 2, b + 3))
    if f: obj("dyncrack", v, f, [CRK])
ball(0); BL = bpy.context.object; BL = [o for o in COL.all_objects if o.name.startswith("Sphere")][0]; ps = BL.modifiers["fuzz"].particle_system.settings; ps.hair_length = .0018; ps.count = 14000
if FAST: BL.modifiers.remove(BL.modifiers["fuzz"])
RK = racket((0, 0, 0), (0, 0, 0)); cd = bpy.data.cameras.new("c"); CM = bpy.data.objects.new("c", cd); COL.objects.link(CM); S.camera = CM; cd.sensor_fit = "HORIZONTAL"; cd.dof.use_dof = True; cd.clip_start = .03; CM.rotation_mode = "QUATERNION"
def lamp(sz, pw, c): area((0, 0, 0), (0, 1, 0), sz, pw, c); return [o for o in COL.objects if o.type == "LIGHT"][-1]
seen = set(COL.objects); area((0, 0, 0), (0, 1, 0), 1, 75, "ffd2a0"); area((0, 0, 0), (0, 1, 0), .7, 60, "ff4f9a"); area((0, 0, 0), (0, 1, 0), 1, 170, "ffc080"); LK, LP, LB = [o for o in COL.objects if o not in seen]
tm, tp = mat("trail", "d8ff3a", 1, 0, 1.6, "d8ff3a"); g = tm.node_tree; at = g.nodes.new("ShaderNodeAttribute"); at.attribute_name = "a"; g.links.new(at.outputs["Fac"], tp.inputs["Alpha"])
def trail(t):
    """A short soft tail: where the ball was in the last few hundredths of a second."""
    v, f, al = [], [], []; n = 14; v_ = float(BY(t, 1)); k = np.clip((v_ - 2.5) / 6, 0, 1)
    if k <= 0: return
    for i in range(n): u = i / (n - 1); y = max(float(BY(t - u * .11)), -4.4); r_ = BR * (.80 * (1 - u) ** .8 + .02); v += [(r_ * math.cos(a), y, BZ + r_ * math.sin(a)) for a in np.linspace(0, 6.283, 20, endpoint=False)]; al += [.30 * k * (1 - u) ** 2 * (u > 0)] * 20
    f = [(i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j) for i in range(n - 1) for j in range(20)]; o = obj("dyntrail", v, f, [tm], smooth=True); o.data.attributes.new("a", "FLOAT", "POINT").data.foreach_set("value", al)
S.render.engine = "CYCLES"; S.cycles.samples = SMP; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.transmission_bounces = 4; S.cycles.transparent_max_bounces = 6; S.cycles.sample_clamp_indirect = 3; S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("TH", 1)); S.render.resolution_x = int(1080 * SC); S.render.resolution_y = int(1920 * SC); S.view_settings.view_transform = "Standard"; S.render.image_settings.file_format = "PNG"; S.render.use_persistent_data = True
S.render.use_motion_blur = not FAST; S.render.motion_blur_shutter = 1.; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False; SH = .42 / FPS                          # frames 0.5..1.5 of the two keys = this many film seconds
sw = PC([-1, h[0] - .42, h[0], h[0] + .16, h[0] + .6, 99], [-1.3, -1.25, -.235, .05, -.25, -.3]); sr = PC([-1, h[0] - .42, h[0], h[0] + .16, h[0] + .6, 99], [.95, .90, .06, -.16, -.05, 0])
for i in range(FIRST * STEP, N3D, STEP * NW):
    fn = f"{OUT}/{i:04d}.png"
    if os.path.exists(fn): continue
    for o in [o for o in COL.objects if o.name.startswith("dyn")]: m = o.data; sk = m.shape_keys; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    [bpy.data.actions.remove(a) for a in list(bpy.data.actions) if a.users == 0]
    t = i / FPS; ta, tb = t - SH, t + SH; cp, yw, pt, fv, ro = campose(t); wa, wb = W_(ta), W_(tb)
    for k in range(1, 9): FR[k - 1].hide_render = wb > WH[k] - 0; (wb > WH[k] and wb - WH[k] < 1.6) and shards(k, max(wa - WH[k], 0), wb - WH[k], cp)
    ya, yb = float(BY(ta)), float(BY(tb)); v_ = float(BY(t, 1)); q = 1 + .16 * np.clip(v_ / 14, 0, 1); q = q * (1 - .24 * math.exp(-((t - h[0]) / .035) ** 2)); BL.scale = (BR / q ** .5, BR * q, BR / q ** .5); sp = lambda t_: (-float(BY(t_)) * 1.15 - W_(t_) * 1.5, .5, .3)
    if t < h[0]: ya = yb = -4.4
    zb = lambda q: BZ + 1.75 * (1 - (min(q, h[0]) / h[0] * .72 + .28) ** 2) / (1 - .28 ** 2) * (q < h[0])                                    # tossed up, it falls into the racket
    key(BL, {"location": (0, ya, zb(ta)), "rotation_euler": sp(ta)}, {"location": (0, yb, zb(tb)), "rotation_euler": sp(tb)})
    RK.hide_render = t > h[1] - .3; [setattr(c, "hide_render", RK.hide_render) for c in RK.children]; key(RK, {"location": (.10, -4.4 + float(sw(ta)), BZ - .10), "rotation_euler": (math.pi / 2 + .10 + float(sr(ta)), .5, .22)}, {"location": (.10, -4.4 + float(sw(tb)), BZ - .10), "rotation_euler": (math.pi / 2 + .10 + float(sr(tb)), .5, .22)})
    def pose(t_): p, a, b_, _, z = campose(t_); a, b_ = math.radians(a), math.radians(b_); d = Vector((math.sin(a) * math.cos(b_), math.cos(a) * math.cos(b_), math.sin(b_))); return Vector(p), d.to_track_quat("-Z", "Y") @ Euler((0, 0, math.radians(z))).to_quaternion()
    (p0, q0), (p1, q1) = pose(ta), pose(tb); q1.make_compatible(q0); key(CM, {"location": p0, "rotation_quaternion": q0}, {"location": p1, "rotation_quaternion": q1})
    bp = np.array([0, (ya + yb) / 2, zb(t)]); cd.angle = math.radians(fv); d = np.linalg.norm(bp - cp); last = ss((t - h[8] - .6) / .8); cd.dof.focus_distance = max(.6, d + (1 - last) * .8); cd.dof.aperture_fstop = 1.6 if t < h[0] + .1 else 4.5
    LK.location = bp + [-1.9, -.7, 1.7]; LP.location = bp + [1.7, -.3, -.7]; LB.location = bp + [0, -1.9 if t > h[0] + .2 else 2.2, 1.]; LB.data.energy = 170 * (1 - last * .8); [setattr(l, "rotation_euler", (Vector(bp) - l.location).to_track_quat("-Z", "Y").to_euler()) for l in (LK, LP, LB)]
    trail(t); (t > TOUCH) and crack((t - TOUCH) * 7 if t - TOUCH < .22 else 1.54 + (t - TOUCH - .22) * .55)
    S.frame_set(1); S.render.filepath = fn[:-4] + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn[:-4] + ".tmp.png", fn)
