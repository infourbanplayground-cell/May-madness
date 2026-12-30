"""THE VAULT part 3, the ending (owner, 30 Dec: "can we have the vault turn into the medal"): the shut door comes off its wall, turns over once like a coin and is the season's medal; the ribbon drops into its slot.
The medal is the printed one, from its own 3MF, so the engraved back passes on the way round. See-through frames; ops/heist-medal-end.py puts the wall, the room and the words behind and over them.
python3 ops/heist-medal-turn.py <work> <out dir> COIN|WALL ; PART=0/4 TH=1 W=648 SPP=10 ONLY=n,n"""
import os, sys, math, zipfile, re
HERE = os.path.dirname(os.path.abspath(__file__)); MODE = sys.argv[3]; src = open(HERE + "/heist-vault-film.py").read().split("MOVE = lambda:")[0]; a, b = src.index("gold = metal("), src.index("# three sets of light"); src = src[:a] + src[b:]
OUTD = sys.argv[2]; sys.argv = sys.argv[:3]; exec(compile(src.replace("os.path.dirname(os.path.abspath(__file__))", "HERE"), "vaultfilm", "exec"))
import heist_chair_cut as cut; from heist_medal_cut import *
R_ = os.path.dirname(HERE) + "/"
S.render.film_transparent = True; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.motion_blur_position = "START"; S.render.use_persistent_data = True
state(29.); bpy.context.view_layer.update()
for i, h in REG['key'].items(): h.matrix_basis = Matrix.Translation((0, 0, 60 + 3 * i))
hub.matrix_basis = Matrix.Identity(4)
for k, (o, m, w) in rod0.items(): o.matrix_basis = m; q = REG['lamp'][k].node_tree.nodes["Principled BSDF"]; q.inputs["Emission Color"].default_value = (1, .02, .08, 1); q.inputs["Emission Strength"].default_value = 9
# what is wall and what is door
far = lambda o: max((abs(c) for v in o.bound_box for c in (o.matrix_world @ Vector(v))[0::2]), default=0)
wall = [o for o in S.objects if o.type in ("MESH", "CURVE") and o.parent is None and (far(o) > 1.55 or (o.data.materials and o.data.materials[0] == CONC))]
coin = D.objects.new("coin", None); thin = D.objects.new("thin", None); col.objects.link(coin); col.objects.link(thin); thin.parent = coin
for o in list(S.objects):
    if o.type in ("MESH", "CURVE", "EMPTY") and o.parent is None and o not in wall and o not in (coin, thin): o.parent = thin
drop = wall if MODE == "COIN" else [o for o in S.objects if o.type in ("MESH", "CURVE") and o not in wall]
for o in drop: D.objects.remove(o)
if MODE == "COIN":
    def pol(n, c, r, mt=1., coat=0.): m = D.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = mt; b.inputs["Roughness"].default_value = r; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .06; return m
    AU, NV = pol("au", (1., .62, .17), .24), pol("navy", (.004, .010, .052), .5, 0.)
    medal = D.objects.new("medal", None); col.objects.link(medal); medal.parent = coin; K = 1.445 / 35; xml = zipfile.ZipFile(R_ + "brand/heist/medal/heist-medal-and-keychain.3mf").read("3D/3dmodel.model").decode()
    for oid, mat in (("5", NV), ("6", AU)):
        x = re.search(rf'<object id="{oid}".*?</object>', xml, re.S)[0]; V = [tuple(map(float, v)) for v in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', x)]; F = [tuple(map(int, v)) for v in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', x)]
        me = D.meshes.new("m" + oid); me.from_pydata([((p[0] - 144.9856) * K, -(p[2] - 2.5) * K, (p[1] - 122.575) * K) for p in V], [], F); me.validate(); me.materials.append(mat); o = D.objects.new("m" + oid, me); col.objects.link(o); o.parent = medal; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(28)); o.select_set(False)
    NV.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .16
    # the ribbon: the printed one, both ends through the slot, one falling in front of the bar and one behind
    im = D.images.load(R_ + "brand/heist/medal/ribbon/medal-ribbon-print.png"); rb = D.materials.new("rib"); rb.use_nodes = True; N, L = rb.node_tree.nodes, rb.node_tree.links; ti = N.new("ShaderNodeTexImage"); ti.image = im; b = N["Principled BSDF"]; g_ = N.new("ShaderNodeGamma"); g_.inputs[1].default_value = 1.35; L.new(ti.outputs[0], g_.inputs[0]); L.new(g_.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .8; b.inputs["Specular IOR Level"].default_value = .15
    rib = []
    for sg, yf in ((-1, -1), (1, 1)):
        SL = 40 * K; hw = 12.4 * K; prof = [(0., 0.), (yf * .075, -.045), (yf * .135, .0), (yf * .15, .10)] + [(yf * (.15 - .02 * min(1, s)), .10 + s) for s in np.linspace(.15, 5.2, 30)]; V, F, UV = [], [], []; d = 0; prev = prof[0]
        for y, z in prof:
            d += math.hypot(y - prev[0], z - prev[1]); prev = (y, z); lean = sg * .235 * max(0, z)
            for e in (-1, 1): V.append((lean + e * hw, y, SL + z + (-sg * e * .10 * min(1, max(0, z) / .4)))); UV.append(((2 + 25 + d / K) / 904, .5 - e * 12.4 / 29))
        F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]; me = D.meshes.new("rib"); me.from_pydata(V, [], F); u = me.uv_layers.new(); [setattr(u.data[l.index], "uv", UV[l.vertex_index]) for l in me.loops]; me.materials.append(rb); o = D.objects.new("rib", me); col.objects.link(o); [setattr(p, "use_smooth", True) for p in me.polygons]; o.parent = medal; q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .012; rib.append((o, sg))
