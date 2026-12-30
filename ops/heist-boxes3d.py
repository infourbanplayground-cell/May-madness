"""EP.09's night films: THE BOXES. A wall of safe-deposit boxes inside the vault; every door that swings open has a pair in it. 16, then 8, then 4, then 2.
The inside of a box is left see-through, so ops/heist-boxes.py can put tonight's faces and names in after the draw, in a minute.
python3 ops/heist-boxes3d.py <work> <out dir> GROUP|QF|SEMI|FINAL ; PART=0/4 TH=1 W=648 SPP=10 ONLY=n,n ; writes %04d.png and map.json (where every picture, name plate and door number is)
GROUP and QF are one endless crane down the wall: the last frame meets the first, so four groups are one take."""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); MODE = sys.argv[3]; OUTD = sys.argv[2]; sys.argv = sys.argv[:3]
exec(compile(open(HERE + "/heist-vault3d.py").read(), "vault3d", "exec"))
from bpy_extras.object_utils import world_to_camera_view
s5 = lambda v: (lambda u: u ** 3 * (u * (6 * u - 15) + 10))(min(1, max(0, v))); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, v)))
FPS = 24; OW, OH = 1.76, 1.18; PIT = 1.66; GOLDM = MODE == "FINAL"
BODY = metal("body", (.80, .54, .22) if GOLDM else (.30, .31, .345), .30, "x", 1.1, grime=.42); DOORM = metal("doorm", (.92, .62, .24) if GOLDM else (.52, .53, .57), .24, "x", 1.6, grime=.30); PLATE = metal("plateb", (.93, .64, .28), .30, "x", 2.2, grime=.22); INN = metal("inn", (.40, .30, .20), .42, "z", 2.)
if MODE == "GROUP": NB, STEP, P = 4, 1.04, 100 / 24; HEAD = .84
elif MODE == "QF": NB, STEP, P = 2, 1.32, 127 / 24; HEAD = .84
else: NB, P = 2, 4.5
LOOP = MODE in ("GROUP", "QF"); PER = NB * PIT + (HEAD if LOOP else 0); NF = round(P * FPS)
cells = []; ORD = range(-1, 3) if LOOP else [0]; W2 = 1.30
def cell(z, g, i):
    par = None; fr = .075
    for x, w, zz, h in ((0, OW + 2 * fr, OH / 2 + fr / 2, fr), (0, OW + 2 * fr, -OH / 2 - fr / 2, fr), (-OW / 2 - fr / 2, fr, 0, OH), (OW / 2 + fr / 2, fr, 0, OH)): box((x, -.035, z + zz), (w, .13, h), BODY, 0, .012)
    for x, w, zz, h in ((0, OW, OH / 2 + .02, .04), (0, OW, -OH / 2 - .02, .04), (-OW / 2 - .02, .04, 0, OH), (OW / 2 + .02, .04, 0, OH)): box((x, .27, z + zz), (w, .50, h), INN, 0, .003)
    pz = z - OH / 2 - fr - .125; box((0, -.045, pz), (1.62, .05, .19), PLATE, 0, .010)
    for x in (-.77, .77): cyl(.014, -.07, -.082, CHROME, (x, pz), v=24, b=.003)
    h = D.objects.new("hinge", None); col.objects.link(h); h.location = (-OW / 2 + .012, -.045, z)
    d = bev_door = box((0, 0, 0), (OW - .03, .07, OH - .03), DOORM, 0, .014, None); d.parent = h; d.matrix_parent_inverse = Matrix.Identity(4); d.matrix_basis = Matrix.Translation((OW / 2 - .012, 0, 0))
    def on(o, x, y, zz): o.parent = h; o.matrix_parent_inverse = Matrix.Identity(4); m = o.matrix_basis.copy(); m.translation = (x + OW / 2 - .012, y, zz); o.matrix_basis = m
    r = box((0, 0, 0), (OW - .22, .02, OH - .22), BODY, 0, .010); on(r, 0, -.04, 0); r = box((0, 0, 0), (OW - .28, .02, OH - .28), DOORM, 0, .008); on(r, 0, -.046, 0)
    p = box((0, 0, 0), (.50, .02, .30), PLATE, 0, .006); on(p, -.36, -.062, .16)
    for x in (.30, .62): a = cyl(.085, 0, -.03, CHROME, v=64, b=.006); on(a, x, -.070, -.02); a = cyl(.062, 0, -.02, BRASS, v=64, b=.004); on(a, x, -.092, -.02); a = box((0, 0, 0), (.014, .01, .062), INK, 0, .001); on(a, x, -.104, -.02)
    a = box((0, 0, 0), (.62, .05, .045), CHROME, 0, .016); on(a, -.36, -.11, -.22)
    for x in (-.62, -.10): a = box((0, 0, 0), (.05, .06, .05), CHROME, 0, .01); on(a, x, -.08, -.22)
    for sx in (-1, 1):
        for sz in (-1, 1): a = cyl(.017, 0, -.012, CHROME, v=6, b=.003); on(a, sx * (OW / 2 - .075), -.040, sz * (OH / 2 - .075))
    # the inside of the door is seen once it is open
    a = box((0, 0, 0), (OW - .20, .02, OH - .20), INN, 0, .006); on(a, 0, .042, 0)
    li = light((0, .30, z + OH / 2 - .03), (0, .0, z - .5), .9, 1, (1, .70, .36), .22); lo = light((0, .42, z), (0, -3, z - .1), 1.4, 1, (1, .60, .26), .9)
    lo.visible_camera = li.visible_camera = False
    cells.append(dict(g=g, i=i, z=z, pz=pz, h=h, li=li, lo=lo))
