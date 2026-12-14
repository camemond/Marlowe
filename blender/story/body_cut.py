# Cut the skin body's shoulders off where every shirt always covers them (14 Dec 2026, Cam: "try cutting off the shoulder under
# the shirt"). Players always wear a top, so skin there is never seen; it was only a place for skin to poke through the cloth.
# A body point counts as covered when it can't be seen past any top: for every top and both jackets, every ray from the point over
# the cone (CONE degrees, default 50) round its outward direction (from its bone line, as body_clip.py)
# hits that top or the head.
# Faces whose points are all covered and inside the shoulder zone are deleted.
# ZONE=1 (default, what Cam got): no view test, just the shoulder tops: |x| X0..X1 (.115-.31, inside the tee's neckline and
# short of its sleeve ends) above Z0 (1.40, the arm's centre line is 1.41). ZONE=0 runs the view test (it leaves most points,
# since rays escape along the narrow gap under the cloth).
# python3 -I body_cut.py <models dir> <in blend> <out blend>   env X0 X1 (|x| range), Z0, CONE
import bpy,bmesh,sys,os,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
E=lambda k,d:float(os.environ.get(k,d))
MD,IN,OUT=sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene
def grab(f,names):
    with bpy.data.libraries.load(f,link=False) as (s,d):d.objects=names
    for o in d.objects:sc.collection.objects.link(o)
    return d.objects
ex=grab(MD+'/Marlowe player canvas jacket.blend',['Top_canvas_jacket'])+grab(MD+'/Marlowe player padded jacket.blend',['Top_padded_jacket'])+grab(MD+'/Marlowe player hawaiian.blend',['Top_hawaii'])
rig=bpy.data.objects['Marlowe_rig']
if rig.animation_data:rig.animation_data.action=None
for pb in rig.pose.bones:pb.matrix_basis.identity()
tops=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('Top_')]
T=[]
for o in tops:
    mw=o.matrix_world;vs=[mw@v.co for v in o.data.vertices]
    b=BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
    bm=bmesh.new();bm.from_mesh(o.data);bv=[mw@v.co for v in bm.verts if v.is_boundary];bm.free()
    kd=KDTree(max(1,len(bv)))
    for i,p in enumerate(bv):kd.insert(p,i)
    kd.balance();T.append((o.name,b,kd,len(bv)))
head=bpy.data.objects['Head'];me=head.data;ta=me.attributes['torso']
# the head and neck block the view down a neckline too
_hv=[head.matrix_world@v.co for v in me.vertices]
HB=BVHTree.FromPolygons(_hv,[tuple(p.vertices) for p in me.polygons if not all(ta.data[i].value for i in p.vertices)])
AY,AZ,XW=.01,1.41,.703
def origin(p):
    a=abs(p.x)
    if a>.13 and abs(p.z-AZ)<.09 or a>.2:return V((math.copysign(min(max(a,.13),XW),p.x),AY,AZ))
    return V((0,.005,min(max(p.z,1.0),1.44)))
EDGE=E('EDGE',45)/1000;X0=E('X0',.115);X1=E('X1',.31);Z0=E('Z0',1.40)
KB=me.shape_keys.key_blocks if me.shape_keys else None
cov={}
for v in me.vertices:
    if not ta.data[v.index].value:continue
    p=head.matrix_world@v.co
    if not(X0<abs(p.x)<X1 and p.z>Z0):continue
    if os.environ.get('ZONE','1')=='1':cov[v.index]=True;continue  # plain zone cut (default): the shoulder top is under every shirt
    o=origin(p);d=p-o;L=d.length
    if L<1e-6:continue
    d.normalize();ok=True
    # hidden from outside: every ray from the point out over the half-sphere round its outward direction hits this top
    t1=d.orthogonal().normalized();t2=d.cross(t1)
    dirs=[d]+[(d*math.cos(th)+(t1*math.cos(ph)+t2*math.sin(ph))*math.sin(th)).normalized() for th in (math.radians(25),math.radians(E('CONE',50))) for ph in [k*math.pi/6 for k in range(12)]]
    for n,b,kd,nb in T:
        for r in dirs:
            if b.ray_cast(p+r*.0005,r,.25)[0] is None and HB.ray_cast(p+r*.0005,r,.25)[0] is None:ok=False;break
        if not ok:break
    cov[v.index]=ok
bm=bmesh.new();bm.from_mesh(me)
dead=[f for f in bm.faces if all(cov.get(v.index,False) for v in f.verts)]
print('covered points',sum(cov.values()),'faces cut',len(dead))
bmesh.ops.delete(bm,geom=dead,context='FACES_ONLY')
loose=[v for v in bm.verts if not v.link_faces];bmesh.ops.delete(bm,geom=loose,context='VERTS')
bm.to_mesh(me);bm.free()
TI=[i for i,a in enumerate(me.attributes['torso'].data) if a.value]
print('BODY tris now',sum(len(p.vertices)-2 for p in me.polygons if all(me.attributes['torso'].data[i].value for i in p.vertices)))
for o in ex:bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
