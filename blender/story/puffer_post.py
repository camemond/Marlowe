# Puffer jacket from Mr. Wen's full-zip: roomiest fit, horizontal quilted channels with real puffing, turned-in cuff and hem bands.
# python3 -I puffer_post.py <in.blend> <out.blend>
import bpy,bmesh,sys,os,json,numpy as np
from mathutils import Vector as V
from mathutils.kdtree import KDTree
E=lambda k,d:float(os.environ.get(k,d))
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]);sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig']
tee=bpy.data.objects['Tee'];me=tee.data
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
SX=E('SX',.235)  # torso / sleeve split (rest T-pose, |x|)
# ---- quilting lines: torso horizontal planes (z), sleeve rings (x) ----
Z0,Z1,PZ=E('QZ0',.975),E('QZ1',1.43),E('PZ',.07);X0,X1,PX=E('QX0',SX),E('QX1',.63),E('PX',.065);SUB=int(E('SUB',4))
def cutset(a,b,p):
    n=max(1,round((b-a)/p));st=(b-a)/n;return [a+st*k/SUB for k in range(n*SUB+1)],st
zc,zst=cutset(Z0,Z1,PZ);xc,xst=cutset(X0,X1,PX)
def bis(geomf,co,no):
    gg=[f for f in bm.faces if geomf(f)]
    bmesh.ops.bisect_plane(bm,geom=list({e for f in gg for e in f.edges})+list({v for f in gg for v in f.verts})+gg,plane_co=co,plane_no=no)
def armpit(c):return abs(c.x)>E('APX',.14) and c.z>E('APZ',1.17) and abs(c.x)<E('APX2',.30)
for z in zc:bis(lambda f:abs(f.calc_center_median().x)<SX and not armpit(f.calc_center_median()),V((0,0,z)),V((0,0,1)))
for x in xc:
    for s in (1,-1):bis(lambda f,s=s:f.calc_center_median().x*s>SX-.01 and not armpit(f.calc_center_median()),V((s*x,0,0)),V((1,0,0)))
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=E('MRG',.009))
bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=.001)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
bm.verts.ensure_lookup_table();bm.normal_update()
P0=np.array([v.co[:] for v in bm.verts])
# ---- neckline fade (keep the collar seated) ----
rim=np.array([v.co[:] for e in bm.edges if e.is_boundary for v in e.verts if v.co.z>1.33 and abs(v.co.x)<.15])
INFT,INFS,AMP=E('INFT',.017),E('INFS',.017),E('AMP',.0095)
D=np.zeros((len(P0),3))
for v in bm.verts:
    p=v.co;ax=abs(p.x)
    dn=np.min(np.linalg.norm(rim-np.array(p[:]),axis=1)) if len(rim) else 1
    wn=min(1,dn/E('NF',.07));wn=wn*wn*(3-2*wn)
    if ax<SX:
        t=((p.z-Z0)%zst)/zst if Z0<=p.z<=Z1 else 0.
        base=INFT;wz=1-max(0,min(1,(.022-ax)/.022))  # no puff right at the zip
    else:
        t=((ax-X0)%xst)/xst if X0<=ax<=X1 else 0.;base=INFS;wz=1.
    sm=lambda u:max(0.,min(1.,u))**2*(3-2*max(0.,min(1.,u)))
    sf=sm((ax-.12)/.07)*sm((p.z-1.10)/.08) if ax<SX else (1-sm((ax-SX)/.09))
    wz*=1-E('SIDEF',1.0)*sf;base*=1-E('SIDEB',.45)*sf
    nz,nx=v.normal.z,abs(v.normal.x)
    if ax>=SX:u=max(0.,-nz)*sm((ax-SX)/.05);base*=1-E('UND',.75)*u;wz*=1-E('UNDP',.6)*u
    else:u=max(max(0.,nx-.3)/.7,sm((ax-E('SDX',.12))/.08))*sm((p.z-.99)/.06);base*=1-E('SDN',.85)*u;wz*=1-E('SDNP',.6)*u
    puff=AMP*np.sin(np.pi*t)**.75*wz
    amt=(base*(.2+.8*wn))+puff*wn
    D[v.index]=np.array(v.normal[:])*amt
for v in bm.verts:v.co=v.co+V(D[v.index])
# ---- turned-in cuff and hem bands back to the old (tight) openings ----
P0m={v.index:P0[v.index] for v in bm.verts}
be=[e for e in bm.edges if e.is_boundary and (all(abs(v.co.x)>E('CX',.6) for v in e.verts) or all(v.co.z<E('HZ',1.0) for v in e.verts))]
old={v.index:P0[v.index] for e in be for v in e.verts}
r=bmesh.ops.extrude_edge_only(bm,edges=be);nb=0
for v in [g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]:
    src=[e.other_vert(v) for e in v.link_edges if e.other_vert(v).index in old]
    if not src:continue
    q=old[src[0].index].copy()
    if abs(q[0])>E('CX',.6):q[0]-=np.sign(q[0])*E('CDEP',.008)
    else:q[2]+=E('HDEP',.008)
    v.co=V(q);nb+=1
for f in [g for g in r['geom'] if isinstance(g,bmesh.types.BMFace)]:f.material_index=1 if len(me.materials)>1 else 0;f.smooth=True
for f in bm.faces:f.smooth=True
bm.to_mesh(me);bm.free()
print('PUFFER channels torso',len(zc)//SUB,'sleeve',len(xc)//SUB,'band verts',nb)
# ---- collar + zip follow the shell: displacement of the nearest original shirt vert ----
rc=rim[:,:2].mean(0) if len(rim) else np.zeros(2)
kd=KDTree(len(P0))
for i,q in enumerate(P0):kd.insert(V(q),i)
kd.balance()
for nm in ('QZip','Chest_skin'):
    o=bpy.data.objects.get(nm)
    if not o:continue
    for v in o.data.vertices:
        acc=np.zeros(3);tw=0
        for co,i,dd in kd.find_n(v.co,4):w=1/(dd+1e-3);acc+=w*D[i];tw+=w
        d=acc/tw;d[2]=min(d[2],0.);rd=np.array([v.co.x-rc[0],v.co.y-rc[1],0.]);rn=np.linalg.norm(rd)
        if rn>1e-6:rd/=rn;dp=d@rd;d=d-min(0.,dp)*rd  # never toward the neck
        v.co=v.co+V(d)
# zip tape and pull sit on top of the puffed front
from mathutils.bvhtree import BVHTree
TB=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
qz=bpy.data.objects.get('QZip');zmax=rim[:,2].min()-.004 if len(rim) else 1.4;nz_=0
if qz:
    for it in range(2):
        for v in qz.data.vertices:
            if v.co.z>zmax or abs(v.co.x)>.04 or v.co.y>0:continue
            l,n,i,d=TB.find_nearest(v.co)
            if l is None:continue
            sd=(v.co-l).dot(n)
            if sd<E('ZCL',.0018):v.co=v.co+n*(E('ZCL',.0018)-sd);nz_+=1
print('PUFFER zip verts lifted',nz_)
tr=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
jp=os.path.splitext(sys.argv[-2])[0]+'.json';J=json.load(open(jp))
J['tee']=sum(tr(bpy.data.objects[n]) for n in ('Tee','QZip') if n in bpy.data.objects);J['name']=os.environ.get('LABEL','Puffer jacket')
print('PUFFER tris',J['tee'])
out=sys.argv[-1];bpy.ops.wm.save_as_mainfile(filepath=out)
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
rig.animation_data.action=None
bpy.ops.export_scene.gltf(filepath=out[:-6]+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump(J,open(out[:-6]+'.json','w'))
