# Add a folded shirt collar, a front button placket and buttons to a long-sleeve base shirt.
# python3 -I collar_add.py <in.blend> <outdir>   (env: CH back stand height, CF front, CW fall width, NC columns per side)
import bpy,bmesh,sys,os,math,json,numpy as np
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
IN,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
E=lambda k,d:float(os.environ.get(k,d))
CH,CF,CW,NC=E('CH',.030),E('CF',.022),E('CW',.034),int(E('NC',9))
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig'];ad=rig.animation_data
for t in ad.nla_tracks:t.mute=True
ad.action=bpy.data.actions['Relaxed']
try:ad.action_slot=ad.action_suitable_slots[0]
except Exception:pass
sc.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
tee=bpy.data.objects['Tee'];TE=tee.evaluated_get(dg).data
TP=np.array([v.co[:] for v in TE.vertices]);TR=np.array([v.co[:] for v in tee.data.vertices])
bvh=BVHTree.FromPolygons([V(q) for q in TP],[tuple(p.vertices) for p in TE.polygons])
MB={pb.name:np.array(pb.matrix@pb.bone.matrix_local.inverted()) for pb in rig.pose.bones}
tgi={g.index:g.name for g in tee.vertex_groups}
kd=KDTree(len(TP))
for i,q in enumerate(TP):kd.insert(V(q),i)
kd.balance()
def tee_w(q,n=3):
    acc={};tw=0
    for co,i,dd in kd.find_n(V(q),n):
        ww=1/(dd+1e-3);tw+=ww
        for g in tee.data.vertices[i].groups:acc[tgi[g.group]]=acc.get(tgi[g.group],0)+ww*g.weight
    return {k:v/tw for k,v in acc.items()}
def unapply(P,W):
    out=[]
    for p,w in zip(P,W):
        M=np.zeros((4,4));t=0
        for k,v in w.items():
            if k in MB:M+=v*MB[k];t+=v
        M/=t;out.append((np.linalg.inv(M)@np.append(p,1))[:3])
    return np.array(out)
# collar rim: tee boundary verts near the neck
bm=bmesh.new();bm.from_mesh(tee.data);bm.verts.ensure_lookup_table()
rim=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts if TP[v.index][2]>1.33 and abs(TP[v.index][0])<.15})
bm.free()
R=TP[rim];cx=R[:,0].mean();cy=R[:,1].mean()
ang=np.arctan2(R[:,0]-cx,-(R[:,1]-cy))  # 0 = front, + = character's left (x+)
def rim_at(th):
    # interpolate rim point at angle th (radius and height)
    o=np.argsort(ang);a=ang[o];P=R[o]
    a2=np.concatenate([a-2*np.pi,a,a+2*np.pi]);P2=np.concatenate([P,P,P])
    r=np.hypot(P2[:,0]-cx,P2[:,1]-cy)
    return np.interp(th,a2,r),np.interp(th,a2,P2[:,2])
print('rim verts',len(rim),'center',round(cx,4),round(cy,4))
def ray_down(x,y,z0):
    h=bvh.ray_cast(V((x,y,z0)),V((0,0,-1)),.2)
    return h
TH0=math.radians(E('TH0',14))
ths=np.linspace(TH0,2*math.pi-TH0,2*NC-1)  # front-left end, round the back, to the front-right end
rows=[[],[],[],[]]
for th in ths:
    r0,z0=rim_at(th);s,c=math.sin(th),-math.cos(th)
    f=(1+math.cos(th))/2  # 1 at front, 0 at back
    h=CH+(CF-CH)*f
    p0=np.array([cx+(r0-.002)*s,cy+(r0-.002)*c,z0-.004])
    SO=E('SO',-.006);p1=np.array([cx+(r0+SO)*s,cy+(r0+SO)*c,z0+h])
    p2=np.array([cx+(r0+SO+.005)*s,cy+(r0+SO+.005)*c,z0+h+.004])
    # fall: out over the shoulders, resting on the shirt
    ro=r0+CW*(1-.25*f)
    xo,yo=cx+ro*s,cy+ro*c
    hit=ray_down(xo,yo,1.7)
    zo=(hit[0].z if hit[0] else z0-.01)+.005
    p3=np.array([xo,yo,zo])
    if hit[0]:p3=np.array(hit[0][:])+np.array(hit[1][:])*E('FO',.005)
    rows[0].append(p0);rows[1].append(p1);rows[2].append(p2);rows[3].append(p3)
rows=[np.array(r) for r in rows]
# collar points at both front ends: drop the outer corner down and toward the middle
for j in (0,len(ths)-1):
    sg=1 if math.sin(ths[j])>0 else -1
    p=rows[3][j].copy();p[2]-=E('PT',.028);p[0]=cx+sg*E('PX',.022)
    h=bvh.ray_cast(V((p[0],p[1]-.1,p[2])),V((0,1,0)),.3)
    if h[0]:p=np.array(h[0][:])+np.array(h[1][:])*.005
    rows[3][j]=p
    rows[2][j]=rows[2][j]+np.array([0,-.002,0])
# keep the fall a little off the shirt everywhere (between columns too)
for j in range(len(ths)):
    loc,n,i,dd=bvh.find_nearest(V(rows[3][j]))
    if loc and (V(rows[3][j])-loc).dot(n)<E('FO',.005)*.8:rows[3][j]=np.array(loc[:])+np.array(n[:])*E('FO',.005)
