# Leather jacket from the collared shirt: zip front worn open, thicker collar, white fitted tee built in underneath.
# python3 -I leather_build.py <collared blend> <fitted tee blend> <outdir>
import bpy,bmesh,sys,os,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
IN,TEEB,OUT=sys.argv[-3:];os.makedirs(OUT,exist_ok=True)
E=lambda k,d:float(os.environ.get(k,d))
COL=dict(body='#2e2119',trim='#b4b4b0',tee='#f1efe9')
if os.environ.get('COLS'):COL.update(json.loads(os.environ['COLS']))
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig']
ad=rig.animation_data;ad.action=None
for t in ad.nla_tracks:t.mute=False
sc.frame_set(1)
# ---- white fitted tee underneath ----
with bpy.data.libraries.load(TEEB,link=False) as (fr,to):to.objects=['Tee']
ut=to.objects[0];ut.name='Undershirt';ut.data.name='Undershirt';sc.collection.objects.link(ut)
ut.parent=rig
for m in ut.modifiers:
    if m.type=='ARMATURE':m.object=rig
for o in list(bpy.data.objects):
    if o.name.startswith('Marlowe_rig.'):bpy.data.objects.remove(o)
ub=bmesh.new();ub.from_mesh(ut.data)
bmesh.ops.delete(ub,geom=[f for f in ub.faces if min(abs(v.co.x) for v in f.verts)>E('USLV',.19)],context='FACES')
bmesh.ops.delete(ub,geom=[v for v in ub.verts if not v.link_faces],context='VERTS')
zb=min(v.co.z for v in ub.verts)
for v in ub.verts:
    if v.co.z<zb+.03:
        u=1-(v.co.z-zb)/.03;v.co.z+=E('ULIFT',.022)*u;v.co.x*=1-.04*u;v.co.y*=1-.06*u
ub.to_mesh(ut.data);ub.free()
UP=[v.co.copy() for v in ut.data.vertices];ubvh=BVHTree.FromPolygons(UP,[tuple(p.vertices) for p in ut.data.polygons])
# ---- jacket body: inflate the collared shirt off the tee ----
tee=bpy.data.objects['Tee'];bm=bmesh.new();bm.from_mesh(tee.data);bm.normal_update()
INF,MIN=E('INF',.008),E('MIN',.0065)
bm.verts.ensure_lookup_table();P0=np.array([v.co[:] for v in bm.verts])
for v in bm.verts:
    v.co=v.co+v.normal*INF
for it in range(3):
    for v in bm.verts:
        l,n,i,d=ubvh.find_nearest(v.co)
        if l is None or d>.06:continue
        s=(v.co-l).dot(n)
        if s<MIN:v.co=v.co+n*(MIN-s)
# ---- bomber sleeves: loose all the way to the wrist (no taper), turned-in cuff band so the hands look connected ----
CUFB=[]
if E('SLV',1):
    def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
    P=np.array([v.co[:] for v in bm.verts]);ax=np.abs(P[:,0])
    X0,X1,ADD=E('X0',.24),E('X1',.34),E('ADD',.006)
    f=ss((ax-X0)/(X1-X0));Q=P.copy()
    for i in np.where(f>0)[0]:
        sx=np.sign(P[i,0]);sl=(np.sign(P[:,0])==sx)&(np.abs(P[:,0]-P[i,0])<.015)&(ax>X0*.9)
        c=P[sl][:,1:].mean(0);d=P[i,1:]-c;r_=np.linalg.norm(d)
        if r_>1e-5:Q[i,1:]=c+d/r_*(r_+ADD*f[i])
    for v,q in zip(bm.verts,Q):v.co=V(q)
    be=[e for e in bm.edges if e.is_boundary and all(abs(v.co.x)>E('CX',.6) for v in e.verts)]
    old={v.index:P0[v.index] for e in be for v in e.verts}
    rr_=bmesh.ops.extrude_edge_only(bm,edges=be)
    for v in [g for g in rr_['geom'] if isinstance(g,bmesh.types.BMVert)]:
        src=[e.other_vert(v) for e in v.link_edges if e.other_vert(v).index in old]
        if not src:continue
        q=old[src[0].index].copy();sx=np.sign(q[0])
        sl=(np.sign(P0[:,0])==sx)&(np.abs(P0[:,0]-q[0])<.015);c=P0[sl][:,1:].mean(0);d=q[1:]-c;rr=np.linalg.norm(d)
        q[1:]=c+d/rr*max(rr-E('CIN',.003),.005);q[0]-=sx*E('CDEP',.006);v.co=V(q)
    CUFB=[g for g in rr_['geom'] if isinstance(g,bmesh.types.BMFace)];print('LEATHER cuff band faces',len(CUFB))
