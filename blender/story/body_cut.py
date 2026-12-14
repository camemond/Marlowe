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
# (14 Dec 2026, Cam: "only test with our new base clothing and items, all old items need to be redesigned": the old canvas and padded jackets are left out)
ex=grab(MD+'/Marlowe player hawaiian.blend',['Top_hawaii'])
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
EDGE=E('EDGE',45)/1000;X0=E('X0',.115);X1=E('X1',.33);Z0=E('Z0',1.39)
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
# a face goes when all its points are covered, or (zone cut) when its centre lies in the zone: faces straddling the zone's edge
# left skin poking out right at the edge of the hole (browser pick, 14 Dec)
def _inzone(c):return X0<abs(c.x)<X1 and c.z>Z0
dead=[f for f in bm.faces if all(cov.get(v.index,False) for v in f.verts) or (os.environ.get('ZONE','1')=='1' and _inzone(head.matrix_world@f.calc_center_median()) and all(ta.data[v.index].value for v in f.verts))]
print('covered points',sum(cov.values()),'faces cut',len(dead))
bmesh.ops.delete(bm,geom=dead,context='FACES_ONLY')
loose=[v for v in bm.verts if not v.link_faces];bmesh.ops.delete(bm,geom=loose,context='VERTS')
bm.to_mesh(me);bm.free()
# tuck the hole's rim under (14 Dec): the long faces left round the hole stretch past the zone and their points poked through
# the shirts in the browser. Rim points go RIM in toward their bone line, their neighbours half that, in the basis and every key.
RIM=E('RIM',9)/1000
ta=me.attributes['torso']  # the old handle points at freed memory after to_mesh (segfault)
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();tl=bm.verts.layers.bool.get('torso')
rim={v.index for v in bm.verts if v.is_boundary and v[tl] and v.co.z<1.475 and abs(v.co.x)<.69 and X0-.04<abs(v.co.x)<X1+.05}
nb={e.other_vert(v).index for i in rim for v in [bm.verts[i]] for e in v.link_edges}-rim
bm.free()
mw=head.matrix_world;mi=mw.inverted()
blocks=list(me.shape_keys.key_blocks) if me.shape_keys else []
for idx,amt in [(i,RIM) for i in rim]+[(i,RIM*.5) for i in nb if ta.data[i].value]:
    for data in [kb.data for kb in blocks] or [me.vertices]:
        p=mw@data[idx].co;o=origin(p);d=p-o;L=d.length
        if L>amt+.005:data[idx].co=mi@(o+d*((L-amt)/L))
    if blocks:me.vertices[idx].co=blocks[0].data[idx].co
print('rim points tucked',len(rim),'neighbours',len(nb))
TI=[i for i,a in enumerate(me.attributes['torso'].data) if a.value]
print('BODY tris now',sum(len(p.vertices)-2 for p in me.polygons if all(me.attributes['torso'].data[i].value for i in p.vertices)))
for o in ex:bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
