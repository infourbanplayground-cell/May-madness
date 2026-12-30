"""The season's closing carousel, THE VAULT WALL: seven slides (1080x1350), one wall of deposit boxes, every swipe moves along it. The boxes are left see-through; ops/heist-carousel.py puts the paintings, names and points in once the final is played.
python3 ops/heist-carousel3d.py <work> <out dir>   PART=i/n TH=1 W=1080 SPP=48 ; writes s0..s6.png and map.json (no player is in the 3D, so it never needs rendering again)
0 cover, a door just open | 1 third | 2 second | 3 champion, gold | 4 the final table | 5 the nine nights' champions | 6 thank you, and a shut box with the next date on it"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = sys.argv[2]
exec(compile(open(HERE + "/heist-vault3d.py").read(), "vault3d", "exec"))
from bpy_extras.object_utils import world_to_camera_view
SW = 2.28; HH = SW * 1350 / 1080 / 2; FR = .075
def mats(g): return (metal(f"b{g}", (.86, .58, .24) if g else (.30, .31, .345), .30, "x", 1.1, grime=.35), metal(f"d{g}", (.92, .62, .24) if g else (.52, .53, .57), .24, "x", 1.6, grime=.30))
SIL, GLD = mats(0), mats(1); PLATE = metal("plateb", (.93, .64, .28), .30, "x", 2.2, grime=.20); INN = metal("inn", (.40, .30, .20), .42, "z", 2.); MP = [dict(pics=[], plates=[]) for _ in range(7)]
def plate(s, x, z, w, h, key, rim=True):
    X = s * SW + x
    if rim: box((X, -.045, z), (w + .07, .05, h + .07), SIL[0], 0, .010)
    box((X, -.075, z), (w, .03, h), PLATE, 0, .008); [cyl(.012 if h < .3 else .02, -.09, -.10, CHROME, (X + sx * (w / 2 - (.04 if h < .3 else .06)), z), v=6, b=.003) for sx in (-1, 1)]; MP[s]["plates"].append(dict(key=key, w=w, h=h, x=X, z=z))
def hole(s, x, z, w, h, key, M=SIL, glow=26, fr=FR):
    X = s * SW + x
    for dx, ww, dz, hh in ((0, w + 2 * fr, h / 2 + fr / 2, fr), (0, w + 2 * fr, -h / 2 - fr / 2, fr), (-w / 2 - fr / 2, fr, 0, h), (w / 2 + fr / 2, fr, 0, h)): box((X + dx, -.035, z + dz), (ww, .13, hh), M[0], 0, .012)
    dp = min(.5, w * .55)
    for dx, ww, dz, hh in ((0, w, h / 2 + .02, .04), (0, w, -h / 2 - .02, .04), (-w / 2 - .02, .04, 0, h), (w / 2 + .02, .04, 0, h)): box((X + dx, .02 + dp / 2, z + dz), (ww, dp, hh), INN if M is SIL else GLD[1], 0, .003)
    a = light((X, dp * .6, z + h / 2 - .03), (X, 0, z - h / 2), w * .5, glow * .05 * w, (1, .70, .36), .2); a.visible_camera = False; b = light((X, dp * .85, z), (X, -3, z - .1), w * .8, glow * w * h * .55, (1, .60, .26), h * .8); b.visible_camera = False
    MP[s]["pics"].append(dict(key=key, w=w, h=h, x=X, z=z, y=dp)); HOLES.append((X, z, w + 2 * fr - .01, h + 2 * fr - .01))
def door(X, z, w, h, M, deg):
    e = D.objects.new("hinge", None); col.objects.link(e); e.location = (X - w / 2 + .012, -.045, z); e.rotation_euler = (0, 0, -math.radians(deg))
    def on(o, x, y, zz): o.parent = e; o.matrix_parent_inverse = Matrix.Identity(4); m = o.matrix_basis.copy(); m.translation = (x + w / 2 - .012, y, zz); o.matrix_basis = m
    for s, y, m in (((w - .03, .07, h - .03), 0, M[1]), ((w - .22, .02, h - .22), -.04, M[0]), ((w - .28, .02, h - .28), -.046, M[1])): on(box((0, 0, 0), s, m, 0, .012), 0, y, 0)
    for sx in (-1, 1):
        for sz in (-1, 1): on(cyl(.022, 0, -.014, CHROME, v=6, b=.003), sx * (w / 2 - .075), -.040, sz * (h / 2 - .075))
    q = min(w, h)
    on(cyl(q * .235, 0, -.05, CHROME, v=96, b=.010), 0, -.06, .06); on(cyl(q * .20, 0, -.03, GLD[1], v=96, b=.008), 0, -.11, .06); on(cyl(q * .05, 0, -.05, CHROME, v=48, b=.006), 0, -.13, .06)
    for k in range(3): o = box((0, 0, 0), (q * .56, .035, .045), CHROME, 0, .012); o.matrix_basis = o.matrix_basis @ Matrix.Rotation(k * math.pi / 3 + .3, 4, "Y"); on(o, 0, -.15, .06)
HOLES = []
hole(0, 0, -.13, 1.30, 1.02, "glow", glow=60); door(0, -.13, 1.30, 1.02, SIL, 63); plate(0, 0, -1.10, 1.80, .30, "head")
for s, k in ((1, "3"), (2, "2"), (3, "1")): M = GLD if s == 3 else SIL; hole(s, 0, .30, 1.44, 1.80, "p" + k, M, 34 if s == 3 else 24); plate(s, 0, -.90, 1.72, .24, "n" + k); plate(s, 0, -1.19, 1.40 if s == 3 else 1.05, .13, "q" + k, False)
plate(4, 0, 1.13, 1.80, .26, "table"); [plate(4, 0, .845 - i * .222, 1.90, .172, f"t{i + 1}", False) for i in range(10)]
plate(5, 0, 1.22, 1.80, .16, "nights", False)
for i in range(9): x, z = (i % 3 - 1) * .70, .74 - (i // 3) * .82; hole(5, x, z, .54, .60, f"e{i + 1}", GLD if i == 8 else SIL, 18, .042); plate(5, x, z - .385, .60, .085, f"en{i + 1}", False)
plate(6, 0, .80, 1.80, .52, "thanks"); door(6 * SW, -.30, 1.50, .98, SIL, 0); [box((6 * SW + dx, -.035, -.30 + dz), (ww, .13, hh), SIL[0], 0, .012) for dx, ww, dz, hh in ((0, 1.65, .5275, .075), (0, 1.65, -.5275, .075), (-.7875, .075, 0, .98), (.7875, .075, 0, .98))]; plate(6, 0, -1.10, 1.60, .22, "next")
# the wall: one long flat sheet with the openings cut out of it, and two brass rails that run through every slide
x0, x1 = -SW * 1.5, SW * 7.5
for s in range(-1, 8):
    hs = sorted([h for h in HOLES if abs(h[0] - s * SW) < SW / 2]); xs = sorted({s * SW - SW / 2, s * SW + SW / 2} | {round(h[0] + e * h[2] / 2, 4) for h in hs for e in (-1, 1)})
    for a, b in zip(xs, xs[1:]):
        c = sorted([(h[1] - h[3] / 2, h[1] + h[3] / 2) for h in hs if abs(h[0] - (a + b) / 2) < h[2] / 2 - .001]); z = -2.2
        for lo, hi in c + [(2.2, 2.2)]:
            if lo > z: box(((a + b) / 2, .02, (z + lo) / 2), (b - a, .10, lo - z), WALL, 0, 0)
            z = hi
for z in (1.385, -1.385): box(((x0 + x1) / 2, -.034, z), (x1 - x0, .012, .022), PLATE, 0, .002)
for s in range(-1, 8):
    X = s * SW
    light((X - 1.14, -3.0, 1.9), (X, 0, 0), 1.2, 40, WARM); light((X + 1.14, -2.2, -.6), (X, 0, -.2), .8, 20, COOL, 2.0); light((X - 1.14, -1.7, -1.5), (X, 0, -1), .5, 13, PINK, 1.4); light((X, -5.2, 2.2), (X, 0, 0), 2.6, 15, (.96, .93, .9))
for o in [o for o in S.objects if o.type == "LIGHT" and o.data.energy > 11 and o.location.y < -1]: o.visible_glossy = True
cam((0, -4.35, 0), (0, 0, 0), 24 * 4.35 / SW); C = S.camera; C.data.clip_end = 40; S.render.resolution_x, S.render.resolution_y = W, W * 5 // 4; S.render.resolution_percentage = 100
S.cycles.max_bounces = 5; S.cycles.light_sampling_threshold = .02; S.render.film_transparent = True; S.render.image_settings.color_mode = "RGBA"; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .02; S.render.use_persistent_data = False; wd.node_tree.nodes["Background"].inputs[1].default_value = .10; os.makedirs(OUTD, exist_ok=True)
def quad(p, y, e=0.):
    r = []
    for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)): q = world_to_camera_view(S, C, Vector((p["x"] + sx * (p["w"] / 2 + e), y, p["z"] + sz * (p["h"] / 2 + e)))); r.append([round(q.x * 1080, 2), round((1 - q.y) * 1350, 2)])
    return r
for s in range(7):
    C.location.x = s * SW; bpy.context.view_layer.update()
    for p in MP[s]["pics"]: p["q"] = quad(p, p["y"], .03)
    for p in MP[s]["plates"]: p["q"] = quad(p, -.0905)
json.dump(MP, open(f"{OUTD}/map.json", "w")); i, n = map(int, os.environ.get("PART", "0/1").split("/")); ONLY = [int(v) for v in os.environ.get("ONLY", "0,1,2,3,4,5,6").split(",")]
for s in ONLY[i::n]: C.location.x = s * SW; S.render.filepath = f"{OUTD}/s{s}.png"; bpy.ops.render.render(write_still=True); print("slide", s, flush=True)
