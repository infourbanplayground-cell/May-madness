# -*- coding: utf-8 -*-
"""Heist finale "Lights on" (EP.09), key frames in the 3D club: the dark club, a court at a time comes on with a contender's
name, the case on Court 4, the sign. NAMES=dir of heist-finale-names.mjs. W=1200 SPP=16 OUT=dir $SP/bv/bin/python ops/heist-finale-mock.py 1 2 ..."""
import importlib.util, os, sys, math
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); _s = importlib.util.spec_from_file_location("c3", HERE + "/ops/club3d.py"); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
import bpy
from mathutils import Matrix
X, ND = C.X, os.environ["NAMES"]; NM = {i: f"{ND}/name{i}.png" for i in (1, 2, 3, 4)}
def case(x, y, a=.5):
    """The prize case: brushed metal, a hand's width open, gold light pouring out."""
    m = C.mat("alu", (.30, .31, .33, 1), .28, .95)[0]; g = C.emit("gold", (1, .50, .06, 1), 26); st = C.MT["steel"]; R = Matrix.Rotation(a, 4, "Z"); old = set(C.D.objects); W, D_, H = 1.0, .62, .17
    C.boxes("base", [((0, 0, H / 2), (W, D_, H), 0)], m); C.boxes("rim", [((sx * (W / 2), sy * (D_ / 2), H / 2), (.07, .07, H + .02), 0) for sx in (-1, 1) for sy in (-1, 1)], st); C.boxes("glow", [((0, 0, H + .012), (W - .10, D_ - .10, .02), 0)], g)
    t = Matrix.Rotation(math.radians(-38), 3, "X"); o = C.boxes("lid", [((0, -D_ / 2, 0), (W, D_, .10), 0)], m); o.matrix_world = Matrix.Translation((0, D_ / 2, H + .05)) @ t.to_4x4(); C.boxes("hand", [((0, -D_ / 2 - .05, H * .55), (.26, .03, .03), 0)] + [((s * .12, -D_ / 2 - .025, H * .55), (.03, .05, .03), 0) for s in (-1, 1)] + [((s * .33, -D_ / 2 - .008, H * .8), (.09, .02, .07), 0) for s in (-1, 1)], st)
    bpy.context.view_layer.update(); T = Matrix.Translation((x, y, .035)) @ R
    for o in C.D.objects:
        if o not in old: o.matrix_world = T @ o.matrix_world
    q = T @ C.Vector((0, -.25, .42)); X.light(q, T @ C.Vector((0, -2.4, .0)), .5, 26, (1, .55, .12), .15)
S = {  # lit, sign, sky, spill, eye, target, lens
    1: ((), False, .22, 0, (24.0, -13.0, 11.5), (28.5, 22, 3.2), 21), 2: ((1,), False, .22, .1, (17.6, -5.2, 1.5), (10.2, 9.0, 3.7), 21), 3: ((1, 2), False, .25, .5, (25.4, 15.6, 1.5), (20.4, 29.0, 3.4), 21),
    4: ((1, 2, 3), False, .28, .7, (24.6, 22.6, 1.4), (37.0, 31.4, 3.7), 21), 5: ((1, 2, 3, 4), False, .35, 1, (38.0, 16.6, .62), (41.8, 20.2, 1.35), 22), 6: ((1, 2, 3, 4), True, .45, 1, (25.6, 10.0, 1.5), (35.4, 9.2, 3.4), 24)}
for k in map(int, sys.argv[1:]):
    lit, sg, sky, sp, e, t, ln = S[k]; s = C.build(True, lit, NM, sg, sp, sky)
    if k == 5: case(39.9, 18.9)
    if k in (1, 2): X.light((60, -30, 60), (28, 18, 0), 30, 9000, (.45, .58, 1))          # the moon
    s.render.resolution_x, s.render.resolution_y = X.W * 9 // 16, X.W; X.cam(e, t, ln); X.CAM.data.dof.use_dof = False; s.render.filepath = f"{X.OUT}/finale-{k}.png"; bpy.ops.render.render(write_still=True); print("shot", k, flush=True)
