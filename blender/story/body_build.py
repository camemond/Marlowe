# The skin body under the clothes (13 Dec 2026, Cam: "All of these pieces need to connect smoothly while also working with
# all shirts. Then let's start with 1" = upper arms; "keep the body low on triangles 200-600ish ... players will always wear clothes").
# One closed-up skin piece: neck stub (inside the head's neck), shoulders, torso to the waist (inside the jeans) and both arms
# to the wrists (inside the hands), replacing the old torso shell (torso_add.py) and the Head's flat neck flare.
# Built as a signed distance field (torso rings + tapered arms + neck + shoulder bridges, smooth-unioned), a skin-modifier
# template projected onto it, decimated to TRIS and cut open at the neck and wrists. Weights from the plain long sleeve (arms and
# torso) and the Head (neck).
# v2 (13 Dec, Cam: "make the upper arms as big as possible without poking through. Also the torso should fit as close to the shirt
# as possible because right now shirts look like they're floating above the torso"): the natural shape is now as big as the tee
# (upper arms up to 55 mm), and the body is fitted per shirt: shape key Fit_<top> pulls every point to GAP inside that top only
# (like the plate carriers' Fit_ keys; the page turns on the worn top's key). The basis fits inside every top and both jackets
# (worn under the jackets and with no shirt). Shape key Heavy is Manny's belly field (the same one his shirt and jeans get).
# python3 -I body_build.py <models dir> <out story parts blend>   env TRIS (decimate target) 540, GAP mm 4, RES mm 4
import bpy,bmesh,sys,os,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from skimage import measure
E=lambda k,d:float(os.environ.get(k,d))
MD,OUT=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=MD+'/Marlowe player story parts.blend');sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig']
if rig.animation_data:rig.animation_data.action=None
def grab(f,names):
    with bpy.data.libraries.load(f,link=False) as (s,d):d.objects=names
    for o in d.objects:sc.collection.objects.link(o)
    return d.objects
# (14 Dec 2026, Cam: "only test with our new base clothing and items, all old items need to be redesigned": the old canvas and padded jackets are left out)
extra=grab(MD+'/Marlowe player hawaiian.blend',['Top_hawaii'])
tops=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('Top_')]
TB=[BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]) for o in tops]
GAP=E('GAP',4)/1000;RES=E('RES',4)/1000
AY,AZ=.01,1.41            # arm axis (T pose, along x)
ZB,ZT=1.0,1.43           # torso bottom (inside the jeans) and top of the torso rings
NZ_TOP=1.50              # neck stub top (cut later inside the head's neck)
XW=.703                  # wrists (cut inside the hands)
# ---- natural shape
TZ=[ZB,1.06,1.12,1.20,1.28,1.34,1.40,ZT+.02]
THW=[.21,.21,.22,.23,.23,.23,.22,.17]     # half width
TF=[-.15,-.15,-.15,-.15,-.15,-.15,-.14,-.10]  # front (y)
TBK=[.15,.15,.15,.15,.15,.15,.14,.11]   # back (y)
AX=[.10,.16,.22,.28,.34,.38,.42,.47,.52,.57,.62,.66,.69,.72]
AR=[.058,.056,.053,.050,.047,.045,.043,.041,.038,.035,.031,.027,.024,.023]  # v4 (14 Dec, Cam: "change the width of Manny's upper arm to remove the dent entirely"): fuller upper arm running straight on from the shoulder, tapering evenly
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
x=np.arange(-.74,.74+1e-9,RES);y=np.arange(-.17,.17+1e-9,RES);z=np.arange(.96,1.52+1e-9,RES)
X,Y,Z=np.meshgrid(x,y,z,indexing='ij')
hw=np.interp(Z,TZ,THW);fr=np.interp(Z,TZ,TF);bk=np.interp(Z,TZ,TBK);cy=(fr+bk)/2;hd=(bk-fr)/2
P=4.0  # superellipse: boxy-round torso
q=(np.abs(X)/hw)**P+(np.abs(Y-cy)/hd)**P
dt=(q**(1/P)-1)*np.minimum(hw,hd)
dt=np.maximum(dt,ZB-Z)                  # flat bottom (rounded by the union below)
dt=np.maximum(dt,Z-(ZT+.02))
ax=np.abs(X);r=np.interp(ax,AX,AR)
da=np.sqrt((Y-AY)**2+(Z-AZ)**2)-r
da=np.maximum(da,ax-.72);da=np.maximum(da,.11-ax)
# neck: ellipse a little inside the head's neck (head: front 51, side 57, back 67 mm from 0,0)
ncy=.008;nrx=.0555;nry=.0575  # the head's neck less 1.5 mm, so the head's cut edge sits right on the body
dn=np.sqrt((X/nrx)**2+((Y-ncy)/nry)**2)*min(nrx,nry)-min(nrx,nry)
dn=np.maximum(dn,np.maximum(1.36-Z,Z-NZ_TOP))
# shoulder bridges (trapezius into the deltoid), one per side: capsule from the neck base to the shoulder
def cap(p0,p1,rad):
    p0=np.array(p0);p1=np.array(p1);d=p1-p0;L2=d@d
    t=np.clip(((X-p0[0])*d[0]+(Y-p0[1])*d[1]+(Z-p0[2])*d[2])/L2,0,1)
    return np.sqrt((X-p0[0]-t*d[0])**2+(Y-p0[1]-t*d[1])**2+(Z-p0[2]-t*d[2])**2)-rad
