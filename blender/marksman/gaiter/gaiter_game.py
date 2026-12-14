# Put the approved neck gaiter (design B rag wrap, 192 tris; Cam 14 Dec 2026) into its game blend as Neck_gaiter.
# python3 -I gaiter_game.py <g_B_lo.blend> <models dir>
import bpy, sys, os
SRC, MD = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=SRC)
o = bpy.data.objects['Neck_gaiter']
for x in list(bpy.data.objects):
    if x.type == 'MESH' and x is not o: bpy.data.objects.remove(x)
print('keys', [k.name for k in o.data.shape_keys.key_blocks], 'mods', [(m.type, m.object.name if m.object else None) for m in o.modifiers],
      'mats', [m.name for m in o.data.materials], 'tris', sum(len(p.vertices) - 2 for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MD, 'Marlowe player neck gaiter.blend'))
