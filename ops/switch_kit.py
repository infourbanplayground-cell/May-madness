# -*- coding: utf-8 -*-
"""Cars for ops/heist-switch3d.py, modelled as smooth shells (no boxes): a lofted body, a glass cabin, round wheels with rims. Ours, no maker's design.
  make(kind, paint, MT) -> a collection to instance. kinds: saloon, suv, open, police, van. The car faces +x and stands on z = 0.
  python3 ops/switch_kit.py out.png   = a test picture of them all"""
import math, sys
import numpy as np

# station x, half width, sill, shoulder height, deck height (bonnet / boot), for each kind; then the cabin: base front, roof front, roof back, base back, roof height, roof half width
KIND = dict(
    saloon=dict(L=4.7, W=.93, sill=.24, nose=.62, bonnet=.90, cowl=.98, boot=1.03, tail=.90, cab=(.98, .12, -.98, -1.72), roof=1.45, rw=.62, wb=(1.42, -1.38), r=.335),
    suv=dict(L=4.75, W=.98, sill=.36, nose=.94, bonnet=1.12, cowl=1.18, boot=1.18, tail=1.12, cab=(1.0, .52, -1.90, -2.24), roof=1.88, rw=.77, wb=(1.45, -1.40), r=.40),
    open=dict(L=4.45, W=.95, sill=.20, nose=.55, bonnet=.80, cowl=.90, boot=.98, tail=.86, cab=(.72, .22, .1, 0), roof=1.24, rw=.62, wb=(1.38, -1.28), r=.345),
    van=dict(L=4.9, W=.98, sill=.30, nose=.80, bonnet=1.12, cowl=1.22, boot=1.30, tail=1.20, cab=(1.55, .72, -2.18, -2.36), roof=2.05, rw=.80, wb=(1.55, -1.55), r=.36))
KIND["police"] = KIND["saloon"]
ss = lambda v: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., v)))


