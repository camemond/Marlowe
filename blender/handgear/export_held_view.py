# glb for the held items viewer (14 Dec 2026): body, face, crop hair, long sleeve, jeans, every Held_* item on its grip (as export3d.py
# puts them) and the clips Relaxed/Walk/Jog/Punch/Throw/Slingshot/Swing/Hold_<item>.
# python3 -I export_held_view.py <models dir> <held items blend> <out.glb>
import bpy, sys, os
from mathutils import Matrix
MD, HB, OUT = sys.argv[-3:]
HOLD = ["bat", "pipe", "rebar", "wraps", "slingshot", "rocket", "washers", "nuts", "bearings", "bottle", "brick", "rspike", "tknife", "rod", "torch"]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend'); RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA') or (o.type == 'MESH' and o.name not in ('Hands', 'Shoes')): bpy.data.objects.remove(o)
def grab(f, ns):
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = ns
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
grab(MD + '/Marlowe player story parts.blend', ['Head', 'Face', 'Hair_crop', 'Top_longsleeve'])
grab(MD + '/Marlowe player thrift pants.blend', ['Bottom_jeans'])
A = ['Punch', 'Throw', 'Slingshot', 'Swing'] + ['Hold_' + k for k in HOLD]
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d2): d2.actions = [a for a in A if a not in bpy.data.actions]
with bpy.data.libraries.load(HB, link=False) as (src, dst): dst.objects = [n for n in src.objects if n.startswith('Held_') and not n.startswith(('Held_hood', 'Held_pick', 'Held_tension', 'Held_pinch', 'Held_spool', 'Held_float'))]
RIG.data.pose_position = 'REST'; bpy.context.view_layer.update()
for o in dst.objects:
    bpy.context.scene.collection.objects.link(o)
    if 'bone' in o:
        g = list(o['grip']); loc = Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
        l, r, _ = (RIG.matrix_world @ RIG.data.bones[o['bone']].matrix_local).decompose()
        o.parent = RIG; o.parent_type = 'BONE'; o.parent_bone = o['bone']; bpy.context.view_layer.update()
        o.matrix_world = Matrix.Translation(l) @ r.to_matrix().to_4x4() @ loc
    else:
        mw = o.matrix_world.copy(); o.parent = RIG; o.matrix_parent_inverse.identity(); o.matrix_world = mw
        for md in o.modifiers:
            if md.type == 'ARMATURE': md.object = RIG
    o.hide_render = False; o.hide_viewport = False; o.hide_set(False)
bpy.context.view_layer.update(); RIG.data.pose_position = 'POSE'
for a in list(bpy.data.objects):
    if a.type == 'ARMATURE' and a is not RIG: bpy.data.objects.remove(a)
RIG.animation_data_create()
for a in A:
    t = RIG.animation_data.nla_tracks.new(); t.name = a; t.strips.new(a, int(bpy.data.actions[a].frame_range[0]), bpy.data.actions[a])
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE', 'EMPTY'))
bpy.context.view_layer.objects.active = RIG; bpy.context.scene.render.fps = 24
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS')
