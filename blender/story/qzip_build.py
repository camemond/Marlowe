# Mr. Wen's quarter-zip pullover on the approved long-sleeve base: stand collar, short front zip, cuffs, hem band, sleeve pinstripes.
# python3 -I qzip_build.py <long-sleeve blend (fin/bw_d6_600.blend)> <outdir>
import bpy,bmesh,sys,os,math,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
IN,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
E=lambda k,d:float(os.environ.get(k,d))
COL=dict(body='#e9e5da',trim='#5a1712',zip='#9a948a',pull='#5a5a5c')
if os.environ.get('COLS'):COL.update(json.loads(os.environ['COLS']))
PFX=os.environ.get('PFX','wen_')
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
def mkkd(P):
    k=KDTree(len(P))
    for i,q in enumerate(P):k.insert(V(q),i)
    k.balance();return k
kdP,kdR=mkkd(TP),mkkd(TR)
def tee_w(q,kd=None,n=3):
    kd=kd or kdP;acc={};tw=0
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
# ---------- stand collar (posed): closed band, inner face, rounded top, outer face down onto the shirt ----------
bm=bmesh.new();bm.from_mesh(tee.data);bm.verts.ensure_lookup_table()
rim=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts if TP[v.index][2]>1.33 and abs(TP[v.index][0])<.15})
bm.free()
R=TP[rim];cx=R[:,0].mean();cy=R[:,1].mean();ang=np.arctan2(R[:,0]-cx,-(R[:,1]-cy))
o_=np.argsort(ang);a_=ang[o_];P_=R[o_]
a2=np.concatenate([a_-2*np.pi,a_,a_+2*np.pi]);P2=np.concatenate([P_,P_,P_]);r2=np.hypot(P2[:,0]-cx,P2[:,1]-cy)
def rim_at(th):return np.interp(th,a2,r2),np.interp(th,a2,P2[:,2])
NC=int(E('NC',24));CH,CF,SO,TH=E('CH',.050),E('CF',.042),E('SO',.010),E('THK',.006)
ths=np.linspace(0,2*np.pi,NC,endpoint=False)
rows=[[] for _ in range(5)];FLAT=os.environ.get('FLAT')=='1'
for th in ths:
    r0,z0=rim_at(th);s,c=math.sin(th),-math.cos(th);f=(1+math.cos(th))/2;h=CH+(CF-CH)*f
    def P(r,z):return np.array([cx+r*s,cy+r*c,z])
    rows[0].append(P(r0-.002,z0-.004))          # inside, under the shirt rim
    rows[1].append(P(r0+SO-.002,z0+h-.004))      # inner top
    rows[2].append(P(r0+SO+TH*.5,z0+h+.001))     # rounded top edge
    rows[3].append(P(r0+SO+TH,z0+h-.006))        # outer top
    ro=r0+SO+TH+.002
    q=P(ro,z0+.002);loc,n,i,dd=bvh.find_nearest(V(q))
    if loc is not None and (V(q)-loc).dot(n)<.003:q=np.array(loc[:])+np.array(n[:])*.003
    rows[4].append(q)                            # outer bottom, resting on the shirt
    if FLAT:  # collar tipped over: a flat ring lying on the shirt around the neckline
        T=E('FT',.0064);ri=r0+SO-.002;ro=ri+h
        def top(r,t=T):
            q=P(r,z0+.004);loc,n,i,dd=bvh.find_nearest(V(q))
            return np.array(loc[:])+np.array(n[:])*t if loc is not None else q
        ri=r0+SO-.002-E('RIN',0.)
        rows[1][-1]=P(ri,z0+T*.5)
        rows[2][-1]=top(ri+.002)
        rows[3][-1]=top(ro)
        rows[4][-1]=top(ro+.002,.0015)
        if E('VTIP',0):  # bring the front middle down to a point at the top of the zip
            r0f_,z0f_=rim_at(0.0);zq=z0f_-E('FZT',.012)
            hz=bvh.ray_cast(V((cx,-.5,zq)),V((0,1,0)),1);ZQ=np.array(hz[0][:]);ZN=np.array(hz[1][:])
            a=abs(((th+math.pi)%(2*math.pi))-math.pi)
            ui=max(0.,1-a/E('VTI',.9));uo=max(0.,1-a/E('VTO',.55))
            for rr,u,t_ in ((0,ui,-.004),(1,ui,T*.5),(2,ui,T),(3,uo,T),(4,uo,.0015)):
                if u>0:rows[rr][-1]=rows[rr][-1]*(1-u)+(ZQ+ZN*t_)*u
