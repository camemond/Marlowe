# Does the torso (Head verts with the 'torso' attribute, torso_add.py) poke through any top?
# Relaxed + Walk + Jog. python3 -I torso_clip.py <models dir> <story parts blend with torso>
import bpy,sys,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
MD,SP=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=SP);sc=bpy.context.scene;RIG=bpy.data.objects['Marlowe_rig']
def grab(f,names):
    with bpy.data.libraries.load(f,link=False) as (s,d):d.objects=names
    for o in d.objects:
        sc.collection.objects.link(o);o.parent=RIG;o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type=='ARMATURE':m.object=RIG
    return d.objects
grab(MD+'/Marlowe player rigged.blend',['Top_hoodie']);grab(MD+'/Marlowe player hawaiian.blend',['Top_hawaii'])
with bpy.data.libraries.load(MD+'/Marlowe player animations.blend',link=False) as (s,d2):
    d2.actions=[a for a in ('Walk','Jog','Relaxed') if a not in bpy.data.actions]
head=bpy.data.objects['Head'];TI=[i for i,a in enumerate(head.data.attributes['torso'].data) if a.value]
tops=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('Top_')]
def ev(o):
    dg=bpy.context.evaluated_depsgraph_get();oe=o.evaluated_get(dg);me=oe.to_mesh()
    vs=[o.matrix_world@v.co for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];oe.to_mesh_clear();return vs,fs
res={};BAD=set()
for act,frames in [('Relaxed',[1]),('Walk',range(1,28,3)),('Jog',range(1,20,3))]:
    a=bpy.data.actions[act];RIG.animation_data_create();RIG.animation_data.action=a
    try:RIG.animation_data.action_slot=a.slots[0]
    except Exception:pass
    for f in frames:
        sc.frame_set(f);hv,_=ev(head);tv=[hv[i] for i in TI]
        sp=RIG.matrix_world@RIG.pose.bones['spine'].head;ch=RIG.matrix_world@RIG.pose.bones['chest'].head;nk=RIG.matrix_world@RIG.pose.bones['neck'].head
        for T in tops:
            v,fs=ev(T);b=BVHTree.FromPolygons(v,fs);n=0;mx=0
            for p in tv:
                k=(p.z-sp.z)/max(1e-6,nk.z-sp.z);c=sp.lerp(nk,max(0,min(1,k)));c.z=p.z
                dv=p-c;L=dv.length
                if L<1e-6:continue
                h=b.ray_cast(c,dv.normalized(),L+.05)
                if h[0] is not None and h[3]<L:n+=1;mx=max(mx,L-h[3]);BAD.add(TI[tv.index(p)])
            if n and (T.name not in res or mx>res[T.name][1]):res[T.name]=(n,mx,act,f)
print('TORSO CLIP',{k:(v[0],round(v[1]*1000,1),v[2],v[3]) for k,v in res.items()} or 'none')
for i in sorted(BAD):
    c=head.data.vertices[i].co;print('bad',i,tuple(round(x,3) for x in c))
