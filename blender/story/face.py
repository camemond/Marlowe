# Restored to the 18:42 version (Cam 19:06). The later neck fix, thinner hair and nose fix are in backup/face_v5_after_neck/.
# New face (Cam 12 Dec 18:21): level almond eyes with whites, iris, pupil and an upper lid line; a nose with a bridge and tip;
# a slight brow ridge with shallow eye sockets. Runs on a shaped head (after head_shapes.py, before facial_hair.py / hair.py).
# python3 -I face.py <in.blend> <out.blend>
import bpy,bmesh,sys,os,json,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
E=lambda k,d:float(os.environ.get(k,d))
IN,OUT=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig']
for o in [o for o in bpy.data.objects if o.name.startswith('Face')]:bpy.data.objects.remove(o)
hd=bpy.data.objects['Head'];me=hd.data
sm=lambda x:(lambda y:y*y*(3-2*y))(min(1.,max(0.,x)))
# eye centres from the old eye fans (material 1), brow centres from material 2
def centres(mi):
    vs={v for p in me.polygons if p.material_index==mi for v in p.vertices};pts=[me.vertices[i].co.copy() for i in vs]
    L=[p for p in pts if p.x<0];R=[p for p in pts if p.x>0]
    return [sum(L,V())/len(L),sum(R,V())/len(R)]
EYE=centres(1)
EY=sum(e.z for e in EYE)/2;EX=sum(abs(e.x) for e in EYE)/2   # level eyes: same height both sides
# 1) sockets and brow ridge: move Head verts along y
SOCK,RIDGE=E('SOCK',.0012),E('RIDGE',.0025)
for v in me.vertices:
    c=v.co
    if c.y>-.07:continue
    for sx in (-1,1):
        dx=(c.x-sx*EX)/.022;dz=(c.z-EY)/.016;r=math.sqrt(dx*dx+dz*dz)
        if r<1:c.y+=SOCK*sm(1-r)                                  # socket: pushed back
        dx2=(c.x-sx*(EX+.004))/.032;dz2=(c.z-(EY+.026))/.012;r2=math.sqrt(dx2*dx2+dz2*dz2)
        if r2<1:c.y-=RIDGE*sm(1-r2)                               # ridge above the eye: pulled forward
# 1b) jawline (Cam 18:31): a squarer chin, jaw corners pushed out and down, and a sharper turn from the jaw to the neck
JAW=E('JAW',1.)
def bump(c,cx,cy,cz,r):
    d=math.sqrt((abs(c.x)-cx)**2+(c.y-cy)**2+(c.z-cz)**2)/r;return sm(1-d) if d<1 else 0.
for v in me.vertices:
    c=v.co;sg=1 if c.x>=0 else -1
    w=bump(c,.072,-.030,1.571,.030)*JAW                           # jaw corner: out and down
    c.x+=sg*.012*w;c.z-=.006*w
    w=bump(c,.069,-.078,1.5865,.015)*JAW                          # jaw edge running forward to the chin
    c.x+=sg*.008*w;c.z-=.002*w
# the head's own old nose (one vertex poking out under the new nose) made a dark wedge under the nose (Cam 18:52):
# flatten it into the face, and the new nose below carries the whole shape
if E('OLDNOSE',0):
    on=[v for v in me.vertices if abs(v.co.x)<.012 and 1.60<v.co.z<1.63 and v.co.y<-.135]
    for v in on:
        nb=[me.vertices[i].co for e in me.edges if v.index in e.vertices for i in e.vertices if i!=v.index]
        v.co.y+=(sum(q.y for q in nb)/len(nb)-.002-v.co.y)*E('ONK',.6)
# the old triangle eyes were loose overlay fans: remove them (their centres were read above)
_bm=bmesh.new();_bm.from_mesh(me)
bmesh.ops.delete(_bm,geom=[f for f in _bm.faces if f.material_index==1],context='FACES')
bmesh.ops.delete(_bm,geom=[v for v in _bm.verts if not v.link_faces],context='VERTS')
_bm.to_mesh(me);_bm.free()
me.update()
bvh=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
def surf(x,z,off=0.):
    h=bvh.ray_cast(V((x,-.4,z)),V((0,1,0)),1)
    return V((x,h[0].y-off,z)) if h[0] else None
