"""glb for the hats viewer: player (approved head, plain tee, thrift Jeans, hands, shoes), every haircut (each with
a shape key per hat, named after the hat, that removes the hair it covers) and beard, and the given hats, with Relaxed / Walk / Jog.
Usage: python3 -I export_view.py <models dir> <out.glb> <hat.blend> <hat object> [<hat.blend> <hat object> ...]"""
import bpy, sys, os
from mathutils.bvhtree import BVHTree
A = sys.argv[1:]; MD, OUT = A[:2]; HATS = A[2:]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cap_hair.py')).read())
bpy.ops.wm.open_mainfile(filepath=HATS[0])
RIG = bpy.data.objects['Marlowe_rig']
HAIRS = ['buzz', 'crop', 'fade', 'slick', 'spiked', 'sidepart', 'afro']; BEARDS = ['stubble', 'stache', 'goatee', 'mustache', 'full']
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d):
    d.objects = ['Head', 'Face', 'Top_plain', 'Skin_plain'] + ['Hair_' + h for h in HAIRS] + ['Beard_' + b for b in BEARDS]
with bpy.data.libraries.load(MD + '/Marlowe player thrift pants.blend', link=False) as (s, d2):
    d2.objects = ['Bottom_jeans']
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, dr):
    dr.objects = ['Hair_buzz', 'Head']
for o in dr.objects:
    bpy.context.scene.collection.objects.link(o)
    for m in list(o.modifiers): o.modifiers.remove(m)
dg = bpy.context.evaluated_depsgraph_get(); TBZ = BVHTree.FromObject(dr.objects[0], dg); THD = BVHTree.FromObject(dr.objects[1], dg)
for o in list(dr.objects): bpy.data.objects.remove(o)
for i in range(2, len(HATS) + 0, 2): pass
for i in range(2, len(HATS), 2):
    with bpy.data.libraries.load(HATS[i], link=False) as (s, d3):
        d3.objects = [HATS[i + 1]]
    for o in d3.objects: bpy.context.scene.collection.objects.link(o)
for o in list(d.objects) + list(d2.objects):
    bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.object = RIG
HEADO = [o for o in d.objects if o.name == 'Head'][0]
HATO = [bpy.data.objects[HATS[1]]] + [bpy.data.objects[HATS[i + 1]] for i in range(2, len(HATS), 2)]
for h in HATO:
    T = hat_bvh(h, h.name == 'Hat_back', h.name in ('Hat_snap', 'Hat_back', 'Hat_mail'))
    for o in d.objects:
        if o.name.startswith('Hair_'):
            print(o.name, h.name, cut_key(o, T, THD, h.name))
            sp = scalp_patch(HEADO, removed_points(o, h.name), THD, 'Scalp_' + h.name[4:] + '_' + o.name[5:])
            if sp:
                sp.parent = RIG; md = sp.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
                print('  patch', sp.name, len(sp.data.polygons))
for o in bpy.data.objects:
    if o.name.startswith('Hat_'):
        o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA') or (o.type == 'MESH' and o.parent is None): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d4):
    d4.actions = [a for a in ('Walk', 'Jog') if a not in bpy.data.actions]
RIG.animation_data_create(); RIG.animation_data.action = None
for tr in list(RIG.animation_data.nla_tracks): RIG.animation_data.nla_tracks.remove(tr)
for n in ('Relaxed', 'Walk', 'Jog'):
    a = bpy.data.actions[n]; tr = RIG.animation_data.nla_tracks.new(); tr.name = n; tr.strips.new(n, 1, a)
for m in bpy.data.materials:
    if '.' in m.name and m.name.split('.')[0] not in bpy.data.materials: m.name = m.name.split('.')[0]
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS',
                          export_image_format='AUTO', export_morph=True, export_morph_normal=False)
print('ok', os.path.getsize(OUT))
