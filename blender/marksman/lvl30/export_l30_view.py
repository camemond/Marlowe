# glb for the level-30 Marksmanship viewer (14 Dec 2026): body, face, crop hair, the 12 regular tops, jeans, the padded jacket at
# 800/600/450 (PJ_800/600/450) and the padded pants at 512/384 (PP_512/384). Relaxed/Walk/Jog.
# python3 -I export_l30_view.py <models dir> <folder with pj_<n>.blend and pp_<n>.blend> <out.glb>
import bpy, sys
MD, FD, OUT = sys.argv[-3:]
TOPS = ['longsleeve', 'plain', 'tee', 'collared', 'flannel', 'track', 'hooded', 'bomber', 'leather', 'varsity', 'puffer', 'denim']
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA') or (o.type == 'MESH' and o.name not in ('Hands', 'Shoes')): bpy.data.objects.remove(o)
def grab(blend, names, rename=None):
    with bpy.data.libraries.load(blend, link=False) as (s, d): d.objects = names
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
        if rename: o.name = rename; o.data.name = rename
grab(MD + '/Marlowe player story parts.blend', ['Head', 'Face', 'Hair_crop'] + ['Top_' + t for t in TOPS])
grab(MD + '/Marlowe player thrift pants.blend', ['Bottom_jeans'])
for n in (800, 600, 450): grab(FD + '/pj_%d.blend' % n, ['Top_padded_jacket'], 'PJ_%d' % n)
for n in (512, 384): grab(FD + '/pp_%d.blend' % n, ['Pants_padded'], 'PP_%d' % n)
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.context.view_layer.objects.active = RIG; bpy.context.scene.render.fps = 24
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS')