for g in ORD:
    top = -g * PER
    for i in range(NB):
        if LOOP and ((g == -1 and i < NB - 1) or (g == 1 and i > 1) or g > 1): continue      # only what the crane ever sees
        cell(top - i * PIT if LOOP else PIT / 2 + .24 - i * (PIT + .06), g, i)
    if LOOP: hz = top + OH / 2 + .075 + HEAD / 2 + .02; box((0, -.05, hz), (1.92, .09, HEAD - .22), DOORM, 0, .02); box((0, -.10, hz), (1.78, .03, HEAD - .34), PLATE, 0, .012); [cyl(.026, -.115, -.135, CHROME, (x, hz), v=6, b=.005) for x in (-.80, .80)]
zlo, zhi = min(c["z"] for c in cells) - 6, max(c["z"] for c in cells) + 6; zm = (zlo + zhi) / 2
# the wall round the boxes, with holes only where the boxes are
for sx in (-1, 1): box((sx * (OW / 2 + .075 + 1.5), .02, zm), (3.0, .10, zhi - zlo), WALL, 0, .004); box((sx * (OW / 2 + .075 + .16), -.06, zm), (.10, .10, zhi - zlo), BODY, 0, .012)
zs = sorted((c["z"] for c in cells), reverse=True); ed = [(zhi, zs[0] + OH / 2 + .07)] + [(a - OH / 2 - .07, b + OH / 2 + .07) for a, b in zip(zs, zs[1:])] + [(zs[-1] - OH / 2 - .07, zlo)]
for a, b in ed: box((0, .02, (a + b) / 2), (OW + .16, .10, a - b), WALL, 0, .003)
for k in range(int((zhi - zlo) / .415)): [cyl(.022, -.11, -.122, CHROME, (sx * (OW / 2 + .235), zlo + k * .415), v=24, b=.006) for sx in (-1, 1)]
YC = -4.35; LENS = 24 * 4.35 / 2.28; cam((0, YC, 0), (0, 0, 0), LENS); C = S.camera; C.rotation_mode = "QUATERNION"; C.data.clip_end = 40
RIG = [(light((-2.0, -2.6, 1.7), (0, 0, 0), 1.0, 165, WARM), 1), (light((2.3, -1.7, -.3), (0, 0, -.2), .5, 95, COOL, 2.6), 1), (light((-2.1, -1.2, -1.6), (0, 0, -1), .35, 34, PINK, 1.6), 1), (light((0, -5.2, 2.6), (0, 0, 0), 2.6, 90, (.95, .92, .9)), 1)]; RP = [(l, l.location.copy()) for l, _ in RIG]
def camz(t):
    if not LOOP: return 0
    n = math.floor(t / P); u = t - n * P; stops = [i * PIT for i in range(NB)] + [PER]; T_ = [i * P / NB for i in range(NB + 1)]
    j = min(NB - 1, int(u / (P / NB))); k = (u - T_[j]) / (P / NB); hold = .42 if MODE == "GROUP" else .50; e = .10 * k / 1 + .90 * s5((k - hold) / (1 - hold)); return -(n * PER + stops[j] + (stops[j + 1] - stops[j]) * e) + (.12 if MODE == "GROUP" else -.30)
