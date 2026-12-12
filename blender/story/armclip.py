# python3 -I armclip.py <blend> <Rest|Relaxed|Walk> [frames...]
# Counts arm vertices that sit outside the shirt where the sleeve should cover them, on the deformed meshes.
import bpy,sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
a=sys.argv[1:];bpy.ops.wm.open_mainfile(filepath=a[0]);sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig'];ad=rig.animation_data
for t in ad.nla_tracks:t.mute=True
if a[1]=='Rest':rig.data.pose_position='REST'
else:
    ad.action=bpy.data.actions[a[1]]
    try:ad.action_slot=ad.action_suitable_slots[0]
    except Exception:pass
import json
J=json.load(open(a[0].replace('.blend','.json')));SL=J.get('sl_end',.34);HEM=J.get('hem',.97)
tee=bpy.data.objects['Tee'];arm=bpy.data.objects['Arms'];head=bpy.data.objects['Head']
rest=[v.co.copy() for v in arm.data.vertices]
tot=0;worst=0
for fr in [int(x) for x in a[2:]] or [1]:
    sc.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
    def M(o):
        e=o.evaluated_get(dg);m=e.to_mesh();vs=[o.matrix_world@v.co for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return vs,fs
    tv,tf=M(tee);av,af=M(arm);T=BVHTree.FromPolygons(tv,tf)
    # pose-space axis point for each arm ring: average of its ring
    bad=[]
    for i,(p,r) in enumerate(zip(av,rest)):
        if abs(r.x)>SL-.012 or abs(r.x)<.15:continue
        ring=[av[j] for j,q in enumerate(rest) if abs(q.x-r.x)<1e-4];c=sum(ring,V())/len(ring)
        d=p-c;L=d.length
        h=T.ray_cast(c,d/L,L+.03)
        if h[0] is None:
            if T.ray_cast(p,d/L,.3)[0] is not None:continue
        if h[0] is None or (h[0]-c).length<L+.001:bad.append((round(r.x,3),round(r.y,3),round(r.z,3),round(((h[0]-c).length-L) if h[0] else -1,4)))
    jv,jf=M(bpy.data.objects['Bottom_jeans']);jr=[v.co for v in bpy.data.objects['Bottom_jeans'].data.vertices]
    jb=0
    for p,r in zip(jv,jr):
        if r.z<HEM+.01:continue
        c=V((0,.004,p.z));dd=V((p.x,p.y-.004,0));L=dd.length
        if L<1e-4:continue
        h=T.ray_cast(c,dd/L,.5)
        if h[0] is None or (h[0]-c).length<L+.001:
            jb+=1
            if 'V' in sys.argv[0] or True:print('  jv',tuple(round(x,3) for x in r),round((h[0]-c).length-L,4) if h[0] else None)
    tot+=jb
    print('JEANS',fr,jb)
    print('FRAME',fr,'arm verts outside sleeve',len(bad),bad[:6]);tot+=len(bad)
print('TOTAL',tot)
