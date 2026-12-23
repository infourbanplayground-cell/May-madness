"""HEADLINERS night 3, HIP-HOP IS A BOOMBOX (owner's pick, 23 Dec, over the beat machine). Same studio as ops/headliners-post-sets.py.
  $S/bv/bin/python ops/headliners-boombox.py <name> <dir> [samples] [scale%]
plates 416 x 740: bbox (tables) ybox (knockout) kbox (kiosk) close (behind sleeves) wall     sprites: win winw winx speaker ledg ledy ledr ledoff keyr keyc keyk"""
import sys
me_ = __file__; __file__ = __file__.replace("headliners-boombox", "headliners-post-sets"); src0 = open(__file__).read()
src0 = src0.replace('SPR = {', 'SPR = {"win": (180, 170), "winw": (184, 86), "winx": (376, 110), "speaker": (120, 120), "ledg": (12, 16), "ledy": (12, 16), "ledr": (12, 16), "ledoff": (12, 16), "keyr": (140, 74), "keyc": (140, 74), "keyk": (140, 74), ', 1)
exec(src0[:src0.index('if what == "strip":')])
def ball(x, y, z, r, m, s=(1, 1, 1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=48, ring_count=24); q = bpy.context.object; q.scale = s; q.data.materials.append(m); bpy.ops.object.shade_smooth(); return q
def lathe(cx, cy, prof, m, n=180):
    v = [(cx + r * math.cos(a), cy + r * math.sin(a), z) for r, z in prof for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new("l"); me.from_pydata(v, [], [q[::-1] for q in f]); me.polygons.foreach_set("use_smooth", [True] * len(f)); o = bpy.data.objects.new("l", me); sc.collection.objects.link(o); me.materials.append(m); return o
red = rough(new("#C3121C", .28, 0, .9), 40, .18, .34, .04); blk = rough(new("#141315", .5), 90, .38, .62, .2); gl = new("#0C0B0D", .12, 0, 1); yel = rough(new("#F0A400", .3, 0, .9), 40, .2, .36, .04)
cone = rough(new("#1B1A1C", .7), 60, .5, .8, .3); rub = new("#0B0B0C", .55, 0, .2)
def wall(col="#E8A21C", c2="#C97F12"): pb(-60, -60, 536, 860, -1.6, -1.4, two(rough(new(col, .85), 14, .7, .95, .5, .05), c2, .5, .35, .75), .1)
def studio(k=1):
    # chrome is only as good as what it reflects: a bright ceiling, a dark ring of room, a pale horizon
    T = w.node_tree; g = T.nodes.new("ShaderNodeTexCoord"); s = T.nodes.new("ShaderNodeSeparateXYZ"); r = T.nodes.new("ShaderNodeValToRGB"); T.links.new(g.outputs["Generated"], s.inputs[0]); T.links.new(s.outputs["Z"], r.inputs[0]); T.links.new(r.outputs[0], bg.inputs[0]); E = r.color_ramp.elements; E[0].position = 0; E[0].color = (.5, .45, .4, 1); E[1].position = 1; E[1].color = (1.5, 1.45, 1.4, 1)
    for p, c in ((.3, 1.3), (.42, .1), (.72, .08), (.86, .9)): e = E.new(p); e.color = (c, c * .97, c * .94, 1)
    room(key=(-9, 12, 12), e=4300 * k, size=2.4, fill=.3); light("AREA", (0, 21, 16), (0, 0, 0), 900 * k, (1, 1, 1), shape="RECTANGLE", size=14, size_y=1.4)
def handle(y, x0=52, x1=364, down=86):
    tube([(X(x0), Y(down), .1), (X(x0), Y(y + 12), .1), (X(x0 + 12), Y(y), .1), (X(x1 - 12), Y(y), .1), (X(x1), Y(y + 12), .1), (X(x1), Y(down), .1)], .17, chrome, False); rod((X(x0 + 40), Y(y), .1), (X(x1 - 40), Y(y), .1), .26, blk); [rod((X(x), Y(y), .1), (X(x + 5), Y(y), .1), .3, chrome) for x in (x0 + 35, x1 - 40)]
def speaker(sx, sy, k=1., cap=None):       # k scales it; cap = a flat printed centre instead of the chrome dome
    x, y = X(sx), Y(sy); s = lambda pr: [(r * k, z) for r, z in pr]
    lathe(x, y, s([(2.14, .1), (2.14, .5)] + [(1.98 + .16 * math.cos(u), .5 + .16 * math.sin(u)) for u in np.linspace(0, math.pi, 12)] + [(1.8, .3)]), chrome); lathe(x, y, s([(1.62 + .2 * math.cos(u), .5 + .17 * math.sin(u)) for u in np.linspace(-.6, math.pi + .3, 24)]), rub)
    lathe(x, y, s([(r, .17 + .36 * (r / 1.45) ** 1.5 + .016 * math.sin(r * 30)) for r in np.linspace(1.46, .1, 60)]), cone)
    if cap: disc(x, y, cap * k + .06, .2, .5, chrome, None, 128); disc(x, y, cap * k, .3, .56, red, None, 128)
    else: ball(x, y, .16, .56 * k, chrome, (1, 1, .55))
    [disc(x + 1.97 * k * math.cos(a), y + 1.97 * k * math.sin(a), .06, .6, .7, steel, None, 6) for a in np.linspace(.4, 2 * math.pi + .4, 8, endpoint=False)]
def knob(sx, sy, r, m=red): disc(X(sx), Y(sy), r + .07, .1, .2, blk); lathe(X(sx), Y(sy), [(r, .15), (r, .5)] + [(r * math.cos(u), .5 + .16 * math.sin(u)) for u in np.linspace(0, math.pi / 2 - .02, 14)], chrome); box(X(sx), Y(sy) + r * .6, .06, r * .5, .55, .67, m, .01)
def dial(x, y, w_, h_): pb(x, y, w_, h_, .1, .28, chrome, .3, .06); pb(x + 6, y + 6, w_ - 12, h_ - 12, .2, .31, new("#FF7A00", .3, 0, .8, .5), .2, .02)
if what == "win": pb(3, 3, W - 7, H - 7, 0, .16, chrome, .26, .05); pb(7.5, 7.5, W - 16, H - 16, .1, .185, gl, .2, .02); room(e=2600)
elif what in ("winw", "winx"): pb(3, 3, W - 7, H - 7, 0, .16, chrome, .24, .05); pb(7, 7, W - 15, H - 15, .1, .185, gl, .18, .02); room(e=2600)
elif what == "speaker": speaker(60, 58, .62); studio(.7)
elif what.startswith("led"): k = what[3:]; on = k != "off"; pb(1.5, 1.5, 9, 13, 0, .08, new({"g": "#08B81E", "y": "#FF9A00", "r": "#FF0E04"}.get(k, "#2A2628"), .3, 0, .6, .75 if on else 0), .05, .03); room(e=2600)
elif what.startswith("key"): m = {"r": red, "c": rough(new("#EFE3CC", .4, 0, .4), 60, .3, .5, .05), "k": blk}[what[3]]; pb(4, 4, W - 9, H - 9, 0, .1, chrome, .24, .05); pb(8, 8, W - 17, H - 17, .06, .42, m, .16, .1); studio(.62)
elif what == "wall": wall(); studio()
elif what == "bbox":
    wall(); handle(22); pb(8, 58, 400, 674, -1.3, 0, chrome, .62, .12); pb(12, 62, 392, 666, -.4, .16, red, .56, .12); dial(24, 76, 368, 66); [speaker(x, 590) for x in (102, 314)]; [knob(208, y, .36) for y in (536, 582, 628)]
    [pb(116 + i * 26, 686, 24, 26, .12, .4, blk if i != 2 else rough(new("#EFE3CC", .4), 60, .3, .5, .05), .06, .06) for i in range(5)]; tube([(X(330), Y(66), -.2), (X(420), Y(-30), .1)], .05, chrome, False); studio()
elif what == "ybox":
    wall("#B3121C", "#7E0A14"); pb(6, 6, 404, 728, -1.3, 0, chrome, .62, .12); pb(10, 10, 396, 720, -.4, .16, yel, .56, .12); speaker(208, 604, 1.12, 1.26)
    for x in (60, 356): speaker(x, 562, .4); knob(x, 634, .36)
    studio()
elif what == "kbox": wall(); handle(9, 60, 356, 30); pb(3, 25, 410, 800, -1.3, 0, chrome, .5, .1); pb(6, 28, 404, 800, -.4, .16, red, .45, .1); studio()
elif what == "close": pb(-80, -80, 600, 900, -.4, .16, red, .3, .1); speaker(330, 150, 2.6); speaker(40, 640, 2.6); [knob(x, 392, .62) for x in (120, 208, 296)]; studio(.75)
sc.render.filepath = dst; bpy.ops.render.render(write_still=True)
