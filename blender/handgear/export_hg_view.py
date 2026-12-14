# glb for the hand gear viewer (14 Dec 2026): body, face, crop hair, 4 tops, jeans, the new Brass_knuckles and Held_wraps;
# clips Relaxed/Walk/Jog/Punch/Hold_wraps. python3 -I export_hg_view.py <models> <hand gear blend> <out.glb>
import bpy, sys
MD, HG, OUT = sys.argv[-3:]
TOPS = ['longsleeve', 'tee', 'puffer', 'leather']
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend'); RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA') or (o.type == 'MESH' and o.name not in ('Hands', 'Shoes')): bpy.data.objects.remove(o)
def grab(f, ns):
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = ns
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
grab(MD + '/Marlowe player story parts.blend', ['Head', 'Face', 'Hair_crop'] + ['Top_' + t for t in TOPS])
grab(MD + '/Marlowe player thrift pants.blend', ['Bottom_jeans']); grab(HG, ['Brass_knuckles', 'Held_wraps'])
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d2): d2.actions = [a for a in ('Punch', 'Hold_wraps') if a not in bpy.data.actions]
for a in list(bpy.data.objects):
    if a.type == 'ARMATURE' and a is not RIG: bpy.data.objects.remove(a)
RIG.animation_data_create()
for a in ('Punch', 'Hold_wraps'):
    t = RIG.animation_data.nla_tracks.new(); t.name = a; t.strips.new(a, int(bpy.data.actions[a].frame_range[0]), bpy.data.actions[a])
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.context.view_layer.objects.active = RIG; bpy.context.scene.render.fps = 24
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS')
