"""HEADLINERS, night 1 (Rock): a street wall being papered with gig posters. ONE set of pictures for every group and semi: the names and faces go in
afterwards (headliners-wall.py), so on the night a film takes a minute or two.
  PH=<wall textures + room.hdr> OUT=<dir> MODE=group|semi W=648 SPP=12 python3.13 ops/headliners-wall3d.py 0 999 [step]
Writes  l%04d.exr = the light on blank white posters, and  u%04d_<k>.exr = which poster and which point of it each pixel shows (k = 3 moments a frame, for motion blur)."""
import bpy, sys, os, math, numpy as np
from mathutils import Vector, Euler, Matrix
E = os.environ.get; MODE = E("MODE", "group"); OUT = E("OUT", "/tmp/wall"); PH = E("PH"); W = int(E("W", 648)); SPP = int(E("SPP", 12)); PW = int(E("PW", 1080)); FPS = 24; B = 60 / 96.
NX, NY = 90, 140; SUB = 3
ss = lambda t: t * t * (3 - 2 * t); cl = lambda v: min(1., max(0., v)); bk = lambda t, a, b: cl((t - a) / (b - a)); so = lambda t: 1 - (1 - t) ** 3

def fbm(n, m, seed, base=3, octs=5):
    r = np.random.default_rng(seed); out = np.zeros((m, n)); a = 1.
    for o in range(octs):
        k = base * 2 ** o; g = r.random((k + 3, k + 3)); y = np.linspace(0, k, m); x = np.linspace(0, k, n); yi, xi = y.astype(int), x.astype(int); fy, fx = ss(y - yi)[:, None], ss(x - xi)[None]
        out += a * ((g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx) * (1 - fy) + (g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xi + 1] * fx) * fy - .5); a *= .5
    return out
def roll(P, o, n, r, grow=.012):
    """everything past the line (through o, direction n) is rolled up on a tube of radius r, towards the camera"""
    d = (P[:, 0] - o[0]) * n[0] + (P[:, 1] - o[1]) * n[1]; k = d > 0; a = d / r; rr = r + grow * a; Q = P.copy()
    s = np.sin(a) * rr - d; Q[:, 0] += np.where(k, s * n[0], 0); Q[:, 1] += np.where(k, s * n[1], 0); Q[:, 2] += np.where(k, rr * (1 - np.cos(a)), 0); return Q

class Poster:
    def __init__(s, idx, x, y, w, h, rot=0., z=.012, seed=1, keep=None, nx=NX, ny=NY):
        s.i, s.x, s.y, s.w, s.h, s.rot, s.z = idx, x, y, w, h, rot, z; u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); s.uv = np.stack([u.ravel(), v.ravel()], 1)
        s.P0 = np.stack([(s.uv[:, 0] - .5) * w, (s.uv[:, 1] - .5) * h, np.zeros(nx * ny)], 1); wr = fbm(nx, ny, seed); rid = 1 - np.abs(fbm(nx, ny, seed + 50, 2, 4)) * 5
        s.wr = (.030 * wr + .016 * np.clip(rid, 0, 1) ** 6).ravel(); s.wr -= s.wr.min()
        I = np.arange(nx * ny).reshape(ny, nx); f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
        if keep is not None: f = f[keep(s.uv[f].mean(1))]
        me = bpy.data.meshes.new(f"p{idx}"); me.from_pydata([tuple(p) for p in s.P0], [], f.tolist()); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); l = me.uv_layers.new(name="UVMap"); vi = np.empty(len(f) * 4, int); me.loops.foreach_get("vertex_index", vi); l.data.foreach_set("uv", s.uv[vi].ravel())
        s.o = bpy.data.objects.new(f"p{idx}", me); bpy.context.collection.objects.link(s.o); me.materials.append(paper(idx)); s.o.location = (x, y, z); s.o.rotation_euler = (0, 0, rot)
    def set(s, P): s.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); s.o.data.update()
    def paste(s, t, T, dur=.24):
        """rolled down the wall and flat at T, with a little shiver of the paper after the slap"""
        if t < T - dur - .10: s.o.hide_render = True; return
        s.o.hide_render = False; k = bk(t, T - dur, T); q = k ** 1.35; edge = s.h / 2 - .10 - q * (s.h + .06); P = s.P0.copy(); j = t - T; P[:, 2] += s.wr * (1 + (1.6 * math.exp(-j * 9) if j > 0 else 1.6)); jit = math.exp(-j * 11) * math.sin(j * 46) * .035 if j > 0 else 0
        P[:, 2] += jit * np.clip(.5 - s.uv[:, 1], 0, 1) * 2; P = roll(P, (0, edge + .05 * (1 - q)), (.05 * (1 - k), -1), .16 - .05 * k) if k < 1 else P
        if k <= 0: P[:, 2] += .5 * (1 - bk(t, T - dur - .10, T - dur))
        s.set(P)

