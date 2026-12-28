#!/usr/bin/env python3
"""The tower of sixteen windows (EP.08's quarter-final film). Two plates, straight on: `a` = the night with every window dark, `l` = only the
light the windows throw. Film units are px: x -540..1620, y -900..3900 (roof at 0); window w of row r: x 50/550 + 480, y 170 + 440 r, 480 x 300.
  python3 ops/heist-tower3d.py <dir> <a|l> [scale]"""
import bpy, math, random, sys
D, KIND = sys.argv[1], sys.argv[2]; SC = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; random.seed(8)
V = lambda x, y, z=0: (x / 100, z, -y / 100)                                          # film px -> world (camera looks along +y)
def mat(n, c, r=.8, m=0, em=None, bump=0, stain=False):
    M = bpy.data.materials.new(n); M.use_nodes = True; t = M.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m
    if em: b.inputs["Emission Color"].default_value = (*em[0], 1); b.inputs["Emission Strength"].default_value = em[1]
    if bump:
        co = t.nodes.new("ShaderNodeTexCoord"); a = t.nodes.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 9; a.inputs["Detail"].default_value = 12; t.links.new(co.outputs["Object"], a.inputs["Vector"])
        u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .06; t.links.new(a.outputs["Fac"], u.inputs["Height"]); t.links.new(u.outputs["Normal"], b.inputs["Normal"])
        if stain:
            mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.3, 1, .16); t.links.new(co.outputs["Object"], mp.inputs["Vector"]); q = t.nodes.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = 1.6; q.inputs["Detail"].default_value = 9; t.links.new(mp.outputs["Vector"], q.inputs["Vector"])
            k = t.nodes.new("ShaderNodeValToRGB"); k.color_ramp.elements[0].position = .33; k.color_ramp.elements[0].color = (*[v * .38 for v in c], 1); k.color_ramp.elements[1].position = .62; k.color_ramp.elements[1].color = (*c, 1); t.links.new(q.outputs["Fac"], k.inputs["Fac"]); t.links.new(k.outputs["Color"], b.inputs["Base Color"])
    return M
WALL = mat("wall", (.52, .44, .38), .9, bump=.55, stain=True); TRIM = mat("trim", (.62, .55, .48), .85, bump=.3, stain=True); STEEL = mat("steel", (.03, .032, .04), .38, .8); SIGN = mat("sign", (.018, .02, .03), .45, .3); GLASS = mat("glass", (.012, .016, .028), .06, .2)
AC = mat("ac", (.55, .54, .5), .6, bump=.1); PIPE = mat("pipe", (.32, .3, .28), .5, .4); FAR = mat("far", (.10, .09, .11), .95); ROAD = mat("road", (.05, .05, .055), .35, bump=.4)
def box(x0, y0, x1, y1, z0, z1, m, bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 200, (z0 + z1) / 2, -(y0 + y1) / 200)); o = bpy.context.object; o.scale = (abs(x1 - x0) / 100, abs(z1 - z0), abs(y1 - y0) / 100); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2
    return o
def cyl(a, b, r, m):
    import mathutils; a, b = mathutils.Vector(a), mathutils.Vector(b); d = b - a; bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) / 2, vertices=20); o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.data.materials.append(m); return o
WIN = [(50 + 500 * c, 170 + 440 * r) for r in range(8) for c in (0, 1)]; W, H = 480, 300
# the wall as strips round the openings, front face at z = 0
ys = [0] + [v for r in range(8) for v in (170 + 440 * r, 470 + 440 * r)] + [3760]
for i in range(0, len(ys), 2): box(-10, ys[i], 1090, ys[i + 1], 0, .6, WALL, 0)
for r in range(8):
    for a, b in ((-10, 50), (530, 550), (1030, 1090)): box(a, 170 + 440 * r, b, 470 + 440 * r, 0, .6, WALL, 0)
