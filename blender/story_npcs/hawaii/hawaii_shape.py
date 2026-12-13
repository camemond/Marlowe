# Hawaiian shirt, step 1 (13 Dec 2026, for Manny): boxy short-sleeve shape from the approved fitted crew tee (bw_d1_600).
# Torso pushed out (more toward the hem, so it hangs straight), wide short sleeves with a turned-in hem band,
# and a longer straight hem worn untucked (extruded down past the jeans waist with a turned-in band).
# python3 -I hawaii_shape.py <bw_d1_600.blend> <out.blend>   env: TADD .007, HADD .016, SADD .018, HEM .055
import bpy,bmesh,sys,os,numpy as np
from mathutils import Vector as V
E=lambda k,d:float(os.environ.get(k,d))
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
tee=bpy.data.objects['Tee'];me=tee.data
P=np.array([v.co[:] for v in me.vertices]);ax=np.abs(P[:,0])
def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
# torso: out from the body axis at each height (front/back + sides), fading out over the shoulders
ts=1-ss((ax-.20)/.08)
zc={}
for i in np.where(ts>0)[0]:
    z=P[i,2];sl=(np.abs(P[:,2]-z)<.02)&(ax<.24)
    c=np.array([0,P[sl][:,1].mean()])
    d=P[i,[0,1]]-c;r=np.linalg.norm(d)
    if r<1e-5:continue
    f=ss((1.36-z)/.36)  # 0 at the chest top, 1 from the belly down
    add=(E('TADD',.007)+(E('HADD',.016)-E('TADD',.007))*ss((1.18-z)/.2))*ts[i]*(.35+.65*f)
    P[i,[0,1]]=c+d/r*(r+add)
# sleeves: wide, from the shoulder to the open end
f=ss((ax-.22)/.08)
P2=P.copy()
for sx in (-1,1):
    for i in np.where((np.sign(P[:,0])==sx)&(f>0))[0]:
        sl=(np.sign(P[:,0])==sx)&(np.abs(P[:,0]-P[i,0])<.015)&(ax>.2)
        c=P[sl][:,1:].mean(0);d=P[i,1:]-c;r=np.linalg.norm(d)
        if r<1e-5:continue
        P2[i,1:]=c+d/r*(r+E('SADD',.018)*f[i])
P=P2
for v,p in zip(me.vertices,P):v.co=V(p)
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
def band(edges,fn):
    r=bmesh.ops.extrude_edge_only(bm,edges=edges)
    nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
    for v in nv:v.co=fn(v.co.copy())
    return [g for g in r['geom'] if isinstance(g,bmesh.types.BMEdge) and all(v in nv for v in g.verts)]
# hem: straight down, a touch wider, then a turned-in band
he=[e for e in bm.edges if e.is_boundary and all(v.co.z<1.0 for v in e.verts)]
cy=float(np.mean([v.co.y for e in he for v in e.verts]))
def down(c):d=V((c.x,c.y-cy,0));c.z-=E('HEM',.055);c+=d.normalized()*.006 if d.length>1e-5 else V();return c
he2=band(he,down)
def tin(c):d=V((c.x,c.y-cy,0));c.z+=.022;c-=d.normalized()*.006 if d.length>1e-5 else V();return c
band(he2,tin)
# sleeve ends: turned-in band
for sx in (-1,1):
    se=[e for e in bm.edges if e.is_boundary and all(v.co.x*sx>.33 for v in e.verts)]
    vs={v for e in se for v in e.verts};c=sum((v.co for v in vs),V())/len(vs)
    def sin(q,c=c,sx=sx):d=q-c;d.x=0;q=c+d*.9+V((0,0,0))+ (q-c-d);q.x-=sx*.022;return q
    band(se,sin)
bm.to_mesh(me);bm.free()
print('HAWAII shape tris',sum(len(p.vertices)-2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
