# -*- coding: utf-8 -*-
"""The band's instruments, as clean cut-outs: python3.13 ops/headliners-band3d.py mic|drums|keys <out dir>   (one each, seconds)
Printed in one ink behind and in front of the players by ops/headliners-band.py."""
import math, sys
import bpy
from mathutils import Vector
what, OUT = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; M = bpy.ops.mesh
def mat(c, r=.35, metal=0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (c, c, c, 1); p.inputs["Roughness"].default_value = r; p.inputs["Metallic"].default_value = metal; return m
CHR, BLK, WHT, SHELL, BRASS = mat(.75, .16, 1), mat(.02, .35), mat(.85, .5), mat(.10, .18), mat(.72, .26, 1)
def put(m, smooth=True):
    o = bpy.context.object; o.data.materials.append(m)
    if smooth: bpy.ops.object.shade_auto_smooth(angle=.7)
    return o
def rod(a, b, r, m, v=40): a, b = Vector(a), Vector(b); M.primitive_cylinder_add(radius=r, depth=(b - a).length, vertices=v, location=(a + b) / 2, rotation=(b - a).to_track_quat("Z", "Y").to_euler()); return put(m)
def ring(c, d, R, r, m): M.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=90, minor_segments=14, location=c, rotation=Vector(d).to_track_quat("Z", "Y").to_euler()); return put(m)
def drum(c, d, R, h, lugs=8):
    """a drum: shell, two hoops, the head, the lugs; d points at the head"""
    c, d = Vector(c), Vector(d).normalized(); rod(c - d * h, c, R, SHELL, 96); rod(c, c + d * .012, R * .985, WHT, 96); ring(c, d, R * 1.015, R * .035, CHR); ring(c - d * h, d, R * 1.015, R * .035, CHR); u = d.orthogonal().normalized(); w = d.cross(u)
    for i in range(lugs): a = 2 * math.pi * (i + .5) / lugs; q = c + (u * math.cos(a) + w * math.sin(a)) * R * 1.045; rod(q + d * .02, q - d * h, R * .012, CHR, 12); rod(q - d * h * .28, q - d * h * .72, R * .035, CHR, 16)
def cymbal(c, R, tilt):
    M.primitive_cone_add(radius1=R, radius2=.10 * R, depth=.10 * R, vertices=128, location=c, rotation=(tilt[0], tilt[1], 0), end_fill_type="NOTHING"); o = put(BRASS); b = o.modifiers.new("s", "SOLIDIFY"); b.thickness = .01
    for k in range(4, 10): o2 = ring(c, Vector((0, 0, 1)), R * k / 10, .0035, BRASS); o2.rotation_euler = o.rotation_euler; o2.location = Vector(c) + o.rotation_euler.to_matrix() @ Vector((0, 0, .10 * R * (.5 - (k / 10 - .1) / .9)))
    M.primitive_uv_sphere_add(radius=.17 * R, location=Vector(c) + o.rotation_euler.to_matrix() @ Vector((0, 0, .03 * R)), segments=48, ring_count=24); put(BRASS).scale = (1, 1, .6); rod((c[0], c[1], c[2] + .2), (c[0], c[1], -1.6), .022, CHR)
if what == "mic":                                                          # a stage microphone on its stand, seen from the front, a little from the side
    a = Vector((0, 0, 0)); d = Vector((.30, -.62, .58)).normalized(); rod(a, a + d * 1.25, .125, BLK, 60); rod(a + d * 1.25, a + d * 1.42, .17, BLK, 60); h = a + d * 1.66; M.primitive_uv_sphere_add(radius=.265, location=h, segments=40, ring_count=26, rotation=d.to_track_quat("Z", "Y").to_euler()); o = put(CHR, False); w = o.modifiers.new("w", "WIREFRAME"); w.thickness = .014; M.primitive_uv_sphere_add(radius=.245, location=h); put(BLK); ring(h, d, .268, .034, CHR); rod(a + d * .45 + Vector((0, 0, -.12)), a + d * .75 + Vector((0, 0, -.12)), .05, BLK); rod(a + d * .35, a + d * .85, .155, BLK, 50); rod(a + d * .6, a + d * .6 + Vector((0, .05, -.42)), .05, BLK); rod(a + d * .6 + Vector((0, .05, -.4)), a + d * .6 + Vector((0, .05, -5)), .045, CHR); cam, at, sc, res = (0, -9, 1.4), (.2, 0, -.95), 4.6, (700, 1400)
elif what == "drums":
    drum((0, -.55, -.62), (0, -1, .03), .86, .8, 10); M.primitive_circle_add(vertices=8, radius=.01, location=(0, 0, 0)); drum((-.52, -.35, .62), (-.05, -.42, .9), .40, .42, 6); drum((.52, -.35, .62), (.05, -.42, .9), .40, .42, 6); drum((1.38, -.45, -.06), (.02, -.22, .97), .52, .72, 8); drum((-1.30, -.42, .12), (0, -.25, .97), .46, .25, 8)
    cymbal((-1.55, .05, 1.28), .66, (.34, .16)); cymbal((1.50, .05, 1.42), .72, (.34, -.18)); cymbal((-2.02, -.35, .50), .44, (.2, .0)); cam, at, sc, res = (.0, -10, 2.6), (-.12, 0, .05), 5.0, (1500, 1200)
elif what == "keys":                                                       # seen over its back: the player's side, with the keys, is the far one
    n = 36; w = .115; X = n * w / 2
    def box(x, y, z, sx, sy, sz, m, r=.0): M.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); b = o.modifiers.new("b", "BEVEL"); b.width = r or .008; b.segments = 3; return o
    box(0, -.35, -.02, 2 * X + .5, .62, .30, BLK, .04); box(0, .35, -.09, 2 * X + .5, .95, .16, BLK, .03); [box(s * (X + .125), .35, .03, .24, .95, .22, BLK, .03) for s in (-1, 1)]
    for i in range(n):
        x = -X + (i + .5) * w; box(x, .36, .03, w * .93, .84, .10, WHT, .012)
        if i % 7 in (0, 1, 3, 4, 5) and i < n - 1: box(x + w / 2, .20, .11, w * .55, .50, .09, BLK, .012)
    for i in range(9): rod((-1.5 + i * .2, -.35, .12), (-1.5 + i * .2, -.35, .19), .045, CHR)
    box(.95, -.35, .14, .8, .34, .02, WHT); [rod((s * 1.5, 0, -.2), (-s * 1.5, .1, -3.2), .05, CHR) for s in (-1, 1)]; cam, at, sc, res = (-3.2, -8, 7.0), (0, 0, -.35), 5.0, (1500, 900)
S.render.film_transparent = True; c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = sc; o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o); S.camera = o; o.location = cam; o.rotation_euler = (Vector(at) - Vector(cam)).to_track_quat("-Z", "Y").to_euler()
for loc, e, s in (((-5, -6, 7), 700, 3), ((6, -3, 4), 260, 2), ((0, -8, -1), 110, 4), ((2, 5, 6), 500, 3)): l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = s; q = bpy.data.objects.new("l", l); bpy.context.collection.objects.link(q); q.location = loc; q.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .5, .5, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .5
S.render.engine = "CYCLES"; S.cycles.samples = 40; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = res; S.render.image_settings.color_mode = "RGBA"; S.render.filepath = f"{OUT}/{what}.png"; bpy.ops.render.render(write_still=True)
