"""EP.09, THE VAULT, the film's pictures (29 Dec 2026). THE STORY: every night opened one lock. The ninth has one keyhole. Five men try the number they have, and none of them
fits, because the number that wins is not written yet: the key that opens it is BLANK. One unbroken shot; the camera rides round the door, bolt after bolt, then stays on the lock.
python3 ops/heist-vault-film.py <work> <out dir> ; PART=0/4 (one process a core, TH=1), W=648 SPP=20 ONLY=<frame,frame>  STEP=n ; resumes. Times are in ops/heist_vault_cut.py"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = sys.argv[:3]
from heist_vault_cut import *
exec(compile(open(f"{HERE}/heist-vault3d.py").read(), "vault3d", "exec"))
import mathutils
hub = build(0, film=PLAYERS + [("", "")]); SUB = 0
ss = lambda v: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, v))); s5 = lambda v: (lambda u: u ** 3 * (u * (6 * u - 15) + 10))(min(1, max(0, v))); mix = lambda a, b, k: a + (b - a) * k
from scipy.interpolate import PchipInterpolator
ang = PchipInterpolator([-1, .4] + ARR + [ARR[-1] + 9], [.86, .93] + [1, 2, 3, 4, 5, 6, 7, 8, 9] + [9.03])
# what is inside: the score
gold = metal("gold", (1, .60, .14), .16, "none", 6, grime=.2)
rs = np.random.default_rng(9)
for c_ in range(-6, 7):
    for d_ in range(2):
        for r_ in range(int(round(15 - 1.5 * abs(c_ + .4) - 3 * (1 - d_)))): box((c_ * .262 + rs.normal(0, .005), 1.25 + d_ * .30 + abs(c_) * -.03, -1.10 + r_ * .092), (.246, .26, .082), gold, rs.normal(0, .008), .012)
bpy.ops.mesh.primitive_plane_add(size=7, location=(0, 3.2, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(plain("back", (.16, .055, .006), .45)); bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 3.15, -1.15)); bpy.context.object.data.materials.append(CONC)
# three sets of light: one rides with the camera, one lives at the lock, one is the room
def ringframe(k): a = math.pi / 2 - 2 * math.pi * k / 9; u = Vector((math.cos(a), 0, math.sin(a))); w = Vector((-math.sin(a), 0, math.cos(a))); return u, w, u * .82 + w * -.075
RIDE = [((-.7, .5, -.8), (0, 0, 0), .4, 17, WARM, None), ((.9, .4, -.3), (0, 0, 0), .12, 9, COOL, .9), ((.2, -.9, -.45), (0, 0, 0), .15, 5, PINK, .6), ((.26, .06, -1.15), (0, -.05, 0), .75, 11, (1, .8, .55), None)]
Lr = [light((0, 0, 0), (0, 0, 1), s, e, c, sy) for _, _, s, e, c, sy in RIDE]
Lk = [light((-1.0, -1.0, 1.5), (0, -.25, 0), .7, 30, WARM), light((1.4, -.7, .4), (0, -.2, 0), .15, 16, COOL, 1.4), light((-.9, -1.3, -.3), (0, -.3, -.05), .2, 6, PINK, .8), light((0, -.9, 1.7), (0, -.4, 0), .9, 12, WARM), light((0, -.9, -.35), (0, -.1, .12), .5, 6, WARM)]
Lw = [light((-2.4, -2.4, 3.2), (0, 0, .2), 1.6, 330, WARM), light((3.0, -1.5, .6), (0, 0, 0), .5, 170, COOL, 3.6), light((-3.0, -1.3, -1.0), (0, 0, -.4), .35, 70, PINK, 3), light((0, -5, 4.5), (0, 0, 0), 4, 120, COOL)]
Li = [light((-.2, .75, 1.3), (0, 1.5, -.4), .9, 230, (1, .60, .22)), light((-.5, 1.6, .5), (-.7, -3, -1.2), 1.4, 420, (1, .46, .10))]
E0 = {l: l.data.energy for l in Lr + Lk + Lw + Li}
rod0 = {k: (o, o.matrix_basis.copy(), u) for k, (o, u, a) in REG['rod'].items()}; gear0 = REG['gear'].matrix_basis.copy()
cam((0, -3, 0), (0, 0, 0), 32, (0, 0, 0), 4.); C = S.camera; C.rotation_mode = "QUATERNION"; C.data.clip_end = 60
def q_of(p, t, up): return lookat(Vector(t) - Vector(p), Vector(up)).to_quaternion()
def ride(t):
    u, w, P = ringframe(float(ang(t))); q = math.radians(28); V = lambda i, j, y: P + u * i + w * j + Vector((0, y, 0)); p = V(-.17, -.26, -.60); g = V(.02, -.01, 0); return p, q_of(p, g, w * math.cos(q) - u * math.sin(q)), 32., (V(0, -.05, -.04) - p).length, 4.
def lock(t):
    k = ss((t - LOCK) / (BLANK - LOCK)); z = ss((t - BLANK) / 2.2); p = Vector((mix(-.05, .03, k), mix(-.98, -.90, k) + .06 * z, mix(.70, .64, k) - .06 * z)); g = Vector((0, -.27 + .03 * z, -.01)); return p, q_of(p, g, (0, 0, 1)), 33., (Vector((0, -.42, .0)) - p).length, 8.
def wide(t):
    k = s5((t - PULL) / 5.5); p = Vector((-.30 - .35 * k, -4.6 - .25 * k, -.75 - .15 * k)); return p, q_of(p, (0, 0, -.02), (0, 0, 1)), 40., 4.6, 5.6
def blend(A, B, k): return A[0].lerp(B[0], k), A[1].slerp(B[1], k), mix(A[2], B[2], k), mix(A[3], B[3], k), mix(A[4], B[4], k)
def pose(t):
    if t < LEAVE: return ride(t)
    if t < LOCK: return blend(ride(t), lock(t), s5((t - LEAVE) / (LOCK - LEAVE)))
    if t < PULL: return lock(t)
    return blend(lock(t), wide(t), s5((t - PULL) / PULLT))
NOW = 0.
def state(t):
    """everything that moves, at a time"""
    turn = 0
    for k, (o, m, u) in rod0.items():
        if k < 9: v = (t - ARR[k - 1] + .8 * SLIDE[k - 1]) / SLIDE[k - 1]; op = s5(v) + (.05 * math.exp(-6 * (v - 1)) * math.sin((v - 1) * 16) if v > 1 else 0)
        else: op = s5((t - OPEN) / .7); j = t - ARR[8] - .1; op += -.045 * math.exp(-5 * j) * abs(math.sin(j * 15)) if 0 < j < 1.4 else 0
        o.matrix_basis = Matrix.Translation(-u * .165 * op) @ m; turn += op if k < 9 else op * 4
        lit = ss((t - ARR[k - 1] + .02) / .08) if k < 9 else ss((t - OPEN - .5) / .1); red = ss((t - ARR[8] + .7) / .1) * (1 - lit) if k == 9 else 0; b = REG['lamp'][k].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, mix(.52, .03, red), mix(.10, .02, red), 1); b.inputs["Emission Strength"].default_value = 9 * lit + 14 * red; b.inputs["Base Color"].default_value = (.25 + .7 * max(lit, red), .06 + .4 * lit, .02, 1)
    REG['gear'].matrix_basis = Matrix.Rotation(turn * .0873, 4, "Y") @ gear0
    for i, h in REG['key'].items():
        a, tn, out = KEYT[i]; d = -1.25 * (1 - s5((t - a) / IN[i])) if t < a + IN[i] else 0; r_ = 0
        if out: v = t - tn; r_ = -math.radians(TURN[i]) * (ss(v / .22) if v < .22 else math.exp(-4.5 * (v - .22)) * math.cos((v - .22) * 13)) if v > 0 else 0; d = d if t < out else -1.35 * ss((t - out) / GO[i]) ** 1.3
        else: r_ = -math.radians(90) * s5((t - tn) / .9)
        h.matrix_basis = Matrix.Translation((0, d, -abs(d) * .20)) @ Matrix.Rotation(r_, 4, "Y") @ Matrix.Scale(1.32, 4); vis = a - .1 < NOW < (out + GO[i] + .1 if out else 99)
        if not vis: h.matrix_basis = Matrix.Translation((0, 0, 40 + 3 * i))      # out of sight, never hidden: hiding made the renderer hand one key's letters to another
    g = -math.radians(68) * s5((t - DOOR) / 3.6); hub.matrix_basis = Matrix.Translation((1.2, .1, 0)) @ Matrix.Rotation(g, 4, "Z") @ Matrix.Translation((-1.2, -.1, 0))
    p, q, lens, foc, fs = pose(t); C.location = p; C.rotation_quaternion = q; C.data.lens = lens; C.data.dof.focus_distance = foc; C.data.dof.aperture_fstop = fs
    u, w, P = ringframe(float(ang(t)))
    for o, (at, to, *_) in zip(Lr, RIDE): f = lambda v: P + u * v[0] + w * v[1] + Vector((0, v[2], 0)); o.location = f(at); o.rotation_euler = (f(to) - f(at)).to_track_quat("-Z", "Y").to_euler()
    e = dict(r=ss((t + .1) / 1.0) * (1 - ss((t - LEAVE) / 1.4)), k=ss((t - LEAVE - .2) / 1.3) * (1 - .78 * ss((t - HUSH) / .5) * (1 - ss((t - BLANK + .1) / 1.1))) * (1 - .75 * ss((t - PULL) / 1.6)), w=ss((t - PULL) / 1.8) + .012, i=ss((t - DOOR) / .6))
    for n, L in zip("rkwi", (Lr, Lk, Lw, Li)):
        for l in L: l.data.energy = E0[l] * e[n]
for o in [o for o in S.objects if o.type == "FONT"]:      # letters as plain solids
    me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n_ = D.objects.new("tm", me); [c.objects.link(n_) for c in o.users_collection]; n_.parent = o.parent; n_.matrix_parent_inverse = o.matrix_parent_inverse.copy(); n_.matrix_basis = o.matrix_basis.copy(); D.objects.remove(o)
MOVE = lambda: [C, hub, REG['gear']] + [o for o, _, _ in rod0.values()] + list(REG['key'].values())
S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.motion_blur_position = "START"; S.render.use_persistent_data = True
def bake(f):
    """two keys, this frame and the next, so the renderer can smear what moves"""
    global NOW
    NOW = f / FPS
    for o in MOVE(): o.animation_data_clear()
    for g in (f + 1, f):
        state(g / FPS)
        for o in MOVE():
            if o is not C: l, q, s = o.matrix_basis.decompose(); o.rotation_mode = "QUATERNION"; o.location, o.rotation_quaternion, o.scale = l, q, s
            o.keyframe_insert("location", frame=g); o.keyframe_insert("rotation_quaternion", frame=g)
i, n = map(int, os.environ.get("PART", "0/1").split("/")); FR = [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else range(0, RENDERED, int(os.environ.get("STEP", 1))); os.makedirs(OUT, exist_ok=True)
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03
FR = sorted(FR, key=lambda f: next(j for j, m in enumerate((12, 6, 3, 1)) if f % m == 0) * 10000 + f)      # the whole film coarsely first, then the frames between
for f in list(FR)[i::n]:
    fn = f"{OUT}/{f:04d}.png"
    if os.path.exists(fn): continue
    bake(f); S.frame_set(f); S.render.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn + ".tmp.png", fn); print(f, flush=True)