def make(kind, paint, MT, lit=True, driver=None):
    import bpy
    k = KIND[kind]; L, W = k["L"], k["W"]; col = bpy.data.collections.new("car-" + kind)
    def obj(n, v, f, mats, idx=None, sub=0, smooth=True):
        me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, p)) for p in v], [], f); [me.materials.append(MT[q]) for q in mats]
        if idx is not None: me.polygons.foreach_set("material_index", idx)
        me.polygons.foreach_set("use_smooth", [smooth] * len(f)); me.update(); o = bpy.data.objects.new(n, me); col.objects.link(o)
        if sub: m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = sub
        return o
    # the body: one shell, rounded in plan at both ends
    xs = [L / 2 * q for q in (1.0, .985, .94, .84, .66, .46, .24, 0, -.24, -.46, -.68, -.86, -.95, -.988, -1.0)]; cf, cb = k["cab"][0], k["cab"][3]; op = kind == "open"
    def st(x):
        u = abs(x) / (L / 2); w = W * (1 - .17 * max(0, (u - .62) / .38) ** 2.2) * (1 if u < .99 else .93)
        if x > cf: d = k["nose"] + (k["bonnet"] - k["nose"]) * (1 - max(0, (x - L * .36) / (L * .14)) ** 1.6) + (k["cowl"] - k["bonnet"]) * max(0, 1 - (x - cf) / (L * .22))
        elif x > cb: d = k["cowl"] + (k["boot"] - k["cowl"]) * (cf - x) / (cf - cb)
        else: d = k["boot"] - (k["boot"] - k["tail"]) * ss((cb - x) / max(.3, L / 2 + cb)) ** 1.5
        s = k["sill"] + (.14 * max(0, (u - .82) / .18)); b = s + (d - s) * .60
        return w, s, b, d
    v, f, mi = [], [], []
    for x in xs:
        w, s, b, d = st(x); half = [(0, s), (w * .80, s), (w * .965, s + .06), (w, b - .10), (w * 1.0, b), (w * .965, b + (d - b) * .62), (w * .88, d - .012), (w * .60, d + .018), (0, d + .03)]
        v += [(x, y, z) for y, z in half] + [(x, -y, z) for y, z in half[-2:0:-1]]
    n = 16
    for i in range(len(xs) - 1):
        for j in range(n):
            a, b_, c, d_ = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; q = (a, b_, c, d_)
            top = j in (6, 7, 8, 9); xm = (xs[i] + xs[i + 1]) / 2
            if op and j in (7, 8) and -1.25 < xm < .62: continue                       # the open cockpit
            f.append(q); mi.append(1 if j in (0, 1, 14, 15) else 0)
    f += [tuple(range(n - 1, -1, -1)), tuple(range((len(xs) - 1) * n, len(xs) * n))]; mi += [0, 0]
    f = [tuple(reversed(q)) for q in f]; o = obj("body", v, f, (paint, "tyre"), mi, 2)
    # the cabin: glass all round, a painted roof and pillars
    if not op:
        a, b, c, d = k["cab"]; zr, rw = k["roof"], k["rw"]; zb = lambda x: st(max(min(x, a), d))[3] - .02; wb = lambda x: st(x)[0] * .87
        px = [a, a + (b - a) * .93, b - .10, (b + c) / 2 + .06, (b + c) / 2 - .06, c + .12, c + (d - c) * .12, d]
        cols = []
        for i, x in enumerate(px):                          # each rib: belt, up the side, across the roof
            u = 0 if i in (0, 7) else 1; t = [0, .985, 1, 1, 1, 1, .985, 0][i]; top = zb(x) + (zr - zb(x)) * t
            if u: cols.append([(x if t > .9 else x, s_ * y, z) for s_ in (1,) for y, z in ((wb(x), zb(x)), (wb(x) * .5 + rw * .52, zb(x) + (top - zb(x)) * .55), (rw * 1.02, top - .06), (rw * .72, top + .005), (0, top + .03))])
            else: cols.append([(x, y, zb(x) + .015) for y in (wb(x), wb(x) * .82, wb(x) * .62, wb(x) * .4, 0)])
        v = []; f = []; mi = []
        for cc in cols: v += cc + [(x, -y, z) for x, y, z in cc[-2::-1]]
        m = 9
        for i in range(7):
            for j in range(8):
                f.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1)); roof = 1 <= i <= 5 and j in (2, 3, 4, 5); pill = (i in (3,) and j in (0, 1, 6, 7)) or (i in (1, 5) and j in (0, 1, 6, 7) and kind == "van" and i == 5); mi.append(1 if roof or pill else 0)
        o = obj("cab", v, f, ("carglass", paint), mi, 1)
        # the pillars that frame the windscreen and the back window
        def tube(p, q, r, mat, k_=8):
            p, q = np.array(p, float), np.array(q, float); a_ = (q - p) / np.linalg.norm(q - p); s_ = np.cross(a_, (0, 0, 1.)); s_ /= np.linalg.norm(s_) + 1e-9; t_ = np.cross(a_, s_); vv = [e + r * (math.cos(i * math.tau / k_) * s_ + math.sin(i * math.tau / k_) * t_) for e in (p, q) for i in range(k_)]
            obj("tube", vv, [(i, (i + 1) % k_, k_ + (i + 1) % k_, k_ + i) for i in range(k_)], (mat,))
        for s_ in (1, -1): tube((a - .02, s_ * wb(a) * .93, zb(a) - .01), (b - .06, s_ * rw * .93, zr - .035), .035, paint); tube((d + .04, s_ * wb(d) * .92, zb(d)), (c + .10, s_ * rw * .93, zr - .035), .045, paint)
        if kind in ("suv",): [tube((b - .15, s_ * rw * .88, zr + .07), (c + .1, s_ * rw * .88, zr + .07), .022, "tyre") for s_ in (1, -1)]
    def ell(c, r, mat, seg=14, ring=8, cut=None):
        vv, ff = [], []
        for i in range(ring + 1):
            for j in range(seg): th = math.pi * i / ring; ph = math.tau * j / seg; vv.append((c[0] + r[0] * math.sin(th) * math.cos(ph), c[1] + r[1] * math.sin(th) * math.sin(ph), c[2] + r[2] * math.cos(th)))
        for i in range(ring):
            for j in range(seg): ff.append((i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg))
        return obj("ell", vv, ff, (mat,))
    def lathe(prof, c, mat, seg=28, side=1):               # a wheel part: (radius, offset out) turned about the axle
        vv = [(c[0] + r * math.cos(i * math.tau / seg), c[1] + side * h, c[2] + r * math.sin(i * math.tau / seg)) for r, h in prof for i in range(seg)]; return obj("wheel", vv, [(a * seg + i, a * seg + (i + 1) % seg, (a + 1) * seg + (i + 1) % seg, (a + 1) * seg + i) for a in range(len(prof) - 1) for i in range(seg)], (mat,))
    r = k["r"]
    for x in k["wb"]:
        w = st(x)[0]
        for s_ in (1, -1):
            c = (x, s_ * (w - .20), r); lathe([(r + .075, .10), (r + .075, .206), (r + .045, .214), (r - .1, .200)], c, "tyre", side=s_)     # the arch
            lathe([(r - .02, -.02), (r, .03), (r, .19), (r - .025, .235), (r * .72, .238), (r * .68, .21)], c, "tyre2", side=s_); lathe([(r * .69, .215), (r * .60, .205), (r * .57, .16), (0, .15)], c, "tyre", side=s_)
            for i in range(5):                              # five spokes
                a0 = i * math.tau / 5 + .3; ux, uz = math.cos(a0), math.sin(a0); px, pz = -uz, ux; q = [(ux * R + px * t_, uz * R + pz * t_) for R, t_ in ((.03, -.05), (r * .66, -.035), (r * .66, .035), (.03, .05))]; obj("spoke", [(x + e, c[1] + s_ * .222, r + g) for e, g in q] + [(x + e, c[1] + s_ * .16, r + g) for e, g in q], [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], ("rim",))
            lathe([(r * .70, .20), (r * .70, .236), (r * .63, .236), (r * .62, .20)], c, "rim", side=s_); lathe([(.055, .20), (.05, .232), (0, .236)], c, "rim", side=s_)
    # lamps, grille, mirrors, handles, plates
    nz, tz = k["nose"], k["tail"]; fx, bx = L / 2, -L / 2; hl, tl = ("hl", "tl") if lit else ("lampoff", "tloff")
    for s_ in (1, -1):
        ell((fx - .085, s_ * W * .60, nz - .11), (.12, .21, .062), hl); ell((bx + .055, s_ * W * .56, tz - .13), (.085, .27, .062), tl); ell((k["cab"][0] - .30, s_ * (W * .93 + .06), k["cowl"] + .045), (.07, .13, .062), paint); ell((k["cab"][0] - .345, s_ * (W * .93 + .06), k["cowl"] + .045), (.04, .10, .045), "carglass")
        [ell((x, s_ * (W + .005), st(x)[2] + .10), (.10, .018, .018), "rim" if kind != "van" else "tyre", 10, 6) for x in ((.05, -.95) if not op else (-.1,))]
    ell((bx + .07, 0, tz - .13), (.05, W * .62, .018), tl); ell((fx - .045, 0, nz - .13), (.07, W * .34, .05), "tyre"); ell((fx - .10, 0, k["sill"] + .16), (.10, W * .70, .055), "tyre"); ell((bx + .06, 0, k["sill"] + .16), (.09, W * .66, .055), "tyre")
    obj("plate", [(bx - .012, -.24, tz - .33), (bx - .012, .24, tz - .33), (bx - .012, .24, tz - .22), (bx - .012, -.24, tz - .22)], [(0, 3, 2, 1)], ("plate",)); obj("plate", [(fx + .012, -.24, k["sill"] + .20), (fx + .012, .24, k["sill"] + .20), (fx + .012, .24, k["sill"] + .30), (fx + .012, -.24, k["sill"] + .30)], [(0, 1, 2, 3)], ("plate",))
    for s_ in (1, -1):                                      # the door lines
        for x in ((.72, -.22, -1.12) if not op else (.55, -.55)):
            w, s0, b0, d0 = st(x); obj("seam", [(x - .007, s_ * (w * y + .004), z) for y, z in ((.985, s0 + .10), (1.0, b0 - .05), (.995, b0 + .03), (.955, d0 - .10))] + [(x + .007, s_ * (w * y + .004), z) for y, z in ((.985, s0 + .10), (1.0, b0 - .05), (.995, b0 + .03), (.955, d0 - .10))], [(i, i + 1, i + 5, i + 4) for i in range(3)], ("tyre",))
    if op:                                                  # the cockpit: floor, four seats, a dash, the screen
        obj("floor", [(.75, -.72, .45), (.75, .72, .45), (-1.35, .72, .45), (-1.35, -.72, .45)], [(0, 1, 2, 3)], ("seat2",))
        for x, y, w_ in ((-.30, .38, .25), (-.30, -.38, .25), (-1.12, 0, .62)): ell((x + .22, y, .60), (.30, w_, .12), "seat"); ell((x - .10, y, .88), (.12, w_, .33), "seat"); w_ < .4 and ell((x - .15, y, 1.20), (.07, .14, .09), "seat")
        ell((.58, 0, .86), (.22, .74, .12), "tyre"); lathe([(.17, .0), (.19, .02), (.17, .04), (.15, .02), (.17, .0)], (.34, .36, .93), "tyre2")
        a, b = k["cab"][:2]; z0, z1 = .90, k["roof"]; q = [(a, .78, z0), (a, .4, z0 + .03), (a + .06, 0, z0 + .04), (a, -.4, z0 + .03), (a, -.78, z0)]; p = [(b, .62, z1 - .03), (b + .05, .3, z1), (b + .08, 0, z1 + .01), (b + .05, -.3, z1), (b, -.62, z1 - .03)]; obj("screen", q + p, [(i, i + 1, i + 6, i + 5) for i in range(4)], ("carglass2",)); [obj("rail", [(x + dx, y, z + dz) for x, y, z in e for dx, dz in ((-.018, -.014), (.018, .014))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(e) - 1)], ("rim",)) for e in (p, [q[0], p[0]], [q[-1], p[-1]])]
    if kind == "police":
        ell((-.42, 0, k["roof"] + .055), (.11, .56, .03), "tyre"); [obj("bar", [(-.42 + a * .13 * q, s_ * (.02 + b * .56 + (1 - q) * (.05 if b == 0 else -.05)), k["roof"] + z) for q, z in ((1, .06), (1, .12), (.72, .155)) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in (0, 1) for j in range(4)] + [(8, 9, 10, 11)], (n_,), smooth=False) for s_, n_ in ((1, "sirR"), (-1, "sirB"))]
        for s_ in (1, -1):
            e = [st(x) for x in np.linspace(1.75, -1.75, 15)]; X_ = np.linspace(1.75, -1.75, 15); obj("stripe", [(x, s_ * (w * 1.0 + .012), b_ - .13) for x, (w, _, b_, _) in zip(X_, e)] + [(x, s_ * (w * 1.0 + .012), b_ + .02) for x, (w, _, b_, _) in zip(X_, e)], [(i, i + 1, 16 + i, 15 + i) for i in range(14)], ("pstripe",))
    return join(col, "car-" + kind + paint)