MODEV = []
def paper(idx):
    m = bpy.data.materials.new(f"m{idx}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); v = N.new("ShaderNodeValue"); MODEV.append(v.outputs[0])
    p = N.new("ShaderNodeBsdfPrincipled"); p.inputs["Base Color"].default_value = (.82, .82, .82, 1); p.inputs["Roughness"].default_value = .72; p.inputs["Specular IOR Level"].default_value = .25
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 7; n.inputs["Detail"].default_value = 9; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["UV"], n.inputs["Vector"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .22; b.inputs["Distance"].default_value = .03; L.new(n.outputs["Fac"], b.inputs["Height"]); L.new(b.outputs["Normal"], p.inputs["Normal"])
    e = N.new("ShaderNodeEmission"); c = N.new("ShaderNodeCombineXYZ"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sx.inputs[0]); L.new(sx.outputs[0], c.inputs[0]); L.new(sx.outputs[1], c.inputs[1]); g = N.new("ShaderNodeNewGeometry"); ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = .5; ma.inputs[2].default_value = idx; L.new(g.outputs["Backfacing"], ma.inputs[0]); L.new(ma.outputs[0], c.inputs[2]); L.new(c.outputs[0], e.inputs[0])
    L.new(v.outputs[0], mx.inputs[0]); L.new(p.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
def wall():
    bpy.ops.mesh.primitive_plane_add(size=1); w = bpy.context.object; w.scale = (24, 24, 1); m = bpy.data.materials.new("wall"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; o = N["Material Output"]; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4, 4, 4); mp.inputs["Location"].default_value = (.13, .31, 0); L.new(tc.outputs["UV"], mp.inputs[0])
    def im(f, raw=True): i = N.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(PH + "/wall_" + f + ".jpg"); i.image.colorspace_settings.name = "Non-Color" if raw else "sRGB"; L.new(mp.outputs[0], i.inputs[0]); return i.outputs[0]
    L.new(im("diff", False), p.inputs["Base Color"]); L.new(im("rough"), p.inputs["Roughness"]); nm = N.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = 1.6; L.new(im("nor_gl"), nm.inputs[1]); L.new(nm.outputs[0], p.inputs["Normal"])
    v = N.new("ShaderNodeValue"); MODEV.append(v.outputs[0]); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (0, 0, 0, 1); mx = N.new("ShaderNodeMixShader"); L.new(v.outputs[0], mx.inputs[0]); L.new(p.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); w.data.materials.append(m)

if MODE == "group":
    DUR = 14 * B; SL = [1 * B, 3 * B, 5 * B, 7 * B]; TAG = 8.75 * B; XY = [(-1.09, 1.56), (1.09, 1.60), (1.07, -1.55), (-1.10, -1.59)]
else:
    DUR = 13 * B; SL = [1 * B]; TEAR = 5 * B; TAG = 7.5 * B
N_ = round(DUR * FPS)
JAG = np.interp(np.linspace(0, 1, 91), np.linspace(0, 1, 23), np.random.default_rng(4).uniform(-.018, .018, 23)) + np.random.default_rng(9).uniform(-.005, .005, 91)
tear = lambda u: .515 + .045 * (u - .5) + np.interp(u, np.linspace(0, 1, 91), JAG)

def cam(t):
    """(where it looks, how far, lean) — a hand-held walk along the wall"""
    if MODE == "group":
        K = [(0, XY[0], 3.35)] + [(SL[i] + .62 * B, XY[i], 3.30) for i in range(4)]; P = [(0., (-1.09, 2.0), 3.7), (SL[0], XY[0], 3.42), (SL[0] + 1.05 * B, (-1.05, 1.52), 3.30)]
        for i in (1, 2, 3): P += [(SL[i] - .12, XY[i], 3.42), (SL[i] + 1.05 * B, (XY[i][0] * .97, XY[i][1] * .97), 3.30)]
        P += [(SL[3] + 2.5 * B, (0, .40), 6.95), (DUR, (0, .38), 6.80)]
    else:
        P = [(0., (0, .9), 3.9), (SL[0], (0, .16), 3.75), (TEAR - .1, (0, .08), 3.50), (TEAR + 1.1 * B, (0, -.20), 3.62), (DUR, (0, -.20), 3.80)]
    for (a, p, d), (b, q, e) in zip(P, P[1:]):
        if t <= b: k = ss(bk(t, a, b)); return p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, d + (e - d) * k + (.16 * math.sin(math.pi * k) if abs(p[0] - q[0]) + abs(p[1] - q[1]) > 1 else 0)
    return P[-1][1] + (P[-1][2],)

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; os.makedirs(OUT, exist_ok=True); wall()
    if MODE == "group":
        PO = [Poster(i + 1, x, y, 2.0, 3.0, r, .012, 11 + i) for i, ((x, y), r) in enumerate(zip(XY, (.012, -.017, .010, -.012)))]; TG = Poster(5, 0, 3.50, 3.5, .74, .028, .10, 31, None, 90, 30)
    else:
        BK = Poster(2, 0, 0, 2.05, 3.075, -.006, .012, 21); UP = Poster(1, 0, 0, 2.05, 3.075, .006, .055, 22, lambda c: c[:, 1] > tear(c[:, 0]), 91, 280); LO = Poster(3, 0, 0, 2.05, 3.075, .006, .055, 22, lambda c: c[:, 1] <= tear(c[:, 0]), 91, 280); TG = Poster(5, .02, -1.70, 1.90, .35, .022, .09, 31, None, 90, 30)
    s = bpy.data.lights.new("sun", "SUN"); s.energy = 5.2; s.angle = .012; s.color = (1, .93, .84); so_ = bpy.data.objects.new("sun", s); sc.collection.objects.link(so_); so_.rotation_euler = Euler((math.radians(-38), math.radians(-52), 0))
    for i, (x, y, w, h, r) in enumerate([(-5.6, 5.4, .16, 9, .5), (-6.6, 3.1, .10, 9, .62), (-4.4, 7.2, .07, 8, .35)]):      # shadows of cables and a pole across the wall
        bpy.ops.mesh.primitive_cylinder_add(radius=w / 2, depth=h * 2, location=(x, y, 3.4), rotation=(math.pi / 2, 0, r)); bpy.context.object.visible_camera = False
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(PH + "/room.hdr"); nt.links.new(e.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = .55
    c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = "HORIZONTAL"; c.lens = 52
    sc.render.engine = "CYCLES"; cy = sc.cycles; cy.max_bounces = 3; cy.use_denoising = True; sc.render.image_settings.file_format = "OPEN_EXR"; sc.view_settings.view_transform = "Raw"; sc.render.use_persistent_data = False
    rn = np.random.default_rng(2); PHI = rn.uniform(0, 6.28, 12); w_ = lambda t, i, f: math.sin(t * f + PHI[i]) * .6 + math.sin(t * f * 2.3 + PHI[i + 6]) * .4
    def pose(t):
        x, y, d = cam(t); hit = sum(math.exp(-(t - a) * 13) * math.cos((t - a) * 40) for a in SL + ([TEAR + .30] if MODE == "semi" else []) + [TAG] if t > a); lx = .16 * d * math.sin(t * .33 - .9); co.location = (x + lx + .012 * w_(t, 0, 2.1), y - .10 * d + .014 * w_(t, 1, 1.7) + .02 * hit, d); v = Vector((x + .010 * w_(t, 2, 2.6), y + .012 * hit, 0)) - co.location; z_ = -v.normalized(); x_ = Vector((0, 1, 0)).cross(z_).normalized(); co.rotation_euler = Matrix((x_, z_.cross(x_), z_)).transposed().to_euler(); co.rotation_euler.rotate_axis("Z", .008 * w_(t, 3, 1.3) + .006 * hit)
        TG.paste(t, TAG, .16)
        if MODE == "group":
            for p, T in zip(PO, SL): p.paste(t, T)
        else:
            BK.o.hide_render = t < SL[0] + .1; BK.set(BK.P0 + np.stack([BK.wr * 0, BK.wr * 0, BK.wr], 1)); UP.paste(t, SL[0], .26); LO.paste(t, SL[0], .26)
            if t > TEAR:      # it starts at the right-hand corner, rips across along the jagged line, hangs a moment and drops
                k = bk(t, TEAR, TEAR + .42); q = ss(k); n = np.array([math.cos(.55 - .25 * q), math.sin(.55 - .25 * q)]); n /= np.linalg.norm(n); far = 1.02 * n[0] + .2; P = LO.P0.copy(); P[:, 2] += LO.wr; line = far + .75 - q * (far * 2 + 1.7); P = roll(P, (n[0] * line, n[1] * line - .2), n, .30, .02); f = max(0, t - TEAR - .34); P[:, 1] -= 9.8 * f * f * .9; P[:, 0] -= 1.6 * f; P[:, 2] += .9 * f; LO.set(P); LO.o.hide_render = t > TEAR + 1.3
    a, b = int(sys.argv[1]), int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    for n in range(a, min(b, N_), st):
        f = f"{OUT}/l{n:04d}.exr"
        if not os.path.exists(f):
            sc.render.image_settings.color_depth = "16"; pose(n / FPS); [setattr(v, "default_value", 0) for v in MODEV]; cy.samples = SPP; cy.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = W, W * 16 // 9; cy.pixel_filter_type = "BLACKMAN_HARRIS"; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
        for k in range(SUB):
            f = f"{OUT}/u{n:04d}_{k}.exr"
            if os.path.exists(f): continue
            sc.render.image_settings.color_depth = "32"; pose(n / FPS + (k - 1) / SUB * .5 / FPS); [setattr(v, "default_value", 1) for v in MODEV]; cy.samples = 1; cy.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = PW, PW * 16 // 9; cy.pixel_filter_type = "BOX"; cy.filter_width = .01; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