bm=bmesh.new();dl=bm.verts.layers.deform.verify();gi=[g.index for g in hd.vertex_groups if g.name=='head'][0]
MATS=[]
def mat(name,hexc,rough=.6):
    m=bpy.data.materials.new(name);m.use_nodes=True;pb=m.node_tree.nodes['Principled BSDF']
    c=[int(hexc[i:i+2],16)/255 for i in (1,3,5)];pb.inputs['Base Color'].default_value=[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
    pb.inputs['Roughness'].default_value=rough;MATS.append(m);return len(MATS)-1
skin=me.materials[0]
MATS.append(skin);M_SKIN=0
M_EYE=mat('eye_black','#0a0808',1.)
def nv(q):
    v=bm.verts.new(q);v[dl][gi]=1.;return v
def decal(pts2,off,mi):   # polygon (x,z list) laid on the face surface as a fan round its centre, off metres in front
    cx=sum(p[0] for p in pts2)/len(pts2);cz=sum(p[1] for p in pts2)/len(pts2);c=nv(surf(cx,cz,off))
    vs=[nv(surf(x,z,off)) for x,z in pts2]
    for i in range(len(vs)):
        f=bm.faces.new([c,vs[i],vs[(i+1)%len(vs)]]);f.material_index=mi
EW,EH,EHL=E('EW',.0115),E('EH',.0058),E('EHL',.0045)   # half width, upper and lower lid height
N=16
# eyes (Cam 18:31): same almond shape, flat and solid black, no whites, iris or lid line
for sx in (-1,1):
    cx=sx*EX;up=[];lo=[]
    for i in range(N+1):
        t=-1+2*i/N;x=cx+t*EW
        up.append((x,EY+EH*(1-t*t)**.75));lo.append((x,EY-EHL*(1-t*t)**.9))
    decal(up+lo[::-1][1:-1],.0014,M_EYE)
# 2) nose (Cam 18:31: feathered in): a height field over the skin. Its height falls smoothly to nothing at the sides and the top,
# and its edge sits just under the skin, so it rises out of the face with no seam. The underside turns back in above the mustache.
ZT=E('NZT',1.6125)
K=[(EY+.010,.0060,0.),(EY+.004,.0070,.0010),(EY-.008,.0078,.0030),(ZT+.012,.0088,.0058),(ZT+.0055,.0104,.0088),(ZT,.0124,.0108),(ZT-.0035,.0140,.0082),(ZT-.0055,.0128,.0040),(ZT-.0070,.0112,.0007),(1.590,.0100,.0006),(1.583,.0090,0.)]
NPK=E('NPK',1.6) if E('OLDNOSE',0) else 1.
def prof(z):
    for (z0,w0,p0),(z1,w1,p1) in zip(K,K[1:]):
        if z1<=z<=z0:
            t=sm((z0-z)/(z0-z1));return w0+(w1-w0)*t,(p0+(p1-p0)*t)*NPK
    return K[-1][1],0.
SPRD,SINK=E('NSPRD',1.9),E('NSINK',.0004)
NR,NC=int(E('NROWS',34)),int(E('NCOLS',17))
zs=[K[0][0]+(K[-1][0]-K[0][0])*j/(NR-1) for j in range(NR)]
rows=[]
for z in zs:
    w,p=prof(z);X=w*SPRD;r=[]
    for i in range(NC):
        u=-1+2*i/(NC-1);x=u*X;f=max(0.,1-u*u)**3
        s=surf(x,z);r.append(nv(V((x,s.y+SINK-(p+SINK)*f,z))))
    rows.append(r)
for j in range(NR-1):
    for i in range(NC-1):
        f=bm.faces.new([rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]]);f.material_index=M_SKIN
bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces if f.material_index==M_SKIN])
for f in bm.faces:
    if f.material_index==M_SKIN and f.normal.y>0:f.normal_flip()
# skin the face parts like the skin under them (the head mesh blends neck/head/chest), so they stay on the surface when walking
G={g.index:g.name for g in hd.vertex_groups}
def wts(q):
    loc,nrm,fi,d=bvh.find_nearest(q);P=me.polygons[fi];acc={};tot=0
    for vi in P.vertices:
        w=1/max(1e-5,(me.vertices[vi].co-loc).length);tot+=w
        for g in me.vertices[vi].groups:acc[g.group]=acc.get(g.group,0)+g.weight*w
    return {k:v/tot for k,v in acc.items()}
for v in bm.verts:
    v[dl].clear()
    for k,w in wts(v.co).items():
        if w>1e-4:v[dl][k]=w
fm=bpy.data.meshes.new('Face');bm.to_mesh(fm);bm.free()
for m in MATS:fm.materials.append(m)
ob=bpy.data.objects.new('Face',fm);sc.collection.objects.link(ob);ob.parent=rig
for g in hd.vertex_groups:ob.vertex_groups.new(name=g.name)
ob.modifiers.new('Armature','ARMATURE').object=rig
for p in fm.polygons:p.use_smooth=(p.material_index==M_SKIN and E('NSMOOTH',1)==1)
J=json.load(open(os.path.splitext(IN)[0]+'.json'));J['face']='v3 flat black almond eyes, feathered nose, brow ridge (restored 19:06)'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
rig.animation_data.action=None
bpy.ops.export_scene.gltf(filepath=OUT[:-6]+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump(J,open(OUT[:-6]+'.json','w'));print('FACE',EX,EY,len(fm.polygons))