# ---- optional longer hem (blazer): extrude the torso hem down with a slight flare ----
if E('HEXT',0)>0:
    bm.verts.ensure_lookup_table()
    he=[e for e in bm.edges if e.is_boundary and all(v.co.z<1.0 and abs(v.co.x)<.3 for v in e.verts)]
    hv={v for e in he for v in e.verts};cx_,cy_=0.,np.mean([v.co.y for v in hv])
    zh=min(v.co.z for v in hv);HB=E('HBL',.08)
    for v in bm.verts:
        if abs(v.co.x)<.3 and v.co.z<zh+HB and abs(v.co.x)<.26:
            d=V((v.co.x-cx_,v.co.y-cy_,0))
            if d.length>1e-6:v.co+=d.normalized()*E('HPRE',.008)*(1-(v.co.z-zh)/HB)
    NSEG=int(E('HSEG',3));cur=he
    for k in range(NSEG):
        r=bmesh.ops.extrude_edge_only(bm,edges=cur)
        nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
        for v in nv:
            d=V((v.co.x-cx_,v.co.y-cy_,0));d=d.normalized() if d.length>1e-6 else V((0,0,0))
            v.co.z-=E('HEXT',0)/NSEG;v.co+=d*E('HFL',.006)/NSEG
        cur=[g for g in r['geom'] if isinstance(g,bmesh.types.BMEdge) and all(v in nv for v in g.verts)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
# ---- open front: two slanted cuts, zip tape strip on each edge ----
G0,G1,Z0,Z1,ZW=E('G0',.019),E('G1',.075),E('Z0',1.47),E('Z1',.96),E('ZW',.010)
def cut(gx0,gx1):
    p0=V((gx0,0,Z0));p1=V((gx1,0,Z1));d=p1-p0;n=V((d.z,0,-d.x)).normalized()
    geom=[f for f in bm.faces if f.calc_center_median().y<0 and abs(f.calc_center_median().x)<.16]
    gg=list({e for f in geom for e in f.edges})+list({v for f in geom for v in f.verts})+geom
    bmesh.ops.bisect_plane(bm,geom=gg,plane_co=p0,plane_no=n)
for s in (1,-1):
    cut(s*G0,s*G1);cut(s*(G0+ZW),s*(G1+ZW))
def gap(z):return G0+(G1-G0)*(Z0-z)/(Z0-Z1)
dele=[];zipf=[]
for f in bm.faces:
    c=f.calc_center_median()
    if c.y>=0 or abs(c.x)>.16:continue
    g=gap(min(max(c.z,Z1),Z0))
    if abs(c.x)<g-1e-4:dele.append(f)
    elif abs(c.x)<g+ZW-1e-4:zipf.append(f)
for f in zipf:f.material_index=1
bmesh.ops.delete(bm,geom=dele,context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
print('LEATHER cut faces',len(dele),'zip faces',len(zipf))
# thickness: leather panel, shell built outward so the inside stays off the tee
TH=E('THK',.0030)
if E('DEGEN',0)>0:bmesh.ops.dissolve_degenerate(bm,dist=E('DEGEN',0),edges=bm.edges[:]);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=E('DEGEN',0))
cb=set(CUFB);r=bmesh.ops.solidify(bm,geom=[f for f in bm.faces if f not in cb],thickness=TH)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
for v in bm.verts:
    if v.co.length>3:
        nb=[e.other_vert(v).co for e in v.link_edges if e.other_vert(v).co.length<3]
        if nb:v.co=sum(nb,V((0,0,0)))/len(nb);print('LEATHER fixed stray vert',v.index)
bm.to_mesh(tee.data);bm.free()
# ---- collar: drop placket/buttons, follow the jacket out, make it thicker ----
co=bpy.data.objects['Collar'];bm=bmesh.new();bm.from_mesh(co.data);bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index>=int(E('NCOLF',48))],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
# trim the collar where it runs past the top of the zip: it ends at each front edge
CG=E('CGAP',0.)
for sx in ((1,-1) if E('CTRIM',0) else ()):
    p0=V((sx*(G0+CG),0,Z0));p1=V((sx*(G1+CG),0,Z1));d=p1-p0;n=V((d.z,0,-d.x)).normalized()
    gg=[f for f in bm.faces if f.calc_center_median().y<0]
    bmesh.ops.bisect_plane(bm,geom=list({e for f in gg for e in f.edges})+list({v for f in gg for v in f.verts})+gg,plane_co=p0,plane_no=n)
