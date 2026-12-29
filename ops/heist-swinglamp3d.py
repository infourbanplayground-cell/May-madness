#!/usr/bin/env python3
"""A decorative film prop: an old enamel lamp on its cable, lit, on a clear background. OUT=<file.png> python3 ops/heist-swinglamp3d.py   (hangs from the top edge; ops/heist-lastlamp.py swings it)"""
import bpy, math, os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data; link = lambda o: (S.collection.objects.link(o), o)[1]
def mat(n, col, rough=.4, metal=0., **k):
    m = D.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    for a, v in k.items(): p.inputs[a.replace("_", " ")].default_value = v
    return m
def lathe(prof, ms, seg=160, split=None):
    v = [(r * math.cos(a), r * math.sin(a), z) for r, z in prof for a in (2 * math.pi * s / seg for s in range(seg))]; me = D.meshes.new("l"); me.from_pydata(v, [], [(i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s) for i in range(len(prof) - 1) for s in range(seg)]); [me.materials.append(m) for m in ms]; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if split: me.polygons.foreach_set("material_index", [int(i // seg >= split) for i in range(len(me.polygons))])
    return link(D.objects.new("l", me))
out = mat("enamel", (.012, .035, .030), .22, 0, Coat_Weight=.7, Coat_Roughness=.08); inn = mat("white", (.86, .80, .68), .45); brass = mat("brass", (.55, .36, .14), .30, 1.); cab = mat("cable", (.012, .012, .012), .6); bulb = mat("bulb", (1, .8, .5), .3, 0, Emission_Color=(1, .66, .30, 1), Emission_Strength=16.)
o = [(.13, .62), (.15, .50), (.20, .42), (.42, .32), (.68, .14), (.80, -.06), (.815, -.09)]; lathe(o + [(.80, -.09)] + [(r - .02, z - .015) for r, z in o[::-1][1:]], [out, inn], split=len(o))
lathe([(.0, .86), (.05, .86), (.06, .82), (.10, .80), (.11, .64), (.14, .62), (.14, .58)], [brass]); lathe([(0, .30), (.07, .28), (.09, .16), (.15, .06), (.165, -.03), (.13, -.13), (.06, -.18), (0, -.19)], [bulb]); lathe([(.022, .84), (.022, 6)], [cab], 24)
def light(loc, sx, sy, p, col): l = D.lights.new("L", "AREA"); l.energy = p; l.color = col; l.shape = "RECTANGLE"; l.size, l.size_y = sx, sy; q = link(D.objects.new("L", l)); q.location = loc; q.rotation_euler = (Vector((0, 0, .3)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light((-2.5, -2, 2.2), .6, 2.4, 55, (.55, .45, 1)); light((2.6, -1.6, 1.4), .5, 2.4, 40, (1, .45, .55)); pl = D.lights.new("P", "POINT"); pl.energy = 14; pl.color = (1, .70, .38); pl.shadow_soft_size = .1; q = link(D.objects.new("P", pl)); q.location = (0, 0, -.05)
cam = D.cameras.new("C"); c = link(D.objects.new("C", cam)); S.camera = c; cam.type = "PERSP"; cam.lens = 70; e = Vector((0, -7.2, -1.35)); a = Vector((0, 0, .62)); c.location = e; c.rotation_euler = (a - e).to_track_quat("-Z", "Y").to_euler()
S.render.engine = "CYCLES"; S.cycles.samples = 128; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"; S.render.film_transparent = True; S.render.resolution_x = 900; S.render.resolution_y = 900; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.view_settings.view_transform = "Khronos PBR Neutral"; S.render.filepath = os.environ["OUT"]; bpy.ops.render.render(write_still=True)
