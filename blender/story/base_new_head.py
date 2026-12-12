# 12 Dec 2026 (Cam: old heads and hairstyles go, once nothing loads them): puts the approved face and buzz cut into
# "Marlowe player rigged.blend" in place of its old head, 9 old haircuts and 5 old beards. Head and Hair_buzz keep their names,
# so the approved animation and held-item scripts that show 'Head' and 'Hair_buzz' in their check renders still run;
# the approved face is its own mesh, Face. Rig, body and actions are untouched.
# python3 -I base_new_head.py <models dir>
import bpy, sys, os
M = sys.argv[-1]
P = os.path.join(M, 'Marlowe player rigged.blend')
bpy.ops.wm.open_mainfile(filepath=P)
sc = bpy.context.scene; rig = bpy.data.objects['Marlowe_rig']
old = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name == 'Head' or o.name.startswith(('Hair_', 'Beard_')))]
print('REMOVED', sorted(o.name for o in old))
for o in old: bpy.data.objects.remove(o)
with bpy.data.libraries.load(os.path.join(M, 'Marlowe player story parts.blend'), link=False) as (src, dst):
    dst.objects = ['Head', 'Face', 'Hair_buzz']
for o in dst.objects:
    sc.collection.objects.link(o); o.parent = rig; o.matrix_parent_inverse.identity()
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.object = rig
    for i, m in enumerate(o.data.materials):
        if m and '.' in m.name and m.name.split('.')[0] in bpy.data.materials:
            o.data.materials[i] = bpy.data.materials[m.name.split('.')[0]]
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not rig: bpy.data.objects.remove(o)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
print('NOW', sorted(o.name for o in bpy.data.objects), [a.name for a in bpy.data.actions])
bpy.ops.wm.save_as_mainfile(filepath=P)