ctr=[] if not E('CTRIM',0) else [f for f in bm.faces if f.calc_center_median().y<0 and abs(f.calc_center_median().x)<G0+CG+(G1-G0)*(Z0-min(Z0,f.calc_center_median().z))/(Z0-Z1)-1e-4]
bmesh.ops.delete(bm,geom=ctr,context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
print('LEATHER collar trimmed faces',len(ctr))
cx,cy=0.,np.mean([v.co.y for v in bm.verts])
# open the collar out with the wider opening: front verts slide sideways, fading to nothing at the sides
SPR=G0-E('GBASE',.019)
if SPR>0:
    ymin=min(v.co.y for v in bm.verts)
    for v in bm.verts:
        w=max(0.,(cy-v.co.y)/(cy-ymin));w=w*w*(3-2*w)
        v.co.x+=np.sign(v.co.x)*SPR*w*(1.0 if abs(v.co.x)<.07 else max(0,1-(abs(v.co.x)-.07)/.03))
R=np.array([np.hypot(v.co.x-cx,v.co.y-cy) for v in bm.verts]);r0,r1=R.min(),R.max()
for v,rr in zip(bm.verts,R):
    u=min(1,max(0,(rr-r0)/(r1-r0)/.6));rad=V((v.co.x-cx,v.co.y-cy,0)).normalized()
    v.co=v.co+rad*E('CINF',.008)*u
CTH=E('CTH',.006);dl=bm.verts.layers.deform.active;bm.verts.ensure_lookup_table()
OV=list(bm.verts);OF=[list(f.verts) for f in bm.faces];BE=[(e.verts[0],e.verts[1],e.link_faces[0]) for e in bm.edges if e.is_boundary]
nv={}
for v in OV:
    rad=V((v.co.x-cx,v.co.y-cy,0)).normalized();w=bm.verts.new(v.co+rad*CTH)
    if dl:w[dl]=v[dl]
    nv[v]=w
for f in OF:bm.faces.new([nv[v] for v in reversed(f)])
for a,b,f in BE:
    vs=list(f.verts);i=vs.index(a)
    if vs[(i+1)%len(vs)]==b:a,b=b,a
    try:bm.faces.new([a,b,nv[b],nv[a]])
    except ValueError:pass
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
bm.to_mesh(co.data);bm.free()
# ---- materials ----
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
def mat(n,h,r=.55):
    m=bpy.data.materials.new(n);m.use_nodes=True;pb=m.node_tree.nodes['Principled BSDF'];pb.inputs['Base Color'].default_value=lin(h);pb.inputs['Roughness'].default_value=r;pb.inputs['Specular IOR Level'].default_value=E('SPEC',.15) if n=='leather' else .5;m.use_backface_culling=False;return m
ml,mz,mw=mat('leather',COL['body'],E('ROUGH',.92)),mat('leather_zip',COL['trim'],.5),mat('tee_white',COL['tee'],.9)
mi=[p.material_index for p in tee.data.polygons]
tee.data.materials.clear();tee.data.materials.append(ml);tee.data.materials.append(mz)
for p,k in zip(tee.data.polygons,mi):p.material_index=min(k,1);p.use_smooth=True
co.data.materials.clear();co.data.materials.append(ml)
for p in co.data.polygons:p.material_index=0;p.use_smooth=True
ut.data.materials.clear();ut.data.materials.append(mw)
tr=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
TT=tr(tee)+tr(co)+tr(ut);AT=tr(bpy.data.objects['Arms'])
print('LEATHER tris jacket',tr(tee),'collar',tr(co),'tee',tr(ut),'total',TT)
nm=os.environ.get('NM','leather')
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/'+nm+'.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'/'+nm+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump({'tee':TT,'arms':AT,'name':os.environ.get('LABEL','Leather jacket'),'col':COL['body']},open(OUT+'/'+nm+'.json','w'))
