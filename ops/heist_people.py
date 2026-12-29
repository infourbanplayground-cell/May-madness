# -*- coding: utf-8 -*-
"""Real-looking people for the 3D films: Microsoft Rocketbox avatars (MIT licence, github.com/microsoft/Microsoft-Rocketbox), in our own kit (ops/heist-kit.py), running on Rocketbox's own motion capture.
human() has the same shape as ops/switch_kit.py's: it returns a collection to instance, facing +x. PPL = the folder with rb/repo, kitN.png, head.png; UAL = Quaternius' library, whose swing is carried over for the smash."""
import os, math
CACHE = {}
def _rb(): return os.environ["PPL"] + "/rb/repo/Assets/"
def _clip(name, folder="xy"):
    import bpy; D = bpy.data
    if name not in CACHE:
        old = set(D.objects); bpy.ops.import_scene.fbx(filepath=f"{_rb()}Animations/all_animations_max_motextr_{folder}/{name}.max.fbx"); new = [o for o in D.objects if o not in old]; an = next(o for o in new if o.type == "ARMATURE"); act = an.animation_data.action; act.use_fake_user = True
        for f in act.layers[0].strips[0].channelbags[0].fcurves:          # run on the spot: the film moves them
            if f.data_path == "location" and f.array_index < 2:
                a, b = f.keyframe_points[0].co.copy(), f.keyframe_points[-1].co.copy()
                for k in f.keyframe_points: d = a.y + (b.y - a.y) * (k.co.x - a.x) / (b.x - a.x); k.co.y -= d; k.handle_left.y -= d; k.handle_right.y -= d
        # the clip's skeleton rests in another pose than the avatar's: carry every bone over through both rests, or the arms stay stuck out
        sc = bpy.context.scene; TB, SB = CACHE["man"][0].data.bones, an.data.bones; rel = lambda b: b.parent.matrix_local.inverted() @ b.matrix_local if b.parent else b.matrix_local; n0, n1 = (int(round(v)) for v in act.frame_range); rows = {}
        for f in range(n0, n1 + 1):
            sc.frame_set(f); bpy.context.view_layer.update()
            for b in TB:
                if b.name in SB: m = rel(b).inverted() @ rel(SB[b.name]) @ an.pose.bones[b.name].matrix_basis; rows.setdefault(b.name, []).append((m.to_quaternion(), m.translation.copy()))
        cb = act.layers[0].strips[0].channelbags[0]; [cb.fcurves.remove(f) for f in list(cb.fcurves) if f.data_path.startswith("pose")]
        for n, r in rows.items():
            for i in range(1, len(r)): r[i][0].dot(r[i - 1][0]) < 0 and r[i][0].negate()
            for path, c, j in [("rotation_quaternion", 4, 0)] + ([("location", 3, 1)] if n.endswith("Pelvis") else []):
                for x in range(c):
                    fc = cb.fcurves.new(f'pose.bones["{n}"].{path}', index=x); fc.keyframe_points.add(len(r))
                    for i, q in enumerate(r): fc.keyframe_points[i].co = (n0 + i, q[j][x]); fc.keyframe_points[i].interpolation = "LINEAR"
                    fc.update()
        for b in CACHE["man"][0].pose.bones: b.rotation_mode = "QUATERNION"
        [D.objects.remove(o) for o in new]; CACHE[name] = act
    return CACHE[name]
