# One neck (14 Dec 2026, Cam: "the neck to torso looks like 2 separate pieces, make them seamless").
# The body's neck was a thin 6-sided tube (z up to 1.485) pushed up inside the head's round neck, which ends in an open
# 30-point ring at z 1.456 (cut there by body_build.py), so the two read as separate pieces. This deletes the body's faces
# inside the head's neck, sets the body's new top edge on a ring just under the head's (same radius at each angle, GAP mm
# lower, in the basis and every Fit_ key), and fills the gap between the two rings with triangles, so head and body are
# one surface with shared smooth shading. Heavy is rebuilt from the basis.
# Then the shoulders round the neck ease down below a curve from the neck (DROP, FALL), so the neck rises out of them.
# python3 -I body_neck.py <in blend> <out blend>   env GAP (mm, default 5), DROP (m, default .035), FALL (m, default .03)
import bpy,bmesh,math,os,sys,collections
from mathutils import Vector as V
IN,OUT=sys.argv[-2:];GAP=float(os.environ.get('GAP',5))/1000
CY=.009  # the neck's axis: x 0, y .009
bpy.ops.wm.open_mainfile(filepath=IN)
head=bpy.data.objects['Head'];me=head.data
R=lambda c:math.hypot(c.x,c.y-CY);ANG=lambda c:math.atan2(c.y-CY,c.x)
bm=bmesh.new();bm.from_mesh(me)
tl=bm.verts.layers.int.get('torso')
if tl is None and hasattr(bm.verts.layers,'bool'):tl=bm.verts.layers.bool.get('torso')
SL=list(bm.verts.layers.shape.keys());sh={n:bm.verts.layers.shape[n] for n in SL}
dele=[f for f in bm.faces if all(v[tl] for v in f.verts) and all(v.co.z>1.445 and R(v.co)<.075 for v in f.verts)]
bmesh.ops.delete(bm,geom=dele,context='FACES_ONLY')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
def loops():
    adj=collections.defaultdict(list)
    for e in bm.edges:
        if e.is_boundary:a,b=e.verts;adj[a].append(b);adj[b].append(a)
    seen=set();out=[]
    for s in adj:
        if s in seen:continue
        L=[s];seen.add(s);cur=s
        while True:
            nx=[n for n in adj[cur] if n not in seen]
            if not nx:break
            cur=nx[0];seen.add(cur);L.append(cur)
        out.append(L)
    return out
HL=BL=None
for L in loops():
    cs=[v.co for v in L]
    if max(abs(c.x) for c in cs)>.2 or min(c.z for c in cs)<1.40 or max(c.z for c in cs)>1.55:continue
    if all(not v[tl] for v in L) and len(L)==30:HL=L
    elif all(v[tl] for v in L):BL=L
assert HL and BL,'neck rings not found'
print('head ring',len(HL),'body ring',len(BL))
HL.sort(key=lambda v:ANG(v.co));BL.sort(key=lambda v:ANG(v.co))
HZ=sum(v.co.z for v in HL)/len(HL)
def hr(a):  # the head ring's radius at angle a
    for i in range(len(HL)):
        p,q=HL[i],HL[(i+1)%len(HL)];a0,a1=ANG(p.co),ANG(q.co)
        if a1<a0:a1+=2*math.pi
        aa=a if a>=a0 else a+2*math.pi
        if a0<=aa<=a1:t=(aa-a0)/max(1e-9,a1-a0);return R(p.co)*(1-t)+R(q.co)*t
    return sum(R(v.co) for v in HL)/len(HL)
for v in BL:  # the body's top edge on a ring just under the head's, in the basis and every key (not Heavy: rebuilt below)
    a=ANG(v.co);r=hr(a);p=V((r*math.cos(a),CY+r*math.sin(a),HZ-GAP))
    v.co=p
    for n in SL:
        if n!='Heavy':v[sh[n]]=p.copy()
# the shoulders round the neck sat level with (or above) the neck's base, so the neck looked pushed into a collar: ease
# every body point within REACH of the neck down below a curve running out from the new top ring: DROP*(1-exp(-d/FALL))
DROP=float(os.environ.get('DROP',.035));FALL=float(os.environ.get('FALL',.03));REACH=.15;ZB=HZ-GAP;BS=set(BL)
for v in bm.verts:
    if not v[tl] or v in BS or v.co.z<1.38:continue
    r=R(v.co);a=ANG(v.co);d=r-hr(a)
    if d<=0 or r>REACH:continue
    cap=ZB-DROP*(1-math.exp(-d/FALL))  # steep beside the neck, flattening out over the shoulders
    fade=1 if r<.12 else max(0,(REACH-r)/(REACH-.12))  # let go of the shoulders by REACH
    for n in SL:
        if n=='Heavy':continue
        c=v[sh[n]]
        if c.z>cap:c.z=c.z+(cap-c.z)*fade;v[sh[n]]=c
    if v.co.z>cap:v.co.z=v.co.z+(cap-v.co.z)*fade
# fill between the rings, walking both round by angle
nh,nb=len(HL),len(BL);i=j=0;new=[]
def ang2(L,k):a=ANG(L[k%len(L)].co);return a+2*math.pi*(k//len(L))
# start both at their lowest angle (lists are sorted)
while i<nh or j<nb:
    if j>=nb or (i<nh and ang2(HL,i+1)<=ang2(BL,j+1)):
        f=[HL[i%nh],BL[j%nb],HL[(i+1)%nh]];i+=1
    else:
        f=[HL[i%nh],BL[j%nb],BL[(j+1)%nb]];j+=1
    try:new.append(bm.faces.new(f))
    except ValueError:pass
for f in new:
    f.smooth=True;f.material_index=0
    c=f.calc_center_median();out=V((c.x,c.y-CY,0)).normalized()
    if f.normal.dot(out)<0:f.normal_flip()
bm.normal_update()
print('new faces',len(new))
bm.to_mesh(me);bm.free();me.update()
KB=me.shape_keys.key_blocks
TA=me.attributes['torso'].data
import math as _m
def _g(d2,s_):return _m.exp(-d2/(2*s_*s_))
def _cl(x_,a=0,b=1):return max(a,min(b,x_))
def _sm(x_):x_=_cl(x_);return x_*x_*(3-2*x_)
def heavy(c):
    x_,y_,z_=c;k=_g(x_*x_*.5+(z_-1.08)**2,.14)*(1-_sm((abs(x_)-.26)/.06))
    if y_<.03:y_-=.1*k*_cl((.03-y_)/.12)
    x_*=1+.16*k;y_*=1+.06*k;return V((x_,y_,z_))
for i,t in enumerate(TA):
    if t.value:KB['Heavy'].data[i].co=heavy(KB[0].data[i].co)
tris=sum(len(p.vertices)-2 for p in me.polygons if all(TA[x].value for x in p.vertices))
print('body tris (all-body faces)',tris)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
