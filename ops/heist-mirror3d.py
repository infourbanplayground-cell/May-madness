# -*- coding: utf-8 -*-
"""MUSCAT HEIST EP.08 "NO WAY BACK": IN THE MIRROR (27 Dec 2026). The owner's EP.07 painting has Hassan driving off with the money; this is
the road after it. One shot from the driver's window: lit signs pass over the road (the owner's own paintings, unchanged) and with each one
another pair of headlights turns up in the wing mirror, which is a real mirror. "Points in mirror are closer than they appear."
  python3 ops/heist-mirror3d.py <first> <last> [step]     W=648 SPP=12 OUT=<dir> ART=<folder with the lineup, loot and P-<id> pictures>
Words, grade and sound: heist-mirror3d-finish.py."""
import json, math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24; B = .6                                            # the track is 100 bpm
PASS = [4 * B, 8 * B, 12 * B, 18 * B, 26 * B]               # when each sign goes over
END, DUR = 26 * B, 33 * B; N = round(DUR * FPS)
cl = lambda v: max(0., min(1., v)); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(cl(v))
GAP = json.loads(os.environ.get("GAP", '{"AAMIR": 18, "QUSAI": 32, "ALMUNTASER": 40, "HAMED": 50}'))
_t = np.arange(-1, DUR + 1, 1 / 240)                          # the car eases off so a sign can be read, then goes
_v = 25 - sum(18.5 * np.exp(-((_t - p + w) / (.52 * k)) ** 4) for p, w, k in zip(PASS, (1.05, 1.0, 1.0, 1.35, 1.75), (1.3, 1.2, 1.2, 1.9, 2.6)))
_s = np.cumsum(_v) / 240; dist = lambda t: float(np.interp(t, _t, _s) - np.interp(0, _t, _s))
CARS = [(-3.35, [(0, 420), (PASS[1] - 1.9, 400), (PASS[1] + .2, 40), (PASS[3], 24), (PASS[4], 11.5), (DUR, 9.2)]),        # x, how far behind
        (.75, [(0, 420), (PASS[2] - 1.9, 400), (PASS[2] + .2, 48), (PASS[3], 32), (PASS[4], 14), (DUR, 11)]),
        (-1.45, [(0, 420), (PASS[3] - 2.2, 400), (PASS[3] + .1, 50), (PASS[4], 24), (DUR, 18.5)])]
def back(k, t): a = CARS[k][1]; i = max(j for j, (x, _) in enumerate(a) if x <= t or j == 0); i = min(i, len(a) - 2); (t0, d0), (t1, d1) = a[i], a[i + 1]; return d0 + (d1 - d0) * ss((t - t0) / (t1 - t0))


