# Calloway Thrift hoodie on the relaxed long-sleeve base (same base as Mr. Wen's full-zip):
# hood lying on the back and shoulders, kangaroo pocket, two drawstrings, Wen-style cuffs + hem band (trim faces).
# python3 -I hoodie_build.py <relaxed long-sleeve blend> <outdir>
import bpy,bmesh,sys,os,math,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
IN,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
E=lambda k,d:float(os.environ.get(k,d))
MAIN=os.environ.get('MAIN','#6e7c8a');TRIM=os.environ.get('TRIM','#2c3038')
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig'];ad=rig.animation_data
for t in ad.nla_tracks:t.mute=True
ad.action=bpy.data.actions['Relaxed']
try:ad.action_slot=ad.action_suitable_slots[0]
except Exception:pass
sc.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
tee=bpy.data.objects['Tee'];TE=tee.evaluated_get(dg).data
TP=np.array([v.co[:] for v in TE.vertices])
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
def onshirt(q,off):
    q=np.array(q,float)
    for _ in range(3):
        loc,n,i,dd=bvh.find_nearest(V(q));q=np.array(loc[:])+np.array(n[:])*off
    return q
# ---------- neck rim (posed) ----------
bm=bmesh.new();bm.from_mesh(tee.data);bm.verts.ensure_lookup_table()
rim=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts if TP[v.index][2]>1.33 and abs(TP[v.index][0])<.15})
bm.free()
R=TP[rim];cx=R[:,0].mean();cy=R[:,1].mean();ang=np.arctan2(R[:,0]-cx,-(R[:,1]-cy))
o_=np.argsort(ang);a_=ang[o_];P_=R[o_]
a2=np.concatenate([a_-2*np.pi,a_,a_+2*np.pi]);P2=np.concatenate([P_,P_,P_]);r2=np.hypot(P2[:,0]-cx,P2[:,1]-cy)
def rim_at(th):return np.interp(th,a2,r2),np.interp(th,a2,P2[:,2])
# ---------- hood: a soft roll around the neck that drapes down the back ----------
NC=int(E('NC',32));ND=int(E('ND',8))
HB,HS,HF=E('HB',.20),E('HS',.075),E('HF',.012)    # how far it drapes: back, sides, front
UB,UF=E('UB',.040),E('UF',.010)                    # rise of the fold above the rim: back, front
SO=E('SO',.012);PUF=E('PUF',.030);TK=E('TK',.007)
ths=np.linspace(-np.pi,np.pi,NC,endpoint=False)
HP=[];HW=[]
for th in ths:
    r0,z0=rim_at(th);s,c=math.sin(th),-math.cos(th)
    b=(1-math.cos(th))/2            # 0 front .. 1 back
    sd=abs(math.sin(th))            # sides
    bk=b**1.6
    L=HF+(HS-HF)*min(1,sd*1.2)*(1-bk)+HB*bk
    up=UF+(UB-UF)*b**.8
    rad=np.array([s,c,0.])
    def P(r,z):return np.array([cx+r*s,cy+r*c,z])
    col=[P(r0-.003,z0-.006),P(r0+SO*.5,z0+up*.7),P(r0+SO,z0+up),P(r0+SO+.010+.004*b,z0+up*.75)]
    # drape: walk outward/down over the shirt, puffed in the middle, tucked at the edge
    nb=1-E('NAR',.35)*b      # pull the back part in toward the spine
    def drape(t):
        q=np.array(col[3])+rad*(L*.55*t*(1-bk))+np.array([0,0,-L*t*(.35+.65*bk)])+rad*(.03*t*bk)
        q[0]=cx+(q[0]-cx)*(1-(1-nb)*t)
        return q
    for k in range(1,ND+1):
        t=k/ND
        fold=E('FOLD',.007)*max(0.,math.sin(4*th+.6))*math.sin(math.pi*t)*b
        off=TK+PUF*math.sin(math.pi*min(1,t*1.1))**.7*(.35+.65*b)+fold
        if k==ND:off=E('EDG',.016)*(.6+.4*b)
        col.append(onshirt(drape(t),off))
    # rolled opening edge: tuck back under toward the neck
    col.append(onshirt(drape(1-E('ROLL',.10)),TK))
    # keep the fold from sinking: each drape row sits outside the one above in radius
    HP.append(col)
