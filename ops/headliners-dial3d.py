# -*- coding: utf-8 -*-
"""HEADLINERS, THE DIAL (27 Dec 2026): the announcement film, for Fri 1 Jan. One idea: this is VOLUME 11. A volume knob is turned
past every season since July (the dial numbers ARE the volumes), reaches 10, the end of the dial, and goes one further. The desk behind
it lights up: ten channels are the ten letters of HEADLINERS and the ten nights, each night's sound hidden under tape.
Everything in the picture is a real object filmed in Blender (Cycles, CPU). No genre is named, shown or hinted.
  PH=<wood_*.jpg + room.hdr> python3.13 ops/headliners-dial3d.py <first> <last> [step]      W=720 SPP=24 OUT=<dir>, 24 fps; finished frames are skipped
Words, grade and sound: headliners-dial-finish.py. The clock is shared: T below."""
import json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24; B = 60 / 130.0                                  # a beat of the track
IN = 3 * B                                                # the club's mark switches the machine on (owner: "add the urban logo and make it music themed")
CLICK = [IN + k * B for k in (2, 4, 6, 8, 10)]             # 6, 7, 8, 9, 10
LOOK, PUSH, SLAM = IN + 13 * B, IN + 15.3 * B, IN + 18 * B; STICK = IN + 14 * B               # the camera finds the taped 11; the knob goes; it lands
LAND = SLAM - 1.75 * B                                    # it clicks into 11, and holds a breath
TAPES, END, DUR = IN + 25 * B, IN + 33 * B, IN + 42 * B
SNAP = TAPES + 6.5 * B                                    # the lifted tape is slapped back down
N = round(DUR * FPS)
SEASONS = [(5, "JULY", "HEAT", (1, .42, .06)), (6, "AUGUST", "ATTACK", (.10, .75, 1)), (7, "SEPTEMBER", "SURGE", (.05, .9, .85)), (8, "BLACKOUT", "SERIES", (.62, 1, .02)), (9, "56 NATIONAL", "SERIES", (1, .10, .08)), (10, "MUSCAT", "HEIST", (1, .10, .34)), (11, "", "", (1, .30, .03))]
SEASON = json.load(open(ROOT + "/headliners-season.json")); assert SEASON["volume"] == 11 and len(SEASON["nights"]) == 10
OR = (1, .085, .002)
cl = lambda v: max(0., min(1., v)); ss = lambda v: (lambda u: u * u * (3 - 2 * u))(cl(v)); bk = lambda t, a, b: cl((t - a) / (b - a)); out = lambda v: 1 - (1 - cl(v)) ** 4


def pos(t):
    """where the pointer is on the dial: each click overshoots a hair and settles, as a stepped switch does"""
    p = 5.
    for c in CLICK: u = t - c + .07; p += 0 if u <= 0 else 1 if u > .3 else ss(u / .085) + (.07 * math.sin((u - .085) * 38) * math.exp(-(u - .085) * 14) if u > .085 else 0)
    u = t - CLICK[-1]
    if .9 < u and t < PUSH - .12: p += .10 * math.sin(cl((t - CLICK[-1] - .9) / .5) * math.pi) + .10 * math.sin(cl((t - CLICK[-1] - 1.5) / .5) * math.pi)      # it tries, twice, against the stop
    if t > PUSH - .12: p += -.10 * math.sin(bk(t, PUSH - .12, PUSH) * math.pi) + (bk(t, PUSH, LAND) ** 2.2 + (.05 * math.sin((t - LAND) * 38) * math.exp(-(t - LAND) * 14) if t > LAND else 0))
    return p


def level(t, i, v):
    """how high channel i is lit"""
    if t < SLAM: return 0
    u = t - SLAM - .022 * abs(i - 4.5); b = (t - SLAM) / B % 1
    dance = (.17 - .10 * ss((t - END) / .2)) * (.5 + .5 * math.sin(i * 2.4 + math.floor((t - SLAM) / B) * 1.9)) * (1 - math.exp(-b * 9)) * (.35 + .65 * b)
    return out(u / .35) * (1 - dance)


def lamps(t):
    """the mark as a machine: (the ball's lamp, how many rows of dots each of the 4 columns lights, how high each URBAN letter is lit, PLAYGROUND)"""
    b = t / B; h = math.exp(-(b % 1) * 2.6); beat = math.floor(b)
    if t < IN: g = lambda x: cl((b - x) / .3); return .6 + .4 * h, [max(1, 4 * g(.35 + .1 * c)) * (.45 + .55 * h if b > 1 else 1) for c in range(4)], [.70 + .30 * ss(g(.02 + .10 * i)) for i in range(5)], .55 + .45 * g(.45)
    return .55 + .45 * h, [1 + 3.2 * abs(math.sin(c * 1.9 + beat * 2.3 + 1)) * (.35 + .65 * h) for c in range(4)], [1] * 5, 1