def _racket(col):
    """A padel racket: a drop-shaped carbon head with its holes, a coloured rim, an open throat and a taped grip. Along +y from the hand, face to +z."""
    import bpy; D = bpy.data; k = "racket" + col
    if k in D.meshes: return D.meshes[k]
    n = 48; ol = lambda s, z: [(s * .128 * math.cos(a) * (1 - .16 * max(0, -math.sin(a))), .305 + s * .135 * math.sin(a), z) for a in (i * math.tau / n for i in range(n))]; v, f, m = [], [], []
    rings = [ol(.90, .019), ol(.97, .018), ol(1, .010), ol(1, -.010), ol(.97, -.018), ol(.90, -.019)]
    for r in rings: v += r
    for j in range(5):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); m.append(1)
    f += [tuple(range(n))[::-1], tuple(range(5 * n, 6 * n))]; m += [0, 0]
    def box(a, b, w, t, mt):
        d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d); q = (-d[1] / L * w / 2, d[0] / L * w / 2); s = len(v); v.extend([(p[0] + e * q[0], p[1] + e * q[1], z) for p in (a, b) for z in (-t / 2, t / 2) for e in (-1, 1)]); f.extend([tuple(s + i for i in t_) for t_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (2, 3, 7, 6), (0, 4, 5, 1))]); m.extend([mt] * 6)
    box((-.055, .195), (-.014, .09), .022, .030, 1); box((.055, .195), (.014, .09), .022, .030, 1); box((0, -.06), (0, .10), .034, .032, 2); box((0, -.075), (0, -.06), .042, .040, 1)
    for a in range(-4, 5):
        for b in range(-4, 5):
            x, y = a * .024 + (b % 2) * .012, .315 + b * .022
            if (x / .092) ** 2 + ((y - .305) / .098) ** 2 < 1:
                for z in (.0196, -.0196): s = len(v); v.extend([(x + .0062 * math.cos(i * math.tau / 8), y + .0062 * math.sin(i * math.tau / 8), z) for i in range(8)]); f.append(tuple(range(s, s + 8))); m.append(3)
    me = D.meshes.new(k); me.from_pydata(v, [], f); [me.materials.append(_flat(*q)) for q in (("rkface", (.035, .036, .042), .35), ("rk" + col, tuple(((int(col[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)), .4), ("rkgrip", (.62, .60, .56), .9), ("rkhole", (.002, .002, .002), .9))]; me.polygons.foreach_set("material_index", m); return me
def _flat(n, c, r):
    import bpy
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; P = m.node_tree.nodes["Principled BSDF"]; P.inputs["Base Color"].default_value = (*c, 1); P.inputs["Roughness"].default_value = r; return m
def _swing(arm):
    """Quaternius' overhead swing carried bone by bone onto the Rocketbox skeleton."""
    import bpy; from mathutils import Matrix, Vector; D = bpy.data
    if "swing" in CACHE: return CACHE["swing"]
    old = set(D.objects); bpy.ops.import_scene.gltf(filepath=os.environ["UAL"]); new = [o for o in D.objects if o not in old]; src = next(o for o in new if o.type == "ARMATURE"); A = next(a for a in D.actions if a.name.split(".")[0] == "Sword_Attack"); src.animation_data_create(); [src.animation_data.nla_tracks.remove(t) for t in list(src.animation_data.nla_tracks)]; src.animation_data.action = A; src.animation_data.action_slot = A.slots[0]
    MAP = {"Pelvis": ("hips", 0, 0), "Spine": ("spine.001", 0, 0), "Spine1": ("spine.002", 0, 0), "Spine2": ("spine.003", 0, 0), "Neck": ("neck", 0, 0), "Head": ("head", 0, 0)}
    for s in "RL": MAP.update({f"{s} Clavicle": (f"shoulder.{s}", f"{s} UpperArm", f"upper_arm.{s}"), f"{s} UpperArm": (f"upper_arm.{s}", f"{s} Forearm", f"forearm.{s}"), f"{s} Forearm": (f"forearm.{s}", f"{s} Hand", f"hand.{s}"), f"{s} Hand": (f"hand.{s}", f"{s} Finger2", f"f_middle.01.{s}"), f"{s} Thigh": (f"thigh.{s}", f"{s} Calf", f"shin.{s}"), f"{s} Calf": (f"shin.{s}", f"{s} Foot", f"foot.{s}"), f"{s} Foot": (f"foot.{s}", f"{s} Toe0", f"toe.{s}")})
    TB, SB = arm.data.bones, src.data.bones; Wt = arm.matrix_world.to_3x3().normalized(); hs = {}; act = D.actions.new("swing"); act.use_fake_user = True; ad = arm.animation_data_create(); keep = ad.action; ad.action = act; sc = bpy.context.scene; n0, n1 = (int(v) for v in A.frame_range); b_ = "Bip01 "; al = {}
    for t, (s, tc, st) in MAP.items(): al[t] = (Wt @ (TB[b_ + tc].head_local - TB[b_ + t].head_local)).normalized().rotation_difference((SB["DEF-" + st].head_local - SB["DEF-" + s].head_local).normalized()).to_matrix() if tc else Matrix.Identity(3)
    for b in arm.pose.bones: b.rotation_mode = "QUATERNION"
    for f in range(n0, n1 + 1):
        sc.frame_set(f); P = {}
        for b in TB:                                          # parents come first
            rel = b.parent.matrix_local.inverted() @ b.matrix_local if b.parent else b.matrix_local; base = (P[b.parent.name] if b.parent else Matrix.Identity(4)) @ rel; t = b.name[6:]
            if t in MAP:
                s = MAP[t][0]; pb = src.pose.bones["DEF-" + s]; dl = pb.matrix.to_3x3().normalized() @ SB["DEF-" + s].matrix_local.to_3x3().normalized().inverted(); R = Wt.inverted() @ dl @ al[t] @ Wt @ b.matrix_local.to_3x3(); M = R.to_4x4(); M.translation = base.translation
                if t == "Pelvis": M.translation += Wt.inverted() @ (pb.matrix.translation - SB["DEF-hips"].matrix_local.translation) * 100
                bs = base.inverted() @ M; q = arm.pose.bones[b.name]; q.rotation_quaternion = bs.to_quaternion(); q.keyframe_insert("rotation_quaternion", frame=f - n0)
                if t == "Pelvis": q.location = bs.translation; q.keyframe_insert("location", frame=f - n0)
                P[b.name] = M
            else: P[b.name] = base
    ad.action = keep; [D.objects.remove(o) for o in new]; CACHE["swing"] = act; return act
def human(kit, clip="run", frame=0, live=1., racket="d8263c", name="rb", size=1.):
    import bpy; from mathutils import Matrix, Vector; D = bpy.data; R = _rb(); PPL = os.environ["PPL"]
    if "man" not in CACHE:
        old = set(D.objects); bpy.ops.import_scene.fbx(filepath=R + "Avatars/Professions/Sports_Male_02/Export/Sports_Male_02.fbx"); new = [o for o in D.objects if o not in old]; CACHE["man"] = (next(o for o in new if o.type == "ARMATURE"), next(o for o in new if o.type == "MESH")); [c.objects.unlink(o) for o in new for c in list(o.users_collection)]
    A, M = CACHE["man"]; col = D.collections.new(name); a = A.copy(); a.data = A.data; m = M.copy(); m.data = M.data.copy(); m.parent = a; [setattr(q, "object", a) for q in m.modifiers if q.type == "ARMATURE"]; col.objects.link(a); col.objects.link(m); sc = bpy.context.scene; sc.collection.children.link(col); a.animation_data_clear(); bpy.context.view_layer.update()
    T = R + "Avatars/Professions/Sports_Male_02/Textures/m301_"
    for i, s in enumerate(m.data.materials):
        body = "body" in s.name; k = "rb%s%s" % ("b" if body else "h", kit if body else "")
        if k not in D.materials:
            mt = D.materials.new(k); mt.use_nodes = True; nt = mt.node_tree; P = nt.nodes["Principled BSDF"]; P.inputs["Roughness"].default_value = .74; P.inputs["Specular IOR Level"].default_value = .28; img = lambda p, c: (lambda t: (setattr(t, "image", D.images.load(p, check_existing=True)), setattr(t.image, "alpha_mode", "NONE"), c or setattr(t.image.colorspace_settings, "name", "Non-Color"), t)[-1])(nt.nodes.new("ShaderNodeTexImage")); nt.links.new(img(f"{PPL}/kit{kit}.png" if body else f"{PPL}/head.png", 1).outputs[0], P.inputs["Base Color"]); n = nt.nodes.new("ShaderNodeNormalMap"); n.inputs[0].default_value = 1.3; nt.links.new(img(T + ("body" if body else "head") + "_normal.tga", 0).outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], P.inputs["Normal"])
        m.data.materials[i] = D.materials[k]
    m.data.polygons.foreach_set("use_smooth", [True] * len(m.data.polygons))
    act = _swing(a) if clip == "smash" else _clip(*{"run": ("m_run_fast_02",), "run2": ("m_run_fast_01",), "idle": ("m_idle_neutral_01", "static"), "idle2": ("m_idle_breathe_01", "static")}[clip])
    if racket:                                                  # in the right hand, across the palm
        for b in a.pose.bones: b.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update(); W = a.matrix_world; h = lambda n: W @ a.data.bones["Bip01 " + n].head_local; H = h("R Hand"); fd = (h("R Finger2") - H).normalized(); td = (h("R Finger0") - H).normalized(); ax = (fd * .55 + td * .85).normalized(); z = fd.cross(ax).normalized(); z = z.cross(ax).normalized() if clip != "smash" else z; x = ax.cross(z); o = D.objects.new("rk", _racket(racket)); col.objects.link(o); Mw = Matrix((x, ax, z)).transposed().to_4x4(); Mw.translation = H + fd * .075; o.parent = a; o.parent_type = "BONE"; o.parent_bone = "Bip01 R Hand"; bpy.context.view_layer.update(); o.matrix_parent_inverse = Matrix.Identity(4); pb = a.pose.bones["Bip01 R Hand"]; o.matrix_basis = (W @ pb.matrix @ Matrix.Translation((0, pb.length, 0))).inverted() @ Mw
    ad = a.animation_data_create(); ad.action = None; t = ad.nla_tracks.new(); st = t.strips.new("s", int(-frame - 40), act); st.repeat = 60; st.scale = live; hasattr(st, "action_slot") and act.slots and setattr(st, "action_slot", act.slots[0]); clip == "smash" and st.__setattr__("extrapolation", "HOLD")
    piv = D.objects.new("piv", None); col.objects.link(piv); piv.rotation_euler = (0, 0, math.pi / 2); piv.scale = (size,) * 3; a.parent = piv; sc.collection.children.unlink(col); return col
