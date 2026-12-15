# Clip-check blend: the story parts body (Head with its Fit_ keys) plus reduced tops, each under the base top's name so body_clip.py
# turns on that top's Fit_ key. python3 -I chk_blend.py <models dir> <out blend> <reduced blend>:<base top name> ...
import bpy,sys
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
MD,OUT=A[0],A[1]
bpy.ops.wm.open_mainfile(filepath=MD+'/Marlowe player story parts.blend');sc=bpy.context.scene;RIG=bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name!='Head':bpy.data.objects.remove(o)
for a in A[2:]:
    f,base=a.rsplit(':',1)
    with bpy.data.libraries.load(f,link=False) as (s,d):d.objects=[n for n in s.objects if n.startswith('Top_')]
    o=d.objects[0];sc.collection.objects.link(o);o.name=base;o.parent=RIG;o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type=='ARMATURE':m.object=RIG
for a in list(bpy.data.objects):
    if a.type=='ARMATURE' and a is not RIG:bpy.data.objects.remove(a)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