def join(col, name):
    """Everything in a collection as one mesh with its modifiers applied: hundreds of these stand in the city."""
    import bpy
    D = bpy.data; tmp = bpy.context.scene.collection; tmp.children.link(col); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F, I, S, M = [], [], [], [], {}
    for o in list(col.objects):
        e = o.evaluated_get(dg); me = e.to_mesh(); n = len(V); W = o.matrix_world; V += [tuple(W @ v.co) for v in me.vertices]
        for q in me.polygons: F.append(tuple(n + i for i in q.vertices)); I.append(M.setdefault(o.data.materials[q.material_index].name, len(M))); S.append(q.use_smooth)
        e.to_mesh_clear()
    tmp.children.unlink(col); [D.objects.remove(o) for o in list(col.objects)]; me = D.meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(D.materials[m]) for m in M]; me.polygons.foreach_set("material_index", I); me.polygons.foreach_set("use_smooth", S); me.update(); o = D.objects.new(name, me); col.objects.link(o); return col


RIG = {}
def human(action, frame, top, legs, MT, shoes="cwhite", skin="skin", hair="hair", racket=False, long=True, live=0, name="man"):
    """A person from Quaternius' Universal Animation Library (CC0), posed or moving, dressed by which bone each face follows. Faces +x."""
    import bpy, os
    from mathutils import Matrix, Vector
    D = bpy.data
    if not RIG:
        old = set(D.objects); bpy.ops.import_scene.gltf(filepath=os.environ["UAL"]); new = [o for o in D.objects if o not in old]; RIG["a"] = next(o for o in new if o.type == "ARMATURE"); RIG["m"] = next(o for o in new if o.type == "MESH" and "Mann" in o.name)
        for o in new: [c.objects.unlink(o) for c in list(o.users_collection)]
        me = RIG["m"].data; g = {q.index: q.name for q in RIG["m"].vertex_groups}; RIG["b"] = [g[max(v.groups, key=lambda q: q.weight).group] if v.groups else "" for v in me.vertices]; RIG["co"] = [v.co.copy() for v in me.vertices]
    c = D.collections.new(name); a = RIG["a"].copy(); a.data = RIG["a"].data; m = RIG["m"].copy(); m.data = RIG["m"].data.copy(); m.parent = a; [setattr(md, "object", a) for md in m.modifiers if md.type == "ARMATURE"]
    H = [v.z for v, b in zip(RIG["co"], RIG["b"]) if b == "DEF-head"]; hz = min(H) + (max(H) - min(H)) * .60; ymid = sum(v.y for v, b in zip(RIG["co"], RIG["b"]) if b == "DEF-head") / len(H)
    knee = [v.z for v, b in zip(RIG["co"], RIG["b"]) if b.startswith("DEF-thigh")]; kz = min(knee) + (max(knee) - min(knee)) * .30; el = [abs(v.x) for v, b in zip(RIG["co"], RIG["b"]) if b.startswith("DEF-upper_arm")]; ex = min(el) + (max(el) - min(el)) * .72
    names = [top, legs, shoes, skin, hair]; m.data.materials.clear(); [m.data.materials.append(MT[n]) for n in names]; idx = []
    for f in m.data.polygons:
        i = f.vertices[0]; b = RIG["b"][i]; v = RIG["co"][i]; z = f.center
        idx.append(4 if b == "DEF-head" and (z.z > hz or (z.y > ymid + .01 and z.z > hz - .10)) else 0 if b.startswith(("DEF-spine", "DEF-shoulder")) or (b.startswith("DEF-upper") and abs(z.x) < ex) else 1 if b == "DEF-hips" or (b.startswith("DEF-thigh") and (long or z.z > kz)) or (long and b.startswith("DEF-shin")) else 2 if b.startswith(("DEF-foot", "DEF-toe")) else 3)
    m.data.polygons.foreach_set("material_index", idx); m.data.polygons.foreach_set("use_smooth", [True] * len(idx)); a.animation_data_clear(); ad = a.animation_data_create(); A = D.actions[action]
    if live:                                                # it keeps moving: one strip repeated, started somewhere of its own
        t = ad.nla_tracks.new(); st = t.strips.new("s", int(-frame - 40), A); st.repeat = 60; st.scale = live
    else: ad.action = A; hasattr(ad, "action_slot") and len(A.slots) and setattr(ad, "action_slot", A.slots[0])
    c.objects.link(a); c.objects.link(m); sc = bpy.context.scene; sc.collection.children.link(c); live or sc.frame_set(int(frame)); bpy.context.view_layer.update()
    if racket:
        o = D.objects.new("racket", None); n = 26; ring = lambda k, z: [(k * .115 * math.cos(i * math.tau / n), .235 + k * .135 * math.sin(i * math.tau / n), z) for i in range(n)]; v = ring(1, -.019) + ring(1, .019) + ring(.86, -.021) + ring(.86, .021); f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(2 * n, 3 * n))[::-1], tuple(range(3 * n, 4 * n))] + [(n + i, n + (i + 1) % n, 3 * n + (i + 1) % n, 3 * n + i) for i in range(n)] + [((i + 1) % n, i, 2 * n + i, 2 * n + (i + 1) % n) for i in range(n)]
        h = len(v); v += [(x, y, z) for y in (-.08, .11) for x, z in ((-.017, -.015), (.017, -.015), (.017, .015), (-.017, .015))]; f += [(h + i, h + (i + 1) % 4, h + 4 + (i + 1) % 4, h + 4 + i) for i in range(4)]; me = D.meshes.new("rk"); me.from_pydata(v, [], f); [me.materials.append(MT[q]) for q in ("black", racket if isinstance(racket, str) else "black")]; me.polygons.foreach_set("material_index", [1 if n <= i < n + 2 else 0 for i in range(len(f))]); o = D.objects.new("rk", me); c.objects.link(o); o.parent = a; o.parent_type = "BONE"; o.parent_bone = "DEF-hand.R"; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (0, -.02, .03); o.rotation_euler = (0, 0, 0)
    if live: a.rotation_mode = "XYZ"; a.rotation_euler = (0, 0, math.pi / 2); sc.collection.children.unlink(c); return c
    dg = bpy.context.evaluated_depsgraph_get(); T = Matrix.Rotation(math.pi / 2, 4, "Z"); out = D.collections.new(name + "p"); bpy.context.view_layer.update()
    for o in [q for q in c.objects if q.type == "MESH"]:
        e = o.evaluated_get(dg); me = D.meshes.new_from_object(e); me.transform(T @ e.matrix_world); n_ = D.objects.new("p", me); out.objects.link(n_)
    sc.collection.children.unlink(c); [D.objects.remove(o) for o in list(c.objects)]; return out