ds=np.minimum(cap((.03,.012,1.418),(.17,.012,1.414),.05),cap((-.03,.012,1.418),(-.17,.012,1.414),.05))
D=smin(dt,ds,.03);D=smin(D,da,.035);D=smin(D,dn,.02)
D=np.maximum(D,np.abs(X)-XW-.02)
# ---- clean low-poly topology: a skin-modifier template (spine, neck, shoulders, arms) with one subdivision, then every point is
# moved onto the distance field's surface. (Marching cubes + decimate gave a noisy triangle soup.)
from scipy.ndimage import map_coordinates
G=np.gradient(D,RES)
def Dat(P):
    I=[(P[:,0]-x[0])/RES,(P[:,1]-y[0])/RES,(P[:,2]-z[0])/RES]
    return map_coordinates(D,I,order=1,mode='nearest'),np.stack([map_coordinates(g,I,order=1,mode='nearest') for g in G],1)
def project(P,it=12):
    for _ in range(it):
        d,g=Dat(P);n2=(g*g).sum(1)[:,None]+1e-9;P=P-(d[:,None]*g/n2)*.8
    return P
SK=[('w',(0,.01,.985)),('c',(0,.0,1.24)),('n0',(0,.008,1.425)),('n1',(0,.008,1.50))]
EG=[('w','c'),('c','n0'),('n0','n1')]
SR={'w':(.15,.11),'b':(.15,.11),'c':(.17,.11),'n0':(.08,.06),'n1':(.05,.05)}
for s_ in (1,-1):
    pre='L' if s_>0 else 'R'
    for k,(xx,rr) in enumerate([(.12,.058),(.26,.051),(.38,.045),(.47,.041),(.76,.022)]):
        SK.append((pre+str(k),(s_*xx,AY,AZ)));SR[pre+str(k)]=(rr,rr)
        EG.append(('n0' if k==0 else pre+str(k-1),pre+str(k)))
