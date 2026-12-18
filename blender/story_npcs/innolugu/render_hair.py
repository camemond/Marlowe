"""Render Innolugu's hair versions on his body, front and side: python3 -I render_hair.py <blend> <out dir>"""
import bpy, sys, os, math
from mathutils import Vector as V
B, O = sys.argv[-2:]; os.makedirs(O, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=B); sc = bpy.context.scene
COL = {'skin': '#4a2e1e', 'shirt': '#9a9ca6', 'shirt_button': '#e0e0e0', 'jeans': '#8e909a', 'jeans_seam': '#7e808a', 'eye': '#f0f0f0', 'brow': '#1a1210', 'lip': '#3a2018', 'eye_black': '#101010'}
h2 = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
for m in bpy.data.materials:
    if m.name in COL: m.diffuse_color = h2(COL[m.name]) + (1,)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'
sc.render.resolution_x, sc.render.resolution_y = 600, 800; sc.world = sc.world or bpy.data.worlds.new('w')
for m in bpy.data.materials:
    if m.name not in COL and m.name != 'inno_hair': m.diffuse_color = (.5, .5, .5, 1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = .9
hairs = sorted((o for o in bpy.data.objects if o.name.startswith('Hair_inno')), key=lambda o: o.name)
for keep in hairs:
    for o in hairs: o.hide_render = o != keep
    for view, loc, rot in (('front', (0, -3, 1.62), (90, 0, 0)), ('side', (3, 0, 1.62), (90, 0, 90)), ('back34', (-2.2, 2.2, 2.4), (65, 0, 225))):
        cam.location = loc; cam.rotation_euler = [math.radians(r) for r in rot]
        sc.render.filepath = os.path.join(O, keep.name + '_' + view + '.png'); bpy.ops.render.render(write_still=True)