for x, y in WIN:
    box(x, y, x + W, y + H, .46, .5, GLASS, 0)
    for a in ((x, y, x + W, y + 9), (x, y + H - 9, x + W, y + H), (x, y, x + 9, y + H), (x + W - 9, y, x + W, y + H), (x + W / 2 - 5, y, x + W / 2 + 5, y + H)): box(*a, .30, .46, STEEL, .01)
    box(x - 16, y + H, x + W + 16, y + H + 14, -.34, .1, TRIM); box(x - 10, y - 16, x + W + 10, y - 2, -.22, .1, TRIM); box(x + 8, y + H + 22, x + W - 8, y + H + 92, -.10, .02, SIGN)
for r in range(1, 9): box(-14, 60 + 440 * (r - 1), 1094, 78 + 440 * (r - 1), -.12, .1, TRIM)
box(-34, -46, 1114, 0, -.4, .8, TRIM); box(-20, 0, 1100, 24, -.18, .1, TRIM)
for x in (22, 1062): cyl(V(x, 10, -.12), V(x, 3700, -.12), .055, PIPE); [cyl(V(x - 9, y, -.12), V(x + 9, y, -.12), .075, PIPE) for y in range(200, 3700, 440)]
for x, y in ((506, 118), (506, 1438), (506, 2318), (506, 3198)):
    box(x, y, x + 68, y + 44, -.42, 0, AC); bpy.ops.mesh.primitive_torus_add(major_radius=.16, minor_radius=.018, location=V(x + 26, y + 22, -.43), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(STEEL)
# roof: tank, dish, the legs of the sign
cyl(V(905, -50, 1.4), V(905, -210, 1.4), .75, AC); box(60, -120, 210, -46, .8, 2.2, WALL)
for x in (300, 420, 540, 660, 780): cyl(V(x, -46, .5), V(x, -160, .5), .035, STEEL); cyl(V(x, -46, 1.4), V(x, -150, .55), .025, STEEL)
cyl(V(270, -150, .5), V(810, -150, .5), .03, STEEL); cyl(V(270, -90, .5), V(810, -90, .5), .03, STEEL)
# street door, shutters, road
box(-10, 3690, 1090, 3700, -.5, .1, TRIM); box(-900, 3760, 2000, 4200, -9, 6, ROAD, 0)
for i in range(16):                                                                    # the town behind, lower than the tower
    x = -800 + i * 190; y = random.uniform(1500, 2700); w = random.uniform(150, 300)
    if x + w < -60 or x > 1140: box(x, y, x + w, 3800, 6 + random.random() * 5, 12, FAR, 0)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.location = V(540, 1500, -40); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.type = "ORTHO"; cam.data.ortho_scale = 48; cam.data.clip_end = 200
def area(loc, tgt, w, h, p, c):
    import mathutils; L = bpy.data.lights.new("a", "AREA"); L.shape = "RECTANGLE"; L.size = w; L.size_y = h; L.energy = p; L.color = c; o = bpy.data.objects.new("a", L); s.collection.objects.link(o); o.location = loc; o.rotation_euler = (mathutils.Vector(tgt) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]
if KIND == "a":
    bg.inputs[0].default_value = (.10, .06, .22, 1); bg.inputs[1].default_value = .30
    su = bpy.data.lights.new("m", "SUN"); su.energy = .95; su.angle = .03; su.color = (.62, .60, 1.0); o = bpy.data.objects.new("m", su); s.collection.objects.link(o); o.rotation_euler = (math.radians(48), 0, math.radians(-42))
    area(V(-900, 3300, -9), V(400, 3000, 0), 4, 4, 1500, (1, .42, .16)); area(V(1700, 900, -8), V(700, 700, 0), 3, 8, 420, (1, .18, .45))
else:
    bg.inputs[1].default_value = 0; E = mat("on", (0, 0, 0), em=((1, .60, .26), 9.0))
    for x, y in WIN: box(x + 6, y + 6, x + W - 6, y + H - 6, .40, .41, E, 0)
s.render.engine = "CYCLES"; s.cycles.samples = 40; s.cycles.use_denoising = True; s.render.film_transparent = True; s.render.resolution_x = int(2160 * SC); s.render.resolution_y = int(4800 * SC); s.view_settings.view_transform = "Standard"; s.cycles.max_bounces = 4
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_depth = "16"; s.render.image_settings.color_mode = "RGBA"; s.render.filepath = f"{D}/{KIND}.png"; bpy.ops.render.render(write_still=True)
