# Denim jacket from the approved leather jacket: denim fabric, Trim on collar/cuffs/hem band/front edges, two chest flap pockets.
# python3 -I denim_post.py <leather.blend> <out.blend>
import bpy,bmesh,sys,os,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
E=lambda k,d:float(os.environ.get(k,d))
COL=dict(body='#4a6b99',trim='#3a5480')
if os.environ.get('COLS'):COL.update(json.loads(os.environ['COLS']))
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]);sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig']
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
def setm(m,h,r):
    pb=m.node_tree.nodes['Principled BSDF'];pb.inputs['Base Color'].default_value=lin(h);pb.inputs['Roughness'].default_value=r;pb.inputs['Specular IOR Level'].default_value=.2
tee=bpy.data.objects['Tee'];me=tee.data
mb,mt=me.materials[0],me.materials[1];mb.name='denim';mt.name='denim_trim'
setm(mb,COL['body'],E('ROUGH',.95));setm(mt,COL['trim'],.9)
co=bpy.data.objects['Collar'];co.data.materials.clear();co.data.materials.append(mt)
# cuff and hem bands in Trim: cut a horizontal line for the hem band first
HC=E('HC',.99)
bm=bmesh.new();bm.from_mesh(me)
g=[f for f in bm.faces if abs(f.calc_center_median().x)<.24 and f.calc_center_median().z<HC+.08]
gg=list({e for f in g for e in f.edges})+list({v for f in g for v in f.verts})+g
bmesh.ops.bisect_plane(bm,geom=gg,plane_co=V((0,0,HC)),plane_no=V((0,0,1)))
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
bm.to_mesh(me);bm.free()
P=np.array([v.co[:] for v in me.vertices]);XM=np.abs(P[:,0]).max();ZH=P[np.abs(P[:,0])<.2][:,2].min()
CW,HW=E('CW',.045),E('HW',.04);nc=nh=0
for p in me.polygons:
    c=p.center
    if abs(c.x)>XM-CW:p.material_index=1;nc+=1
    elif abs(c.x)<.24 and c.z<HC:p.material_index=1;nh+=1
print('DENIM cuff faces',nc,'hem faces',nh,'XM',round(XM,3),'ZH',round(ZH,3))
# ---- chest flap pockets, both sides ----
TP=[v.co.copy() for v in me.vertices];bvh=BVHTree.FromPolygons(TP,[tuple(p.vertices) for p in me.polygons])
kd=KDTree(len(TP))
for i,q in enumerate(TP):kd.insert(q,i)
kd.balance()
pm=bpy.data.meshes.new('Pocket');po=bpy.data.objects.new('Pocket',pm);sc.collection.objects.link(po);po.parent=rig
for g in tee.vertex_groups:po.vertex_groups.new(name=g.name)
po.modifiers.new('Armature','ARMATURE').object=rig
bm=bmesh.new();dl=bm.verts.layers.deform.verify()
def surf(x,z):
    h=bvh.ray_cast(V((x,-.5,z)),V((0,1,0)),1.0);return h[0],h[1] if h[1].y<0 else -h[1]
def panel(X0,X1,Z0,Z1,OFF,TH,PB,mat,NX=6,NZ=6,zb=None):
    grid=[];base=[]
    for j in range(NZ):
        row=[];brow=[]
        for i in range(NX):
            x=X0+(X1-X0)*i/(NX-1);z0=zb(x) if zb else Z0;z=z0+(Z1-z0)*j/(NZ-1);l,n=surf(x,z)
            v=bm.verts.new(l+n*(OFF+TH));b=bm.verts.new(l+n*(OFF*PB))
            acc={};tw=0
            for _,k,dd in kd.find_n(l,3):
                w_=1/(dd+1e-3);tw+=w_
                for g in me.vertices[k].groups:acc[g.group]=acc.get(g.group,0)+w_*g.weight
            for k_,w_ in acc.items():v[dl][k_]=w_/tw;b[dl][k_]=w_/tw
            row.append(v);brow.append(b)
        grid.append(row);base.append(brow)
    fs=[]
    for j in range(NZ-1):
        for i in range(NX-1):fs.append(bm.faces.new([grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]]))
    ring=[(0,i) for i in range(NX)]+[(j,NX-1) for j in range(1,NZ)]+[(NZ-1,i) for i in range(NX-2,-1,-1)]+[(j,0) for j in range(NZ-2,0,-1)]
    for a in range(len(ring)):
        (j0,i0),(j1,i1)=ring[a],ring[(a+1)%len(ring)]
        fs.append(bm.faces.new([grid[j0][i0],base[j0][i0],base[j1][i1],grid[j1][i1]]))
    for f in fs:f.material_index=mat