if __name__ == "__main__":
    import bpy
    from mathutils import Vector
    W = int(os.environ.get("W", 720)); SPP = int(os.environ.get("SPP", 24)); OUT = os.environ["OUT"]; TMP = OUT.rstrip("/") + "-tex"; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    D, M, O = bpy.data, bpy.ops.mesh, bpy.ops.object
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    from fontTools.ttLib import TTFont
    ANT, FAM = TMP + "/anton.ttf", TMP + "/fam.ttf"
    for s, d in (("Anton-latin", ANT), ("FamiljenGrotesk-latin", FAM)):
        if not os.path.exists(d): f = TTFont(f"{ROOT}/brand/headliners/fonts/{s}.woff2"); f.flavor = None; f.save(d)
    HAND = os.environ.get("HAND", ROOT + "/brand/themes-vol11/headliners/film-fonts/PermanentMarker.ttf")
    link = lambda o: (bpy.context.collection.objects.link(o), o)[1]

    def mat(n, col=(.5, .5, .5), rough=.4, metal=0., **k):
        m = D.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col[:3], 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
        for a, v in k.items(): p.inputs[a.replace("_", " ")].default_value = v
        return m

    def tex(m, path, colour=True, emit=0., alpha=False):
        nt = m.node_tree; p = nt.nodes["Principled BSDF"]; i = nt.nodes.new("ShaderNodeTexImage"); i.image = D.images.load(path); i.interpolation = "Cubic"; i.extension = "EXTEND"
        if colour: nt.links.new(i.outputs[0], p.inputs["Base Color"])
        if emit: nt.links.new(i.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
        if alpha: nt.links.new(i.outputs[1], p.inputs["Alpha"])
        return i

    def mesh(n, v, f, m=None, smooth=False, uv=None):
        me = D.meshes.new(n); me.from_pydata(v, [], f)
        if uv:
            l = me.uv_layers.new(name="UV").data
            for poly in me.polygons:
                for li in poly.loop_indices: l[li].uv = uv[me.loops[li].vertex_index]
        me.update(); o = link(D.objects.new(n, me)); m and me.materials.append(m); smooth and me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return o

    def card(n, w, h, m, loc, rot=0., nx=1, ny=1, bend=None):
        """a flat piece of something, w x h, with its picture; bend lifts it off the panel"""
        c, s = math.cos(rot), math.sin(rot); v = []; uv = []
        for j in range(ny + 1):
            for i in range(nx + 1):
                a, b = (i / nx - .5) * w, (j / ny - .5) * h; q = (a, b, 0) if not bend else bend(a, b); v.append((loc[0] + c * q[0] - s * q[1], loc[1] + s * q[0] + c * q[1], loc[2] + q[2])); uv.append((i / nx, j / ny))
        return mesh(n, v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m, nx > 1, uv)

    def lathe(n, prof, m, seg=192, ridge=None):
        v = [((r + (ridge(a, z) if ridge else 0)) * math.cos(a), (r + (ridge(a, z) if ridge else 0)) * math.sin(a), z) for r, z in prof for a in (2 * math.pi * s / seg for s in range(seg))]
        return mesh(n, v, [(i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s) for i in range(len(prof) - 1) for s in range(seg)], m, True)

    def box(n, x, y, z, w, h, d, m, bev=.03):
        M.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.name = n; o.scale = (w, h, d); O.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
        if bev: q = o.modifiers.new("b", "BEVEL"); q.width = bev; q.segments = 3; q.limit_method = "ANGLE"
        return o

    def light(loc, to, sx, sy, power, col=(1, 1, 1)):
        l = D.lights.new("L", "AREA"); l.energy = power; l.color = col; l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy; o = link(D.objects.new("L", l)); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o

    def words(s, m, size, loc, font, rot=0., ext=.002):
        c = D.curves.new("T", "FONT"); c.body = s; c.font = font; c.size = size; c.extrude = ext; c.align_x = "CENTER"; c.align_y = "CENTER"; o = link(D.objects.new("T", c)); o.location = loc; o.rotation_euler = (0, 0, rot); c.materials.append(m); return o
    A_, F_ = D.fonts.load(ANT), D.fonts.load(FAM)

    # ---- metals and plastics
    alu = mat("alu", (.60, .60, .61), .34, 1., Anisotropic=.75); nt = alu.node_tree; p = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.35, 260, 1); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.4; no.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs[0]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .10; bp.inputs["Distance"].default_value = .01; nt.links.new(no.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], p.inputs["Normal"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .24; mr.inputs["To Max"].default_value = .46; nt.links.new(no.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    tg = nt.nodes.new("ShaderNodeTangent"); tg.direction_type = "UV_MAP"; tg.uv_map = "UV"; nt.links.new(tg.outputs[0], p.inputs["Tangent"])
    wood = mat("wood", (.09, .035, .014), .38, 0, Coat_Weight=.35, Coat_Roughness=.18); wn = wood.node_tree; P = wn.nodes["Principled BSDF"]; tc = wn.nodes.new("ShaderNodeTexCoord"); mp = wn.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.16, 1.5, 1); wn.links.new(tc.outputs["Object"], mp.inputs[0]); n1 = wn.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.1; n1.inputs["Detail"].default_value = 3; n1.inputs["Distortion"].default_value = .6; wn.links.new(mp.outputs[0], n1.inputs[0])
    wv_ = wn.nodes.new("ShaderNodeMath"); wv_.operation = "MULTIPLY"; wv_.inputs[1].default_value = 11; wn.links.new(n1.outputs[0], wv_.inputs[0]); fr_ = wn.nodes.new("ShaderNodeMath"); fr_.operation = "PINGPONG"; fr_.inputs[1].default_value = 1; wn.links.new(wv_.outputs[0], fr_.inputs[0]); m3 = wn.nodes.new("ShaderNodeMapping"); m3.inputs["Scale"].default_value = (1.2, 60, 1); wn.links.new(tc.outputs["Object"], m3.inputs[0]); n2 = wn.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1.; n2.inputs["Detail"].default_value = 4; wn.links.new(m3.outputs[0], n2.inputs[0]); ad = wn.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .55; wn.links.new(fr_.outputs[0], ad.inputs[0]); wn.links.new(n2.outputs[0], ad.inputs[2]); cr = wn.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .30; cr.color_ramp.elements[0].color = (.030, .010, .004, 1); cr.color_ramp.elements[1].position = 1.; cr.color_ramp.elements[1].color = (.20, .080, .030, 1); wn.links.new(ad.outputs[0], cr.inputs[0]); wn.links.new(cr.outputs[0], P.inputs["Base Color"])
    blk = mat("blk", (.012, .012, .013), .32, 0, Coat_Weight=.35, Coat_Roughness=.15); cap = mat("cap", (.70, .70, .71), .20, 1., Anisotropic=.9); ink = mat("ink", (.010, .010, .012), .55); wht = mat("wht", (.85, .84, .80), .5); slot = mat("slot", (.002, .002, .002), .8); chrome = mat("chrome", (.80, .80, .82), .12, 1.)
    gaff = mat("gaff", (.018, .018, .019), .62); q = gaff.node_tree; w1 = q.nodes.new("ShaderNodeTexWave"); w1.inputs["Scale"].default_value = 60; b1 = q.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = .25; b1.inputs["Distance"].default_value = .006; tq = q.nodes.new("ShaderNodeTexCoord"); q.links.new(tq.outputs["Object"], w1.inputs[0]); q.links.new(w1.outputs[1], b1.inputs["Height"]); q.links.new(b1.outputs[0], q.nodes["Principled BSDF"].inputs["Normal"])

    def hand(name, lines, w, h, fg, bg, px, face=None, tilt=0):
        """a piece of tape with marker on it"""
        rn = np.random.default_rng(len(name) * 7 + 1); im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); f = ImageFont.truetype(face or HAND, px); y0 = h / 2 - (len(lines) - 1) * px * .46
        for k, s in enumerate(lines): d.text((w / 2 + rn.integers(-4, 5), h * (.27 + .40 * k)), s, font=f.font_variant(size=int(px if k == len(lines) - 1 else 108)), fill=fg, anchor="mm")
        im = im.rotate(tilt, Image.BICUBIC, fillcolor=bg); x = np.asarray(im, np.float32); x = x * (1 + rn.normal(0, .035, (h, w, 1))) * (1 - .06 * (np.arange(h) % 6 < 2))[:, None, None]; Image.fromarray(x.clip(0, 255).astype(np.uint8)).save(f"{TMP}/{name}.png"); return f"{TMP}/{name}.png"

    def eleven():
        w, h = 460, 320; rn = np.random.default_rng(4); im = Image.new("RGB", (w, h), (236, 228, 208)); d = ImageDraw.Draw(im)
        def stroke(p0, p1, th):
            for k in range(161): u = k / 160; x = p0[0] + (p1[0] - p0[0]) * u + 1.6 * math.sin(u * 5); y = p0[1] + (p1[1] - p0[1]) * u; q = th * (1 - .10 * u) / 2; d.ellipse((x - q, y - q, x + q, y + q), fill=(17, 17, 19))
        for x, l in ((178, 0), (296, 6)): stroke((x + 6, 50 + l), (x - 2, 268 + l), 40); stroke((x + 2, 56 + l), (x - 52, 104 + l), 32)
        x = np.asarray(im, np.float32); x = x * (1 + rn.normal(0, .03, (h, w, 1))) * (1 - .06 * (np.arange(h) % 6 < 2))[:, None, None]; Image.fromarray(x.clip(0, 255).astype(np.uint8)).save(f"{TMP}/eleven.png"); return f"{TMP}/eleven.png"

    def qmark():
        im = Image.new("RGB", (400, 420), (255, 84, 14)); ImageDraw.Draw(im).text((200, 214), "?", font=ImageFont.truetype(ANT, 380), fill=(60, 10, 0), anchor="mm"); im.save(f"{TMP}/q.png"); return f"{TMP}/q.png"

    def dots(two, col, path, cols=70, rows=22, k=16):
        """a dot display: lamps that are lit, and the ones that are not"""
        im = Image.new("L", (cols, rows), 0); d = ImageDraw.Draw(im); d.fontmode = "1"; f = ImageFont.truetype(PIX, 8)
        for s, y in zip(two, (2, 12)): d.text(((cols - d.textlength(s, font=f)) // 2, y), s, font=f, fill=255)
        a = np.asarray(im) > 120; yy, xx = np.mgrid[0:rows * k, 0:cols * k]; r = np.hypot(yy % k - k / 2 + .5, xx % k - k / 2 + .5); lamp = np.clip((k * .40 - r) / 2, 0, 1); on = a.repeat(k, 0).repeat(k, 1); x = (lamp * np.where(on, 1, .018))[..., None] * np.array(col) ** (1 / 2.2); Image.fromarray((x * 255).astype(np.uint8)).save(path)
    PIX = os.environ.get("PIX", ROOT + "/brand/themes-vol11/headliners/film-fonts/Silkscreen.ttf")

    # ================= SET A: the volume knob (around the origin)
    LA = []
    panel = card("panelA", 26, 26, alu, (0, 0, 0)); R, ang = 1.72, lambda p: math.radians(90 - (p - 5) * 27)
    body = lathe("knob", [(0, 0), (1.06, 0), (1.06, .10), (1.0, .14), (.97, .86), (.93, .97), (.86, 1.0)], blk, 720, lambda a, z: -.022 * (.5 + .5 * math.cos(a * 60)) if .13 < z < .9 else 0)
    top = lathe("top", [(.86, 1.0), (.84, 1.012), (.80, .985), (0, .975)], cap, 240); ptr = box("ptr", 0, .60, .99, .055, .50, .05, mat("ptr", (1, .13, .01), .4, 0, Emission_Color=(1, .13, .01, 1), Emission_Strength=1.2), .012)
    skirt = lathe("skirt", [(1.10, .0), (1.26, .0), (1.25, .035), (1.10, .05)], chrome, 240)
    for o in (top, ptr): o.parent = body
    NUM = {}
    for v in range(0, 11):
        a = ang(v); m = mat(f"n{v}", (.01, .01, .012), .5, 0, Emission_Color=(*OR, 1), Emission_Strength=0); NUM[v] = m; words(str(v), m, .56 if v else .4, (R * 1.12 * math.cos(a), R * 1.12 * math.sin(a), .004), A_)
        for k in range(1, 5):
            if v < 10: a2 = ang(v + k / 5); mesh("tick", [((1.42 + d) * math.cos(a2) + s * math.sin(a2), (1.42 + d) * math.sin(a2) - s * math.cos(a2), .003) for d, s in ((0, -.012), (.12, -.012), (.12, .012), (0, .012))], [(0, 1, 2, 3)], ink)
    a = ang(11); t11 = mat("t11", (.8, .8, .8), .7, 0, Emission_Strength=0); tex(t11, eleven(), True, .001); T11 = card("tape11", 1.18, .82, t11, (0, 0, 0), .10, 10, 2, lambda x, y: (x, y, .05 * max(0, x / .59 - .55) ** 2 + .012 * max(0, -x / .59 - .7))); T11.location = TL = (R * 1.15 * math.cos(a) + .04, R * 1.15 * math.sin(a) - .12, .012)
    DY = 3.30; box("bez", 0, DY, .03, 5.05, 1.74, .10, blk, .05); disp = mat("disp", (.004, .004, .005), .06, 0, Coat_Weight=1.0, Coat_Roughness=.03); DI = []
    for v, a1, a2, c in SEASONS: dots((a1, a2) if v < 11 else ("VOLUME", "ELEVEN"), c, f"{TMP}/d{v}.png"); DI.append(D.images.load(f"{TMP}/d{v}.png"))
    it = tex(disp, f"{TMP}/d5.png", False, 5.0); card("disp", 4.80, 4.80 * 22 / 70, disp, (0, DY, .083)); GLOW = light((0, DY - .2, .7), (0, .3, 0), 4.4, .9, 1); GLOW.visible_glossy = False
    VY = 6.05; box("vb", 0, VY, .06, 5.05, 2.60, .16, blk, .06); vf = mat("vf", (.9, .8, .6), .6); im = Image.new("RGB", (1200, 580), (247, 226, 176)); d = ImageDraw.Draw(im); f_ = ImageFont.truetype(ANT, 62); VA = lambda v: math.radians(90 + 46 - 92 * v); cx, cy, rr = 600, 830, 640
    d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -136, -72, fill=(20, 18, 16), width=9); d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -72, -44, fill=(214, 52, 14), width=26)
    for k in range(12): a = VA(k / 11); c_ = (214, 52, 14) if k >= 8 else (20, 18, 16); d.line((cx + rr * math.cos(a), cy - rr * math.sin(a), cx + (rr + 40) * math.cos(a), cy - (rr + 40) * math.sin(a)), fill=c_, width=8); d.text((cx + (rr + 84) * math.cos(a), cy - (rr + 84) * math.sin(a)), str(k), font=f_, fill=c_, anchor="mm")
    d.text((600, 420), "VOLUME", font=f_, fill=(20, 18, 16), anchor="mm"); im.save(f"{TMP}/vu.png"); VI = tex(vf, f"{TMP}/vu.png", True, 1.0); card("vf", 4.76, 2.30, vf, (0, VY, .145)); k_ = 4.76 / 1200; ND = box("needle", 0, 0, 0, .034, 400 * k_, .02, ink, 0); ND.data.transform(__import__("mathutils").Matrix.Translation((0, 512 * k_, 0))); ND.location = (0, VY + (290 - cy) * k_, .20)
    vm = box("vmask", 0, VY - 1.36, .16, 5.05, .30, .22, blk, .04); VL = light((0, VY, 1.2), (0, VY, 0), 4, 1.6, 1, (1, .86, .62)); VL.visible_glossy = False
    for x, y in ((-3.05, 4.6), (3.05, 4.6), (-3.05, -3.4), (3.05, -3.4)): lathe("screw", [(.17, 0), (.17, .05), (.12, .075), (0, .075)], chrome, 48).location = (x, y, 0); box("sl", x, y, .075, .22, .035, .012, slot, 0).rotation_euler = (0, 0, x + y)
    KA = [light((-4.5, 5.5, 6.5), (0, .3, 0), 3.0, 6.0, 1, (1, .88, .72)), light((5.2, -1, 5), (0, 0, 0), 1.4, 6, 1, (1, .72, .46))]

    SETA = set(S.objects)
    # ================= SET B: the desk (centred on y = 100)
    Y0 = 100; card("panelB", 40, 40, alu, (0, Y0, 0)); mk = json.load(open(ROOT + "/brand/headliners/mark.json")); LET = []; sc = 9.7 / mk["w"]; LY = Y0 + 1.6
    import svgpathtools_lite as SP
    for i, l in enumerate(mk["letters"]):
        cu = D.curves.new("L", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .11; cu.bevel_depth = .022; cu.bevel_resolution = 2; xs = []
        for poly in SP.polys(l["d"]):
            s = cu.splines.new("POLY"); s.points.add(len(poly) - 1); s.use_cyclic_u = True
            for q_, (x, y) in zip(s.points, poly): q_.co = ((x - mk["w"] / 2) * sc, (mk["h"] - y) * sc, 0, 1); xs.append((x - mk["w"] / 2) * sc)
        m = mat(f"L{i}", (.05, .012, .005), .22, 0, Coat_Weight=.6, Coat_Roughness=.08); n = m.node_tree; P = n.nodes["Principled BSDF"]; tc = n.nodes.new("ShaderNodeTexCoord"); se = n.nodes.new("ShaderNodeSeparateXYZ"); n.links.new(tc.outputs["Object"], se.inputs[0]); r = n.nodes.new("ShaderNodeMapRange"); n.links.new(se.outputs[1], r.inputs[0]); r.inputs["To Min"].default_value = 1; r.inputs["To Max"].default_value = 0
        P.inputs["Emission Color"].default_value = (*OR, 1); mu = n.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; n.links.new(r.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = 1.0; lw = n.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; fa = n.nodes.new("ShaderNodeMapRange"); n.links.new(lw.outputs[1], fa.inputs[0]); fa.inputs["To Min"].default_value = 1.25; fa.inputs["To Max"].default_value = .25; m2 = n.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; n.links.new(mu.outputs[0], m2.inputs[0]); n.links.new(fa.outputs[0], m2.inputs[1]); n.links.new(m2.outputs[0], P.inputs["Emission Strength"])
        cu.materials.append(m); o = link(D.objects.new(f"L{i}", cu)); o.location = (0, LY, .12); LET.append((r, l["v"], (i - 4.5) * .98, max(p_[1] for p_ in [(0, (mk["h"] - y) * sc) for poly in SP.polys(l["d"]) for _, y in poly])))
    # the logo's padel ball (31 Dec): it drops onto the short i in the last scene and rests there
    LB = mat("logoball", (.50, .80, .03), .75, 0, Emission_Color=(.60, .95, .03, 1), Emission_Strength=.62); br = mk["ball"]["r"] * sc * 1.06; LBP = ((mk["ball"]["x"] - mk["w"] / 2) * sc, LY + (mk["h"] - mk["ball"]["y"]) * sc, .26)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=br, location=LBP); BO = bpy.context.object; bpy.ops.object.shade_smooth(); BO.data.materials.append(LB)
    cu = D.curves.new("seam", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = br * .055; sp_ = cu.splines.new("POLY"); sp_.points.add(119); sp_.use_cyclic_u = True
    for i in range(120): t_ = 2 * math.pi * i / 120; v_ = Vector((.75 * math.cos(t_) + .25 * math.cos(3 * t_), .75 * math.sin(t_) - .25 * math.sin(3 * t_), .866 * math.sin(2 * t_))).normalized() * br; sp_.points[i].co = (*v_, 1)
    cu.materials.append(mat("seamw", (.9, .9, .85), .8)); SE = link(D.objects.new("seam", cu)); SE.parent = BO
    def drop(t):
        u = (t - END) / B                                    # it lands on the beat, bounces once, small, and stays
        h = 1.9 * (1 - u * u) if u < 1 else .42 * (1 - (2 * (u - 1) - 1) ** 2) if u < 2 else .06 * (1 - (4 * (u - 2) - 1) ** 2) if u < 2.5 else 0
        BO.location = (LBP[0], LBP[1] + h, LBP[2]); BO.rotation_euler = (.5 + 2.2 * min(h, 1.9), .35, .4 + .9 * min(h, 1.9))
    FT, FB = Y0 + .9, Y0 - 4.6; CAPS = []; mono = ("MON", "WED"); import datetime as dt
    for i, (r, v, x, h) in enumerate(LET):
        box("slot", x, (FT + FB) / 2, .0, .07, FT - FB, .02, slot, 0)
        for k in range(11): y = FB + (FT - FB) * k / 10; [mesh("tk", [(x + s * .16, y - .008, .003), (x + s * (.30 if k % 5 == 0 else .24), y - .008, .003), (x + s * (.30 if k % 5 == 0 else .24), y + .008, .003), (x + s * .16, y + .008, .003)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], ink) for s in (-1, 1)]
        c = box("fcap", x, 0, .17, .42, .62, .26, blk, .05); ln = box("fl", x, 0, .30, .40, .045, .012, wht, .004); CAPS.append((c, ln, v))
        d_ = dt.date.fromisoformat(SEASON["nights"][i]); m = mat(f"dt{i}", (.8, .8, .8), .55); tex(m, hand(f"date{i}", [d_.strftime("%a").upper(), str(d_.day)] if d_.month == 1 else [d_.strftime("%a").upper(), f"{d_.day} FEB"], 300, 330, (18, 18, 20), (236, 228, 208), 160 if d_.month == 1 else 104, tilt=(-2, 1, 3, -1, 2)[i % 5])); card("date", .80, .88, m, (x, Y0 - 5.45, .010), .03 * math.sin(i * 2.1))
        lab = mat(f"lab{i}", (.9, .2, .04), .5, 0, Emission_Color=(*OR, 1), Emission_Strength=0); i == 0 and tex(lab, qmark(), False, 1.5); card("lab", .70, .74, lab, (x, Y0 - 6.55, .006))
        if i: m = mat(f"g{i}", (.02, .02, .02), .6); m.node_tree.links.new(gaff.node_tree.nodes[0].outputs[0], m.node_tree.nodes[0].inputs[0]) if 0 else None; card("gaff", .88, .98, gaff, (x, Y0 - 6.55, .014 + .002 * (i % 3)), .05 * math.sin(i * 3.3 + 1), 6, 6, lambda a, b, i=i: (a, b, .05 * max(0, (a + b) / .93 - .62 - .1 * (i % 3)) ** 2))
    X0 = LET[0][2]; PEEL = [None]
    def peel(k):
        """the first tape comes up from its top corner: rolled back along the diagonal"""
        if PEEL[0]: D.objects.remove(PEEL[0])
        rad = .13; L_ = .93 * (1 - 1.05 * k) if k > 0 else 9
        def bend(a, b):
            s = (a + b) / 2 ** .5; o_ = (a - b) / 2 ** .5
            if s > L_ - .20: th = (s - (L_ - .20)) / rad; s, z = L_ - .20 + rad * math.sin(min(th, 2.6)), rad * (1 - math.cos(min(th, 2.6)))
            else: z = 0
            return ((s + o_) / 2 ** .5, (s - o_) / 2 ** .5, z)
        PEEL[0] = card("peel", .88, .98, gaff, (X0, Y0 - 6.55, .015), .04, 28, 28, bend)
    KB = [light((-9, Y0 + 6, 12), (0, Y0 - 1, 0), 9, 16, 1, (1, .90, .76)), light((11, Y0 - 4, 10), (0, Y0 - 2, 0), 6, 18, 1, (1, .72, .46)), light((0, Y0 - 17, 10), (0, Y0 - 5, 0), 16, 4, 1, (1, .90, .78))]
    PLAIN = [o for o in S.objects if o not in SETA and o.name[:3] in ("slo", "tk", "tk.", "fca", "fl", "fl.", "dat", "lab", "gaf")]

    SETB = set(S.objects) - SETA
    # ================= SET C: the club's mark, built as a loudspeaker with its own lamps. The shapes are the artwork's (up_mark_trace.py)
    import up_mark_trace as UM
    def lamp(n, col, k=1., grad=False):
        m = mat(n, tuple(c * .10 + .006 for c in col), .25, 0, Emission_Color=(*col, 1), Coat_Weight=.6, Coat_Roughness=.08); q = m.node_tree; P = q.nodes["Principled BSDF"]
        if not grad: P.inputs["Emission Strength"].default_value = k; return m, P.inputs["Emission Strength"]
        tc = q.nodes.new("ShaderNodeTexCoord"); se = q.nodes.new("ShaderNodeSeparateXYZ"); q.links.new(tc.outputs["Object"], se.inputs[0]); r_ = q.nodes.new("ShaderNodeMapRange"); q.links.new(se.outputs[1], r_.inputs[0]); r_.inputs["To Min"].default_value = k; r_.inputs["To Max"].default_value = .02; q.links.new(r_.outputs[0], P.inputs["Emission Strength"]); return m, r_
    PT = UM.parts(); WH = (.92, .88, .78); cloth = mat("cloth", (.012, .012, .013), .8); wv = cloth.node_tree; w2 = wv.nodes.new("ShaderNodeTexVoronoi"); w2.inputs["Scale"].default_value = 90; b2 = wv.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = .5; b2.inputs["Distance"].default_value = .003; t2 = wv.nodes.new("ShaderNodeTexCoord"); wv.links.new(t2.outputs["Object"], w2.inputs[0]); wv.links.new(w2.outputs[0], b2.inputs["Height"]); wv.links.new(b2.outputs[0], wv.nodes["Principled BSDF"].inputs["Normal"])
    cone = mat("cone", (.022, .022, .024), .5); UR = [lamp(f"ur{i}", WH, .95, True) for i in range(5)]; BL = lamp("ball", (.62, .95, .03)); WD = lamp("word", WH); DT = []; dts = sorted([ps for k, ps in PT if k == "dot"], key=lambda ps: sum(x for x, _ in ps[0]) / len(ps[0])); CX = sorted(sum(x for x, _ in ps[0]) / len(ps[0]) for ps in dts); CONES = []
    RIM = mat("rim", (.88, .86, .80), .28, .35, Emission_Color=(*WH, 1), Emission_Strength=.42, Coat_Weight=.8, Coat_Roughness=.06)
    def emblem(loc, sc):
        made = []; nd = 0; gd = 0
        for k, ps in PT:
            cu = D.curves.new("M", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = {"rim": .022, "dot": .010, "ball": .026}.get(k, .012); cu.bevel_depth = {"rim": .007, "dot": .003}.get(k, .002); cu.bevel_resolution = 3; cu.offset = -cu.bevel_depth
            for poly in ps:
                sp_ = cu.splines.new("POLY"); sp_.points.add(len(poly) - 1); sp_.use_cyclic_u = True
                for q_, (x, y) in zip(sp_.points, poly): q_.co = (x, y, 0, 1)
            if k == "dot":
                x = sum(a for a, _ in ps[0]) / len(ps[0]); y = sum(b for _, b in ps[0]) / len(ps[0])
                if len(DT) < 12: c_ = min(range(4), key=lambda c: abs(x - (CX[0] + (CX[-1] - CX[0]) * c / 3))); DT.append((*lamp(f"dot{nd}", OR), c_, y))
                m = DT[nd][0]; nd += 1
            else: m = RIM if k == "rim" else BL[0] if k == "ball" else WD[0] if k == "word" else UR[int(k[-1])][0]
            cu.materials.append(m); o = link(D.objects.new("M", cu)); o.scale = (sc,) * 3; o.location = (loc[0], loc[1], loc[2] + sc * (.030 if k != "dot" else .050)); made.append(o)
        ex = [x for k, ps in PT if k == "rim" for x, _ in ps[0]]; ey = [y for k, ps in PT if k == "rim" for _, y in ps[0]]; mx, my = (min(ex) + max(ex)) / 2, (min(ey) + max(ey)) / 2; rx, ry = (max(ex) - min(ex)) / 2, (max(ey) - min(ey)) / 2
        prof = [(.95, .012), (.90, .020), (.86, .030), (.82, .020), (.78, .012)] + [(.78 - .56 * j / 14, .012 - .012 * j / 14 + (.0022 if j % 2 else 0)) for j in range(1, 15)] + [(.20, .012), (.12, .020), (0, .023)]
        c = lathe("cone", [(a, z) for a, z in prof], cone, 160); c.scale = (rx * sc * .97, ry * sc * .97, sc); c.location = (loc[0] + mx * sc, loc[1] + my * sc, loc[2] + .004 * sc); CONES.append((c, c.location.z, sc)); made.append(c)
        pl = box("plate", loc[0], loc[1], loc[2] - .012 * sc, .80 * sc, 1.10 * sc, .03 * sc, cloth, .02 * sc); fr = box("frame", loc[0], loc[1], loc[2] - .020 * sc, .835 * sc, 1.135 * sc, .03 * sc, cap, .012 * sc)
        for x in (-.365, .365):
            for y in (-.515, .515): o = lathe("sc", [(.016, 0), (.016, .004), (.011, .008), (0, .008)], chrome, 32); o.scale = (sc,) * 3; o.location = (loc[0] + x * sc, loc[1] + y * sc, loc[2] + .003 * sc); made.append(o)
        return made + [pl, fr]
    EM = set(emblem((0, Y0 + 7.38, .10), 4.0)); EM.add(card("woodE", 40, 40, wood, (0, Y0, .012))); emblem((0, -100, 0), 10); card("panelC", 40, 40, wood, (0, -100, -.36)); SETC = None
    KC = [light((-7, -92, 9), (0, -100, 0), 3, 9, 1, (1, .88, .72)), light((8, -103, 6), (0, -100, 0), 2, 9, 1, (1, .72, .46))]; SETC = set(S.objects) - SETA - SETB - EM

    # ---- camera
    cam = D.cameras.new("C"); co = link(D.objects.new("C", cam)); S.camera = co; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.dof.use_dof = True
    def shoot(eye, at, lens, f=4., focus=None):
        co.location = eye; co.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); cam.lens = lens; cam.dof.aperture_fstop = f; cam.dof.focus_distance = (Vector(focus or at) - Vector(eye)).length
    mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))
    S.render.engine = "CYCLES"; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"; S.cycles.denoising_quality = "BALANCED"; S.cycles.denoising_prefilter = "FAST"; S.cycles.max_bounces = 4; S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.cycles.sample_clamp_indirect = 4; S.render.use_persistent_data = True
    S.render.resolution_x = W; S.render.resolution_y = W * 16 // 9; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGB"; S.view_settings.view_transform = "Khronos PBR Neutral"
    wo = D.worlds.new("W"); S.world = wo; wo.use_nodes = True; bg = wo.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, .90, .78, 1)
    # ---- 31 Dec: daylight through a window and a real room around it, instead of studio lamps (owner: "it still has that AI glow effect")
    PH = os.environ["PH"]; su = D.lights.new("sun", "SUN"); su.energy = float(os.environ.get("SUN", 3.4)); su.angle = math.radians(1.6); su.color = (1, .94, .85); so = link(D.objects.new("sun", su)); d_ = Vector((.74, -.42, -.80)).normalized(); so.rotation_euler = d_.to_track_quat("-Z", "Y").to_euler()
    fr = mat("frame", (.02, .02, .02), .9); ax = Vector((-.42, -.74, 0)).normalized(); up_ = d_.cross(ax).normalized(); GOBO = []
    for cy_, sc_g in ((0, .72), (Y0 - 2, 1.05), (-100, 1.0)):
        ctr = Vector((0, cy_, 0)) - d_ * 26; g = []
        def bar(u0, u1, v0, v1): me = D.meshes.new("b"); me.from_pydata([tuple(ctr + ax * a * sc_g + up_ * b_ * sc_g) for a, b_ in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], [], [(0, 1, 2, 3)]); me.materials.append(fr); o = link(D.objects.new("b", me)); o.visible_camera = o.visible_glossy = o.visible_diffuse = False; g.append(o)
        for u in (-40, -7.2, -.35, 6.6): bar(u, u + (32.6 if u < -30 else .55 if u < 6 else 40), -40, 40)
        for v in (-40, -6.6, 1.1, 8.6): bar(-40, 40, v, v + (33.2 if v < -30 else .5 if v < 8 else 40))
        GOBO.append(g)
    nt = wo.node_tree; e_ = nt.nodes.new("ShaderNodeTexEnvironment"); e_.image = D.images.load(PH + "/room.hdr"); nt.links.new(e_.outputs[0], bg.inputs[0]); LAMPS = KA + KB + KC; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"; S.view_settings.exposure = float(os.environ.get("EXP", .25))
    p_ = alu.node_tree.nodes["Principled BSDF"]; p_.inputs["Base Color"].default_value = (.70, .60, .44, 1); p_.inputs["Metallic"].default_value = 0; p_.inputs["Anisotropic"].default_value = 0; p_.inputs["Coat Weight"].default_value = .15      # cream enamel: bare metal showed no sun
    def photo(m, sx):
        nt = m.node_tree; P_ = nt.nodes["Principled BSDF"]; P_.inputs["Coat Weight"].default_value = 0; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sx, sx, 1); mp.inputs["Rotation"].default_value = (0, 0, math.pi / 2); mp.inputs["Location"].default_value = (.3, .3, 0); nt.links.new(tc.outputs["UV"], mp.inputs[0])
        for f_, k_ in (("wood_diff", "Base Color"), ("wood_rough", "Roughness"), ("wood_nor_gl", "Normal")):
            i_ = nt.nodes.new("ShaderNodeTexImage"); i_.image = D.images.load(f"{PH}/{f_}.jpg"); nt.links.new(mp.outputs[0], i_.inputs[0]); o_ = i_.outputs[0]
            if k_ != "Base Color": i_.image.colorspace_settings.name = "Non-Color"
            if k_ == "Normal": n_ = nt.nodes.new("ShaderNodeNormalMap"); n_.inputs[0].default_value = .7; nt.links.new(o_, n_.inputs[1]); o_ = n_.outputs[0]
            nt.links.new(o_, P_.inputs[k_])
    photo(wood, 2.4)
    first, last = int(sys.argv[1]), int(sys.argv[2]); step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    for n in range(first, last, step):
        fn = f"{OUT}/{n:04d}.png"
        if os.path.exists(fn): continue
        t = n / FPS; inC, inA = t < IN, IN <= t < SLAM
        for o in S.objects: o.hide_render = (o in SETA) != inA if o in SETA else (o in SETC) != inC if o in SETC else t < END if o in EM else inA or inC
        ba, rows, ul, wd = lamps(t); BL[1].default_value = 1.5 * ba; WD[1].default_value = .9 * wd + .02; hb = math.exp(-(t / B % 1) * 4)
        for (m, inp, c, y), k in zip(DT, range(12)): inp.default_value = .04 + 1.5 * cl(rows[c] - sorted({round(q[3], 2) for q in DT}).index(round(y, 2)))
        for (m, r_), v in zip(UR, ul): e = -.10 + .62 * v; r_.inputs["From Min"].default_value = e - .015; r_.inputs["From Max"].default_value = e + .015
        for c, z, sc_ in CONES: c.location.z = z + .010 * sc_ * hb * (t >= B)
        if inC:
            k = t / IN; KC[0].data.energy = 1100 + 500 * ss(k * 1.5); KC[1].data.energy = 480 + 160 * ss(k * 1.5); bg.inputs[1].default_value = .04 + .05 * k; shoot(mix((-2.2, -106.2, 22.4), (-1.2, -105.0, 21.0), ss(k)), mix((0, -99.9, 0), (0, -100.1, 0), ss(k)), 36, 4)
        elif inA:
            p = pos(t); i = int(min(5, max(0, round(p) - 5))) if t < PUSH else 5 if t < LAND - .05 else 6; body.rotation_euler = (0, 0, -math.radians((p - 5) * 27)); it.image = DI[i]; col = SEASONS[i][3]
            last_c = max([0] + [c for c in CLICK + [LAND] if t >= c]); fl = 1 + .9 * math.exp(-(t - last_c) * 9) * (last_c > 0); up = bk(t, PUSH, LAND) ** 2
            disp.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.2 * fl * (1 - .35 * ss(bk(t, LOOK, LOOK + .5))) * (0 if PUSH <= t < LAND - .05 else 1) ; GLOW.data.color = col; GLOW.data.energy = 26 * fl * (0 if PUSH <= t < LAND - .05 else 1)
            for v, m in NUM.items(): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5 * max(0, 1 - 2.2 * abs(p - v)) if v else 0
            q_ = (min(p, 10.) / 11 * .93 + .05 * math.sin(t / B * math.pi) ** 2 + .008 * math.sin(n * 2.9) * (p > 9.5)) + .12 * up; ND.rotation_euler = (0, 0, math.radians(46 - 92 * min(1.02, q_)))
            VL.data.energy = 3 + 5 * (p - 5); vf.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .10 + .13 * (min(p, 10) - 5)
            k = bk(t, STICK - 4 / FPS, STICK); T11.hide_render = k <= 0; w = max(0, t - STICK); T11.location = (TL[0] + 1.6 * (1 - k), TL[1] - 2.2 * (1 - k), TL[2] + 2.6 * (1 - k)); T11.rotation_euler = (.5 * (1 - k), .4 * (1 - k), -.6 * (1 - k))
            t11.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .50 * bk(t, LAND - .04, LAND + .06)
            lv = .10 + .15 * (min(p, 10) - 5); KA[0].data.energy = 1050 * lv * (1 + .25 * up); KA[1].data.energy = 330 * lv * (1 + .25 * up); bg.inputs[1].default_value = .05 + .03 * (p - 5)
            k = ss(bk(t, LOOK, LOOK + 1.1)); q_ = (t - IN) / (LOOK - IN); e = mix((-1.5 + .4 * q_, -6.6 + .4 * q_, 15.4 - .7 * q_), (1.1, -6.3, 8.1), k); a_ = mix((0, 1.05, .1), (.12, -.32, .1), k); shoot(e, a_, 45 + 3 * k, 2.2, mix((0, 1.1, .5), (.62, -1.75, .1), k))
            sh = up * .03; co.location.x += sh * math.sin(n * 7.1); co.location.y += sh * math.cos(n * 5.3)
        else:
            u = t - SLAM; fl = math.exp(-u * 5)
            for i, (r, v, x, h) in enumerate(LET): e = level(t, i, v) * (h + .06); r.inputs["From Min"].default_value = e - .10; r.inputs["From Max"].default_value = e + .10
            for i, (c, ln, v) in enumerate(CAPS): y = FB + .35 + (FT - FB - .7) * (.02 + .98 * v * level(t, i, v)); c.location.y = y; ln.location.y = y
            peel(.80 * ss(bk(t, TAPES + 2.4 * B, TAPES + 5.8 * B)) * (1 - bk(t, SNAP - .10, SNAP) ** 2) * (t < END))
            BO.hide_render = SE.hide_render = t < END
            if t >= END:
                drop(t)
                for o in PLAIN + [PEEL[0]]:
                    if o: o.hide_render = True
            on = .55 + .45 * out(u / .5); KB[0].data.energy = 950 * on; KB[1].data.energy = 420 * on; KB[2].data.energy = 420 * on; bg.inputs[1].default_value = .10 + .5 * fl
            if t < TAPES: k = u / (TAPES - SLAM); shoot(mix((-.6, Y0 - 6.8, 21.0), (-.2, Y0 - 6.0, 19.6), k), mix((0, Y0 - 2.3, 0), (0, Y0 - 2.45, 0), k), 36 - 1.0 * fl, 8)
            elif t < END:
                k = ss(bk(t, TAPES, TAPES + 2.4 * B)); k2 = bk(t, TAPES, END); f0 = math.exp(k * math.log(4.6 / 20.6))                # straight in on night one, from where the wide shot stood
                a_ = mix((0, Y0 - 2.45, 0), (X0 + .52, Y0 - 6.75, .05), ss(k * 1.25)); d0, d1 = Vector((-.2, -3.55, 19.6)).normalized(), Vector((.25, -3.2, 4.0)).normalized(); d = d0.lerp(d1, k).normalized() * (20.0 * f0 - .3 * k2 * k); shoot(tuple(Vector(a_) + d), a_, 36, 8 - 4.5 * k, mix((0, Y0 - 2.45, 0), (X0 + .2, Y0 - 6.3, .1), k))
            else: k = out(bk(t, END, END + 1.2)) ; k2 = bk(t, END, DUR); shoot((.25 - .25 * k2, Y0 - 3.0, 20.3 - .5 * k2 + .8 * (1 - k)), (0, Y0 + 1.05, 0), 36, 8)
        so.hide_render = False; GLOW.data.energy = 0; VL.data.energy *= .4
        for l in LAMPS: l.data.energy = 0
        bg.inputs[1].default_value = float(os.environ.get("ROOM", .9))
        for g, on_ in zip(GOBO, (inA, not inA and not inC, inC)):
            for o in g: o.hide_render = not on_
        hh = lambda q: .5 * math.sin(n * .047 + q) + .3 * math.sin(n * .113 + q * 2.3) + .2 * math.sin(n * .271 + q * 3.9)       # held by hand
        co.rotation_euler.x += .0035 * hh(1); co.rotation_euler.y += .0035 * hh(2); co.rotation_euler.z += .004 * hh(3)
        S.render.filepath = fn; bpy.ops.render.render(write_still=True); print(n, flush=True)
