# Upper torso under the shirts (13 Dec 2026, Cam: "finish the player torso underneath the shirt as part of the
# head neck shoulders"). Until now nothing was under a top, so an open neck (Manny's Hawaiian shirt) needed a
# skin patch on the shirt itself. This builds a closed skin shell from the head's neck flare down to the belly,
# kept inside every top (all story tops, the base sweatshirt and the Hawaiian shirt, in the rest pose) and joins
# it into Head (material skin). Weighted from the plain tee. Shoulders stop where the head's flare covers them.
# python3 -I torso_add.py <models dir> [out.blend]   (default: overwrites "Marlowe player story parts.blend")
#   env GAP (mm inside the closest top) 9, GAPS (extra at the sides) 40, ZB (bottom) 1.06, ZTOP 1.40, NA (points round) 20, NZ (rings) 8
import bpy,bmesh,sys,os,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
E=lambda k,d:float(os.environ.get(k,d))
MD=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else [a for a in sys.argv[1:] if os.path.isdir(a)][0]
SP=MD+'/Marlowe player story parts.blend'
OUT=[a for a in sys.argv[1:] if a.endswith('.blend')]
OUT=OUT[0] if OUT else SP
bpy.ops.wm.open_mainfile(filepath=SP);sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig']
if rig.animation_data:rig.animation_data.action=None
def grab(f,names):
    with bpy.data.libraries.load(f,link=False) as (s,d):d.objects=names
    for o in d.objects:sc.collection.objects.link(o)
    return d.objects
head=bpy.data.objects['Head']
if 'torso' in head.data.attributes:sys.exit('Head already has a torso')
extra=grab(MD+'/Marlowe player rigged.blend',['Top_hoodie'])+grab(MD+'/Marlowe player hawaiian.blend',['Top_hawaii'])
tops=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('Top_')]
print('tops',len(tops))
TB=[]
for o in tops:
    P=[o.matrix_world@v.co for v in o.data.vertices];TB.append(BVHTree.FromPolygons(P,[tuple(p.vertices) for p in o.data.polygons]))
pl=bpy.data.objects['Top_plain'];PP=np.array([(pl.matrix_world@v.co)[:] for v in pl.data.vertices])
kd=KDTree(len(PP))
for i,q in enumerate(PP):kd.insert(V(q),i)
kd.balance();gi={g.index:g.name for g in pl.vertex_groups}
def wts(q,n=4):
    acc={};tw=0
    for c_,i,dd in kd.find_n(V(q),n):
        ww=1/(dd+1e-3);tw+=ww
        for g in pl.data.vertices[i].groups:acc[gi[g.group]]=acc.get(gi[g.group],0)+ww*g.weight
    return {k:v/tw for k,v in acc.items()}
GAP=E('GAP',9)/1000;ZB=E('ZB',1.06);NA=int(E('NA',20));NZ=int(E('NZ',8))
# body axis at each height: middle of the plain tee's slice
def axis(z):
    s=PP[(np.abs(PP[:,2]-z)<.03)&(np.abs(PP[:,0])<.22)]
    return np.array([(s[:,0].min()+s[:,0].max())/2,(s[:,1].min()+s[:,1].max())/2])
HB=BVHTree.FromPolygons([head.matrix_world@v.co for v in head.data.vertices],[tuple(p.vertices) for p in head.data.polygons])
# the head's neck flare: its bottom edge loop (radius and height by angle round the body)
hb=bmesh.new();hb.from_mesh(head.data)
BL=np.array([(head.matrix_world@v.co)[:] for v in {v for e in hb.edges if e.is_boundary for v in e.verts}]);hb.free()
BL=BL[BL[:,2]<1.40];c0=axis(1.36)
BA=np.arctan2(BL[:,0]-c0[0],-(BL[:,1]-c0[1]));BR=np.hypot(BL[:,0]-c0[0],BL[:,1]-c0[1]);o=np.argsort(BA)
BA,BR,BZ=BA[o],BR[o],BL[o,2]
def flare(a):
    a=(a+math.pi)%(2*math.pi)-math.pi;A=np.concatenate([BA-2*math.pi,BA,BA+2*math.pi])
    return float(np.interp(a,A,np.tile(BR,3))),float(np.interp(a,A,np.tile(BZ,3)))