COLLARED=bpy.data.objects.get('Collar') is not None
CP=np.zeros((0,3)) if COLLARED else np.concatenate([np.array(r) for r in rows])
NCr=0 if COLLARED else NC
# ---------- short zip down the front (posed) ----------
r0f,z0f=rim_at(0.0);ZL=E('ZL',.13)
if os.environ.get('ZBOT')=='hem':
    fz=TP[(np.abs(TP[:,0]-cx)<.02)&(TP[:,1]<cy)];ZL=z0f-(fz[:,2].min()+E('ZHU',.004));print('ZIPHEM',fz[:,2].min(),ZL)
zt=(z0f-.002) if COLLARED else (z0f-E('FZT',.016) if FLAT else z0f+CF-.006);zs=np.linspace(zt,z0f-ZL,int(E('ZR',8)));ZW=E('ZW',.0028);ZP=[]
def front(x,z,off):
    h=bvh.ray_cast(V((x,-.5,z)),V((0,1,0)),1)
    if h[0] is None:return np.array((x,-.12,z)),np.array((0,-1.,0))
    return np.array(h[0][:])+np.array(h[1][:])*off,np.array(h[1][:])
for z in zs:
    for x in (cx-ZW,cx+ZW):
        if z>z0f:  # on the collar's outer face
            r_,_z=rim_at(0.0);t=(z-z0f)/CF;p=np.array([cx+(x-cx),cy-(r0f+SO+TH+.0015+(.002)*(1-t)),z])
        else:p=front(x,z,.0028+E('ZTOP',.0)*max(0.,1-(z0f-z)/E('ZTOPL',.04)))[0]
        ZP.append(p)
ZP=np.array(ZP);NZ=len(zs)
# zip pull: small tab hanging from the top
pc,pn=front(cx,z0f-.004,.004);pc=front(cx,zt-.004,.0045)[0] if (COLLARED or FLAT) else np.array([cx,cy-(r0f+SO+TH+.004),zt-.004])
if COLLARED or FLAT:
    zb=zt-.004;PT=[front(cx-.004,zb,.0045)[0],front(cx+.004,zb,.0045)[0],front(cx+.003,zb-.016,.0045)[0],front(cx-.003,zb-.016,.0045)[0]]
else:PT=[pc+np.array([-.004,0,0]),pc+np.array([.004,0,0]),pc+np.array([.003,-.001,-.016]),pc+np.array([-.003,-.001,-.016])]
ALL=np.concatenate([CP,ZP,np.array(PT)])
W=[tee_w(q) for q in ALL]
for i in range(NCr*5):
    if i<NC*4:w={k:v*.6 for k,v in W[i].items()};w['neck']=w.get('neck',0)+.4;W[i]=w
RST=unapply(ALL,W)
me=bpy.data.meshes.new('QZip');bm=bmesh.new();VV=[bm.verts.new(tuple(p)) for p in RST]
for r in range(4 if NCr else 0):
    for j in range(NC):
        a,b=r*NC+j,r*NC+(j+1)%NC;c_,d_=a+NC,b+NC
        bm.faces.new((VV[a],VV[b],VV[d_],VV[c_]))
o=len(CP);zf=[]
for r in range(NZ-1):
    a=o+2*r;b=o+2*(r+1);zf.append(bm.faces.new((VV[a],VV[a+1],VV[b+1],VV[b])))
o2=o+len(ZP);pf=bm.faces.new([VV[o2+k] for k in range(4)])
bm.to_mesh(me);bm.free()
qz=bpy.data.objects.new('QZip',me);sc.collection.objects.link(qz)
for vi,w in enumerate(W):
    for k,v in w.items():
        if v>1e-4:(qz.vertex_groups.get(k) or qz.vertex_groups.new(name=k)).add([vi],v,'REPLACE')
