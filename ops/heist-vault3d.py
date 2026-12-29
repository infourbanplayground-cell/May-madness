"""EP.09, THE VAULT (29 Dec 2026): one vault door, nine bolts, one for each night. Eight are open. The ninth needs two keys, and the keys are padel rackets.
python3 ops/heist-vault3d.py <work with c.ttf, w.ttf> <out dir> <shot 1..4> ;  W=540 SPP=48"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
WK, OUT = sys.argv[1:3]; SHOTS = [int(v) for v in sys.argv[3:]]; W = int(os.environ.get("W", 540)); SPP = int(os.environ.get("SPP", 48)); D = bpy.data
PAIRS = ["HASSAN & AAMIR", "OMER & QUSAI", "MAHDI & HUSAM", "HASSAN & MOHAMMED", "ALMUNTASER & SAID", "KHALIL & MAHDI", "HASSAN & AHMED", "AAMIR & NABEEL"]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; col = S.collection
def metal(n, c, r, streak="none", s=1., aniso=0., grime=.35):
    m = D.materials.new(n); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; b = N["Principled BSDF"]; b.inputs["Metallic"].default_value = 1; b.inputs["Base Color"].default_value = (*c, 1)
    co = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 5 * s; no.inputs["Detail"].default_value = 9; no.inputs["Roughness"].default_value = .68; L.new(co.outputs["Object"], no.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .72; mr.inputs[3].default_value = r * .65; mr.inputs[4].default_value = r * 1.5; L.new(no.outputs["Fac"], mr.inputs[0]); L.new(mr.outputs[0], b.inputs["Roughness"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*[v * (1 - grime) for v in c], 1); mx.inputs[7].default_value = (*c, 1); L.new(mr.outputs[0], mx.inputs[0]); mm = N.new("ShaderNodeMapRange"); mm.inputs[1].default_value = .35; mm.inputs[2].default_value = .62; L.new(no.outputs["Fac"], mm.inputs[0]); L.new(mm.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], b.inputs["Base Color"])
    if streak != "none":
        se = N.new("ShaderNodeSeparateXYZ"); L.new(co.outputs["Object"], se.inputs[0]); cm = N.new("ShaderNodeCombineXYZ")
        if streak == "ring":   # lathe marks: noise that only knows the radius
            a = N.new("ShaderNodeVectorMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = (1, 0, 1); L.new(co.outputs["Object"], a.inputs[0]); le = N.new("ShaderNodeVectorMath"); le.operation = "LENGTH"; L.new(a.outputs[0], le.inputs[0]); L.new(le.outputs["Value"], cm.inputs[0])
        else: L.new(se.outputs[{"x": 2, "z": 0}[streak]], cm.inputs[0])
        n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 420; n2.inputs["Detail"].default_value = 4; L.new(cm.outputs[0], n2.inputs["Vector"]); bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .10; bu.inputs["Distance"].default_value = .002; L.new(n2.outputs["Fac"], bu.inputs["Height"]); L.new(bu.outputs[0], b.inputs["Normal"])
    return m
STEEL = metal("steel", (.36, .37, .40), .30, "ring"); DARK = metal("dark", (.085, .09, .105), .38, "ring", 1.4); CHROME = metal("chrome", (.78, .79, .82), .10, "x", 3, grime=.15); BRASS = metal("brass", (.80, .50, .17), .22, "ring", 2, grime=.45); BRKEY = metal("brkey", (.88, .58, .22), .20, "none", 9, grime=.35); STKEY = metal("stkey", (.70, .72, .77), .20, "none", 9, grime=.3); WALL = metal("wall", (.05, .055, .07), .5, "x", .8)
def plain(n, c, r=.5, em=0):
    m = D.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r
    if em: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em
    return m
GILT = plain("gilt", (.95, .62, .24), .38); INK = plain("ink", (.006, .006, .008), .45); GOLDL = plain("goldl", (1, .52, .10), .3, 9); REDL = plain("redl", (1, .03, .02), .3, 14); GLOW = plain("glow", (1, .50, .12), .5, 30); CONC = plain("conc", (.03, .031, .037), .22)
FC, FW = D.fonts.load(f"{WK}/c.ttf"), D.fonts.load(f"{WK}/w.ttf")
def bev(o, w, seg=3): m = o.modifiers.new("b", "BEVEL"); m.width = w; m.segments = seg; m.limit_method = "ANGLE"; m.angle_limit = math.radians(40); return o
def cyl(r, y0, y1, mat, at=(0, 0), axis="Y", v=128, b=.004, par=None):
    """a cylinder along Y (out of the door) between y0 and y1; at = x, z"""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=abs(y1 - y0), vertices=v); o = bpy.context.object; o.rotation_euler = (math.pi / 2, 0, 0); bpy.ops.object.transform_apply(rotation=True); o.location = (at[0], (y0 + y1) / 2, at[1]); o.data.materials.append(mat); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); bev(o, b); o.parent = par; return o
def ring(R, r, y0, y1, mat, v=192, b=.004, par=None, notch=None):
    me = D.meshes.new("ring"); V, F = [], []
    for i in range(v): a = 2 * math.pi * i / v; [V.append((q * math.cos(a), y, q * math.sin(a))) for q, y in ((R, y0), (R, y1), (r, y1), (r, y0))]
    for i in range(v): j = (i + 1) % v; [F.append((4 * i + k, 4 * i + (k + 1) % 4, 4 * j + (k + 1) % 4, 4 * j + k)) for k in range(4)]
    me.from_pydata(V, [], F); me.validate(); o = D.objects.new("ring", me); col.objects.link(o); me.materials.append(mat); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(); bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); o.select_set(False); bev(o, b); o.parent = par; return o
def box(c, s, mat, a=0., b=.004, par=None):
    """a block, turned by a round the door's axis"""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(scale=True); o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(-a, 4, "Y"); o.data.materials.append(mat); bev(o, b); o.parent = par; return o