ZTOP=E('ZTOP',1.33)
rings=[]
for r in range(NZ):
    last=r==NZ-1;row=[]
    z=ZB+(ZTOP-ZB)*r/(NZ-2) if not last else 0
    for k in range(NA):
        a=2*math.pi*k/NA;d=V((math.sin(a),-math.cos(a),0))  # k=0 at the front
        fr,fz=flare(a)
        if last:  # top ring: tucked just inside the flare's bottom edge
            row.append(V((c0[0],c0[1],fz+.006))+d*(fr-.004));continue
        zz=min(z,fz-.012);c=axis(min(zz,1.36));o=V((c[0],c[1],zz));best=.30
        for b in TB:
            h=b.ray_cast(o,d,.4)
            if h[0] is not None:best=min(best,h[3])
        rr=max(.02,best-GAP-E('GAPS',40)/1000*math.sin(a)**2)  # sides tucked in more: the shirt sides follow the arms
        rr=min(rr,.17 if zz<1.27 else fr-.006)  # under the T-pose arms a ray can miss every top
        t=min(1,max(0,(zz-1.25)/(fz-.012-1.25)))  # blend into the flare so there's no lip
        rr=rr+(fr-.003-rr)*t*t*math.cos(a)**2  # front and back only; the sides stay tucked under the arms
        row.append(o+d*rr)
    rings.append(row)
me=bpy.data.meshes.new('Torso');bm=bmesh.new()
VV=[[bm.verts.new(p) for p in row] for row in rings]
for r in range(NZ-1):
    for k in range(NA):bm.faces.new((VV[r][k],VV[r][(k+1)%NA],VV[r+1][(k+1)%NA],VV[r+1][k]))
bot=bm.verts.new(V((*axis(ZB),ZB-.01)))
for k in range(NA):bm.faces.new((VV[0][(k+1)%NA],VV[0][k],bot))
bm.normal_update()
cen=lambda f:f.calc_center_median()
fl=[f for f in bm.faces if f.normal.dot(cen(f)-V((*axis(min(cen(f).z,1.36)),cen(f).z)))<0]
bmesh.ops.reverse_faces(bm,faces=fl);bm.to_mesh(me);bm.free()
to=bpy.data.objects.new('Torso',me);sc.collection.objects.link(to);to.parent=rig
to.matrix_world=head.matrix_world.copy()
mi=to.matrix_world.inverted()
for v in me.vertices:v.co=mi@v.co
for vi,v in enumerate(me.vertices):
    w0=wts(to.matrix_world@v.co);z=(to.matrix_world@v.co).z
    if z<1.30:  # below the armpits the torso follows the body only
        arm=sum(w for k,w in w0.items() if k.startswith(('upper_arm','shoulder')));w0={k:w for k,w in w0.items() if not k.startswith(('upper_arm','shoulder'))}
        w0['chest']=w0.get('chest',0)+arm
    for k,w in w0.items():
        if w>1e-4:(to.vertex_groups.get(k) or to.vertex_groups.new(name=k)).add([vi],w,'REPLACE')
for p in me.polygons:p.use_smooth=True
skin=[m for m in head.data.materials if m and m.name.startswith('skin')][0];me.materials.append(skin)
at=me.attributes.new('torso','BOOLEAN','POINT')
for i in range(len(me.vertices)):at.data[i].value=True
tt=sum(len(p.vertices)-2 for p in me.polygons)
for o in extra:bpy.data.objects.remove(o)
for o in sc.objects:o.select_set(False)
to.select_set(True);head.select_set(True);bpy.context.view_layer.objects.active=head;bpy.ops.object.join()
print('TORSO tris',tt,'head now',sum(len(p.vertices)-2 for p in head.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
