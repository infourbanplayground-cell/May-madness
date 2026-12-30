"""EP.09, THE VAULT part 2: the same vault door as part 1, filmed again with nothing behind it (see-through), so the painted room shows inside and the camera can fly in, and be thrown out.
python3 ops/heist-chair-door.py <work> <out dir> IN|OUT ; PART=0/4 TH=1 W=720 SPP=16 ; ops/heist-chair.py puts the room behind it with the same camera (depth())."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); MODE = sys.argv[3]; src = open(HERE + "/heist-vault-film.py").read().split("MOVE = lambda:")[0]; a, b = src.index("gold = metal("), src.index("# three sets of light"); src = src[:a] + src[b:]
OUTD = sys.argv[2]; sys.argv = sys.argv[:3]; exec(compile(src.replace("os.path.dirname(os.path.abspath(__file__))", "HERE"), "vaultfilm", "exec"))
from heist_chair_cut import *
S.render.film_transparent = True; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.motion_blur_position = "START"; S.render.use_persistent_data = True
[setattr(o, "location", (0, -8.0, -1.75)) for o in S.objects if o.type == "MESH" and o.data.materials and o.data.materials[0] == CONC]      # the floor stops at the wall
MV = [C, hub, REG['gear']] + [o for o, _, _ in rod0.values()]
def pose2(u):
    state(29.); y, x, z, g, sh = (inn if MODE == "IN" else out)(u)      # everything as at the end of part 1: lit, unlocked
    hub.matrix_basis = Matrix.Translation((1.2, .1, 0)) @ Matrix.Rotation(-math.radians(g), 4, "Z") @ Matrix.Translation((-1.2, -.1, 0)); C.location = (x, y, z); C.rotation_quaternion = q_of((x, y, z), (x * .9, y + 5, z * .9), (0, 0, 1)); C.data.lens = LENS; C.data.dof.use_dof = False
    for i, h in REG['key'].items(): h.matrix_basis = Matrix.Translation((0, 0, 60 + 3 * i))
    for k, (o, m, w) in rod0.items(): o.matrix_basis = Matrix.Translation(-w * .165 * (1 - sh)) @ m; b = REG['lamp'][k].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .52 * (1 - sh) + .02, .08, 1); b.inputs["Emission Strength"].default_value = 9
    REG['gear'].matrix_basis = Matrix.Rotation(-(1 - sh) * 1.05, 4, "Y") @ gear0
    k = min(1, g / 25)
    for l in Li: l.data.energy = E0[l] * k * .45
i, n = map(int, os.environ.get("PART", "0/1").split("/")); NFR = NIN if MODE == "IN" else NOUT; FR = [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else range(NFR); os.makedirs(OUTD, exist_ok=True); S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04
for f in list(FR)[i::n]:
    fn = f"{OUTD}/{f:04d}.png"
    if os.path.exists(fn): continue
    for o in MV: o.animation_data_clear()
    for v in (f + 1, f):
        pose2(v / 24)
        for o in MV:
            if o is not C: l, q, s = o.matrix_basis.decompose(); o.rotation_mode = "QUATERNION"; o.location, o.rotation_quaternion, o.scale = l, q, s
            o.keyframe_insert("location", frame=v); o.keyframe_insert("rotation_quaternion", frame=v)
    S.frame_set(f); S.render.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn + ".tmp.png", fn); print(f, flush=True)
