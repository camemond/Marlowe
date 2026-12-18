# glb for the coyote trapper cap viewer (17 Dec 2026): jacket B, brush pants B, arm guard C (Cam's picks) and trapper A/B/C at N 16/12/10.
# glb for the coyote brush pants viewer (17 Dec 2026): body, face, crop hair, the 12 tops, jeans, jacket B 429 (Cam's pick),
# brush pants A/B/C at 512/384/300.   python3 -I export_bp_view.py <models dir> <folder with the blends> <out.glb>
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
grab(FD + '/sj_B_450.blend', ['Top_shooting_jacket'], 'SJ')
grab(FD + '/bp_B_300.blend', ['Pants_brush'], 'BP')
grab(FD + '/cg_C_6.blend', ['Gloves_coyote'], 'CG')
for d in 'ABC':
    for n in (16, 12, 10): grab(FD + '/tc_%s_%d.blend' % (d, n), ['Hat_trapper'], 'TC_%s_%d' % (d, n))
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.context.view_layer.objects.active = RIG; bpy.context.scene.render.fps = 24
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS')