def mats(MT, mat, srgb):
    """The materials the cars need: a clear coat over the paint."""
    for n, h, r in (("redcar", "c9091d", .28), ("black", "0c0b11", .22), ("cwhite", "efeae2", .30), ("cgrey", "6f7280", .30), ("w3", "c9b299", .32), ("cblue", "24406e", .28), ("csilver", "b4b8c0", .26)): MT[n] = mat(n, srgb(h), r, 0 if n in ("cwhite", "redcar", "black") else .35, Coat_Weight=1., Coat_Roughness=.04)[0]
    MT["carglass"] = mat("carglass", srgb("0a0d14"), .04, 0, Specular_IOR_Level=.9)[0]; MT["carglass2"] = mat("carglass2", srgb("27323c"), .04, 0, Alpha=.35)[0]
    for n, h, r, m in (("tyre", "0b0b0e", .7, 0), ("tyre2", "141418", .8, 0), ("rim", "a9abb2", .25, .9), ("plate", "e6d9a8", .5, 0), ("seat", "7a2a22", .6, 0), ("seat2", "2a1518", .9, 0), ("lampoff", "c8cdd4", .12, .2), ("tloff", "5a0c10", .15, 0), ("pstripe", "1d3f8a", .4, 0)): MT[n] = mat(n, srgb(h), r, m)[0]