PX0,PX1,PZ0,PZ1=E('PX0',.075),E('PX1',.14),E('PZ0',1.235),E('PZ1',1.325);OFF=E('POFF',.0045)
for s in (1,-1):
    a,b=sorted((s*PX0,s*PX1))
    panel(a,b,PZ0,PZ1,OFF,.002,E('PB',.7),0)
    fa,fb=sorted((s*(PX0-.003),s*(PX1+.003)))
    cxp=(fa+fb)/2;hw=(fb-fa)/2
    panel(fa,fb,PZ1-E('FH',.028),PZ1+.006,OFF+.0035,.002,.85,1,NX=7,NZ=3,zb=lambda x,cxp=cxp,hw=hw:PZ1-E('FH',.028)-E('FP',.02)*(1-abs(x-cxp)/hw))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(pm);bm.free()
pm.materials.append(mb);pm.materials.append(mt)
# ---- seams with double topstitching, and buttons (object Stitch) ----
sm_=bpy.data.meshes.new('Stitch');so=bpy.data.objects.new('Stitch',sm_);sc.collection.objects.link(so);so.parent=rig
for g in tee.vertex_groups:so.vertex_groups.new(name=g.name)
so.modifiers.new('Armature','ARMATURE').object=rig
bm=bmesh.new();dl=bm.verts.layers.deform.verify()
def wts(v,l):
    acc={};tw=0
    for _,k,dd in kd.find_n(l,3):
        w_=1/(dd+1e-3);tw+=w_
        for g in me.vertices[k].groups:acc[g.group]=acc.get(g.group,0)+w_*g.weight
    for k_,w_ in acc.items():v[dl][k_]=w_/tw
def hit(o,d):
    h=bvh.ray_cast(V(o),V(d),1.0)
    if h[0] is None:return None,None
    n=h[1] if h[1].dot(V(d))<0 else -h[1];return h[0],n
SOFF,SW=E('SOFF',.003),E('SW',.0018)
def ribbon(pts,mat=0,off=None):
    so_=SOFF if off is None else off
    P_=[hit(o,d) for o,d in pts];P_=[q for q in P_ if q[0] is not None]
    if len(P_)<2:return
    vs=[]
    for i,(l,n) in enumerate(P_):
        t=(P_[min(i+1,len(P_)-1)][0]-P_[max(i-1,0)][0]).normalized();sd=n.cross(t).normalized()*SW/2
        a=bm.verts.new(l+n*so_+sd);b=bm.verts.new(l+n*so_-sd);wts(a,l);wts(b,l);vs.append((a,b))
    for (a,b),(c,d) in zip(vs,vs[1:]):bm.faces.new([a,b,d,c]).material_index=mat
def front(x0,z0,x1,z1,N=8,dx=0.,dz=0.):
    return [((x0+(x1-x0)*k/N+dx,-.5,z0+(z1-z0)*k/N+dz),(0,1,0)) for k in range(N+1)]
def back(x0,z0,x1,z1,N=8,dz=0.):
    return [((x0+(x1-x0)*k/N,.5,z0+(z1-z0)*k/N+dz),(0,-1,0)) for k in range(N+1)]