def signs(art, tmp):
    A = tmp + "/archivo.ttf"
    if not os.path.exists(A):
        from fontTools.ttLib import TTFont
        f = TTFont(ROOT + "/brand/fonts/Archivo-latin.woff2"); f.flavor = None; f.save(A)
    def F(sz, wd=78, wt=900): f = ImageFont.truetype(A, sz); f.set_variation_by_axes([wd if "idth" in str(a["name"]) else wt for a in f.get_variation_axes()]); return f
    def line(d, s, x, y, w, sz, col, an="mm"):
        f = F(sz)
        while f.getlength(s) > w: sz -= 2; f = F(sz)
        d.text((x, y), s, font=f, fill=col, anchor=an)
    P = lambda i: f"{art}/P-{i}.jpg"; W, H, h = 1500, 1400, 930; out = []
    def panel(n, pics, top, low):
        im = Image.new("RGB", (W, H), (6, 6, 14)); w = W // len(pics)
        for k, (p, z, cy) in enumerate(pics): a = Image.open(p).convert("RGB"); cw = a.width * z; ch = cw * h / w; y = min(max(0, cy * a.height - ch / 2), a.height - ch); im.paste(a.crop((int(a.width / 2 - cw / 2), int(y), int(a.width / 2 + cw / 2), int(y + ch))).resize((w - (8 if len(pics) > 1 else 0), h), Image.LANCZOS), (k * (w + 4), 0))
        d = ImageDraw.Draw(im); line(d, top, W / 2, h + 150, W - 90, 270, (246, 234, 211)); line(d, low, W / 2, h + 362, W - 90, 190, (255, 122, 30)); q = f"{tmp}/s{n}.png"; im.save(q); out.append(q)
    panel(0, [(f"{art}/ep07-p_mptqpbkf_p7qv5.jpg", 1, .52)], "HASSAN", "1ST PLACE")
    panel(1, [(f"{art}/ep01-p_mqf8rb1i_seau4.jpg", 1, .30)], "AAMIR", f"{GAP['AAMIR']} BEHIND")
    panel(2, [(f"{art}/ep02-p_mvpa1bm9_klp6c.jpg", 1, .30)], "QUSAI", f"{GAP['QUSAI']} BEHIND")
    panel(3, [(f"{art}/ep05-p_mptqpbkf_q9xn7.jpg", .62, .27), (P("p_mptqpbkf_ixqzu"), .72, .30)], "ALMUNTASER + HAMED", f"{GAP['ALMUNTASER']} + {GAP['HAMED']} BEHIND")
    im = Image.open(out[3]); d = ImageDraw.Draw(im); d.rounded_rectangle((330, h - 150, W - 330, h - 10), 26, fill=(255, 122, 30)); line(d, "TOGETHER TONIGHT", W / 2, h - 80, W - 740, 120, (12, 10, 14)); im.save(out[3])
    im = Image.new("RGB", (W, H), (0, 62, 48)); d = ImageDraw.Draw(im); d.rounded_rectangle((34, 34, W - 34, H - 34), 70, outline=(240, 240, 232), width=16)
    line(d, "NO WAY", W / 2, 300, W - 220, 460, (246, 246, 240)); line(d, "BACK", W / 2, 680, W - 220, 460, (246, 246, 240)); d.rounded_rectangle((110, 930, W - 110, 1290), 40, fill=(255, 150, 20)); line(d, "DOUBLE POINTS", W / 2, 1030, W - 300, 190, (12, 12, 12)); line(d, "TONIGHT 5:30 PM", W / 2, 1200, W - 300, 160, (12, 12, 12)); q = f"{tmp}/s4.png"; im.save(q); out.append(q)
    im = Image.new("RGBA", (1600, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); line(d, "POINTS IN MIRROR ARE", 800, 66, 1500, 118, (255, 255, 255, 255)); line(d, "CLOSER THAN THEY APPEAR", 800, 190, 1500, 118, (255, 255, 255, 255)); im.save(tmp + "/etch.png"); return out


if __name__ == "__main__":
    import bpy
    from mathutils import Vector, Matrix
    W = int(os.environ.get("W", 648)); SPP = int(os.environ.get("SPP", 12)); OUT = os.environ["OUT"]; TMP = OUT.rstrip("/") + "-tex"; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    SG = signs(os.environ["ART"], TMP); D, M, O = bpy.data, bpy.ops.mesh, bpy.ops.object; random.seed(8)
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    def mat(n, col=(.5, .5, .5), ro=.5, me=0, em=0, ec=None, img=None, coat=0, bump=0):
        m = D.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes["Principled BSDF"]; I = b.inputs; I["Base Color"].default_value = (*col, 1); I["Roughness"].default_value = ro; I["Metallic"].default_value = me; I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .04
        if em: I["Emission Strength"].default_value = em; I["Emission Color"].default_value = (*(ec or col), 1)
        if img: t = T.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(img); T.links.new(t.outputs[0], I["Emission Color"]); I["Base Color"].default_value = (0, 0, 0, 1)
        if bump: x = T.nodes.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = 60; u = T.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; T.links.new(x.outputs[0], u.inputs["Height"]); T.links.new(u.outputs[0], I["Normal"])
        return m
    def add(o, m, par=None, smooth=False, bev=0, sub=0):
        o.data.materials.append(m)
        if bev: x = o.modifiers.new("b", "BEVEL"); x.width = bev; x.segments = 6
        if sub: x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = sub
        if smooth or bev or sub: [setattr(p, "use_smooth", True) for p in o.data.polygons]
        if par: o.parent = par
        return o
    def box(l, s, m, par=None, bev=0, rot=(0, 0, 0)): M.primitive_cube_add(size=1, location=l, rotation=rot); o = bpy.context.object; o.scale = s; O.transform_apply(location=False, rotation=False, scale=True); return add(o, m, par, bev=bev)
    def cyl(a, b, r, m, par=None, v=10): a, b = Vector(a), Vector(b); M.primitive_cylinder_add(radius=r, depth=(b - a).length, vertices=v, location=(a + b) / 2, rotation=(b - a).to_track_quat("Z", "Y").to_euler()); return add(bpy.context.object, m, par, smooth=True)
    from mathutils import Euler
    BAT = {}                                                    # the road is thousands of small parts: one mesh a material
    def put(m, vs, fs): v, f = BAT.setdefault(m.name, ([], [])); n = len(v); v += vs; f += [tuple(i + n for i in q) for q in fs]
    box0, cyl0 = box, cyl
    def box(l, s, m, par=None, bev=0, rot=(0, 0, 0)):
        if par is not road: return box0(l, s, m, par, bev, rot)
        E = Euler(rot).to_matrix(); put(m, [tuple(Vector(l) + E @ Vector((a * s[0] / 2, b * s[1] / 2, c * s[2] / 2))) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    def cyl(a, b, r, m, par=None, v=10):
        if par is not road: return cyl0(a, b, r, m, par, v)
        a, b = Vector(a), Vector(b); E = (b - a).to_track_quat("Z", "Y").to_matrix(); c = [E @ Vector((r * math.cos(k * math.tau / v), r * math.sin(k * math.tau / v), 0)) for k in range(v)]; put(m, [tuple(a + q) for q in c] + [tuple(b + q) for q in c], [(k, (k + 1) % v, v + (k + 1) % v, v + k) for k in range(v)])
    def empty(): e = D.objects.new("e", None); S.collection.objects.link(e); return e
    road = empty(); L0, L1 = -130, dist(DUR) + 190
    # sky: the dusk of the paintings, warm ahead and deep violet behind
    w = D.worlds.new("w"); S.world = w; w.use_nodes = True; T = w.node_tree; g = T.nodes.new("ShaderNodeTexCoord"); x = T.nodes.new("ShaderNodeSeparateXYZ"); T.links.new(g.outputs["Generated"], x.inputs[0])
    def ramp(st): r = T.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; [e.new(.5) for _ in range(len(st) - 2)]; [(setattr(q, "position", p), setattr(q, "color", (*c, 1))) for q, (p, c) in zip(e, st)]; T.links.new(x.outputs["Z"], r.inputs[0]); return r
    ah = ramp([(0, (.9, .20, .03)), (.05, (.80, .12, .06)), (.17, (.34, .035, .13)), (.42, (.07, .012, .10)), (1, (.012, .005, .035))]); be = ramp([(0, (.10, .018, .07)), (.08, (.05, .010, .06)), (.3, (.014, .005, .04)), (.6, (.007, .003, .022)), (1, (.006, .003, .02))])
    mx = T.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mr = T.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.35; mr.inputs[2].default_value = .55; T.links.new(x.outputs["Y"], mr.inputs[0]); T.links.new(mr.outputs[0], mx.inputs[0]); T.links.new(be.outputs[0], mx.inputs[6]); T.links.new(ah.outputs[0], mx.inputs[7]); T.links.new(mx.outputs[2], T.nodes["Background"].inputs[0]); T.nodes["Background"].inputs[1].default_value = 1.15
    dk = mat("dark", (.012, .010, .018), .8); steel = mat("steel", (.10, .10, .12), .45, .8); tar = mat("tar", (.022, .020, .026), .32, bump=.12); wh = mat("line", (.75, .73, .68), .5, em=.10); sand = mat("sand", (.05, .028, .024), .9)
    box((0, (L0 + L1) / 2, -.05), (14.6, L1 - L0, .1), tar, road); box((0, (L0 + L1) / 2, -.12), (400, L1 - L0 + 300, .1), sand, road)
    for q in (-7, 7): box((q, (L0 + L1) / 2, .005), (.16, L1 - L0, .012), wh, road)
    for y in range(L0, int(L1), 9): [box((q, y, .005), (.15, 3.4, .012), wh, road) for q in (-2.0, 2.0)]
    lamp = mat("lamp", (0, 0, 0), em=130, ec=(1, .50, .17)); cat = mat("cat", (0, 0, 0), em=5, ec=(1, .35, .05))
    for y in range(L0, int(L1), 27):
        for q in (-1, 1): z = q * 8.6; yy = y + (13 if q > 0 else 0); cyl((z, yy, 0), (z, yy, 8.6), .09, steel, road); cyl((z, yy, 8.6), (z - q * 2.4, yy, 9.1), .06, steel, road); box((z - q * 2.5, yy, 9.05), (.75, .26, .07), lamp, road)
    for q in (-1, 1):
        box((q * 7.9, (L0 + L1) / 2, .68), (.06, L1 - L0, .3), steel, road, bev=.02)
        for y in range(L0, int(L1), 6): box((q * 7.95, y, .35), (.1, .14, .7), steel, road)
    leaf = mat("leaf", (.010, .016, .012), .7)
    def palm(px, py, h): cyl((px, py, 0), (px + h * .06, py, h), .17, dk, road, 7); [(lambda a: [box((px + h * .06 + math.cos(a) * r * 1.0, py + math.sin(a) * r, h + .55 - (r - .7) ** 2 * .22), (1.0, .42 - .10 * r, .03), leaf, road, rot=(0, .35 * (r - .5), a)) for r in (.45, 1.25, 2.05, 2.75)])(k * math.tau / 11 + random.random() * .3) for k in range(11)]
    for y in range(L0 + 10, int(L1), 21): palm(-11.5 - random.random() * 4, y + random.random() * 9, 6.5 + random.random() * 2.5); palm(11.5 + random.random() * 4, y + 8 + random.random() * 9, 6.5 + random.random() * 2.5)
    # the hills, ahead and behind: they do not get nearer
    hill = mat("hill", (.03, .012, .035), 1)
    for sg, far, hh in ((1, 620, 95), (1, 900, 150), (-1, 700, 95)):
        n = 160; xs = np.linspace(-900, 900, n); rr = np.random.default_rng(int(far)); hts = np.abs(sum(np.sin(xs / f + rr.random() * 9) * a for f, a in ((170, .5), (71, .27), (29, .13), (11, .06)))) * hh + 12; me = D.meshes.new("h"); me.from_pydata([(a, sg * far, -5) for a in xs] + [(a, sg * far, b) for a, b in zip(xs, hts)], [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); o = D.objects.new("h", me); S.collection.objects.link(o); me.materials.append(hill)
    # signs over the road
    for k, t in enumerate(PASS):
        y = dist(t); w_, h_ = 7.5, 7.0; zb = 4.15; pm = mat(f"sign{k}", em=1.12 if k < 4 else .82, ec=(1, 1, 1), img=SG[k], ro=.25)
        me = D.meshes.new("p"); me.from_pydata([(-w_ / 2, y - .22, zb), (w_ / 2, y - .22, zb), (w_ / 2, y - .22, zb + h_), (-w_ / 2, y - .22, zb + h_)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o = D.objects.new("p", me); S.collection.objects.link(o); add(o, pm, road)
        box((0, y, zb + h_ / 2), (w_ + .3, .36, h_ + .3), steel, road, bev=.05)
        for z in (zb + 1.1, zb + 2.3): cyl((-8.3, y + .35, z), (8.3, y + .35, z), .11, steel, road)
        for i in range(-7, 8): cyl((i * 1.15 - .57, y + .35, zb + 1.1), (i * 1.15 + .57, y + .35, zb + 2.3), .05, steel, road)
        for q in (-8.3, 8.3): cyl((q, y + .35, 0), (q, y + .35, zb + 2.5), .22, steel, road, 16)
    for k, (v, f) in BAT.items(): me = D.meshes.new(k); me.from_pydata(v, [], f); me.materials.append(D.materials[k]); o = D.objects.new(k, me); S.collection.objects.link(o); o.parent = road
    # his car: only the flank and the mirror
    red = mat("red", (.42, .008, .014), .22, .35, coat=1); blk = mat("trim", (.01, .01, .011), .28, coat=.5)
    box((.03, -.45, .52), (1.72, 5.6, .84), red, bev=.16); box((-.76, -.6, .955), (.05, 2.6, .03), blk, bev=.012)
    cam = D.cameras.new("c"); C = D.objects.new("c", cam); S.collection.objects.link(C); S.camera = C; cam.sensor_fit = "HORIZONTAL"; cam.angle = math.radians(45); cam.clip_start = .02; cam.clip_end = 3000; assert GAP["AAMIR"] < GAP["QUSAI"] < GAP["ALMUNTASER"] < GAP["HAMED"]
    c0 = Vector((-1.17, -.02, 1.30)); mc = Vector((-1.165, .50, 1.105)); nrm = ((c0 - mc).normalized() + Vector((-.075, -1, .012)).normalized()).normalized(); R = nrm.to_track_quat("Z", "Y").to_matrix(); hold = empty(); hold.matrix_world = Matrix.Translation(mc) @ R.to_4x4()
    MW, MH = .262, .172
    def rr_(w, h, r, z, m, fill=True): pts = [(cx + r * math.cos(a), cy + r * math.sin(a), z) for cx, cy, s in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 1), (-w / 2 + r, -h / 2 + r, 2), (w / 2 - r, -h / 2 + r, 3)) for a in np.linspace(s * math.pi / 2, (s + 1) * math.pi / 2, 14)]; me = D.meshes.new("g"); me.from_pydata(pts, [], [tuple(range(len(pts)))]); o = D.objects.new("g", me); S.collection.objects.link(o); me.materials.append(m); o.parent = hold; return o
    rr_(MW, MH, .045, .002, mat("glass", (.93, .93, .95), .012, 1))
    sh = rr_(MW + .034, MH + .034, .058, 0, blk); x = sh.modifiers.new("s", "SOLIDIFY"); x.thickness = .02; x.offset = -1; x = sh.modifiers.new("b", "BEVEL"); x.width = .008; x.segments = 4
    bz = rr_(MW + .012, MH + .012, .05, .0012, mat("bezel", (.02, .02, .022), .35))
    M.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1); o = bpy.context.object; o.scale = (MW / 2 + .035, MH / 2 + .032, .085); o.location = (0, 0, -.022); add(o, red, hold, smooth=True)
    for vtx in o.data.vertices: vtx.co.z = min(vtx.co.z, .12)
    cyl((-1.05, .57, 1.03), (-.80, .52, .97), .032, blk, None, 20)
    em = mat("etch", (0, 0, 0), em=.62, ec=(.93, .90, .84)); t_ = em.node_tree; ti = t_.nodes.new("ShaderNodeTexImage"); ti.image = D.images.load(TMP + "/etch.png"); t_.links.new(ti.outputs["Alpha"], t_.nodes["Principled BSDF"].inputs["Alpha"])
    ew = .205; eh = ew * 260 / 1600; me = D.meshes.new("e"); me.from_pydata([(-ew / 2, .040, .0035), (ew / 2, .040, .0035), (ew / 2, .040 + eh, .0035), (-ew / 2, .040 + eh, .0035)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o = D.objects.new("e", me); S.collection.objects.link(o); add(o, em, hold)
    # the cars behind
    body = mat("body", (.012, .012, .016), .2, .3, coat=1); gl = mat("wind", (.02, .02, .03), .05, coat=1); hl = [mat(f"hl{k}", (0, 0, 0), em=e, ec=c) for k, (e, c) in enumerate(((60, (1, .86, .62)), (60, (.80, .90, 1)), (60, (1, .74, .40))))]; cs = []
    for k in range(3):
        e = empty(); e.rotation_euler = (0, 0, 0); cs.append(e); f = 2.0         # the nose is at +y
        box((0, 0, .60), (1.86, 4.2, .62), body, e, bev=.18); box((0, -.5, 1.12), (1.56, 2.0, .60), gl, e, bev=.22); box((0, 2.09, .50), (1.2, .06, .24), blk, e, bev=.03)
        for q in (-1, 1):
            if k == 0: M.primitive_cylinder_add(radius=.13, depth=.06, vertices=24, location=(q * .68, 2.10, .68), rotation=(math.pi / 2, 0, 0)); add(bpy.context.object, hl[k], e)
            elif k == 1: box((q * .66, 2.10, .70), (.42, .06, .09), hl[k], e, bev=.02)
            else: [(M.primitive_cylinder_add(radius=.09, depth=.06, vertices=20, location=(q * z, 2.10, .69), rotation=(math.pi / 2, 0, 0)), add(bpy.context.object, hl[k], e)) for z in (.52, .77)]
            l = D.lights.new("s", "SPOT"); l.energy = 900; l.spot_size = math.radians(48); l.spot_blend = .8; l.shadow_soft_size = .1; l.color = ((1, .86, .62), (.8, .9, 1), (1, .74, .4))[k]; o = D.objects.new("s", l); S.collection.objects.link(o); o.parent = e; o.location = (q * .68, 2.25, .69); o.rotation_euler = (math.radians(84), 0, 0)
    # the clock
    def key(o, p, f): setattr(o, p, getattr(o, p)); o.keyframe_insert(p, frame=f)
    nz = lambda t, a: math.sin(t * 2.1 + a) * .5 + math.sin(t * 5.3 + a * 2.7) * .3 + math.sin(t * 11.7 + a * 5) * .2
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for f in range(-1, N + 2):
        t = f / FPS; road.location = (0, -dist(t), 0); road.keyframe_insert("location", frame=f)
        for k, e in enumerate(cs): e.location = (CARS[k][0] + .12 * nz(t * .5, k * 3), -back(k, t) - 2.1, 0); e.rotation_euler = (0, 0, .012 * nz(t * .7, k)); e.keyframe_insert("location", frame=f)
        p = ss((t - PASS[3] - .1) / 1.6) * (1 - ss((t - PASS[4] + 3.1) / 1.5)); z = p      # down to the mirror and back up for the last sign
        C.location = c0 + (mc - c0) * (.17 * z) + Vector((.004 * nz(t, 1), 0, .005 * nz(t, 4))); C.rotation_euler = (math.radians(90 - 9.5 * z + .16 * nz(t, 7)), math.radians(.22 * nz(t * .6, 2)), math.radians(.14 * nz(t, 9))); C.keyframe_insert("location", frame=f); C.keyframe_insert("rotation_euler", frame=f)
    R_ = S.render; R_.engine = "CYCLES"; R_.resolution_x = W; R_.resolution_y = W * 16 // 9; R_.fps = FPS; R_.use_motion_blur = True; R_.motion_blur_shutter = .5; R_.use_persistent_data = True; Cy = S.cycles; Cy.device = "CPU"; Cy.samples = SPP; Cy.use_adaptive_sampling = False; Cy.use_denoising = True; Cy.max_bounces = 6; Cy.glossy_bounces = 4; Cy.diffuse_bounces = 1; Cy.sample_clamp_indirect = 4; Cy.sample_clamp_direct = 0; Cy.caustics_reflective = False; Cy.use_light_tree = True
    S.view_settings.view_transform = "Khronos PBR Neutral"; R_.image_settings.file_format = "PNG"; R_.image_settings.color_mode = "RGB"
    a, b = int(sys.argv[1]), int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    for f in (json.loads(os.environ["FR"]) if "FR" in os.environ else range(a, b, st)):
        p = f"{OUT}/{f:04d}.png"
        if os.path.exists(p): continue
        S.frame_set(f); R_.filepath = p; bpy.ops.render.render(write_still=True)