if __name__ == "__main__":
    import bpy, importlib.util, os
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); s = importlib.util.spec_from_file_location("c3", ROOT + "/ops/club3d.py"); C = importlib.util.module_from_spec(s); s.loader.exec_module(C); X = C.X; X.SP = os.path.dirname(sys.argv[1]); X.start(0); MT = {}; mats(MT, X.mat, C.srgb)
    for n, h, e in (("hl", "fff0cf", 14), ("tl", "ff2018", 6), ("sirR", "ff1230", 8), ("sirB", "2050ff", 8)): MT[n] = C.emit(n, C.srgb(h), e)
    for i, (k, p) in enumerate((("open", "redcar"), ("saloon", "cwhite"), ("suv", "black"), ("police", "cwhite"), ("saloon", "csilver"), ("van", "w3"))):
        for j in (0, 1): C.inst(make(k, p, MT), (i % 3) * 5.6 - 5.6, -(i // 3) * 5.2 - j * 11, 0, .55 + j * math.pi)
    if "UAL" in os.environ:
        for n, h in (("skin", "a8683f"), ("hair", "17110f"), ("orangeT", "f0673a"), ("navyT", "20264a"), ("grey", "6c6a72")): MT[n] = X.mat(n, C.srgb(h), .8)[0]
        for i, (a, f, k) in enumerate((("Idle_Loop", 10, 1), ("Sword_Attack", 12, 1), ("Sword_Attack", 18, 1), ("Sitting_Idle_Loop", 5, 0), ("Driving_Loop", 5, 0), ("Jog_Fwd_Loop", 6, 1), ("Sword_Idle", 5, 1), ("Idle_Talking_Loop", 20, 0))): C.inst(human(a, f, ("orangeT", "navyT", "cwhite", "redcar")[i % 4], "navyT" if i % 2 else "grey", MT, racket=k and "redcar", long=not k), i * 1.5 - 5.2, -11.6, 0, -math.pi / 2)
    C.flat("g", -60, -60, 120, 120, 0, X.mat("g", C.srgb("4a4452"), .7)[0]); S = bpy.context.scene; l = bpy.data.lights.new("s", "SUN"); l.energy = 4.5; l.color = (1, .6, .35); l.angle = .02; o = bpy.data.objects.new("s", l); bpy.context.collection.objects.link(o); from mathutils import Vector; o.rotation_euler = Vector((.7, .5, -.5)).to_track_quat("-Z", "Y").to_euler()
    S.world.node_tree.nodes["Background"].inputs[0].default_value = (.36, .20, .45, 1); S.world.node_tree.nodes["Background"].inputs[1].default_value = .7
    c = X.CAM; c.location = (0, -21, 9); c.rotation_euler = (math.radians(50), 0, 0); c.data.angle = math.radians(42); c.data.dof.use_dof = False; S.view_settings.exposure = 0; S.render.resolution_x, S.render.resolution_y = 1400, 1100; S.render.resolution_percentage = 100; S.cycles.samples = 24; S.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