def opened(c, t):
    if LOOP: T = c["g"] * P + c["i"] * (P / NB if MODE == "GROUP" else 1.32) + (.10 if c["i"] == 0 else -.30); d = .62
    else: T = ((1.06, 2.33) if GOLDM else (.73, 1.61))[c["i"]]; d = 1.0
    v = (t - T) / d; return s5(v) + (.035 * math.exp(-5 * (v - 1)) * math.sin((v - 1) * 11) if v > 1 else 0)
def put(t):
    z = camz(t); q = 2 * math.pi * t / P
    if LOOP: p = Vector((.34 * math.sin(q), YC, z + .10)); g = Vector((-.04 * math.sin(q), 0, z))
    else: k = ss(t / P); p = Vector((-.42 + .60 * k, YC - .85 + .55 * k, .35 - .45 * k)); g = Vector((0, 0, -.02)); z = 0
    C.location = p; C.rotation_quaternion = lookat(g - p, Vector((0, 0, 1))).to_quaternion()
    for l, o in RP: l.location = o + Vector((0, 0, z))
    for c in cells: k = opened(c, t); c["h"].rotation_euler = (0, 0, -math.radians(104) * k); c["li"].data.energy = 9 * min(1, max(0, k * 1.6)); c["lo"].data.energy = 26 * min(1, max(0, k))
S.cycles.max_bounces = 4; S.cycles.glossy_bounces = 3; S.cycles.diffuse_bounces = 2; S.cycles.light_sampling_threshold = .02; S.render.film_transparent = True; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.motion_blur_position = "START"; S.render.use_persistent_data = True; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04
wd.node_tree.nodes["Background"].inputs[1].default_value = .10; os.makedirs(OUTD, exist_ok=True)
def proj(v): q = world_to_camera_view(S, C, Vector(v)); return [round(q.x * 1080, 2), round((1 - q.y) * 1920, 2)]
quad = lambda x0, x1, z0, z1, y: [proj((x, y, z)) for x, z in ((x0, z1), (x1, z1), (x1, z0), (x0, z0))]
MP = []
for f in range(NF):
    t = f / FPS; put(t); bpy.context.view_layer.update(); r = []
    for c in cells:
        if LOOP and abs(c["z"] - C.location.z) > 3.6: continue
        m = c["h"].matrix_world; dn = [proj(m @ Vector((OW / 2 - .012 - .36 + x, -.0735, .16 + z))) for x, z in ((-.23, .13), (.23, .13), (.23, -.13), (-.23, -.13))]
        e = .07; r.append(dict(g=c["g"], i=c["i"], k=round(max(0, opened(c, t)), 3), pic=quad(-OW / 2 - e, OW / 2 + e, c["z"] - OH / 2 - e, c["z"] + OH / 2 + e, .50), plate=quad(-.80, .80, c["pz"] - .09, c["pz"] + .09, -.0705), num=dn))
    hd = [dict(g=g, q=quad(-.86, .86, (hz := -g * PER + OH / 2 + .075 + HEAD / 2 + .02) - (HEAD - .38) / 2, hz + (HEAD - .38) / 2, -.1155)) for g in ORD if abs(-g * PER + 1 - C.location.z) < 3.8] if LOOP else []
    MP.append(dict(cells=r, heads=hd))
json.dump(dict(nf=NF, nb=NB, period=P, frames=MP), open(f"{OUTD}/map.json", "w"))
i, n = map(int, os.environ.get("PART", "0/1").split("/")); FR = [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else range(NF)
MV = [C] + [c["h"] for c in cells]
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()      # bevels baked in, and everything that stays still made one object: a frame costs a third
for o in [o for o in S.objects if o.type == "MESH" and o.modifiers]: me = D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
for pr in [None] + [c["h"] for c in cells]:
    q = [o for o in S.objects if o.type == "MESH" and o.parent is pr]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in q]; bpy.context.view_layer.objects.active = q[0]; bpy.ops.object.join()
for f in list(FR)[i::n]:
    fn = f"{OUTD}/{f:04d}.png"
    if os.path.exists(fn): continue
    for o in MV: o.animation_data_clear()
    for g in (f + 1, f):
        put(g / FPS); C.keyframe_insert("location", frame=g); C.keyframe_insert("rotation_quaternion", frame=g); [c["h"].keyframe_insert("rotation_euler", frame=g) for c in cells]
    S.frame_set(f); S.render.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn + ".tmp.png", fn); print(f, flush=True)
