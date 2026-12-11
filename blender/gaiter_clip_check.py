import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="/home/claude/work/gear/gear.blend")
sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig']
def ev(o):
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh()
    vs=[e.matrix_world@v.co for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return vs,fs
def inside(T,p):
    votes=0
    for d in (V((1,0,0)),V((-1,0,0)),V((0,1,0)),V((0,-1,0)),V((0,0,1))):
        n,o=0,p.copy()
        for _ in range(12):
            h=T.ray_cast(o,d,1.0)
            if h[0] is None: break
            n+=1;o=h[0]+d*1e-5
        votes+=n%2
    return votes>=3
for act,fr in [('REST',0),('Relaxed',1)]+[(a,f) for a in ('Walk','Jog') for f in (1,7,13,19)]:
    if act=='REST': rig.data.pose_position='REST'
    else:
        rig.data.pose_position='POSE';A=bpy.data.actions.get(act);rig.animation_data_create();rig.animation_data.action=A
        try: rig.animation_data.action_slot=A.slots[0]
        except Exception: pass
        sc.frame_set(fr)
    bpy.context.view_layer.update()
    gv,gf=ev(bpy.data.objects['Neck_gaiter']);sv,sf=ev(bpy.data.objects['Top_hoodie'])
    S=BVHTree.FromPolygons(sv,sf);G=BVHTree.FromPolygons(gv,gf)
    a=sum(1 for p in gv if inside(S,p))
    print(act,fr,'gaiter points inside the sweatshirt:',a)
