# -*- coding: utf-8 -*-
"""HEADLINERS, HOW IT WORKS (for Sat 2 Jan 2027): one album is made by hand on a walnut table, and its making is the rules.
Two cut-outs = bring a partner; a 45 = every pair's single; the record and the sticker = win the night; two paper vouchers; the sleeve turns over: the logo.
  W=648 SPP=22 OUT=<dir> python3.13 ops/headliners-how3d.py <first> <last> [step]     24 fps, finished frames are skipped. Words, grade, music: headliners-how-finish.py"""
import math, os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24; B = 60 / 130.
CUT = (1 * B, 2 * B); NAMES = 3 * B; SINGLE = 6 * B; ALBUM = 10 * B; STICK = 12 * B; VOU = (15 * B, 16 * B); CLEAR = 18.5 * B; FLIP = 19.5 * B; LAND = 22 * B; POOL = 23 * B; GONE = 30 * B; DUR = 38 * B; N0 = round(30 * B * FPS); N = round(DUR * FPS)      # POOL: the prize card lands; GONE: it is pulled away for the dates
cl = lambda v: max(0., min(1., v)); bk = lambda t, a, b: cl((t - a) / (b - a)); ss = lambda v: v * v * (3 - 2 * v); out = lambda v: 1 - (1 - v) ** 3; inn = lambda v: v ** 3
SEASON = json.load(open(ROOT + "/headliners-season.json")); MK = json.load(open(ROOT + "/brand/headliners/mark.json"))
S0 = 5.7                                                                  # the sleeve, in units; the picture is about 8.6 wide