NR=len(HP[0]);HPA=np.array(HP)       # NC x NR x 3
# smooth along the ring so the hood is soft
for _ in range(int(E('HSM',3))):
    HPA[:,2:]=HPA[:,2:]*.5+(np.roll(HPA[:,2:],1,0)+np.roll(HPA[:,2:],-1,0))*.25
for j in range(NC):
    for r in range(4,NR):
        q=HPA[j,r];loc,n,i,dd=bvh.find_nearest(V(q));sd=(V(q)-loc).dot(n)
        mo=E('MINO',.008) if r<NR-1 else E('EMIN',.005)
        if sd<mo:HPA[j,r]=np.array(loc[:])+np.array(n[:])*mo
HFL=HPA.reshape(-1,3)
HWt=[tee_w(q) for q in HFL]
for j in range(NC):
    for r in range(4):
        i=j*NR+r;w={k:v*.55 for k,v in HWt[i].items()};w['neck']=w.get('neck',0)+.45;HWt[i]=w
# ---------- drawstrings ----------
DS=[];DSW=[]
if E('STR',1):
    r0f,z0f=rim_at(0.0)
    for sx in (-1,1):
        x=cx+sx*E('SX',.028);top=z0f-.004;ln=E('SL',.11);n=6
        for k in range(n):
            z=top-ln*k/(n-1)
            for dx in (-.0025,.0025):
                h=bvh.ray_cast(V((x+dx,-.5,z)),V((0,1,0)),1)
                DS.append(np.array(h[0][:])+np.array(h[1][:])*(E('SOFF',.006)))
# ---------- kangaroo pocket ----------
PK=[];PNX,PNZ=7,5
if E('POCK',1):
    z0,z1=E('PZ0',1.035),E('PZ1',1.15);w0,w1=E('PW0',.118),E('PW1',.085)
    for iz in range(PNZ):
        tz=iz/(PNZ-1);z=z0+(z1-z0)*tz;hw=w0+(w1-w0)*tz
        for ix in range(PNX):
            x=cx+hw*(2*ix/(PNX-1)-1)
            h=bvh.ray_cast(V((x,-.5,z)),V((0,1,0)),1)
            PK.append((np.array(h[0][:]),np.array(h[1][:])))
ALL=list(HFL)+DS
PKo=[p+n*E('POFF',.0045) for p,n in PK];PKi=[p+n*E('PIN',.0022) for p,n in PK]
ALL+=PKo+PKi
W=HWt+[tee_w(q) for q in ALL[len(HFL):]]
RST=unapply(np.array(ALL),W)
me=bpy.data.meshes.new('Hood');bm=bmesh.new();VV=[bm.verts.new(tuple(p)) for p in RST]
for j in range(NC):
    j2=(j+1)%NC
    for r in range(NR-1):
        bm.faces.new((VV[j*NR+r],VV[j2*NR+r],VV[j2*NR+r+1],VV[j*NR+r+1]))
