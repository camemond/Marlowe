import bpy,sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="/home/claude/work/jacket/jacket.blend")
sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig']
def ev(o):
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh()
    vs=[e.matrix_world@v.co for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons];mi=[p.material_index for p in m.polygons]
    names=[s.name for s in o.data.materials];e.to_mesh_clear();return vs,fs,mi,names
import itertools
POSES=[('REST',0),('Relaxed',1)]+[(a.name,f) for a in bpy.data.actions if a.name in ('Walk','Jog') for f in (1,5,9,13,17,21)]
print([a.name for a in bpy.data.actions])
for pose,frm in POSES:
    if pose=='REST': rig.data.pose_position='REST'
    else:
        rig.data.pose_position='POSE';act=bpy.data.actions.get(pose);rig.animation_data_create();rig.animation_data.action=act
        try: rig.animation_data.action_slot=act.slots[0]
        except Exception: pass
        sc.frame_set(frm)
    bpy.context.view_layer.update()
    vs,fs,mi,names=ev(bpy.data.objects['Top_canvas_jacket'])
    ci=names.index('corduroy')
    col=[(f) for f,m in zip(fs,mi) if m==ci]; rest=[f for f,m in zip(fs,mi) if m!=ci]
    TJ=BVHTree.FromPolygons(vs,rest)
    hv,hf,_,_=ev(bpy.data.objects['Head']);TH=BVHTree.FromPolygons(hv,hf)
    TC=BVHTree.FromPolygons(vs,col)
    bad_j=[];bad_h=[]
    for f in col:
        pts=[vs[i] for i in f];c=sum(pts,V())/len(pts)
        n=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized()
        for s in [c]+[c.lerp(p,.6) for p in pts]:
            for d in (n,-n):
                # jacket surface poking through: a jacket face very close on both sides?
                pass
    # test 1: jacket vertices near the collar that are outside it: cast up from jacket vertex; if it hits collar from inside... use: for each jacket vertex within 3cm of collar, ray from neck axis through vertex: if collar hit nearer than vertex -> vertex outside collar
    NC=V((0,.02,0))
    for i,p in enumerate(vs):
        if any(i in f for f in col) or not any(i in f for f in rest): continue
        h=TC.ray_cast(p+V((0,0,0.0005)),V((0,0,-1)),0.04)
        if h[0] is not None: bad_j.append((i,round(h[3]*1000,1),tuple(round(x,3) for x in p)))
    # test 2: collar verts inside the head/neck
    cvs={i for f in col for i in f}
    def inside(p):
        votes=0
        for d in (V((1,0,0)),V((0,1,0)),V((-1,0,0)),V((0,-1,0)),V((0,0,1))):
            n=0;o=p.copy()
            for _ in range(20):
                h=TH.ray_cast(o,d,1.0)
                if h[0] is None: break
                n+=1;o=h[0]+d*1e-5
            votes+=n%2
        return votes>=3
    for i in cvs:
        if inside(vs[i]):
            loc,_,_,dd=TH.find_nearest(vs[i]);bad_h.append((i,round(dd*1000,1),tuple(round(x,3) for x in vs[i])))
    print(pose,frm,'jacket through collar:',len(bad_j),sorted(bad_j,key=lambda x:-x[1])[:6],'collar in neck:',len(bad_h),sorted(bad_h,key=lambda x:-x[1])[:5])
