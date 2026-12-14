# Slimmer hands joined to the arms (14 Dec 2026, Cam: "hands are too fat they look like gloves", then from the torso viewer's
# sliders "Hands: size 100%, length 93%, width 90%, thickness 45%" and "make neck and hands seamless").
# 1. Each hand is scaled about its hand bone's root (the wrist): length (x) LEN, width (y) WID, thickness (z) THK, as the
#    viewer's sliders did. 2. It is cut open at CUT (x .715) and the part toward the elbow removed. 3. Between CUT and BLEND
#    (x .76) the hand's cross-section eases from a round wrist the size of the body's wrist opening to the slimmed hand, so
#    nothing pinches. 4. The cut edge is joined by triangles to a copy of the body's 8-point wrist ring (same places, same
#    bone weights) at x .703, so hand and arm meet with no gap.
# python3 -I body_hands.py <rigged base blend> <story parts blend with the body> <out blend (the rigged base with new Hands)>
#   env LEN WID THK (default .93 .90 .45)
import bpy,bmesh,math,os,sys,collections
from mathutils import Vector as V
RB,SP,OUT=sys.argv[-3:]
LEN=float(os.environ.get('LEN',.93));WID=float(os.environ.get('WID',.90));THK=float(os.environ.get('THK',.45))
CUT,BLEND,XW=.715,.76,.703
# the body's wrist rings (positions and weights) from the story parts blend
bpy.ops.wm.open_mainfile(filepath=SP)
hd=bpy.data.objects['Head'];TA=hd.data.attributes['torso'].data
RING={}
for sg in (1,-1):
    vs=[v for v in hd.data.vertices if TA[v.index].value and sg*v.co.x>XW-.002]
    RING[sg]=[(hd.matrix_world@v.co,{hd.vertex_groups[g.group].name:g.weight for g in v.groups}) for v in vs]
    print('wrist ring',sg,len(vs))
bpy.ops.wm.open_mainfile(filepath=RB)
rig=bpy.data.objects['Marlowe_rig'];h=bpy.data.objects['Hands'];me=h.data
assert h.matrix_world.is_identity
GN=[g.name for g in h.vertex_groups]
bm=bmesh.new();bm.from_mesh(me);dl=bm.verts.layers.deform.verify()
def wgt(v):return {GN[k]:w for k,w in v[dl].items()}
for sg in (1,-1):
    sd='L' if sg>0 else 'R';H=rig.matrix_world@rig.data.bones['hand.'+sd].head_local
    rc=sum((p for p,w in RING[sg]),V())/len(RING[sg]);rr=sum(((p-rc)*V((0,1,1))).length for p,w in RING[sg])/len(RING[sg])
    side=[v for v in bm.verts if sg*v.co.x>0]
    for v in side:  # 1. slim about the wrist
        d=v.co-H;v.co=H+V((d.x*LEN,d.y*WID,d.z*THK))
    geom=bm.verts[:]+bm.edges[:]+bm.faces[:]
    bmesh.ops.bisect_plane(bm,geom=[g for g in geom if (isinstance(g,bmesh.types.BMVert) and sg*g.co.x>0) or (not isinstance(g,bmesh.types.BMVert) and all(sg*u.co.x>0 for u in g.verts))],
        plane_co=V((sg*CUT,0,0)),plane_no=V((sg,0,0)),clear_inner=True)  # 2. cut open at the wrist
    bm.verts.ensure_lookup_table()
    for v in [v for v in bm.verts if sg*v.co.x>0 and sg*v.co.x<BLEND]:  # 3. round wrist easing into the hand
        t=max(0,min(1,(sg*v.co.x-CUT)/(BLEND-CUT)));t=t*t*(3-2*t)
        off=V((0,v.co.y-rc.y,v.co.z-rc.z))
        if off.length<1e-6:continue
        circ=V((v.co.x,rc.y,rc.z))+off.normalized()*rr
        v.co=circ.lerp(v.co,t)
    # 4. join the cut edge to a copy of the body's wrist ring
    adj=collections.defaultdict(list)
    for e in bm.edges:
        if e.is_boundary and all(sg*u.co.x>0 for u in e.verts):a,b=e.verts;adj[a].append(b);adj[b].append(a)
    cut=list(adj.keys())
    ang=lambda c:math.atan2(c.z-rc.z,c.y-rc.y)
    cut.sort(key=lambda v:ang(v.co))
    ring=[]
    for p,w in sorted(RING[sg],key=lambda pw:ang(pw[0])):
        nv=bm.verts.new(p)
        for gname,wt in w.items():
            if gname not in GN:h.vertex_groups.new(name=gname);GN.append(gname)
            nv[dl][GN.index(gname)]=wt
        ring.append(nv)
    na,nb=len(cut),len(ring);i=j=0;new=[]
    def a2(L,k):return ang(L[k%len(L)].co)+2*math.pi*(k//len(L))
    while i<na or j<nb:
        if j>=nb or (i<na and a2(cut,i+1)<=a2(ring,j+1)):f=[cut[i%na],ring[j%nb],cut[(i+1)%na]];i+=1
        else:f=[cut[i%na],ring[j%nb],ring[(j+1)%nb]];j+=1
        try:new.append(bm.faces.new(f))
        except ValueError:pass
    for f in new:
        f.normal_update()  # new faces have no normal yet (the right wrist came out inside-out without this)
        f.smooth=True;c=f.calc_center_median();out=V((0,c.y-rc.y,c.z-rc.z))
        if f.normal.dot(out)<0:f.normal_flip()
    print(sd,'cut ring',na,'wrist ring',nb,'join faces',len(new),'wrist r mm',round(rr*1000,1))
bm.normal_update();bm.to_mesh(me);bm.free();me.update()
for p in me.polygons:p.use_smooth=True
print('hand tris',sum(len(p.vertices)-2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
