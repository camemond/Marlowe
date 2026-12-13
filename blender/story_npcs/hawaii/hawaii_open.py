# Hawaiian shirt, step 2b (13 Dec 2026, Cam: "Top 2 buttons should be undone"): open the neck into a V.
# Runs on collar_add.py's output (collar ends moved apart with TH0=34, PX=.075). In the rest pose:
# cuts a V out of the shirt front down to just above the third button, folds a lapel back along each side,
# drops the placket and the top two buttons above the V, and adds a skin chest patch inside the V
# (object 'Chest', joined into Skin_hawaii by hawaii_finish.py). Lapel faces get material slot 1 'lapel'.
# python3 -I hawaii_open.py <collar.blend> <out.blend>   env ZV (V bottom) 1.28, LW (lapel width at top) .030
import bpy,bmesh,sys,os,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
IN,OUT=sys.argv[-2:]
E=lambda k,d:float(os.environ.get(k,d))
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig'];rig.animation_data.action=None;sc.frame_set(1)
tee=bpy.data.objects['Tee'];co=bpy.data.objects['Collar']
NCOL=2*int(E('NC',9))-1
CV=np.array([v.co[:] for v in co.data.vertices])
cx=(CV[0,0]+CV[NCOL-1,0])/2
XN=abs(CV[0,0]-CV[NCOL-1,0])/2+.004  # V top half width = collar stand ends
ZT=max(CV[0,2],CV[NCOL-1,2])+.03;ZV=E('ZV',1.28)
print('V top half width',round(XN,4),'top',round(ZT,3),'bottom',ZV,'cx',round(cx,4))
TR=np.array([v.co[:] for v in tee.data.vertices])
bvh0=BVHTree.FromPolygons([V(q) for q in TR],[tuple(p.vertices) for p in tee.data.polygons])
kd=KDTree(len(TR))
for i,q in enumerate(TR):kd.insert(V(q),i)
kd.balance()
gi={g.index:g.name for g in tee.vertex_groups}
def wts(q,n=3):
    acc={};tw=0
    for c_,i,dd in kd.find_n(V(q),n):
        ww=1/(dd+1e-3);tw+=ww
        for g in tee.data.vertices[i].groups:acc[gi[g.group]]=acc.get(gi[g.group],0)+ww*g.weight
    return {k:v/tw for k,v in acc.items()}
def vx(z):return XN*np.clip((z-ZV)/(ZT-ZV),0,1)  # V half width at height z
FRONT=lambda c:c.y<-.035 and abs(c.x-cx)<.15 and c.z>ZV-.04
# 1) cut the V
bm=bmesh.new();bm.from_mesh(tee.data)
for sg in (1,-1):
    n=V((sg*(ZT-ZV),0,-XN)).normalized()
    fr=[f for f in bm.faces if FRONT(f.calc_center_median())]
    g=list({v for f in fr for v in f.verts})+list({e for f in fr for e in f.edges})+fr
    bmesh.ops.bisect_plane(bm,geom=g,plane_co=V((cx,0,ZV)),plane_no=n)
inV=lambda c:FRONT(c) and c.z>ZV and abs(c.x-cx)<vx(c.z)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if inV(f.calc_center_median())],context='FACES')
# 2) lapels: from the cut edge, folded back out over the shirt front, widest at the top, nothing at the V bottom
dl=bm.verts.layers.deform.verify()
on=lambda v:v.is_boundary and v.co.y<-.035 and ZV-.002<=v.co.z<ZT-.035 and abs(abs(v.co.x-cx)-vx(v.co.z))<.002
LW=E('LW',.030);lap=[];lapE=[]
for sg in (1,-1):
    vs=sorted([v for v in bm.verts if on(v) and (v.co.x-cx)*sg>=-1e-4],key=lambda v:v.co.z)
    if not vs or vs[0].co.z>ZV+.003:
        b=bm.verts.new((cx,min(v.co.y for v in bm.verts if v.is_boundary and abs(v.co.z-ZV)<.01 and v.co.y<-.035) if any(v.is_boundary and abs(v.co.z-ZV)<.01 and v.co.y<-.035 for v in bm.verts) else -.11,ZV))
        vs=[b]+vs
    perp=V((sg*(ZT-ZV),0,-XN)).normalized()  # outward, across the V line
    nv=[]
    for v in vs:
        t=np.clip((v.co.z-ZV)/(ZT-.035-ZV),0,1)
        q=v.co+perp*(LW*t)
        h=bvh0.ray_cast(V((q.x,-.5,q.z)),V((0,1,0)),1)
        if h[0]:q=h[0]+h[1]*(.0035+.003*t)
        nw=bm.verts.new(q)
        for k,w in v[dl].items():nw[dl][k]=w
        nv.append(nw)
    for a in range(len(vs)-1):
        f=bm.faces.new((vs[a],vs[a+1],nv[a+1],nv[a]));f.material_index=1;lap.append(f)
    print('lapel',sg,'points',len(vs))