DS=E('DS',.004)
def gapx(z):return E('G0',.042)+(.075-E('G0',.042))*(1.47-z)/(1.47-.96)+.010
YZ=E('YZ',1.352)
for s_ in (1,-1):
    # front yoke seam, from the front edge out toward the armhole, dipping a little
    x0=gapx(YZ)+.004
    for k in (0,1):ribbon(front(s_*x0,YZ-k*DS,s_*.19,YZ+.03-k*DS,10))
    # two vertical panel seams per side, from under the pocket down to the hem band
    for xs in (E('VX0',.086),E('VX1',.132)):
        for k in (-.5,.5):ribbon(front(s_*(xs+k*DS),PZ0-.008,s_*(xs+k*DS),E('HC',.99)+.011,10))
    # hem band and cuff top stitch
    ribbon(front(s_*(gapx(1.0)+.004),E('HC',.99)-.006,s_*.24,E('HC',.99)-.006,10),off=E('HOFF',.006))
for k in (0,1):ribbon(back(-.19,YZ+.03-k*DS,.19,YZ+.03-k*DS,16))
for k in (0,1):ribbon(back(-.2,E('HC',.99)-.006-k*DS,.2,E('HC',.99)-.006-k*DS,16),off=E('HOFF',.006))
# shoulder seams: along the top of each shoulder, rays from above
for s_ in (1,-1):ribbon([((s_*(.07+.15*k/8),0.0,2.0),(0,0,-1)) for k in range(9)])
# cuff stitch rings: rays toward the sleeve axis
SZ=np.mean([v.co.z for v in me.vertices if abs(v.co.x)>XM-.01]);SY=np.mean([v.co.y for v in me.vertices if abs(v.co.x)>XM-.01])
for s_ in (1,-1):
    xc=s_*(XM-E('CW',.045)-.004)
    ribbon([((xc,SY+.5*np.cos(a),SZ+.5*np.sin(a)),(0,-np.cos(a),-np.sin(a))) for a in np.linspace(0,2*np.pi,17)])
# buttons: metal discs
mm=bpy.data.materials.new('denim_button');mm.use_nodes=True;setm(mm,'#b9ab8a',.35);mm.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.8
ms=bpy.data.materials.new('denim_stitch');ms.use_nodes=True;setm(ms,COL.get('stitch','#c9a35f'),.8)
BR=E('BR',.0055)
def button(l,n,off):
    up=V((0,0,1)) if abs(n.z)<.9 else V((1,0,0));u=n.cross(up).normalized();w=n.cross(u)
    c=bm.verts.new(l+n*(off+.0015));wts(c,l);ring=[]
    for a in np.linspace(0,2*np.pi,9)[:-1]:
        q=bm.verts.new(l+n*off+(u*np.cos(a)+w*np.sin(a))*BR);wts(q,l);ring.append(q)
    for i in range(8):bm.faces.new([c,ring[i],ring[(i+1)%8]]).material_index=1
for s_ in (1,-1):
    cxp=s_*(PX0+PX1)/2;l,n=hit((cxp,-.5,PZ1-.012),(0,1,0));button(l,n,OFF+.0075)
    gx=gapx(.975)+.012;l,n=hit((s_*gx,-.5,.972),(0,1,0));button(l,n,E('HBO',.0065))
    xc=s_*(XM-.022);l,n=hit((xc,-.5,SZ),(0,1,0));button(l,n,.004)
for z in (1.37,1.27,1.17,1.07):
    l,n=hit((-(gapx(z)+.005),-.5,z),(0,1,0));button(l,n,.0035)
bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces if f.material_index==1])
bm.to_mesh(sm_);bm.free();sm_.materials.append(ms);sm_.materials.append(mm)
for p in sm_.polygons:p.use_smooth=False
for p in pm.polygons:p.use_smooth=False
tr=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
J=json.load(open(os.path.splitext(sys.argv[-2])[0]+'.json'))
J['tee']+=tr(po)+tr(so);J['name']=os.environ.get('LABEL','Denim jacket');J['col']=COL['body']
out=sys.argv[-1];bpy.ops.wm.save_as_mainfile(filepath=out)
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
rig.animation_data.action=None
bpy.ops.export_scene.gltf(filepath=out[:-6]+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump(J,open(out[:-6]+'.json','w'));print('DENIM pocket tris',tr(po),'total',J['tee'])
