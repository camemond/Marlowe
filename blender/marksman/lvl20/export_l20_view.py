# glb for the level-20 Marksmanship viewer (14 Dec 2026): body, face, crop hair + full beard (to show the mask hiding them), the 12
# regular tops, jeans, and the three new pieces: Pants_dk, the leather vest at 324/200 (Vest_lv_mid/lo, Fit_<top> keys) and the ski
# mask hi/lo (Mask_hi/lo, Fit_<top> keys). Relaxed/Walk/Jog.
# python3 -I export_l20_view.py <models dir> <dk blend> <lv folder> <mask folder> <out.glb>
import bpy, sys
MD, DK, LV, MK, OUT = sys.argv[-5:]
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
grab(MD + '/Marlowe player story parts.blend', ['Head', 'Face', 'Hair_crop', 'Beard_full'] + ['Top_' + t for t in TOPS])
grab(MD + '/Marlowe player thrift pants.blend', ['Bottom_jeans'])
grab(DK, ['Pants_dk'])
for L in ('mid', 'lo'): grab(LV + '/lv_%s.blend' % L, ['Vest_base'], 'Vest_lv_' + L)
for L in ('hi', 'lo'): grab(MK + '/m_%s.blend' % L, ['Ski_mask'], 'Mask_' + L)
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.context.view_layer.objects.active = RIG; bpy.context.scene.render.fps = 24
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS')