nm=[k for k,_ in SK];me=bpy.data.meshes.new('Body');me.from_pydata([p for _,p in SK],[(nm.index(a_),nm.index(b_)) for a_,b_ in EG],[]);me.update()
bo=bpy.data.objects.new('Body',me);sc.collection.objects.link(bo);bpy.context.view_layer.objects.active=bo;bo.select_set(True)
mk=bo.modifiers.new('sk','SKIN');mk.use_smooth_shade=True;mk.branch_smoothing=E('BSM',.6)
for i,v in enumerate(me.skin_vertices[0].data):v.radius=SR[nm[i]]
me.skin_vertices[0].data[0].use_root=True
bpy.ops.object.modifier_apply(modifier='sk')
ms=bo.modifiers.new('sub','SUBSURF');ms.levels=int(E('SUB',1));bpy.ops.object.modifier_apply(modifier='sub')
for _ in range(3):
    P=np.array([v.co[:] for v in me.vertices]);P=project(P)
    for v,p in zip(me.vertices,P):v.co=p
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.4,use_axis_x=True,use_axis_y=True,use_axis_z=True);bm.to_mesh(me);bm.free()
P=np.array([v.co[:] for v in me.vertices]);P=project(P)
for v,p in zip(me.vertices,P):v.co=p
print('template tris',sum(len(p.vertices)-2 for p in me.polygons))
bm=bmesh.new();bm.from_mesh(me)
def cut(co,no):
    g=bm.verts[:]+bm.edges[:]+bm.faces[:]
    bmesh.ops.bisect_plane(bm,geom=g,plane_co=co,plane_no=no,clear_outer=True)
cut((0,0,E('NECKCUT',1.485)),(0,0,1));cut((XW,0,0),(1,0,0));cut((-XW,0,0),(-1,0,0))
bm.to_mesh(me);bm.free()
nt=sum(len(p.vertices)-2 for p in me.polygons)
if nt>E('TRIS',540):  # the shoulder hub of the skin template is dense: collapse it down to the budget, keep it on the surface
    bpy.ops.object.select_all(action='DESELECT');bo.select_set(True);bpy.context.view_layer.objects.active=bo
    m=bo.modifiers.new('d','DECIMATE');m.use_symmetry=True;m.symmetry_axis='X';m.ratio=E('TRIS',540)/nt;bpy.ops.object.modifier_apply(modifier='d')
    for _ in range(2):
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.3,use_axis_x=True,use_axis_y=True,use_axis_z=True);bm.to_mesh(me);bm.free()
        bm=bmesh.new();bm.from_mesh(me);bv=[v.is_boundary for v in bm.verts];bm.free()
        P=np.array([v.co[:] for v in me.vertices]);Q=project(P)
        for v,p,q,isb in zip(me.vertices,P,Q,bv):v.co=p if isb else q