qz.parent=rig;qz.modifiers.new('Armature','ARMATURE').object=rig
NCF=4*NCr
# (pose kept for the stripes)
# outward normals (rest space)
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
fl=[]
for f in bm.faces:
    c=f.calc_center_median();d=V((c.x-cx,c.y-cy,0))
    if NCr==0:
        if f.normal.y>0:fl.append(f)
    elif f.index<NC:  # inner face of the collar points in toward the neck
        if f.normal.dot(d)>0:fl.append(f)
    elif f.normal.dot(d)<0:fl.append(f)
bmesh.ops.reverse_faces(bm,faces=fl);bm.to_mesh(me);bm.free()
for p in me.polygons:p.use_smooth=True
# ---------- sleeve pinstripes (rest pose, along the top of each sleeve) ----------
RB=BVHTree.FromPolygons([V(q) for q in TR],[tuple(p.vertices) for p in tee.data.polygons])
bm=bmesh.new();hw=E('PW',.0026);NS=int(E('NS',12));SP=[]
for sx in (-1,1):
    for yy in (-.011,.011):
        prev=None
        for k in range(NS):
            X0=E('SX0',.17);x=sx*(X0+(.66-X0)*(k/(NS-1))**E('SXP',1.0));row=[]
            for dy in (-hw,hw):
                h=RB.ray_cast(V((x,yy+dy,1.75)),V((0,0,-1)),.6)
                if h[0] is None:break
                row.append(bm.verts.new(h[0]+h[1]*E('SOFF',.0035)))
            if len(row)<2:prev=None;continue
            if prev:bm.faces.new((prev[0],prev[1],row[1],row[0]) if sx>0 else (prev[1],prev[0],row[0],row[1]))
            prev=row
sme=bpy.data.meshes.new('Pinstripes');bm.to_mesh(sme);bm.free()
so=bpy.data.objects.new('Pinstripes',sme);sc.collection.objects.link(so)
# re-seat each stripe vertex on the shirt as it is in the standing pose, then map it back
def Mof(w):
    M=np.zeros((4,4));t=0
    for k,v in w.items():
        if k in MB:M+=v*MB[k];t+=v
    return M/t
SW=[tee_w(v.co[:],kdR) for v in sme.vertices];PP=[]
for v,w in zip(sme.vertices,SW):
    q=(Mof(w)@np.append(np.array(v.co[:]),1))[:3]
    for it in range(2):
        loc,n,i,dd=bvh.find_nearest(V(q));q=np.array(loc[:])+np.array(n[:])*E('SOFF',.0035)
    PP.append(q)
RR=unapply(np.array(PP),SW)
for v,r in zip(sme.vertices,RR):v.co=V(r)
for v in sme.vertices:
    for k,w_ in SW[v.index].items():
        if w_>1e-4:(so.vertex_groups.get(k) or so.vertex_groups.new(name=k)).add([v.index],w_,'REPLACE')