def text(s, size, c, mat=INK, a=0., f=None, par=None, M=None, ex=.0006, tr=1.):
    cu = D.curves.new("t", "FONT"); cu.body = s; cu.font = f or FC; cu.size = size; cu.align_x = cu.align_y = "CENTER"; cu.extrude = ex; cu.space_character = tr; o = D.objects.new("t", cu); col.objects.link(o); cu.materials.append(mat); o.matrix_world = M if M else Matrix.Translation(c) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X"); o.parent = par; return o
def light(p, t, size, w, c=(1, 1, 1), sy=None, spread=math.pi):
    l = D.lights.new("l", "AREA"); l.energy = w; l.color = c; l.size = size; l.shape = "RECTANGLE"; l.size_y = sy or size; l.spread = spread; o = D.objects.new("l", l); col.objects.link(o); o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); return o
KEYS = [((.90, .58, .20), .2), ((.72, .74, .80), .2), ((.80, .36, .20), .22), ((.42, .47, .58), .22), ((.56, .50, .34), .24), ((1., .62, .16), .12)]
def key(mat, num, at, roll, par, deep=0., name=None):
    """a key whose head is a padel racket; it lies along -Y, its flat side up, turned by roll"""
    cu = D.curves.new("k", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .0075; cu.bevel_depth = .0028; cu.bevel_resolution = 3
    def sp(P): s = cu.splines.new("POLY"); s.points.add(len(P) - 1); s.use_cyclic_u = True; [setattr(s.points[i], "co", (x, y, 0, 1)) for i, (x, y) in enumerate(P)]
    # y runs away from the lock: shaft 0..-.16, throat, head centred at -.345
    cy, rx, ry = -.352, .088, .108; el = [(rx * math.sin(q), cy - ry * math.cos(q)) for q in np.linspace(-2.45, 2.45, 90)]; sp([(-.016, -.165)] + el[::1] + [(.016, -.165)])
    sp([(-.0, -.196), (.030, -.248), (-.030, -.248)])
    for j, (y, xs) in enumerate(((-.436, (-.024, 0, .024)), (-.414, (-.046, -.0155, .0155, .046)), (-.392, (-.060, -.030, 0, .030, .060)))):
        for x in xs: sp([(x + .0072 * math.cos(q), y + .0072 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 20, endpoint=False)])
    o = D.objects.new("key", cu); col.objects.link(o); cu.materials.append(mat); R = Matrix.Translation((at[0], -.075 + deep, at[1])) @ Matrix.Rotation(roll, 4, "Y"); o.matrix_world = R; o.parent = par
    e = cyl(.013, .05, -.175, mat, v=48, b=.002); e.matrix_world = R @ e.matrix_world; e.parent = par
    for y in (-.150, -.138, -.050): c = cyl(.0185, y, y - .007, mat, v=48, b=.0015); c.matrix_world = R @ c.matrix_world; c.parent = par
    if name: text(name, min(.034, .285 / len(name)), None, INK, par=par, M=R @ Matrix.Translation((0, -.290, .0108)), f=FC)
    if num: text(num, .072, None, INK, par=par, M=R @ Matrix.Translation((0, -.345 if name else -.333, .0108)), f=FC)
    return o
REG = dict(rod={}, lamp={}, key={})      # what a film moves
def build(state, open9=0., swing=0., turn=(0., 0.), slide={}, film=None):
    """state = how many bolts are open"""
    hub = D.objects.new("door", None); col.objects.link(hub); g = lambda a, r: (r * math.cos(a), r * math.sin(a))
    # the wall and its frame
    n = 160; bpy.ops.mesh.primitive_plane_add(size=1); bpy.ops.object.delete(); ring(9, 1.245, .02, .8, WALL, 128, .01); ring(1.42, 1.13, -.10, .7, STEEL, b=.018); ring(1.47, 1.40, -.05, .3, DARK, b=.01)
    for i in range(27): a = 2 * math.pi * (i + .5) / 27; cyl(.028, -.10, -.128, CHROME, g(a, 1.345), v=6, b=.004)
    for i in range(-3, 4):
        for z in (-2.35, -1.75, 1.75, 2.35): cyl(.03, .02, -.004, DARK, (i * .5, z), v=32, b=.012)
    for z in (-2.05, 2.05): box((0, .015, z), (9, .02, .012), INK, b=.001)
    f = bpy.ops.mesh.primitive_plane_add(size=16, location=(0, -4, -1.75)); bpy.context.object.data.materials.append(CONC)
    # the door
    cyl(1.115, .45, .0, STEEL, v=192, b=.02, par=hub); ring(1.09, .985, 0, -.045, STEEL, b=.012, par=hub); cyl(.975, 0, -.012, DARK, v=192, par=hub); ring(.60, .565, -.012, -.05, BRASS, b=.008, par=hub)
    # the brass gear, the drum and the lock plate
    T = 72; me = D.meshes.new("gear"); P = []
    for i in range(T): a = 2 * math.pi / T; [P.append((q * math.cos(a * (i + d)), q * math.sin(a * (i + d)))) for q, d in ((.462, -.30), (.500, -.16), (.500, .16), (.462, .30))]
    cu = D.curves.new("gear", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .016; cu.bevel_depth = .003
    def sp(P): s = cu.splines.new("POLY"); s.points.add(len(P) - 1); s.use_cyclic_u = True; [setattr(s.points[i], "co", (x, y, 0, 1)) for i, (x, y) in enumerate(P)]
    sp(P)
    for i in range(9): a = 2 * math.pi * (i + .5) / 9 + math.pi / 2; sp([(.385 * math.cos(a) + .036 * math.cos(q), .385 * math.sin(a) + .036 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 32, endpoint=False)])
    o = REG['gear'] = D.objects.new("gear", cu); col.objects.link(o); cu.materials.append(BRASS); o.matrix_world = Matrix.Translation((0, -.055, 0)) @ Matrix.Rotation(-state * .07, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X"); o.parent = hub
    ring(.335, .27, -.06, -.115, STEEL, b=.008, par=hub); cyl(.275, 0, -.10, DARK, v=160, b=.006, par=hub); ring(.262, .250, -.10, -.106, BRASS, b=.002, par=hub)
    for i in range(12): a = 2 * math.pi * (i + .5) / 12; cyl(.0095, -.115, -.121, CHROME, g(a, .302), v=6, b=.002, par=hub)
    # nine bolts: the ninth at the top
    for i in range(9):
        a = math.pi / 2 - 2 * math.pi * (i + 1) / 9; k = i + 1; op = 1. if k <= state else 0.; op = slide.get(k, op); u = Vector((math.cos(a), 0, math.sin(a))); w = Vector((-math.sin(a), 0, math.cos(a))); y = -.088; nine = k == 9; bm = BRASS if nine else CHROME
        rod = cyl(.040 if not nine else .050, .30, -.30, bm, v=64, b=.006); rod.matrix_world = Matrix.Translation(u * (.895 - .165 * op) + Vector((0, y, 0))) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z"); rod.parent = hub; REG['rod'][k] = (rod, u, a)
        for r, s in ((.665, .055), (.955, .075)): box(u * r + Vector((0, -.062, 0)), (s, .125, .17), STEEL if not nine else DARK, a, .008, hub); [cyl(.011, -.124, -.133, CHROME, tuple((u * r + w * q)[j] for j in (0, 2)), v=6, b=.002, par=hub) for q in (-.068, .068)]
        box(u * 1.19 + Vector((0, -.095, 0)), (.115, .13, .16), DARK, a, .010); cyl(.0, 0, .01, INK, v=8)
        # its plate, and its lamp
        pl = u * .81 + w * -.118; box(pl + Vector((0, -.020, 0)), (.215, .022, .085), BRASS, a, .003, hub); b = a if film or math.cos(a) > -.01 else a + math.pi
        text(f"NIGHT {'ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE'.split()[i]}", .034, pl + Vector((0, -.0316, 0)) + (w * .017 if b == a else w * -.017), a=b, f=FC, par=hub, tr=1.12); text(PAIRS[i] if i < 8 else "?", (min(.0275, .36 / len(PAIRS[i])) if film else .0205) if i < 8 else .040, pl + Vector((0, -.0316, 0)) - (w * .017 if b == a else w * -.017), a=b, f=FC, par=hub, tr=1.08)
        q = u * .81 + w * .105; cyl(.022, -.012, -.030, STEEL, (q[0], q[2]), v=48, b=.003, par=hub); bpy.ops.mesh.primitive_uv_sphere_add(radius=.015, location=(q[0], -.030, q[2]), segments=32, ring_count=16); l = bpy.context.object; m_ = plain(f'lamp{k}', (1, .52, .10), .3, .001) if film else None; REG['lamp'][k] = m_; l.data.materials.append(m_ or (GOLDL if op > .5 else REDL if nine else INK)); l.parent = hub; bpy.ops.object.shade_smooth()
    # two keyholes, two names, two keys
    if film:      # one keyhole, a key for every number that matters, and a blank one
        ring(.060, .030, -.10, -.120, BRASS, 96, .003, hub); cyl(.030, -.099, -.104, INK, (0, 0), v=48, b=.001, par=hub)
        text("URBAN PLAYGROUND", .036, (0, -.1012, .168), GILT, par=hub, ex=.0016, tr=1.1); text("NIGHT NINE", .030, (0, -.1012, .118), GILT, par=hub, ex=.0016, tr=1.15)
        for i, (nm, pt) in enumerate(film): h = REG['key'][i] = D.objects.new(f"key{i}", None); col.objects.link(h); h.parent = hub; key(metal(f"k{i}", *KEYS[i], "none", 9, grime=.32), pt, (0, 0), 0., h, name=nm)
        return hub
    for x, nm, pt, mt, tn in ((-.115, "AAMIR", "189", BRKEY, turn[0]), (.115, "HASSAN", "187", STKEY, turn[1])):
        ring(.052, .030, -.10, -.118, BRASS, 96, .003, hub).location = (x, 0, -.035); cyl(.030, -.099, -.104, INK, (x, -.035), v=48, b=.001, par=hub); text(nm, .050, (x, -.1012, .085), GILT, par=hub, ex=.0016, tr=1.05); text(pt, .058, (x, -.1012, .145), GILT, par=hub, ex=.0016)
        key(mt, pt, (x, -.035), tn, hub)
    if swing: hub.matrix_world = Matrix.Translation((1.2, .1, 0)) @ Matrix.Rotation(swing, 4, "Z") @ Matrix.Translation((-1.2, -.1, 0))
    return hub
def lookat(f, up): f = f.normalized(); x = f.cross(up).normalized(); y = x.cross(f); return Matrix((x, y, -f)).transposed().to_euler()
def cam(p, t, lens, foc=None, fs=2.8, up=None):
    c = D.cameras.new("c"); o = D.objects.new("c", c); col.objects.link(o); o.location = p; o.rotation_euler = (lookat(Vector(t) - Vector(p), up or Vector((0, 0, 1)))); c.lens = lens; c.sensor_width = 24; c.sensor_fit = "HORIZONTAL"; c.dof.use_dof = foc is not None
    if foc is not None: c.dof.focus_distance = (Vector(foc) - Vector(p)).length; c.dof.aperture_fstop = fs; c.dof.aperture_blades = 7
    S.camera = o; c.clip_start = .01
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.max_bounces = 7; S.cycles.sample_clamp_indirect = 6; S.render.resolution_x, S.render.resolution_y = W, W * 16 // 9; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.render.image_settings.file_format = "PNG"; S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("TH", 4))
wd = D.worlds.new("w"); S.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (.10, .13, .22, 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .05
WARM, COOL, PINK = (1, .66, .34), (.45, .62, 1), (1, .16, .38)
for k in SHOTS:
    for o in list(D.objects): D.objects.remove(o)
    if k == 1:
        build(8); light((-2.4, -2.4, 3.2), (0, 0, .2), 1.6, 420, WARM); light((3.0, -1.5, .6), (0, 0, 0), .5, 170, COOL, 3.6); light((-3.0, -1.3, -1.0), (0, 0, -.4), .35, 80, PINK, 3); light((0, -5, 4.5), (0, 0, 0), 4, 160, COOL); light((0, -1.1, 1.75), (0, 0, .75), .3, 9, (1, .06, .05)); cam((-.55, -4.75, -.95), (0, 0, -.02), 40, (0, -.1, 0), 5.6)
    if k == 2:
        build(3, slide={4: .45}); a = math.pi / 2 - 2 * math.pi * 4 / 9; u = Vector((math.cos(a), 0, math.sin(a))); w = Vector((-math.sin(a), 0, math.cos(a))); P = u * .82 + w * -.075; q = math.radians(28); up = w * math.cos(q) + u * -math.sin(q); V = lambda i, j, y: P + u * i + w * j + Vector((0, y, 0))
        light(V(-.7, .5, -.8), P, .4, 17, WARM); light(V(.9, .4, -.3), P, .12, 9, COOL, .9); light(V(.2, -.9, -.45), P, .15, 5, PINK, .6); light(V(.26, .06, -1.15), V(0, -.05, 0), .75, 11, (1, .8, .55)); cam(V(-.17, -.26, -.60), V(.02, -.01, 0), 32, V(0, -.05, -.04), 4., up=up)
    if k == 3:
        build(8, turn=(.10, -.06)); light((-1.0, -1.0, 1.5), (0, -.25, 0), .7, 30, WARM); light((1.4, -.7, .4), (0, -.2, 0), .15, 16, COOL, 1.4); light((-.9, -1.3, -.3), (0, -.3, -.05), .2, 6, PINK, .8); light((0, -.9, 1.7), (0, -.4, 0), .9, 10, WARM); light((0, -.9, -.35), (0, -.1, .12), .5, 5, WARM); cam((0.0, -1.0, .74), (0, -.20, .055), 33, (0, -.33, -.02), 9.)
    if k == 4:
        build(9, slide={9: 1.}, swing=math.radians(-34), turn=(1.57, 1.57)); light((-.7, 1.1, .2), (-.9, -3, -.6), 1.7, 1500, (1, .56, .16)); bpy.ops.mesh.primitive_plane_add(size=5, location=(0, 2.4, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(GLOW); light((2.6, -2.6, 2.4), (.4, -.4, 0), 1.2, 160, COOL); light((-1.6, -3.6, 1.8), (.3, -.5, 0), 1.2, 90, WARM); cam((-.55, -4.9, -.95), (0, 0, -.05), 38, (.1, -.6, 0), 5.6)
    S.render.filepath = f"{OUT}/vault-{k}.png"; bpy.ops.render.render(write_still=True); print("shot", k, flush=True)