# ---- fit inside the tops: ray from the skeleton (torso axis, or the arm axis) out through each point. The neck stub (inside the
# head's neck) and the cut wrist and neck rings stay where they are.
def origin(p):
    a=abs(p.x)
    if a>.13 and abs(p.z-AZ)<.09 or a>.2:return V((math.copysign(min(max(a,.13),XW),p.x),AY,AZ))
    zz=min(max(p.z,ZB),1.44);return V((0,float(np.interp(zz,TZ,[(f+b)/2 for f,b in zip(TF,TBK)])),zz))
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
NB=[[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
FIXED=[v.is_boundary or (v.co.z>1.45 and abs(v.co.x)<.1) for v in bm.verts];bm.free()
P0=[v.co.copy() for v in me.vertices]
def fit_to(bvhs,gap=GAP,rounds=4):
    P=[p.copy() for p in P0]
    def pull():
        n=0
        for i,p in enumerate(P):
            if FIXED[i]:continue
            o=origin(p);d=p-o;L=d.length
            if L<1e-6:continue
            d.normalize();best=L
            for b in bvhs:
                h=b.ray_cast(o,d,L+gap+.01)
                if h[0] is not None and h[3]-gap<best:best=h[3]-gap
            if best<L:P[i]=o+d*max(best,.01);n+=1;p=P[i]
            # and the nearest cloth: a point on the outside of it (or closer than gap) goes to gap inside it. Rays from the
            # skeleton run along the shoulder tops and missed points poking up through them.
            for b in bvhs:
                q,nn,_,dd=b.find_nearest(p,.02)
                # only cloth facing away from the bone line (the shell round this point), not a sleeve's underside next to the torso
                if q is not None and nn.dot(d)>.2 and (p-q).dot(nn)>-gap:p=q-nn*gap;P[i]=p;n+=1
        return n
    for _ in range(rounds):
        pull()
        Q=[p.copy() for p in P]
        for i in range(len(P)):
            if FIXED[i] or not NB[i]:continue
            c=sum((P[j] for j in NB[i]),V())/len(NB[i]);Q[i]=P[i].lerp(c,.35)
        P=Q
    pull();return roundarms(P)
# arms stay round (14 Dec, Cam: the dent): past the shoulder each ring of the arm is scaled as a whole round the arm's line,
# by the smallest amount any of its points needed, never below ARMMIN of the plain arm; per-point pulls dug grooves.
ARMMIN=E('ARMMIN',.92)
def armpt(i):
    p=P0[i];return abs(p.x)>.16 and not FIXED[i]
def roundarms(P):
    bins={}
    for i in range(len(P)):
        if not armpt(i):continue
        p0=P0[i];ax=V((p0.x,AY,AZ));r0=(p0-ax).length;r=(P[i]-ax).length
        if r0<1e-6:continue
        k=(p0.x>0,int(abs(p0.x)/.02));bins.setdefault(k,[]).append(r/r0)
    # a ring takes its 25th percentile, not its tightest point: one sleeve seam close to the arm used to shrink the whole ring
    bins={k:sorted(v)[len(v)//4] for k,v in bins.items()}
    sm={}
    for (sd,b),v in bins.items():  # smooth along the arm so the taper stays even
        nb=[bins.get((sd,b+d)) for d in (-2,-1,1,2)];nb=[x for x in nb if x is not None]
        sm[(sd,b)]=max(ARMMIN,min(v,(v*2+sum(nb))/(2+len(nb))))
    Q=list(P)
    for i in range(len(P)):
        if not armpt(i):continue
        p0=P0[i];k=(p0.x>0,int(abs(p0.x)/.02))
        if k not in sm:continue
        ax=V((p0.x,AY,AZ));r0=(p0-ax).length;rr=r0*sm[k];rf=(P[i]-ax).length
        rr=max(min(rr,rf),rr-.004)  # a point the ring still leaves outside its own cloth goes in at most 4 mm
        q=ax+(p0-ax)*(rr/max(r0,1e-6));w=min(1,max(0,(abs(p0.x)-.16)/.06));w=w*w*(3-2*w)
        Q[i]=P[i].lerp(q,w)
    return Q
TOPN=[o.name for o in tops]
BASE=fit_to(TB)
for v,p in zip(me.vertices,BASE):v.co=p
bo.shape_key_add(name='Basis')
for n,b in zip(TOPN,TB):
    if n in ('Top_canvas_jacket','Top_padded_jacket'):continue  # jackets hide the shirt: the body under them is the basis
    k=bo.shape_key_add(name=n.replace('Top_','Fit_'),from_mix=False);F=fit_to([b])
    for d,p in zip(k.data,F):d.co=p
    print('key',k.name,'mean out from basis mm',round(1000*sum((p-q).length for p,q in zip(F,BASE))/len(F),1))
# Heavy (Manny): the belly field from fatten.py / export3d.py, on the basis
def _g(d2,s_):return math.exp(-d2/(2*s_*s_))
def _cl(x_,a=0,b=1):return max(a,min(b,x_))
def _sm(x_):x_=_cl(x_);return x_*x_*(3-2*x_)
def heavy(co):
    x_,y_,z_=co;k=_g(x_*x_*.5+(z_-1.08)**2,.14)*(1-_sm((abs(x_)-.26)/.06))
    if y_<.03:y_-=.1*k*_cl((.03-y_)/.12)
    x_*=1+.16*k;y_*=1+.06*k;return V((x_,y_,z_))
k=bo.shape_key_add(name='Heavy',from_mix=False)
for d,p in zip(k.data,BASE):d.co=heavy(p)
# ---- weights: plain long sleeve (it covers torso and arms), the Head for the neck
def kdof(o,flt=None):
    PP=[(i,o.matrix_world@v.co) for i,v in enumerate(o.data.vertices) if not flt or flt(o.matrix_world@v.co)]
    kd=KDTree(len(PP))
    for j,(i,q) in enumerate(PP):kd.insert(q,i)
    kd.balance();return kd,{g.index:g.name for g in o.vertex_groups}
LS=bpy.data.objects['Top_longsleeve'];head=bpy.data.objects['Head']
KL=kdof(LS);KH=kdof(head,lambda q:1.43<q.z<1.52)
def wts(o,K,q,n=4):
    kd,gi=K;acc={};tw=0
    for c_,i,dd in kd.find_n(q,n):
        w=1/(dd+1e-3);tw+=w
        for g in o.data.vertices[i].groups:acc[gi[g.group]]=acc.get(gi[g.group],0)+w*g.weight
    return {k:v/tw for k,v in acc.items()}
bo.parent=rig
for vi,v in enumerate(me.vertices):
    q=v.co.copy();w=wts(LS,KL,q)
    if q.z<1.30 and abs(q.x)<.17:  # below the armpits the torso follows the body only
        arm=sum(x_ for k,x_ in w.items() if k.startswith(('upper_arm','shoulder')));w={k:x_ for k,x_ in w.items() if not k.startswith(('upper_arm','shoulder'))};w['chest']=w.get('chest',0)+arm
    t=min(1,max(0,(q.z-1.41)/.04))*(1 if abs(q.x)<.09 else 0)
    if t>0:
        wh=wts(head,KH,q);w={k:w.get(k,0)*(1-t)+wh.get(k,0)*t for k in set(w)|set(wh)}
    w=dict(sorted(w.items(),key=lambda kv:-kv[1])[:4])  # glTF keeps 4 bones a point: keep the same 4 here so checks match the game
    s=sum(w.values())
    for k,x_ in w.items():
        if x_/s>1e-4:(bo.vertex_groups.get(k) or bo.vertex_groups.new(name=k)).add([vi],x_/s,'REPLACE')
bo.modifiers.new('Armature','ARMATURE').object=rig
for p in me.polygons:p.use_smooth=True
skin=[m for m in head.data.materials if m and m.name.startswith('skin')][0];me.materials.append(skin)
nr=me.attributes.new('arm_nat','FLOAT','POINT')  # plain arm radius (0 off the arm): body_clip.py never pushes an arm ring below ARMMIN of it
for i in range(len(me.vertices)):
    p0=P0[i];nr.data[i].value=(p0-V((p0.x,AY,AZ))).length if armpt(i) else 0.
at=me.attributes.new('torso','BOOLEAN','POINT')
for i in range(len(me.vertices)):at.data[i].value=True
print('BODY tris',sum(len(p.vertices)-2 for p in me.polygons),'verts',len(me.vertices))
# ---- Head: drop the old torso shell and the flat neck flare (everything below NECKBOT)
bm=bmesh.new();bm.from_mesh(head.data);ta=bm.verts.layers.bool.get('torso')
if ta:bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[ta]],context='VERTS')
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,E('NECKBOT',1.456)),plane_no=(0,0,1),clear_inner=True)
bm.to_mesh(head.data);bm.free()
if 'torso' in head.data.attributes:head.data.attributes.remove(head.data.attributes['torso'])
print('head tris',sum(len(p.vertices)-2 for p in head.data.polygons))
for o in extra:bpy.data.objects.remove(o)
for o in sc.objects:o.select_set(False)
head.shape_key_add(name='Basis')
for kb in bo.data.shape_keys.key_blocks[1:]:head.shape_key_add(name=kb.name,from_mix=False)
bo.select_set(True);head.select_set(True);bpy.context.view_layer.objects.active=head;bpy.ops.object.join()
print('keys',[kb.name for kb in head.data.shape_keys.key_blocks])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
