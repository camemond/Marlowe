import bpy,sys
SP,JB,OUT=sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=SP)
RIG=bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name.startswith('Top_') and o.name!='Top_track':bpy.data.objects.remove(o)
bpy.data.objects.remove(bpy.data.objects['Top_track'])
with bpy.data.libraries.load(JB,link=False) as (s,d):d.objects=['Top_padded_jacket']
o=d.objects[0];bpy.context.scene.collection.objects.link(o);o.name='Top_track';o.parent=RIG;o.matrix_parent_inverse.identity()
for m in o.modifiers:
    if m.type=='ARMATURE':m.object=RIG
for a in list(bpy.data.objects):
    if a.type=='ARMATURE' and a is not RIG:bpy.data.objects.remove(a)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