Lm = [light((-3.2, -5.2, 3.4), (0, -.9, .1), 2.6, 330, (1, .80, .56)), light((3.6, -3.6, 1.2), (0, -.9, 0), .7, 260, COOL, 4.2), light((-3.4, -2.6, -1.8), (0, -.9, 0), .5, 170, PINK, 3.4), light((0, -7.5, -3.8), (0, -.9, 0), 3.2, 170, (1, .62, .30)), light((0, -3.4, 4.6), (0, -.9, .6), 2.2, 220, (1, .86, .66))]
for x_, z_, sx, sz, e_, c_ in ((-1.6, 3.2, 5.5, 3.0, 300, (1, .84, .62)), (2.6, -1.8, 3.6, 3.4, 95, (1, .62, .34))):      # what the flat gold sees: two soft windows behind the camera
    Lm.append(light((x_, -10.5, z_), (0, -.9, 0), sx, e_, c_, sz))
Em = [l.data.energy for l in Lm]; GLN = light((0, -4.0, 0), (0, -.9, 0), .16, 0., (1, .93, .80), 6.)
def pose3(t):
    if MODE == 'WALL': t = TM      # one picture of the wall, from as far back as the camera ever goes
    y, x, z, _, _ = cut.out(cut.TOUT); d, zc = camera(t, y, z); C.location = (x * (1 - turned(t)), d, zc); C.rotation_quaternion = q_of(C.location, (x * .9 * (1 - turned(t)), 5, zc + .002), (0, 0, 1)); C.data.lens = cut.LENS; C.data.dof.use_dof = False
    if MODE != "COIN": return
    p, g, sy, sw, dz = coin_at(t); coin.matrix_basis = Matrix.Translation((0, p, dz)) @ Matrix.Translation((0, 0, 1.7 * ss(t / HANG))) @ Matrix.Rotation(sw, 4, "Y") @ Matrix.Translation((0, 0, -1.7 * ss(t / HANG))) @ Matrix.Rotation(math.radians(g), 4, "Z"); door = g < 90
    thin.matrix_basis = Matrix.Diagonal((1, sy, 1, 1)) if door else Matrix.Translation((0, 0, 90)); medal.matrix_basis = Matrix.Translation((0, 0, -90)) if door else Matrix.Identity(4); REG['gear'].matrix_basis = Matrix.Rotation(-1.6 * ss(t / .9) - 1.05 * 0, 4, "Y") @ gear0
    k = 1 - s5((t - RIB + .42) / .42)
    for o, sg in rib: o.matrix_basis = Matrix.Translation((sg * .235 * 5.4 * k, 0, 5.4 * k))
def lights(t):
    if MODE == "WALL": return [setattr(l.data, "energy", 0) for l in Lm + Li + [GLN]]
    m = ss((t - .25) / 1.0)
    for l, e in zip(Lm, Em): l.data.energy = e * m
    for l in Lw: l.data.energy = E0[l] * (1 - .8 * m)
    for l in Li: l.data.energy = 0
    v = (t - GLINT) / .9; GLN.data.energy = 330 * ss(v / .15) * (1 - ss((v - .85) / .15)); GLN.location = (-3.4 + 6.8 * v, -4.2, .4); GLN.rotation_euler = (Vector((0, -.9, 0)) - GLN.location).to_track_quat("-Z", "Y").to_euler()
MV = [C] + ([coin, REG['gear']] + [o for o, _ in rib] if MODE == "COIN" else [])
i, n = map(int, os.environ.get("PART", "0/1").split("/")); FR = [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else range(NM if MODE == "COIN" else 1); os.makedirs(OUTD, exist_ok=True); S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04
for f in list(FR)[i::n]:
    fn = f"{OUTD}/{f:04d}.png"
    if os.path.exists(fn): continue
    for o in MV: o.animation_data_clear()
    lights(f / 24); far_ = {}
    for v in (f + 1, f):
        pose3(v / 24 if (v == f or MODE != "COIN" or (coin_at(v / 24)[1] < 90) == (coin_at(f / 24)[1] < 90)) else f / 24)      # never smear across the change from door to medal
        for o in MV:
            if o is not C:
                l, q, s = o.matrix_basis.decompose(); o.rotation_mode = "QUATERNION"
                if v == f + 1: far_[o.name] = q
                elif q.dot(far_[o.name]) < 0: q.negate()
                o.location, o.rotation_quaternion, o.scale = l, q, s
            o.keyframe_insert("location", frame=v); o.keyframe_insert("rotation_quaternion", frame=v)
    S.frame_set(f); S.render.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn + ".tmp.png", fn); print(f, flush=True)