so.parent=rig;so.modifiers.new('Armature','ARMATURE').object=rig
for p in sme.polygons:p.use_smooth=True
# ---------- V cut: open the shirt front inside the collar's V, with a skin chest piece behind ----------
CHEST=None
if FLAT and E('VTIP',0) and E('VCUT',0):
    IE=np.array(rows[int(E('VROW',2))]);IE=IE[IE[:,1]<cy]
    IE=IE[np.argsort(IE[:,0])]
    r0f_,z0f_=rim_at(0.0);zq=z0f_-E('FZT',.012)
    def edge_z(x):return np.interp(x,IE[:,0],IE[:,2],left=9,right=9)
    # refine the shirt around the V first, so the cut can follow the collar
    bm=bmesh.new();bm.from_mesh(tee.data);bm.faces.ensure_lookup_table()
    reg=[f for f in bm.faces if (lambda c:c[1]<cy and abs(c[0]-cx)<.10 and c[2]>zq-.03)(TP[[v.index for v in f.verts]].mean(0))]
    ed=list({e for f in reg for e in f.edges})
    bmesh.ops.subdivide_edges(bm,edges=ed,cuts=int(E('VSUB',3)),use_grid_fill=True)
    bm.to_mesh(tee.data);bm.free()
    dg=bpy.context.evaluated_depsgraph_get();TP=np.array([v.co[:] for v in tee.evaluated_get(dg).data.vertices])
    bm=bmesh.new();bm.from_mesh(tee.data);bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table()
    cut=[]
    for f in bm.faces:
        c=TP[[v.index for v in f.verts]].mean(0)
        vz=TP[[v.index for v in f.verts]];above=sum(1 for q in vz if q[2]>edge_z(q[0])-E('VCM',.001) and q[2]>zq-.004)
        if c[1]<cy and abs(c[0]-cx)<.09 and above>=E('VNA',2):cut.append(f)
    # chest skin from the cut faces, pushed in
    cb=bmesh.new();vm={}
    dl=bm.verts.layers.deform.verify();cdl=cb.verts.layers.deform.verify()
    for f in cut:
        for v in f.verts:
            if v.index not in vm:
                nv=cb.verts.new(v.co-v.normal*E('VSK',.005));[nv[cdl].__setitem__(k_,w_) for k_,w_ in v[dl].items()];vm[v.index]=nv
        cb.faces.new([vm[v.index] for v in f.verts])
    # grow the skin piece one ring outward so the cut edge has skin under it
    bmesh.ops.delete(bm,geom=cut,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(tee.data);bm.free()
    cm=bpy.data.meshes.new('Chest_skin');cb.to_mesh(cm);cb.free()
    CHEST=bpy.data.objects.new('Chest_skin',cm);sc.collection.objects.link(CHEST)
    for g in tee.vertex_groups:CHEST.vertex_groups.new(name=g.name)
    CHEST.parent=rig;CHEST.modifiers.new('Armature','ARMATURE').object=rig
    sk=bpy.data.objects['Arms'].data.materials[0];cm.materials.append(sk)
    for p_ in cm.polygons:p_.use_smooth=True
    print('VCUT faces',len(cut))
ad.action=None;sc.frame_set(1)
# ---------- materials: body, trim (cuffs + hem band painted on the shirt faces), zip ----------
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
def mat(n,h,r=.85):
    m=bpy.data.materials.new(PFX+n);m.use_nodes=True;pb=m.node_tree.nodes['Principled BSDF'];pb.inputs['Base Color'].default_value=lin(h);pb.inputs['Roughness'].default_value=r;return m
mb,mt,mz,mp=mat('track',COL['body']),mat('track_trim',COL['trim']),mat('track_zip',COL['zip'],.5),mat('zip_pull',COL['pull'],.4)
mt.use_backface_culling=False
tee.data.materials.clear();tee.data.materials.append(mb);tee.data.materials.append(mt)
CUF,HEM=E('CUF',.635),E('HEM',1.005);nc=nh=0
for p in tee.data.polygons:
    c=p.center
    if abs(c.x)>CUF:p.material_index=1;nc+=1
    elif abs(c.x)<.24 and c.z<HEM:p.material_index=1;nh+=1
me.materials.append(mt);me.materials.append(mz);me.materials.append(mp)
for p in me.polygons:p.material_index=0 if p.index<NCF else (1 if p.index<NCF+NZ-1 else 2)
sme.materials.append(mt)
if COLLARED:
    # keep the point collar in maroon; drop the button placket and buttons
    co=bpy.data.objects['Collar'];bm=bmesh.new();bm.from_mesh(co.data);bm.faces.ensure_lookup_table()
    NCOLF=int(E('NCOLF',48))
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index>=NCOLF],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(co.data);bm.free();co.data.materials.clear();co.data.materials.append(mt)
    for p in co.data.polygons:p.material_index=0
if len(sme.vertices)==0:bpy.data.objects.remove(so);so=None
tr=lambda o:0 if o is None else sum(len(p.vertices)-2 for p in o.data.polygons)
TT=tr(tee)+tr(qz)+tr(so)+(tr(bpy.data.objects['Collar']) if COLLARED else 0);AT=tr(bpy.data.objects['Arms'])
print('QZIP shirt',tr(tee),'collar+zip',tr(qz),'stripes',tr(so),'total',TT,'cuff faces',nc,'hem faces',nh)
nm=os.environ.get('NM','qzip_wen')
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/'+nm+'.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'/'+nm+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump({'tee':TT,'arms':AT,'name':os.environ.get('LABEL','Quarter-zip, Mr. Wen'),'col':COL['body']},open(OUT+'/'+nm+'.json','w'))
