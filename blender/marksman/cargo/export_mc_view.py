# glb for the base vest viewer: body, short crop, jeans, the 12 regular-body tops, Vest_base (Fit_<top> keys); Relaxed/Walk/Jog.
# python3 -I export_vest_view.py <models dir> <vest blend> <out.glb>
import bpy, sys
MD, VB, OUT = sys.argv[-3:]  # VB: folder with wv_<design>_<level>.blend
TOPS = ['longsleeve', 'plain', 'tee', 'collared', 'flannel', 'track', 'hooded', 'bomber', 'leather', 'varsity', 'puffer', 'denim']
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA') or (o.type == 'MESH' and o.name not in ('Hands', 'Shoes')): bpy.data.objects.remove(o)
def grab(blend, names):
    with bpy.data.libraries.load(blend, link=False) as (s, d): d.objects = names
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
grab(MD + '/Marlowe player story parts.blend', ['Head', 'Face', 'Hair_crop'] + ['Top_' + t for t in TOPS])
grab(MD + '/Marlowe player thrift pants.blend', ['Bottom_jeans'])
import os
for L in os.environ.get('LVS', 'A_mid,A_lo,B_mid,B_lo').split(','):
    grab(VB + '/mc_%s.blend' % L, ['Pants_cargo'])
    bpy.data.objects['Pants_cargo'].name = 'Pants_' + L
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.context.view_layer.objects.active = RIG; bpy.context.scene.render.fps = 24
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS')
