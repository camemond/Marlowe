# A still player (relaxed stance, long sleeve, jeans, crop) as plain meshes, for size comparison in small viewers.
# python3 -I export_scale_player.py <models dir> <out.glb>
import bpy, sys
MD, OUT = sys.argv[-2:]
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
grab(MD + '/Marlowe player story parts.blend', ['Head', 'Face', 'Top_longsleeve', 'Hair_crop'])
grab(MD + '/Marlowe player thrift pants.blend', ['Bottom_jeans'])
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
hd = bpy.data.objects['Head']
if hd.data.shape_keys and 'Fit_longsleeve' in hd.data.shape_keys.key_blocks: hd.data.shape_keys.key_blocks['Fit_longsleeve'].value = 1
RIG.data.pose_position = 'POSE'; RIG.animation_data.action = bpy.data.actions['Relaxed']; bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); out = []
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
    n = bpy.data.objects.new('P_' + o.name, me); bpy.context.scene.collection.objects.link(n); out.append(n)
for o in bpy.data.objects: o.select_set(o in out)
bpy.context.view_layer.objects.active = out[0]
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_yup=True, export_animations=False, export_skins=False, export_morph=False)
print('wrote', OUT, sum(len(o.data.polygons) for o in out), 'polys')