bmesh.ops.recalc_face_normals(bm,faces=lap)
for f in lap:
    if f.normal.y>0:f.normal_flip()
bm.to_mesh(tee.data);bm.free()
ml=bpy.data.materials.new('lapel');tee.data.materials.append(ml)
# 3) collar: no placket or buttons above the V
bm=bmesh.new();bm.from_mesh(co.data);bm.faces.ensure_lookup_table()
NCF=3*(NCOL-1)
kill=[f for f in bm.faces if f.index>=NCF and f.calc_center_median().z>ZV]
bmesh.ops.delete(bm,geom=kill,context='FACES')
bm.verts.ensure_lookup_table()
for v in bm.verts:  # trim the placket's new top row to the V bottom
    if not v.link_faces:continue
    if v.co.z>ZV and v.co.z<ZV+.04 and abs(v.co.x-cx)<.02 and all(f.index>=NCF for f in v.link_faces):v.co.z=ZV
bm.to_mesh(co.data);bm.free()
nb=sum(1 for p in co.data.polygons if p.material_index==1)//6
print('buttons left',nb)
# 4) skin inside the V, only with CHEST=1: Cam had the torso built into the head instead (story/torso_add.py)
ct=0
if int(E('CHEST',0)):
    NR,NCx=6,5;pts=[];G=[]
    for r in range(NR):
        z=ZV-.012+(ZT-.012-(ZV-.012))*r/(NR-1);hw=vx(z)+.012;row=[]
        for k in range(NCx):
            x=cx-hw+2*hw*k/(NCx-1)
            h=bvh0.ray_cast(V((x,-.5,z)),V((0,1,0)),1)
            if h[0] and h[0].y<-.03:p=h[0]-h[1]*.009
            else:p=V((x,-.07,z))
            row.append(len(pts));pts.append(p)
        G.append(row)
    me=bpy.data.meshes.new('Chest');bm=bmesh.new();VV=[bm.verts.new(p) for p in pts]
    for r in range(NR-1):
        for k in range(NCx-1):bm.faces.new((VV[G[r][k]],VV[G[r][k+1]],VV[G[r+1][k+1]],VV[G[r+1][k]]))
    bm.normal_update()
    bmesh.ops.reverse_faces(bm,faces=[f for f in bm.faces if f.normal.y>0]);bm.to_mesh(me);bm.free()
    ch=bpy.data.objects.new('Chest',me);sc.collection.objects.link(ch)
    for vi,p in enumerate(pts):
        for k,w in wts(p).items():
            if w>1e-4:(ch.vertex_groups.get(k) or ch.vertex_groups.new(name=k)).add([vi],w,'REPLACE')
    ch.parent=rig;ch.modifiers.new('Armature','ARMATURE').object=rig
    for p in me.polygons:p.use_smooth=True
    me.materials.append(bpy.data.objects['Arms'].data.materials[0])
    ct=sum(len(p.vertices)-2 for p in me.polygons)
    #print('OPEN tee tris',sum(len(p.vertices)-2 for p in tee.data.polygons),'collar',sum(len(p.vertices)-2 for p in co.data.polygons),'chest',sum(len(p.vertices)-2 for p in me.polygons))
print('OPEN tee tris',sum(len(p.vertices)-2 for p in tee.data.polygons),'collar',sum(len(p.vertices)-2 for p in co.data.polygons),'chest',ct)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