if __name__ == "__main__":
    import bpy
    from mathutils import Vector
    W = int(os.environ.get("W", 648)); SPP = int(os.environ.get("SPP", 22)); OUT = os.environ["OUT"]; TMP = OUT.rstrip("/") + "-tex"; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    D, M = bpy.data, bpy.ops.mesh; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; link = lambda o: (bpy.context.collection.objects.link(o), o)[1]
    from fontTools.ttLib import TTFont
    ANT, HAND = TMP + "/anton.ttf", ROOT + "/brand/themes-vol11/headliners/film-fonts/PermanentMarker.ttf"
    f = TTFont(f"{ROOT}/brand/headliners/fonts/Anton-latin.woff2"); f.flavor = None; f.save(ANT); A = lambda px: ImageFont.truetype(ANT, px)
    rn = np.random.default_rng(5); OR = (255, 74, 20); INK = (13, 12, 13); CRM = (240, 229, 206)

    # ---- the printed things, as pictures
    def aged(im, wear=1., ring=0.):
        """ink on card: a little fibre, soft worn edges, and the ring a record leaves on its sleeve"""
        x = np.asarray(im.convert("RGB"), np.float32); h, w = x.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / w
        fib = np.asarray(Image.fromarray((rn.random((h // 3, w // 3)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)).resize((w, h)), np.float32) / 255 - .5; bl = np.asarray(Image.fromarray((rn.random((14, 14)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 - .5
        lf = np.asarray(Image.fromarray((rn.random((9, 9)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255; cd = np.hypot(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / w; r = np.hypot(xx - w / 2, yy - h / 2) / w
        k = wear * np.clip((.0011 + .0022 * np.clip(lf * 2.6 - 1.2, 0, 1) + .010 * np.exp(-(cd / .016) ** 2) - e + .0012 * fib) / .0012, 0, 1) * .75      # a clean edge: a hairline of bare card, a little more at the corners (owner: "is the sticker supposed to have rugged edges?")
        k = (k + ring * .16 * np.exp(-((r - .462) / .007) ** 2) * np.clip(lf * 2 - .4, 0, 1)).clip(0, .8)[..., None]
        return Image.fromarray((x * (1 + .10 * fib + .06 * bl)[..., None] * (1 - k) + np.array(CRM, np.float32) * k).clip(0, 255).astype(np.uint8))
    def save(im, n): im.save(f"{TMP}/{n}.png"); return f"{TMP}/{n}.png"
    sys.path.insert(0, ROOT + "/ops"); import svgpathtools_lite as SP
    def logo(w, seam):
        """the logo, from its outlines"""
        k = 4 * w / MK["w"]; W_, H_ = round(MK["w"] * k), round(MK["club"]["h"] * k); m = np.zeros((H_, W_), np.uint8); import cv2
        for d in [l["d"] for l in MK["letters"]] + [MK["club"]["d"]]: cv2.fillPoly(m, [np.round(np.array(p) * k).astype(np.int32) for p in SP.polys(d)], 255) if d is not MK["club"]["d"] else [cv2.fillPoly(m, [np.round(np.array(q) * k).astype(np.int32) for q in g], 255) for g in groups(SP.polys(d))]
        im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); im.paste(Image.new("RGBA", im.size, (*INK, 255)), (0, 0), Image.fromarray(m)); d = ImageDraw.Draw(im); b = MK["ball"]; x, y, r = b["x"] * k, b["y"] * k, b["r"] * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(205, 243, 42, 255))
        a = math.radians(-28)
        for s in (-1, 1):
            q = [((1 - t) ** 3 * s * .62 + 3 * (1 - t) ** 2 * t * s * .1 + 3 * (1 - t) * t * t * s * .1 + t ** 3 * s * .62, -.7 + 1.4 * t if False else (1 - t) ** 3 * -.7 + 3 * (1 - t) ** 2 * t * -.3 + 3 * (1 - t) * t * t * .3 + t ** 3 * .7) for t in np.linspace(0, 1, 40)]; d.line([(x + r * (u * math.cos(a) - v * math.sin(a)), y + r * (u * math.sin(a) + v * math.cos(a))) for u, v in q], fill=(*seam, 255), width=max(2, int(r * .15)))
        return im.resize((w, round(H_ / 4)), Image.LANCZOS)
    def groups(ps):
        """outlines with their holes: a hole starts inside the outline before it"""
        import cv2; g = []
        for p in ps:
            q = np.array(p, np.float32)
            if g and cv2.pointPolygonTest(np.array(g[-1][0], np.float32).reshape(-1, 1, 2), tuple(map(float, q[0])), False) > 0: g[-1].append(p)
            else: g.append([p])
        return g
    front = aged(Image.new("RGB", (1400, 1400), OR), 1, .55); save(front, "front")
    bk_ = Image.new("RGB", (1400, 1400), OR); lg = logo(1120, OR); bk_.paste(lg, (140, (1400 - lg.height) // 2 - 10), lg); save(aged(bk_, 1, .4), "back")
    def cut(pid, n):
        """a player's outline cut from black card (the outline only: nobody is shown)"""
        a = np.asarray(Image.open(f"{ROOT}/brand/headliners/prints/{pid}.webp").convert("RGBA"))[..., 3]; import cv2; m = cv2.morphologyEx((a > 60).astype(np.uint8) * 255, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea); m[:] = 0; cv2.drawContours(m, [c], -1, 255, -1); m = cv2.GaussianBlur(m, (0, 0), 5); c = max(cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); c = cv2.approxPolyDP(c, 1.2, True)[:, 0].astype(float); x0, y0, x1, y1 = c[:, 0].min(), c[:, 1].min(), c[:, 0].max(), c[:, 1].max(); return [((x - (x0 + x1) / 2) / (y1 - y0), (y1 - y) / (y1 - y0)) for x, y in c]
    def tape(n, s, w, h, px, bg=CRM, fg=INK, font=HAND):
        im = Image.new("RGB", (w, h), bg); ImageDraw.Draw(im).text((w / 2, h / 2), s, font=ImageFont.truetype(font, px), fill=fg, anchor="mm"); x = np.asarray(im, np.float32) * (1 + rn.normal(0, .03, (h, w, 1))) * (1 - .05 * (np.arange(w) % 7 < 2))[None, :, None]; return save(Image.fromarray(x.clip(0, 255).astype(np.uint8)), n)
    tape("names", "YOUR NAMES", 1000, 230, 128)
    lab = Image.new("RGB", (900, 900), OR); d = ImageDraw.Draw(lab); d.text((450, 235), "YOUR", font=A(150), fill=INK, anchor="mm"); d.text((450, 690), "SINGLE", font=A(150), fill=INK, anchor="mm"); d.line((60, 450, 330, 450), fill=INK, width=7); d.line((570, 450, 840, 450), fill=INK, width=7); save(aged(lab, 0), "lab45")
    lab = Image.new("RGB", (900, 900), CRM); d = ImageDraw.Draw(lab); d.text((450, 220), "THE ALBUM", font=A(122), fill=INK, anchor="mm"); d.text((450, 690), "CHAMPIONS", font=A(122), fill=(200, 45, 8), anchor="mm"); save(aged(lab, 0), "lablp")
    st = Image.new("RGB", (800, 800), (205, 243, 42)); d = ImageDraw.Draw(st); d.ellipse((40, 40, 760, 760), outline=INK, width=9); d.text((400, 330), "NIGHT", font=A(170), fill=INK, anchor="mm"); d.text((400, 515), "CHAMPIONS", font=A(132), fill=INK, anchor="mm"); save(aged(st, 0), "sticker")
    v = Image.new("RGB", (1100, 520), CRM); d = ImageDraw.Draw(v); d.rectangle((26, 26, 1074, 494), outline=INK, width=6); d.text((300, 262), str(SEASON["voucher"]), font=A(400), fill=(214, 52, 10), anchor="mm"); d.text((500, 175), "OMR", font=A(150), fill=INK, anchor="lm"); d.text((500, 345), "VOUCHER", font=A(138), fill=INK, anchor="lm"); save(aged(v, .7), "voucher")
    pool = SEASON["voucher"] * 2 * SEASON["sessions"] + sum(SEASON["seasonPrizes"]); v = Image.new("RGB", (1500, 560), (205, 243, 42)); d = ImageDraw.Draw(v); d.rectangle((28, 28, 1472, 532), outline=INK, width=7); d.text((70, 285), str(pool), font=A(430), fill=INK, anchor="lm"); x = 70 + A(430).getlength(str(pool)) + 50; d.text((x, 185), "OMR", font=A(165), fill=INK, anchor="lm"); d.text((x, 378), "PRIZE POOL", font=A(165), fill=INK, anchor="lm"); assert x + A(165).getlength("PRIZE POOL") < 1440; save(aged(v, .7), "pool")

    # ---- materials
    def mat(n, col=(.5, .5, .5), rough=.5, pic=None, bump=0., **k):
        m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
        for a, q in k.items(): p.inputs[a.replace("_", " ")].default_value = q
        if pic: i = nt.nodes.new("ShaderNodeTexImage"); i.image = D.images.load(pic); i.interpolation = "Cubic"; nt.links.new(i.outputs[0], p.inputs["Base Color"])
        if bump: tc = nt.nodes.new("ShaderNodeTexCoord"); z = nt.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 60; b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .01; nt.links.new(tc.outputs["Object"], z.inputs[0]); nt.links.new(z.outputs[0], b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])
        return m
    P = lambda n: f"{TMP}/{n}.png"
    vin = mat("vinyl", (.006, .006, .007), .24, Coat_Weight=.4, Coat_Roughness=.12); nt = vin.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.rings_direction = "Z"; wv.inputs["Scale"].default_value = 5; b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .22; b.inputs["Distance"].default_value = .012; nt.links.new(tc.outputs["Object"], wv.inputs[0]); nt.links.new(wv.outputs[1], b.inputs["Height"]); nt.links.new(b.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
    PH = os.environ["PH"]                                                    # Poly Haven (CC0): wood_table_worn 2k and the room "artist_workshop"
    wood = mat("wood", rough=.5, pic=f"{PH}/wood_diff.jpg"); nt = wood.node_tree; pp = nt.nodes["Principled BSDF"]; q = nt.nodes.new("ShaderNodeTexImage"); q.image = D.images.load(f"{PH}/wood_rough.jpg"); q.image.colorspace_settings.name = "Non-Color"; nt.links.new(q.outputs[0], pp.inputs["Roughness"]); q = nt.nodes.new("ShaderNodeTexImage"); q.image = D.images.load(f"{PH}/wood_nor_gl.jpg"); q.image.colorspace_settings.name = "Non-Color"; nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = .7; nt.links.new(q.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], pp.inputs["Normal"])
    edge = mat("edge", (.55, .42, .28), .8); black = mat("card", (.010, .009, .010), .62, None, .35)

    # ---- the objects
    def empty(n): return link(D.objects.new(n, None))
    def slab(n, w, h, th, top, side, bot=None, crn=0, par=None, loc=(0, 0, 0), rot=0, warp=0.):
        """a piece of card with its picture on top (and on the back)"""
        G = 14; vz = lambda x, y: warp * ((2 * x / w) ** 2 * .5 + (2 * y / h) ** 2 * .35 + .35 * (x / w) * (y / h) * 4) if warp else 0; v = []
        for z in (0, th): v += [((i / G - .5) * w, (j / G - .5) * h, z + vz((i / G - .5) * w, (j / G - .5) * h)) for j in range(G + 1) for i in range(G + 1)]
        q = (G + 1) ** 2; I = lambda i, j: j * (G + 1) + i; top_ = [(I(i, j) + q, I(i + 1, j) + q, I(i + 1, j + 1) + q, I(i, j + 1) + q) for j in range(G) for i in range(G)]; bot_ = [(I(i, j + 1), I(i + 1, j + 1), I(i + 1, j), I(i, j)) for j in range(G) for i in range(G)]
        rim = [I(i, 0) for i in range(G)] + [I(G, j) for j in range(G)] + [I(G - i, G) for i in range(G)] + [I(0, G - j) for j in range(G)]; sd = [(a, b_, b_ + q, a + q) for a, b_ in zip(rim, rim[1:] + rim[:1])]; me = D.meshes.new(n); me.from_pydata(v, [], top_ + bot_ + sd); u = me.uv_layers.new(name="UV").data
        for k, p_ in enumerate(me.polygons):
            p_.material_index = 0 if k < len(top_) else 1 if k < len(top_) * 2 else 2; p_.use_smooth = k < len(top_) * 2
            for li in p_.loop_indices: a = me.loops[li].vertex_index % q; x, y = (a % (G + 1)) / G, (a // (G + 1)) / G; u[li].uv = (x if p_.material_index != 1 else 1 - x, y)
        for m in (top, bot or side, side): me.materials.append(m)
        me.update(); o = link(D.objects.new(n, me)); o.location = loc; o.rotation_euler = (0, 0, rot); o.parent = par; return o
    def shape(n, pts, sc, th, m, par=None, loc=(0, 0, 0), rot=0):
        cu = D.curves.new(n, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = th / 2; s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for q, (x, y) in zip(s.points, pts): q.co = (x * sc, y * sc, 0, 1)
        cu.materials.append(m); o = link(D.objects.new(n, cu)); o.location = loc; o.rotation_euler = (0, 0, rot); o.parent = par; return o
    def disc(n, r, th, m, par, z=0, hole=0, uv=False, seg=160):
        v, fc, uvs = [], [], []
        prof = [(hole or .0001, z + th), (r - .02, z + th), (r, z + th - .015), (r, z), (hole or .0001, z)]
        for q, zz in prof: v += [(q * math.cos(2 * math.pi * i / seg), q * math.sin(2 * math.pi * i / seg), zz) for i in range(seg)]
        fc = [(k * seg + i, (k + 1) * seg + i, (k + 1) * seg + (i + 1) % seg, k * seg + (i + 1) % seg) for k in range(4) for i in range(seg)]; me = D.meshes.new(n); me.from_pydata(v, [], fc); u = me.uv_layers.new(name="UV").data
        for p_ in me.polygons:
            for li in p_.loop_indices: x, y, _ = v[me.loops[li].vertex_index]; u[li].uv = (.5 + x / r / 2, .5 + y / r / 2)
        me.materials.append(m); me.update(); o = link(D.objects.new(n, me)); o.parent = par; return o
    slab("table", 16.6, 16.6, .1, wood, wood, loc=(.8, -1.2, -.1), rot=math.pi / 2); slab("table2", 60, 60, .1, wood, wood, loc=(0, 0, -.13))
    SY = 1.35; SL = empty("sleeve"); TH = .07
    slab("sl", S0, S0, TH, mat("front", rough=.58, pic=P("front"), bump=.12), edge, mat("back", rough=.58, pic=P("back"), bump=.12), par=SL, warp=.05)
    IDS = os.environ.get("IDS", "p_mptqpbkf_p7qv5,p_mvpa1bm9_klp6c").split(","); C = [empty("c0"), empty("c1")]; CP = [(-1.12, -S0 / 2 + .02), (1.12, -S0 / 2 + .02)]
    for i, pid in enumerate(IDS): shape("cut", [(max((-1.70, -3.92)[i] / (4.05, 3.75)[i], min((3.92, 1.70)[i] / (4.05, 3.75)[i], x)), y) for x, y in cut(pid, i)], (4.05, 3.75)[i], .045, black, C[i])
    T = empty("tape"); slab("tp", 3.5, .81, .012, mat("tape", rough=.7, pic=P("names")), edge, par=T); K = empty("stk"); disc("st", .92, .016, mat("sticker", rough=.4, pic=P("sticker"), Coat_Weight=.4), K)
    R = empty("lp"); disc("lpv", 2.70, .035, vin, R); disc("lpl", .95, .006, mat("lablp", rough=.55, pic=P("lablp")), R, .035); disc("lph", .07, .004, mat("hole", (.004, .003, .002), .9), R, .042)
    F = empty("45"); disc("45v", 1.52, .035, vin, F); disc("45l", .80, .006, mat("lab45", rough=.55, pic=P("lab45")), F, .035); disc("45h", .27, .004, mat("hole2", (.06, .025, .010), .6), F, .042)
    V = [empty("v0"), empty("v1")]; [slab("vc", 2.75, 1.30, .014, mat("vou", rough=.75, pic=P("voucher"), bump=.1), edge, par=v_, warp=.10) for v_ in V]

    G_ = empty("pool"); slab("pc", 5.9, 2.2, .018, mat("pool", rough=.7, pic=P("pool"), bump=.1), edge, par=G_, warp=.12)
    # ---- the moves, one key a frame, so the camera blurs what is fast
    def fall(t, at, frm, to, r0, r1, d=.34):
        """thrown on from outside the picture, down on the beat"""
        k = bk(t, at - d, at); q = out(k); z = to[2] + (frm[2] - to[2]) * (1 - inn(k)) + .10 * math.sin(math.pi * bk(t, at, at + .16)) * (t > at); return (frm[0] + (to[0] - frm[0]) * q, frm[1] + (to[1] - frm[1]) * q, z), r0 + (r1 - r0) * q, k > 0
    def away(t, p, r, to, at, spin): k = inn(bk(t, at, at + .42)); return (p[0] + (to[0] - p[0]) * k, p[1] + (to[1] - p[1]) * k, p[2] + 1.2 * k), r + spin * k
    def pose(o, p, r, show=True, rx=0, ry=0): o.location = p; o.rotation_euler = (rx, ry, r); o.scale = (1, 1, 1) if show else (0, 0, 0)
    for n in range(-1, N + 1):
        t = n / FPS; fk = ss(bk(t, FLIP, LAND - .06)); ang = math.pi * fk; h = 3.3 * math.sin(math.pi * fk); sl = (0, SY, TH * fk + .09 * fk + h); thump = .05 * math.sin(math.pi * bk(t, LAND - .06, LAND + .12)); pose(SL, (sl[0], sl[1], sl[2] + thump), .012 * (1 - fk) + -.018 * fk, True, 0, ang)
        rel = lambda x, y, z: (x, y, z)
        on = lambda o, p, r, k: (setattr(o, "parent", SL), pose(o, p, r, k))
        for i in (0, 1): p, r, k = fall(t, CUT[i], ((-7, -3.5, 3.2), (7, -2.5, 3.2))[i], (CP[i][0], CP[i][1], TH + .065 + .046 * i), (-1.1, 1.2)[i], (.02, -.025)[i]); on(C[i], p, r, k)
        p, r, k = fall(t, NAMES, (.3, -7, 3), (-.15, -1.92, TH + .150), .5, .035); on(T, p, r, k); p, r, k = fall(t, STICK, (6.5, 4, 3.4), (1.80, 1.88, TH + .075), 2.2, .20); on(K, p, r, k)
        q = ss(bk(t, ALBUM, STICK - .1)) - ss(bk(t, CLEAR - .1, FLIP - .1)); pose(R, (.0, SY + .05 + 2.55 * q, .014), -.05 + 1.5 * q + .25 * bk(t, STICK, CLEAR)); R.scale = (1, 1, 1) if ALBUM - .2 < t < FLIP + .1 else (0, 0, 0)
        p, r, k = fall(t, SINGLE, (8, -5, 3.6), (2.62, SY - 3.98, .004), 5.5, 0, .5); r += -.55 * max(0, t - SINGLE) * 1.0; p, r = away(t, p, r, (9, -4, 1), CLEAR, -3); pose(F, p, r, k and t < CLEAR + .5)
        for i in (0, 1): p, r, k = fall(t, VOU[i], ((-8, -6, 3), (-7, -7.5, 3))[i], ((-2.42, SY - 3.72, .02), (-1.60, SY - 4.90, .12))[i], (-1.6, 1.4)[i], (.13, -.09)[i]); p, r = away(t, p, r, (-9, -5.5, 1), CLEAR + .06 * i, 2); pose(V[i], p, r, k and t < CLEAR + .6)
        p, r, k = fall(t, POOL, (7.5, -6.5, 3.4), (.03, SY - 4.22, .02), 1.3, .022); p, r = away(t, p, r, (9, -6, 1), GONE - .3, -1.6); pose(G_, p, r, k and t < GONE + .2)
        for o in [SL, R, F, T, K, G_] + C + V: [o.keyframe_insert(c, frame=n) for c in ("location", "rotation_euler", "scale")]
    for o in D.objects:
        if o.animation_data and o.animation_data.action:
            a = o.animation_data.action; fcs = a.fcurves if hasattr(a, "fcurves") else [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
            for fc in fcs:
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path == "scale" else "LINEAR"
    su = D.lights.new("sun", "SUN"); su.energy = 5.2; su.angle = math.radians(1.6); su.color = (1, .93, .82); so = link(D.objects.new("sun", su)); d_ = Vector((.74, -.42, -.80)).normalized(); so.rotation_euler = d_.to_track_quat("-Z", "Y").to_euler()
    fr = mat("frame", (.02, .02, .02), .9); ax = Vector((-.42, -.74, 0)).normalized(); up = d_.cross(ax).normalized(); ctr = Vector((0, .1, 0)) - d_ * 26                # the window it comes through: panes with bars between them, far enough off for soft edges
    def bar(u0, u1, v0, v1): me = D.meshes.new("b"); me.from_pydata([tuple(ctr + ax * a + up * b_) for a, b_ in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], [], [(0, 1, 2, 3)]); me.materials.append(fr); o = link(D.objects.new("b", me)); o.visible_camera = False; o.visible_glossy = False; o.visible_diffuse = False
    for u in (-40, -7.2, -.35, 6.6): bar(u, u + (32.6 if u < -30 else .55 if u < 6 else 40), -40, 40)
    for v in (-40, -6.6, 1.1, 8.6): bar(-40, 40, v, v + (33.2 if v < -30 else .5 if v < 8 else 40))
    w = D.worlds.new("W"); S.world = w; w.use_nodes = True; nt = w.node_tree; e_ = nt.nodes.new("ShaderNodeTexEnvironment"); e_.image = D.images.load(f"{PH}/room.hdr"); nt.links.new(e_.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = float(os.environ.get("ROOM", .9))
    cam = D.cameras.new("C"); co = link(D.objects.new("C", cam)); S.camera = co; cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 24; cam.lens = 58; cam.dof.use_dof = True; cam.dof.aperture_fstop = 5.6
    hh = lambda n, q: .5 * math.sin(n * .047 + q) + .3 * math.sin(n * .113 + q * 2.3) + .2 * math.sin(n * .271 + q * 3.9)
    for n in range(-1, N + 2):
        k = n / N0; e = Vector((-.35 + .5 * k + .10 * hh(n, 1), -5.2 + .5 * k + .10 * hh(n, 2), 21.6 - 1.2 * k + .08 * hh(n, 3))); a = Vector((.045 * hh(n, 4), -.95 + .045 * hh(n, 5), 0)); co.location = e; co.rotation_euler = (a - e).to_track_quat("-Z", "Y").to_euler(); cam.dof.focus_distance = (Vector((0, SY, 0)) - e).length; co.keyframe_insert("location", frame=n); co.keyframe_insert("rotation_euler", frame=n)
    S.render.engine = "CYCLES"; c = S.cycles; c.samples = SPP; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_prefilter = "FAST"; c.max_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.sample_clamp_indirect = 4; S.render.use_persistent_data = True; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.fps = 24
    S.render.resolution_x = W; S.render.resolution_y = W * 16 // 9; S.render.image_settings.file_format = "PNG"; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"; S.view_settings.exposure = float(os.environ.get("EXP", -.42))
    for n in range(int(sys.argv[1]), min(N, int(sys.argv[2])), int(sys.argv[3]) if len(sys.argv) > 3 else 1):
        fn = f"{OUT}/{n:04d}.png"
        if os.path.exists(fn): continue
        S.frame_set(n); S.render.filepath = fn; bpy.ops.render.render(write_still=True); print(n, flush=True)
