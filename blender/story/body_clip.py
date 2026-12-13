# Does the skin body (Head points with the 'torso' attribute, body_build.py) poke through any top? Relaxed + Walk + Jog.
# Each point is checked along a ray from its own bone line (torso: spine->neck; arms: upper arm and forearm), posed.
# python3 -I body_clip.py <models dir> <story parts blend with the body>   env FIX=<out blend>: push clipping points in and save
import bpy,sys,math,os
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
ex=grab(MD+'/Marlowe player canvas jacket.blend',['Top_canvas_jacket'])+grab(MD+'/Marlowe player padded jacket.blend',['Top_padded_jacket'])+grab(MD+'/Marlowe player hawaiian.blend',['Top_hawaii'])
with bpy.data.libraries.load(MD+'/Marlowe player animations.blend',link=False) as (s,d2):
    d2.actions=[a for a in ('Walk','Jog','Relaxed') if a not in bpy.data.actions]
head=bpy.data.objects['Head'];TI=[i for i,a in enumerate(head.data.attributes['torso'].data) if a.value]
tops=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('Top_')]
SEG=[('spine','head','neck','head')]+[(b,'head',b,'tail') for s in 'LR' for b in ('upper_arm.'+s,'forearm.'+s)]
def segs():
    out=[]
    for b0,e0,b1,e1 in SEG:
        a=RIG.matrix_world@getattr(RIG.pose.bones[b0],e0);b=RIG.matrix_world@getattr(RIG.pose.bones[b1],e1);out.append((a,b))
    return out
def near(p,a,b):
    d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared));return t,a+d*t
# rest: which line and where along it, for each point
RIG.animation_data_create();RIG.animation_data.action=None
for pb in RIG.pose.bones:pb.matrix_basis.identity()
sc.frame_set(1);bpy.context.view_layer.update()
R=segs();rest=[(head.matrix_world@head.data.vertices[i].co) for i in TI];ASG=[]
for p in rest:
    best=None
    for k,(a,b) in enumerate(R):
        t,c=near(p,a,b)
        if k==0:c=V((c.x,c.y,p.z)) if R[0][0].z<=p.z<=R[0][1].z else c
        L=(p-c).length
        if best is None or L<best[0]:best=(L,k,t)
    ASG.append(best[1:])
def ev(o):
    dg=bpy.context.evaluated_depsgraph_get();oe=o.evaluated_get(dg);me=oe.to_mesh()
    vs=[o.matrix_world@v.co for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];oe.to_mesh_clear();return vs,fs
res={};DEF={}
for act,frames in [('Relaxed',[1]),('Walk',range(1,28,3)),('Jog',range(1,20,3))]:
    a=bpy.data.actions[act];RIG.animation_data.action=a
    try:RIG.animation_data.action_slot=a.slots[0]
    except Exception:pass
    for f in frames:
        sc.frame_set(f);hv,_=ev(head);S=segs()
        for T in tops:
            v,fs=ev(T);b=BVHTree.FromPolygons(v,fs);n=0;mx=0
            for j,i in enumerate(TI):
                p=hv[i];k,t=ASG[j];a_,b_=S[k];c=a_.lerp(b_,t)
                if k==0:c=V((c.x,c.y,p.z))
                dv=p-c;L=dv.length
                if L<1e-6:continue
                h=b.ray_cast(c,dv.normalized(),L+.05)
                # a hit closer than half the way out is the sleeve folding over the bone line at a bent elbow, not the skin poking out
                if h[0] is not None and .5*L<h[3]<L+.002:
                    n+=1;over=L+.002-h[3];mx=max(mx,over);DEF[i]=max(DEF.get(i,0),over/L)
                    if os.environ.get('WHO') and over>.01:print('deep',T.name,act,f,i,'seg',k,'rest',tuple(round(c_,3) for c_ in rest[j]),'over',round(over*1000,1))
            if n and (T.name not in res or mx>res[T.name][1]):res[T.name]=(n,mx,act,f)
print('BODY CLIP',{k:(v[0],round(v[1]*1000,1),v[2],v[3]) for k,v in res.items()} or 'none')
print('points',len(DEF),'of',len(TI))
if os.environ.get('FIX') and DEF:
    RIG.animation_data.action=None
    for pb in RIG.pose.bones:pb.matrix_basis.identity()
    for j,i in enumerate(TI):
        if i not in DEF:continue
        k,t=ASG[j];a_,b_=R[k];c=a_.lerp(b_,t);v=head.data.vertices[i];p=head.matrix_world@v.co
        if k==0:c=V((c.x,c.y,p.z))
        p=c+(p-c)*(1-DEF[i]-.004);v.co=head.matrix_world.inverted()@p
    for o in ex:bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['FIX']);print('pushed in and saved')
