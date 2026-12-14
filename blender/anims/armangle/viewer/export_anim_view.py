# glb for the Walk/Jog arm viewer: base body + fitted long sleeve + jeans + short crop; Relaxed, Walk, Jog (new) and Walk_old, Jog_old.
import bpy, sys
MD, OLD, OUT = sys.argv[-3:]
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
with bpy.data.libraries.load(OLD, link=False) as (s, d): d.actions = ['Walk', 'Jog']
for a in d.actions: a.name = a.name.split('.')[0] + '_old'
for a in d.actions:
    t = RIG.animation_data.nla_tracks.new(); t.name = a.name; t.strips.new(a.name, 1, a)
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.context.view_layer.objects.active = RIG; bpy.context.scene.render.fps = 24
print('tracks', [t.name for t in RIG.animation_data.nla_tracks])
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS')