# straight lower edge from each tip up to the shoulder (a clean point collar)
SK=int(E('STR',0))
if SK:
    n_=len(ths)
    for e0,dj in ((0,1),(n_-1,-1)):
        A=rows[3][e0];Bp=rows[3][e0+dj*(SK+1)]
        for k in range(1,SK+1):
            q=A+(Bp-A)*k/(SK+1);loc,n,i,dd=bvh.find_nearest(V(q))
            rows[3][e0+dj*k]=np.array(loc[:])+np.array(n[:])*E('TFO',.006)
# wing tips: lift the tip and its neighbour so the whole tip lies on top of the shirt
TFO=E('TFO',0)
if TFO:
    n_=len(ths)
    for j in (0,1,n_-2,n_-1):
        for it in range(3):
            loc,n,i,dd=bvh.find_nearest(V(rows[3][j]))
            rows[3][j]=np.array(loc[:])+np.array(n[:])*TFO
    # also keep the midpoints of the tip's edges above the shirt
    for j,k in ((0,1),(n_-1,n_-2)):
        for it in range(4):
            m=(rows[3][j]+rows[3][k])/2;loc,n,i,dd=bvh.find_nearest(V(m))
            sd=(V(m)-loc).dot(n)
            if sd<TFO*.7:
                dv=np.array(n[:])*(TFO*.7-sd);rows[3][j]+=dv;rows[3][k]+=dv
CP=np.concatenate(rows);NCOL=len(ths)
# placket strip + buttons on the shirt front
r0f,z0f=rim_at(0.0)
zs=np.linspace(z0f-.006,.99,int(E('PR',7)))
PX=E('PW',.014);PL=[]
for z in zs:
    for x in (cx-PX,cx,cx+PX):
        h=bvh.ray_cast(V((x,-.5,z)),V((0,1,0)),1)
        PL.append(np.array(h[0][:])+np.array(h[1][:])*E('PO',.0035) if h[0] else np.array((x,-.1,z)))
PL=np.array(PL);NPR=len(zs)
BZ=np.linspace(z0f-.03,1.03,int(E('NB',5)));BT=[];BC=[]
for z in BZ:
    h=bvh.ray_cast(V((cx,-.5,z)),V((0,1,0)),1);c=np.array(h[0][:]);n=np.array(h[1][:])
    u=np.cross(n,[0,0,1]);u/=np.linalg.norm(u);w=np.cross(n,u)
    BC.append(c+n*.0045)
    for k in range(6):
        a=2*math.pi*k/6;BT.append(c+n*.0045+.0055*(math.cos(a)*u+math.sin(a)*w))
BT=np.array(BT)
ALL=np.concatenate([CP,PL,np.array(BC),BT])
W=[tee_w(q) for q in ALL]
# stand verts: share some neck weight so the collar follows the neck
for i in range(NCOL*3):
    w={k:v*.7 for k,v in W[i].items()};w['neck']=w.get('neck',0)+.3;W[i]=w
RST=unapply(ALL,W)
me=bpy.data.meshes.new('Collar');bm=bmesh.new()
VV=[bm.verts.new(tuple(p)) for p in RST]
for r in range(3):
    for j in range(NCOL-1):
        a,b=r*NCOL+j,(r+1)*NCOL+j
        bm.faces.new((VV[a],VV[a+1],VV[b+1],VV[b]))
o=len(CP)
for r in range(NPR-1):
    for c in range(2):
        a=o+r*3+c;b=o+(r+1)*3+c;bm.faces.new((VV[a],VV[a+1],VV[b+1],VV[b]))
ob=o+len(PL);ot=ob+len(BC);btn=[]
for k in range(len(BC)):
    for m in range(6):
        f=bm.faces.new((VV[ob+k],VV[ot+k*6+m],VV[ot+k*6+(m+1)%6]));btn.append(f.index)
bm.to_mesh(me);bm.free()
co=bpy.data.objects.new('Collar',me);sc.collection.objects.link(co)
for p in me.polygons:p.use_smooth=True
# normals facing out from the body (checked in rest space)
cen=np.array([cx,cy,1.25]);fl=[]
for p in me.polygons:
    if np.dot(np.array(p.normal[:]),np.array(p.center[:])-np.array([p.center[0]*0+cen[0],cen[1],p.center[2]]))<0:fl.append(p.index)
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
bmesh.ops.reverse_faces(bm,faces=[bm.faces[i] for i in fl]);bm.to_mesh(me);bm.free()
for vi,w in enumerate(W):
    for k,v in w.items():
        if v>1e-4:(co.vertex_groups.get(k) or co.vertex_groups.new(name=k)).add([vi],v,'REPLACE')
co.parent=rig;co.modifiers.new('Armature','ARMATURE').object=rig
mt=tee.data.materials[0].copy();mt.name='collar';mt.use_backface_culling=False
me.materials.append(mt)
bmat=bpy.data.materials.new('buttons');bmat.use_nodes=True;bmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.52,.47,1)
me.materials.append(bmat)
nb=len(me.polygons)-len(btn)
for p in me.polygons:
    if p.index>=nb:p.material_index=1
TT=sum(len(p.vertices)-2 for p in tee.data.polygons);CT=sum(len(p.vertices)-2 for p in me.polygons)
AT=sum(len(p.vertices)-2 for p in bpy.data.objects['Arms'].data.polygons) if bpy.data.objects.get('Arms') else 0
print('COLLAR tris',CT,'shirt',TT,'arms',AT)
ad.action=None;sc.frame_set(1)
nm=os.environ.get('NAME','bw_d7_600')
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/'+nm+'.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'/'+nm+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump({'tee':TT+CT,'arms':AT,'sl_end':.7,'hem':.97,'name':'Collared shirt','col':'#e9e6df'},open(OUT+'/'+nm+'.json','w'))
