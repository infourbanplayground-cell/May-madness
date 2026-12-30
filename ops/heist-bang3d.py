"""EP.09, last night: THE BANG. The vault door of The Vault, blown off its wall at the camera, with padel balls, coins and bolts; then the camera dives through the hole. See-through behind (ops/heist-bang.py puts the fire and tonight's boxes there).
python3 ops/heist-bang3d.py <work> <out dir>   PART=i/n TH=1 W=720 SPP=10 ; frame 0 = the shut door"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + "/heist-vault-film.py").read().split("MOVE = lambda:")[0]; a, b = src.index("gold = metal("), src.index("# three sets of light"); src = src[:a] + src[b:]
OUTD = sys.argv[2]; sys.argv = sys.argv[:3]; exec(compile(src.replace("os.path.dirname(os.path.abspath(__file__))", "HERE"), "vaultfilm", "exec"))
from heist_chair_cut import *
S.render.film_transparent = True; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.motion_blur_position = "START"; S.render.use_persistent_data = True
[setattr(o, "location", (0, -8.0, -1.75)) for o in S.objects if o.type == "MESH" and o.data.materials and o.data.materials[0] == CONC]      # the floor stops at the wall
MV = [C, hub, REG['gear']] + [o for o, _, _ in rod0.values()]
import random
from heist_bang_cut import NB, cam_at, slow
BALL = metal("ballm", (.62, .80, .06), .75, "none", 1, grime=.1); b_ = BALL.node_tree.nodes["Principled BSDF"]; b_.inputs["Metallic"].default_value = 0; b_.inputs["Roughness"].default_value = .8
COIN = metal("coinm", (.95, .62, .16), .22, "none", 4, grime=.2); R_ = random.Random(9); DB = []
for k in range(120):
    r = R_.random(); a = R_.uniform(0, 6.283)
    if k < 52: bpy.ops.mesh.primitive_uv_sphere_add(radius=.105, segments=32, ring_count=20); o = bpy.context.object; o.data.materials.append(BALL); bpy.ops.object.shade_smooth()
    elif k < 96: o = cyl(.085, -.009, .009, COIN, (0, 0), v=48, b=.003)
    else: o = cyl(.035, -.12, .12, CHROME, (0, 0), v=6, b=.006)
    sp = R_.uniform(.25, 1.0); DB.append((o, a, sp, R_.uniform(2.6, 11), Vector((R_.uniform(-1, 1), R_.uniform(-1, 1), R_.uniform(-1, 1))).normalized(), R_.uniform(4, 16), R_.uniform(0, .10)))
MV += [d[0] for d in DB]
FL = light((0, 1.6, 0), (0, -4, 0), 1.6, 1, (1, .50, .16)); FL.visible_camera = False; F2 = light((0, -.8, .2), (0, -6, 0), 1.2, 1, (1, .62, .28)); F2.visible_camera = False
def pose3(u):
    u = slow(u); state(29.); x, y, z = cam_at(u); C.location = (x, y, z); C.rotation_quaternion = q_of((x, y, z), (x * .9, y + 5, z * .9), (0, 0, 1)); C.data.lens = LENS; C.data.dof.use_dof = False; v = max(0., u - 1 / 24)
    hub.matrix_basis = Matrix.Translation((-1.9 * v, -9.5 * v - 3 * v * v, 1.0 * v - 1.6 * v * v)) @ Matrix.Rotation(-1.9 * v, 4, "X") @ Matrix.Rotation(-1.25 * v, 4, "Z") @ Matrix.Rotation(.9 * v, 4, "Y")
    for i, h in REG["key"].items(): h.matrix_basis = Matrix.Translation((0, 0, 60 + 3 * i))
    for k, (o, m, w) in rod0.items(): o.matrix_basis = Matrix.Translation(-w * .165 * 0) @ m; b = REG["lamp"][k].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .06, .03, 1); b.inputs["Emission Strength"].default_value = 9
    for o, a, sp, vy, ax, w, d in DB: q = max(0., v - d); o.matrix_basis = Matrix.Translation((math.cos(a) * sp * (.5 + 2.6 * q), .9 - vy * q if q > 0 else 6, math.sin(a) * sp * (.5 + 2.6 * q) - 2.2 * q * q)) @ Matrix.Rotation(w * q, 4, ax)
    e = min(1, v / .08) * math.exp(-max(0, v - .12) * 2.4); FL.data.energy = 900 * e + 40 * (v > 0); F2.data.energy = 170 * e
    for l in Li: l.data.energy = E0[l] * .45
i, n = map(int, os.environ.get("PART", "0/1").split("/")); FR = [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else range(NB); os.makedirs(OUTD, exist_ok=True); S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04; S.cycles.max_bounces = 4; S.cycles.light_sampling_threshold = .02
for f in list(FR)[i::n]:
    fn = f"{OUTD}/{f:04d}.png"
    if os.path.exists(fn): continue
    for o in MV: o.animation_data_clear()
    for v in (f + 1, f):
        pose3(v / 24)
        for o in MV:
            if o is not C: l, q, s = o.matrix_basis.decompose(); o.rotation_mode = "QUATERNION"; o.location, o.rotation_quaternion, o.scale = l, q, s
            o.keyframe_insert("location", frame=v); o.keyframe_insert("rotation_quaternion", frame=v)
    S.frame_set(f); S.render.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn + ".tmp.png", fn); print(f, flush=True)