nh=len(bm.faces)
o=len(HFL);nd=0
for s_ in range(len(DS)//12):
    b0=o+s_*12
    for k in range(5):
        a=b0+2*k;bm.faces.new((VV[a],VV[a+1],VV[a+3],VV[a+2]));nd+=1
o2=o+len(DS);npk=0;NPK=PNX*PNZ
if PK:
    O=lambda ix,iz:VV[o2+iz*PNX+ix];I=lambda ix,iz:VV[o2+NPK+iz*PNX+ix]
    for iz in range(PNZ-1):
        for ix in range(PNX-1):bm.faces.new((O(ix,iz),O(ix+1,iz),O(ix+1,iz+1),O(ix,iz+1)));npk+=1
    # walls: bottom, top, and the two slanted sides (the side slant is the hand opening, left open at the top half)
    for ix in range(PNX-1):
        bm.faces.new((I(ix,0),I(ix+1,0),O(ix+1,0),O(ix,0)));npk+=1
        bm.faces.new((O(ix,PNZ-1),O(ix+1,PNZ-1),I(ix+1,PNZ-1),I(ix,PNZ-1)));npk+=1
    for iz in range(PNZ-1):
        for ix,fl in ((0,1),(PNX-1,0)):
            q=(O(ix,iz),O(ix,iz+1),I(ix,iz+1),I(ix,iz))
            bm.faces.new(q if fl else q[::-1]);npk+=1
bm.to_mesh(me);bm.free()
ho=bpy.data.objects.new('Hood',me);sc.collection.objects.link(ho)
for vi,w in enumerate(W):
    for k,v in w.items():
        if v>1e-4:(ho.vertex_groups.get(k) or ho.vertex_groups.new(name=k)).add([vi],v,'REPLACE')
ho.parent=rig;ho.modifiers.new('Armature','ARMATURE').object=rig
# normals: hood faces point away from the neck axis / outward from the body; strings and pocket point forward
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.faces.ensure_lookup_table()
HF_=[f for f in bm.faces if f.index<nh];SF_=[f for f in bm.faces if nh<=f.index<nh+nd];PF_=[f for f in bm.faces if f.index>=nh+nd]
back=[f for f in HF_ if f.calc_center_median().y>cy+.06]
fl=[]
if back and sum(f.normal.y for f in back)<0:fl+=HF_
if SF_ and sum(f.normal.y for f in SF_)>0:fl+=SF_
if PF_ and sum(f.normal.y for f in PF_[:24])>0:fl+=PF_
bmesh.ops.reverse_faces(bm,faces=fl);bm.to_mesh(me);bm.free()
ad.action=None;sc.frame_set(1)
# ---------- materials ----------
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
def mat(n,h,r=.9):
    m=bpy.data.materials.new(n);m.use_nodes=True;pb=m.node_tree.nodes['Principled BSDF'];pb.inputs['Base Color'].default_value=lin(h);pb.inputs['Roughness'].default_value=r;return m
mb,mt=mat('hoodie',MAIN),mat('hoodie_trim',TRIM)
for m in (mb,mt):m.use_backface_culling=False
tee.data.materials.clear();tee.data.materials.append(mb);tee.data.materials.append(mt)
CUF,HEM=E('CUF',.635),E('HEM',1.005);nc=nhm=0
for p in tee.data.polygons:
    c=p.center
    if abs(c.x)>CUF:p.material_index=1;nc+=1
    elif abs(c.x)<.24 and c.z<HEM:p.material_index=1;nhm+=1
me.materials.append(mb);me.materials.append(mt)
for p in me.polygons:
    p.material_index=1 if nh<=p.index<nh+nd else 0
    p.use_smooth=p.index<nh or p.index>=nh+nd
tr=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
TT=tr(tee)+tr(ho);AT=tr(bpy.data.objects['Arms'])
print('HOODIE shirt',tr(tee),'hood+pocket+strings',tr(ho),'faces hood',nh,'strings',nd,'pocket',npk,'cuffs',nc,'hem',nhm)
nm=os.environ.get('NM','hoodie')
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/'+nm+'.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'/'+nm+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
j=json.load(open(IN[:-6]+'.json')) if os.path.exists(IN[:-6]+'.json') else {}
j.update({'tee':TT,'arms':AT,'name':'Hoodie','col':MAIN})
json.dump(j,open(OUT+'/'+nm+'.json','w'))
